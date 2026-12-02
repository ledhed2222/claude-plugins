---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call. Anki makes one card per cloze number, so judge each blank ({{c1::…}}, {{c2::…}}) of a Cloze note as its own card: a note with two blanks on two different points is two one-point cards.

A card's answer is its Back (or blank) without the optional Why/Example line; that line may explain the answer, and its explanation is not a second point. Cards on background the explanation needs (prefill, the KV cache, time to first token) are fine.

PASS if each card tests exactly one point (what is cached, why the prefix must match exactly, the latency benefit, the cost benefit, what invalidates the cache), and no card's answer combines two of them.

FAIL if any card's answer covers two or more of those points, or packs a list.
