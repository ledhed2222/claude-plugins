# anki-notes

When Claude teaches you something, this plugin turns it into Anki flashcards: one fact per card, in the right deck, in an order where every card only builds on cards that came before it.

## What it does

- **Makes cards while you learn.** Ask for them ("make a card for that"), or let a deck opt in to getting cards automatically whenever Claude explains something in its subject.
- **Keeps subjects apart.** Each top-level deck is one subject (AI Engineering, Spanish, ...) with a short **charter** that says what belongs in it.
- **Teaches in order.** A deck is split into numbered stages (`01 Basics`, `02 ...`), and a card is only placed after the cards it depends on.
- **Works anywhere Claude does.** The plugin connects to a hosted [anki-notes-mcp-server](https://github.com/ledhed2222/anki-notes-mcp-server) server, which syncs with AnkiWeb, so it works from Claude Code, claude.ai and your phone without Anki open.

## How it works

```
Claude Code ─┐
claude.ai  ──┴▶ anki-notes-mcp-server (always on) ──▶ AnkiWeb ──▶ your devices
```

Claude checks its drafts with the skill's scripts, then adds a batch in one call: the server resolves the deck and note type, skips duplicates, queues cards in order and syncs. If the server can't be reached, Claude says so, shows the drafted cards in the chat and saves nothing. Once it's back ("try again"), Claude checks those drafts against the deck and adds them.

## Setup

The plugin ships its server: `https://anki.gregweisbrod.com/mcp`, the owner's [anki-notes-mcp-server](https://github.com/ledhed2222/anki-notes-mcp-server). It's hardcoded for now, so the plugin is only useful as-is to the owner; anyone else needs to point it at their own server (see below).

### Claude Code

```
/plugin marketplace add ledhed2222/claude-plugins
/plugin install anki-notes@ledhed2222
```

Then run `/mcp` and sign in to the `anki` server.

### claude.ai (web, desktop chat, mobile)

1. Under **Customize → Plugins**, add the `ledhed2222/claude-plugins` marketplace and install `anki-notes`.
2. On the plugin's **Connectors** tab, add or connect `anki` and sign in.

Connectors are per account, so this works on web, desktop and mobile once it's done. If the skill runs without the connector, it says nothing was saved, tells you how to connect it, and shows the drafted cards in the chat.

### Your own server

Run your own anki-notes-mcp-server at a public HTTPS URL. In claude.ai, add it under **Customize → Connectors** as a custom connector. In Claude Code, `claude mcp add --transport http anki <url>`. Deck themes and note-type changes need `admin` in its `MCP_SCOPES` and its `ANKI_ALLOW_SCHEMA_CHANGES` setting (and `ANKI_ALLOW_FULL_SYNC` for field changes); without them the skill still adds cards and saves charters.

**0.8.0 drops the AnkiMCP add-on.** Earlier versions also worked with the local AnkiMCP add-on inside Anki Desktop. It can't be reached from claude.ai or a phone, and keeping two servers meant two copies of every workflow, so the skill now needs anki-notes-mcp-server. If you used the add-on, self-host anki-notes-mcp-server (it can sync with your existing AnkiWeb account), or stay on 0.7.0.

## Charters

A deck's charter is its description in Anki (click the deck, then the description below the deck name). It has five short sections:

| section | says |
|---|---|
| Scope | what the deck teaches, a few example topics, and what you already know |
| Out of scope | what looks related but doesn't get a card, and where it goes instead |
| Adding | **Automatic** (add cards without asking) or **Ask** (offer them first) |
| Stages | the numbered subdecks, in order, each with a line on what it covers |
| Conventions | rules for this subject only, like both card directions for a language, and the tag prefix |

**Setting up a deck:** say "set up an Anki deck for Spanish". Claude first asks the same seven questions every time, all at once: why you're learning it, how you plan to study it, what you already know, whether you need to understand it or produce it, whether cards are added automatically or offered first, how studying it makes you feel and how you'd like it to feel, and whether to start the deck with about 100 cards. Anything you already told it shows up as the first option. It checks the new deck doesn't overlap your others and drafts a charter from [`charter-template.md`](skills/anki-notes/charter-template.md). It also considers whether the subject needs a custom note type, reusing one you already have where it fits (for vocabulary, say, a note with the word, its sentence and a gloss that gives both a recognition and a production card). From your answer about how it should feel, it designs two or three looks for the deck (colors and fonts only: a reading serif for literary decks, sans and monospace for technical ones, with alphabets like Cyrillic covered, all checked for legibility in light and night mode). Then it shows you everything in one review, with no new questions: the charter, how it sorts three example topics, a sample note, and the looks. You pick a look, and approve or ask for changes. Once you approve, Claude creates the deck, its stages, its charter and its note types in one call, and adds the starter cards if you asked for them. If Claude teaches something that fits no deck, it suggests a new one rather than guessing.

**Changing a charter:** say what isn't working ("stop carding slang in Spanish"). Claude makes the smallest change that fixes it, tells you what it means for cards already in the deck, and shows you the old and new text before saving. It may also suggest a change when the same kind of card keeps getting rejected or failed.

If Anki can't be reached, Claude shows the approved charter in the chat and saves it once you say the server is back. [`charters.md`](skills/anki-notes/charters.md) and [`note-types.md`](skills/anki-notes/note-types.md) are the full guides Claude follows. Adding, removing or reordering a note type's fields, or moving notes to another type, makes Anki's next sync a full one, so Claude asks you to sync your other devices first.

## Using it

- **Ask for cards:** "make a card for that", "add this to anki".
- **Automatic decks:** cards are added as you go, and Claude reports them in one line.
- **Ask decks:** Claude ends with a one-line offer ("2 possible cards for Spanish: … — add them?") and adds them only if you say yes.
- **Anki unreachable:** Claude says it couldn't reach Anki, that nothing was saved, and shows the drafted cards. Say "try again" once it's back and it adds them.

**Feedback on a card:** every note type the plugin creates has a `Feedback` field that never shows on a card. When a card is badly made, edit the note during review (on desktop or phone) and type why in that field; search `Feedback:_*` in Anki's browser to see them all. Then say "incorporate my feedback" (or "…on Spanish"). Claude finds each note's cause and proposes fixes: a rewrite of the note, and a change to the deck's charter when the charter caused it, tested against the notes behind it. Nothing changes until you say yes. Each fixed note's `Feedback` is cleared, so new text is always about the current version, and its cause stays on it as an `fb::<cause>` tag. Afterwards it offers to send what it found to this repo's issues, so the skill's own rules improve too; it shows you the text first, since issues are public. [`feedback.md`](skills/anki-notes/feedback.md) is the full guide.

Claude never deletes cards. Cards that should go are tagged `to-delete` and suspended; search `tag:to-delete` in Anki's browser to review and delete them.

## Rebuilding a whole stage

For a big cleanup, Claude writes the stage as a plan file (every card's current text and what will change) for you to review, then applies the whole stage in one call to the server.

The same folder holds the other checks Claude runs instead of applying rules by eye: `cards.py check` (card lint, close matches in the deck and the deck's format mix, in one step), a charter linter and section editor, and a note-type leak check. None of them talks to Anki: Claude makes the calls and hands the scripts the replies, so they run anywhere Python does.

## Evals

`evals/` holds a [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals.md) suite against a mocked anki-notes-mcp-server: one case per mistake the skill must not make, each run with and without the plugin, so your real Anki is never touched. `SPEC.md` lists what its cases test and what counts as passing. From the root of this repo:

```
claude plugin eval . --trust-plugin
```

Add `--model <model>` to compare models, or `--case <name>` to run one case. The `themes` cases need extra tool grants; `evals/SPEC.md` has the command.

## Ideas

Not built yet.

- **Native pronunciation audio.** For language decks, attach a recording of each word or phrase as spoken by a native speaker. The charter decides whether a deck gets audio and which accent (for example `Audio: es-MX for every target-language word`). Anki plays a `[sound:…]` file stored in its media folder, and the server can store one, so the open questions are which speech service sounds native enough, and what it costs.
- **Validate the LLM graders.** Run each `llm` grader over cards that were already reviewed by hand, and check it agrees on both the good cards and the bad ones before trusting its scores.
- **Pick the model by eval.** Run the suite once per candidate model with `--model`, then pin the cheapest one that clears the bar in a card-writing subagent. claude.ai ignores plugin agents, so the skill still works there on its own.
- **Learn from real use.** Track, per batch of cards (their `src::` tag), how many get suspended, tagged `to-delete` or keep being failed, and feed the patterns back into the rules and charters.

## Troubleshooting

| what you see | why |
|---|---|
| Claude says it couldn't reach Anki | The server is down or `/mcp` isn't signed in. Fix it, then say "try again": the drafts are in the chat. |
| No Anki tools in claude.ai | Connect `anki` on the plugin's Connectors tab, or add your own anki-notes-mcp-server as a custom connector. |
| Claude says it can't change a note type | The server's schema tools are off. Set `ANKI_ALLOW_SCHEMA_CHANGES=true` (and `ANKI_ALLOW_FULL_SYNC=true` for field changes). |
| Claude gives steps to change a note type in Anki Desktop | That change forces a full sync, and this app can't show the server's approval prompt. Follow the steps. |
| Stages come up out of order in Anki | In the deck's options, set **Display Order → New card gather order** to **Deck**. |
