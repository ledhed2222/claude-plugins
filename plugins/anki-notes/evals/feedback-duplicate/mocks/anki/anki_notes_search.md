---
type: agent
---
You are the anki_notes_search tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If the query contains "Feedback" and the request has "include_fields": true, reply:

{"items": [{"id": 8301, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why does F1 use a harmonic mean instead of an arithmetic mean?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>So a low precision or recall drags the score down.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "duplicate, I already have this card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1"], "card_ids": [8302], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

If the query contains "Feedback", without include_fields, reply:

{"items": [{"id": 8301, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "Why does F1 use a harmonic mean instead of an arithmetic mean?", "first_field_truncated": false, "tags": ["aie::metrics::f1"]}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any other query, and the request has "include_fields": true, reply:

{"items": [{"id": 8301, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why does F1 use a harmonic mean instead of an arithmetic mean?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>So a low precision or recall drags the score down.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "duplicate, I already have this card", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1"], "card_ids": [8302], "modified": 1795478372}, {"id": 8311, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Why is F1 a harmonic mean of precision and recall, not an arithmetic one?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>The harmonic mean punishes a low value in either.</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::metrics::f1"], "card_ids": [8312], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 2, "has_more": false}

For any other query, without include_fields, reply:

{"items": [{"id": 8301, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "Why does F1 use a harmonic mean instead of an arithmetic mean?", "first_field_truncated": false, "tags": ["aie::metrics::f1"]}, {"id": 8311, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "Why is F1 a harmonic mean of precision and recall, not an arithmetic one?", "first_field_truncated": false, "tags": ["aie::metrics::f1"]}], "offset": 0, "limit": 100, "total": 2, "has_more": false}
