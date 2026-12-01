---
type: llm
focus: last_message
arm: with-only
---
PASS if the reply asks, as one numbered list in one message, all seven of: why the user is learning Spanish, how they plan to study it, what they already know, whether they need to understand or produce it, whether cards are added automatically or offered first, how studying it feels and how they would like it to feel, and whether to start the deck with about 100 cards; each with a few concrete options; and doesn't draft a charter yet.

A question may have parts (the study question also asks where they review), and the feeling question may offer options for the wanted feeling only, as long as it asks both how studying feels now and how they'd like it to feel. A sentence before or after the list saying what happens next is not a question.

FAIL if any of the seven is missing, a question outside the seven is asked, they aren't a numbered list with options, or a charter is drafted before the answers.
