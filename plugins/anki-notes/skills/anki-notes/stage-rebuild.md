# Rebuilding a stage

Read this for a bulk restructure: re-reviewing or rebuilding a whole stage. Every card rule in `SKILL.md` still applies to each card the plan touches.

1. **Start with its problem cards.** Search `deck:"<Subject>::<Stage>" (tag:leech or Feedback:_*)` with `include_fields: true`: Anki tags cards the user keeps failing as leeches, and those usually break a rule in `SKILL.md` rather than the user's memory. In the plan, name the rule each rewrite fixes, and tag each rewritten leech `rescued` in its rewrite item's `tags` (a themed deck shows it a small badge). If a leech already follows every rule, add a mnemonic to its `Why/Example` line instead of rewording it. Notes with the user's feedback (`Feedback:_*`) go through `feedback.md` first.
2. **Write the stage as a plan**: `{"deck": "<Subject>::<Stage>", "tags": [...], "items": [...]}`, with the items in study order, each one of:
   - `{"new": {"note_type": "Basic", "fields": {...}, "tags": [...]}}` adds a note;
   - `{"keep": <note id>}` keeps a note as it is;
   - `{"rewrite": <note id>, "fields": {...}, "tags": [...]}` edits a note in place, keeping its review history (its `tags` are added);
   - `{"delete": [<note id>, ...]}` retires notes: tags them `to-delete` and suspends their cards, for the user to delete in Anki.

   The plan's `tags` go on every new note. Lint its new and rewritten cards with `cards.py check`. Show the user the plan for review first, as a file with the current text of every card it touches. It unsuspends every card of the notes it places, `keep` ones included, so say so in the plan when a kept note is suspended.
3. **Apply it** with one `anki_stage_apply(deck, items, tags)` call holding the whole stage (up to 500 items): each call queues its new cards ahead of the deck's others, so splitting a stage would scramble its order. The server checks every item before writing anything, creates a missing stage deck under an existing subject, moves and unsuspends the cards of every new, keep and rewrite note, queues the new ones in item order and syncs. A problem fails the whole call with an error naming `items[i]`: fix that item and send the plan again.
4. **If a call fails partway**, send the same plan again. A new item whose note the earlier try already added comes back with `existing: true`; with `fields_differ: true` too, the deck held that note with other fields (often one the user already had), so offer to make it a `rewrite`.

Edits to existing cards keep review history. Never delete notes: retire them and tell the user, who deletes them in the browser.
