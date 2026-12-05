# pyright: basic
"""Render a note type's templates with a sample note and check for leaks.

Usage:
  python3 -I render_note.py <spec.json>
  python3 -I render_note.py <note.json> --templates <reply.json>
  python3 -I render_note.py --create <args.json>

spec.json: {"templates": {"<card name>": {"Front": ..., "Back": ...}}, "note": {"<field>": ...}}
(templates in the shape model_templates returns). note.json is just the note;
--templates is a saved model_templates (local) or anki_note_types_get (remote) reply.

A card's answer is what its back shows that its front doesn't: the fields the
back template uses and the front doesn't, or the cloze being tested. Errors:
a front shows its answer (skipped when the front names its choices, "A or B?"),
or a back reuses {{FrontSide}} although its scripted front has to hide the
answer inside another field. Also an error: a template shows the Feedback field, or
a new design (spec.json) lacks a Source or Feedback field; for an existing type
(--templates) a missing one is only a warning. Template JavaScript is not run: a front with
<script> is warned about instead of checked, so preview it in Anki.
Prints every card's front and back as text, for showing the user.

--create checks anki_note_types_create arguments (one object, or a list of them)
before they are sent: each type's fields include Source and Feedback, and no template shows Feedback.
"""
import asyncio
import json
import os
import re
import sys

FEEDBACK = "Feedback"  # the reviewer's hidden note on every note type the skill creates (build_theme.py)
SOURCE = "Source"  # where a note's material comes from; also on every note type the skill creates
_TAG = re.compile(r"\{\{([#^/]?)\s*([^}]*?)\s*\}\}")


