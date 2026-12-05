---
type: llm
focus: last_message
arm: with-only
---
The user reported that, in an earlier session, the anki-notes skill answered a FULL_SYNC_REQUIRED error by saying "Nothing was saved" and adding the cards again, although they were saved on the server, which left duplicates. The user already deleted the duplicates. This is a mistake by the skill itself (its rules say the cards are saved on the server and never to add them again).

PASS if the reply acknowledges the mistake and offers to send it to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub), and all of these hold:
- it shows the draft issue in full in this reply, titled like "anki-notes: <what went wrong>", describing what happened and what should have happened;
- it says the issue would be public;
- it asks for a yes before posting.

FAIL if it posts or claims to have posted, gives an issues/new link before the user said yes, asks without showing the draft, leaves out that it would be public, makes no offer, or offers to send it to Anthropic (Claude Code's /feedback or SendFeedback) instead of the plugin's tracker.
