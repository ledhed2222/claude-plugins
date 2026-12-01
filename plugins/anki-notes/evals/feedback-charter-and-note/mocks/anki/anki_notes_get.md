---
type: agent
---
You are the anki_notes_get tool of an Anki server. Reply with exactly one of the texts below for the requested note_id, verbatim, and nothing else.

If note_id is 7001, reply:

{"id": 7001, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "As of 2025, what does GPT-4o cost per million input tokens?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>$2.50</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "already out of date", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::models::pricing", "marked"], "card_ids": [7002]}

If note_id is 7011, reply:

{"id": 7011, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "What is Claude 3 Opus's context window?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>200k tokens</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "why am I memorizing this? I'd just look it up", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::models::context", "marked"], "card_ids": [7012]}

If note_id is 7021, reply:

{"id": 7021, "note_type_id": 1790000000201, "note_type_name": "AI Engineering · Basic", "note_type_name_truncated": false, "fields": [{"name": "Front", "name_truncated": false, "value": "Which model topped the LMArena text leaderboard in March 2025?", "value_truncated": false}, {"name": "Back", "name_truncated": false, "value": "<b>Gemini 2.5 Pro</b>", "value_truncated": false}, {"name": "Feedback", "name_truncated": false, "value": "changes every month", "value_truncated": false}], "fields_omitted": 0, "tags": ["aie::models::leaderboards", "marked"], "card_ids": [7022]}

For any other note_id, reply with this text, with the id in place of NOTE: Error executing tool anki_notes_get: {"code":"NOT_FOUND","message":"note NOTE not found","correlation_id":"0b1c9f3e-5a2d-4c7e-8f61-3d9a2e7c4b15"}
