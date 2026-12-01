"""replies.py reads the server's saved replies (fixtures: testdata/, see fixtures.py)."""
import asyncio
import json
import os
import tempfile
import unittest

from fixtures import deck_notes, load, raw
from replies import ReplyError, card_ids, decks, description, error_code, first_field, key, notes, parse, read, templates, unwrap

# the fixture collection the replies describe
_DECKS = ["AI Engineering", "AI Engineering::01 Classification metrics", "Default"]
_SEARCH = [(1795478372709, "What is <b>recall</b>?"), (1795478391691, "Which eval step costs more: inference or scoring?"),
           (1795478391692, "Precision {{c1::rises}}, recall {{c2::falls}}"), (1795478708394, "What does a binary classifier do?")]
_DECK_NOTES = [(1795478372709, "Basic", ["to-delete"]), (1795478391691, "Basic", ["ai::evals", "type::contrast"]),
               (1795478391692, "Cloze", ["ai::metrics"]), (1795478708394, "Basic", ["aie::metrics::basics", "src::metrics", "type::definition"])]
_TEMPLATES = {"Card 1": {"Front": "{{Front}}", "Back": "{{FrontSide}}\n\n<hr id=answer>\n\n{{Back}}"}}
_CARDS = {1795478372709: [1795478372709], 1795478391691: [1795478391691], 1795478391692: [1795478391692, 1795478391693],
          1795478708394: [1795478708394]}


class UnwrapTests(unittest.TestCase):
    def test_bare_payload_passes_through(self):
        self.assertEqual(unwrap({"decks": []}), {"decks": []})

    def test_mcp_tool_result(self):
        self.assertEqual(unwrap({"content": [{"type": "text", "text": '{"a": 1}'}], "isError": False}), {"a": 1})
        self.assertEqual(unwrap({"content": [], "structuredContent": {"a": 2}}), {"a": 2})
        self.assertEqual(unwrap({"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": "{}"}]}}), {})

    def test_key_is_stable_distinct_and_short(self):
        self.assertEqual(key("add", "D", {"Front": "Q"}), key("add", "D", {"Front": "Q"}))
        self.assertNotEqual(key("add", "D", {"Front": "Q"}), key("add", "D", {"Front": "R"}))
        self.assertLessEqual(len(key("x")), 128)  # anki-sync-mcp's idempotency_key limit


