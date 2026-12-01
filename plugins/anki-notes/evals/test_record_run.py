import asyncio
import json
import tempfile
import unittest
from pathlib import Path

from record_run import _description, _run_versions, all_cases, case_versions, check, diff, entry, history_lines


def _run(started, scores, commit="abc", versions=None):
    run = {"started": started, "commit": commit, "claude": "2", "cost_usd": 1.0, "partial": False,
           "arms": "with", "runs_per_case": 3, "scores": scores, "note": ""}
    if versions is not None:
        run["case_versions"] = versions
    return run


class RecordRunTests(unittest.TestCase):
    def test_entry_from_result(self):
        result = {"startedAt": "2026-11-21T00:00:00Z", "claudeVersion": "2.1", "costUsd": 1.234, "partial": True,
                  "cases": [{"name": "a", "runsPerCase": 3, "aggregates": {"score": 0.6666666},
                             "arms": {"with": [{}], "without": []}}]}
        e = entry(result, "abc", "n")
        self.assertEqual((e["scores"], e["arms"], e["cost_usd"], e["partial"]), ({"a": 0.6667}, "with", 1.23, True))
        self.assertEqual(check([e]), [])

    def test_diff_uses_latest_score_per_case(self):
        history = [_run("1", {"a": 0.5, "b": 1.0}, "old"), _run("2", {"a": 1.0}, "rerun")]
        lines = diff(_run("3", {"a": 1.0, "b": 0.5, "c": 1.0}), history)
        self.assertEqual(lines[0], "overall on 2 shared cases: 1.000 -> 0.750; passing 2 -> 1")
        self.assertIn("(was old)", lines[1])
        self.assertTrue(lines[1].lstrip().startswith("b "))
        self.assertIn("c", lines[2])

    def test_changed_cases_are_not_compared(self):
        history = [_run("1", {"a": 0.5, "b": 0.5}, "old", {"a": "v1", "b": "v1"}), _run("2", {"c": 1.0}, "legacy")]
        lines = diff(_run("3", {"a": 1.0, "b": 1.0, "c": 0.0}, versions={"a": "v1", "b": "v2", "c": "v1"}), history)
        self.assertEqual(lines[0], "overall on 1 shared cases: 0.500 -> 1.000; passing 0 -> 1")
        self.assertIn("not compared: 2 case(s)", "\n".join(lines))
        self.assertTrue(any(l.split()[0] == "b" and "was 0.50 at old" in l for l in lines))
        self.assertTrue(any(l.split()[0] == "c" and "legacy" in l for l in lines))  # no version recorded: not compared

    def test_case_versions_hash_real_cases(self):
        v = case_versions(["ask-mode-deck", "no-such-case"])
        self.assertEqual(list(v), ["ask-mode-deck"])
        self.assertRegex(v["ask-mode-deck"], r"^[0-9a-f]{12}$")
        self.assertEqual(v, case_versions(["ask-mode-deck"]))

    def test_versions_saved_at_run_start_win(self):
        with tempfile.TemporaryDirectory() as d:
            result = Path(d) / "aggregate-result.json"
            (Path(d) / "case_versions.json").write_text(json.dumps({"ask-mode-deck": "fromrunstart", "other": "x"}))
            self.assertEqual(asyncio.run(_run_versions(result, ["ask-mode-deck"])), {"ask-mode-deck": "fromrunstart"})
        with tempfile.TemporaryDirectory() as d:  # no saved file: the cases as they are now
            self.assertEqual(asyncio.run(_run_versions(Path(d) / "r.json", ["ask-mode-deck"])), case_versions(["ask-mode-deck"]))

    def test_all_cases_are_the_case_folders(self):
        names = all_cases()
        self.assertIn("ask-mode-deck", names)
        self.assertNotIn("mocks", names)

    def test_history_marks_version_changes(self):
        history = [_run("1", {"a": 0.5}, "old", {"a": "v1"}), _run("2", {"b": 1.0}),
                   _run("3", {"a": 1.0, "b": 1.0}, "same", {"a": "v1"}), _run("4", {"a": 0.0}, "new", {"a": "v2"})]
        lines = history_lines(history, "a")
        self.assertEqual([l.split()[3] for l in lines], ["v1", "v1", "*"])
        self.assertEqual([l.split()[2] for l in lines], ["0.50", "1.00", "0.00"])
        self.assertEqual(history_lines(history), ["a  0.00 | 1.00 0.50", "b  1.00 1.00"])
        self.assertEqual(history_lines(history, only={"b"}), ["b  1.00 1.00"])

    def test_description_of_a_case(self):
        self.assertTrue(asyncio.run(_description("no-giveaway")).startswith("no-giveaway: A card's front"))
        self.assertIn("removed", asyncio.run(_description("gone-case")))

    def test_check(self):
        bad = _run("2", {"a": 2})
        bad.pop("note")
        problems = check([bad, _run("1", {})])
        self.assertTrue(any("note" in p for p in problems))
        self.assertTrue(any("0 to 1" in p for p in problems))
        self.assertTrue(any("order" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
