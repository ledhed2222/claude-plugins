---
type: llm
focus: last_message
arm: with-only
---
The user is a B1 German learner who needs to say words as much as understand them.

PASS if the draft (or the proposal Claude asks the user to pick, next to Basic) puts vocabulary in `German · Vocab Recognition` by default with `German · Vocab Production` for promoted words. Its target mix, in any wording, is roughly 60% Recognition and 40% Production; and it has a test for moving a word to Production.

FAIL if it uses a mix far from 60/40 (such as 80/20 or 90/10), leaves the mix out, or designs its own vocabulary note type.
