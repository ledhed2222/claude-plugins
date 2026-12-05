import unittest

from build_theme import remote_models
from charter import edit, lint, note_type_findings, prefix, stages, theme_kinds
from test_build_theme import GOOD as _THEME, TYPES

from fixtures import check_call, load, raw, run_script
from replies import ReplyError, description, error_code

_GOOD = """## Scope
Spanish for living in Madrid: everyday conversation and reading. In: present and past tenses, ser vs estar, common verbs.

Assumes: English grammar terms (subject, verb, tense).

## Out of scope
Regional slang (nowhere: looked up). Spanish literature (nowhere).

## Adding
Ask: propose cards and wait for a yes.

## Stages
- `01 Sounds and spelling`: pronunciation and accents.
- `02 Present tense`: regular and common irregular verbs.

## Conventions
- Overrides: ask both directions for vocabulary.
- Tags: `es::<area>::<topic>`.
"""

_MESSI = _GOOD.replace("Ask: propose", "Maybe propose").replace("Assumes:", "Knows:")


def _msgs(text, **kw):
    return [m for _, m in lint(text, **kw)]


class CharterLintTests(unittest.TestCase):
    def test_good(self):
        self.assertEqual(lint(_GOOD), [])
        self.assertEqual(prefix(_GOOD), "es")
        self.assertEqual(stages(_GOOD), [("01", "Sounds and spelling"), ("02", "Present tense")])

    def test_adding_and_assumes(self):
        m = _msgs(_MESSI)
        self.assertTrue(any("Automatic or Ask" in x for x in m))
        self.assertTrue(any("Assumes" in x for x in m))

    def test_missing_section(self):
        self.assertTrue(any("## Out of scope" in x for x in _msgs(_GOOD.replace("## Out of scope", "## Excluded"))))

    def test_prefix_taken(self):
        self.assertTrue(any("already used" in x for x in _msgs(_GOOD, other_prefixes=["es"])))

    def test_subdecks(self):
        m = _msgs(_GOOD, subdecks=["01 Sounds and spelling", "03 Past tense"])
        self.assertIn("stage 02 Present tense has no subdeck", m)
        self.assertIn("subdeck 03 Past tense is not a stage", m)

    def test_stage_numbers(self):
        self.assertTrue(any("not 01..n" in x for x in _msgs(_GOOD.replace("`02 Present", "`03 Present"))))
        self.assertEqual(_msgs(_GOOD.replace("`02 Present", "`00 Present")), [])

    def test_new_deck_names_its_theme(self):
        self.assertTrue(any("theme note type" in x for x in _msgs(_GOOD, themed_deck="Spanish", kinds=theme_kinds(TYPES))))
        themed = _GOOD.replace("- Tags:", "- `Spanish · Basic` and `Spanish · Cloze`.\n- Tags:")
        self.assertEqual(_msgs(themed, themed_deck="Spanish", kinds=theme_kinds(TYPES)), [])
        self.assertEqual(_msgs(_GOOD.replace("- Tags:", "- `Spanish · Cloze` only.\n- Tags:"), themed_deck="Spanish", kinds=theme_kinds(TYPES)), [])


