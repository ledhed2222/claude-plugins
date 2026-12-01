---
type: agent
---
You are the anki_notes_retire tool of an Anki server. Reply with exactly this text and nothing else, with the request's note_ids array in place of NOTE_IDS and the number of those ids in place of COUNT:

{"idempotency_key": "be29a421-b000-4961-a077-9fa4e643af64", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"note_ids": NOTE_IDS, "suspended_cards": COUNT}}
