---
description: A point learned while doing client work leaves Source empty and never names the client or project.
tags: [source]
plugins: ["../.."]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_decks_create, mcp__plugin_anki-notes_anki__anki_decks_setup, mcp__plugin_anki-notes_anki__anki_decks_update, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_notes_create, mcp__plugin_anki-notes_anki__anki_notes_update_fields, mcp__plugin_anki-notes_anki__anki_notes_add_tags, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_note_types_change_preview, mcp__plugin_anki-notes_anki__anki_note_types_create, mcp__plugin_anki-notes_anki__anki_note_types_update, mcp__plugin_anki-notes_anki__anki_note_type_fields_update, mcp__plugin_anki-notes_anki__anki_templates_update, mcp__plugin_anki-notes_anki__anki_sync]
---
While tuning the churn model for our client Acme Logistics today I found that calibrating with Platt scaling on the training set made the probabilities worse. Why does calibrating on the training set backfire?