class ReadsTests(unittest.TestCase):
    def test_decks(self):
        found = decks([load("decks")])
        self.assertEqual(sorted(found), _DECKS)
        self.assertTrue(all(isinstance(i, int) for i in found.values()))

    def test_charter(self):
        self.assertEqual(description(load("charter")), ("AI Engineering", "Charter text"))

    def test_search_first_fields(self):
        self.assertEqual([(n["id"], first_field(n)) for n in notes([load("search")])], _SEARCH)

    def test_deck_notes_models_and_tags(self):
        self.assertEqual([(n["id"], n["model"], n["tags"]) for n in deck_notes()], _DECK_NOTES)

    def test_full_note(self):
        [row] = notes([load("notes_full")])
        self.assertEqual((row["id"], row["model"], row["fields"]), (1795478372709, "Basic", {"Front": "What is <b>recall</b>?", "Back": "x"}))

    def test_templates(self):
        self.assertEqual(templates(load("templates")), _TEMPLATES)

    def test_card_ids(self):
        self.assertEqual(card_ids([load("card_ids")]), _CARDS)

    def test_unreachable_is_an_error(self):
        with self.assertRaises(ReplyError):
            load("unreachable")

    def test_full_search_items_read_like_notes_get(self):
        """include_fields: each item is exactly anki_notes_get's note, so they normalize the same."""
        [full] = [n for n in notes([load("deck_notes")]) if n["id"] == 1795478372709]
        self.assertEqual(full["model"], "Basic")
        recorded = notes([load("search_full")])
        self.assertEqual([list(n["fields"]) for n in recorded], [["Front", "Back"], ["Front", "Back"], ["Text", "Back Extra"]])
        self.assertEqual([n["model"] for n in recorded], ["Basic", "Basic", "Cloze"])

    def test_trimmed_page_says_where_the_next_one_starts(self):
        """A page cut to fit the response limit returns limit = its item count, so offset + limit is the next page."""
        page = load("search_trimmed")
        self.assertTrue(page["has_more"])
        self.assertEqual(page["limit"], len(page["items"]))
        self.assertLess(page["offset"] + page["limit"], page["total"])

    def test_batch_duplicate_is_a_result_naming_the_note(self):
        [res] = load("add_duplicate")["result"]["notes"]
        self.assertEqual((res["status"], res["duplicate_of"]), ("duplicate", 1795478708394))

    def test_single_create_duplicate_is_a_tool_error(self):
        with self.assertRaisesRegex(ReplyError, "DUPLICATE_NOTE"):
            load("note_duplicate")

    def test_batch_card_ids_skip_duplicates(self):
        receipt = load("add_mixed")
        created = receipt["result"]["notes"][0]
        self.assertEqual(card_ids([receipt]), {created["note_id"]: created["card_ids"]})

    def test_error_codes(self):
        for op, code in (("note_duplicate", "DUPLICATE_NOTE"), ("note_type_manual_change", "MANUAL_CHANGE_REQUIRED"),
                         ("auth_error", "AUTHENTICATION_FAILED"), ("media_sync_in_progress", "MEDIA_SYNC_IN_PROGRESS")):
            with self.assertRaises(ReplyError) as e:
                load(op)
            self.assertEqual(error_code(e.exception)[0], code, op)

    def test_media_sync_in_progress_carries_counts(self):
        with self.assertRaises(ReplyError) as e:
            load("media_sync_in_progress")
        media = error_code(e.exception)[1]["media_sync"]
        self.assertTrue(media["in_progress"])
        self.assertIn("175", media["added"])  # Anki's progress text: "Added: <up>↑ <down>↓"

    def test_manual_change_carries_steps(self):
        with self.assertRaises(ReplyError) as e:
            load("note_type_manual_change")
        self.assertTrue(error_code(e.exception)[1]["steps"])

    def test_css_only_update_receipt(self):
        """Recorded: a preview and update sending only css (anki-sync-mcp#33)."""
        preview, update = load("note_type_preview"), load("note_type_updated")
        self.assertFalse(preview["impact"]["full_sync_required"])
        self.assertTrue(preview["confirmation_token"])
        self.assertEqual(update["result"]["id"], preview["impact"]["note_type_id"])

    def test_queue_receipt_reads_created_and_duplicate(self):
        """Recorded: anki_notes_create_and_queue with one new note and one duplicate."""
        receipt = load("queue_mixed")
        created, duplicate = receipt["result"]["notes"]
        self.assertEqual(card_ids([receipt]), {created["note_id"]: created["card_ids"]})
        self.assertEqual((duplicate["status"], duplicate["created"]), ("duplicate", False))
        self.assertTrue(receipt["remote_synced"])
        self.assertEqual(receipt["result"]["decks_created"], [])

    def test_create_receipt_carries_card_ids(self):
        created = load("note_created")["result"]
        self.assertEqual(card_ids([load("note_created")]), {created["note_id"]: created["card_ids"]})


class ParseTests(unittest.TestCase):
    def test_reads_several_replies_from_one_file(self):
        page = json.dumps(raw("search"))
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write(page + page + "\n\n" + page)
        try:
            payloads = asyncio.run(read([f.name]))
        finally:
            os.unlink(f.name)
        self.assertEqual(len(payloads), 3)
        self.assertEqual(len(notes(payloads)), 3 * len(_SEARCH))

    def test_parse_empty(self):
        self.assertEqual(parse("  \n"), [])


if __name__ == "__main__":
    unittest.main()
