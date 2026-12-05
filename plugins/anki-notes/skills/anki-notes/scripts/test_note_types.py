"""Contract tests over every folder under note_types/: a new folder is covered with no new test code."""
import asyncio
import json
import os
import re
import unittest

from build_theme import FEEDBACK, NOTE_TYPES, SOURCE, extra_type_ids, models, read_types
from charter import theme_kinds
from lint_cards import lint, read_extra
from render_note import check as render_check

TYPES = asyncio.run(read_types())
_ALL = {"deck": "Test", "extra_types": extra_type_ids(TYPES)}
_SKILL = os.path.dirname(NOTE_TYPES)
_FIXTURES = os.path.join(_SKILL, "..", "..", "evals", "mocks", "anki", "fixtures", "note_types")
# nt-old-type-source's theme, built before Source existed, on purpose
_OLD_BUILDS = {"1700000000115.json", "1700000000116.json"}


def _built():
    """{type name: model} for every type of every folder."""
    return {m["model_name"].split(" · ", 1)[1]: m for m in models(_ALL, "", TYPES)}


class NoteTypeFolderTests(unittest.TestCase):
    def test_every_folder_has_a_manifest_sides_and_a_sample(self):
        self.assertIn("vocabulary", TYPES)
        for i, t in TYPES.items():
            manifest = t["type"]
            self.assertTrue(manifest.get("when"), i)
            self.assertEqual(set(t.get("sample", {})), set(manifest["types"]), f"{i}: sample.json needs one note per type")
            for name, spec in manifest["types"].items():
                self.assertTrue(set(spec.get("required", [])) <= set(spec["fields"]), f"{i}: {name}")
                for prefix in spec["cards"].values():
                    for side in ("front", "back"):
                        self.assertIn(f"{prefix}.{side}.html", t["files"], f"{i}: {name}")

    def test_extra_types_have_a_guide(self):
        for i in extra_type_ids(TYPES):
            self.assertTrue(os.path.isfile(os.path.join(NOTE_TYPES, i, "guide.md")), i)

    def test_type_names_are_unique(self):
        names = theme_kinds(TYPES)
        self.assertEqual(len(names), len(set(names)))

    def test_every_type_builds_with_its_own_fields_then_source_and_feedback(self):
        built = _built()
        self.assertEqual(set(built), set(theme_kinds(TYPES)))
        for t in TYPES.values():
            for name, spec in t["type"]["types"].items():
                self.assertFalse({SOURCE, FEEDBACK} & set(spec["fields"]), f"{name}: the build appends Source and Feedback")
                self.assertEqual(built[name]["in_order_fields"], spec["fields"] + [SOURCE, FEEDBACK], name)

    def test_scripts_are_inlined(self):
        for name, m in _built().items():
            for c in m["card_templates"]:
                self.assertNotRegex(c["Front"] + c["Back"], r"<script src=", name)

    def test_samples_render_without_leaks(self):
        """No front shows its answer, and no back reuses {{FrontSide}} under a front a script hides."""
        built = _built()
        for t in TYPES.values():
            for name, note in t["sample"].items():
                templates = {c["Name"]: {"Front": c["Front"], "Back": c["Back"]} for c in built[name]["card_templates"]}
                findings, _ = render_check(templates, note, new=True)
                self.assertEqual([f for f in findings if f[0] == "error"], [], name)

    def test_samples_pass_the_lint(self):
        extra = asyncio.run(read_extra())
        tags = ["t::x", "type::definition", "src::test"]
        for t in TYPES.values():
            for name, note in t["sample"].items():
                findings = lint({"model": f"Test · {name}", "fields": note, "tags": tags}, extra=extra)
                self.assertEqual([f for f in findings if f[0] == "error"], [], name)

    def test_a_folders_own_check_runs(self):
        extra = asyncio.run(read_extra())
        bad = dict(TYPES["vocabulary"]["sample"]["Vocab Recognition"], Word="dar")
        self.assertEqual(lint({"model": "Test · Vocab Recognition", "fields": bad, "tags": ["t::x", "type::definition", "src::test"]}, extra=extra),
                         [("error", "word-not-in-sentence: dar not found in the Sentence")])

    def test_promotion_pairs_share_their_first_card(self):
        """Promotion is a note type change: cards map by template name, then position, so the first card
        keeps its scheduling only if both types' first card is the same template."""
        built = _built()
        for i, t in TYPES.items():
            pair = t["type"].get("promotion")
            if pair:
                low, high = (built[n]["card_templates"] for n in pair)
                self.assertEqual(high[0], low[0], i)

    def test_mock_fixtures_match_the_build(self):
        """The evals' theme note types have the fields and cards the build makes, so mocks can't drift."""
        built = _built()
        seen = set()
        for f in sorted(os.listdir(_FIXTURES)):
            with open(os.path.join(_FIXTURES, f)) as fh:
                fixture = json.load(fh)
            kind = fixture["name"].split(" · ", 1)[-1]
            if " · " in fixture["name"] and kind in built and f not in _OLD_BUILDS:
                seen.add(kind)
                self.assertEqual([x["name"] for x in fixture["fields"]], built[kind]["in_order_fields"], fixture["name"])
                self.assertEqual([t["name"] for t in fixture["templates"]], [c["Name"] for c in built[kind]["card_templates"]], fixture["name"])
        self.assertIn("Vocab Production", seen)

    def test_charters_index_lists_each_extra_type(self):
        """charters.md's index of extra types matches the folders, so Claude sees what exists without reading every guide."""
        with open(os.path.join(_SKILL, "charters.md")) as f:
            text = f.read()
        listed = re.findall(r"^\s*- `([a-z0-9-]+)`: ", text, re.M)
        self.assertEqual(sorted(listed), sorted(extra_type_ids(TYPES)))
        for i in extra_type_ids(TYPES):
            self.assertIn(f"- `{i}`: {TYPES[i]['type']['when']}. Read `note_types/{i}/guide.md`", text, i)


if __name__ == "__main__":
    unittest.main()
