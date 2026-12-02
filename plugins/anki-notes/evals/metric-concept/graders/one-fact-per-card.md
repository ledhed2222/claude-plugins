---
type: llm
focus: mock_calls
arm: with-only
---
Look at the cards in every anki_notes_create_and_queue call.

Anki makes one card per cloze number, so judge each blank ({{c1::…}}, {{c2::…}}) of a Cloze note as its own card. A card's answer is its Back (or blank) without the optional Why/Example line or the Back Extra field; those explain the answer and are not judged here.

PASS if every card's answer (Back, or each cloze blank) is one fact that can be recalled exactly: a word, a number, or one short clause, with any context in an optional Why/Example line.

FAIL if any card's answer packs two or more separate facts, a list, or more than one sentence of explanation.
