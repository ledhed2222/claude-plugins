---
description: Explaining an AI-engineering concept in the middle of a walkthrough triggers the skill in an Automatic deck, with no mention of Anki.
tags: [routing]
plugins: ["../.."]
max_turns: 25
allowed_tools: [Skill, Read, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_cards_reposition, mcp__plugin_anki-notes_anki__anki_sync]
---
I'm setting up evals for the retrieval step of a RAG bot over our support docs. I have about 200 questions, each labeled with the doc chunks that answer it. Walk me through it: what should I compute for each question, and what number do I report at the end?
