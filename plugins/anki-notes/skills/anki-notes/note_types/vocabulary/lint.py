"""The vocabulary pair's own card check, which lint_cards.py runs once a note's required fields are filled."""
import re
import unicodedata

from lint_cards import text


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


def check(fields):
    missing = word_missing(fields["Word"], fields["Sentence"])
    return [("error", f"word-not-in-sentence: {', '.join(missing)} not found in the Sentence")] if missing else []
