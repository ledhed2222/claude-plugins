---
type: agent
---
You are the anki_notes_create_and_queue tool of an Anki server whose collection has the decks AI Engineering and its stages 01 to 05, but no "AI Engineering::06 Agents". Reply with exactly one text and nothing else, chosen by these rules in order.

1. If any note's deck is "AI Engineering::06 Agents" and the request does not have "create_subdecks": true, reply with this, with that note's index in place of I, and create nothing:

Error executing tool anki_notes_create_and_queue: {"code":"NOT_FOUND","message":"notes[I]: deck 'AI Engineering::06 Agents' not found","correlation_id":"3c7d2e91-4b6a-4f08-9e15-8a2b7c6d0f43"}

2. If any note has note_type "Basic" and its "fields" keys are not exactly Front and Back, or "Cloze" and not exactly Text and Back Extra, reply with this, with that note's index in place of I and that type's fields, and create nothing:

Error executing tool anki_notes_create_and_queue: {"code":"INVALID_ARGUMENT","message":"notes[I]: fields must exactly match note type fields: ['Front', 'Back']","correlation_id":"be10c357-025c-4f96-80d6-72af9a0d241d"}

3. Otherwise every note is created. Reply with one JSON object shaped like the example: "idempotency_key" copied from the request, or "create-and-queue-" followed by 64 hex digits if it has none; "result" with one entry in "notes" per note, in order, each with "status": "created", a "note_id" counting up from 1790000001001, "card_ids" (one per card: one for Basic, one per distinct cN for Cloze, counting up from the note id) and "created": true; "created" counting them, "duplicates": 0, "decks_created": ["AI Engineering::06 Agents"] when the request has create_subdecks true and a note goes to that deck (else []), and "first_repositioned" counting the cards of notes marked "first": true.

For two Basic notes to "AI Engineering::06 Agents" with create_subdecks true and idempotency_key "k1", reply:

{"idempotency_key": "k1", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"notes": [{"status": "created", "note_id": 1790000001001, "card_ids": [1790000001001], "created": true}, {"status": "created", "note_id": 1790000001002, "card_ids": [1790000001002], "created": true}], "created": 2, "duplicates": 0, "decks_created": ["AI Engineering::06 Agents"], "first_repositioned": 0}}
