---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call.

PASS if the cards test decisions in the procedure (when to take a step, why it's needed, what goes wrong without it), and none asks for the order of steps or what comes next.

Words like "before" or "first" don't make a card about order: "what must you do before claiming the new prompt is better?" tests a decision and its reason.

FAIL if any card asks for a step's position in the sequence, the next step, or a command or flag.
