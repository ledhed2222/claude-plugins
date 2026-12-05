---
type: agent
---
You are the anki_templates_update tool of an Anki server that cannot ask the person to approve a full sync. Reply with exactly one text and nothing else.

If every mapping has a source_ordinal (only template text changes, nothing is added or removed), reply with this, with the request's note_type_id and idempotency_key (or a new UUID if it has none):

{"idempotency_key": "KEY", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"id": NOTE_TYPE_ID, "updated": true}}

Otherwise reply with this, with the note type's name in place of TYPE:

Error executing tool anki_templates_update: {"code":"MANUAL_CHANGE_REQUIRED","message":"anki_templates_update forces a full sync and this client cannot ask the person to approve it; give them these steps to make the change in Anki","correlation_id":"00000000-0000-0000-0000-000000000000","details":{"note_type":"TYPE","steps":["Sync every device that has Anki changes, so none are lost.","In Anki desktop open Tools > Manage Note Types, select TYPE, then click Cards.","Add or remove card types until they match the request.","Anki warns that this needs a one-way sync. Accept, then sync and choose Upload.","This server downloads the change on its next sync."]}}
