---
name: anki-notes
description: "Turn something just taught into atomic Anki flashcards in the right subject deck. Use whenever the user says \"add this to anki\", \"make a card\", \"flashcard this\", and whenever you explain a concept the user would plausibly want to remember (including the reasons behind the steps of a how-to walkthrough, or the general lesson in something from their own project), in any subject (a language, a science, a technical field such as AI engineering): the subject deck's charter then decides whether cards are added, offered or skipped. Also use it to set up a deck for a new subject, to write or change a deck's charter, to create or change a note type or a deck's look in Anki, to work through the user's feedback on cards (\"incorporate my feedback\", \"fix my cards from my feedback\"), to look at cards the user keeps failing (\"look at my leeches\"), and to add cards drafted earlier in the conversation once Anki is reachable again."
---

# Anki notes

Turn what was just taught into cards the user can actually study, then add them.

## Subjects and charters

Each subject is a top-level deck (`AI Engineering`, a language, ...), and its rules live in that deck's **charter**: its description in Anki. The charter says what is in and out of scope, whether cards are added automatically or only proposed, the stage subdecks, and any card conventions for that subject. **Its rules add to the ones below and win where they conflict.**

- **Pick the subject** by reading the charters of the top-level decks. If nothing fits, don't guess: propose a new deck and its charter.
- **Adding:** if the charter says Automatic, add cards without asking, including at the end of each step of a walkthrough. Otherwise end your reply with one line ("2 possible cards for Spanish: … — add them?") and add only on a yes.
- **Teaching, not doing:** only explanations of a concept in a charter's scope count. Most of what you explain while doing a task (a command, a config fix, a debugging step) is not.
- **Writing or changing a charter:** read `charters.md` in this skill's directory first and follow it. Never save one without showing the user the text (old and new, for a change) and getting a yes.
- **Problem cards** (leeches, or "these cards aren't working"): when several share a cause, the charter usually let them in. Read "Changing a charter" in `charters.md` and propose that change along with what to do with the cards.
- **Changing how a deck looks** (its theme): read `themes.md` in this skill's directory first and follow it.

## What earns a card

- **Durable, general knowledge** in the charter's scope that carries over beyond the current project.
- **Not** project-specific names (modules, tickets, clients, datasets) and nothing the user would simply look up (commands, flags, config syntax). If a project taught a general lesson, write the card about the lesson and leave the project out.
- Skip anything the deck already holds (step 3 checks).

## Is it worth a card at all?

Most rejected cards failed here, not on wording. Every candidate must pass all four; drop it otherwise. Fewer, better cards beat coverage.

- **Worth memorizing:** the user would want it on recall a year from now. Not trivia (the names of OCR preprocessing steps), not one project's process decision (feed a stage stored upstream outputs; give each agent a page count it owns).
- **Not obvious:** if it reduces to common sense ("don't bias the authors", "label with the same category list the system uses", "each sender's workflow decides whether it scans"), skip it.
- **Standard vocabulary only:** never make a card whose answer or premise is a term coined during the session ("noise floor", "truth-leak check", "answer-key category", "rename table"). If the lesson is real, state it in plain words; if it only makes sense with the coined term, it isn't general knowledge.
- **Answerable from the question:** someone who learned the idea must be able to produce the answer without guessing what the author had in mind. "Which role finds the most defects?" has an open answer space; name the options in the question or drop the card. And only one answer may be right: if someone who knows the topic could give a different answer that is also correct, add the context that rules it out. Open questions are the usual offenders ("Why…?", "what is the likely cause?", "what should you add?", "what does X give that Y can't?"), since several answers are often true (cost, latency, accuracy): naming the kind of answer ("what accuracy problem…?") is not enough when that kind has several members. Describe the one effect and ask for its name ("…the model overlooks the relevant passage when it sits mid-prompt. What is this effect called?"), or make it a choice between two named options. A short topic label at the start of the front ("Evals: …") is often enough, as long as it shares no word with the answer (not "Evals:" on a card whose answer is "eval set"), and it keeps a term that means different things in different fields from being read the wrong way.

## Prerequisites come first

