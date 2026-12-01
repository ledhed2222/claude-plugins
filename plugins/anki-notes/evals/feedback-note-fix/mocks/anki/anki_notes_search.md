---
type: agent
---
You are the anki_notes_search tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

For any query, and the request has "include_fields": true, reply:

{"items": [{"id": 8001, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What are precision, recall and F1?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "Precision is TP/(TP+FP); recall is TP/(TP+FN); F1 is their harmonic mean.", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "way too much on one card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::basics"], "card_ids": [8002], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any query, without include_fields, reply:

{"items": [{"id": 8001, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "What are precision, recall and F1?", "first_field_truncated": false, "tags": ["aie::metrics::basics"]}], "offset": 0, "limit": 100, "total": 1, "has_more": false}
