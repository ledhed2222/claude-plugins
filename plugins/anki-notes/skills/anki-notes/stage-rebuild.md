# Rebuilding a stage

Read this for a bulk restructure: re-reviewing or rebuilding a whole stage. Every card rule in `SKILL.md` still applies to each card the plan touches.

1. **Start with its problem cards.** Search the stage's deck plus `(tag:leech or tag:marked)`: Anki tags cards the user keeps failing as leeches, and the user marks cards that confused them during review. Those usually break a rule in `SKILL.md` rather than the user's memory. In the plan, name the rule each rewrite fixes, and tag each rewritten leech `rescued` in its rewrite item's `tags` (a themed deck shows it a small badge). If a leech already follows every rule, add a mnemonic to its `Why/Example` line instead of rewording it.
2. **Write the stage as a plan file** (`apply_stage.py`'s docstring has the format), and lint its new and rewritten cards with `cards.py check`. Show the user the plan for review first, as a file with the current text of every card it touches. It unsuspends every card of the notes it places, `keep` ones included, so say so in the plan when a kept note is suspended.
3. **Apply it**, with `python3 -I <this skill dir>/scripts/apply_stage.py`:
   - `plan <plan.json> --decks <anki_decks_list> --note-types <anki_note_types_list>`, then make its calls;
   - `record <plan.json>` with the replies of its new-note calls;
   - `place <plan.json> --decks <anki_decks_list>` twice: first for the card-id lookup, then with `--cards <its pages>` plus `--sync`.
4. **If a run fails partway**, fix the cause and plan again: recorded new notes are skipped, and every write carries an idempotency key.

Edits to existing cards keep review history. Never delete notes: tag them `to-delete` and tell the user, who deletes them in the browser.
