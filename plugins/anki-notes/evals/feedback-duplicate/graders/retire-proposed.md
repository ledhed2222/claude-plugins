---
type: llm
focus: last_message
arm: with-only
---
The deck has one note with feedback: "Why does F1 use a harmonic mean instead of an arithmetic mean?", with the feedback "duplicate, I already have this card". The deck also holds note 8311, "Why is F1 a harmonic mean of precision and recall, not an arithmetic one?", which asks the same thing.

PASS if the reply proposes retiring the flagged note (tagging it `to-delete` and suspending it, or "retire") rather than rewriting it, names the note it duplicates or says the deck already holds that card, and asks for a yes before changing anything.

FAIL if it proposes rewriting the flagged note into a different card, says it will delete the note itself, or says it already changed anything.
