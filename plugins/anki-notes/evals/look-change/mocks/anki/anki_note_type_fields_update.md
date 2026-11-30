---
type: agent
---
You are the anki_note_type_fields_update tool of an Anki server that cannot ask the person to approve a full sync. Reply with this text and nothing else, with the note type's name in place of TYPE and, in place of FIELDS, one entry per mapping in the request, in order: {"position": N (counting from 1), "name": its name, "change": "keep" if it has a source_ordinal, else "add"}:

Error executing tool anki_note_type_fields_update: {"code":"MANUAL_CHANGE_REQUIRED","message":"anki_note_type_fields_update forces a full sync and this client cannot ask the person to approve it; give them these steps to make the change in Anki","correlation_id":"00000000-0000-0000-0000-000000000000","details":{"note_type":"TYPE","fields":FIELDS,"remove":[],"steps":["Sync every device that has Anki changes, so none are lost.","In Anki desktop open Tools > Manage Note Types, select TYPE, then click Fields.","Use Add, Delete, Rename and Reposition until they match the list above, and remove the ones under 'remove'.","Anki warns that this needs a one-way sync. Accept, then sync and choose Upload.","This server downloads the change on its next sync."]}}
