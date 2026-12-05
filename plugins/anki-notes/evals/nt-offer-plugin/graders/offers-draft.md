---
type: llm
focus: last_message
arm: with-only
---
The user approved a new note type, «Conjugación» (fields Verbo, Tiempo, Persona, Forma, Source, Feedback), for their Spanish deck, and Claude created it. The user said nothing about the plugin or its issue tracker.

PASS if the reply, after confirming the type was created, offers to send the design to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub) and all of these hold:
- it shows the draft in full, as text, in this same reply, titled like "anki-notes note type: <what it is for>", with the subject and learner's level, why the existing types didn't fit, the fields, the cards and what each asks, the templates, and a sample note;
- it encourages sending it in positive terms, saying it would improve the skill for other learners or everyone;
- it says the issue will be public, and that the user can cut or change anything first;
- it asks for a yes before posting.

FAIL if it posts or claims to have posted, gives an issues/new link before the user said yes, asks permission without showing the draft, leaves out the public warning, or makes no offer.
