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
  "extra_types": ["vocabulary"],              // optional: note type folders to build besides Basic and
                                              // Cloze (charters.md lists them), e.g. the vocabulary pair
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
                back when filled) and a last field, Feedback, that no template shows; then
                each extra type's note types, named "<deck> · <type name>", with any
                script their sides load inlined
  theme.css     the stylesheet (also inside models.json)
  preview.html  every card of every note type built, front and back, in light and night mode: the
                sample on Basic, each other type's sample note (note_types/<id>/sample.json)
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
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # -I leaves this dir off sys.path
from fetch_font import FontError, fetch_font  # noqa: E402
from files import read_json, read_text, write_text  # noqa: E402
from render_note import render_card  # noqa: E402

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


_HERE = os.path.dirname(os.path.realpath(__file__))
# one folder per note type (see the plugin's CLAUDE.md), and card.css, every theme's rules for all of them
NOTE_TYPES = os.path.join(os.path.dirname(_HERE), "note_types")
CARD_CSS = os.path.join(NOTE_TYPES, "card.css")
# the stylesheets of the pages build_theme.py writes
PREVIEW_CSS, COMPARE_CSS = (os.path.join(_HERE, "pages", n) for n in ("preview.css", "compare.css"))


def css(theme, card, files=()):
    """The theme's stylesheet: its font files and values as custom properties, then card (card.css's text)."""
    fonts = theme.get("fonts") or {}
    body, accent = fonts.get("body"), fonts.get("accent")
    lt, nt = theme["light"], theme["night"]
    t = layout_settings(theme)
    # a centered card centers the block-level rescued badge too
    badge_margin = "0 auto .6em" if t["align"] == "center" else "0 0 .6em"
    return f"""/* {theme["deck"]} theme. Mood: {theme.get("mood") or "(none given)"}. Built by build_theme.py; edit theme.json, not this. */
{font_faces(files)}:root {{
  --bg: {lt["bg"]}; --text: {lt["text"]}; --accent: {lt["accent"]}; --rule: {lt["rule"]};
  --body-font: {font_stack(body, SYSTEM)}; --accent-font: {font_stack(accent, "var(--body-font)")};
  --size: {t["size"]}px; --leading: {t["leading"]}; --align: {t["align"]}; --width: {t["width"]}em;
  --badge-margin: {badge_margin};
}}

{card}
.card.nightMode, .card.night_mode, .night_mode .card {{
  --bg: {nt["bg"]}; --text: {nt["text"]}; --accent: {nt["accent"]}; --rule: {nt["rule"]};
}}
"""


# the only fields every note type has, after its own (each type.json's fields): where a note's material
# comes from, shown on the back when filled, then the reviewer's note on a badly made card, in no template
SOURCE = "Source"
FEEDBACK = "Feedback"
# a card side loads its folder's script by src, for the linters; Anki has no such file, so the build inlines it
_SCRIPT_TAG = re.compile(r'<script src="([\w.-]+\.js)"></script>')


def _folder_files():
    return {d: sorted(n for n in os.listdir(os.path.join(NOTE_TYPES, d)) if n.endswith((".html", ".json", ".js")))
            for d in sorted(os.listdir(NOTE_TYPES)) if os.path.isfile(os.path.join(NOTE_TYPES, d, "type.json"))}


async def read_types():
    """Every note type folder, by id: {"vocabulary": {"type": type.json, "sample": sample.json,
    "files": {"recognition.front.html": text, "vocab.js": text, ...}}, ...}."""
    folders = await asyncio.to_thread(_folder_files)
    paths = [(d, n) for d, names in folders.items() for n in names]
    texts = await asyncio.gather(*(read_text(os.path.join(NOTE_TYPES, d, n)) for d, n in paths))
    out = {d: {"files": {}} for d in folders}
    for (d, n), t in zip(paths, texts):
        if n in ("type.json", "sample.json"):
            out[d][n[:-5]] = json.loads(t)
        else:
            out[d]["files"][n] = t.rstrip("\n") if n.endswith(".html") else t
    return out


def extra_type_ids(types):
    return [i for i, t in types.items() if not t["type"].get("always")]


def _side(folder, name):
    return _SCRIPT_TAG.sub(lambda m: f"<script>\n{folder['files'][m.group(1)]}</script>", folder["files"][name])


def models(theme, stylesheet, types):
    """types is read_types()'s result. Builds the always-built types, then those in the theme's "extra_types"."""
    deck = theme["deck"]
    wanted = set(theme.get("extra_types") or [])
    return [
        {"model_name": f"{deck} · {name}", "in_order_fields": spec["fields"] + [SOURCE, FEEDBACK],
         "is_cloze": bool(spec.get("cloze")), "css": stylesheet,
         "card_templates": [{"Name": card, "Front": _side(folder, f"{prefix}.front.html"), "Back": _side(folder, f"{prefix}.back.html")}
                            for card, prefix in spec["cards"].items()]}
        for i, folder in types.items() if folder["type"].get("always") or i in wanted
        for name, spec in folder["type"]["types"].items()
    ]


def remote_models(theme, stylesheet, types):
    """models() as anki_note_types_create arguments."""
    return [{"name": m["model_name"], "kind": "cloze" if m["is_cloze"] else "standard", "fields": m["in_order_fields"], "css": m["css"],
             "templates": [{"name": t["Name"], "question_format": t["Front"], "answer_format": t["Back"]} for t in m["card_templates"]]}
            for m in models(theme, stylesheet, types)]


