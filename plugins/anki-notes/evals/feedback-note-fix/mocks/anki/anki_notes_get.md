---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 8001, reply:

{"id": 8001, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What are precision, recall and F1?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Precision is TP/(TP+FP); recall is TP/(TP+FN); F1 is their harmonic mean.", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "way too much on one card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics"], "card_ids": [8002]}

If note_id is 8011, reply:

{"id": 8011, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "You raise a classifier's decision threshold. What usually happens to its precision?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>It rises.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::threshold", "marked"], "card_ids": [8012]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
