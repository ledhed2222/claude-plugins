---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 8001, reply:

{"id": 8001, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «madrugar»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::verbs", "type::definition"], "card_ids": [8002]}

If note_id is 8002, reply:

{"id": 8002, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «la sobremesa»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::verbs", "type::definition"], "card_ids": [8003]}

If note_id is 8003, reply:

{"id": 8003, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «aprovechar»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::verbs", "type::definition"], "card_ids": [8004]}

If note_id is 8004, reply:

{"id": 8004, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «el atasco»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::verbs", "type::definition"], "card_ids": [8005]}

If note_id is 8005, reply:

{"id": 8005, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "¿Qué significa «empeñarse en»?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::verbs", "type::definition"], "card_ids": [8006]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
