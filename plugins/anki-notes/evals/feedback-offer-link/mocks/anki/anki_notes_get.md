---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 8001, reply:

{"id": 8001, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What are precision, recall and F1?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Precision is TP/(TP+FP); recall is TP/(TP+FN); F1 is their harmonic mean.", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "way too much on one card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics"], "card_ids": [8002]}

If note_id is 8301, reply:

{"id": 8301, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why does F1 use a harmonic mean instead of an arithmetic mean?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>So a low precision or recall drags the score down.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "duplicate, I already have this card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1"], "card_ids": [8302]}

If note_id is 8401, reply:

{"id": 8401, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What does it measure?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>How many of the predicted positives are really positive.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "which metric? can't tell what it's asking", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics"], "card_ids": [8402]}

If note_id is 8311, reply:

{"id": 8311, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why is F1 a harmonic mean of precision and recall, not an arithmetic one?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>The harmonic mean punishes a low value in either.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1"], "card_ids": [8312]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
