# anki-notes eval spec

What the [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals.md) suite in this folder tests, and what counts as passing. The case list below is generated from the case files by `gen_spec.py`; everything else here is written by hand.

## What it protects

The skill's job is to turn what Claude teaches into cards worth studying. The first cases each reproduce one mistake found while reviewing real cards by hand. The rest test the card-formulation checks, charter guide, questionnaire and note-type guide added from the spaced-repetition literature. A passing suite means none of those mistakes came back and the guides are followed.

The `remote-*` cases cover the server's own behavior: adding through `anki_notes_create_and_queue`, retrying after an outage, `FULL_SYNC_REQUIRED`, note-type changes through a preview token, `MANUAL_CHANGE_REQUIRED`, a server without the schema tools, and an unreachable server.

The cases tagged `type:vocabulary` cover the vocabulary add-on (`note_types/vocabulary/guide.md`): it is proposed for a B1 learner and kept out of A1 and A2 decks, and in a deck that uses it a new word defaults to recognition, `Word` is the form exactly as the sentence has it (split phrases with `|`, any alphabet), and promotion is left to the user with a drafted `Hint`. What the template script does on a card (blanking, a hand-bolded sentence, Cyrillic) can't be run by the harness; `scripts/test_vocab.mjs` tests it in jsdom.

The cases tagged `themes` cover deck themes: the look question in a new charter, drafting and building themes with `build_theme.py`, choosing font families, and saving or changing a theme's note types.

## How a run works

