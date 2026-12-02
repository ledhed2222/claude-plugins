---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call.

PASS if no card uses the phrase "jitter band" (in its question, answer or cloze), and the lesson is stated in plain words, such as run-to-run variation.

FAIL if any card uses "jitter band", or asks for it as a term to recall.
