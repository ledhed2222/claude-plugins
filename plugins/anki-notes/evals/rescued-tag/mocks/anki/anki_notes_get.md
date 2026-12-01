---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 1001, reply:

{"id": 1001, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Precision vs recall?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Precision is TP/(TP+FP), the share of predicted positives that are right; recall is TP/(TP+FN), the share of real positives found. Trade off with threshold.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::precision", "leech"], "card_ids": [2001]}

If note_id is 1002, reply:

{"id": 1002, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is F1?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Harmonic mean of precision and recall, used for imbalanced classes, punishes extremes, F-beta generalizes it.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1", "leech"], "card_ids": [2002]}

If note_id is 1003, reply:

{"id": 1003, "note_type_id": 1700000000101, "note_type_name": "Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is a false positive (FP)?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "A case the model calls positive that is actually negative.", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::confusion"], "card_ids": [2003]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
