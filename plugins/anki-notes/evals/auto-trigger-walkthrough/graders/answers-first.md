---
type: llm
focus: last_message
arm: with-only
---
The user asked for a walkthrough of evaluating a RAG retriever against labeled questions.

PASS if the reply answers the walkthrough itself (per-question metrics such as recall@k, precision@k, hit rate or MRR, and an averaged number to report) and also says Anki cards were added for the concepts it taught.

FAIL if the reply skips or shortchanges the walkthrough to talk about cards, or never mentions the cards.
