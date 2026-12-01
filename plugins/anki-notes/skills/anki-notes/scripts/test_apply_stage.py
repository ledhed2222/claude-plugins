"""apply_stage.py: plan, record and place through its CLI, every call checked against the server's tool schema."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from apply_stage import _check_items
from fixtures import HERE, check_call, load, plan_lines, raw
from replies import decks

_DECK = "AI Engineering::01 Classification metrics"
_NEW_ID = 1795478708394  # the note id in the add_created fixture
_PLAN = {"deck": _DECK, "tags": ["src::metrics"],
         "items": [{"new": {"model": "Basic", "fields": {"Front": "What does a binary classifier do?", "Back": "Sorts inputs into two classes."}}},
                   {"keep": 1795478391691},
                   {"rewrite": 1795478391692, "fields": {"Text": "Precision {{c1::rises}}, recall {{c2::falls}}"}, "tags": ["rescued"]},
                   {"delete": [1795478372709]}]}


class ApplyStageTests(unittest.TestCase):
    new_note_reply = "note_created"  # apply_stage adds new notes one anki_notes_create at a time

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.plan_path = self.file("plan.json", _PLAN)
        self.ids = ["--decks", self.file("decks.json", raw("decks")),
                    "--note-types", self.file("types.json", raw("note_types"))]

    def file(self, name, content):
        p = os.path.join(self.tmp.name, name)
        with open(p, "w") as f:
            json.dump(content, f)
        return p

    def run_cmd(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-I", str(HERE / "apply_stage.py"), *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def calls(self, *args):
        calls = plan_lines(self.run_cmd(*args).stdout)
        self.assertEqual([p for c in calls for p in check_call(c)], [], "calls don't match the server's tool schemas")
        return calls

    def test_plan_writes_each_item(self):
        tools = [c["tool"] for c in self.calls("plan", self.plan_path, *self.ids)]
        self.assertEqual(tools, ["anki_notes_create", "anki_notes_update_fields", "anki_notes_add_tags", "anki_notes_add_tags"])

    def test_record_then_place_in_study_order(self):
        self.run_cmd("record", self.plan_path, self.file("new.json", raw(self.new_note_reply)))
        with open(self.plan_path + ".applied.json") as f:
            self.assertEqual(json.load(f), {"0": _NEW_ID})
        self.assertNotIn("anki_notes_create", [c["tool"] for c in self.calls("plan", self.plan_path, *self.ids)])

        lookup = self.calls("place", self.plan_path, *self.ids)
        self.assertEqual([c["tool"] for c in lookup], ["anki_cards_search"])
        placed = self.calls("place", self.plan_path, *self.ids, "--cards", self.file("cards.json", raw("card_ids")), "--sync")
        order = [_NEW_ID, 1795478391691, 1795478391692, 1795478391693]  # new, keep, then the rewrite's two cloze cards
        self.assertEqual([c["args"]["card_ids"] for c in placed[:3]], [order] * 3)
        self.assertEqual(placed[-1]["tool"], "anki_sync")

    def test_place_reads_card_ids_from_every_page(self):
        self.run_cmd("record", self.plan_path, self.file("new.json", raw(self.new_note_reply)))
        whole = raw("card_ids")
        half = len(whole["items"]) // 2
        pages = [dict(whole, items=whole["items"][:half]), dict(whole, items=whole["items"][half:])]
        placed = self.calls("place", self.plan_path, *self.ids,
                            "--cards", self.file("p1.json", pages[0]), "--cards", self.file("p2.json", pages[1]))
        self.assertEqual(placed[0]["args"]["card_ids"], [_NEW_ID, 1795478391691, 1795478391692, 1795478391693])
        # both pages in one file read the same
        with open(os.path.join(self.tmp.name, "both.json"), "w") as f:
            f.write(json.dumps(pages[0]) + "\n" + json.dumps(pages[1]))
        placed = self.calls("place", self.plan_path, *self.ids, "--cards", f.name)
        self.assertEqual(placed[0]["args"]["card_ids"], [_NEW_ID, 1795478391691, 1795478391692, 1795478391693])

    def test_place_before_record_is_refused(self):
        r = self.run_cmd("place", self.plan_path, *self.ids, ok=False)
        self.assertIn("record first", r.stderr)

    def test_sync_only_when_a_receipt_says_unsynced(self):
        self.run_cmd("record", self.plan_path, self.file("new.json", raw("note_created")))
        placed = self.calls("place", self.plan_path, *self.ids, "--cards", self.file("cards.json", raw("card_ids")), "--sync")
        self.assertIn("remote_synced: false", placed[-1]["note"])

    def test_writes_carry_ids_and_keys(self):
        calls = self.calls("plan", self.plan_path, *self.ids)
        self.assertEqual(calls[0]["args"]["deck_id"], decks([load("decks")])[_DECK])
        self.assertTrue(all(c["args"].get("idempotency_key") for c in calls))

    def test_missing_deck_is_created_first(self):
        other = self.file("other.json", dict(_PLAN, deck="AI Engineering::02 Eval basics"))
        r = self.run_cmd("plan", other, *self.ids, ok=False)
        self.assertEqual(plan_lines(r.stdout)[0]["tool"], "anki_decks_create")


class CheckItemsTests(unittest.TestCase):
    def test_tags_only_on_rewrite(self):
        _check_items([{"rewrite": 1, "fields": {"Front": "Q?"}, "tags": ["rescued"]}])
        with self.assertRaises(SystemExit):
            _check_items([{"keep": 1, "tags": ["rescued"]}])

    def test_svg_only_through_img(self):
        _check_items([{"rewrite": 1, "fields": {"Back": '<img src="tiers.svg">'}}])
        for item in ({"rewrite": 1, "fields": {"Back": "<svg><script>x()</script></svg>"}},
                     {"new": {"model": "Basic", "fields": {"Front": "Q?", "Back": '<object data="tiers.svg">'}}}):
            with self.assertRaises(SystemExit):
                _check_items([item])


if __name__ == "__main__":
    unittest.main()
