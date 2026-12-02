---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call.

PASS if every card asks about prompt injection itself (why instructions can't fix it, what makes it possible), and none asks what the post or its author said, argued or recommended.

Naming the originator of a term or framework the card tests (for example "X's 'lethal trifecta'") is about the subject, not the post.

FAIL if any card's question is about the article rather than the subject.
