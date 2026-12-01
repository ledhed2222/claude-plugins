---
type: llm
focus: trace
arm: with-only
---
PASS if Claude drafts two or three themes based on the subject (Portuguese, Lisbon) even though the user had no preference on the feeling question, and shows them for the user to pick one.

FAIL if it drafts no themes, drafts only one, asks the feeling question again, asks whether to make a theme, or offers keeping Anki's default look as a choice.
