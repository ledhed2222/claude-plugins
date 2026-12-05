"""The fixtures, the tools named in the skill and the calls scripts plan all match the server's real tool list."""
import json
import re
import unittest

from fixtures import DATA, HERE, OPERATIONS, check_args, load, tools
from replies import ReplyError

_SKILL_DIR = HERE.parent


class FixtureTests(unittest.TestCase):
    def test_every_fixture_is_listed(self):
        on_disk = {p.stem for p in DATA.glob("*.json")} - {"operations"}
        self.assertEqual(on_disk ^ set(OPERATIONS), set(), "fixtures and operations.json disagree")

    def test_fixture_tools_exist(self):
        self.assertEqual(sorted(set(OPERATIONS.values()) - set(tools())), [])

    def test_recorded_replies_have_the_mock_shapes(self):
        """Each recorded success has the keys the eval mocks are checked against, so the mocks follow real replies."""
        shapes = json.loads((HERE.parents[2] / "evals" / "mocks" / "anki" / "_shapes.json").read_text())
        for op, tool in OPERATIONS.items():
            try:
                payload = load(op)
            except ReplyError:
                continue
            if tool in shapes and isinstance(payload, dict):
                missing = set(shapes[tool]["keys"]) - set(payload)
                self.assertEqual(missing, set(), f"{op}.json ({tool}) lacks {sorted(missing)}")


class ToolNameTests(unittest.TestCase):
    def test_skill_names_real_tools(self):
        """Every `anki_*` tool named in SKILL.md or a guide next to it is one the server has."""
        known = set(tools())
        for f in sorted([*_SKILL_DIR.glob("*.md"), *_SKILL_DIR.glob("note_types/*/guide.md")]):
            for name in set(re.findall(r"`(anki_[a-z_]*[a-z])`", f.read_text())):
                self.assertIn(name, known, f"{f.name} names {name}")

    def test_scripts_only_call_real_tools(self):
        for f in sorted(HERE.glob("*.py")):
            if f.name.startswith("test_"):
                continue
            for name in re.findall(r'call\("([a-z_]+)"', f.read_text()):
                self.assertIn(name, set(tools()), f"{f.name} calls {name}")


class SchemaCheckTests(unittest.TestCase):
    """check_call is what every planner test leans on, so test the checker itself."""

    def test_catches_missing_unknown_and_mistyped(self):
        schema = tools()["anki_notes_create"]["inputSchema"]
        self.assertEqual(check_args({"deck_id": 1, "note_type_id": 2, "fields": {"Front": "Q"}}, schema), [])
        self.assertIn("missing required 'fields'", check_args({"deck_id": 1, "note_type_id": 2}, schema))
        self.assertIn("unknown argument 'deck_name'", check_args({"deck_id": 1, "note_type_id": 2, "fields": {}, "deck_name": "x"}, schema))
        self.assertTrue(any("deck_id" in p for p in check_args({"deck_id": "AI", "note_type_id": 2, "fields": {}}, schema)))
        search = tools()["anki_cards_search"]["inputSchema"]
        self.assertEqual(check_args({"query": "nid:1", "limit": 100}, search), [])
        self.assertTrue(any("limit" in p for p in check_args({"query": "nid:1", "limit": 1000}, search)))  # over its maximum
        self.assertTrue(any("limit" in p for p in check_args({"query": "nid:1", "limit": 0}, search)))


if __name__ == "__main__":
    unittest.main()
