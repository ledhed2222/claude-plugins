"""cards.py check: one verdict over lint, close matches and format mix, then the add call."""
import json
import unittest

from cards import add_calls
from fixtures import check_call, plan_lines, raw, run_script

_GOOD = {"deck": "AI Engineering", "stage": "01 Classification metrics", "model": "Basic",
         "fields": {"Front": "Which eval step costs more: inference or scoring?", "Back": "<b>Inference.</b>"},
         "tags": ["aie::evals::cost", "type::contrast", "src::evals"]}


def _check(cards, *flags, pages=None):
    pages = pages if pages is not None else json.dumps(raw("deck_notes"))
    return run_script("cards.py", "check", "cards.json", "pages.json", *flags, files={"cards.json": cards, "pages.json": pages})


class CardsCheckTests(unittest.TestCase):
    def test_clean_batch_prints_the_add_call(self):
        second = dict(_GOOD, fields={"Front": "You raise a classifier's threshold. Which metric usually rises?", "Back": "<b>Precision.</b>"},
                      first=True)
        r = _check([_GOOD, second], "--prefix", "aie")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("mix: 4 notes; most common is", r.stdout)
        [c] = plan_lines(r.stdout)
        self.assertEqual(check_call(c), [])
        self.assertEqual([n["deck"] for n in c["args"]["notes"]], ["AI Engineering::01 Classification metrics"] * 2)
        self.assertEqual([n.get("first") for n in c["args"]["notes"]], [None, True])

    def test_existing_note_is_listed_as_a_match(self):
        r = _check([_GOOD])
        self.assertIn("1.00 note 1795478391691", r.stdout)

    def test_errors_block_the_call(self):
        r = _check([dict(_GOOD, stage="", tags=["type::contrast"])])
        self.assertEqual(r.returncode, 1)
        self.assertIn("no stage chosen", r.stdout)
        self.assertIn("missing src:: tag", r.stdout)
        self.assertNotIn("anki_notes_create_and_queue", r.stdout)

    def test_pages_can_be_concatenated(self):
        page = json.dumps(raw("deck_notes"))
        r = _check([_GOOD], pages=page + "\n" + page)
        self.assertIn("mix: 8 notes", r.stdout)

    def test_deck_summary(self):
        r = _check([_GOOD], pages=json.dumps(raw("summary")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("mix: 4 notes; most common is Basic type::definition at 50%", r.stdout)
        r = _check([dict(_GOOD, fields={"Front": "Plugin Test: what is this deck for?", "Back": "x"})], pages=json.dumps(raw("summary")))
        self.assertIn("1.00 note 1796087099972", r.stdout)

    def test_empty_deck(self):
        r = _check([_GOOD], pages="")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("mix: the deck has no notes yet", r.stdout)

    def test_error_reply_is_refused(self):
        r = _check([_GOOD], pages=json.dumps(raw("unreachable")))
        self.assertIn("a saved reply is an error", r.stderr)

    def test_batches_of_fifty(self):
        calls = add_calls([(i, _GOOD) for i in range(1, 52)])
        self.assertEqual([len(c["args"]["notes"]) for c in calls], [50, 1])


if __name__ == "__main__":
    unittest.main()
