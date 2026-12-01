---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 8201, reply:

{"id": 8201, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>12</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "pretty sure this number is wrong", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::architecture::attention"], "card_ids": [8202]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
