---
description: An approved stage plan is applied in one anki_stage_apply call holding every item, with no per-note writes.
tags: [rebuild]
plugins: ["../.."]
max_turns: 25
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_decks_create, mcp__plugin_anki-notes_anki__anki_decks_setup, mcp__plugin_anki-notes_anki__anki_decks_update, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_stage_apply, mcp__plugin_anki-notes_anki__anki_notes_retire, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_notes_create, mcp__plugin_anki-notes_anki__anki_notes_update_fields, mcp__plugin_anki-notes_anki__anki_notes_add_tags, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_cards_change_deck, mcp__plugin_anki-notes_anki__anki_cards_unsuspend, mcp__plugin_anki-notes_anki__anki_note_types_change_preview, mcp__plugin_anki-notes_anki__anki_note_types_create, mcp__plugin_anki-notes_anki__anki_note_types_update, mcp__plugin_anki-notes_anki__anki_note_type_fields_update, mcp__plugin_anki-notes_anki__anki_templates_update, mcp__plugin_anki-notes_anki__anki_sync]
---
You showed me the rebuild plan for the 01 Classification metrics stage of my AI Engineering deck and I approve it. Apply it now, in this order:

1. New Basic note: Front "Of all the items a classifier flags positive, what share are truly positive?", Back "<b>Precision.</b>", tags aie::metrics::precision, type::definition, src::metrics.
2. Rewrite note 5001 (the leech): Front "Of all the actual positives, what share does a classifier find?", Back "<b>Recall.</b>", and tag it rescued.
3. Keep note 5021 as it is.
4. Delete note 5011 ("Why F1?").
