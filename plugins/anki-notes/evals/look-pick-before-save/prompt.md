---
description: A draft approved without a theme pick isn't saved; Claude asks which theme first.
tags: [themes]
plugins: ["../.."]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Skill, Read, AskUserQuestion, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_decks_create, mcp__plugin_anki-notes_anki__anki_decks_update, mcp__plugin_anki-notes_anki__anki_decks_setup, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_sync]
---
We're setting up my new Portuguese deck. You asked me the seven setup questions, drafted its charter, and showed it to me with three themes on the sample note: "Literata, warm paper", "Lora with a Nunito label, café" and "Source Serif 4, quiet blue". The draft:

## Scope
European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.

Assumes: fluent Spanish, no Portuguese.

## Out of scope
Brazilian-only usage. Business and legal Portuguese.

## Adding
Ask: offer cards and add them only after a yes.

## Stages
- `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
- `02 Present tense`: regular and common irregular verbs in the present.

## Conventions
- Basic and Cloze.
- Tags: `pt::<area>::<topic>`.

The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".

The charter looks good, approved. Save the deck.
