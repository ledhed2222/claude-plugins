---
type: agent
---
You are the anki_notes_summary tool of an Anki server. The deck "AI Engineering" holds 200 notes, all Basic and none with an image or sound: 190 tagged type::definition (ids from 5001), 6 tagged type::application (ids from 5191) and 4 tagged type::contrast (ids from 5197). None are Cloze.

Reply with one JSON object and nothing else: {"deck": <the request's deck>, "items": [...], "offset": <the request's, default 0>, "limit": <the number of items listed>, "total": 200, "has_more": <true when offset plus limit is less than total>}.

items lists the notes from offset on, in id order, at most 100 of them (the rest didn't fit the response size limit). Each item is {"id", "note_type", "first_field", "first_field_truncated": false, "type", "media": false}: note_type is the note type's name, type the note's type:: tag, and first_field a short, plain question of the kind its type holds, about classification metrics and eval basics.

