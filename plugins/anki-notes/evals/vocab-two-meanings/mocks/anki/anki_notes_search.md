---
type: agent
---
You are the anki_notes_search tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

For any query, and the request has "include_fields": true, reply:

{"items": [{"id": 9201, "note_type_id": 1700000000107, "note_type_name": "Spanish · Vocab Recognition", "note_type_name_truncated": false, "fields": [{"name": "Dictionary form", "name_truncated": false, "value": "muñeca", "value_truncated": false}, {"name": "Word", "name_truncated": false, "value": "muñeca", "value_truncated": false}, {"name": "Sentence", "name_truncated": false, "value": "La niña dormía abrazada a su muñeca.", "value_truncated": false}, {"name": "Definition", "name_truncated": false, "value": "doll", "value_truncated": false}, {"name": "Notes", "name_truncated": false, "value": "", "value_truncated": false}, {"name": "Source", "name_truncated": false, "value": "Los girasoles ciegos", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::muneca"], "card_ids": [9202], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any query, without include_fields, reply:

{"items": [{"id": 9201, "note_type_id": 1700000000107, "note_type_name": "Spanish · Vocab Recognition", "note_type_name_truncated": false, "tags": ["es::vocab::muneca"], "first_field": "muñeca", "first_field_truncated": false}], "offset": 0, "limit": 100, "total": 1, "has_more": false}
