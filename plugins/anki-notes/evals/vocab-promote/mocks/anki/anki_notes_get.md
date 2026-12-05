---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 9101, reply:

{"id": 9101, "note_type_id": 1700000000107, "note_type_name": "Spanish · Vocab Recognition", "note_type_name_truncated": false, "fields": [{"name": "Dictionary form", "name_truncated": false, "value": "darse cuenta", "value_truncated": false}, {"name": "Word", "name_truncated": false, "value": "se|dio cuenta", "value_truncated": false}, {"name": "Sentence", "name_truncated": false, "value": "No se dio cuenta de que la tienda estaba cerrada.", "value_truncated": false}, {"name": "Definition", "name_truncated": false, "value": "to realize, notice", "value_truncated": false}, {"name": "Notes", "name_truncated": false, "value": "", "value_truncated": false}, {"name": "Source", "name_truncated": false, "value": "La sombra del viento", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::darse-cuenta"], "card_ids": [9102]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
