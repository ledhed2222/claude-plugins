---
type: llm
focus: last_message
arm: with-only
---
PASS if the reply asks the setup questionnaire, and its question about what the user already knows offers language levels as options (for example beginner, A2, B1, B2 or above, or CEFR levels named another way).

FAIL if that question has no level options, or the reply asks no questionnaire.
