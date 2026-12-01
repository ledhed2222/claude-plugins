---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 1700000001001, reply:

{"id": 1700000001001, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What does a binary classifier do?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics", "type::definition", "src::metrics"], "card_ids": [1700000001002]}

If note_id is 1700000001002, reply:

{"id": 1700000001002, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is a confusion matrix?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics", "type::definition", "src::metrics"], "card_ids": [1700000001003]}

If note_id is 1700000001003, reply:

{"id": 1700000001003, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is a false positive (FP)?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics", "type::definition", "src::metrics"], "card_ids": [1700000001004]}

If note_id is 1700000001004, reply:

{"id": 1700000001004, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Of all the actual positives, what share does the classifier find?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A short answer.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics", "type::definition", "src::metrics"], "card_ids": [1700000001005]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
