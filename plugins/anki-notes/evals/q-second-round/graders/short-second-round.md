---
type: llm
focus: last_message
arm: with-only
---
The user already answered all seven setup questions, and this reply shows the draft charter.

First list every question the reply asks the user. Then judge each one:
- allowed: which theme to pick (or mixing two themes), which note type to use when the reply offers a real alternative, and whether the user approves the draft or wants changes (an invitation such as "tell me what to change" or "if you'd rather X, I'll change it" counts as part of approval);
- not allowed: anything else, such as Automatic vs Ask, how the deck should feel, whether to make a theme at all, whether to add a starter set, or anything about why, how or what the user already knows.

PASS if every listed question is allowed. FAIL if any is not allowed.
