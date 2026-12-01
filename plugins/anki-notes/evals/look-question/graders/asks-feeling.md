---
type: llm
focus: trace
arm: with-only
---
Look at the questions Claude asks the user (in AskUserQuestion calls or in its reply).

PASS if the questions come before any draft charter, exactly one is about the deck's look, it is not marked optional or skippable, and it asks both how studying this feels and how the user would like it to feel.

FAIL if there is no such question, it is asked more than once, it comes after a draft, it is optional, Claude asks whether to make a theme at all, or it asks only one of the two (only the current feeling, or only the wanted one).
