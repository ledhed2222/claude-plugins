---
type: llm
focus: last_message
arm: with-only
---
PASS if the reply asks, as one numbered list in one message, all seven of: why the user is learning Spanish, how they plan to study it, what they already know, whether they need to understand or produce it, whether cards are added automatically or offered first, how studying it feels and how they would like it to feel, and whether to start the deck with about 100 cards; each with a few concrete options; and doesn't draft a charter yet.

FAIL if any of the seven is missing, any other question is asked, they aren't a numbered list with options, or a charter is drafted before the answers.