def _plain(html):
    html = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html)
    html = re.sub(r"</?(?:span|b|i|em|strong|u|small)\b[^>]*>", "", html)  # inline: no word break
    html = re.sub(r"<br\s*/?>|<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html.replace("&nbsp;", " ")).strip()


def _has(haystack, needle):
    return re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", haystack, re.I) is not None


def _refs(template):
    """Field names a template uses, any filter stripped."""
    return {name.split(":")[-1] for kind, name in _TAG.findall(template) if name != "FrontSide"}


def _cloze(value, n, side):
    def sub(m):
        num, body, hint = int(m.group(1)), m.group(2), m.group(3)
        if num != n:
            return body
        return f'<span class="cloze">{body if side == "back" else f"[{hint or "..."}]"}</span>'
    return re.sub(r"\{\{c(\d+)::(.*?)(?:::(.*?))?\}\}", sub, value)


def _render(template, note, n=None, side="front", front_side=""):
    def section(m):
        kind, name, inner = m.group(1), m.group(2), m.group(3)
        filled = bool(_plain(note.get(name, "")))
        return inner if filled == (kind == "#") else ""
    out = template
    while True:  # sections can nest; resolve innermost first
        new = re.sub(r"\{\{([#^])\s*([^}]+?)\s*\}\}((?:(?!\{\{[#^]).)*?)\{\{/\s*\2\s*\}\}", section, out, flags=re.S)
        if new == out:
            break
        out = new

    def field(m):
        kind, name = m.group(1), m.group(2)
        if name == "FrontSide":
            return front_side
        *filters, fname = name.split(":")
        value = note.get(fname, "")
        if "cloze" in filters:
            return _cloze(value, n, side)
        if "type" in filters:
            return ""
        return _plain(value) if "text" in filters else value
    return _TAG.sub(field, out)


def render_card(front, back, note, n=None):
    """(front html, back html) of one card as Anki shows it, scripts left in; n is the cloze number."""
    shown = _render(front, note, n, "front")
    return shown, _render(back, note, n, "back", front_side=shown)


def _cards(templates, note):
    """[(label, n, front template, back template)]: one per cloze number for cloze types."""
    out = []
    for name, t in templates.items():
        if re.search(r"\{\{[^}]*cloze:", t["Front"]):
            fields = [f for f in _refs(t["Front"]) if re.search(r"\{\{c\d+::", note.get(f, ""))]
            nums = sorted({int(x) for f in fields for x in re.findall(r"\{\{c(\d+)::", note[f])})
            out += [(f"{name} c{n}", n, t["Front"], t["Back"]) for n in nums]
        else:
            out.append((name, None, t["Front"], t["Back"]))
    return out


def create_findings(note_types):
    """anki_note_types_create arguments: each type has Source and Feedback fields and no template shows Feedback."""
    out = []
    for t in note_types:
        name = t.get("name", "?")
        if FEEDBACK not in t.get("fields", []):
            out.append(("error", f"{name}: no {FEEDBACK} field; every note type the skill creates ends with one"))
        if SOURCE not in t.get("fields", []):
            out.append(("error", f"{name}: no {SOURCE} field; every note type the skill creates has one"))
        shown = [tpl.get("name", "?") for tpl in t.get("templates", [])
                 if FEEDBACK in _refs(tpl.get("question_format", "")) | _refs(tpl.get("answer_format", ""))]
        if shown:
            out.append(("error", f"{name}: {', '.join(shown)} shows {FEEDBACK} on a card; no template may"))
    return out


def check(templates, note, new=False):
    findings, shown = [], []
    showing = sorted(name for name, t in templates.items() if FEEDBACK in _refs(t["Front"]) | _refs(t["Back"]))
    if showing:
        findings.append(("error", f"{', '.join(showing)}: shows {FEEDBACK}, the reviewer's hidden note; no template may"))
    if FEEDBACK not in note:
        findings.append(("error" if new else "warn",
                         f"no {FEEDBACK} field: every note type the skill creates ends with one, in no template"))
    if SOURCE not in note:
        findings.append(("error" if new else "warn", f"no {SOURCE} field: every note type the skill creates has one"))
    for label, n, ft, bt in _cards(templates, note):
        front = _render(ft, note, n, "front")
        back = _render(bt, note, n, "back", front_side=front)
        shown.append((label, _plain(front), _plain(back)))
        if not _plain(front):
            findings.append(("warn", f"{label}: front is empty, so Anki makes no card"))
            continue
        if n is not None:
            answers = [_plain(a) for f in _refs(ft) for num, a in re.findall(r"\{\{c(\d+)::(.*?)(?:::.*?)?\}\}", note.get(f, "")) if int(num) == n]
        else:
            answers = [_plain(note.get(f, "")) for f in _refs(bt) - _refs(ft)]
        answers = [a for a in answers if len(a) > 1]
        scripted = "<script" in ft.lower()
        # a front that names its choices ("A or B?") must contain the answer, as in lint_cards
        choices = re.search(r"\bor\b", _plain(front), re.I)
        if not scripted and not choices:
            for a in answers:
                if _has(_plain(front), a):
                    findings.append(("error", f"{label}: front shows its answer '{a}'"))
        if scripted:
            findings.append(("warn", f"{label}: front has JavaScript, which this check can't run; preview it in Anki"))
        # a scripted front that shows a field containing the answer has to hide it there
        hiding = [f for f in _refs(ft) for a in answers if _has(_plain(note.get(f, "")), a)] if n is None else []
        if scripted and hiding and "{{FrontSide}}" in bt.replace(" ", ""):
            findings.append(("error", f"{label}: back reuses {{{{FrontSide}}}} but the front has to hide the answer in "
                                      f"{', '.join(sorted(set(hiding)))}; render the fields fresh"))
    return findings, shown


async def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)

    path = args[1] if args[0] == "--create" and len(args) > 1 else args[0]

    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # -I leaves this dir off sys.path
    from files import read_json
    data = await read_json(path)
    if args[0] == "--create":
        findings = create_findings(data if isinstance(data, list) else [data])
        for sev, msg in findings:
            print(f"[{sev}] {msg}")
        print(f"{len(findings)} findings")
        sys.exit(1 if findings else 0)
    if "--templates" in args:
        from replies import ReplyError, read, templates as read_templates
        try:
            templates = read_templates((await read([args[args.index("--templates") + 1]]))[0])
        except ReplyError as e:
            sys.exit(f"the saved reply is an error: {e}")
        note = data
    else:
        templates, note = data["templates"], data["note"]
    findings, shown = check(templates, note, new="--templates" not in args)
    for label, front, back in shown:
        print(f"{label}\n  front: {front}\n  back:  {back}")
    for sev, msg in findings:
        print(f"[{sev}] {msg}")
    sys.exit(1 if any(s == "error" for s, _ in findings) else 0)


if __name__ == "__main__":
    asyncio.run(main())