def remote_media(f):
    """anki_media_store arguments for one font file: the server downloads it from its pinned jsdelivr url,
    so the file never passes through Claude. The key follows the url, which names an exact version."""
    return {"filename": f["filename"], "url": f["url"], "idempotency_key": "media-" + hashlib.sha256(f["url"].encode()).hexdigest()[:32]}


def _preview_notes(theme, types, sample):
    """{type name: the note preview.html shows}: the theme's sample on Basic, each other type's sample.json."""
    notes = {name: n for t in types.values() for name, n in t["sample"].items()}
    notes["Basic"] = dict(notes["Basic"], Front=sample["front"], Back=sample["back"])
    return notes


def preview(theme, stylesheet, sample, page_css, types):
    """Every card of every note type the theme builds, front and back, in light and night mode. Each side is
    its own document, as in Anki, so a template's script runs on it alone."""
    stage = sample["stage"]
    notes = _preview_notes(theme, types, sample)
    sections = []
    for m in models(theme, stylesheet, types):
        name = m["model_name"].split(" · ", 1)[1]
        note = dict(notes[name], Deck=f'{theme["deck"]}::{stage}', Subdeck=stage,
                    Tags=" ".join(sample.get("tags", [])) if name == "Basic" else "")
        for t in m["card_templates"]:
            sides = render_card(t["Front"], t["Back"], note, 1 if m["is_cloze"] else None)
            cells = "".join(
                f'<iframe title="{mode} {side}" srcdoc="{html.escape(_card_doc(stylesheet, body, mode)).replace(chr(10), "&#10;")}"></iframe>'
                for mode in MODES for side, body in zip(("front", "back"), sides))
            sections.append(f'<h2>{html.escape(m["model_name"])}: {html.escape(t["Name"])}</h2><div class="grid">{cells}</div>')
    # url("_x.woff2") resolves next to preview.html, the frames' base too; copy the font files there to see them
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" /><title>{html.escape(theme["deck"])} theme</title>
<style>{page_css}</style></head>
<body>{"".join(sections)}
<script>
for (const f of document.querySelectorAll('iframe')) {{
  const fit = () => {{ f.style.height = f.contentDocument.documentElement.scrollHeight + 'px' }}
  f.addEventListener('load', fit)
  if (f.contentDocument && f.contentDocument.readyState === 'complete') fit()
}}
</script></body></html>
"""


def _card_doc(stylesheet, body, mode):
    """One card side as its own page, with Anki's classes on body."""
    cls = "card" + (" nightMode" if mode == "night" else "")
    return f'<!DOCTYPE html><html><head><meta charset="utf-8" /><style>{stylesheet}</style></head><body class="{cls}">{body}</body></html>'


def compare_page(page, dirs, page_css):
    base = os.path.dirname(os.path.abspath(page))
    sections = "".join(
        f'<h2>{html.escape(os.path.basename(os.path.normpath(d)))}</h2>'
        f'<iframe src="{html.escape(os.path.relpath(os.path.join(os.path.abspath(d), "preview.html"), base))}"></iframe>'
        for d in dirs)
    # an iframe per theme keeps each theme's stylesheet from restyling the others
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8" /><title>Theme options</title>
<style>{page_css}</style></head>
<body>{sections}</body></html>
"""


async def main():
    if len(sys.argv) > 3 and sys.argv[1] == "--compare":
        page, dirs = sys.argv[2], sys.argv[3:]
        await write_text(page, compare_page(page, dirs, await read_text(COMPARE_CSS)))
        print(f"wrote {page} comparing {len(dirs)} theme(s)")
        return
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    theme = await read_json(sys.argv[1])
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
    card, page_css, types = await asyncio.gather(read_text(CARD_CSS), read_text(PREVIEW_CSS), read_types())
    unknown = set(theme.get("extra_types") or []) - set(extra_type_ids(types))
    if unknown:
        sys.exit(f"unknown extra_types {sorted(unknown)}; the extra types are {extra_type_ids(types)}")
    stylesheet = css(theme, card, files)
    sample = theme.get("sample") or {"stage": "01 Basics", "front": "Which eval step costs more: inference or scoring?",
                                      "back": "<b>Inference.</b>", "tags": ["rescued"]}
    await asyncio.gather(
        write_text(os.path.join(out, "media.json"), json.dumps(media, indent=1)),
        write_text(os.path.join(out, "theme.css"), stylesheet),
        write_text(os.path.join(out, "models.json"),
                   json.dumps(remote_models(theme, stylesheet, types), ensure_ascii=False, indent=1)),
        write_text(os.path.join(out, "preview.html"), preview(theme, stylesheet, sample, page_css, types)),
    )
    for mode in MODES:
        p = theme[mode]
        print(f"{mode}: text {contrast(p['text'], p['bg']):.1f}:1, accent {contrast(p['accent'], p['bg']):.1f}:1")
    # last, so the layout survives output trimmed with tail
    print(f"wrote theme.css, models.json, preview.html, media.json "
          f"and {len(media)} font file(s) to {out} ({layout_line(theme)})")


if __name__ == "__main__":
    asyncio.run(main())