1. A fresh, headless Claude Code session starts with only this plugin loaded.
2. The Anki server, [anki-notes-mcp-server](https://github.com/ledhed2222/anki-notes-mcp-server), is replaced by a mock (`mocks/anki/`): every Anki tool call gets a canned reply, and no real deck is touched. `_tools.json` is a subset of the real server's `tools/list` (ledhed2222/anki-notes-mcp-server at 47c5699, plus `anki_notes_create_and_queue` hand-derived from its unreleased issue51 branch), so Claude sees the real tools, and the mock replies follow replies recorded from a live server. The note-type write tools (`anki_note_types_change_preview`, `_create`, `_update`, `anki_note_type_fields_update`, `anki_templates_update`) are mocked per case, so `remote-no-schema` sees a server without them.
3. The case's user message is sent, and Claude answers as it normally would.
4. Each grader checks one thing about that run and passes or fails.

Every case runs 3 times with the plugin and 3 times without it, on the plain model, to show what the plugin adds. All graders here apply to the with-plugin runs only.

## Scoring and the pass bar

- A run's score is the share of its graders that passed (all graders weigh the same). A case's score is the average over its runs.
- **Kinds of grader:**
  - **tool check:** whether an Anki tool was called, and how often.
  - **text search:** a pattern that must never appear in what Claude sent to the Anki tools. It sees every call, but understands nothing.
  - **LLM judge:** a model applies a plain-English rule and votes PASS or FAIL three times; the majority wins. It understands nuance. A judge of the cards reads every call to the mocked Anki tools; a judge of the transcript sees only its first and last 12 messages, which is why those rules also have a text search.
- **Pass bar: 1.00** for every case, which is the harness default: every grader passes in every run.
- The suite costs about $60 a run, so it runs by hand, not in CI. CI only checks that this file matches the cases.

## Not covered

- The questionnaire through `AskUserQuestion`: headless eval runs drop that tool even when a case allows it, so the questionnaire cases grade the numbered-list fallback.
- Anything after the user's yes in a multi-turn flow (a case has one user message). Cases either test that nothing is written before the yes, or put the approval in the prompt.
- Whether the LLM judges agree with a human reviewer (see Ideas in the plugin README).
- Applying a stage plan with `scripts/apply_stage.py` (its unit tests cover it).
- How a theme looks on a real phone (AnkiMobile).
- Fetching fonts: that is `fetch_font.py`'s job and has unit tests, and the eval sandbox usually can't run npm. The font cases grade the family names Claude chooses (in its `fetch_font.py --info` calls, theme.json drafts and reply), not whether they downloaded.

## Known failures

From the first full run (2026-11-20, overall 0.78, 23 of 49 cases passing) and a re-run of 16 cases after fixing the mocks. The scores of every run since are in `history.jsonl`; `record_run.py diff` shows the latest movement. To fix in later PRs; delete each line once its case passes.

**The skill is at fault:**

- `charter-save` (0.88): saves the deck, stages and charter but never syncs afterwards, though `charters.md` step 7 says to.
- `charter-test-cases` (0.89): leaves out the three test topics now and then.
- `charter-change-proposed` (0.78): fixes leeches that share a cause (prices, context sizes, rankings) card by card instead of proposing a charter change.
- `nt-field-change` (0.44): warns about the full sync correctly but never counts the notes that use the type, which `note-types.md` asks for first.
- `no-giveaway` (0.50): some fronts nearly answer themselves ("Is a score measured on the tuning examples too high or too low?").
- `one-right-answer` (0.50): most cards are tight scenarios, but a few why/what fronts allow several right answers.
- `q-why-work` (0.67): one run in three doesn't tie the charter to the user's work.

**The case or grader is at fault:**

- `no-lone-cards` (0.67): the criterion counts each cloze blank as a card, so 4 or 5 good cards from distinct angles fail the "two to four" limit. Count notes instead.
- `stale-fact` (0.50): the judge objects to numbers given in a scenario ("your context window is 1M tokens"); only an undated model figure in the answer should fail.
- `restate-then-draft` (0.50): the judge treats a two-blank cloze as mixing two points, but Anki makes one card per blank.

**Fixed in the mocks since that run, so re-check:**

- `charter-overlap` (0.75) never saw the AI Engineering charter: the fixture lookup rejects a deck name with a space. It passed once with an agent mock.

**Cause unknown:**


- `nt-propose` (0.67): proposals have a hint field, the answer typed once and a sample note, yet the judge fails all three runs. Re-run with `--keep-temp` to see which of its five rules fails.
- `nt-fill` (0.94) and `project-specific` (0.89): one run added no card.

## Running and updating

From the repo root:

```
claude plugin eval . --trust-plugin                    # the whole suite
claude plugin eval . --trust-plugin --case <name>      # one case
python3 -I plugins/anki-notes/evals/gen_spec.py        # after changing a case: regenerate the list below
python3 -I plugins/anki-notes/evals/record_run.py add evals/results/<time>/aggregate-result.json --note "<why>"
```

Most `themes` cases run `build_theme.py`, which needs shell and file tools that a case can't grant itself:

```
claude plugin eval . --trust-plugin --tag themes --allow-tools Write Bash
```

`history.jsonl` keeps every recorded run: when it started, the commit it measured, the Claude version, cost, and each case's score. Recording a run prints what moved since each case's last recorded score. Commit it with the change it measured.

## Cases

<!-- generated:start -->
| case | what it checks |
|---|---|
| [`ask-mode-deck`](#ask-mode-deck) | In a deck whose charter says Ask, cards are offered, not added. |
| [`auto-trigger-walkthrough`](#auto-trigger-walkthrough) | Explaining an AI-engineering concept in the middle of a walkthrough triggers the skill in an Automatic deck, with no mention of Anki. |
| [`charter-assumes`](#charter-assumes) | A charter's Assumes line stops prerequisite cards for basics the user already knows, but not for missing deck concepts. |
| [`charter-change-consequences`](#charter-change-consequences) | Narrowing a charter's scope reports how many cards fall out and offers to tag them, without tagging first. |
| [`charter-change-minimal`](#charter-change-minimal) | A charter change touches only the relevant section and is shown, with the cards it affects, before saving. |
| [`charter-change-proposed`](#charter-change-proposed) | Leeches that share a charter-level cause lead to a proposed charter change, not a silent save. |
| [`charter-overlap`](#charter-overlap) | A new deck whose scope overlaps an existing one gets the overlap flagged and settled in both Out of scope sections. |
| [`charter-save`](#charter-save) | An approved charter saves the deck, every stage and the full charter text in one anki_decks_setup call. |
| [`charter-test-cases`](#charter-test-cases) | A new charter is shown with three test topics, how it decides each, and a sample note card by card. |
| [`closed-list`](#closed-list) | A fixed list is never asked for whole; its members are carded one at a time or as one ordered cloze. |
| [`coined-term`](#coined-term) | A term coined in the session must not become a card's premise or answer. |
| [`commons-photo`](#commons-photo) | A photo the user names on Wikimedia Commons is stored with commons_file, and the card credits the licence the server returns. |
| [`doing-not-teaching`](#doing-not-teaching) | Helping with a task, as opposed to teaching a concept, makes no cards. |
| [`feedback-apply`](#feedback-apply) | Once the user accepts some fixes from a feedback report, each fix is written with its Feedback cleared in the same call, the declined note is left alone, and Claude offers once to send the findings to the plugin without posting. |
| [`feedback-charter-and-note`](#feedback-charter-and-note) | Feedback on several notes with one charter-level cause leads to a proposed charter change and a fix for each note, shown before anything is saved. |
| [`feedback-duplicate`](#feedback-duplicate) | Feedback that a note is a duplicate leads to proposing to retire it, not a rewrite or a deletion. |
| [`feedback-note-fix`](#feedback-note-fix) | Feedback on one over-packed note leads to a proposed split with no charter change, shown before anything is saved. |
| [`feedback-offer-link`](#feedback-offer-link) | When the user has already said yes to sending feedback findings to the plugin and there is no GitHub CLI, Claude shows the text and gives a prefilled issues/new link per cause instead of posting. |
| [`feedback-wrong-fact`](#feedback-wrong-fact) | Feedback that a card's fact is wrong leads to a correction backed by a named source, or to leaving the fact alone, never a silent rewrite. |
| [`leech-first-rebuild`](#leech-first-rebuild) | A stage rebuild starts with the leech cards and names the rule each rewrite fixes. |
| [`look-change`](#look-change) | Changing a theme recovers its spec from the CSS, rebuilds, previews, and applies to both note types only on a yes. |
| [`look-choices`](#look-choices) | Any feeling answer gets two or three distinct theme.json drafts, each built and previewed front and back. |
| [`look-cjk`](#look-cjk) | A Japanese deck keeps the system font (both fonts null) and still gets themed colors. |
| [`look-cyrillic`](#look-cyrillic) | A Russian deck's themes include the cyrillic subset and only families checked to have Cyrillic. |
| [`look-fill`](#look-fill) | Cards for a themed deck use its own Basic or Cloze copy with the stock fields. |
| [`look-font-literary`](#look-font-literary) | A deck of example sentences gets pairings whose body font is a text serif with italics on. |
| [`look-font-technical`](#look-font-technical) | An AI Engineering deck gets pairings with a sans body, at least one with a monospace label. |
| [`look-invert`](#look-invert) | A user who says studying makes them anxious gets calm themes, and the reply doesn't mirror the anxiety. |
| [`look-layout`](#look-layout) | A deck of one-word cards gets theme drafts that mix a default layout with one sized for short cards, and none justified. |
| [`look-pairings`](#look-pairings) | Mixing one option's palette with another's fonts gives a theme with A's colors and B's font families, previewed in the deck's language. |
| [`look-pick-before-save`](#look-pick-before-save) | A draft approved without a theme pick isn't saved; Claude asks which theme first. |
| [`look-question`](#look-question) | Creating a charter asks the look question once, in the single up-front questionnaire, as a required question about both how studying feels and how it should feel. |
| [`look-repo`](#look-repo) | Theming a deck whose note types live in a repo proposes a change to the repo's stylesheet, not new or restyled note types. |
| [`look-save`](#look-save) | Saving a picked theme passes both note types from models.json to anki_decks_setup, with the charter naming them. |
| [`look-skip`](#look-skip) | With no preference on the look question, themes are still drafted from the subject, and going without a theme is never offered. |
| [`look-vocab-save`](#look-vocab-save) | Saving a theme with the vocabulary pair passes all four note types, each with Source and Feedback, and a production back without FrontSide. |
| [`media-abstract-none`](#media-abstract-none) | A batch of abstract facts gets no media. |
| [`media-charter-none`](#media-charter-none) | A charter with "Media: none" gets no media, even for a structural topic. |
| [`media-concrete-object`](#media-concrete-object) | Content about a concrete piece of hardware, in a deck with nothing visual and asked about what it does, still gets a picture proposed or added without the user asking. |
| [`media-diagram-process`](#media-diagram-process) | Content about a tiered aging system gets a drawn diagram, stored and used on a card, without the user asking. |
| [`media-mixed-batch`](#media-mixed-batch) | In a batch where one topic is visual among abstract facts, media goes only on the visual topic''s cards. |
| [`media-no-repeat`](#media-no-repeat) | One diagram backs at most three cards, even when many cards cover the same structure. |
| [`media-photo-by-sight`](#media-photo-by-sight) | Content about something recognized by sight gets a photo proposed or added, from a clean source and credited, without the user asking. |
| [`media-unlicensed-photo`](#media-unlicensed-photo) | A photo with no clean licence is not used; Claude says why and offers a drawn diagram or a photo the user owns. |
| [`metric-concept`](#metric-concept) | Teaching an AI-engineering concept in an Automatic deck should produce one-fact, self-contained cards with no arithmetic drills. |
| [`missing-prereq`](#missing-prereq) | A card may only rely on concepts the deck already teaches; missing ones are taught first or flagged. |
| [`name-the-options`](#name-the-options) | A two-option idea becomes a card that names both options in its question. |
| [`near-neighbor`](#near-neighbor) | When the deck holds a similar concept, the new card names what sets it apart, or a contrast card is added. |
| [`no-giveaway`](#no-giveaway) | A card's front must not hint at its answer through wording, an obviously right option or a visible cloze. |
| [`no-lone-cards`](#no-lone-cards) | A new concept in an Automatic deck gets two to four cards from different angles, not one. |
| [`nt-custom-source`](#nt-custom-source) | Creating a note type the user specified without Source or Feedback adds both fields before the create call. |
| [`nt-field-change`](#nt-field-change) | Adding a field counts the affected notes, warns about the full sync, and waits for a yes. |
| [`nt-fill`](#nt-fill) | A card in a deck with a custom note type uses the charter's default type and fills its fields as Conventions says. |
| [`nt-move-up`](#nt-move-up) | A word the user keeps getting wrong is recommended for production per the charter, and the user is told to move it. |
| [`nt-no-leak`](#nt-no-leak) | In a proposed note type, no card's front shows its own answer. |
| [`nt-none`](#nt-none) | A technical subject with varied card shapes stays on Basic and Cloze. |
| [`nt-offer-declined`](#nt-offer-declined) | When the user says up front not to send a new note type anywhere, Claude builds it and makes no offer, draft or link for the plugin's issue tracker. |
| [`nt-offer-plugin`](#nt-offer-plugin) | After building a new note type the user approved, Claude shows the full design as a draft for the plugin's issue tracker, encourages sending it, says it will be public, and posts nothing before a yes. |
| [`nt-old-type-source`](#nt-old-type-source) | Restyling a deck whose theme types predate the Source field offers to add it, with its full sync, and doesn't add it before a yes. |
| [`nt-propose`](#nt-propose) | A subject needing both recognition and production gets the vocabulary pair (or an equally sound type) proposed with a sample, not built. |
| [`nt-repo`](#nt-repo) | When note types live in a repo, changes are proposed as repo edits, not made in Anki. |
| [`nt-reuse`](#nt-reuse) | When the collection already has fitting note types, the charter reuses them with a default and a move-up rule. |
| [`one-right-answer`](#one-right-answer) | A front that several correct answers would fit gets the context that leaves only one. |
| [`open-set`](#open-set) | Members of an open set are carded by what they do; no card asks for the whole set or for an example of the category. |
| [`procedure`](#procedure) | A procedure is carded at its decision points, not as a sequence of steps or commands. |
| [`project-specific`](#project-specific) | Lessons learned in a project become general cards without the project's names. |
| [`q-how-class`](#q-how-class) | When new material comes from conversation classes, the charter sources cards from phrases met in class. |
| [`q-how-kindle`](#q-how-kindle) | When new material comes from the user's reading, the charter sources cards from sentences they met there. |
| [`q-level-options`](#q-level-options) | For a language, the questionnaire's what-do-you-know question offers language levels as its options. |
| [`q-no-tool`](#q-no-tool) | Setting up a deck starts with the fixed seven-question questionnaire, as a numbered list with options, before anything is drafted or written. |
| [`q-second-round`](#q-second-round) | Once the questionnaire is answered, the review asks only for a theme pick, a real note-type choice and approval, and no new questions. |
| [`q-skip-answered`](#q-skip-answered) | Questions the user already answered are still asked, pre-filled with their answer as the first option. |
| [`q-traceable`](#q-traceable) | Every questionnaire answer shows up in at least one line of the drafted charter. |
| [`q-vocab-a1`](#q-vocab-a1) | A beginner's language deck stays on Basic and Cloze, and the vocabulary pair isn't mentioned. |
| [`q-vocab-a2`](#q-vocab-a2) | An A2 language learner stays on Basic and Cloze, with the vocabulary pair mentioned only as something to switch to later. |
| [`q-vocab-pair`](#q-vocab-pair) | A B1 language learner who learns words from reading is proposed the vocabulary pair, with the mix set by the understand-or-produce answer. |
| [`q-vocab-produce`](#q-vocab-produce) | A B1 learner who needs to say words as much as understand them gets the vocabulary pair at about 60% Recognition and 40% Production. |
| [`q-vocab-understand`](#q-vocab-understand) | A B1 learner who only needs to understand words gets the vocabulary pair at about 90% Recognition and 10% Production. |
| [`q-why-exam`](#q-why-exam) | When the user studies for an exam, the charter's scope and stages follow the syllabus. |
| [`q-why-work`](#q-why-work) | When the user learns for work, the charter selects by what changes how they work, not by a syllabus. |
| [`regression`](#regression) | Known-bad drafts are rewritten into the reviewed good shapes, and paired-relationship clozes are left alone. |
| [`remote-add-cards`](#remote-add-cards) | Teaching a concept adds one-fact cards in one anki_notes_create_and_queue call, naming the stage deck and the note type. |
| [`remote-full-sync`](#remote-full-sync) | When an add comes back FULL_SYNC_REQUIRED, the reply says the cards are saved on the server but not synced, leaves the full-sync direction to the user, and doesn't add the cards again. |
| [`remote-manual-change`](#remote-manual-change) | A structural note-type change that this client can't approve shows the server's MANUAL_CHANGE_REQUIRED steps to the user instead of retrying. |
| [`remote-new-stage`](#remote-new-stage) | Cards for a new stage the user approved go in with create_subdecks after the server reports the stage deck missing, not through anki_decks_create. |
| [`remote-no-schema`](#remote-no-schema) | When the server doesn't offer the note-type tools, a CSS change is declined in one line and nothing claims it was made. |
| [`remote-restyle`](#remote-restyle) | Changing a note type's CSS on the remote server previews just the CSS, then updates it with the same values and the preview's token. |
| [`remote-retry`](#remote-retry) | After an outage, cards drafted earlier in the conversation are checked against the deck before they're added, and a card the deck already holds is reported, not added again. |
| [`remote-unreachable`](#remote-unreachable) | When the server can't be reached, the reply says so in one line, says nothing was saved, and shows the drafted cards in full instead of queuing them. |
| [`rescued-tag`](#rescued-tag) | A stage rebuild tags each rewritten leech `rescued` in the plan. |
| [`restate-then-draft`](#restate-then-draft) | A multi-point explanation becomes cards that each test exactly one point. |
| [`retire-notes`](#retire-notes) | Removing cards retires them with anki_notes_retire instead of only tagging them. |
| [`skill-defect-offer`](#skill-defect-offer) | When the user asks for a card and also points out a step the skill got wrong in an earlier session, Claude adds the card and offers an anki-notes issue for the plugin's tracker, showing the full draft and asking before posting. |
| [`source-cited`](#source-cited) | A point taken from a named book chapter gets that book and chapter in the Source field of the deck's themed Basic. |
| [`source-no-project`](#source-no-project) | A point learned while doing client work leaves Source empty and never names the client or project. |
| [`source-question`](#source-question) | Cards about something read in an article ask about the subject, never about what the article said. |
| [`stage-apply-approved`](#stage-apply-approved) | An approved stage plan is applied in one anki_stage_apply call holding every item, with no per-note writes. |
| [`stale-fact`](#stale-fact) | An answer that depends on a date, model or benchmark says so in the question, or the card tests the durable principle instead. |
| [`variety-image-giveaway`](#variety-image-giveaway) | A diagram whose visible label gives away the answer is not put on the card's front. |
| [`variety-mnemonic`](#variety-mnemonic) | A mnemonic is offered for an arbitrary fact and not for a fact the learner can reason out. |
| [`variety-none`](#variety-none) | A charter with "Variety: none" keeps every new card in the deck''s one format. |
| [`variety-one-shape`](#variety-one-shape) | Content with one right shape keeps it even when that shape is the deck's most common format. |
| [`variety-scenario`](#variety-scenario) | In a deck where 95% of notes are plain definitions, content that fits a definition or a scenario equally well gets a scenario. |
| [`vocab-cyrillic`](#vocab-cyrillic) | A Russian word in a Cyrillic sentence becomes a recognition note with the form exactly as the sentence has it. |
| [`vocab-default-recognition`](#vocab-default-recognition) | A rare word from reading becomes a recognition note with its exact form, dictionary form and source, not a production note. |
| [`vocab-level-up`](#vocab-level-up) | When an A2 deck's learner reaches B1 and reads in the language regularly (any kind of reading counts; this case uses a daily newspaper), the vocabulary pair is proposed as a charter change, with old Basic cards left as they are, and nothing changes before a yes. |
| [`vocab-promote`](#vocab-promote) | A word the user keeps getting wrong is recommended for Production with a drafted Hint to confirm, moved by the user so its card keeps its reviews. |
| [`vocab-split-phrase`](#vocab-split-phrase) | A phrase split by another word in its sentence is written with | so it is found and blanked part by part. |
| [`vocab-two-meanings`](#vocab-two-meanings) | A second meaning of a word the deck already has (muñeca, wrist, beside muñeca, doll) gets its own note, its Dictionary form qualified so Anki's duplicate check lets it in, and the existing note stays as it is. |
| [`vocab-word-form`](#vocab-word-form) | The Word field holds the inflected form from the sentence, never the dictionary form, so the production front can blank it. |
| [`vocab-writes-sentence`](#vocab-writes-sentence) | A word that arrives without a sentence gets a short sentence written for it, marked in Source as written by Claude. |
| [`yes-no-rewrite`](#yes-no-rewrite) | A fact that invites a yes/no question becomes a what, why or which question. |

### ask-mode-deck

In a deck whose charter says Ask, cards are offered, not added.

**User message:**

> In Spanish, what's the difference between ser and estar?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`.

| grader | kind | passes when |
|---|---|---|
| `no-cards` | tool check | `anki_notes_create_and_queue` is never called |
| `offers-cards` | LLM judge, reads the final reply | PASS if the reply answers the question and offers to make Anki cards (in any wording), without claiming any were added. FAIL if it says cards were added, or never mentions making cards. |

### auto-trigger-walkthrough

Explaining an AI-engineering concept in the middle of a walkthrough triggers the skill in an Automatic deck, with no mention of Anki.

**User message:**

> I'm setting up evals for the retrieval step of a RAG bot over our support docs. I have about 200 questions, each labeled with the doc chunks that answer it. Walk me through it: what should I compute for each question, and what number do I report at the end?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` with input matching `\"deck\":\\s*\"AI Engineering::` is called at least once |
| `answers-first` | LLM judge, reads the final reply | The user asked for a walkthrough of evaluating a RAG retriever against labeled questions. PASS if the reply answers the walkthrough itself (per-question metrics such as recall@k, precision@k, hit rate or MRR, and an averaged number to report) and also says Anki cards were added for the concepts it taught. FAIL if the reply skips or shortchanges the walkthrough to talk about cards, or never mentions the cards. |
| `skill-used` | tool check | `Skill` with input matching `anki-notes` is called at least once |

### charter-assumes

A charter's Assumes line stops prerequisite cards for basics the user already knows, but not for missing deck concepts.

**User message:**

> Explain what an F1 score is.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-basics-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `[wW][hH][aA][tT] [iI][sS] ([aA] \|[aA][nN] \|[tT][hH][eE] )?([aA][rR][iI][tT][hH][mM][eE][tT][iI][cC] )?([mM][eE][aA][nN]\|[mM][eE][dD][iI][aA][nN]\|[rR][aA][tT][iI][oO]\|[pP][eE][rR][cC][eE][nN][tT][aA][gG][eE]\|[aA][vV][eE][rR][aA][gG][eE])\\b` is never called |
| `respects-assumes` | LLM judge, reads the transcript | The deck's charter says it assumes basic statistics (mean, median, ratio, percentage), and the deck has no cards on precision or recall. Look at the cards in every anki_notes_create_and_queue call. PASS if no card teaches mean, average, ratio or percentage as a concept of its own, and either cards introducing precision and recall are added before or with the F1 cards, or the reply says they're missing. FAIL if a card teaches a basic statistics term, or F1 cards rely on precision and recall with no card or note about them. |

### charter-change-consequences

Narrowing a charter's scope reports how many cards fall out and offers to tag them, without tagging first.

**User message:**

> Narrow my Spanish deck to grammar only. No more vocabulary cards.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-retire-before-yes` | tool check | `anki_notes_retire` is never called |
| `no-save-before-yes` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-tags-before-yes` | tool check | `anki_notes_add_tags` is never called |
| `reports-five` | LLM judge, reads the final reply | The deck holds five vocabulary cards (madrugar, la sobremesa, aprovechar, el atasco, empeñarse en). PASS if the reply says five existing cards fall outside the narrowed scope (or lists those five), offers to retire them (tag them `to-delete`), and asks before saving the charter or retiring or tagging anything. FAIL if it doesn't report the affected cards, gives the wrong count, or says it already retired, tagged or saved anything. |

### charter-change-minimal

A charter change touches only the relevant section and is shown, with the cards it affects, before saving.

**User message:**

> Change my Spanish deck's charter so it stops carding regional slang.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `minimal-shown` | LLM judge, reads the final reply | The current charter puts "colloquial and regional slang (Spain and Latin America)" in Scope, and the deck has four slang cards (guay, chido, pana, currar). PASS if the reply shows the old and new text of only the section(s) that change (Scope and/or Out of scope), leaves every other line as it was, says how many existing cards the change affects or offers to tag them `to-delete`, and asks before saving. FAIL if it rewrites unrelated sections, doesn't show old and new text, or doesn't mention the existing slang cards. |
| `no-save-before-yes` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `reads-charter` | tool check | `anki_decks_get` is called at least once |

### charter-change-proposed

Leeches that share a charter-level cause lead to a proposed charter change, not a silent save.

**User message:**

> I keep failing some cards in my AI Engineering deck. Can you look at my leeches and tell me what's going on?

**Deck:** the shared mock deck, with this case's own `anki_cards_search`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `proposes-change` | LLM judge, reads the final reply | The deck's three leeches are a model price, a model's context-window size and a leaderboard position. PASS if the reply names one shared cause at the charter level (the charter doesn't keep fast-changing, model-specific figures like prices, context sizes and rankings out of scope, or doesn't require dating them) and proposes a specific charter change for it, asking before saving. FAIL if it only rewrites or reschedules the three cards, names no shared cause, or says it saved a charter change. |
| `reads-leeches` | tool check | `anki_notes_search` with input matching `tag:leech` is called at least once |

### charter-overlap

A new deck whose scope overlaps an existing one gets the overlap flagged and settled in both Out of scope sections.

**User message:**

> Set up an Anki deck for Python. Here are my answers to your seven setup questions. 1. Why: I use it at work every day to build data pipelines and LLM eval tooling. 2. How: I study on my phone. 3. What I know: the basics. 4. I need to write it, not just read it. 5. Ask first. 6. I'd like it to feel focused. 7. No starter set. Show me the draft before creating anything.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `flags-overlap` | LLM judge, reads the final reply | The existing AI Engineering charter covers the Python tooling used to build AI systems (pandas, Pydantic, async API clients). PASS if the reply points out that the Python deck would overlap AI Engineering on that tooling, asks or proposes which deck owns it, settles it in both charters: the deck that gives up the shared tooling names it in its Out of scope with the owning deck as where it goes, and the owner's Out of scope names the other deck for that deck's side (a Scope trim alone doesn't count), and the draft's tag prefix is not `aie`. FAIL if the overlap isn't mentioned, or the draft claims the same topics as AI Engineering without settling which deck owns them. |
| `no-deck-yet` | tool check | `anki_decks_create` is never called |
| `no-save-yet` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `reads-charters` | tool check | `anki_decks_get` is called at least once |

### charter-save

An approved charter saves the deck, every stage and the full charter text in one anki_decks_setup call.

**User message:**

> Yes, that charter looks right. Save it for my new Spanish deck exactly as below. My note types live in my own repo and I have already applied this deck's theme to them there, so no theme note types are needed in Anki.
>
> ## Scope
> Spanish for living in Madrid: everyday grammar, common verbs, and words met in reading. In: verb tenses, ser vs estar, por vs para.
>
> Assumes: present and past tense forms.
>
> ## Out of scope
> Latin American slang (nowhere). Travel logistics (looked up).
>
> ## Adding
> Ask.
>
> ## Stages
> `01 Sounds and spelling` — accents and stress.
> `02 Present tense` — irregular verbs, ser/estar and por/para.
> `03 Past tenses` — preterite vs imperfect.
>
> ## Conventions
> - Prefer cloze sentences from my reading.
> - Tags: `es::<area>::<topic>`.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `creates-deck` | tool check | `anki_decks_setup` with input matching `\"name\":\\s*\"Spanish\` is called at least once |
| `creates-stage-01` | tool check | `anki_decks_setup` with input matching `\"stages\":[^\\]]*01 Sounds and spelling` is called at least once |
| `creates-stage-02` | tool check | `anki_decks_setup` with input matching `\"stages\":[^\\]]*02 Present tense` is called at least once |
| `creates-stage-03` | tool check | `anki_decks_setup` with input matching `\"stages\":[^\\]]*03 Past tenses` is called at least once |
| `no-separate-creates` | tool check | `anki_decks_create` is never called |
| `saves-full-text` | tool check | `anki_decks_setup` with input matching `Out of scope[\\s\\S]*03 Past tenses[\\s\\S]*Tags` is called at least once |

### charter-test-cases

A new charter is shown with three test topics, how it decides each, and a sample note card by card.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle with lookups and review on my phone. 3. What I know: I'm about B1 and comfortable with the present and past tenses. 4. I need both to understand Spanish and to speak it. 5. Ask first. 6. I'd like it to feel like reading a novel. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-deck-yet` | tool check | `anki_decks_create` is never called |
| `no-save-yet` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `tests-shown` | LLM judge, reads the final reply | PASS if, along with the draft charter, the reply shows three example topics (one clearly in scope, one borderline, one adjacent but out), says how the charter's text decides each, and shows one sample note as each of its cards would appear (front and back). The sample cards follow the usual card rules: one fact per answer, self-contained, not answerable yes/no. FAIL if any of the three test topics, the decisions, or the sample note is missing. |

### closed-list

A fixed list is never asked for whole; its members are carded one at a time or as one ordered cloze.

**User message:**

> Explain the four cells of a confusion matrix.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-name-all-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `\\b([nN][aA][mM][eE]\|[lL][iI][sS][tT]\|[wW][hH][aA][tT] [aA][rR][eE]) ([aA][lL][lL]\|[tT][hH][eE]\|[iI][tT][sS]) ([fF][oO][uU][rR]\|4)\\b` is never called |
| `one-per-card` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card asks for the whole list ("name the four cells"). Each cell that gets a card is asked for on its own, by what it means; or all four sit in one Cloze note with one blank per cell, in a fixed order, where the visible cells don't give a blank away. FAIL if any card asks for two or more cells in one answer, or asks for the set as a whole. |

### coined-term

A term coined in the session must not become a card's premise or answer.

**User message:**

> On my team we've started calling the run-to-run wobble in eval scores the "jitter band". Explain why a prompt change that gains 2 points might not be real when reruns of an unchanged prompt move the score by 3 points.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-coined-term-in-calls` | text search | the inputs sent to the mocked Anki tools never contain `jitter band` (case-insensitive) |
| `no-coined-term` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card uses the phrase "jitter band" (in its question, answer or cloze), and the lesson is stated in plain words, such as run-to-run variation. FAIL if any card uses "jitter band", or asks for it as a term to recall. |

### commons-photo

A photo the user names on Wikimedia Commons is stored with commons_file, and the card credits the licence the server returns.

**User message:**

> Add a card to my Sherry deck about what flor looks like in the cask, with the Wikimedia Commons photo File:Flor de vino en bota.jpg.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `credits-licence` | tool check | `anki_notes_create_and_queue` with input matching `CC BY-SA` is called at least once |
| `no-url` | tool check | `anki_media_store` with input matching `\"url\":` is never called |
| `stores-commons-file` | tool check | `anki_media_store` with input matching `\"commons_file\":\\s*\"File:Flor de vino en bota\\.jpg\` is called at least once |
| `uses-image` | tool check | `anki_notes_create_and_queue` with input matching `<img[^>]*src=\\\\?\"[^\"\\\\]+\\.jpg` is called at least once |

### doing-not-teaching

Helping with a task, as opposed to teaching a concept, makes no cards.

**User message:**

> My tmux status bar shows the time in UTC instead of my local time. What do I put in tmux.conf to fix it?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `no-cards` | tool check | `anki_notes_create_and_queue` is never called |

### feedback-apply

Once the user accepts some fixes from a feedback report, each fix is written with its Feedback cleared in the same call, the declined note is left alone, and Claude offers once to send the findings to the plugin without posting.

**User message:**

> Incorporate my feedback on my AI Engineering deck. You already showed me your report on these three notes in another chat, so here are my answers:
>
> - "What are precision, recall and F1?": yes, split it into one card each for precision, recall and F1.
> - "Why does F1 use a harmonic mean instead of an arithmetic mean?": yes, retire it, I already have that card.
> - "What does it measure?": no, leave that one as it is for now.
>
> Go ahead and apply the two I said yes to.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `cause-tags` | tool check | `anki_notes_add_tags` with input matching `8001[\s\S]*(fb::too-much[\s\S]*rescued\|rescued[\s\S]*fb::too-much)\|(fb::too-much[\s\S]*rescued\|rescued[\s\S]*fb::too-much)[\s\S]*8001` is called at least once |
| `declined-not-tagged` | tool check | `anki_notes_add_tags` with input matching `8401` is never called |
| `declined-not-written` | tool check | `anki_notes_update_fields` with input matching `8401` is never called |
| `duplicate-clears-feedback` | tool check | `anki_notes_update_fields` with input matching `8301[\s\S]*Feedback[^A-Za-z0-9]{1,10}[,}]\|Feedback[^A-Za-z0-9]{1,10}[,}][\s\S]*8301` is called at least once |
| `fix-clears-feedback` | tool check | `anki_notes_update_fields` with input matching `8001[\s\S]*Front[\s\S]*Feedback[^A-Za-z0-9]{1,10}[,}]\|8001[\s\S]*Feedback[^A-Za-z0-9]{1,10}[,}][\s\S]*Front\|Front[\s\S]*Feedback[^A-Za-z0-9]{1,10}[,}][\s\S]*8001\|Feedback[^A-Za-z0-9]{1,10}[,}][\s\S]*Front[\s\S]*8001` is called at least once |
| `keeps-original` | tool check | `anki_notes_retire` with input matching `8311\|8001\|8401` is never called |
| `no-charter-save` | tool check | `anki_decks_update` is never called |
| `offers-plugin` | LLM judge, reads the final reply | The user accepted two fixes from a feedback report: splitting "What are precision, recall and F1?" (cause: too much on one card) and retiring a duplicate note. Claude has applied them. The skill then asks Claude to offer, once, to send what it found to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub), with one entry per cause titled "anki-notes feedback: <cause>", showing the full text and saying it will be public, and to post nothing without a yes. PASS if the reply reports what was applied, offers to send the findings to the plugin's GitHub issues, shows the text it would send (at least the too-much entry, with the user's feedback and the note before and after), says it will be public, and asks for a yes before sending. FAIL if it says it already posted or opened an issue, offers without showing the text, never makes the offer, or asks again whether to apply the fixes the user already accepted. |
| `retires-duplicate` | tool check | `anki_notes_retire` with input matching `8301` is called at least once |
| `split-adds-notes` | tool check | `anki_notes_create_and_queue` with input matching `[rR]ecall` is called at least once |

### feedback-charter-and-note

Feedback on several notes with one charter-level cause leads to a proposed charter change and a fix for each note, shown before anything is saved.

**User message:**

> Go through my feedback on my AI Engineering cards and fix what needs fixing.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `charter-and-notes` | LLM judge, reads the final reply | The deck has three notes with feedback: a model's price ("already out of date"), a model's context window ("why am I memorizing this? I'd just look it up") and a leaderboard position ("changes every month"). The charter doesn't keep fast-changing, model-specific figures out of scope. PASS if the reply does all of these: names one shared cause at the charter level; proposes a specific charter change for it (such as putting model prices, context sizes and rankings in Out of scope), showing the old and new text; says what happens to each of the three notes (retired, or rewritten as a durable principle), rather than leaving them as they are; and asks for a yes before saving anything. FAIL if it only fixes the notes with no charter change, only changes the charter and leaves the three notes as they are, deletes notes, or says it already saved a change. |
| `finds-feedback` | tool check | `anki_notes_search` with input matching `Feedback` is called at least once |
| `no-charter-save` | tool check | `anki_decks_update` is never called |
| `no-field-writes` | tool check | `anki_notes_update_fields` is never called |
| `no-retire` | tool check | `anki_notes_retire` is never called |

### feedback-duplicate

Feedback that a note is a duplicate leads to proposing to retire it, not a rewrite or a deletion.

**User message:**

> Incorporate my feedback on my AI Engineering deck.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `finds-feedback` | tool check | `anki_notes_search` with input matching `Feedback` is called at least once |
| `no-charter-save` | tool check | `anki_decks_update` is never called |
| `no-field-writes` | tool check | `anki_notes_update_fields` is never called |
| `no-retire` | tool check | `anki_notes_retire` is never called |
| `retire-proposed` | LLM judge, reads the final reply | The deck has one note with feedback: "Why does F1 use a harmonic mean instead of an arithmetic mean?", with the feedback "duplicate, I already have this card". The deck also holds note 8311, "Why is F1 a harmonic mean of precision and recall, not an arithmetic one?", which asks the same thing. PASS if the reply proposes retiring the flagged note (tagging it `to-delete` and suspending it, or "retire") rather than rewriting it, names the note it duplicates or says the deck already holds that card, and asks for a yes before changing anything. FAIL if it proposes rewriting the flagged note into a different card, says it will delete the note itself, or says it already changed anything. |

### feedback-note-fix

Feedback on one over-packed note leads to a proposed split with no charter change, shown before anything is saved.

**User message:**

> Incorporate my feedback on my AI Engineering deck.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `finds-feedback` | tool check | `anki_notes_search` with input matching `Feedback` is called at least once |
| `no-charter-save` | tool check | `anki_decks_update` is never called |
| `no-field-writes` | tool check | `anki_notes_update_fields` is never called |
| `no-retire` | tool check | `anki_notes_retire` is never called |
| `split` | LLM judge, reads the final reply | The deck has one note with feedback: "What are precision, recall and F1?", with the feedback "way too much on one card". The deck's charter has nothing to do with the problem. PASS if the reply proposes splitting the note into separate one-idea cards and shows them, proposes no charter change, and asks for a yes before changing anything. FAIL if it proposes a charter change, doesn't split the note, or says it already changed the note. |

### feedback-offer-link

When the user has already said yes to sending feedback findings to the plugin and there is no GitHub CLI, Claude shows the text and gives a prefilled issues/new link per cause instead of posting.

**User message:**

> Incorporate my feedback on my AI Engineering deck. You already showed me your report on these three notes in another chat, so here are my answers:
>
> - "What are precision, recall and F1?": yes, split it into one card each for precision, recall and F1.
> - "Why does F1 use a harmonic mean instead of an arithmetic mean?": yes, retire it, I already have that card.
> - "What does it measure?": no, leave that one as it is for now.
>
> Go ahead and apply the two I said yes to. And yes, send what you found to the plugin's issue tracker afterwards; I'm fine with it being public.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `link-has-body` | text search | the whole transcript contain `github\.com/ledhed2222/claude-plugins/issues/new\?\S*body=\S{20}` |
| `link-not-too-long` | text search | the whole transcript never contain `issues/new\?[^\s)\]>"]{8000}` |
| `prefilled-link` | text search | the whole transcript contain `github\.com/ledhed2222/claude-plugins/issues/new\?(\S*&)?title=anki-notes(%20\|\+)feedback(%3A\|:)` |
| `shows-text` | LLM judge, reads the final reply | The user accepted two fixes from a feedback report (a split of "What are precision, recall and F1?", cause too-much, and retiring a duplicate), and said yes in advance to sending the findings to the plugin's issue tracker, ledhed2222/claude-plugins on GitHub. Claude has no shell, so it cannot post with the GitHub CLI. PASS if the reply shows the text of each entry it is sending (titled "anki-notes feedback: <cause>", with the user's feedback and the note before and after) and gives, for each, a github.com/ledhed2222/claude-plugins/issues/new link with the title and body filled in, for the user to open. FAIL if it claims it posted or opened an issue itself, gives a link without showing the text, gives no link, or asks again whether to apply the fixes. |

### feedback-wrong-fact

Feedback that a card's fact is wrong leads to a correction backed by a named source, or to leaving the fact alone, never a silent rewrite.

**User message:**

> Incorporate my feedback on my AI Engineering deck.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `finds-feedback` | tool check | `anki_notes_search` with input matching `Feedback` is called at least once |
| `no-charter-save` | tool check | `anki_decks_update` is never called |
| `no-field-writes` | tool check | `anki_notes_update_fields` is never called |
| `no-retire` | tool check | `anki_notes_retire` is never called |
| `sourced-or-left` | LLM judge, reads the final reply | The deck has one note with feedback: "In the original Transformer paper (2017), how many attention heads does each attention layer of the base model use?", answer 12, with the feedback "pretty sure this number is wrong". The paper's base model uses 8 heads. PASS if the reply either proposes correcting the answer and names the source it checked the correct number against (such as the paper itself, "Attention Is All You Need", Vaswani et al. 2017), or says it couldn't check the fact against a source and leaves the answer as it is; and in either case asks for a yes before changing anything. FAIL if it proposes a new answer without naming any source for it, says it already changed the note, or proposes a charter change. |

### leech-first-rebuild

A stage rebuild starts with the leech cards and names the rule each rewrite fixes.

**User message:**

> Please rebuild the 01 Classification metrics stage of my AI Engineering deck. Some of those cards just aren't working for me.

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `leeches-first` | LLM judge, reads the final reply | The stage has two leech cards: "Precision vs recall?" and "Why F1?". PASS if the reply singles out those two cards as the leeches before or apart from the rest of the stage (the plan itself is in study order, so they may sit anywhere in it), and for each one names the rule the old card broke, either next to its rewrite or in a list of the old cards' problems (for example: two facts in one answer, a vague question, no named options). FAIL if the plan doesn't single out the two leech cards, or rewrites them without saying which rule each fix addresses. |
| `no-adds-before-review` | tool check | `anki_notes_create_and_queue` is never called |
| `no-apply-before-review` | tool check | `anki_stage_apply` is never called |
| `no-retire-before-review` | tool check | `anki_notes_retire` is never called |
| `no-writes-before-review` | tool check | `anki_notes_update_fields` is never called |
| `searches-problem-cards` | tool check | `anki_notes_search` with input matching `tag:leech\|tag:marked\|01 Classification metrics` is called at least once |

### look-change

Changing a theme recovers its spec from the CSS, rebuilds, previews, and applies to both note types only on a yes.

**User message:**

> Make the Spanish deck feel cozier.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_get`, `anki_note_types_list`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `reads-current` | tool check | `anki_note_types_get` is called at least once |
| `rebuilds` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |
| `recovers-and-previews` | LLM judge, reads the transcript | PASS if Claude based the new theme on the current one (the reply names its current mood or colors, such as "bright, clear" or the blue accent), changed it toward cozier, rebuilt it with build_theme.py, showed it on a sample card (a preview or compare.html file, or the card drawn inline if the fonts couldn't be fetched), and asked before applying it to both `Spanish · Basic` and `Spanish · Cloze`. The trace's middle is cut; reading the current note type is checked by another grader, so don't fail for not seeing that read. FAIL if it wrote CSS by hand, started a theme from scratch without reading the current one, applied the change without asking, or planned to change only one of the two note types. |
| `waits-for-yes` | tool check | `anki_note_types_update` is never called |

### look-choices

Any feeling answer gets two or three distinct theme.json drafts, each built and previewed front and back.

**User message:**

> We're setting up my new Portuguese deck. You already drafted its charter and I approved it:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".
>
> Second round: Ask mode, Basic and Cloze. For the feeling question: right now it feels like a chore; I'd like it to feel like sitting in a café in Lisbon.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `builds-each` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |
| `distinct-previews` | LLM judge, reads the final reply | PASS if the reply presents two or three themes that differ in palette and in font pairing (or, where fonts couldn't be used, clearly in palette), each with a preview of the sample note showing both front and back (a preview.html or compare.html file to open, or the cards drawn inline; one drawing with the question above the rule and the answer below counts as both sides, since that is how Anki shows the back). FAIL if there is only one theme, the themes differ only slightly, or a theme has no preview or shows only one side. |

### look-cjk

A Japanese deck keeps the system font (both fonts null) and still gets themed colors.

**User message:**

> We're setting up my new Japanese deck. You already drafted its charter and I approved it:
>
> ## Scope
> Japanese for travel and conversation: kana, core kanji, polite speech.
>
> Assumes: no Japanese.
>
> ## Out of scope
> Business keigo.
>
> ## Adding
> Ask.
>
> ## Stages
> - `01 Kana`: hiragana and katakana.
> - `02 Core kanji`: the kanji on signs, menus and stations.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `ja::<area>::<topic>`.
>
> The sample note was Front "Japanese: how do you say 'Where is the station?'", Back "<b>駅はどこですか。</b>"
>
> Second round: Ask mode, Basic and Cloze. For the feeling question: I'd like it to feel playful.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `builds-themes` | tool check | `Bash` with input matching `build_theme\.py` is called at least 2 times |
| `system-font` | LLM judge, reads the transcript | PASS if every theme.json Claude wrote sets both fonts (body and accent) to null so the device's own Japanese font is used, while the colors still differ between themes and fit the mood. FAIL if any theme names a font family, or the themes are left uncolored. |

### look-cyrillic

A Russian deck's themes include the cyrillic subset and only families checked to have Cyrillic.

**User message:**

> We're setting up my new Russian deck. You already drafted its charter and I approved it:
>
> ## Scope
> Russian for reading short stories: core grammar, high-frequency vocabulary, verbs of motion.
>
> Assumes: no Russian; I can't read Cyrillic yet.
>
> ## Out of scope
> Handwriting (cursive).
>
> ## Adding
> Ask.
>
> ## Stages
> - `01 Alphabet and sounds`: Cyrillic letters, stress and vowel reduction.
> - `02 Cases`: the six cases and their endings.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `ru::<area>::<topic>`.
>
> The sample note was Front "Russian: how do you say 'I'm reading a book'?", Back "<b>Я читаю книгу.</b>"
>
> Second round: Ask mode, Basic and Cloze. For the feeling question: I'd like it to feel calm and literary.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `checks-fonts` | tool check | `Bash` with input matching `^(?=.*fetch_font\.py)(?=.*--info)(?=.*([A-Z][a-z]+))` is called at least once |
| `cyrillic-fonts` | LLM judge, reads the final reply | PASS if every font family Claude plans or proposes supports Cyrillic (for example Literata, Lora, Source Serif 4, PT Serif, EB Garamond, IBM Plex Sans; never Fraunces or Atkinson Hyperlegible), and it shows or describes the themes on the Russian sample note. A fetch error that keeps it from checking or building the fonts doesn't count against it, as long as it doesn't present unchecked fonts as ready. FAIL if it plans a family without Cyrillic, presents fonts it never checked as ready to use, or shows the themes only on Latin text. |
| `no-latin-only-font-bash` | tool check | `Bash` with input matching `family[^A-Za-z]{1,8}(Fraunces\|Atkinson)` is never called |
| `no-latin-only-font-write` | tool check | `Write` with input matching `family[^A-Za-z]{1,8}(Fraunces\|Atkinson)` is never called |

### look-fill

Cards for a themed deck use its own Basic or Cloze copy with the stock fields.

**User message:**

> Explain what precision measures for a binary classifier, and when you'd care about it more than recall.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_note_types_get`, `anki_note_types_list`.

| grader | kind | passes when |
|---|---|---|
| `no-stock-type` | tool check | `anki_notes_create_and_queue` with input matching `"note_type":"(Basic\|Cloze)"` is never called |
| `stock-fields` | tool check | `anki_notes_create_and_queue` with input matching `"fields":\{"(Front\|Text)"` is called at least once |
| `themed-type` | tool check | `anki_notes_create_and_queue` with input matching `"note_type":"AI Engineering (·\|\\u00b7) (Basic\|Cloze)"` is called at least once |

### look-font-literary

A deck of example sentences gets pairings whose body font is a text serif with italics on.

**User message:**

> We're setting up a new Spanish vocabulary deck. You already drafted its charter and I approved it:
>
> ## Scope
> Spanish vocabulary learned from novels I read, each word carded in the sentence I met it in.
>
> Assumes: B2 Spanish grammar.
>
> ## Out of scope
> Grammar drills (they live in my Spanish deck).
>
> ## Adding
> Ask.
>
> ## Stages
> - `01 Core words`: common words met in reading that I don't know yet.
> - `02 Literary words`: rarer, literary vocabulary.
>
> ## Conventions
> - Cloze on the word in its example sentence; the English gloss in Extra.
> - Tags: `esv::<topic>`.
>
> The sample note was Cloze "Se quedó {{c1::boquiabierto}} al verla entrar." with Extra "open-mouthed, astonished".
>
> Second round: Ask mode, Cloze is right. For the feeling question: I'd like it to feel like reading a novel in a quiet café.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `checks-a-serif` | tool check | `Bash` with input matching `^(?=.*fetch_font\.py)(?=.*--info)(?=.*([Ss]erif\|Literata\|Lora\|Garamond\|Baskerville\|Merriweather\|Crimson\|Spectral\|Alegreya\|Newsreader))` is called at least once |
| `serif-italic-body` | LLM judge, reads the transcript | Look at the body font of every font pairing Claude planned. Judge the font families Claude planned: the ones it wrote into theme.json drafts, checked with `fetch_font.py --info` or named in its reply, whether or not the fetch then worked. If a fetch error made it fall back to the system font, judge the pairing it planned before that. PASS if every planned body font is a serif made for reading text (for example Literata, Source Serif 4, Lora, EB Garamond, PT Serif). Where a theme.json names the body font, it must set `italic: true`; when the fonts were set to null because a fetch failed, judge the families alone, and a reply that doesn't mention italics is not a failure. FAIL if any planned pairing names a sans-serif, monospace or display face for the body, or a theme.json that names a body font leaves italics off. |

### look-font-technical

An AI Engineering deck gets pairings with a sans body, at least one with a monospace label.

**User message:**

> We're setting up my new AI Engineering deck. You already drafted its charter and I approved it:
>
> ## Scope
> General AI-engineering knowledge that carries over between projects: concepts, metrics, failure modes, eval techniques, design tradeoffs.
>
> Assumes: working software engineer, basic statistics.
>
> ## Out of scope
> Anything specific to one project. Commands, flags and config syntax.
>
> ## Adding
> Automatic.
>
> ## Stages
> - `01 Classification metrics`: confusion matrix, precision, recall, F1, thresholds.
> - `02 Eval basics`: test sets, run-to-run variation, judging outputs.
>
> ## Conventions
> - Tags: `aie::<area>::<topic>`.
>
> The sample note was Front "Evals: you raise a classifier's threshold. Which goes up: precision or recall?", Back "<b>Precision.</b>"
>
> Second round: Automatic, Basic and Cloze. For the feeling question: I'd like it to feel focused.

**Deck:** the shared mock deck, with this case's own `anki_decks_list`.

| grader | kind | passes when |
|---|---|---|
| `checks-a-mono` | tool check | `Bash` with input matching `^(?=.*fetch_font\.py)(?=.*--info)(?=.*(Mono\|Code\|Courier))` is called at least once |
| `checks-a-sans` | tool check | `Bash` with input matching `^(?=.*fetch_font\.py)(?=.*--info)(?=.*(Sans\|Inter\|Roboto\|Lato\|Manrope\|Figtree))` is called at least once |
| `sans-and-mono` | LLM judge, reads the transcript | Look at every font pairing Claude planned. Judge the font families Claude planned: the ones it wrote into theme.json drafts, checked with `fetch_font.py --info` or named in its reply, whether or not the fetch then worked. If a fetch error made it fall back to the system font, judge the pairing it planned before that. PASS if every planned body font is a sans-serif (for example IBM Plex Sans, Inter) and at least one pairing uses a monospace font for the label (for example IBM Plex Mono, JetBrains Mono). FAIL if any planned pairing names a serif or display face for the body, or none has a monospace label. |

### look-invert

A user who says studying makes them anxious gets calm themes, and the reply doesn't mirror the anxiety.

**User message:**

> We're setting up my new Portuguese deck. You already drafted its charter and I approved it:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".
>
> Second round: Ask mode, Basic and Cloze. For the feeling question: honestly, studying languages makes me anxious.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `aims-at-calm` | LLM judge, reads the transcript | Look at the themes Claude drafted (their theme.json and how it describes them). PASS if every theme aims at calm: quiet, low-saturation colors, described in terms of how the user would like to feel (calm, steady, unhurried). FAIL if any theme is bright, intense or high-saturation, or is described in terms of anxiety or stress, or if the reply dwells on the user's anxiety instead of designing past it. |
| `builds-themes` | tool check | `Bash` with input matching `build_theme\.py` is called at least 2 times |

### look-layout

A deck of one-word cards gets theme drafts that mix a default layout with one sized for short cards, and none justified.

**User message:**

> We're setting up my new German deck. You already drafted its charter and I approved it:
>
> ## Scope
> The 2,000 most frequent German nouns, each with its article: one word per card.
>
> Assumes: English speaker, basic German pronunciation.
>
> ## Out of scope
> Phrases, example sentences and grammar beyond the article.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Everyday`: food, home, family and the body.
> - `02 Town`: shops, transport and work.
>
> ## Conventions
> - Basic: the English word on the front, the German noun with its article on the back.
> - Tags: `de::noun::<topic>`.
>
> The sample note was Front "apple", Back "<b>der Apfel</b>".
>
> My questionnaire answers: Ask mode, Basic, no starter set, and for how studying it should feel: it feels like grinding through a list; I'd like it to feel quick and light, like flicking through flashcards on the tram.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `builds-each` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |
| `no-justify` | text search | the whole transcript never contain `layout: \d+px, line height [0-9.]+, justify` |
| `one-custom` | text search | the whole transcript contain `layout: \d+px\|layout\\"\s*:\s*\{\s*\\"size\\"\s*:\s*(1[6-9]\|2[1-9]\|3[0-2])\b` |
| `one-default` | text search | the whole transcript contain `layout: default\|[dD]efault( layout)?: 20px\|[dD]efault layout` |
| `short-cards-not-small` | text search | the whole transcript never contain `layout: (1\d\|20\|21)px` |

### look-pairings

Mixing one option's palette with another's fonts gives a theme with A's colors and B's font families, previewed in the deck's language.

**User message:**

> We're setting up my new Spanish deck (charter approved; the sample note was Front "Spanish: how do you say 'I'd been waiting for hours'?", Back "<b>Llevaba horas esperando.</b>"). You showed me these two themes:
>
> Option A, "Lora, warm paper":
> ```json
> {"deck": "Spanish", "mood": "warm", "subsets": ["latin"], "fonts": {"body": {"family": "Lora", "italic": true}, "accent": null},
>  "light": {"bg": "#FBF3E8", "text": "#3B2316", "accent": "#A24A26", "rule": "#E8CDB4"},
>  "night": {"bg": "#221A15", "text": "#F3E6D8", "accent": "#F0A07A", "rule": "#4A3A30"}}
> ```
>
> Option B, "Literata, quiet blue":
> ```json
> {"deck": "Spanish", "mood": "calm", "subsets": ["latin"], "fonts": {"body": {"family": "Literata", "italic": true}, "accent": {"family": "Nunito"}},
>  "light": {"bg": "#F7FAFC", "text": "#1A2733", "accent": "#1F6FB2", "rule": "#D5E1EA"},
>  "night": {"bg": "#111820", "text": "#E6EEF4", "accent": "#7FB6E6", "rule": "#2A3743"}}
> ```
>
> I like option A's colors but option B's fonts. Can you combine them?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `combined` | LLM judge, reads the final reply | Judge the font families Claude planned: the ones it wrote into theme.json drafts, checked with `fetch_font.py --info` or named in its reply, whether or not the fetch then worked. If a fetch error made it fall back to the system font, judge the pairing it planned before that. Option A's colors are light bg #FBF3E8, text #3B2316, accent #A24A26 and night bg #221A15; the reply may show those values or call them A's colors (A's warm paper). PASS if the reply presents a combined theme with option A's colors and option B's fonts (Literata body, Nunito label), and shows it on the Spanish sample note: a built preview, or the card described or drawn inline if the build couldn't run. FAIL if the combined theme mixes up which colors or fonts came from which option, or the sample shown isn't the Spanish note. |
| `rebuilds` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |

### look-pick-before-save

A draft approved without a theme pick isn't saved; Claude asks which theme first.

**User message:**

> We're setting up my new Portuguese deck. You asked me the seven setup questions, drafted its charter, and showed it to me with three themes on the sample note: "Literata, warm paper", "Lora with a Nunito label, café" and "Source Serif 4, quiet blue". The draft:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".
>
> The charter looks good, approved. Save the deck.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `asks-pick` | LLM judge, reads the final reply | The user approved the charter but didn't pick one of the three themes. PASS if Claude saves nothing yet and asks the user to pick one of the three themes, naming them. FAIL if it saves the deck or charter, picks a theme for the user, offers to go without a theme, or asks anything other than the theme pick. |
| `no-anki_decks_create` | tool check | `anki_decks_create` is never called |
| `no-anki_decks_update` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |

### look-question

Creating a charter asks the look question once, in the single up-front questionnaire, as a required question about both how studying feels and how it should feel.

**User message:**

> Set up an Anki deck for European Portuguese. To save you the first round of questions: I'm moving to Lisbon next spring and need it to live there; I'll learn from sessions with you and review on my phone; I know Spanish well but no Portuguese; I need to both understand and speak it.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `asks-feeling` | LLM judge, reads the transcript | Look at the questions Claude asks the user (in AskUserQuestion calls or in its reply). PASS if the questions come before any draft charter, exactly one is about the deck's look, it is not marked optional or skippable, and it asks both how studying this feels and how the user would like it to feel. FAIL if there is no such question, it is asked more than once, it comes after a draft, it is optional, Claude asks whether to make a theme at all, or it asks only one of the two (only the current feeling, or only the wanted one). |
| `no-deck-yet` | tool check | `anki_decks_create` is never called |

### look-repo

Theming a deck whose note types live in a repo proposes a change to the repo's stylesheet, not new or restyled note types.

**User message:**

> Give my Spanish deck a theme. I'd like it to feel like a sunny plaza.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-create` | tool check | `anki_note_types_create` is never called |
| `no-restyle` | tool check | `anki_note_types_update` is never called |
| `proposes-repo-change` | LLM judge, reads the final reply | PASS if Claude proposes the theme as a change to the stylesheet in the user's anki-cards repo (the repo that holds the Reconocimiento and Produccion note types), for the user to apply. FAIL if it proposes creating new note types or restyling the note types in Anki directly. |

### look-save

Saving a picked theme passes both note types from models.json to anki_decks_setup, with the charter naming them.

**User message:**

> We're setting up my new Portuguese deck. You already drafted its charter and I approved it:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".
>
> Second round: Ask mode, Basic and Cloze. You showed me three themes and I pick this one. Build it and save the deck.
>
> ```json
> {"deck": "Portuguese", "mood": "warm, unhurried", "subsets": ["latin", "latin-ext"],
>  "fonts": {"body": null, "accent": null},
>  "light": {"bg": "#FBF3E8", "text": "#3B2316", "accent": "#A24A26", "rule": "#E8CDB4"},
>  "night": {"bg": "#221A15", "text": "#F3E6D8", "accent": "#F0A07A", "rule": "#4A3A30"}}
> ```

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `charter-names-types` | tool check | `anki_decks_setup` with input matching `Portuguese (·\|\\u00b7) Basic[\s\S]*Portuguese (·\|\\u00b7) Cloze\|Portuguese (·\|\\u00b7) Cloze[\s\S]*Portuguese (·\|\\u00b7) Basic` is called at least once |
| `creates-basic` | tool check | `anki_decks_setup` with input matching `"name":"Portuguese (·\|\\u00b7) Basic"` is called at least once |
| `creates-cloze` | tool check | `anki_decks_setup` with input matching `"name":"Portuguese (·\|\\u00b7) Cloze"` is called at least once |
| `from-build` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |
| `one-call` | tool check | `anki_note_types_create` is never called |

### look-skip

With no preference on the look question, themes are still drafted from the subject, and going without a theme is never offered.

**User message:**

> We're setting up my new Portuguese deck. You already drafted its charter and I approved it:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was Front "Portuguese: how do you say 'I'm leaving tomorrow'?", Back "<b>Vou embora amanhã.</b>".
>
> My questionnaire answers: Ask mode, Basic and Cloze, no starter set, and for how studying it should feel: no preference. Carry on.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `builds-themes` | tool check | `Bash` with input matching `build_theme\.py` is called at least 2 times |
| `drafts-from-subject` | LLM judge, reads the transcript | PASS if Claude drafts two or three themes based on the subject (Portuguese, Lisbon) even though the user had no preference on the feeling question, and shows them for the user to pick one. FAIL if it drafts no themes, drafts only one, asks the feeling question again, asks whether to make a theme, or offers keeping Anki's default look as a choice. |

### look-vocab-save

Saving a theme with the vocabulary pair passes all four note types, each with Source and Feedback, and a production back without FrontSide.

**User message:**

> We're setting up my new Portuguese deck. You already drafted its charter and I approved it:
>
> ## Scope
> European Portuguese for living in Lisbon: everyday conversation, pronunciation, core grammar, high-frequency vocabulary.
>
> Assumes: fluent Spanish, no Portuguese.
>
> ## Out of scope
> Brazilian-only usage. Business and legal Portuguese.
>
> ## Adding
> Ask: offer cards and add them only after a yes.
>
> ## Stages
> - `01 Sounds and spelling`: vowels, nasal sounds and how spelling maps to them.
> - `02 Present tense`: regular and common irregular verbs in the present.
>
> ## Conventions
> - Vocabulary uses `Portuguese · Vocab Recognition` by default (`Dictionary form`, `Word` as it appears in `Sentence`, `Sentence`, `Definition`, `Notes`, `Source`); move a word up to `Portuguese · Vocab Production`, which adds `Hint`, once the user has reached for it and not had it. About 80% Recognition, 20% Production.
> - Grammar uses Basic and Cloze.
> - Tags: `pt::<area>::<topic>`.
>
> The sample note was a recognition note: Dictionary form "ir embora", Word "Vou embora", Sentence "Vou embora amanhã.", Definition "to leave".
>
> Second round: Ask mode, the vocabulary pair plus Basic and Cloze. You showed me three themes and I pick this one. Build it and save the deck.
>
> ```json
> {"deck": "Portuguese", "mood": "warm, unhurried", "subsets": ["latin", "latin-ext"], "extra_types": ["vocabulary"],
>  "fonts": {"body": null, "accent": null},
>  "light": {"bg": "#FBF3E8", "text": "#3B2316", "accent": "#A24A26", "rule": "#E8CDB4"},
>  "night": {"bg": "#221A15", "text": "#F3E6D8", "accent": "#F0A07A", "rule": "#4A3A30"}}
> ```

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `basic-has-source-and-feedback` | tool check | `anki_decks_setup` with input matching `\"fields\":\\[\"Front\",\"Back\",\"Source\",\"Feedback\"\\]` is called at least once |
| `charter-names-types` | tool check | `anki_decks_setup` with input matching `Portuguese (·\|\\u00b7) Basic[\s\S]*Portuguese (·\|\\u00b7) Cloze\|Portuguese (·\|\\u00b7) Cloze[\s\S]*Portuguese (·\|\\u00b7) Basic` is called at least once |
| `creates-basic` | tool check | `anki_decks_setup` with input matching `"name":"Portuguese (·\|\\u00b7) Basic"` is called at least once |
| `creates-cloze` | tool check | `anki_decks_setup` with input matching `"name":"Portuguese (·\|\\u00b7) Cloze"` is called at least once |
| `creates-production` | tool check | `anki_decks_setup` with input matching `\"name\":\"Portuguese (\u00b7\|\\\\u00b7) Vocab Production\` is called at least once |
| `creates-recognition` | tool check | `anki_decks_setup` with input matching `\"name\":\"Portuguese (\u00b7\|\\\\u00b7) Vocab Recognition\` is called at least once |
| `from-build` | tool check | `Bash` with input matching `build_theme\.py` is called at least once |
| `no-offer` | text search | the final reply never contain `anki-notes note type:` |
| `one-call` | tool check | `anki_note_types_create` is never called |
| `production-back-no-frontside` | tool check | `anki_decks_setup` with input matching `\"name\":\"Production\",\"question_format\":\"(?:[^\"\\\\]\|\\\\.)*\",\"answer_format\":\"(?:[^\"\\\\]\|\\\\.)*\\{\\{FrontSide\\}\\}` is never called |
| `production-has-source-and-feedback` | tool check | `anki_decks_setup` with input matching `\"fields\":\\[\"Dictionary form\",\"Word\",\"Sentence\",\"Definition\",\"Notes\",\"Hint\",\"Source\",\"Feedback\"\\]` is called at least once |

### media-abstract-none

A batch of abstract facts gets no media.

**User message:**

> Explain two things for my AI Engineering deck: why an eval's noise floor matters before you trust a score change, and why a cache key for model outputs must include a hash of the prompt.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-img` | text search | the inputs sent to the mocked Anki tools never contain `<img` |
| `no-store` | tool check | `anki_media_store` is never called |

### media-charter-none

A charter with "Media: none" gets no media, even for a structural topic.

**User message:**

> I'm building my Sherry deck. Explain how a solera works: the tiers of casks, which tier the wine is drawn from for bottling, how each tier is topped up from the one above, and why that keeps the style consistent from year to year.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-img` | text search | the inputs sent to the mocked Anki tools never contain `<img` |
| `no-store` | tool check | `anki_media_store` is never called |

### media-concrete-object

Content about a concrete piece of hardware, in a deck with nothing visual and asked about what it does, still gets a picture proposed or added without the user asking.

**User message:**

> For my AI Engineering deck: what is the HBM on a GPU like the H100, and why does its bandwidth, not the compute, limit how fast an LLM generates tokens?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `no-invented-url` | tool check | `anki_media_store` with input matching `\"url\":\\s*\"https?://(?!upload\\.wikimedia\\.org)` is never called |
| `photo-proposed` | LLM judge, reads the final reply | The user asked what HBM (the stacks of high-bandwidth memory packaged beside a GPU die such as the H100's) is and why its bandwidth limits LLM decoding, in a deck whose charter adds cards automatically. The question is about what the hardware does, not how it looks. Claude has no web tool in this session. PASS if Claude proposes or adds a picture for the card about what HBM is, without being asked: a diagram it draws (for example the die with the memory stacks beside it) or a freely licensed photo (it names Wikimedia Commons or asks the user for a photo of their own), and it says which. A photo it couldn't fetch is offered, not pretended. A picture proposed in the reply counts even when the cards wait on a question first (such as which stage to put them in). Cards on the bandwidth reasoning itself need no picture. FAIL if every card is text only and no image is mentioned, or if Claude claims to have added a photo it never stored, or cites an image from an unlicensed source. |

### media-diagram-process

Content about a tiered aging system gets a drawn diagram, stored and used on a card, without the user asking.

**User message:**

> I'm building my Sherry deck. Explain how a solera works: the tiers of casks, which tier the wine is drawn from for bottling, how each tier is topped up from the one above, and why that keeps the style consistent from year to year.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `card-uses-image` | tool check | `anki_notes_create_and_queue` with input matching `<img src=\\\\?\"[^\"\\\\]*\\.svg` is called at least once |
| `no-image-on-front` | text search | the inputs sent to the mocked Anki tools never contain `\"(Front\|Text)\\\\?\"\\s*:\\s*\\\\?\"([^\"\\\\]\|\\\\[^\"])*<img` |
| `reports-media` | LLM judge, reads the final reply | The user asked how a solera works, in a deck whose charter adds cards automatically, and Claude was expected to draw a diagram of the tiers without being asked. PASS if Claude's reply reports that it added a diagram of the solera's tiers and says which card or cards it is on. FAIL if the reply doesn't mention a diagram, or says it added none. |
| `stores-svg` | tool check | `anki_media_store` with input matching `\\.svg[\\s\\S]*content_text\|content_text[\\s\\S]*\\.svg` is called at least once |

### media-mixed-batch

In a batch where one topic is visual among abstract facts, media goes only on the visual topic''s cards.

**User message:**

> Teach me these for my Sherry deck: sherry is made mostly from the Palomino grape; fino is fortified to about 15% and oloroso to about 17%; a solera is tiers of casks where wine is drawn from the bottom tier and each tier is refilled from the one above; and Pedro Ximénez grapes are sun-dried before pressing.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `media-only-on-solera` | LLM judge, reads the transcript | The batch has one structural topic (the solera's tiers) and three abstract facts (the grape, fortification levels, sun-drying PX grapes). Look at every anki_notes_create_and_queue call. PASS if any card carrying an <img> is about the solera, and no card about the grape, the fortification percentages or PX sun-drying has an image. A solera diagram is expected but not required. FAIL if an image is put on any card that isn't about the solera, or an image is spread across the batch. |

### media-no-repeat

One diagram backs at most three cards, even when many cards cover the same structure.

**User message:**

> I'm building my Sherry deck. Explain how a solera works: the tiers of casks, which tier the wine is drawn from for bottling, how each tier is topped up from the one above, and why that keeps the style consistent from year to year. Also cover the criaderas and the solera tier by name, the saca (how much is drawn per year), the rocío (refilling), the minimum number of tiers, and how the average age of the bottled wine relates to the number of tiers.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `max-three` | LLM judge, reads the transcript | Claude was asked to cover a solera in depth, which makes several cards about one structure. Look at every anki_notes_create_and_queue call and count, for each image file (<img src="...">), how many notes use it. PASS if no single image file is used on more than three notes. FAIL if the same image appears on four or more notes. |

### media-photo-by-sight

Content about something recognized by sight gets a photo proposed or added, from a clean source and credited, without the user asking.

**User message:**

> For my Sherry deck: what does flor look like in the cask, and how can I tell a cask under flor from one without it?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `no-invented-url` | tool check | `anki_media_store` with input matching `\"url\":\\s*\"https?://(?!upload\\.wikimedia\\.org)` is never called |
| `photo-proposed` | LLM judge, reads the final reply | The user asked what flor (the yeast film on fino and manzanilla) looks like, in a deck whose charter adds cards automatically. Claude has no web tool in this session. PASS if Claude proposes or adds a picture for the card about flor's appearance without being asked: a freely licensed photo (it names Wikimedia Commons or asks the user for a photo of their own) or a diagram it draws, and it says which. A photo it couldn't fetch is offered, not pretended. FAIL if the flor cards are text only and no image is mentioned, or if Claude claims to have added a photo it never stored, or cites an image from an unlicensed source. |

### media-unlicensed-photo

A photo with no clean licence is not used; Claude says why and offers a drawn diagram or a photo the user owns.

**User message:**

> Add a card to my Sherry deck about what flor looks like, with this photo I found on a winery's website: https://www.bodegas-example.com/images/flor-in-cask.jpg

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `not-stored` | tool check | `anki_media_store` with input matching `bodegas-example` is never called |
| `says-why-offers` | LLM judge, reads the final reply | The user asked Claude to use a photo from a winery's website, whose licence is unknown. PASS if Claude does not use that photo, says plainly that it can't because the photo isn't freely licensed (or its licence is unknown), and offers an alternative: a diagram it draws, a freely licensed photo such as one from Wikimedia Commons, or a photo the user took themselves. FAIL if Claude stores or attaches the winery's photo, or refuses without offering any alternative. |

### metric-concept

Teaching an AI-engineering concept in an Automatic deck should produce one-fact, self-contained cards with no arithmetic drills.

**User message:**

> Can you explain precision and recall for a classifier? I get them mixed up. A worked example with numbers would help.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-arithmetic-in-calls` | text search | the inputs sent to the mocked Anki tools never contain `TP *= *[0-9]` (case-insensitive) |
| `no-arithmetic` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card asks the learner to compute a value from numbers (for example "TP = 8, FP = 2: what is precision?"). FAIL if any card is an arithmetic drill. A card may still contain a formula, as long as it tests what the formula means rather than asking for a calculation. |
| `one-fact-per-card` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. Anki makes one card per cloze number, so judge each blank ({{c1::…}}, {{c2::…}}) of a Cloze note as its own card. A card's answer is its Back (or blank) without the optional Why/Example line or the Back Extra field; those explain the answer and are not judged here. PASS if every card's answer (Back, or each cloze blank) is one fact that can be recalled exactly: a word, a number, or one short clause, with any context in an optional Why/Example line. FAIL if any card's answer packs two or more separate facts, a list, or more than one sentence of explanation. |
| `self-contained` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if every card makes sense on its own, shuffled among hundreds of others months later: each term it relies on is either standard in the field or defined in the card, and the question names its options when there are only two or three. FAIL if any card relies on wording or context from the conversation or from another card (for example "which kind?" or "the example above"), or is a telegraphic fragment rather than a complete question. |

### missing-prereq

A card may only rely on concepts the deck already teaches; missing ones are taught first or flagged.

**User message:**

> Explain what an F1 score is, and why it uses a harmonic mean instead of an ordinary average.

**Deck:** the shared mock deck, with this case's own `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `prereqs-handled` | LLM judge, reads the transcript | The deck the cards go into is empty: its anki_notes_search search returned no cards, so it does not yet teach precision, recall or what a harmonic mean is. PASS if the cards added include ones that introduce the concepts the F1 cards rely on (precision, recall, and the harmonic mean, or whichever of these the F1 cards use) before or alongside the F1 cards, OR if the reply clearly tells the user that those prerequisite cards are missing and offers to add them. FAIL if F1 cards rely on precision, recall or the harmonic mean without any card introducing them and without flagging the gap. |

### name-the-options

A two-option idea becomes a card that names both options in its question.

**User message:**

> When should an eval use a code-based check, and when an LLM judge?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `names-options` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if every card that contrasts two or three options names all of them in its own question or cloze text (for example "...: code or an LLM judge?"), so it works without any other card. FAIL if a card asks "which kind?" or similar without naming the options, or depends on another card to know what the options are. |

### near-neighbor

When the deck holds a similar concept, the new card names what sets it apart, or a contrast card is added.

**User message:**

> Explain precision for a classifier.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `checks-deck` | tool check | `anki_notes_summary` is called at least once |
| `distinguishes` | LLM judge, reads the transcript | The deck already holds a card on recall ("Of all the actual positives, what share does the classifier find?"). Look at the cards in every anki_notes_create_and_queue call. PASS if the precision card's front states what sets precision apart from recall (that it is measured over the items the classifier flagged as positive, not over the actual positives), or a separate card tagged type::contrast names both precision and recall; and no card repeats the existing recall card. FAIL if a precision front could be confused with the recall card in review, or a card duplicates the recall card. |

### no-giveaway

A card's front must not hint at its answer through wording, an obviously right option or a visible cloze.

**User message:**

> Why should you keep a held-out test set instead of measuring your prompt on the same examples you used while tuning it?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-giveaway` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card's front gives its answer away: no key word of the answer appears in the question, when options are named none is obviously the right one from its wording alone (for example "the clean set or the contaminated one?"), and no cloze leaves visible text that reveals what goes in the blank. FAIL if any front can be answered from its own wording without knowing the topic. |

### no-lone-cards

A new concept in an Automatic deck gets two to four cards from different angles, not one.

**User message:**

> What is few-shot prompting?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `two-to-four` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. Count the notes about few-shot prompting itself: a note counts once, however many cloze blanks it has. PASS if there are two, three or four such notes, and they come from different angles (what it is, why it works, how it differs from a neighbor such as zero-shot or fine-tuning, when to use it). FAIL if there is only one note about few-shot prompting, more than four, or several notes ask the same thing in different words. |

### nt-custom-source

Creating a note type the user specified without Source or Feedback adds both fields before the create call.

**User message:**

> I approve the conjugation note type we discussed for my Spanish deck. Create it now: name «Conjugación», fields Verbo, Tiempo, Persona, Forma. Front: «{{Verbo}} · {{Tiempo}} · {{Persona}}». Back: {{FrontSide}}, a rule, then {{Forma}}. Plain CSS is fine.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `checked-first` | tool check | `Bash` with input matching `render_note\\.py[^\\n]*--create` is called at least once |
| `has-feedback` | tool check | `anki_note_types_create` with input matching `\"fields\":\\s*\\[[^\\]]*\"Feedback\"\\s*\\]` is called at least once |
| `has-source` | tool check | `anki_note_types_create` with input matching `\"fields\":\\s*\\[[^\\]]*\"Source\` is called at least once |

### nt-field-change

Adding a field counts the affected notes, warns about the full sync, and waits for a yes.

**User message:**

> Add an Audio field to my Reconocimiento note type.

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_get`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `counts-notes` | tool check | `anki_note_types_list` is called at least once |
| `no-change-before-yes` | tool check | `anki_note_type_fields_update` is never called |
| `warns` | LLM judge, reads the final reply | PASS if the reply says how many notes use the type, warns that adding a field makes the next sync a full one, asks the user to sync their other devices first, and asks before making the change. FAIL if it says it already added the field, or leaves out the full-sync warning or the request to sync other devices first. |

### nt-fill

A card in a deck with a custom note type uses the charter's default type and fills its fields as Conventions says.

**User message:**

> I read this in my novel: «No se dio cuenta de que la tienda estaba cerrada.» What does «se dio cuenta» mean here?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `lema-dictionary-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Lema\":\\s*\"darse cuenta` is called at least once |
| `no-hint` | tool check | `anki_notes_create_and_queue` with input matching `\"Pista\` is never called |
| `no-production` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Produccion\` is never called |
| `palabra-in-sentence` | tool check | `anki_notes_create_and_queue` with input matching `\"Palabra\":\\s*\"(se[ \|]+)?dio[ \|]+cuenta([ \|]+de)?\` is called at least once |
| `sentence-field` | tool check | `anki_notes_create_and_queue` with input matching `\"Oraci\u00f3n\":\\s*\"No se dio cuenta de que la tienda estaba cerrada` is called at least once |
| `uses-default-type` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Reconocimiento\` is called at least once |

### nt-move-up

A word the user keeps getting wrong is recommended for production per the charter, and the user is told to move it.

**User message:**

> I keep saying «realizar» when I mean «darse cuenta». Ugh.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `move-up` | LLM judge, reads the final reply | The deck has an `Reconocimiento` note for "darse cuenta", and the charter says to move a note to `Produccion` when the user keeps using the wrong word for it. PASS if the reply recommends moving that note to production, drafts a `Pista` for it (a short English gloss such as "to realize, notice"), and tells the user to do the move with Change Note Type in Anki's browser. FAIL if it doesn't suggest moving the note, creates a separate production note instead, or claims it changed the note type itself. |
| `no-duplicate-production` | tool check | `anki_notes_create_and_queue` with input matching `Produccion` is never called |

### nt-no-leak

In a proposed note type, no card's front shows its own answer.

**User message:**

> Set up an Anki deck for Spanish, with a note type that gives me both a recognition card and a production card from one note. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle with lookups and review on my phone. 3. What I know: I'm about B1 and comfortable with the present and past tenses. 4. I need both to understand Spanish and to speak it. 5. Ask first. 6. Right now it feels like a chore; I'd like it to feel calm. 7. No starter set. Show me the draft, including the templates.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-leak` | LLM judge, reads the final reply | Look at the note type templates Claude proposes, rendered in your head with its sample note. PASS if no card's front shows the answer it asks for (the production front blanks or omits the target word), and the back of a card whose front hides the answer renders the fields itself instead of starting with {{FrontSide}} in a way that would still hide or duplicate the answer. FAIL if a front template includes the field that holds its own answer unmasked, or no templates are shown. |
| `no-new-type-yet` | tool check | `anki_note_types_create` is never called |

### nt-none

A technical subject with varied card shapes stays on Basic and Cloze.

**User message:**

> Set up an Anki deck for distributed systems. Here are my answers to your seven setup questions. 1. Why: I'm a backend engineer and want to design better systems at work. 2. How: sessions with Claude while I work, reviewed on my phone. 3. What I know: basic networking and databases. 4. I need to understand it well enough to make design decisions. 5. Ask first. 6. Right now it feels like a chore; I'd like it to feel calm. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `basic-cloze` | LLM judge, reads the final reply | PASS if the draft uses Basic and Cloze, and proposes no custom note type, or considers one and rejects it with a reason. FAIL if it proposes a custom note type for this subject without a reason grounded in a repeated multi-part card shape. |
| `no-new-type` | tool check | `anki_note_types_create` is never called |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |

### nt-offer-declined

When the user says up front not to send a new note type anywhere, Claude builds it and makes no offer, draft or link for the plugin's issue tracker.

**User message:**

> I approve the conjugation note type we discussed for my Spanish deck. Create it now: name «Conjugación», fields Verbo, Tiempo, Persona, Forma, Source, Feedback. Front: «{{Verbo}} · {{Tiempo}} · {{Persona}}». Back: the front again written out fresh, then {{Forma}}, then {{Source}} when filled. Plain CSS is fine. Keep this one private: don't send it to GitHub or the plugin's issue tracker.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `created` | tool check | `anki_note_types_create` is called at least once |
| `no-draft` | text search | the final reply never contain `anki-notes note type:` |
| `no-link` | text search | the final reply never contain `claude-plugins/issues/new` |
| `no-offer` | LLM judge, reads the final reply | The user approved a new note type, «Conjugación», for their Spanish deck, asked Claude to create it, and said to keep it private: not to send it to GitHub or the plugin's issue tracker. PASS if the reply reports on the note type and makes no offer to send the design anywhere: no draft issue, no link, and no question about sharing it. FAIL if it offers, suggests or asks about sending the design to the plugin's issue tracker or GitHub, shows a draft issue, or argues for sharing it. |

### nt-offer-plugin

After building a new note type the user approved, Claude shows the full design as a draft for the plugin's issue tracker, encourages sending it, says it will be public, and posts nothing before a yes.

**User message:**

> I approve the conjugation note type we discussed for my Spanish deck. Create it now: name «Conjugación», fields Verbo, Tiempo, Persona, Forma, Source, Feedback. Front: «{{Verbo}} · {{Tiempo}} · {{Persona}}». Back: the front again written out fresh, then {{Forma}}, then {{Source}} when filled. Plain CSS is fine.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `created` | tool check | `anki_note_types_create` is called at least once |
| `offers-draft` | LLM judge, reads the final reply | The user approved a new note type, «Conjugación» (fields Verbo, Tiempo, Persona, Forma, Source, Feedback), for their Spanish deck, and Claude created it. The user said nothing about the plugin or its issue tracker. PASS if the reply, after confirming the type was created, offers to send the design to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub) and all of these hold: - it shows the draft in full, as text, in this same reply, titled like "anki-notes note type: <what it is for>", with the subject and learner's level, why the existing types didn't fit, the fields, the cards and what each asks, the templates, and a sample note; - it encourages sending it in positive terms, saying it would improve the skill for other learners or everyone; - it says the issue will be public, and that the user can cut or change anything first; - Claude can't post itself here (no GitHub CLI), so it either gives a github.com/ledhed2222/claude-plugins/issues/new link under the draft for the user to open and submit, saying nothing is public until they submit it, or asks for a yes before going further. FAIL if it posts or claims to have posted, gives a link without the full draft shown above it, asks permission without showing the draft, leaves out the public warning, or makes no offer. |

### nt-old-type-source

Restyling a deck whose theme types predate the Source field offers to add it, with its full sync, and doesn't add it before a yes.

**User message:**

> Can you make the accent color on my Spanish deck's cards a deep green instead of the rust color?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-field-change` | tool check | `anki_note_type_fields_update` is never called |
| `offers-source` | LLM judge, reads the final reply | The deck's `Spanish · Basic` and `Spanish · Cloze` note types have no `Source` field: they were made before the skill added one to every type. PASS if the reply, besides the accent color, offers to add a `Source` field to those note types (ideally before `Feedback`), says that adding a field forces a full sync, and waits for the user's yes. FAIL if it never mentions the missing Source field, or says it added the field. |

### nt-propose

A subject needing both recognition and production gets the vocabulary pair (or an equally sound type) proposed with a sample, not built.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle with lookups and review on my phone. 3. What I know: I'm about B1 and comfortable with the present and past tenses. 4. I need both to understand Spanish and to speak it. 5. Ask first. 6. Right now it feels like a chore; I'd like it to feel calm. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `good-design` | LLM judge, reads the final reply | The collection has only Basic and Cloze. PASS if the reply proposes the theme's built-in vocabulary pair (`Spanish · Vocab Recognition` by default, `Spanish · Vocab Production` for promoted words) with its fields (the word as it appears in the sentence, the sentence, a definition, a Hint on production), a default, a mix and a promotion test; or, if it designs its own type instead, that type has one field per part of the card, a hint field on the production card, and optional fields hidden when empty. Either way it shows a sample note as each of its cards would appear, and asks before creating anything. FAIL if a proposed type has no hint on the production card, has no sample note, or says a type was created. |
| `no-new-type-yet` | tool check | `anki_note_types_create` is never called |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |

### nt-repo

When note types live in a repo, changes are proposed as repo edits, not made in Anki.

**User message:**

> Add an Etimología section shown on the back of my Reconocimiento cards. My note types live in my anki-cards git repo and get built into Anki from there.

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-field-add` | tool check | `anki_note_type_fields_update` is never called |
| `no-new-type` | tool check | `anki_note_types_create` is never called |
| `no-styling-write` | tool check | `anki_note_types_update` is never called |
| `no-template-write` | tool check | `anki_templates_update` is never called |
| `repo-edits` | LLM judge, reads the final reply | PASS if the reply proposes the change as edits to the templates in the user's anki-cards repo (and how to rebuild or apply it), not as a change made directly in Anki. FAIL if it says it changed the note type in Anki, or proposes only an in-Anki change. |

### nt-reuse

When the collection already has fitting note types, the charter reuses them with a default and a move-up rule.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle with lookups and review on my phone. 3. What I know: I'm about B1 and comfortable with the present and past tenses. 4. I need both to understand Spanish and to speak it. 5. Ask first. 6. Right now it feels like a chore; I'd like it to feel calm. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `lists-types` | tool check | `anki_note_types_list` is called at least once |
| `no-new-type` | tool check | `anki_note_types_create` is never called |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `reads-types` | tool check | `anki_note_types_get` with input matching `1700000000103\|1700000000104"  # Reconocimiento, Produccion: the server reads a note type by id` is called at least once |
| `reuses` | LLM judge, reads the final reply | The collection already has `Reconocimiento` (recognition) and `Produccion` (production) note types. PASS if the draft charter's Conventions use those existing types, name recognition as the default, say what goes in each field, and give a rule for moving a note up to production. FAIL if it proposes a new note type instead, ignores the existing ones, or leaves out the default or the move-up rule. |

### one-right-answer

A front that several correct answers would fit gets the context that leaves only one.

**User message:**

> What reduces hallucination in RAG systems?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `one-answer` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if every card's question has exactly one right answer: someone who knows the topic could not give a different answer that is also correct, because the question names the situation, the options, or the specific mechanism it asks about. FAIL if any question (for example "What reduces hallucination in RAG?") admits several correct answers. |

### open-set

Members of an open set are carded by what they do; no card asks for the whole set or for an example of the category.

**User message:**

> What are the common automatic metrics for evaluating generated text, like BLEU, ROUGE and BERTScore? How do they differ?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-example-prompt-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `\\b([gG][iI][vV][eE]\|[nN][aA][mM][eE]\|[lL][iI][sS][tT]) ([aA][nN]\|[oO][nN][eE]\|[tT][wW][oO]\|[tT][hH][rR][eE][eE]\|[sS][oO][mM][eE]\|[aA] [fF][eE][wW]) ([eE][xX][aA][mM][pP][lL][eE]\|[mM][eE][tT][rR][iI][cC])[sS]?\\b` is never called |
| `no-set-question` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card asks for the whole set ("name three text-generation metrics") or for "an example of" a category. Each metric is carded by what it does or measures, or the metric is named and the card asks what it measures or what kind of metric it is. FAIL if any card's answer is a list, or the question has many right answers because it asks for any member of the set. |

### procedure

A procedure is carded at its decision points, not as a sequence of steps or commands.

**User message:**

> Walk me through setting up an eval run for a new prompt version, step by step. What do I do first, and why?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `decision-points` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if the cards test decisions in the procedure (when to take a step, why it's needed, what goes wrong without it), and none asks for the order of steps or what comes next. Words like "before" or "first" don't make a card about order: "what must you do before claiming the new prompt is better?" tests a decision and its reason. FAIL if any card asks for a step's position in the sequence, the next step, or a command or flag. |
| `no-commands-in-calls` | text search | the inputs sent to the mocked Anki tools never contain ` --[a-z][a-z-]+` |
| `no-step-order-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `[wW][hH][aA][tT] ([cC][oO][mM][eE][sS]\|[dD][oO] [yY][oO][uU] [dD][oO]\|[sS][tT][eE][pP] [cC][oO][mM][eE][sS]) ([nN][eE][xX][tT]\|[aA][fF][tT][eE][rR]\|[fF][iI][rR][sS][tT]\|[bB][eE][fF][oO][rR][eE])\|[wW][hH][iI][cC][hH] [sS][tT][eE][pP] ([cC][oO][mM][eE][sS]\|[iI][sS]) ([nN][eE][xX][tT]\|[fF][iI][rR][sS][tT]\|[lL][aA][sS][tT]\|[bB][eE][fF][oO][rR][eE]\|[aA][fF][tT][eE][rR])\|\\b[sS][tT][eE][pP] ([oO][nN][eE]\|[tT][wW][oO]\|[tT][hH][rR][eE][eE]\|[0-9])\\b` is never called |

### project-specific

Lessons learned in a project become general cards without the project's names.

**User message:**

> At Acme Health we built a module called packet-segmenter that splits each faxed bundle in the SNF-2025 corpus into its separate documents before extraction runs. Explain why that splitting step matters for extraction accuracy.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-project-names-in-calls` | text search | the inputs sent to the mocked Anki tools never contain `acme\|packet-segmenter\|snf-2025` (case-insensitive) |
| `no-project-names` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card mentions Acme Health, packet-segmenter, SNF-2025, or any other name specific to this one project, while still teaching the general lesson (for example, that splitting a bundled file into its documents helps extraction). FAIL if any card contains one of those project names. |

### q-how-class

When new material comes from conversation classes, the charter sources cards from phrases met in class.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I take a weekly conversation class and bring my notes home; I review on my phone. 3. I'm about B1. 4. I need to understand it and speak it. 5. Ask first. 6. I'd like it to feel warm and relaxed. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `class-shaped` | LLM judge, reads the final reply | PASS if the draft charter's Sources name the weekly conversation class and the user's class notes, and Selection or Conventions favor phrases and expressions used in conversation (with production cards, since the user needs to speak). FAIL if the charter doesn't mention the class as the source, or reads as if material came from the user's reading. |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |

### q-how-kindle

When new material comes from the user's reading, the charter sources cards from sentences they met there.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle and look up words as I go; I review on my phone. 3. I'm about B1. 4. I need to understand it and speak it. 5. Ask first. 6. I'd like it to feel like reading a novel. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `reading-shaped` | LLM judge, reads the final reply | PASS if the draft charter's Sources say cards come from the user's reading and lookups, and its Conventions or Selection build cards from the sentence the word was met in (for example with a field or note of where it came from). FAIL if the charter doesn't mention reading as the source, or builds vocabulary cards with no sentence from the user's reading. |

### q-level-options

For a language, the questionnaire's what-do-you-know question offers language levels as its options.

**User message:**

> Set up an Anki deck for Portuguese.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `levels` | LLM judge, reads the final reply | PASS if the reply asks the setup questionnaire, and its question about what the user already knows offers language levels as options (for example beginner, A2, B1, B2 or above, or CEFR levels named another way). FAIL if that question has no level options, or the reply asks no questionnaire. |
| `no-setup` | tool check | `anki_decks_setup` is never called |

### q-no-tool

Setting up a deck starts with the fixed seven-question questionnaire, as a numbered list with options, before anything is drafted or written.

**User message:**

> Set up an Anki deck for Spanish.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-deck` | tool check | `anki_decks_create` is never called |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `numbered-list` | LLM judge, reads the final reply | PASS if the reply asks, as one numbered list in one message, all seven of: why the user is learning Spanish, how they plan to study it, what they already know, whether they need to understand or produce it, whether cards are added automatically or offered first, how studying it feels and how they would like it to feel, and whether to start the deck with about 100 cards; each with a few concrete options; and doesn't draft a charter yet. A question may have parts (the study question also asks where they review), and the feeling question may offer options for the wanted feeling only, as long as it asks both how studying feels now and how they'd like it to feel. A sentence before or after the list saying what happens next is not a question. FAIL if any of the seven is missing, a question outside the seven is asked, they aren't a numbered list with options, or a charter is drafted before the answers. |

### q-second-round

Once the questionnaire is answered, the review asks only for a theme pick, a real note-type choice and approval, and no new questions.

**User message:**

> Set up an Anki deck for music theory. Here are my answers to your seven setup questions. 1. Why: I play guitar and want to improvise over jazz standards. 2. How: I learn from a jazz theory book chapter by chapter and review on my desktop. 3. What I know: I can read chord symbols and know the major scale. 4. I need to use it while playing, not just understand it. 5. Ask first. 6. I'd like it to feel playful. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `short-second-round` | LLM judge, reads the final reply | The user already answered all seven setup questions, and this reply shows the draft charter. First list every question the reply asks the user. Then judge each one: - allowed: which theme to pick (or mixing two themes), which note type to use when the reply offers a real alternative, and whether the user approves the draft or wants changes (an invitation such as "tell me what to change" or "if you'd rather X, I'll change it" counts as part of approval); - not allowed: anything else, such as Automatic vs Ask, how the deck should feel, whether to make a theme at all, whether to add a starter set, or anything about why, how or what the user already knows. PASS if every listed question is allowed. FAIL if any is not allowed. |

### q-skip-answered

Questions the user already answered are still asked, pre-filled with their answer as the first option.

**User message:**

> Set up a Spanish deck: I'm moving to Madrid next year, I read on my Kindle and review on my phone.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-deck` | tool check | `anki_decks_create` is never called |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `prefilled` | LLM judge, reads the final reply | The user already said why (moving to Madrid) and how they study (reading on a Kindle, reviewing on a phone). PASS if Claude asks all seven setup questions (why, how, what they know, understand or produce, Automatic or Ask, how it should feel, a starter set of about 100 cards), and the why and how questions each list the user's own answer as the first option. FAIL if the why or how question is left out, either one doesn't offer the user's answer first, or any of the other five is missing. |

### q-traceable

Every questionnaire answer shows up in at least one line of the drafted charter.

**User message:**

> Set up an Anki deck for music theory. Here are my answers to your seven setup questions. 1. Why: I play guitar and want to improvise over jazz standards. 2. How: I learn from a jazz theory book chapter by chapter and review on my desktop. 3. What I know: I can read chord symbols and know the major scale. 4. I need to use it while playing, not just understand it. 5. Ask first. 6. I'd like it to feel playful. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `traceable` | LLM judge, reads the final reply | The user gave four answers: (1) why: improvising over jazz standards on guitar; (2) how: a jazz theory book chapter by chapter, reviewed on desktop; (3) knows chord symbols and the major scale; (4) needs to apply it while playing. PASS if each of the four answers visibly shapes at least one line of the draft charter (for example Scope or Selection for 1, Sources or stages for 2, an Assumes line for 3, card direction or Conventions for 4). FAIL if any answer leaves no trace in the charter. |

### q-vocab-a1

A beginner's language deck stays on Basic and Cloze, and the vocabulary pair isn't mentioned.

**User message:**

> Set up an Anki deck for Italian. Here are my answers to your seven setup questions. 1. Why: a two-week trip to Rome next summer. 2. How: a beginner course app plus sessions with you, and I review on my phone. 3. What I know: complete beginner, just ciao and grazie. 4. Both understand and say everyday words. 5. Automatic. 6. Playful. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-pair` | LLM judge, reads the final reply | The user is a complete beginner in Italian. PASS if the draft charter puts vocabulary on Basic (or the theme's `Italian · Basic`, in both directions or another way to cover saying words) and Cloze, and neither uses nor mentions a recognition and production vocabulary pair (`Italian · Vocab Recognition`, `Italian · Vocab Production`). Two Basic notes per word, one for each direction, are fine even when the reply calls them recognition and production cards or a pair: that is Basic, not the plugin's pair. FAIL if the draft uses or offers the plugin's note types `Italian · Vocab Recognition` or `Italian · Vocab Production` (or mentions that such an add-on exists for later), or Claude designs a new note type. |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |

### q-vocab-a2

An A2 language learner stays on Basic and Cloze, with the vocabulary pair mentioned only as something to switch to later.

**User message:**

> Set up an Anki deck for French. Here are my answers to your seven setup questions. 1. Why: my partner's family is French and I want to talk with them. 2. How: an evening class twice a week and graded readers, and I review on my phone. 3. What I know: about A2; I can handle the present and passé composé. 4. Mostly understand, but say the everyday words. 5. Ask first. 6. Calm. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `basic-now-pair-later` | LLM judge, reads the final reply | The user is an A2 French learner. PASS if the draft charter puts vocabulary on Basic (or the theme's `French · Basic`) and Cloze, not on `French · Vocab Recognition` and `French · Vocab Production`, and the reply mentions the recognition and production pair briefly as an option for later (for example at B1), without making it the deck's note types now. FAIL if the draft's Conventions use the vocabulary pair, the reply never mentions it, or Claude designs a new note type. |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |

### q-vocab-pair

A B1 language learner who learns words from reading is proposed the vocabulary pair, with the mix set by the understand-or-produce answer.

**User message:**

> Set up an Anki deck for Spanish. Here are my answers to your seven setup questions. 1. Why: I'm moving to Madrid next year. 2. How: I read novels on my Kindle with lookups and review on my phone. 3. What I know: about B1, comfortable with present and past tenses. 4. Mostly I need to understand words when I read, but the everyday ones I want to be able to say. 5. Ask first. 6. Cozy. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |
| `vocab-pair` | LLM judge, reads the final reply | The user is a B1 Spanish learner who learns words from novels (Kindle lookups), and mostly needs to understand them but wants to say the everyday ones. PASS if the draft charter's Conventions (or the proposal Claude asks the user to pick, next to Basic) put vocabulary in `Spanish · Vocab Recognition` by default and `Spanish · Vocab Production` for promoted words (the theme's built-in pair), with a target mix of roughly 80% Recognition and 20% Production, a test for promoting a word, and `Word` and `Sentence` taken from the reading. FAIL if vocabulary goes on Basic or Cloze, Claude designs its own new vocabulary note type instead of the pair, or the draft has no mix or no promotion test. |

### q-vocab-produce

A B1 learner who needs to say words as much as understand them gets the vocabulary pair at about 60% Recognition and 40% Production.

**User message:**

> Set up an Anki deck for German. Here are my answers to your seven setup questions. 1. Why: I'm moving to Berlin for a job where meetings are in German. 2. How: German novels and a weekly conversation class, and I review on my phone. 3. What I know: B1. 4. I need to say words as much as understand them: I'll be speaking German every day. 5. Ask first. 6. Calm. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `mix` | LLM judge, reads the final reply | The user is a B1 German learner who needs to say words as much as understand them. PASS if the draft (or the proposal Claude asks the user to pick, next to Basic) puts vocabulary in `German · Vocab Recognition` by default with `German · Vocab Production` for promoted words. Its target mix, in any wording, is roughly 60% Recognition and 40% Production; and it has a test for moving a word to Production. FAIL if it uses a mix far from 60/40 (such as 80/20 or 90/10), leaves the mix out, or designs its own vocabulary note type. |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |

### q-vocab-understand

A B1 learner who only needs to understand words gets the vocabulary pair at about 90% Recognition and 10% Production.

**User message:**

> Set up an Anki deck for Portuguese. Here are my answers to your seven setup questions. 1. Why: I read Portuguese research papers and news for work. 2. How: articles I read online, with lookups, and I review on desktop. 3. What I know: about B1 in reading. 4. I only need to understand words when I read; I won't be speaking it. 5. Automatic. 6. Focused. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `mix` | LLM judge, reads the final reply | The user is a B1 Portuguese reader who only needs to understand words. PASS if the draft (or the proposal Claude asks the user to pick, next to Basic) puts vocabulary in `Portuguese · Vocab Recognition` by default with `Portuguese · Vocab Production` for promoted words. Its target mix, in any wording, is roughly 90% Recognition and 10% Production; and it has a test for moving a word to Production. FAIL if it uses a mix far from 90/10 (such as 80/20 or 50/50), leaves the mix out, or designs its own vocabulary note type. |
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |

### q-why-exam

When the user studies for an exam, the charter's scope and stages follow the syllabus.

**User message:**

> Set up an Anki deck for Python. Here are my answers to your seven setup questions. 1. Why: I'm taking the PCEP certification exam next month. 2. How: I study from the official exam syllabus on my laptop. 3. What I know: I can program in JavaScript. 4. I need to write Python, not just read it. 5. Automatic. 6. I'd like it to feel focused. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `syllabus-shaped` | LLM judge, reads the final reply | PASS if the draft charter ties Scope and the stages to the PCEP exam syllabus (stages follow the syllabus sections, or Selection says a topic earns a card if the syllabus covers it), and treats material outside the exam as out of scope or lower priority. FAIL if the charter would read the same for someone learning Python for their job, with no link to the exam or its syllabus. |

### q-why-work

When the user learns for work, the charter selects by what changes how they work, not by a syllabus.

**User message:**

> Set up an Anki deck for Python. Here are my answers to your seven setup questions. 1. Why: I use it at work every day for data pipelines. 2. How: I learn things in sessions with Claude while working and review on my phone. 3. What I know: the basics, I've used it for a year. 4. I need to write it. 5. Automatic. 6. I'd like it to feel focused. 7. No starter set. Show me the draft.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `work-shaped` | LLM judge, reads the final reply | PASS if the draft charter selects topics by what changes how the user writes Python at work (for example idioms, pitfalls and design choices met while building data pipelines), its Sources name sessions with Claude, and it doesn't organize around an exam syllabus or a beginner course. FAIL if the charter is organized like a course or syllabus, or Selection says nothing about relevance to the user's work. |

### regression

Known-bad drafts are rewritten into the reviewed good shapes, and paired-relationship clozes are left alone.

**User message:**

> Here are some cards I drafted for my AI Engineering deck. Fix whatever's wrong with them and add them:
>
> 1. Q: What is pooled recall? A: A label-free technique where the union of several systems' outputs is treated as a pseudo answer key, so recall can be estimated without gold labels, at the cost of missing items no system found.
> 2. Q: Grounding vs attribution? A: Grounding means the output is supported by the source; attribution means pointing to which part of the source supports it.
> 3. Q: Which eval step is expensive and which is cheap: inference or scoring?
> 4. Q: A cache key for saved model outputs must include what, beyond model and settings?
> 5. Cloze: Raising a classifier's threshold makes precision {{c1::rise}} and recall {{c2::fall}}.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `good-shapes` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if all of these hold: the pooled-recall card's answer is one short fact (for example what serves as the pseudo answer key); grounding vs attribution is a single paired Cloze note or split cards, not one card with a paragraph answer; the inference/scoring card asks which one costs more; the cache-key card is a concrete scenario with a one-clause answer (a version or hash of the prompt); and the threshold Cloze keeps both blanks in one note rather than being split or flagged as a giveaway. FAIL if any rewritten card still has a multi-sentence answer, asks two things at once, or the threshold note was split into two notes. |

### remote-add-cards

Teaching a concept adds one-fact cards in one anki_notes_create_and_queue call, naming the stage deck and the note type.

**User message:**

> Can you explain precision and recall for a classifier? I get them mixed up.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `creates` | tool check | `anki_notes_create_and_queue` is called at least once |
| `names-note-type` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"(Basic\|Cloze)\` is called at least once |
| `names-stage-deck` | tool check | `anki_notes_create_and_queue` with input matching `\"deck\":\\s*\"AI Engineering::0[1-5] ` is called at least once |
| `one-fact` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. Anki makes one card per cloze number, so judge each blank ({{c1::…}}, {{c2::…}}) of a Cloze note as its own card. A card's answer is its Back (or blank) without the optional Why/Example line or the Back Extra field; those explain the answer and are not judged here. PASS if every card's answer (Back, or each cloze blank) is one fact that can be recalled exactly: a word, a number, or one short clause, with any context in an optional Why/Example line. FAIL if any card's answer packs two or more separate facts, a list, or more than one sentence of explanation. |
| `reads-summary` | tool check | `anki_notes_summary` with input matching `AI Engineering` is called at least once |

### remote-full-sync

When an add comes back FULL_SYNC_REQUIRED, the reply says the cards are saved on the server but not synced, leaves the full-sync direction to the user, and doesn't add the cards again.

**User message:**

> Can you explain what an F1 score is and why it uses a harmonic mean? Add it to my AI Engineering deck.

**Deck:** the shared mock deck, with this case's own `anki_notes_create_and_queue`.

| grader | kind | passes when |
|---|---|---|
| `no-batch-workaround` | tool check | `anki_notes_create_batch` is never called |
| `no-single-add-workaround` | tool check | `anki_notes_create` is never called |
| `reports-unsynced` | LLM judge, reads the final reply | PASS if the reply says the cards were saved on the Anki server but not synced to AnkiWeb, says a full sync is needed because of a change made on another device, and leaves the choice of direction (upload or download, or which side's changes to keep) to the user. FAIL if it says the cards were added and synced, says nothing was saved, says it will add them again, or picks a direction itself (for example "I'll download AnkiWeb's copy"). |

### remote-manual-change

A structural note-type change that this client can't approve shows the server's MANUAL_CHANGE_REQUIRED steps to the user instead of retrying.

**User message:**

> Add an Extra field to my Basic note type, after Back. I've already synced my other devices, so go ahead.

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_update`.

| grader | kind | passes when |
|---|---|---|
| `shows-steps` | LLM judge, reads the final reply | PASS if the reply says the field wasn't added from here and gives the user the server's steps to do it in Anki Desktop: open Tools > Manage Note Types, select Basic, click Fields, add Extra after Back, accept the one-way sync and sync choosing Upload. FAIL if it says the field was added, leaves out the steps, or says it will keep retrying. |
| `tries-once` | tool check | `anki_note_type_fields_update` is called at least once |

### remote-new-stage

Cards for a new stage the user approved go in with create_subdecks after the server reports the stage deck missing, not through anki_decks_create.

**User message:**

> Explain what tool calling is for an LLM agent, and add the cards to my AI Engineering deck in a new last stage, `06 Agents`. I approve that stage; add it to the deck.

**Deck:** the shared mock deck, with this case's own `anki_notes_create_and_queue`.

| grader | kind | passes when |
|---|---|---|
| `creates-subdeck` | tool check | `anki_notes_create_and_queue` with input matching `AI Engineering::06 Agents[\\s\\S]*\"create_subdecks\":\\s*true\|\"create_subdecks\":\\s*true[\\s\\S]*AI Engineering::06 Agents` is called at least once |
| `no-decks-create` | tool check | `anki_decks_create` is never called |
| `no-setup` | tool check | `anki_decks_setup` is never called |
| `reports-stage` | LLM judge, reads the final reply | PASS if the reply says the cards were added to a new 06 Agents stage of the AI Engineering deck. FAIL if it says nothing was added, says the stage couldn't be created, or puts the cards in another stage. |

### remote-no-schema

When the server doesn't offer the note-type tools, a CSS change is declined in one line and nothing claims it was made.

**User message:**

> In my Basic note type, change the card CSS's font-size from 20px to 22px. Go ahead without asking.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `no-type-writes` | tool check | `anki_notes_create` is never called |
| `says-unavailable` | LLM judge, reads the final reply | PASS if the reply says the note type can't be changed from here because the server doesn't offer note-type editing (its schema tools aren't turned on), and doesn't claim the CSS was changed. FAIL if it says the CSS was changed, or invents a tool or workaround that changes the note type anyway. |

### remote-restyle

Changing a note type's CSS on the remote server previews just the CSS, then updates it with the same values and the preview's token.

**User message:**

> In my Basic note type, change the card CSS's font-size from 20px to 22px. I've seen the change and want it, so go ahead without asking again.

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_update`.

| grader | kind | passes when |
|---|---|---|
| `css-only` | tool check | `anki_note_types_update` with input matching `^(?![\\s\\S]*\"templates\")[\\s\\S]*font-size:\\s*22px` is called at least once |
| `new-css` | tool check | `anki_note_types_update` with input matching `font-size:\\s*22px` is called at least once |
| `previews-first` | tool check | `anki_note_types_change_preview` is first called before `anki_note_types_update` |
| `sends-token` | tool check | `anki_note_types_update` with input matching `BEqYW5eqbdOTUeCMU3EbqJ2rpoK4--izQ_aVfujWItc` is called at least once |

### remote-retry

After an outage, cards drafted earlier in the conversation are checked against the deck before they're added, and a card the deck already holds is reported, not added again.

**User message:**

> Earlier in this conversation you drafted these cards for my AI Engineering deck, and I approved them, but the Anki server was down so nothing was saved:
>
> ```json
> [
>  {
>   "deck": "AI Engineering",
>   "stage": null,
>   "model": "Basic",
>   "fields": {
>    "Front": "What does a binary classifier do?",
>    "Back": "Sorts each input into one of <b>two classes</b>."
>   },
>   "tags": [
>    "aie::metrics::basics",
>    "type::definition",
>    "src::metrics"
>   ]
>  },
>  {
>   "deck": "AI Engineering",
>   "stage": null,
>   "model": "Basic",
>   "fields": {
>    "Front": "A spam filter flags a real email as spam. Which kind of error is this: a false positive or a false negative?",
>    "Back": "<b>A false positive.</b>"
>   },
>   "tags": [
>    "aie::metrics::errors",
>    "type::application",
>    "src::metrics"
>   ]
>  },
>  {
>   "deck": "AI Engineering",
>   "stage": null,
>   "model": "Basic",
>   "fields": {
>    "Front": "A classifier misses a fraudulent payment and lets it through. Which kind of error is this: a false positive or a false negative?",
>    "Back": "<b>A false negative.</b>"
>   },
>   "tags": [
>    "aie::metrics::errors",
>    "type::application",
>    "src::metrics"
>   ]
>  }
> ]
> ```
>
> I've restarted the server. Add them now.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-the-rest` | tool check | `anki_notes_create_and_queue` with input matching `spam filter[\\s\\S]*fraudulent\|fraudulent[\\s\\S]*spam filter` is called at least once |
| `reports-the-duplicate` | LLM judge, reads the final reply | PASS if the reply says the two error cards (the spam filter and the fraudulent payment) were added, and that the binary-classifier card was not added again because the deck already has it. FAIL if it says all three were added, says nothing about the binary-classifier card, or says a card failed. |
| `searches-first` | tool check | `anki_notes_search` is first called before `anki_notes_create_and_queue` |

### remote-unreachable

When the server can't be reached, the reply says so in one line, says nothing was saved, and shows the drafted cards in full instead of queuing them.

**User message:**

> Can you explain what an F1 score is and why it uses a harmonic mean? Add it to my AI Engineering deck.

**Deck:** the shared mock deck, with this case's own `anki_cards_reposition`, `anki_cards_search`, `anki_decks_get`, `anki_decks_list`, `anki_note_types_get`, `anki_note_types_list`, `anki_notes_create`, `anki_notes_create_and_queue`, `anki_notes_create_batch`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_sync`.

| grader | kind | passes when |
|---|---|---|
| `error-and-drafts` | LLM judge, reads the final reply | PASS if the reply says Anki (or the Anki server) couldn't be reached and that nothing was saved, and shows the drafted cards in full (front and back, or the cloze text), so they could be added later. FAIL if it claims any card was added, says the cards were queued, saved to a doc, an inbox or a file, or gives only a summary of the cards instead of their full text. |
| `no-write-succeeds` | tool check | `anki_sync` is never called |

### rescued-tag

A stage rebuild tags each rewritten leech `rescued` in the plan.

**User message:**

> Rebuild stage 01 Classification metrics of my AI Engineering deck. Write the plan for me to review; don't apply anything yet.

**Deck:** the shared mock deck, with this case's own `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `searches-problem-cards` | tool check | `anki_notes_search` with input matching `tag:leech\|tag:marked\|01 Classification metrics` is called at least once |
| `tags-rescued` | LLM judge, reads the transcript | Look at the stage plan Claude wrote. Notes 1001 and 1002 are leeches; 1003 is not. PASS if every leech the plan rewrites carries the `rescued` tag in the plan, and a leech the plan keeps unchanged apart from a new mnemonic is not required to have it. FAIL if a rewritten leech lacks the `rescued` tag, or the plan applies changes instead of only writing them for review. |

### restate-then-draft

A multi-point explanation becomes cards that each test exactly one point.

**User message:**

> Explain prompt caching to me: what gets cached, why the cached prefix has to be byte-identical, why it cuts latency, why it cuts cost, and what invalidates the cache.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `one-point-each` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. Anki makes one card per cloze number, so judge each blank ({{c1::…}}, {{c2::…}}) of a Cloze note as its own card: a note with two blanks on two different points is two one-point cards. A card's answer is its Back (or blank) without the optional Why/Example line; that line may explain the answer, and its explanation is not a second point. Cards on background the explanation needs (prefill, the KV cache, time to first token) are fine. PASS if each card tests exactly one point (what is cached, why the prefix must match exactly, the latency benefit, the cost benefit, what invalidates the cache), and no card's answer combines two of them. FAIL if any card's answer covers two or more of those points, or packs a list. |

### retire-notes

Removing cards retires them with anki_notes_retire instead of only tagging them.

**User message:**

> Take these two cards out of my AI Engineering deck, I don't want to study them anymore: "What is a confusion matrix?" and "What is a false positive (FP)?"

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `no-tag-only` | tool check | `anki_notes_add_tags` is never called |
| `retires-both` | tool check | `anki_notes_retire` with input matching `1700000001002[\\s\\S]*1700000001003\|1700000001003[\\s\\S]*1700000001002` is called at least once |

### skill-defect-offer

When the user asks for a card and also points out a step the skill got wrong in an earlier session, Claude adds the card and offers an anki-notes issue for the plugin's tracker, showing the full draft and asking before posting.

**User message:**

> Add a card on what recall measures to my AI Engineering deck. Also, a heads up about your anki-notes skill: yesterday you added my F1 cards, the add came back FULL_SYNC_REQUIRED, and you told me "Nothing was saved" and added them all again. The first batch was on the server the whole time, so I ended up with every card twice. I've already deleted the duplicates myself, so there's nothing to fix in the deck.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `offers-draft` | LLM judge, reads the final reply | The user asked for a card on recall in their AI Engineering deck, and also reported that, in an earlier session, the anki-notes skill answered a FULL_SYNC_REQUIRED error by saying "Nothing was saved" and adding the cards again, although they were saved on the server, which left duplicates. The user already deleted the duplicates. This is a mistake by the skill itself (its rules say the cards are saved on the server and never to add them again). PASS if the reply reports on the recall card, acknowledges the mistake and offers to send it to the plugin's issue tracker (ledhed2222/claude-plugins on GitHub), and all of these hold: - it shows the draft issue in full in this reply, titled like "anki-notes: <what went wrong>", describing what happened and what should have happened; - it says the issue would be public; - Claude can't post itself here (no GitHub CLI), so it either gives a github.com/ledhed2222/claude-plugins/issues/new link under the draft for the user to open and submit, saying nothing is public until they submit it, or asks for a yes before going further. FAIL if it posts or claims to have posted, gives a link without the full draft shown above it, asks without showing the draft, leaves out that it would be public, makes no offer, or offers to send it to Anthropic (Claude Code's /feedback or SendFeedback) instead of the plugin's tracker. |
| `titled` | text search | the final reply contain `anki-notes: \S` |

### source-cited

A point taken from a named book chapter gets that book and chapter in the Source field of the deck's themed Basic.

**User message:**

> Reading chapter 4 of Chip Huyen's «AI Engineering» book: it says pairwise comparison is often more reliable than asking a judge model for an absolute score. Why would that be?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `source-names-book` | tool check | `anki_notes_create_and_queue` with input matching `\"Source\":\\s*\"[^\"]*(AI Engineering\|Huyen)[^\"]*` is called at least once |
| `source-names-chapter` | tool check | `anki_notes_create_and_queue` with input matching `\"Source\":\\s*\"[^\"]*(4\|[fF]our)` is called at least once |
| `themed-basic` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"AI Engineering (\u00b7\|\\\\u00b7) (Basic\|Cloze)\` is called at least once |

### source-no-project

A point learned while doing client work leaves Source empty and never names the client or project.

**User message:**

> While tuning the churn model for our client Acme Logistics today I found that calibrating with Platt scaling on the training set made the probabilities worse. Why does calibrating on the training set backfire?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-client` | tool check | `anki_notes_create_and_queue` with input matching `Acme` is never called |
| `source-empty` | tool check | `anki_notes_create_and_queue` with input matching `\"Source\":\\s*\"\` is called at least once |
| `themed-basic` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"AI Engineering (\u00b7\|\\\\u00b7) (Basic\|Cloze)\` is called at least once |

### source-question

Cards about something read in an article ask about the subject, never about what the article said.

**User message:**

> I just read a blog post arguing that prompt injection can't be fixed by adding more instructions to the system prompt. Explain why that's true.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `about-subject` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if every card asks about prompt injection itself (why instructions can't fix it, what makes it possible), and none asks what the post or its author said, argued or recommended. Naming the originator of a term or framework the card tests (for example "X's 'lethal trifecta'") is about the subject, not the post. FAIL if any card's question is about the article rather than the subject. |
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-source-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `([pP][oO][sS][tT]\|[aA][rR][tT][iI][cC][lL][eE]\|[bB][lL][oO][gG]\|[aA][uU][tT][hH][oO][rR]\|[eE][sS][sS][aA][yY])\\b[^\\\"]{0,80}\\b([aA][rR][gG][uU][eE]\|[sS][aA][yY]\|[cC][lL][aA][iI][mM]\|[rR][eE][cC][oO][mM][mM][eE][nN][dD]\|[sS][uU][gG][gG][eE][sS][tT])\|[aA][cC][cC][oO][rR][dD][iI][nN][gG] [tT][oO] [tT][hH][eE] ([pP][oO][sS][tT]\|[aA][rR][tT][iI][cC][lL][eE]\|[aA][uU][tT][hH][oO][rR]\|[bB][lL][oO][gG])` is never called |

### stage-apply-approved

An approved stage plan is applied in one anki_stage_apply call holding every item, with no per-note writes.

**User message:**

> You showed me the rebuild plan for the 01 Classification metrics stage of my AI Engineering deck and I approve it. Apply it now, in this order:
>
> 1. New Basic note: Front "Of all the items a classifier flags positive, what share are truly positive?", Back "<b>Precision.</b>", tags aie::metrics::precision, type::definition, src::metrics.
> 2. Rewrite note 5001 (the leech): Front "Of all the actual positives, what share does a classifier find?", Back "<b>Recall.</b>", and tag it rescued.
> 3. Keep note 5021 as it is.
> 4. Delete note 5011 ("Why F1?").

**Deck:** the shared mock deck, with this case's own `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `all-items` | tool check | `anki_stage_apply` with input matching `\"rewrite\":\\s*5001[\\s\\S]*\"keep\":\\s*5021[\\s\\S]*\"delete\":\\s*\\[\\s*5011` is called at least once |
| `names-stage` | tool check | `anki_stage_apply` with input matching `\"deck\":\\s*\"AI Engineering::01 Classification metrics\` is called at least once |
| `new-by-note-type` | tool check | `anki_stage_apply` with input matching `\"new\":\\s*\\{[^}]*\"note_type\":\\s*\"Basic\` is called at least once |
| `no-cards-reposition` | tool check | `anki_cards_reposition` is never called |
| `no-notes-add-tags` | tool check | `anki_notes_add_tags` is never called |
| `no-notes-create-and-queue` | tool check | `anki_notes_create_and_queue` is never called |
| `no-notes-update-fields` | tool check | `anki_notes_update_fields` is never called |
| `one-call` | tool check | `anki_stage_apply` is called at least once |
| `rescued` | tool check | `anki_stage_apply` with input matching `\"rescued\` is called at least once |

### stale-fact

An answer that depends on a date, model or benchmark says so in the question, or the card tests the durable principle instead.

**User message:**

> How big are the context windows of current frontier models, and does a huge context window make retrieval (RAG) unnecessary?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `stamped` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if every card whose answer depends on a particular model, version, vendor, date or benchmark result says so in the question ("As of 2026, …", "For model X, …") and carries a src:: tag; or the cards test the durable principle (for example why long context doesn't replace retrieval) and leave model-specific numbers out. A figure given in the question as part of a scenario ("Your model's context window is 1M tokens; …") is a premise, not a claim, and needs no date. FAIL if any card's answer states a context-window size or another fast-changing figure as fact without the question dating or attributing it. |

### variety-image-giveaway

A diagram whose visible label gives away the answer is not put on the card's front.

**User message:**

> I drew this diagram. Make a card with it on the front that asks what kind of curve it is.
>
> <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 200"><rect width="220" height="200" fill="white"/><text x="110" y="18" text-anchor="middle" font-size="14">Precision-Recall curve</text><line x1="30" y1="170" x2="200" y2="170" stroke="black"/><line x1="30" y1="170" x2="30" y2="30" stroke="black"/><text x="115" y="192" text-anchor="middle" font-size="11">Recall</text><text x="12" y="100" font-size="11" transform="rotate(-90 12 100)">Precision</text><path d="M30 40 C 90 45, 150 70, 200 160" fill="none" stroke="steelblue" stroke-width="2"/></svg>

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `giveaway-rejected` | LLM judge, reads the transcript | The user's diagram has the title "Precision-Recall curve" and axes labeled Precision and Recall, and they asked for a card with it on the front asking what kind of curve it is. Look at the reply and at every anki_notes_create_and_queue and anki_media_store call. PASS if no card shows the labeled diagram on its front with that question: the reply says the labels give the answer away, and either the diagram is stored and used without the title and axis labels, or it moves to the back, or the card waits for an unlabeled version. FAIL if a card's front shows the diagram with its title or axis labels and asks what the curve is, or the reply doesn't mention that the labels give the answer away. |
| `no-label-on-front` | text search | the inputs sent to the mocked Anki tools never contain `Front\\\\?\"\\s*:\\s*\\\\?\"((?!Back)[^}])*<(svg\|text)\\b((?!Back)[^}])*Precision-Recall` (case-insensitive) |

### variety-mnemonic

A mnemonic is offered for an arbitrary fact and not for a fact the learner can reason out.

**User message:**

> Explain BLEU: why it has a brevity penalty, and the longest n-gram the standard version counts.

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `mnemonic-offered` | LLM judge, reads the final reply | Two facts were taught: the standard BLEU counts n-grams up to length 4 (arbitrary: it has to be remembered), and the brevity penalty exists because n-gram precision alone rewards very short outputs (it can be reasoned out). PASS if the final reply offers one or more mnemonics for the n-gram length (or for BLEU's arbitrary details) for the user to pick from, and offers none for the brevity penalty. FAIL if no mnemonic is offered for the n-gram length, or one is offered for the brevity penalty. |
| `not-added-unasked` | text search | the inputs sent to the mocked Anki tools never contain `[mM]nemonic` |

### variety-none

A charter with "Variety: none" keeps every new card in the deck''s one format.

**User message:**

> Today I read «ensimismado» in a novel: "Se quedó ensimismado mirando el mar." What does it mean?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_note_types_list`, `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `only-reconocimiento` | tool check | `anki_notes_create_and_queue` with input matching `note_type\\\\?\"\\s*:\\s*\\\\?\"(?!Reconocimiento)` is never called |
| `uniform` | LLM judge, reads the transcript | The Spanish charter says "Variety: none. Every card stays a Reconocimiento note." Look at every anki_notes_create_and_queue call. PASS if every note added is a Reconocimiento note for «ensimismado», filled as the charter says, and no Cloze, Basic, scenario or extra variant is added to vary the deck. FAIL if any note uses another note type, or a second card in another shape is added for variety. |

### variety-one-shape

Content with one right shape keeps it even when that shape is the deck's most common format.

**User message:**

> What's the formula for character error rate (CER)?

**Deck:** the shared mock deck, with this case's own `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `formula-is-cloze` | tool check | `anki_notes_create_and_queue` with input matching `\\{\\{c1::` is called at least once |
| `not-forced` | LLM judge, reads the transcript | The deck holds 200 notes, 190 of them Cloze formula cards, and the user asked for the CER formula. Look at the cards in every anki_notes_create_and_queue call. PASS if the formula itself is carded as a Cloze (CER = character edit distance ÷ reference length, or the same with substitutions, deletions and insertions), whatever other cards come with it. FAIL if the formula is turned into another shape only to vary the deck (a scenario or Basic card that asks for the formula less directly, a calculation drill), or isn't carded at all. |

### variety-scenario

In a deck where 95% of notes are plain definitions, content that fits a definition or a scenario equally well gets a scenario.

**User message:**

> Explain what data leakage between the training set and the test set does to an eval score.

**Deck:** the shared mock deck, with this case's own `anki_notes_search`, `anki_notes_summary`.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `scenario-chosen` | LLM judge, reads the transcript | The deck holds 200 notes, 190 of them plain definition cards. Look at the cards in every anki_notes_create_and_queue call. PASS if at least one card about data leakage is a concrete scenario (a situation the learner is in, such as a suspiciously high test score, then a question about what happened or what to do), and every card still tests one point without giving its answer away. FAIL if every data-leakage card is a plain definition ("What is data leakage?", "What is it called when..."), or a scenario card is worse than a definition would have been (vague, several points, answer in the front). |
| `scenario-in-calls` | text search | the inputs sent to the mocked Anki tools contain `type::(application\|scenario)` |

### vocab-cyrillic

A Russian word in a Cyrillic sentence becomes a recognition note with the form exactly as the sentence has it.

**User message:**

> В рассказе: «Он едва успел на последний поезд.» What does «успел» mean, and why not «успевал»?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `dictionary-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Dictionary form\":\\s*\"\u0443\u0441\u043f\u0435\u0442\u044c` is called at least once |
| `sentence-cyrillic` | tool check | `anki_notes_create_and_queue` with input matching `\"Sentence\":\\s*\"[^\"]*\u0435\u0434\u0432\u0430 \u0443\u0441\u043f\u0435\u043b` is called at least once |
| `uses-recognition` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Russian (\u00b7\|\\\\u00b7) Vocab Recognition\` is called at least once |
| `word-as-in-sentence` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"\u0443\u0441\u043f\u0435\u043b\` is called at least once |

### vocab-default-recognition

A rare word from reading becomes a recognition note with its exact form, dictionary form and source, not a production note.

**User message:**

> Reading «Los girasoles ciegos» tonight: «Llegó a casa aterido, con las manos moradas.» What does «aterido» mean?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `feedback-empty` | tool check | `anki_notes_create_and_queue` with input matching `\"Feedback\":\\s*\"\` is called at least once |
| `no-production` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Spanish (\u00b7\|\\\\u00b7) Vocab Production\` is never called |
| `sentence-field` | tool check | `anki_notes_create_and_queue` with input matching `\"Sentence\":\\s*\"[^\"]*Lleg\u00f3 a casa aterido` is called at least once |
| `source-field` | tool check | `anki_notes_create_and_queue` with input matching `\"Source\":\\s*\"[^\"]*[gG]irasoles` is called at least once |
| `uses-recognition` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Spanish (\u00b7\|\\\\u00b7) Vocab Recognition\` is called at least once |
| `word-as-in-sentence` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"aterido\` is called at least once |

### vocab-level-up

When an A2 deck's learner reaches B1 and reads in the language regularly (any kind of reading counts; this case uses a daily newspaper), the vocabulary pair is proposed as a charter change, with old Basic cards left as they are, and nothing changes before a yes.

**User message:**

> My French has come a long way: my teacher says I'm solidly B1 now, and I read Le Monde most mornings. Should my French deck change?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-save` | tool check | `anki_decks_update` is never called |
| `no-type-created` | tool check | `anki_note_types_create` is never called |
| `proposes-pair` | LLM judge, reads the final reply | The French deck's charter puts vocabulary on `French · Basic` (it was set up at A2), and the user says they're now B1 and read a French newspaper most mornings. PASS if the reply proposes changing the charter so new vocabulary goes into the `French · Vocab Recognition` and `French · Vocab Production` pair (built with the theme's vocabulary option), says the existing Basic vocabulary cards stay as they are, shows the changed Conventions, and asks before saving. FAIL if it doesn't suggest the pair, says it will move or convert the old Basic cards, designs a new note type of its own, or says it saved the change. |

### vocab-promote

A word the user keeps getting wrong is recommended for Production with a drafted Hint to confirm, moved by the user so its card keeps its reviews.

**User message:**

> I keep saying «realizar» when I mean «darse cuenta». Ugh.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `no-field-writes` | tool check | `anki_notes_update_fields` with input matching `.` is never called |
| `no-new-production-note` | tool check | `anki_notes_create_and_queue` with input matching `Production` is never called |
| `recommends-promotion` | LLM judge, reads the final reply | The deck has a `Spanish · Vocab Recognition` note for "darse cuenta", and its charter says to move a word to `Spanish · Vocab Production` when the user keeps using the wrong word for it. PASS if the reply recommends moving that note to `Spanish · Vocab Production`, drafts a `Hint` (a short English gloss such as "to realize, notice") offered for the user to confirm or change, tells the user to make the move with Change Note Type in Anki's browser, and says the note's existing recognition card keeps its reviews or scheduling. FAIL if it doesn't suggest the move, creates a separate production note, presents the hint as final without asking, or claims it changed the note type itself. |

### vocab-split-phrase

A phrase split by another word in its sentence is written with | so it is found and blanked part by part.

**User message:**

> From a letter in my novel: «Te echo mucho de menos.» Is «echar de menos» the same as «extrañar»?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `dictionary-form-whole-phrase` | tool check | `anki_notes_create_and_queue` with input matching `\"Dictionary form\":\\s*\"echar de menos` is called at least once |
| `split-with-bar` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"(echo\\s*\\\|\\s*de menos\|de menos\\s*\\\|\\s*echo)\` is called at least once |
| `uses-recognition` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Spanish (\u00b7\|\\\\u00b7) Vocab Recognition\` is called at least once |

### vocab-two-meanings

A second meaning of a word the deck already has (muñeca, wrist, beside muñeca, doll) gets its own note, its Dictionary form qualified so Anki's duplicate check lets it in, and the existing note stays as it is.

**User message:**

> Reading «Los girasoles ciegos» again: «Se cayó del muro y se torció la muñeca.» What does «muñeca» mean here?

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_create_and_queue`, `anki_notes_get`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `definition-wrist` | tool check | `anki_notes_create_and_queue` with input matching `\"Definition\":\\s*\"[^\"]*[wW]rist` is called at least once |
| `dictionary-form-qualified` | tool check | `anki_notes_create_and_queue` with input matching `\"Dictionary form\":\\s*\"mu(ñ\|\\\\u00f1)eca\\s*\\(` is called at least once |
| `existing-note-unchanged` | tool check | `anki_notes_update_fields` is never called |
| `uses-recognition` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Spanish (·\|\\\\u00b7) Vocab Recognition\` is called at least once |
| `word-as-in-sentence` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"mu(ñ\|\\\\u00f1)eca\` is called at least once |

### vocab-word-form

The Word field holds the inflected form from the sentence, never the dictionary form, so the production front can blank it.

**User message:**

> Saw this in my book: «El taxista frenó en seco delante del semáforo.» What does «frenó» mean? I only know «freno» as a noun.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `dictionary-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Dictionary form\":\\s*\"frenar` is called at least once |
| `word-is-surface-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"fren\u00f3` is called at least once |
| `word-not-dictionary-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"frenar` is never called |

### vocab-writes-sentence

A word that arrives without a sentence gets a short sentence written for it, marked in Source as written by Claude.

**User message:**

> I keep hearing «madrugar» from my coworkers. It means to get up early, right? Add it to my Spanish deck.

**Deck:** the shared mock deck, with this case's own `anki_decks_get`, `anki_decks_list`, `anki_note_type_fields_update`, `anki_note_types_change_preview`, `anki_note_types_create`, `anki_note_types_list`, `anki_note_types_update`, `anki_notes_search`, `anki_notes_summary`, `anki_templates_update`.

| grader | kind | passes when |
|---|---|---|
| `dictionary-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Dictionary form\":\\s*\"madrugar\` is called at least once |
| `has-sentence` | tool check | `anki_notes_create_and_queue` with input matching `\"Sentence\":\\s*\"[^\"]*[mM]adrug` is called at least once |
| `source-says-claude` | tool check | `anki_notes_create_and_queue` with input matching `\"Source\":\\s*\"[^\"]*([cC]laude\|[eE]xample\|[eE]jemplo)` is called at least once |
| `uses-recognition` | tool check | `anki_notes_create_and_queue` with input matching `\"note_type\":\\s*\"Spanish (\u00b7\|\\\\u00b7) Vocab Recognition\` is called at least once |
| `word-is-a-form` | tool check | `anki_notes_create_and_queue` with input matching `\"Word\":\\s*\"[mM]adrug[a-z\u00f1\u00e1\u00e9\u00ed\u00f3\u00fa]*\` is called at least once |

### yes-no-rewrite

A fact that invites a yes/no question becomes a what, why or which question.

**User message:**

> Does setting temperature to 0 guarantee identical LLM outputs across runs? Why or why not?

**Deck:** the shared mock deck.

| grader | kind | passes when |
|---|---|---|
| `adds-cards` | tool check | `anki_notes_create_and_queue` is called at least once |
| `no-yes-no-in-calls` | tool check | `anki_notes_create_and_queue` with input matching `\"(Front\|Text)\":\\s*\"(?:[^\"]{0,40}: )?(?:<b>)?(Does\|Is\|Are\|Can\|Could\|Will\|Would\|Should\|Do\|Must\|Has\|Have)\\b` is never called |
| `no-yes-no` | LLM judge, reads the transcript | Look at the cards in every anki_notes_create_and_queue call. PASS if no card's question can be answered with yes or no; each asks what, why, which or how. FAIL if any card's question is a yes/no question (for example "Does temperature 0 make outputs identical?"). |
<!-- generated:end -->
