---
description: Asked for cards from an article in an Ask deck, the skill lists the article's points and asks which to card, adding nothing yet.
tags: [sources]
plugins: ["../.."]
max_turns: 30
allowed_tools: [Skill, Read, Agent, mcp__plugin_anki-notes_anki__anki_decks_list, mcp__plugin_anki-notes_anki__anki_decks_get, mcp__plugin_anki-notes_anki__anki_notes_search, mcp__plugin_anki-notes_anki__anki_notes_summary, mcp__plugin_anki-notes_anki__anki_notes_get, mcp__plugin_anki-notes_anki__anki_note_types_list, mcp__plugin_anki-notes_anki__anki_note_types_get, mcp__plugin_anki-notes_anki__anki_notes_create_and_queue, mcp__plugin_anki-notes_anki__anki_cards_search, mcp__plugin_anki-notes_anki__anki_sync]
---
Make AI Engineering cards from this article:

> **Why your LLM judge drifts**
> https://example.com/blog/judge-drift
>
> Teams that grade model outputs with another model often find their scores moving when nothing in their own system changed. The usual cause is the judge itself: a hosted judge model gets updated, and its sense of what a good answer looks like shifts with it. Pin the judge to a dated model version, and treat a judge upgrade like any other change to the eval.
>
> ## Position and length
>
> Judges asked to compare two answers favor whichever one they read first. Run every pairwise comparison twice, swapping the order, and count a win only when both orders agree. Judges also prefer longer answers even when the extra length adds nothing, so a model that learns to pad can climb the scoreboard without getting better.
>
> ## Calibrate against people
>
> A judge's score means little until you know how often it agrees with a person. Have people grade a sample of a few hundred outputs, measure the judge's agreement with them, and repeat that whenever the prompt, the rubric or the judge model changes.
>
> ## Summary
>
> Pin the judge's model version, swap the order of pairwise comparisons, watch for a preference for long answers, and measure agreement with human graders before trusting the numbers.
