# Cards from a source

Read this when cards come from a document the user gives: an article, a paper, a chapter, or a passage they paste or quote ("make cards from this", "flashcard this chapter"). It replaces `SKILL.md` step 1 and fills in steps 2 and 5. Every other step and rule there still holds. When the user hands you the cards themselves along with the passage, skip "List the points" and start at "Draft".

## Get the source

- **Pasted text or an attachment:** use it as given.
- **A URL:** fetch it. If it can't be fetched (a paywall, a login, no fetch tool here), ask the user to paste the text. Never draft from what you remember of a document.
- **A local file** (Claude Code): read it. For a long PDF, read the pages or chapter the user named.

As you read, note where it lives for the `Source` field: the URL and title, a paper's section or page, a book's author and chapter.

## Read it whole

Draft from the whole source in one context. Don't split it into pieces handled by separate subagents or passes: each piece loses the rest, which gives duplicate cards across pieces and sometimes wrong ones. If it's too long to hold at once (a whole book, a long PDF), first make a contents pass: its sections, each with a one-line gist. Then work through it one section at a time, in order, keeping one drafts file for the whole source so that `cards.py check` matches each new draft against all the earlier ones. Before each section, list the fronts already written as covered.

## Steps

1. **List the points.** Write down each point the source makes that could earn a card, as a one-point sentence, with the passage it comes from. Apply "Is it worth a card at all?" and the charter's Selection now, before drafting. Restating one point from several places (an introduction, the body and a summary) is still one point.
   - In an **Ask** deck, show the list, each point with its section or page, and stop there: ask which ones to card.
   - In an **Automatic** deck, go on.
2. **Draft** one card per point, as `SKILL.md` steps 2 to 4 say, from the source's words only. A detail the source doesn't state stays off the card, even when you know it to be true. When the user explicitly asks for a card the source doesn't support ("also add one on who wrote it"), make it as an ordinary card from what you know: no `"passage"`, no `Source`, and no support check. Say in your reply that it isn't from the source. A prerequisite the source assumes but doesn't teach gets its own card only through the normal path, from what you teach, never from this source.
   - Give each draft a `"passage"` key holding, verbatim, the sentences it came from.
   - Fill the `Source` field with where to find the fact again. Give as much of the location as you know: for a web page or article, its linked title (`<a href="<url>">Title</a>`); for a paper, its title and section or page, linked to its arXiv or DOI page when you have it; for a book, its title, author and chapter or page. Leave it empty when the source has no public location (a local file, a private or internal doc, a passage pasted with no origin): a card never names a project, client or file path. A note type without a `Source` field (stock `Basic` and `Cloze`, or one made before the field existed) gets the location as the last line of the back instead, in `Back Extra` for a Cloze: `<small>Source: ...</small>`. Don't add the field to an existing note type just for this: it's a schema change, which `note-types.md` covers.
3. **Check against the passage** (`SKILL.md` step 5). On every surface, Claude Code and claude.ai alike, the reader is a subagent you start with a fresh context, given only the card and its passage. Checking it yourself doesn't count: you'd judge with the reasoning that wrote the card. Ask the reader whether the passage states the card's answer, its direction and sign included (rises or falls, upstream or downstream, more or less). A card the passage doesn't support is dropped, or held and shown to the user with the reason. Never reword a card until the passage fits it. If no subagent can be started, add none of these cards and say the check couldn't run. Add the cards that pass and hold only the ones that fail; held cards aren't added, even in an Automatic deck. Run `check` again on the cards that are left.
4. **Show before adding**, in an Ask deck: number the cards and show each one beside its passage, then ask which to add, which to redo and which to drop. Redo a card the user marks from its passage, and show it again. In an Automatic deck, go straight to `SKILL.md` step 6, then report as step 7 says.