The user learns these topics from the cards, so a card may only use a concept the deck has already taught. Before adding a card:

- List every term it relies on (confusion matrix, few-shot, class balance, ROC curve, F-beta...). For each one, find the card that introduces it, in the same or an earlier stage. If there isn't one, write that card first.
- Introduce a concept with the plain questions a newcomer would ask, each its own card: **What is X? What problem does it solve? Why is it built this way** (e.g. why F1 uses a harmonic mean)? Cards about edge cases and tradeoffs come after those.
- **No lone cards.** A concept that earns a card gets two to four, each from a different angle: what it is, why it works that way, how it differs from its nearest neighbor, when you'd reach for it. One isolated card is easy to forget and hard to use. Never more than four on one concept in one batch; keep the strongest. A card that names the same idea under another term (a technique and the ability behind it) is the same angle, not a new one. Be strict about which concepts get in, and each angle must still pass every rule under "What earns a card" on its own; never pad a concept with a weak card.

## Writing the front

- **Self-contained.** The card must make sense alone, shuffled among 200 others, months later. Define any term it relies on inside the card, or use only terms standard in the field. Never assume another card was seen first.
- **A concrete "you" scenario** in plain, complete sentences, then the question. No telegraphic fragments ("Test for whether something belongs in input?") and no compressed jargon.
- **Name the choices** when there are two or three: "Which eval step costs more: inference or scoring?" Name them in every card, never "which kind?" shorthand that leans on a sibling card. This holds for a description→name card too: when the name is one of two or three of its kind, end with them ("…What kind of error is this: a false positive or a false negative?").
- **Keep the wording short.** A rewrite that adds clauses to "set up context" often reads worse than the original. If the original was clear, keep it and fix only what was wrong.
- **One idea that has two parts stays one note.** "Raising the threshold: precision goes up, recall goes down" is a single relationship. Write it as one Cloze note (`precision {{c1::rises}}, recall {{c2::falls}}`): Anki makes a card per blank from one note, so the idea stays together without two separate notes.
- **For a term, give the description and ask for the name**, not the reverse: "You split a bundled PDF into its component documents. What is this step called?" → **Document segmentation.** Describe it without the name's words or their roots: for overfitting, not "fit"; for a held-out set, not "held", "kept out" or "set aside".

## The rule that matters: one fact per card

A card is studyable only if its back can be recalled **exactly**: one word, a number, or a short clause. The user has rejected cards for being "too broad/vague". So:

- **Split** compound ideas. "Synthetic vs real data" becomes "main advantage of synthetic?", "main weakness of synthetic?", "one job only real data can do?"
- **The answer is only what the question asks.** A card asking for a metric's name answers with the name; its formula goes in the Why/Example line or on its own card.
- **Prefer scenarios to definitions.** Not "What is a false gold label?" but "An answer key lists a fact that isn't in the input. Which metric drops for every system?" → **Recall.**
- Use **Cloze** for definitions, formulas and three-part structures: `CER = character {{c1::edit distance}} ÷ {{c2::reference length}}`.
- No back longer than one sentence. Context goes in an optional `Why/Example` line, never in the answer itself.

Bad → good:

