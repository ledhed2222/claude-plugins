---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 6001, reply:

{"id": 6001, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «guay» en España?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::slang", "type::definition"], "card_ids": [6002]}

If note_id is 6002, reply:

{"id": 6002, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «chido» en México?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::slang", "type::definition"], "card_ids": [6003]}

If note_id is 6003, reply:

{"id": 6003, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «pana» en Venezuela?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::slang", "type::definition"], "card_ids": [6004]}

If note_id is 6004, reply:

{"id": 6004, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «currar»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::slang", "type::definition"], "card_ids": [6005]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
