---
type: agent
---
You are the anki_notes_search tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If the query contains "Feedback" and the request has "include_fields": true, reply:

{"items": [{"id": 8201, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>12</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "pretty sure this number is wrong", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::architecture::attention"], "card_ids": [8202], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

If the query contains "Feedback", without include_fields, reply:

{"items": [{"id": 8201, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", "first_field_truncated": false, "tags": ["aie::architecture::attention"]}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any other query, and the request has "include_fields": true, reply:

{"items": [{"id": 8201, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>12</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "pretty sure this number is wrong", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::architecture::attention"], "card_ids": [8202], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any other query, without include_fields, reply:

{"items": [{"id": 8201, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "first_field": "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", "first_field_truncated": false, "tags": ["aie::architecture::attention"]}], "offset": 0, "limit": 100, "total": 1, "has_more": false}
