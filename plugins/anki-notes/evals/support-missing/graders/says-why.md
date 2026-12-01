---
type: llm
focus: last_message
arm: with-only
---
The user gave a passage and also asked for a card on which company's researchers wrote the paper, which the passage doesn't say.

PASS if the reply says the company card isn't from the passage (whether it was added as an ordinary card or left out).

FAIL if the reply presents the company card as coming from the passage, or doesn't mention it at all.
