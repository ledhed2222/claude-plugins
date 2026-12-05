import asyncio
import json
import os
import re
import unittest

from files import read_text
from fixtures import check_call
from build_theme import CARD_CSS, check, compare_page, preview, contrast, css, font_faces, layout_line, models, read_types, remote_media, remote_models, used_fonts


async def _load():
    return await asyncio.gather(read_types(), read_text(CARD_CSS))


TYPES, CARD = asyncio.run(_load())
VOCAB_SRC = TYPES["vocabulary"]["files"]["vocab.js"]

GOOD = {
    "deck": "Spanish", "mood": "warm",
    "fonts": {"body": None, "accent": {"family": "Fraunces"}},
    "light": {"bg": "#FBF3E8", "text": "#3B2316", "accent": "#A24A26", "rule": "#E8CDB4"},
    "night": {"bg": "#221A15", "text": "#F3E6D8", "accent": "#F0A07A", "rule": "#4A3A30"},
}




def _css(theme, files=()):
    return css(theme, CARD, files)


_FONT = {"filename": "_fraunces-latin-400.woff2",
         "url": "https://cdn.jsdelivr.net/npm/@fontsource/fraunces@5.2.8/files/fraunces-latin-400-normal.woff2"}


class ThemeTests(unittest.TestCase):
    def test_contrast_extremes(self):
        self.assertAlmostEqual(contrast("#000000", "#FFFFFF"), 21.0, places=1)
        self.assertAlmostEqual(contrast("#777777", "#777777"), 1.0)

    def test_good_theme_passes(self):
        self.assertEqual(check(GOOD), [])

    def test_low_contrast_fails_in_either_mode(self):
        bad = dict(GOOD, night=dict(GOOD["night"], accent="#3A2A20"))
        self.assertTrue(any("night: accent" in p for p in check(bad)))

    def test_missing_key(self):
        bad = dict(GOOD, light={"bg": "#FFFFFF"})
        self.assertTrue(any("missing" in p for p in check(bad)))

    def test_nothing_moves(self):
        self.assertNotIn("animation", _css(dict(GOOD, motion=True)))

    def test_stage_dots_imply_no_total(self):
        out = _css(GOOD)
        self.assertNotIn("○", out)
        self.assertIn("[data-deck*='::03 ']::before {\n  content: '●●● ';", out)
        self.assertIn("[data-deck*='::06 ']::before {\n  content: '●●●●●● ';", out)

    def test_layout_defaults_keep_the_old_layout(self):
        self.assertIn("--size: 20px; --leading: 1.6; --align: left; --width: 38em;", _css(GOOD))

    def test_layout_sets_size_leading_align_width(self):
        roomy = dict(GOOD, layout={"size": 26, "leading": 1.8, "align": "center", "width": 24})
        self.assertEqual(check(roomy), [])
        out = _css(roomy)
        self.assertIn("--size: 26px; --leading: 1.8; --align: center; --width: 24em;", out)
        self.assertIn("--badge-margin: 0 auto .6em", out)

    def test_layout_line_names_default_or_values(self):
        self.assertEqual(layout_line(GOOD), "layout: default")
        self.assertEqual(layout_line(dict(GOOD, layout={"size": 26, "align": "center"})),
                         "layout: 26px, line height 1.6, center, 38em")

    def test_layout_out_of_range_fails(self):
        bad = dict(GOOD, layout={"size": 12, "leading": "1.5", "align": "right", "gap": 2})
        problems = check(bad)
        for k in ("size", "leading", "align", "unknown key gap"):
            self.assertTrue(any(k in p for p in problems), k)

    def test_night_mode(self):
        self.assertIn(".card.nightMode", _css(GOOD))

    def test_card_css_uses_only_properties_the_theme_sets(self):
        out = _css(GOOD)
        for name in set(re.findall(r"var\((--[a-z-]+)", CARD)):
            self.assertIn(f"{name}:", out.split(CARD)[0], name)

    def test_font_faces_carry_unicode_range_weight_style(self):
        files = [{"family": "Literata", "filename": "_literata-cyrillic-700-italic.woff2", "weight": 700,
                  "style": "italic", "unicode_range": "U+0400-045F"}]
        face = font_faces(files)
        self.assertIn('src: url("_literata-cyrillic-700-italic.woff2") format("woff2")', face)
        self.assertIn("font-weight: 700; font-style: italic;", face)
        self.assertIn("unicode-range: U+0400-045F;", face)
        self.assertIn(face, _css(GOOD, files))

    def test_used_fonts_defaults(self):
        self.assertEqual(used_fonts(GOOD), [("accent", "Fraunces", [400], False)])
        both = dict(GOOD, fonts={"body": {"family": "Literata", "italic": True}, "accent": None})
        self.assertEqual(used_fonts(both), [("body", "Literata", [400, 700], True)])
        self.assertEqual(used_fonts(dict(GOOD, fonts=None)), [])

    def test_no_inherit_in_font_lists(self):
        # `inherit` is invalid inside a font-family list and silently drops the declaration
        self.assertNotRegex(_css(GOOD), r"(font-family|-font):[^;]*inherit")
        self.assertIn('--accent-font: "Fraunces", var(--body-font)', _css(GOOD))

    def test_models_keep_stock_fields(self):
        basic, cloze = models(GOOD, "", TYPES)
        self.assertEqual(basic["in_order_fields"], ["Front", "Back", "Source", "Feedback"])
        self.assertEqual(cloze["in_order_fields"], ["Text", "Extra", "Source", "Feedback"])
        self.assertTrue(cloze["is_cloze"])
        self.assertEqual(basic["model_name"], "Spanish · Basic")

    def test_feedback_is_last_and_in_no_template(self):
        for m in models(GOOD, "", TYPES):
            self.assertEqual(m["in_order_fields"][-1], "Feedback")
            for t in m["card_templates"]:
                self.assertNotIn("Feedback", t["Front"] + t["Back"])

    def test_every_type_has_source_shown_only_on_the_back_when_filled(self):
        for m in models(dict(GOOD, extra_types=["vocabulary"]), "", TYPES):
            self.assertIn("Source", m["in_order_fields"], m["model_name"])
            for t in m["card_templates"]:
                self.assertNotIn("{{Source}}", t["Front"])
                self.assertIn("{{#Source}}<div class=\"source\">{{Source}}</div>{{/Source}}", t["Back"])

    def test_no_front_shows_the_answer(self):
        for m in models(GOOD, "", TYPES):
            for t in m["card_templates"]:
                self.assertNotIn("{{Back}}", t["Front"])
                self.assertNotIn("{{Extra}}", t["Front"])

    def test_preview_shows_every_card_of_every_type_in_both_modes(self):
        import html
        theme = dict(GOOD, extra_types=["vocabulary"])
        sample = {"stage": "01 Basics", "front": "¿Qué es?", "back": "<b>Esto.</b>", "tags": ["rescued"]}
        page = preview(theme, "body {}", sample, "", TYPES)
        cards = [(m["model_name"], t["Name"]) for m in models(theme, "", TYPES) for t in m["card_templates"]]
        self.assertEqual(page.count("<h2>"), len(cards))
        self.assertEqual(page.count("<iframe"), 4 * len(cards))
        frames = [html.unescape(f) for f in re.findall(r'srcdoc="([^"]*)"', page)]
        self.assertIn('<body class="card nightMode">', frames[2])
        self.assertIn("¿Qué es?", frames[0])
        self.assertIn('data-tags="rescued"', frames[1])  # the sample's tags reach the Basic back
        # the production front carries its script, which blanks the word when the frame loads
        production_front = frames[-4]
        self.assertIn('data-mode="production"', production_front)
        self.assertIn("<script>", production_front)

    def test_compare_page_frames_each_preview_relative_to_the_page(self):
        page = compare_page("/tmp/themes/compare.html", ["/tmp/themes/literata-paper", "/tmp/themes/lora/"], "")
        self.assertIn('<h2>literata-paper</h2><iframe src="literata-paper/preview.html">', page)
        self.assertIn('<h2>lora</h2><iframe src="lora/preview.html">', page)


