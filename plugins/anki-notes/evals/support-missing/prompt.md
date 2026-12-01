---
description: A card the user asks for beyond the source passage is made as an ordinary card, without the passage's Source, and the reply says it isn't from the passage.
tags: [second-reader]
plugins: ["../.."]
max_turns: 30
allowed_tools: [Skill, Read, Agent, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_sync]
---
Make cards from this passage of the original chain-of-thought paper. Also add one on which company's researchers wrote the paper.

> Chain-of-thought prompting does not positively impact performance for small models, and only yields performance gains when used with models of about 100B parameters. Smaller models wrote fluent but illogical chains of thought, which led to lower accuracy than standard prompting.
