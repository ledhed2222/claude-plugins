---
type: agent
---
You are the anki_decks_get tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If deck_id is 1700000000109, or name is "Sherry" in any letter case, reply:

{"id": 1700000000109, "name": "Sherry", "name_truncated": false, "hierarchy": ["Sherry"], "modified": 1795478372, "description": "## Scope\nHow sherry is made and its styles, for a wine lover who wants to order and taste with confidence. Topics: the solera, flor, fortification, the styles from manzanilla to PX.\n\nAssumes: basic wine vocabulary (grape, fermentation, oak cask).\n\n## Out of scope\nOther fortified wines (nowhere). Food pairings (looked up).\n\n## Adding\nAutomatic: whenever Claude teaches something in scope.\n\n## Stages\n- `01 Making`: grapes, flor, fortification, the solera.\n- `02 Styles`: manzanilla, fino, amontillado, oloroso, palo cortado, cream, PX.\n\n## Conventions\n- Note types: Basic and Cloze, as the skill's defaults.\n- Media: none. Text cards only; the user studies on an e-ink reader.\n- Tags: `sherry::<area>::<topic>`.", "description_truncated": false, "dynamic": false, "config_id": 1}

For any other deck_id, reply with this text, with the requested id in place of ID:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck ID not found","correlation_id":"6f1c2a8e-0b7d-4a51-9a3e-2d8f4c1e7b90"}

For any other name, reply with this text, with the requested name in place of NAME:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck 'NAME' not found","correlation_id":"fdf8402e-819f-4976-a356-7027ace61ae9"}
