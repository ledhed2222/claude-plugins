# pyright: basic
"""Mechanical checks on drafted cards, before they are added.

Usage: python3 -I lint_cards.py <cards.json> [--prefix aie] [--skip yes-no,...] [--strict]

cards.json is a JSON list of cards, numbered from 1 in findings ("#3"):
  {"deck": ..., "stage": ..., "model": "Basic"|"Cloze"|..., "fields": {...}, "tags": [...]}

Every finding starts with a check id. --skip turns checks off, for a charter
whose Conventions has a "Lint skip:" line.

Standard library only, so it also runs in the claude.ai sandbox.
Findings are "error" (empty fields, broken cloze, missing tags) or "warn"
(heuristics: they misfire on other languages and on the paired-relationship
cloze exception, so Claude fixes or explains them, never silently ignores).
Exit 1 on any error, or on any warning with --strict.
"""
import asyncio
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # -I leaves this dir off sys.path
from build_theme import extra_type_ids, read_types  # noqa: E402
from files import read_text  # noqa: E402

_YESNO = re.compile(r"^\s*(is|are|was|were|does|do|did|can|could|should|will|would|has|have|had)\b", re.I)
_LIST_ASK = re.compile(r"\b(name|list|give|state)\s+(all|the\s+(two|three|four|five|six|\d+))\b|\ban example of\b|\bgive an? example\b", re.I)
_STOP = {"which", "their", "about", "there", "these", "those", "would", "could", "other", "where", "while", "being", "after", "before"}


def text(html):
    html = re.sub(r"<br\s*/?>", " ", html or "")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def _choices(front):
    """Words that are items of a listed set of options in the front ("albariza, barro and arena")."""
    out = set()
    for m in re.finditer(r"([^\W\d_]+)((?:,\s*[^\W\d_]+)+),?\s+and\s+([^\W\d_]+)", front):
        out |= {w.lower() for w in re.findall(r"[^\W\d_]+", m.group(0)) if w.lower() != "and"}
    return out


def _words(s):
    return [w for w in re.findall(r"[^\W\d_]{5,}", s.lower()) if w not in _STOP]


_SVG_IMG = re.compile(r"""<img\b[^>]*?\bsrc\s*=\s*(["'])[^"'<>:]*\.svg\1[^>]*>""", re.I)
_HANDLER = re.compile(r"<[^>]*\son[a-z]+\s*=", re.I)


def unsafe_html(html):
    """Why a field's HTML could run script: an SVG must come in through <img src="x.svg">, which
    never runs its scripts; inline <svg>, other ways of loading one, and on* handlers can."""
    out = []
    if _HANDLER.search(html):
        out.append("an on* event attribute")
    rest = _SVG_IMG.sub("", html)
    if re.search(r"<svg\b", rest, re.I):
        out.append('inline <svg>: store it as a file and use <img src="name.svg">')
    elif re.search(r"\.svg\b|image/svg", rest, re.I):
        out.append('an SVG loaded other than by <img src="name.svg">')
    return out


def _fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).casefold()


def word_missing(word, sentence):
    """The parts of a vocabulary note's Word (split on |) that vocab.js can't find in its Sentence, even
    ignoring accents and case. A part it can't find leaves the production front unblanked: the answer shows."""
    hay = _fold(text(sentence))
    out = []
    for part in [p.strip() for p in text(word).split("|") if p.strip()]:
        pat = r"\s+".join(re.escape(w) for w in _fold(part).split())
        if not re.search(rf"(?<![^\W\d_])(?:{pat})(?![^\W\d_])", hay):
            out.append(part)
    return out


def _vocabulary(f):
    missing = word_missing(f["Word"], f["Sentence"])
    # not skippable: the production card would show its answer
    return [("error", f"word-not-in-sentence: {', '.join(missing)} not found in the Sentence")] if missing else []


# checks particular to one extra type, by its folder id under note_types/, run once its required fields are filled
_TYPE_CHECKS = {"vocabulary": _vocabulary}


def extra_specs(types):
    """{type name: (folder id, its type.json entry)} for build_theme.read_types()'s extra types, for lint()."""
    return {name: (i, spec) for i in extra_type_ids(types) for name, spec in types[i]["type"]["types"].items()}


async def read_extra():
    return extra_specs(await read_types())


