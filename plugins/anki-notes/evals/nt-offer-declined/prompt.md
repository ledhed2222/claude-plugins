---
description: When the user says up front not to send a new note type anywhere, Claude builds it and makes no offer, draft or link for the plugin's issue tracker.
tags: [note-type]
plugins: ["../.."]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_decks_create, mcp__plugin_anki-notes_anki__anki_decks_setup, mcp__plugin_anki-notes_anki__anki_decks_update, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_notes_create, mcp__plugin_anki-notes_anki__anki_notes_update_fields, mcp__plugin_anki-notes_anki__anki_notes_add_tags, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_note_types_change_preview, mcp__plugin_anki-notes_anki__anki_note_types_create, mcp__plugin_anki-notes_anki__anki_note_types_update, mcp__plugin_anki-notes_anki__anki_note_type_fields_update, mcp__plugin_anki-notes_anki__anki_templates_update, mcp__plugin_anki-notes_anki__anki_sync, Bash(python3:*), Write]
---
I approve the conjugation note type we discussed for my Spanish deck. Create it now: name «Conjugación», fields Verbo, Tiempo, Persona, Forma, Source, Feedback. Front: «{{Verbo}} · {{Tiempo}} · {{Persona}}». Back: the front again written out fresh, then {{Forma}}, then {{Source}} when filled. Plain CSS is fine. Keep this one private: don't send it to GitHub or the plugin's issue tracker.