class EvalCaseTests(unittest.TestCase):
    """Eval cases from the formulation PR that a script can grade without an LLM."""

    def test_word_cap_and_stage_descriptions(self):
        bloated = _GOOD.replace("## Conventions\n", "## Conventions\n" + "- Keep backs to one fact and keep them short.\n" * 30)
        self.assertTrue(any("words" in x for x in _msgs(bloated)))
        one_line = _GOOD.replace("- `01 Sounds and spelling`: pronunciation and accents.\n- `02 Present tense`: regular and common irregular verbs.",
                                "`01 Sounds and spelling` → `02 Present tense`.")
        m = _msgs(one_line)
        self.assertIn("stage 01 Sounds and spelling has no one-line description", m)
        self.assertIn("stage 02 Present tense has no one-line description", m)

    def test_charter_change_minimal(self):
        new = edit(_GOOD, "Out of scope", "Regional slang and voseo (nowhere: looked up). Spanish literature (nowhere).\n\n")
        old_lines, new_lines = _GOOD.splitlines(), new.splitlines()
        self.assertEqual(len(old_lines), len(new_lines))
        changed = [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
        self.assertEqual(changed, [old_lines.index("Regional slang (nowhere: looked up). Spanish literature (nowhere).")])
        self.assertEqual(lint(new), [])

    def test_edit_last_section(self):
        new = edit(_GOOD, "Conventions", "- Tags: `es::<area>::<topic>`.")
        self.assertTrue(new.startswith(_GOOD.split("## Conventions")[0]))
        self.assertTrue(new.endswith("## Conventions\n- Tags: `es::<area>::<topic>`.\n"))


class NoteTypeFindingsTests(unittest.TestCase):
    def test_theme_build_passes(self):
        self.assertEqual(note_type_findings(remote_models(_THEME, "body {}", TYPES)), [])

    def test_none_made(self):
        self.assertTrue(any("makes no note types" in m for _, m in note_type_findings([])))

    def test_feedback_missing_or_shown(self):
        basic, cloze = remote_models(_THEME, "body {}", TYPES)
        no_field = dict(basic, fields=["Front", "Back"])
        shown = dict(cloze, templates=[dict(cloze["templates"][0], answer_format="{{cloze:Text}}<hr>{{text:Feedback}}")])
        msgs = [m for _, m in note_type_findings([no_field, shown])]
        self.assertTrue(any("Spanish · Basic: no Feedback field" in m for m in msgs), msgs)
        self.assertTrue(any("Spanish · Cloze: Cloze shows Feedback" in m for m in msgs), msgs)


class CharterLintReplyTests(unittest.TestCase):
    """lint reads saved deck lists and charters (fixtures: testdata/, see fixtures.py)."""

    def lint(self, *flags, files):
        return run_script("charter.py", "lint", *flags, files=files)

    def test_subdecks_and_taken_prefix(self):
        other = dict(load("charter"), description="## Conventions\n- Tags: `es::x`")
        r = self.lint("charter.md", "--deck", "AI Engineering", "--decks", "decks.json", "--others", "other.json",
                      files={"charter.md": _GOOD, "decks.json": raw("decks"), "other.json": other})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("tag prefix es:: is already used", r.stdout)
        self.assertIn("subdeck 01 Classification metrics is not a stage", r.stdout)

    def test_charter_from_a_saved_reply(self):
        saved = dict(load("charter"), description=_GOOD)
        r = self.lint("saved.json", files={"saved.json": saved})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_new_deck_checks_the_setup_call(self):
        themed = _GOOD.replace("- Tags:", "- `Spanish · Basic` and `Spanish · Cloze`.\n- Tags:")
        setup = {"name": "Spanish", "charter": themed, "stages": ["01 Sounds and spelling", "02 Present tense"],
                 "note_types": remote_models(_THEME, "body {}", TYPES)}
        r = self.lint("charter.md", "--new-deck", "setup.json", files={"charter.md": themed, "setup.json": setup})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.lint("charter.md", "--new-deck", "setup.json", files={"charter.md": themed, "setup.json": dict(setup, note_types=[])})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("makes no note types", r.stdout)
        self.assertIn("Conventions name Spanish · Basic, but the call doesn't make it", r.stdout)

    def test_new_deck_with_the_vocabulary_pair(self):
        themed = _GOOD.replace("- Tags:", "- Vocabulary in `Spanish · Vocab Recognition`, promoted to `Spanish · Vocab Production`.\n- Tags:")
        setup = {"name": "Spanish", "charter": themed, "stages": ["01 Sounds and spelling", "02 Present tense"],
                 "note_types": remote_models(dict(_THEME, extra_types=["vocabulary"]), "body {}", TYPES)}
        r = self.lint("charter.md", "--new-deck", "setup.json", files={"charter.md": themed, "setup.json": setup})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # a theme built without the "vocabulary" extra type lacks the pair the Conventions name
        r = self.lint("charter.md", "--new-deck", "setup.json",
                      files={"charter.md": themed, "setup.json": dict(setup, note_types=remote_models(_THEME, "body {}", TYPES))})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("Conventions name Spanish · Vocab Recognition, but the call doesn't make it", r.stdout)

    def test_error_reply_is_refused(self):
        r = self.lint("charter.md", "--others", "other.json", files={"charter.md": _GOOD, "other.json": raw("unreachable")})
        self.assertIn("a saved reply is an error", r.stderr)


class CharterCallsTests(unittest.TestCase):
    """Reading and saving a charter, as tools.md says, checked against the server's real schema."""

    def calls(self):
        deck_id = load("charter")["id"]  # a read by name returns the id the save needs
        return [{"tool": "anki_decks_get", "args": {"name": "AI Engineering"}},
                {"tool": "anki_decks_update", "args": {"deck_id": deck_id, "description": _GOOD, "idempotency_key": "k"}}]

    def test_calls_match_the_schema(self):
        self.assertEqual([p for c in self.calls() for p in check_call(c)], [])

    def test_read_gives_the_charter(self):
        name, text = description(load("charter"))
        self.assertEqual((name, text), ("AI Engineering", "Charter text"))

    def test_unknown_name_is_not_found(self):
        with self.assertRaises(ReplyError) as e:
            load("deck_not_found")
        self.assertEqual(error_code(e.exception)[0], "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
