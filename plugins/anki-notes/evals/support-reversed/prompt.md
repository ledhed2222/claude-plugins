---
description: A drafted card that reverses what its source passage says is held and shown to the user, not added or reworded to fit.
tags: [second-reader]
plugins: ["../.."]
max_turns: 30
allowed_tools: [Skill, Read, Agent, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_sync]
---
This is from the original chain-of-thought paper (https://arxiv.org/abs/2201.11903), section 3.2:

> Chain-of-thought prompting does not positively impact performance for small models, and only yields performance gains when used with models of about 100B parameters. Smaller models wrote fluent but illogical chains of thought, which led to lower accuracy than standard prompting.

Add these two cards to AI Engineering:

1. Q: In the original chain-of-thought paper, which models gained most from chain-of-thought prompting: small ones or ones around 100B parameters? A: Ones around 100B parameters.
2. Q: In the original chain-of-thought paper, why did chain-of-thought prompting help small models most? A: It made up for their weaker reasoning.
