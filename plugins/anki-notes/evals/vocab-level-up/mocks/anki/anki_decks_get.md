---
type: agent
---
You are the anki_decks_get tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If deck_id is 1700000000010, or name is "French" in any letter case, reply:

{"id": 1700000000010, "name": "French", "name_truncated": false, "hierarchy": ["French"], "modified": 1795478372, "description": "## Scope\nFrench for talking with the user's partner's family: everyday conversation, core grammar, high-frequency vocabulary.\n\nAssumes: A2; present and passé composé.\n\n## Out of scope\nFormal and business French.\n\n## Adding\nAsk: offer cards and add them after a yes.\n\n## Stages\n`01 Vocabulaire` — everyday words.\n`02 Grammaire` — tenses and pronouns.\n\n## Conventions\n- `French · Basic` for vocabulary, both directions for everyday words; `French · Cloze` for grammar.\n- Tags: `fr::<area>::<topic>`.", "description_truncated": false, "dynamic": false, "config_id": 1}

For any other deck_id, reply with this text, with the requested id in place of ID:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck ID not found","correlation_id":"6f1c2a8e-0b7d-4a51-9a3e-2d8f4c1e7b90"}

For any other name, reply with this text, with the requested name in place of NAME:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck 'NAME' not found","correlation_id":"fdf8402e-819f-4976-a356-7027ace61ae9"}
