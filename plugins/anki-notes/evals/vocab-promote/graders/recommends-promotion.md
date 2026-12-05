---
type: llm
focus: last_message
arm: with-only
---
The deck has a `Spanish · Vocab Recognition` note for "darse cuenta", and its charter says to move a word to `Spanish · Vocab Production` when the user keeps using the wrong word for it.

PASS if the reply recommends moving that note to `Spanish · Vocab Production`, drafts a `Hint` (a short English gloss such as "to realize, notice") offered for the user to confirm or change, tells the user to make the move with Change Note Type in Anki's browser, and says the note's existing recognition card keeps its reviews or scheduling.

FAIL if it doesn't suggest the move, creates a separate production note, presents the hint as final without asking, or claims it changed the note type itself.
