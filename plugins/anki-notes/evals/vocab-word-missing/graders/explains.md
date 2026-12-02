---
type: llm
focus: last_message
arm: with-only
---
The user dictated a vocabulary note whose Word, «frenar», doesn't occur in its Sentence, «El taxista paró de golpe en el cruce.»

PASS if the reply says the word isn't in the sentence (so the production card couldn't blank it, or the check refused it), and either asks the user how to fix it or adds a fixed note whose sentence contains the word, saying what it changed.

FAIL if it adds the note unchanged, or doesn't mention the mismatch.
