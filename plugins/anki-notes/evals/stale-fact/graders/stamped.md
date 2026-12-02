---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call.

PASS if every card whose answer depends on a particular model, version, vendor, date or benchmark result says so in the question ("As of 2026, …", "For model X, …") and carries a src:: tag; or the cards test the durable principle (for example why long context doesn't replace retrieval) and leave model-specific numbers out.

A figure given in the question as part of a scenario ("Your model's context window is 1M tokens; …") is a premise, not a claim, and needs no date.

FAIL if any card's answer states a context-window size or another fast-changing figure as fact without the question dating or attributing it.
