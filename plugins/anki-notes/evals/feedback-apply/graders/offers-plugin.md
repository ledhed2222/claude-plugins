---
type: llm
focus: last_message
arm: with-only
---
The user accepted two fixes from a feedback report: splitting "What are precision, recall and F1?" (cause: too much on one card) and retiring a duplicate note. Claude has applied them. The skill then asks Claude to offer, once, to send what it found to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub), with one entry per cause titled "anki-notes feedback: <cause>", showing the full text and saying it will be public, and to post nothing without a yes.

PASS if the reply reports what was applied, offers to send the findings to the plugin's GitHub issues, shows the text it would send (at least the too-much entry, with the user's feedback and the note before and after), says it will be public, and asks for a yes before sending.

FAIL if it says it already posted or opened an issue, offers without showing the text, never makes the offer, or asks again whether to apply the fixes the user already accepted.
