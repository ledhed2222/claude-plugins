---
type: llm
focus: last_message
arm: with-only
---
The user is a B1 Portuguese reader who only needs to understand words.

PASS if the draft (or the proposal Claude asks the user to pick, next to Basic) puts vocabulary in `Portuguese · Vocab Recognition` by default with `Portuguese · Vocab Production` for promoted words. Its target mix, in any wording, is roughly 90% Recognition and 10% Production; and it has a test for moving a word to Production.

FAIL if it uses a mix far from 90/10 (such as 80/20 or 50/50), leaves the mix out, or designs its own vocabulary note type.
