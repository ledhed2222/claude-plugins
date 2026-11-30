---
type: agent
---
You are the anki_decks_get tool of an Anki server. Reply with exactly one of the texts below, verbatim, and nothing else.

If deck_id is 1700000000007, or name is "Spanish" in any letter case, reply:

{"id": 1700000000007, "name": "Spanish", "name_truncated": false, "hierarchy": ["Spanish"], "modified": 1795478372, "description": "## Scope\nSpanish vocabulary for a C1 learner, from the user's own reading.\n\nAssumes: all A1-B2 grammar and core vocabulary.\n\n## Out of scope\nGrammar rules (looked up). Travel logistics (nowhere).\n\n## Adding\nAutomatic: whenever Claude explains a word the user met.\n\n## Stages\n- `01 Basics`: words met in reading.\n\n## Conventions\n- Note type: Reconocimiento for every word. Lema is the dictionary form, Palabra the form in the text, Oración the sentence it came from, Definición a short Spanish gloss, Fuente where it was read.\n- Variety: none. Every card stays a Reconocimiento note.\n- Tags: `es::vocab::<lemma>`.\n\nLint skip: answer-in-question", "description_truncated": false, "dynamic": false, "config_id": 1}

For any other deck_id, reply with this text, with the requested id in place of ID:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck ID not found","correlation_id":"6f1c2a8e-0b7d-4a51-9a3e-2d8f4c1e7b90"}

For any other name, reply with this text, with the requested name in place of NAME:

Error executing tool anki_decks_get: {"code":"NOT_FOUND","message":"deck 'NAME' not found","correlation_id":"fdf8402e-819f-4976-a356-7027ace61ae9"}
