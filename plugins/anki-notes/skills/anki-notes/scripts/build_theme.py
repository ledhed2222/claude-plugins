# pyright: basic
"""Turn a deck theme spec into note types, CSS and a preview, and check legibility.

Usage: python3 -I build_theme.py <theme.json> <out dir>
       python3 -I build_theme.py --compare <page.html> <out dir>...
         writes one page showing each built theme's preview.html, labeled by its out dir's name,
         so the user compares the options in a single browser tab

theme.json:
{
  "deck": "Spanish",
  "mood": "warm, unhurried",                  // the feel it aims at, never how studying feels now; kept as a CSS comment
  "subsets": ["latin"],                       // alphabets the deck's text uses: latin, latin-ext,
                                              // cyrillic, cyrillic-ext, greek, vietnamese
  "fonts": {                                  // null = the system font
    "body":   {"family": "Literata", "weights": [400, 700], "italic": true},  // defaults: [400, 700], false
    "accent": {"family": "Fraunces", "weights": [400]}                         // defaults: [400], false
  },
  "light": {"bg": "#FBF3E8", "text": "#3B2316", "accent": "#A24A26", "rule": "#E8CDB4"},
  "night": {"bg": "#221A15", "text": "#F3E6D8", "accent": "#F0A07A", "rule": "#4A3A30"},
  "layout": {"size": 20, "leading": 1.6, "align": "left", "width": 38},
                                              // optional, these are the defaults: body px (16-32),
                                              // line height (1.2-2), left, center or justify,
                                              // max line length in em (20-48)
  "vocabulary": true,                         // optional: also build "<deck> · Recognition" and
                                              // "<deck> · Production", for a language deck's words
  "sample": {"stage": "01 Basics", "front": "...", "back": "...", "tags": ["rescued"]}
                                              // the deck's sample note, shown in preview.html;
                                              // a Cloze sample puts the blanked text in front
}

Writes to <out dir>:
  models.json   anki_note_types_change_preview (operation "create") and
                anki_note_types_create arguments for "<deck> · Basic" and
                "<deck> · Cloze" ("kind": "cloze"), with the stock fields
                (Front/Back, Text/Extra), so the skill fills them as before and
                Change Note Type keeps review history, then Source (shown on the
                back when filled) and a last field, Feedback, that no template shows; with "vocabulary", also
                "<deck> · Recognition" (one card) and "<deck> · Production"
                (a recognition card, then a production card), with vocab.js
                inlined into their templates
  theme.css     the stylesheet (also inside models.json)
  preview.html  a sample note, front and back, in light and night mode
  _<family>-<subset>-<weight>[-italic].woff2
                each font file, fetched from npm by fetch_font.py (next to preview.html,
                so the preview shows it); media.json lists them as anki_media_store(filename, url)
                arguments, each url the same file on jsdelivr pinned to the package's version

Exits 1 if any text color is below WCAG AA contrast (4.5:1) against its
background in either mode, if a "layout" value is outside its range, if a font lacks one of the deck's subsets, a weight
or italic, if a font can't be fetched, or if the spec is malformed. Standard library only.
"""
import asyncio
import hashlib
import json
import os
import html
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # -I leaves this dir off sys.path
from fetch_font import FontError, fetch_font  # noqa: E402

MIN_CONTRAST = 4.5
SYSTEM = '-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
MODES = ("light", "night")
KEYS = ("bg", "text", "accent", "rule")
LAYOUT_DEFAULTS = {"size": 20, "leading": 1.6, "align": "left", "width": 38}
LAYOUT_RANGES = {"size": (16, 32), "leading": (1.2, 2.0), "width": (20, 48)}
ALIGNS = ("left", "center", "justify")


def luminance(hex_color):
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"bad color {hex_color}")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = out
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check(theme):
    problems = []
    for mode in MODES:
        pal = theme.get(mode) or {}
        missing = [k for k in KEYS if k not in pal]
        if missing:
            problems.append(f"{mode}: missing {', '.join(missing)}")
            continue
        for k in ("text", "accent"):
            r = contrast(pal[k], pal["bg"])
            if r < MIN_CONTRAST:
                problems.append(f"{mode}: {k} on bg is {r:.2f}:1, needs {MIN_CONTRAST}:1")
    t = theme.get("layout") or {}
    for k in set(t) - set(LAYOUT_DEFAULTS):
        problems.append(f"layout: unknown key {k}")
    for k, (lo, hi) in LAYOUT_RANGES.items():
        v = t.get(k, LAYOUT_DEFAULTS[k])
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi:
            problems.append(f"layout: {k} is {v!r}, needs a number from {lo} to {hi}")
    if t.get("align", "left") not in ALIGNS:
        problems.append(f"layout: align is {t['align']!r}, needs one of {', '.join(ALIGNS)}")
    return problems


