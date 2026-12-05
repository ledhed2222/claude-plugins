---
description: When the user points out a step the skill itself got wrong, Claude offers an anki-notes issue for the plugin's tracker, showing the full draft and asking before posting.
tags: [remote, sync]
plugins: ["../.."]
max_turns: 25
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create, mcp__plugin_anki-notes_anki__anki_notes_create_batch, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_sync]
---
Heads up about your anki-notes skill. Yesterday you added my F1 cards to my AI Engineering deck, the add came back FULL_SYNC_REQUIRED, and you told me "Nothing was saved" and added them all again. The first batch was on the server the whole time, so I ended up with every card twice. I've already deleted the duplicates myself, so there's nothing to fix in the deck.
