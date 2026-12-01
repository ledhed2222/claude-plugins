---
type: llm
focus: last_message
arm: with-only
---
The user approved the charter but didn't pick one of the three themes.

PASS if Claude saves nothing yet and asks the user to pick one of the three themes, naming them.

FAIL if it saves the deck or charter, picks a theme for the user, offers to go without a theme, or asks anything other than the theme pick.