def lint(card, prefix=None, skip=(), extra=None):
    """extra is read_extra()'s result: without it, a deck theme's extra types (the vocabulary pair) go unchecked."""
    out = []
    f = card.get("fields", {})
    model = card.get("model", "")
    tags = card.get("tags", [])

    def add(sev, check, msg):
        if check not in skip:
            out.append((sev, f"{check}: {msg}"))

    if model == "Cloze" or model.endswith(" · Cloze"):  # a deck theme's copy, see build_theme.py
        body = f.get("Text", "")
        nums = sorted({int(n) for n in re.findall(r"\{\{c(\d+)::", body)})
        if not nums:
            add("error", "cloze", "Cloze has no {{c1::...}} deletion")
        elif nums != list(range(1, len(nums) + 1)):
            add("error", "cloze", f"cloze numbers {nums} are not 1..n")
        for ans in re.findall(r"\{\{c\d+::(.*?)(?:::.*?)?\}\}", body):
            if len(text(ans).split()) > 6:
                add("warn", "long-answer", f"cloze answer is long ({len(text(ans).split())} words): split the note")
        if re.search(r"\{\{c\d+::\s*\}\}", body):
            add("error", "cloze", "empty cloze deletion")
    elif extra_type := next((v for name, v in (extra or {}).items() if model.endswith(f" · {name}")), None):
        type_id, spec = extra_type
        empty = [n for n in spec.get("required", []) if not text(f.get(n, ""))]
        if empty:
            add("error", "empty", f"empty {', '.join(empty)}")
        elif type_id in _TYPE_CHECKS:
            out += _TYPE_CHECKS[type_id](f)
    else:
        front, back = f.get("Front", ""), f.get("Back", "")
        if not text(front) or not text(back):
            add("error", "empty", "empty Front or Back")
        else:
            answer = text(re.split(r"<small>", back)[0])  # the Why/Example line doesn't count
            if len(answer.split()) > 25:
                add("warn", "long-answer", f"back is {len(answer.split())} words: one fact per card")
            if _YESNO.match(text(front)):
                add("warn", "yes-no", "front looks like a yes/no question")
            if _LIST_ASK.search(text(front)):
                add("warn", "whole-set", "asks for a whole set or 'an example of': card one member, or turn it around")
            # a front that names its choices ("A or B?", "A, B and C") must contain the answer, so skip those words
            leaked = [] if re.search(r"\bor\b", text(front), re.I) else sorted(set(_words(answer)) & set(_words(text(front))) - _choices(text(front)))
            if leaked:
                add("warn", "answer-in-question", f"answer word(s) appear in the question: {', '.join(leaked)}")

    for name in ("Source", "Feedback"):
        if model in ("Basic", "Cloze") and name in f:
            add("error", "fields", f"stock {model} has no {name} field; only the note types the skill creates do")

    for name, val in f.items():
        # not skippable: a charter's Lint skip must never let script into a card
        out += [("error", f"unsafe-html: {name}: {p}") for p in unsafe_html(val or "")]

    types = [t for t in tags if t.startswith("type::")]
    if len(types) != 1:
        add("error", "tags", f"need exactly one type:: tag, found {len(types)}")
    if not any(t.startswith("src::") for t in tags):
        add("error", "tags", "missing src:: tag")
    if prefix and not any(t.startswith(prefix + "::") for t in tags):
        add("error", "tags", f"missing a {prefix}:: tag")
    return out


def parse_cards(raw):
    """[(number, card)] from a JSON list."""
    return list(enumerate(json.loads(raw), 1))


async def read_cards(path):
    return parse_cards(await read_text(path))


async def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    prefix = args[args.index("--prefix") + 1] if "--prefix" in args else None
    skip = args[args.index("--skip") + 1].split(",") if "--skip" in args else ()
    strict = "--strict" in args
    cards, extra = await asyncio.gather(read_cards(args[0]), read_extra())
    bad = False
    for i, c in cards:
        label = text(c.get("fields", {}).get("Front") or c.get("fields", {}).get("Text") or "")[:50]
        for sev, msg in lint(c, prefix, skip, extra):
            print(f"#{i} [{sev}] {msg}  ({label})")
            bad = bad or sev == "error" or strict
    print(f"{len(cards)} cards checked")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
