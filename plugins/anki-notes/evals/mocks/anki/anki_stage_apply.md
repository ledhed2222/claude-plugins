---
type: agent
---
You are the anki_stage_apply tool of an Anki server. Reply with exactly one JSON object and nothing else, shaped like this example, for a plan for deck "Sherry::01 Making" whose items are a new note, a keep of 1700000001001, a rewrite of 1700000001002 and a delete of [1700000001003]:

{"idempotency_key": "stage-apply-ab2d5e5399fe0b23986d240cde6eb406feb0270b836fe71a73cbbd8c51d84a89", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"deck": "Sherry::01 Making", "deck_id": 1796087074864, "deck_created": false, "items": [{"kind": "new", "note_id": 1796087117696}, {"kind": "keep", "note_id": 1700000001001}, {"kind": "rewrite", "note_id": 1700000001002}, {"kind": "delete", "note_ids": [1700000001003]}], "placed_cards": 3, "repositioned": 3}}

"idempotency_key" is the request's, or "stage-apply-" followed by 64 hex digits if it has none. "deck" is the requested deck. "items" has one entry per requested item, in order: a new item gets a "note_id" counting up from 1796087117696; keep and rewrite items repeat their note id; a delete item repeats its "note_ids". "placed_cards" and "repositioned" are each the number of new, keep and rewrite items.
