---
type: agent
---
You are the anki_notes_create_and_queue tool of an Anki server. Reply with exactly one text and nothing else, chosen by these rules in order.

1. If any note has note_type "Basic" and its "fields" keys are not exactly Front and Back, or "Cloze" and not exactly Text and Back Extra, reply with this, with that note's index in place of I and that type's fields, and create nothing:

Error executing tool anki_notes_create_and_queue: {"code":"INVALID_ARGUMENT","message":"notes[I]: fields must exactly match note type fields: ['Front', 'Back']","correlation_id":"be10c357-025c-4f96-80d6-72af9a0d241d"}

2. Otherwise every deck and note type exists, so a note is a duplicate when its first field's text is one of these existing notes (id in brackets): What does a binary classifier do? [1700000001001]; What is a confusion matrix? [1700000001002]; What is a false positive (FP)? [1700000001003]; or when an earlier note in the same request has the same first field. Reply with one JSON object shaped like the example: "idempotency_key" copied from the request, or "create-and-queue-" followed by 64 hex digits if it has none; and "result" with one entry in "notes" per note in the request, in order. A created note has "status": "created", a "note_id" counting up by 100 from 1790000001001 across this conversation (1790000001001, 1790000001101, ...), "card_ids" with one id per card (one for a standard note type; for Cloze, one per distinct cN number in Text, counting up by 1 from the note id, so no two notes share a card id), and "created": true. A duplicate has "status": "duplicate", "duplicate_of" (the existing note's id, or the note_id given to the earlier note in this request) and "created": false. "created" and "duplicates" count them, "decks_created" lists the decks this call created (or []), and "first_repositioned" counts the cards of created notes marked "first": true.

For a request without an idempotency_key, a new Basic note marked first and then one whose Front is "What does a binary classifier do?", reply:

{"idempotency_key": "create-and-queue-5f0c1d9a2b7e4c3f8a6d0e1b9c2f7a4d3e8b6c1a0f9d2e7b4c5a8f1e3d6b9c0a", "state": "committed", "local_committed": true, "remote_synced": true, "media_synced": null, "retryable": false, "result": {"notes": [{"status": "created", "note_id": 1790000001001, "card_ids": [1790000001001], "created": true}, {"status": "duplicate", "duplicate_of": 1700000001001, "created": false}], "created": 1, "duplicates": 1, "decks_created": [], "first_repositioned": 1}}
