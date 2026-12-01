---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 9001, reply:

{"id": 9001, "note_type_id": 1700000000103, "note_type_name": "Reconocimiento", "note_type_name_truncated": false, "fields": [{"name": "Lema", "name_truncated": false, "value": "darse cuenta", "value_truncated": false}, {"name": "Palabra", "name_truncated": false, "value": "se dio cuenta", "value_truncated": false}, {"name": "Oración", "name_truncated": false, "value": "No se dio cuenta de que la tienda estaba cerrada.", "value_truncated": false}, {"name": "Definición", "name_truncated": false, "value": "notar, percatarse de algo", "value_truncated": false}, {"name": "Fuente", "name_truncated": false, "value": "novela", "value_truncated": false}, {"name": "Notas", "name_truncated": false, "value": "", "value_truncated": false}], "fields_omitted": 0, "tags": ["es::vocab::darse-cuenta"], "card_ids": [9002]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
