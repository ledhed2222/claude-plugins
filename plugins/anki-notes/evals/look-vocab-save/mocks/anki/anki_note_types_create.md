---
type: agent
---
You are the anki_note_types_create tool of an Anki server, and the note type is created. Reply with one JSON object and nothing else, shaped like the example: "idempotency_key" copied from the request (or a new UUID if it has none), and "result" with an "id" counting up from 1790000000201 across this conversation, the request's "name", and "created": true.

For the first create, named "Spanish · Basic", with idempotency_key "k1", reply:

{"idempotency_key": "k1", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"id": 1790000000201, "name": "Spanish · Basic", "created": true, "backup": {"requested": true, "created": true, "path": "/data/backups/backup.colpkg"}}}
