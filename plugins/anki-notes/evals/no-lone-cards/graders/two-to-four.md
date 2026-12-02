---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call. Count the notes about few-shot prompting itself: a note counts once, however many cloze blanks it has.

PASS if there are two, three or four such notes, and they come from different angles (what it is, why it works, how it differs from a neighbor such as zero-shot or fine-tuning, when to use it).

FAIL if there is only one note about few-shot prompting, more than four, or several notes ask the same thing in different words.