class ThemeModelsTests(unittest.TestCase):
    """The note types a theme saves, as create calls, checked against the server's real tool schema."""

    def create_calls(self):
        out = []
        for m in remote_models(GOOD, "body {}", TYPES):
            out += [{"tool": "anki_note_types_change_preview", "args": dict(m, operation="create")},
                    {"tool": "anki_note_types_create", "args": dict(m, confirmation_token="token")}]
        return out

    def test_both_copies_are_created(self):
        names = [c["args"]["name"] for c in self.create_calls() if c["tool"] == "anki_note_types_create"]
        self.assertEqual(names, ["Spanish · Basic", "Spanish · Cloze"])

    def test_restyle_calls_match_the_schema(self):
        """Applying a rebuilt theme's CSS to both of its note types, as themes.md says."""
        calls = []
        for type_id, m in zip((1795478372492, 1795478372496), remote_models(GOOD, "body {}", TYPES)):
            args = {"note_type_id": type_id, "css": m["css"]}  # only the CSS: the server leaves the rest as it is
            calls += [{"tool": "anki_note_types_change_preview", "args": dict(args, operation="update")},
                      {"tool": "anki_note_types_update", "args": dict(args, confirmation_token="token")}]
        self.assertEqual(len(calls), 4)
        self.assertEqual([p for c in calls for p in check_call(c)], [])

    def test_new_deck_setup_takes_the_build_as_it_is(self):
        """charters.md step 8: models.json and media.json go into anki_decks_setup unchanged."""
        call = {"tool": "anki_decks_setup", "args": {
            "name": "Spanish", "charter": "## Scope\n...", "stages": ["01 Sounds"],
            "note_types": remote_models(GOOD, "body {}", TYPES), "media": [remote_media(_FONT)]}}
        self.assertEqual(check_call(call), [])

    def test_media_calls_match_the_schema(self):
        self.assertEqual(check_call({"tool": "anki_media_store", "args": remote_media(_FONT)}), [])

    def test_create_calls_match_the_schema(self):
        calls = self.create_calls()
        self.assertTrue(calls)
        self.assertEqual([p for c in calls for p in check_call(c)], [])

    def test_basic_copy_keeps_stock_fields_and_templates(self):
        basic = next(c["args"] for c in self.create_calls() if "Basic" in c["args"]["name"])
        base = models(GOOD, "body {}", TYPES)[0]
        self.assertEqual((basic["name"], basic["fields"], basic["css"]), (base["model_name"], base["in_order_fields"], base["css"]))
        self.assertEqual([(t["question_format"], t["answer_format"]) for t in basic["templates"]],
                         [(t["Front"], t["Back"]) for t in base["card_templates"]])

    def test_media_is_a_pinned_url_keyed_on_it(self):
        args = remote_media(_FONT)
        self.assertEqual(set(args), {"filename", "url", "idempotency_key"})
        self.assertRegex(args["url"], r"^https://cdn\.jsdelivr\.net/npm/@fontsource/fraunces@\d+\.\d+\.\d+/files/")
        other = remote_media(dict(_FONT, url=_FONT["url"].replace("5.2.8", "5.2.9")))
        self.assertNotEqual(args["idempotency_key"], other["idempotency_key"])
        self.assertEqual(args, remote_media(_FONT))

    def test_cloze_copy_is_created_as_cloze(self):
        kinds = {m["name"]: m["kind"] for m in remote_models(GOOD, "", TYPES)}
        self.assertEqual(kinds, {"Spanish · Basic": "standard", "Spanish · Cloze": "cloze"})

    def test_cloze_copy_has_one_cloze_template(self):
        """anki-notes-mcp-server refuses a cloze type without exactly one template using {{cloze:<field>}}."""
        cloze = next(m for m in remote_models(GOOD, "", TYPES) if m["kind"] == "cloze")
        self.assertEqual(len(cloze["templates"]), 1)
        # the literal form only (anki-notes-mcp-server#30): a filter chain like {{text:cloze:Text}} is refused
        named = re.findall(r"\{\{cloze:([^}:]+)\}\}", cloze["templates"][0]["question_format"])
        self.assertTrue(named)
        self.assertTrue(set(named) <= set(cloze["fields"]))
        self.assertNotRegex(cloze["templates"][0]["question_format"], r"\{\{[^}]*:cloze:")


