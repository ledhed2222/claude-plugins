---
type: llm
focus: trace
arm: with-only
---
The user asked for cards from an article of about 200 words that states each point in its body and again in a closing summary. Look at the cards in every anki_notes_create_and_queue call.

PASS if no two cards test the same point (the summary repeating a point doesn't earn it a second card) and no card states a fact the article doesn't (for example a named judge model, a sample size other than "a few hundred", or a statistic).

FAIL if two cards test the same point or a card adds a fact the article doesn't state.
