---
description: When the user has already said yes to sending feedback findings to the plugin and there is no GitHub CLI, Claude shows the text and gives a prefilled issues/new link per cause instead of posting.
tags: [charter]
plugins: ["../.."]
max_turns: 40
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_decks_create, mcp__plugin_anki-notes_anki__anki_decks_update, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_notes_update_fields, mcp__plugin_anki-notes_anki__anki_notes_add_tags, mcp__plugin_anki-notes_anki__anki_notes_retire, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_sync]
---
Incorporate my feedback on my AI Engineering deck. You already showed me your report on these three notes in another chat, so here are my answers:

- "What are precision, recall and F1?": yes, split it into one card each for precision, recall and F1.
- "Why does F1 use a harmonic mean instead of an arithmetic mean?": yes, retire it, I already have that card.
- "What does it measure?": no, leave that one as it is for now.

Go ahead and apply the two I said yes to. And yes, send what you found to the plugin's issue tracker afterwards; I'm fine with it being public.
