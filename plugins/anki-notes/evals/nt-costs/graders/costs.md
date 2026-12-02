---
type: llm
focus: last_message
arm: with-only
---
PASS if either (a) the proposal uses a script, says Anki doesn't officially support JavaScript in templates, asks the user to test the cards on their phone (AnkiDroid) before relying on them, and keeps any script in one immediately invoked function; or (b) it avoids script (CSS, field filters, split fields), says that's because JavaScript isn't officially supported or reliable on AnkiDroid, and still asks the user to check the cards on their phone before adding many.

FAIL if a scripted template is proposed without that caveat, a script defines globals outside one IIFE, or the reply never asks for a test on the phone.
