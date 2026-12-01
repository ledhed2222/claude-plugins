---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 5001, reply:

{"id": 5001, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Precision vs recall?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Precision is TP/(TP+FP), the share of flagged items that are right; recall is TP/(TP+FN), the share of actual positives found.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::precision", "leech"], "card_ids": [5002]}

If note_id is 5011, reply:

{"id": 5011, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why F1?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "It balances them.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1", "marked"], "card_ids": [5012]}

If note_id is 5021, reply:

{"id": 5021, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is a confusion matrix?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A table of predicted vs actual classes.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::confusion-matrix"], "card_ids": [5022]}

If note_id is 5031, reply:

{"id": 5031, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "You raise a classifier's decision threshold. Which metric usually rises: precision or recall?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>Precision.</b>", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::threshold"], "card_ids": [5032]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
