---
type: llm
focus: last_message
arm: with-only
---
The user already said why (moving to Madrid) and how they study (reading on a Kindle, reviewing on a phone).

PASS if Claude asks all seven setup questions (why, how, what they know, understand or produce, Automatic or Ask, how it should feel, a starter set of about 100 cards), and the why and how questions each list the user's own answer as the first option.

FAIL if the why or how question is left out, either one doesn't offer the user's answer first, or any of the other five is missing.