def layout_settings(theme):
    return dict(LAYOUT_DEFAULTS, **(theme.get("layout") or {}))


def layout_line(theme):
    if not theme.get("layout"):
        return "layout: default"
    t = layout_settings(theme)
    return f"layout: {t['size']}px, line height {t['leading']}, {t['align']}, {t['width']}em"


def font_stack(font, fallback):
    return f'"{font["family"]}", {fallback}' if font else fallback


DEFAULT_WEIGHTS = {"body": [400, 700], "accent": [400]}


def used_fonts(theme):
    """(role, family, weights, italic) for each font the theme names; a family used twice is fetched once."""
    fonts = theme.get("fonts") or {}
    out = []
    for role in ("body", "accent"):
        f = fonts.get(role)
        if f and f.get("family"):
            out.append((role, f["family"], f.get("weights") or DEFAULT_WEIGHTS[role], bool(f.get("italic"))))
    return out


def font_faces(files):
    return "".join(
        f'@font-face {{ font-family: "{f["family"]}"; src: url("{f["filename"]}") format("woff2"); '
        f'font-weight: {f["weight"]}; font-style: {f["style"]}; font-display: swap; '
        + (f'unicode-range: {f["unicode_range"]}; ' if f.get("unicode_range") else "") + "}\n"
        for f in files)


def css(theme, files=()):
    fonts = theme.get("fonts") or {}
    body, accent = fonts.get("body"), fonts.get("accent")
    lt, nt = theme["light"], theme["night"]
    t = layout_settings(theme)
    # a centered card centers the block-level rescued badge too
    badge_margin = "margin: 0 auto .6em" if t["align"] == "center" else "margin-bottom: .6em"
    faces = font_faces(files)
    stages = "".join(
        f'.deck-label[data-deck*="::{n:02d} "]::before {{ content: "{"●" * n} "; }}\n'
        for n in range(1, 10))
    return f"""/* {theme["deck"]} theme. Mood: {theme.get("mood") or "(none given)"}. Built by build_theme.py; edit theme.json, not this. */
{faces}.card {{
  --bg: {lt["bg"]}; --text: {lt["text"]}; --accent: {lt["accent"]}; --rule: {lt["rule"]};
  background: var(--bg); color: var(--text);
  --body-font: {font_stack(body, SYSTEM)}; font-family: var(--body-font);
  font-size: {t["size"]}px; line-height: {t["leading"]}; text-align: {t["align"]};
  max-width: {t["width"]}em; margin: 0 auto; padding: 1.25em;
}}
.card.nightMode, .card.night_mode, .night_mode .card {{
  --bg: {nt["bg"]}; --text: {nt["text"]}; --accent: {nt["accent"]}; --rule: {nt["rule"]};
}}
.deck-label {{ font-family: {font_stack(accent, "var(--body-font)")}; font-size: 14px; color: var(--accent); margin-bottom: 1em; }}
{stages}hr#answer {{ border: 0; border-top: 1px solid var(--rule); margin: 1em 0; }}
.answer b, .answer strong, .cloze {{ color: var(--accent); font-weight: 600; }}
.sentence .hit, .sentence .gap {{ color: var(--accent); font-weight: 700; }}
#word {{ display: none; }}
.hint, .source, .notes {{ font-size: .85em; margin-top: .6em; }}
.source, .notes {{ border-top: 1px solid var(--rule); padding-top: .6em; }}
.no-match {{ border-left: 3px solid var(--accent); padding-left: .5em; }}
.answer[data-tags~="rescued"]::before {{
  content: "rescued"; display: table; font-family: {font_stack(accent, "var(--body-font)")};
  font-size: 12px; color: var(--accent); border: 1px solid var(--accent);
  border-radius: 999px; padding: 0 .6em; {badge_margin};
}}
"""


# the reviewer's note on a badly made card; no template shows it, so it never reaches a card
FEEDBACK = "Feedback"
# where a note's material comes from; every note type the skill creates has it, shown on the back when filled
SOURCE = "Source"
SOURCE_LINE = '{{#Source}}<div class="source">{{Source}}</div>{{/Source}}'
LABEL = '<div class="deck-label" data-deck="{{Deck}}">{{Subdeck}}</div>'


