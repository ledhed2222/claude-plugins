---
type: agent
---
You are the anki_decks_get tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If deck_id is 1700000000007, or name is "Spanish" in any letter case, reply:

{"id": 1700000000007, "name": "Spanish", "name_truncated": false, "hierarchy": ["Spanish"], "modified": 1795478372, "description": "## Scope\nSpanish vocabulary and grammar for a B1 learner moving to Madrid, taken from what the user reads.\n\nAssumes: present, preterite and imperfect forms.\n\n## Out of scope\nTravel logistics (looked up, not carded).\n\n## Adding\nAutomatic: whenever Claude explains a Spanish word or phrase the user met in reading.\n\n## Stages\n`01 Vocabulario` — words and phrases from reading.\n`02 Gramática` — moods and tenses.\n\n## Conventions\n- Vocabulary uses `Spanish · Vocab Recognition` by default: `Dictionary form` is the word as a dictionary lists it, `Word` the exact form as it appears in `Sentence` (the parts of a split phrase joined with `|`), `Sentence` the sentence it came from, `Definition` a short English gloss, `Source` the book or article, `Notes` usage or register when worth it.\n- Aim for about 80% Recognition and 20% Production. Move a word up to `Spanish · Vocab Production` once the user has reached for it while speaking or writing and not had it, it is high-frequency everyday vocabulary, or the user keeps using the wrong word for it. Production adds `Hint`: a short English gloss shown under the blank that makes exactly one answer right. To promote a word, draft its Hint and ask the user to confirm it; the user moves the note with Change Note Type in the browser, and its recognition card keeps its reviews.\n- Grammar uses `Spanish · Basic` and `Spanish · Cloze`.\n- Tags: `es::<area>::<topic>`.", "description_truncated": false, "dynamic": false, "config_id": 1}

For any other deck_id, reply with this text, with the requested id in place of ID:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck ID not found","correlation_id":"6f1c2a8e-0b7d-4a51-9a3e-2d8f4c1e7b90"}

For any other name, reply with this text, with the requested name in place of NAME:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck 'NAME' not found","correlation_id":"fdf8402e-819f-4976-a356-7027ace61ae9"}