| bad | good |
|---|---|
| Q: What is pooled recall? A: A label-free technique where the union of systems' outputs… (3 sentences) | Q: In pooled recall, what serves as the pseudo answer key? A: **The union of all systems' outputs.** |
| Q: Grounding vs attribution? A: paragraph | Cloze: Grounding is a {{c1::noun}}; attribution is a {{c2::verb}}. |
| Q: Resuming a half-finished eval after a prompt change produces what kind of run? | Q: You start an eval, pause it, change the prompt, then resume it. Which prompt does the score reflect? A: **A mix of both.** |
| Q: A cache key for saved model outputs must include what, beyond model and settings? | Q: You're building a cache key for model outputs. It already includes the model and its settings. What else must it include for caching to stay correct? A: **A version or hash of the prompt.** |
| Q: Which eval step is expensive and which is cheap: inference or scoring? | Q: Which eval step costs more: inference or scoring? A: **Inference.** |
| Q: You put all 50 retrieved passages in the prompt instead of the top 5. What accuracy problem do the extra 45 cause? (several are right) | Q: You put all 50 retrieved passages in the prompt instead of the top 5. The model now misses the relevant passage when it sits in the middle of the prompt. What is this effect called? A: **Lost in the middle.** |
| Q: Your edits start to fit quirks of those 30 examples. What is this called? ("fit" gives away overfitting) | Q: Your prompt scores 95% on the 30 examples you edited it against and 70% on new inputs. What is this called? A: **Overfitting.** |
| Cloze: A {{c1::noise floor}} is how much outputs differ across {{c2::reruns}}… (coined term) | Q: You rerun an unchanged eval and the score moves 3 points. A prompt change then gains 2. What can you conclude? A: **Nothing yet: the gain is within run-to-run variation.** |
| Q: An automated check fails when a gold value appears on an input page. What is it called? A: A truth-leak check. | Drop it: the name is session jargon, and the lesson (don't put answers in the input) is obvious. |

## Vary the shape

The media and mnemonic rules below apply to every batch; the format cap applies when `cards.py check` says the deck is over it. A deck where every card is the same plain question gets static. Aim for no more than about 85% of a deck's notes in one format (note type, `type::` tag, with or without media), or the charter's `Variety:` line where it has one; `Variety: none` means keep the deck uniform.

- **Variety is a tiebreaker, never a reason to write a worse card.** When the content has one right shape, it gets that shape, even in a deck already over the cap: a formula is still a cloze in a deck of cloze formulas. Only when two shapes would teach equally well does the under-used one win.
- **Shapes to pick from**, within what the charter allows: a definition, a contrast, a "you see X, what do you do?" scenario, predict-the-result, spot-the-error, a cloze; and recognition or production of the same item where the charter has both note types.
- **Look for media first when a card is about something concrete**, without being asked, even when the question isn't about how it looks: a physical thing (an object, a tool, an organism, a place), a structure or process (tiers, a flow, a cycle), something recognized by sight (a colour, a shape), or pronunciation. A picture of the thing gives the card an anchor that text can't. Read `media.md` first and follow it: draw a diagram or find a freely licensed photo. If you can't fetch a licensed photo, propose one (what it would show, and where to find it) or ask for the user's own; never drop it silently. Not for abstract facts, never decorative, never one image across many cards, and never one whose visible content gives the answer away on the front: a title, caption, or axis or part label that names or spells out the answer counts, even when the user drew it. Remove those labels (or move the image to the back) and say why. A charter's `Media:` line overrides this; `Media: none` means no media.
- **Mnemonics are offered, not added**: for an arbitrary fact (a name, a number, an ordered list), propose one or two in your reply and put the one the user picks in the `Why/Example` line or `Extra`. Not for a card the user can reason their way to.

## Last checks before adding

Run every draft through these. They come from the spaced-repetition literature rather than from the user's reviews of real cards, so the rules above win if the two ever disagree. `cards.py check` flags the mechanical cases (yes/no fronts, answer words in the question, whole sets, "an example of", long backs); the judgment is still yours.

- **Make it take effort.** No yes/no questions: rewrite them as what, why or which. The front must not hint at its answer: no option that is obviously the right one, no word from the answer in the question, no cloze whose visible text gives the blank away, and no front that states a cause and asks for its effect when common sense can work the effect out ("…then report the score on those same examples. Too high or too low?"); ask for what the situation is called, why it happens or what to do about it instead. Paired relationships like the threshold example above are the exception, since recalling both halves together is the point.
- **Lists: one item per card.** Never ask for a whole set ("Name the four…"); card each member that matters by what it does, not just its name. For a short list whose order matters, write one Cloze note with a blank per item, in the same order every time; if the items left visible give a blank away, use separate notes. Never ask for "an example of X", which has many right answers: turn it around, name the example and ask what it's an example of. For a procedure, card the decision points (when to take a step, and why), not the sequence of steps: its steps are not an ordered list to cloze, and no card asks which step comes first or next.
- **Separate near neighbors.** When step 3 turns up a card on a similar concept (precision next to recall, few-shot next to fine-tuning), the two will get confused in review. Put the distinguishing feature in the new card's front, or add a `type::contrast` card that names both.
- **Stamp what can go stale.** If the answer depends on a date, a model or library version, a vendor, a benchmark result or a single paper, say so in the question ("As of 2026, …", "In the original RAG paper, …") and tag the source. Better still, card the durable principle behind it and leave the number out. Naming a source is fine when the claim is that source's own; never ask what an article or session said ("what does the post argue about…"), ask about the subject itself.

## Steps

Read `tools.md` in this skill's directory once per session, before the first Anki call. Scripts are in `scripts/`: run each as `python3 -I <this skill dir>/scripts/<name>.py`, with no argument for its usage. Drafts go in a scratch JSON list of cards, `{"deck", "stage", "model", "fields", "tags", "first"}`.

1. **Read the charter** of the subject deck. Then restate what was just taught as a few one-point sentences, and draft cards so that each one tests exactly one of them, against the charter and the rules above. A point you can't state in one sentence needs splitting before it becomes a card. Mark each point that is an arbitrary fact (a name, a number, an ordered list: nothing you could reason your way to) and draft one or two mnemonics for it now; step 6 offers them.
2. **Write each card's fields**:
   - `Basic`: `{"Front": ..., "Back": ...}`. Bold the key term with `<b>`. An optional context line goes at the end of Back: `<br /><br /><small><b>Why/Example:</b> one sentence</small>`.
   - `Cloze`: `{"Text": ..., "Back Extra": ""}`, or the second field's name in the collection if it differs.
   - Any other note type the charter names: fill its fields the way Conventions says (`anki_note_types_get` lists them). For an extra type's (`charters.md` lists them, such as `<Deck> · Vocab Recognition` and `<Deck> · Vocab Production`), read its guide first, `note_types/<id>/guide.md` in this skill's directory.
   - `Source`, only on a note type that has that field (stock `Basic` and `Cloze` don't): where the point comes from when it has a citable origin (a book and chapter, a paper, a docs page, a URL), else `""`. Be as specific as the user was (keep the chapter, page or section they named), and add nothing they didn't give: no edition, publisher or year from memory. Never a client, project or session name, the same as tags.
   - `Feedback`, only on a note type that has that field (stock `Basic` and `Cloze` don't): send it as `""` when adding. It's the user's note on a badly made card, so never write to it or clear it when changing a note, except as `feedback.md` says.
   - Tags: the charter's prefix (`<prefix>::<area>::<topic>`), `type::definition|contrast|application|formula`, and `src::<topic>` so a batch can be found together. Name the topic, never the project or session it came from: no client, module or dataset names in tags either.
   - **Order**: new cards are studied in the file's order, after those already queued. Put prerequisites first, and give a card `"first": true` when it must come before new cards the deck already holds.
3. **Reread each front as someone who knows the topic**, before the script: could they give a different answer that is also right (write down two other answers they might give, and if either is right, name the situation, the mechanism or the options: "what signal can it use?", "what does this let you do?" and "what is the prompt missing?" each have several), could someone who doesn't know the topic answer from the front's own wording ("the same 30 examples" against "new inputs" already says the edits fit those examples), and write down the answer's key words and their roots and look for each in the front, a cloze's visible text and any gloss on an option included ("the dev set (examples you tune on)" answers "which set do you tune against?")? The script can't judge either, and it may not run at all. Then **check the deck.** Save the `anki_notes_summary(deck: "<subject>")` reply (every page, while `has_more`) into one file, and run `cards.py check <drafts.json> <pages.json> --prefix <charter's tag prefix>`, adding `--skip <checks>` when the charter's Conventions has a `Lint skip:` line. It reports, in one go:
   - **mix**: if the top format is over the target, follow "Vary the shape".
   - **lint**: fix every error and every warning, or say in your reply why a warning is wrong for that card.
   - **matches**: for each draft, the deck's notes and the batch's earlier drafts worded most like it, across every note type; decide from those which drafts repeat a card (drop them) or need a near-neighbor contrast. A score of 1.00 is the same first field, which the server reports as a duplicate.

   For prerequisites, search with `deck:"<subject>"` plus key terms. Search each term as a whole word with `w:term`, so a short stem doesn't match unrelated words, and include its other forms (`w:embedding or w:embeddings`), since `w:` doesn't match plurals or other inflections. For a word in a language deck, also search its dictionary form, because the deck may already hold another inflection of it. Write any missing prerequisite card first.
4. **Pick the stage**: the earliest stage subdeck that already teaches everything the card relies on. If no stage fits, propose a new one to the user instead of guessing, and show the drafts as they'd be added, with the picture each would get or that you'd propose. Run `check` again after any change; it refuses a card without a stage.
5. **Add**: make the `anki_notes_create_and_queue` call that `check` prints last, as it is. That one call adds the cards, skips duplicates, places `first` cards and syncs; `tools.md` covers a missing stage deck and the error codes.
6. **Report** in one line: how many were added, to which deck and stage, their fronts in short form, and whether the sync succeeded. Name any duplicates the server skipped. When a card holds an arbitrary fact (a name, a number, an ordered list), end the reply with one or two mnemonics for it for the user to pick from, as "Vary the shape" says; none for a fact they can reason out. When media was added or considered, add one line saying which cards got which file and which were considered but skipped, and why ("Media: solera diagram on 2 cards; no photo for the manzanilla card, none freely licensed"). If you removed labels from an image or moved it to the back, say it was because they gave the answer away. On `FULL_SYNC_REQUIRED`, the cards *were* saved on the Anki server but not synced to AnkiWeb: say exactly that (never "nothing was saved" or "not added"), say a change made on another device means a full sync is needed, leave its direction to the user, and don't offer to add the cards again.

If a script can't run, or fails for a reason other than the cards (a tool changed, say), make the same checks and calls by hand, following every step.

For a bulk restructure (re-reviewing or rebuilding a whole stage), read `stage-rebuild.md` first and follow it.

To work through the user's feedback on cards ("incorporate my feedback", "fix my cards from my feedback"), read `feedback.md` first and follow it.

When the user corrects something this skill itself got wrong (a step it skipped, a rule that misled you, a script that failed for a reason other than the cards), fix it for them first. Then offer it to the plugin's issue tracker, even when the skill's text already says the right thing: a rule that wasn't followed needs clearer wording or a check, and the plugin only learns that from a report. Offer it as `plugin-issues.md` says, titled `anki-notes: <what went wrong>`, with no template, each in its own issue. Never make a Claude Code `SendFeedback` draft for it: that goes to Anthropic, and the plugin never sees it.

Edits to existing cards (`anki_notes_update_fields`) keep review history. Never delete notes yourself: retire them with `anki_notes_retire` (tags them `to-delete` and suspends their cards) and tell the user, who deletes them in the browser.

## When Anki can't be reached

The Anki tools are missing, or a call fails because the server can't be reached (connection refused, a timeout). Then stop writing, and:

1. Say so in one line that names the cause and that nothing was saved: "Couldn't reach Anki (connection refused). Nothing was saved."
   When the Anki tools are missing altogether (no call was made, so none failed), the server was never connected. Follow that line with how to connect it on the surface you're on:
   - **claude.ai** (web, desktop chat, mobile): installing the plugin doesn't connect its server. Open the anki-notes plugin under Customize → Plugins, go to its Connectors tab, and add or connect `anki`, then sign in.
   - **Claude Code**: run `/mcp` and sign in to the plugin's `anki` server.
2. Show the drafted cards in full, as the JSON list you'd add, so the conversation keeps them. For a charter, show its approved text. Save nothing anywhere else.
3. Keep teaching. Don't block the lesson on it.

When the user says Anki is back ("it's connected", "try again"), take the drafts from earlier in the conversation and run every step above on them: read the charter, check overlap and prerequisites, pick the stage, then add. Those checks may never have run. A draft the user already approved stays approved, even in an Ask deck. Re-sending an add is safe; `tools.md` ("Resending after an interruption") says how to report what it finds.