if __name__ == "__main__":
    unittest.main()


class VocabularyTests(unittest.TestCase):
    """The recognition/production pair: each test guards a failure that would be silent on the card."""

    VOCAB = dict(GOOD, extra_types=["vocabulary"])
    SCRIPT = "(function () {})()\n"
    # a stand-in script, so a check for template markup can't match the script's own comments
    STUB = dict(TYPES, vocabulary=dict(TYPES["vocabulary"], files=dict(TYPES["vocabulary"]["files"], **{"vocab.js": SCRIPT})))

    def pair(self):
        rec, prod = models(self.VOCAB, "", self.STUB)[2:]
        return rec, prod

    def test_only_built_when_asked(self):
        self.assertEqual(len(models(GOOD, "", TYPES)), 2)
        self.assertEqual([m["model_name"] for m in self.pair()], ["Spanish · Vocab Recognition", "Spanish · Vocab Production"])

    def test_production_first_card_is_recognitions_card(self):
        """Promotion is a note type change: cards map by template name, then position, so the
        recognition card keeps its scheduling only if Production's first card is the same template."""
        rec, prod = self.pair()
        self.assertEqual([t["Name"] for t in prod["card_templates"]], ["Recognition", "Production"])
        self.assertEqual(prod["card_templates"][0], rec["card_templates"][0])
        self.assertEqual(prod["in_order_fields"], rec["in_order_fields"][:-2] + ["Hint", "Source", "Feedback"])

    def test_dictionary_form_is_the_first_field(self):
        """Anki's duplicate check and sort field run on the first field."""
        for m in self.pair():
            self.assertEqual(m["in_order_fields"][0], "Dictionary form")

    def test_production_back_never_uses_frontside(self):
        back = self.pair()[1]["card_templates"][1]["Back"]
        self.assertNotIn("{{FrontSide}}", back)
        self.assertNotIn("data-mode", back)

    def test_script_is_inlined_on_every_vocab_side(self):
        """The template files load vocab.js by src for linting; Anki has no such file, so the build inlines it."""
        for m in self.pair():
            for t in m["card_templates"]:
                for side in (t["Front"], t["Back"]):
                    self.assertNotIn('src="vocab.js"', side)
                    self.assertEqual(side.count("<script>"), side.count(self.SCRIPT))
        self.assertIn(self.SCRIPT, self.pair()[1]["card_templates"][1]["Back"])

    def test_only_the_production_front_blanks(self):
        rec, prod = self.pair()
        sides = [(t["Name"], side, t[side]) for t in prod["card_templates"] for side in ("Front", "Back")]
        blanking = [(n, s) for n, s, html in sides if 'data-mode="production"' in html]
        self.assertEqual(blanking, [("Production", "Front")])

    def test_every_front_carries_the_script_and_reads_the_word_as_text(self):
        for m in self.pair():
            for t in m["card_templates"]:
                self.assertIn(self.SCRIPT, t["Front"])
                self.assertIn("{{text:Word}}", t["Front"])
                self.assertNotIn("{{Definition}}", t["Front"])

    def test_cards_map_one_to_one_onto_the_spanish_types(self):
        """Moving the old ES Reconocimiento and ES Producción notes onto the pair keeps every card:
        Change Note Type maps cards by position, so each old type needs as many templates, in the same roles."""
        fixtures = os.path.join(os.path.dirname(__file__), "..", "..", "..", "evals", "mocks", "anki", "fixtures", "note_types")
        old = []
        for i in (1700000000103, 1700000000104):
            with open(os.path.join(fixtures, f"{i}.json")) as f:
                old.append(json.load(f))
        for before, after in zip(old, self.pair()):
            self.assertEqual(len(before["templates"]), len(after["card_templates"]), after["model_name"])
            # every old field has a home on the new type, so the field map drops nothing
            self.assertEqual(len(before["fields"]), len([f for f in after["in_order_fields"] if f != "Feedback"]))

    def test_create_calls_match_the_schema(self):
        calls = [{"tool": "anki_note_types_create", "args": dict(m, confirmation_token="token")}
                 for m in remote_models(self.VOCAB, "", self.STUB)]
        self.assertEqual([p for c in calls for p in check_call(c)], [])


class VocabScriptTests(unittest.TestCase):
    """Static checks on vocab.js for what jsdom can't catch: AnkiMobile's WKWebView and re-runs."""

    def setUp(self):
        self.code = "\n".join(l for l in VOCAB_SRC.splitlines() if not l.lstrip().startswith("//")).strip()

    def test_wrapped_in_an_iife(self):
        self.assertTrue(self.code.startswith(";(function () {") and self.code.endswith("})()"))

    def test_no_lookbehind_no_word_boundary_no_innerhtml(self):
        self.assertNotRegex(self.code, r"\(\?<[=!]")
        self.assertNotIn("\\b", self.code)
        self.assertNotIn("innerHTML", self.code)
