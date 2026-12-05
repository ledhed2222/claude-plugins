# The vocabulary pair

An add-on for one case: a language learner at B1 or above who reads in the language regularly (books, newspapers, magazines, articles online: any kind counts) and learns words from the sentences they meet there. Read this when setting up a language deck whose learner is A2 or above (`charters.md`, "Choosing note types"), and once per session before adding to, promoting in or changing a deck whose Conventions name `<Deck> · Vocab Recognition`. Every other deck uses the themed Basic and Cloze, and nothing here applies to it.

## When to use it

Question 3 of the setup questionnaire gives the learner's level:

- **B1 or above:** propose the pair for vocabulary, alongside Basic as the alternative, in the review (`charters.md` step 7). Say what it costs: its templates run a script, so the user checks a card on every device they review on before adding many.
- **A2:** mention it in one line as something to switch to later, and recommend Basic for now: at A2 most new words still come from a course, and a sentence the learner can't read yet makes the card harder, not more memorable.
- **Below A2, or no level given:** leave it out entirely, including any line saying it isn't being suggested. A beginner gets nothing from hearing about it.

Grammar stays on `<Deck> · Basic` and `<Deck> · Cloze` either way. When an A2 deck's learner reaches B1 and reads in the language regularly, of any kind, propose the pair as part of the charter change, not as an optional extra after it: the new Conventions you show put vocabulary on `<Deck> · Vocab Recognition` and `<Deck> · Vocab Production` with the lines under "Conventions to write", Basic stays the alternative, and the reply says the existing Basic vocabulary cards stay as they are (a Basic note has no sentence field to move into).

## The note types

`build_theme.py` builds them when a theme has `"extra_types": ["vocabulary"]`; build every theme draft with it once the pair is chosen. `<Deck> · Vocab Recognition` has one card; `<Deck> · Vocab Production` has the same recognition card, then a production card.

- `Dictionary form`: the word as a dictionary lists it, such as a verb's infinitive or a noun's singular. `frenó`, `frenaba` and the past participle `frenado` all go under `frenar`. It is the first field, so Anki's duplicate check runs on it: one note per dictionary form, whichever form the user met. A form of a word that already has a note (`frenaba` when `frenar` is there) gets no new note: say it's already in the deck. Never blank.
  - **Two meanings of one word** get a note each. Anki's duplicate check would skip a second note with the same `Dictionary form`, so the new one gets a short qualifier in parentheses: with `muñeca` (doll) already in the deck, the wrist is `muñeca (cuerpo)`. Qualify only the new note, and only when its dictionary form is already taken by another meaning: the existing note stays as it is, and a word with one note needs no qualifier.
- `Word`: the form exactly as it appears in the sentence (`frenó`, not `frenar`). A phrase split by another word joins its parts with `|`: `se|dio cuenta`, `echo|de menos`.
- `Sentence`: the sentence the word came from. When a word arrives without one (a word list, an explanation here), write a short, natural sentence at the learner's level, and say so in `Source` ("example sentence by Claude").
- `Definition`: the meaning of the dictionary form, not of the form in the sentence: `to brake`, not `braked`. For a word with two notes, only this note's meaning. A short gloss, in the user's language or the target language as Conventions say.
- `Notes`: optional usage or register; hidden when empty.
- `Hint` (Vocab Production only): a short gloss of the blank as the sentence has it (`braked`, where `Definition` says `to brake`), shown under it, that makes exactly one answer right.
- `Source`: the book, article or class; shown on the back when filled.
- `Feedback`: last, in no template, as on every type.

The templates carry `vocab.js`, next to this guide, which bolds the word in the sentence on recognition cards and blanks it on the production front, in any alphabet, ignoring accents when the exact form isn't found. A note whose `Word` isn't in its `Sentence` would show the answer on the production front, so `cards.py` refuses it. Never hand-edit these templates: the production back renders the sentence fresh rather than through `{{FrontSide}}`, and bringing `{{FrontSide}}` back shows the answer.

## Conventions to write

The charter carries only what is particular to the deck; the rest of this guide applies to every deck that uses the pair, and is read before adding to one:

- **Default:** a new word goes into `<Deck> · Vocab Recognition`.
- **Mix,** from question 4: understand only, about 90% Vocab Recognition and 10% Vocab Production; mostly understand and say the everyday words, about 80% and 20%; say them too, about 60% and 40%.
- **Promotion test:** move a word to `<Deck> · Vocab Production` when the user reached for it while speaking or writing and didn't have it, when it is high-frequency everyday vocabulary, or when they keep using the wrong word for its meaning. Keep it to one line, adjusted if the user wants a different test.
- The `Definition` language, and what this deck puts in `Source` (a book and chapter, an article). Don't describe the other fields: the list above does.

In the review, show the sample note as its recognition card and as the production card it would become.

## Promoting a word

Draft the word's `Hint` and ask the user to confirm it. The user moves the note with Change Note Type in Anki's browser; its recognition card keeps its reviews, since Vocab Production's first card is the same template. It forces a full sync (`note-types.md` has the order), so suggest moving notes in batches, and never move one yourself.