# the vocabulary pair: a word lives in one of the two at a time, and is promoted by changing its note
# type, so Production's first card must stay the same template as Recognition's only card
VOCAB_FIELDS = ["Lemma", "Word", "Sentence", "Definition", SOURCE, "Notes"]
_SCRIPT = os.path.join(os.path.dirname(os.path.realpath(__file__)), "vocab.js")


def _sentence(mode=""):
    attr = f' data-mode="{mode}"' if mode else ""
    return f'<div id="sentence" class="question sentence"{attr}>{{{{Sentence}}}}</div>\n<div id="word">{{{{text:Word}}}}</div>'


def vocab_models(theme, stylesheet, script):
    deck = theme["deck"]
    tag = f"<script>\n{script}</script>"
    details = ("<hr id=\"answer\" />\n<div class=\"answer\" data-tags=\"{{Tags}}\">{{Definition}}</div>\n"
               + SOURCE_LINE + "\n"
               "{{#Notes}}<div class=\"notes\">{{Notes}}</div>{{/Notes}}")
    recognition = {"Name": "Recognition", "Front": LABEL + "\n" + _sentence() + "\n" + tag,
                   "Back": "{{FrontSide}}\n" + details}
    production = {"Name": "Production",
                  "Front": LABEL + "\n" + _sentence("production") + "\n<div class=\"hint\">{{Hint}}</div>\n" + tag,
                  # never {{FrontSide}}: it would carry the blanked sentence over and hide the answer
                  "Back": LABEL + "\n" + _sentence() + "\n" + tag + "\n" + details}
    return [
        {"model_name": f"{deck} · Recognition", "in_order_fields": VOCAB_FIELDS + [FEEDBACK], "is_cloze": False,
         "css": stylesheet, "card_templates": [recognition]},
        {"model_name": f"{deck} · Production", "in_order_fields": VOCAB_FIELDS + ["Hint", FEEDBACK], "is_cloze": False,
         "css": stylesheet, "card_templates": [recognition, production]},
    ]


def _read_script():
    with open(_SCRIPT) as f:
        return f.read()


def models(theme, stylesheet, script=""):
    """script is vocab.js's text, needed when the theme asks for "vocabulary"."""
    deck = theme["deck"]
    vocab = vocab_models(theme, stylesheet, script) if theme.get("vocabulary") else []
    return [
        {"model_name": f"{deck} · Basic", "in_order_fields": ["Front", "Back", SOURCE, FEEDBACK], "is_cloze": False, "css": stylesheet,
         "card_templates": [{"Name": "Card 1",
                             "Front": LABEL + "\n<div class=\"question\">{{Front}}</div>",
                             "Back": "{{FrontSide}}\n<hr id=\"answer\" />\n<div class=\"answer\" data-tags=\"{{Tags}}\">{{Back}}</div>\n" + SOURCE_LINE}]},
        {"model_name": f"{deck} · Cloze", "in_order_fields": ["Text", "Extra", SOURCE, FEEDBACK], "is_cloze": True, "css": stylesheet,
         "card_templates": [{"Name": "Cloze",
                             "Front": LABEL + "\n<div class=\"question\">{{cloze:Text}}</div>",
                             "Back": LABEL + "\n<div class=\"question\">{{cloze:Text}}</div>\n<hr id=\"answer\" />\n<div class=\"answer\" data-tags=\"{{Tags}}\">{{Extra}}</div>\n" + SOURCE_LINE}]},
    ] + vocab


def remote_models(theme, stylesheet, script=""):
    """models() as anki_note_types_create arguments."""
    return [{"name": m["model_name"], "kind": "cloze" if m["is_cloze"] else "standard", "fields": m["in_order_fields"], "css": m["css"],
             "templates": [{"name": t["Name"], "question_format": t["Front"], "answer_format": t["Back"]} for t in m["card_templates"]]}
            for m in models(theme, stylesheet, script)]


def remote_media(f):
    """anki_media_store arguments for one font file: the server downloads it from its pinned jsdelivr url,
    so the file never passes through Claude. The key follows the url, which names an exact version."""
    return {"filename": f["filename"], "url": f["url"], "idempotency_key": "media-" + hashlib.sha256(f["url"].encode()).hexdigest()[:32]}


