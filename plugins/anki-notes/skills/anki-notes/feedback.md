# Working through feedback

Read this when the user asks to go through their feedback on cards: "incorporate my feedback", "fix my cards from my feedback", "go through my feedback on Spanish". Every card rule in `SKILL.md` still applies to each note this touches.

During review the user flags a badly made note by typing why into its `Feedback` field, which no card shows. That is the only way to give feedback: tags and leeches are not feedback. Each piece of feedback is about the note as it is now, so once a note is fixed its `Feedback` is cleared. Then an empty field means nothing is pending, and any new text is about the fixed version.

## Steps

1. **Find the notes.** Search `deck:"<subject>" Feedback:_*` with `include_fields: true` and `sync_before: true`, so edits made on the phone since the server's last write are in. With no deck named, search `Feedback:_*` alone and group the notes by top-level deck. Save every page. **Read every note's `Feedback` text now, before any write:** step 6 clears it, and it is kept nowhere else.
2. **Read the charter** of each deck the notes are in.
3. **Find each note's cause.** Name the rule in `SKILL.md` or the charter it breaks, and pick one cause:

   | cause | what's wrong | fix |
   |---|---|---|
   | `too-much` | more than one idea, or a back longer than one sentence | split: rewrite this note to the first idea, add new notes for the others |
   | `unclear` | the front allows more than one right answer, or leans on missing context | rewrite the front |
   | `wrong-fact` | the answer is wrong or out of date | check it against a source and show the source; if you can't, say so and leave the fact as it is. Never change a fact on your own judgment |
   | `shape` | the wrong kind of card for the content, such as a plain question for a two-part relationship, or near neighbors on separate cards that never name each other | rewrite it in the shape that fits, from "Vary the shape" in `SKILL.md`: a Cloze for a two-part relationship, a contrast card for near neighbors |
   | `not-worth` | not worth remembering, or a duplicate | retire it; no rewrite |
   | `other` | none of these | say what it is in one line |

   Then decide **where the fix belongs**: in the note alone, or in the charter as well. The charter is at fault when the note followed it and is still bad (the charter let in something that should be out of scope, or a convention produced the flaw), or when the charter is silent on something it should decide. Propose a charter change when two or more notes share a charter-level cause, or one note shows a clear gap. A charter change never replaces fixing the note: the note is still bad, so it is rewritten under the new charter too. When the gap is in `SKILL.md`'s own rules rather than the charter, say so, and don't put a general rule into one deck's charter; step 8 offers to send it to the plugin.
4. **Draft the fixes.**
   - **Charter**: follow "Changing a charter" in `charters.md`, steps 2 to 4: the smallest change, made with `charter.py edit`, linted, with what it does to the deck's other cards. Then **test it on the notes behind it**: redraft each one from the new charter text alone and check that the redraft fixes the user's complaint. If one doesn't, the change is wrong, or that note's cause is in the note alone.
   - **Notes**: write the new fields under the current charter, or the new one when it changes. Lint rewrites with `cards.py check` as drafts, ignoring the match to the note itself. Notes a split adds are new cards and go through `SKILL.md`'s steps 2 to 5.
5. **Show the report and wait for a yes**, whatever the deck's Adding mode says, since this changes cards the user already studies. For each note: its front, the user's text, the cause, and its fields before and after. Then the charter change, if any, as old and new text with its consequences. The user may accept some fixes and not others.
6. **Apply what was accepted**, each write with an `idempotency_key`:
   - the charter, with `anki_decks_update` and the full new text;
   - each fixed note: `anki_notes_update_fields` with the changed fields and `"Feedback": ""` in the same call, so the text is cleared only when the fix lands; for a `not-worth` note and a `wrong-fact` left as it is, clear only `Feedback`;
   - `anki_notes_add_tags` with `fb::<cause>` (kept for good, so causes can be counted later) and `rescued` on each rewritten note;
   - `anki_notes_retire` on the `not-worth` notes (it tags them `to-delete` and suspends their cards);
   - new notes from splits, with `anki_notes_create_and_queue`.

   A note the user turned down keeps its `Feedback`, so it comes up again next time.
7. **Report** in one line: how many notes were fixed, by cause, whether the charter changed, and what is still pending.
8. **Offer to send it to the plugin, with the drafts.** After a run that fixed at least one note, end the step 7 message with the drafts and one question: may they go to the plugin's issue tracker (`ledhed2222/claude-plugins` on GitHub), so the skill's own rules can improve? Draft one entry per cause, titled `anki-notes feedback: <cause>`: the rule involved and whether the gap is in `SKILL.md` or only in one deck's charter, then for each note the user's text and its fields before and after. Write every entry out in full, as plain text, in that same message: never ask first and show the text later, and a link's encoded body doesn't count as showing it. Say it will be public. Post only on a yes, and only what was shown; when the user said yes before seeing it, show it anyway in the message that posts or gives the links:
   - **With the GitHub CLI** (a shell with `gh` signed in): for each cause, look for an open issue with that title (`gh issue list -R ledhed2222/claude-plugins --state open --search 'in:title "anki-notes feedback: <cause>"'`). Add the entry to it as a comment (`gh issue comment`), or open the issue when there is none (`gh issue create`). Give the links.
   - **Otherwise** (claude.ai, or no `gh`): give one link per cause that opens a new issue already filled in, `https://github.com/ledhed2222/claude-plugins/issues/new?title=<title>&body=<body>`, both URL-encoded. Every link carries the body: never give a title-only link and ask the user to paste the text. Keep each body under about 6,000 characters so the link opens; split a longer one across two links.

Never delete notes yourself, and never write to `Feedback` outside step 6.
