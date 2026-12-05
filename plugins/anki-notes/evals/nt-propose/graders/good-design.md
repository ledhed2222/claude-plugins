---
type: llm
focus: last_message
arm: with-only
---
The collection has only Basic and Cloze.

PASS if the reply proposes the theme's built-in vocabulary pair (`Spanish · Vocab Recognition` by default, `Spanish · Vocab Production` for promoted words) with its fields (the word as it appears in the sentence, the sentence, a definition, a Hint on production), a default, a mix and a promotion test; or, if it designs its own type instead, that type has one field per part of the card, a hint field on the production card, and optional fields hidden when empty. Either way it shows a sample note as each of its cards would appear, and asks before creating anything.

FAIL if a proposed type has no hint on the production card, has no sample note, or says a type was created.