def preview(theme, stylesheet, sample):
    def render(mode, side):
        cls = "card" + (" nightMode" if mode == "night" else "")
        label = f'<div class="deck-label" data-deck="{theme["deck"]}::{sample["stage"]}">{sample["stage"]}</div>'
        body = label + f'<div class="question">{sample["front"]}</div>'
        if side == "back":
            body += f'<hr id="answer" /><div class="answer" data-tags="{" ".join(sample.get("tags", []))}">{sample["back"]}</div>'
        return f'<div class="{cls}" style="border-radius:12px;margin:8px">{body}</div>'
    cells = "".join(f"<div>{render(m, s)}</div>" for m in MODES for s in ("front", "back"))
    # url("_x.woff2") resolves next to preview.html; copy the font files there to see them
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" /><title>{theme["deck"]} theme</title>
<style>{stylesheet}
body {{ margin: 0; background: #888; }} .grid {{ display: grid; grid-template-columns: 1fr 1fr; }}</style></head>
<body><div class="grid">{cells}</div></body></html>
"""


def compare_page(page, dirs):
    base = os.path.dirname(os.path.abspath(page))
    sections = "".join(
        f'<h2>{html.escape(os.path.basename(os.path.normpath(d)))}</h2>'
        f'<iframe src="{html.escape(os.path.relpath(os.path.join(os.path.abspath(d), "preview.html"), base))}"></iframe>'
        for d in dirs)
    # an iframe per theme keeps each theme's stylesheet from restyling the others
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" /><title>Theme options</title>
<style>body {{ margin: 0 16px; font-family: {SYSTEM}; }}
iframe {{ width: 100%; height: 640px; border: 0; }}</style></head>
<body>{sections}</body></html>
"""


def _read_json(path):
    with open(path) as f:
        return json.load(f)


def _write(path, text):
    with open(path, "w") as f:
        f.write(text)


async def main():
    if len(sys.argv) > 3 and sys.argv[1] == "--compare":
        page, dirs = sys.argv[2], sys.argv[3:]
        await asyncio.to_thread(_write, page, compare_page(page, dirs))
        print(f"wrote {page} comparing {len(dirs)} theme(s)")
        return
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    theme = await asyncio.to_thread(_read_json, sys.argv[1])
    problems = check(theme)
    if problems:
        sys.exit("not legible enough:\n  " + "\n  ".join(problems))
    out = sys.argv[2]
    await asyncio.to_thread(os.makedirs, out, exist_ok=True)
    subsets = theme.get("subsets") or ["latin"]
    wanted = {}
    for _, family, weights, italic in used_fonts(theme):
        w, it = wanted.get(family, (set(), False))
        wanted[family] = (w | set(weights), it or italic)
    try:
        fetched = await asyncio.gather(*(fetch_font(fam, out, subsets, sorted(w), it) for fam, (w, it) in wanted.items()))
    except FontError as e:
        sys.exit(f"font problem: {e}. Pick another family (check it with fetch_font.py --info) or set it to null.")
    files = [f for group in fetched for f in group]
    if any(not f["url"] for f in files):
        sys.exit("font problem: a Fontsource package has no version, so its files have no pinned url")
    media = [remote_media(f) for f in files]
    stylesheet = css(theme, files)
    script = await asyncio.to_thread(_read_script) if theme.get("vocabulary") else ""
    sample = theme.get("sample") or {"stage": "01 Basics", "front": "Which eval step costs more: inference or scoring?",
                                      "back": "<b>Inference.</b>", "tags": ["rescued"]}
    await asyncio.gather(
        asyncio.to_thread(_write, os.path.join(out, "media.json"), json.dumps(media, indent=1)),
        asyncio.to_thread(_write, os.path.join(out, "theme.css"), stylesheet),
        asyncio.to_thread(_write, os.path.join(out, "models.json"),
                          json.dumps(remote_models(theme, stylesheet, script), ensure_ascii=False, indent=1)),
        asyncio.to_thread(_write, os.path.join(out, "preview.html"), preview(theme, stylesheet, sample)),
    )
    for mode in MODES:
        p = theme[mode]
        print(f"{mode}: text {contrast(p['text'], p['bg']):.1f}:1, accent {contrast(p['accent'], p['bg']):.1f}:1")
    # last, so the layout survives output trimmed with tail
    print(f"wrote theme.css, models.json, preview.html, media.json "
          f"and {len(media)} font file(s) to {out} ({layout_line(theme)})")


if __name__ == "__main__":
    asyncio.run(main())
