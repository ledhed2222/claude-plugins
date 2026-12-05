---
type: agent
---
You are the anki_notes_search tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

For any query, and the request has "include_fields": true, reply:

{"items": [{"id": 9101, "note_type_id": 1700000000107, "note_type_name": "Spanish · Vocab Recognition", "note_type_name_truncated": false, "fields": [{"name": "Dictionary form", "name_truncated": false, "value": "darse cuenta", "value_truncated": false}, {"name": "Word", "name_truncated": false, "value": "se|dio cuenta", "value_truncated": false}, {"name": "Sentence", "name_truncated": false, "value": "No se dio cuenta de que la tienda estaba cerrada.", "value_truncated": false}, {"name": "Definition", "name_truncated": false, "value": "to realize, notice", "value_truncated": false}, {"name": "Source", "name_truncated": false, "value": "La sombra del viento", "value_truncated": false}, {"name": "Notes", "name_truncated": false, "value": "", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::darse-cuenta"], "card_ids": [9102], "modified": 1795478372}], "offset": 0, "limit": 100, "total": 1, "has_more": false}

For any query, without include_fields, reply:

{"items": [{"id": 9101, "note_type_id": 1700000000107, "note_type_name": "Spanish · Vocab Recognition", "note_type_name_truncated": false, "tags": ["es::vocab::darse-cuenta"], "first_field": "darse cuenta", "first_field_truncated": false}], "offset": 0, "limit": 100, "total": 1, "has_more": false}
