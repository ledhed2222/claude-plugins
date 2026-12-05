# anki-notes

The owner's own skill, not a wrapper around someone else's service: it turns what Claude teaches into staged Anki flashcards. It writes to Anki through an MCP server named `anki`. `.mcp.json` declares one with a fixed URL, the owner's anki-notes-mcp-server at `https://anki.gregweisbrod.com/mcp`, because claude.ai only shows a plugin's server on its Connectors tab when the URL is fixed (a `${user_config.*}` URL is dropped there). Users can point `anki` at their own anki-notes-mcp-server instead. The AnkiMCP add-on is no longer supported (dropped in 0.8.0, #51): see "The server".

- Never add `dependencies` to `plugin.json`: on claude.ai a plugin with them installs and lists its skill, but the Skill tool answers "Unknown skill" (tested on 0.6.1 by uploading builds with and without the field).
- `.mcp.json` pins the OAuth callback to port 33418 because the server matches redirect URIs exactly. Changing the port breaks every server that allow-lists `http://localhost:33418/callback`.
- No `privacyPolicyUrl` and no hooks or telemetry: the plugin collects nothing.

This file is for working on the plugin in this repo. `claude plugin validate` warns that it isn't loaded for people who install the plugin; that is intended, so leave it here rather than moving it into a skill.

## Compatibility

The plugin must install and work on both Claude Code and claude.ai (web, desktop chat and mobile). Every change keeps both working:

- Cards reach Anki wherever the `anki` tools are connected: in Claude Code through `/mcp`, and in claude.ai from the plugin's Connectors tab (the plugin's fixed-URL server is on its Connectors tab). Without the tools, the skill errors and shows the drafts in chat; there is no queue.
- Shipped scripts run on whatever `python3` the user's machine or the claude.ai sandbox has, with nothing installed: standard library only, and no language or library features newer than those interpreters ship. The root `mise.toml` pins the latest Python and Node for development and CI only, so passing tests there doesn't prove a script runs for users.
- `SKILL.md` and its guides must make sense on both surfaces.
- No hooks: they only run in Claude Code, and the plugin has none.

## Layout

- `skills/anki-notes/SKILL.md` -- the skill: the card rules and the steps, and nothing about the server's mechanics, since it loads in full every time the skill triggers. Its card rules came from the owner reviewing real cards; keep them general. Rules for one subject belong in that deck's charter (its description in Anki), never here.
- `skills/anki-notes/tools.md` -- the server's tools, error codes, idempotency keys and media sync, read once per session before the first Anki call; `stage-rebuild.md` -- whole-stage rebuilds through `anki_stage_apply`; `feedback.md` -- working through the user's feedback on cards.
- `skills/anki-notes/charter-template.md` -- the skeleton for a new deck's charter.
- `skills/anki-notes/charters.md` -- how to write and change a deck's charter; `note-types.md` -- how to design a note type; `themes.md` -- a deck's look (`build_theme.py`'s theme specs); `media.md` -- when and how a card gets a diagram, photo or sound. The skill reads each only when it needs to.
- `skills/anki-notes/scripts/` -- deterministic checks and plans the skill runs instead of following instructions by hand: `cards.py` (the one check the add steps run: `lint_cards.py`'s card checks, `find_dupes.py`'s close matches and `format_mix.py`'s format share, then the `anki_notes_create_and_queue` call), `charter.py` (charter lint and one-section edits), `render_note.py` (note-type leak check), `build_theme.py` (deck themes). None reaches Anki: Claude makes every call through the connected server and saves the replies to a file (several to a file, or on stdin), `replies.py` reads them, and the planning scripts print the calls to make. So they run anywhere Python does. Standard library only (see Compatibility and Async): Team or Enterprise orgs can turn off the claude.ai sandbox's network, so a PyPI dependency would stop the linters there. Third-party libraries are fine in repo tooling that never ships to users.
- This plugin's tasks are in its own `mise.toml` (`mise tasks` in this folder lists them); run them from here, or from the root with `mise -C plugins/anki-notes run <task>`. `eval`, `record` and `diff` run from the repo root whichever folder you're in, so give result paths from the root. The file ships with the plugin and does nothing for users.
- Script tests: `mise run test` (it runs `python3 -m unittest` in `scripts/`; not `-I`, which hides the modules). They read saved replies in `scripts/testdata/`, never a real Anki; see "The server". The `EvalCaseTests` classes cover what the eval cases no-giveaway, closed-list, charter-change-minimal and nt-no-leak check, and `test_eval_fixtures.py` runs the scripts on those cases' own fixtures (mock charters), so a fixture change that a script can't read fails here. `claude plugin eval` has no script grader, so the cases themselves keep their LLM judges. CI runs the tests.
- `skills/anki-notes/note_types/` -- every note type a theme builds, one folder each (see "Note types"), and `card.css`, every theme's card rules for all of them. The build puts only the theme's values (colors, fonts, layout) in custom properties ahead of `card.css` and the night-mode values after it. `scripts/pages/` styles the preview and compare pages the build writes. `preview.html` shows every card of every type the theme builds, from the theme's sample on Basic and each type's `sample.json` otherwise, each side in its own frame so a template's script runs as in Anki. Keep CSS, template HTML and scripts in these files, not in Python strings, so `mise run lint` checks them.
- `scripts/files.py` -- the scripts' file reads and writes (`read_text`, `read_json`, `write_text`), off the event loop. Use it rather than another `open` wrapper.
- `mise run test-js` runs every `note_types/*/test_*.mjs` in jsdom (this folder's `package.json` is development only); jsdom is not WKWebView, so check any change to a script or its templates in AnkiMobile before moving notes onto it. `mise run lint` (CI runs it) applies the owner's `@ledhed2222/*` presets: ESLint and a Prettier check on the scripts and their tests, then `dev/lint_generated.py`, which builds `dev/theme.json` (a theme with every extra type) and runs HTMLHint on every generated template, plus `preview.html` and a `--compare` page through `dev/lint_pages.mjs` (the preset minus inline styles and the double-space rule, which a card side's stylesheet inside `srcdoc` breaks), and Stylelint on the generated CSS, with the layout rules off since `build_theme.py` writes compact CSS on purpose. `mise run format` rewrites the hand-written JS and CSS only: never run a formatter over templates, which hold Anki's mustache tags.
- `evals/` -- the eval suite, against a mocked anki-notes-mcp-server. See "Evals".

## Note types

Each folder under `skills/anki-notes/note_types/` is one note type, or a family of them (the vocabulary pair), and adding or removing a type is adding or removing a folder. `build_theme.py`, `lint_cards.py` and `charter.py` find the types only by reading the folders.

- `type.json` -- the manifest: `when` (one line on when it fits), `types` (each type name's own `fields`, its `required` fields, `cloze` for a cloze type, and `cards`: card name -> side file prefix), and `promotion` for a pair whose notes move up by a note type change. `"always": true` marks Basic and Cloze, built for every theme; the rest are extra types, built when the theme's `extra_types` names them. The build appends `Source` and `Feedback`, the only fields every type has.
- `<prefix>.front.html`, `<prefix>.back.html` -- the card sides. A side loads its folder's script with `<script src="x.js"></script>`, which the build replaces with the script inline.
- `sample.json` -- one note per type, for the contract tests.
- `guide.md` (extra types only) -- when to propose it, how to fill it, what the charter says. The skill reads it only when the type's `when` fits.
- Optional: a script and its `test_*.mjs` (its constraints go in its header comment), and `lint.py`, the type's own card checks.

`test_note_types.py` checks every folder with no new test code: it builds, every type ends with `Source` and `Feedback`, its sample renders with no answer on a front and passes the lint, a promotion pair shares its first card, the evals' mock fixtures for it match the build, and `charters.md` lists every extra type. `check_cases.py` fails CI unless each extra type has cases tagged `type:<id>` in each of the roles `role:propose` (deck setup proposes it when it fits), `role:skip` (left out when it doesn't), `role:fill` (a note added with the right fields) and `role:build` (the theme build creates it in one go); `mise run eval --tag type:<id>` runs one type's cases.

### Adding a note type

Usually from a user's design sent to the issue tracker (#79).

1. Make `note_types/<id>/`: `type.json`, the sides, `sample.json`, `guide.md`, and any script with its tests.
2. Add its index line to `charters.md` ("Choosing note types", step 2): ``- `<id>`: <when>. Read `note_types/<id>/guide.md` ``.
3. A check particular to the type (like the vocabulary pair's word-in-sentence check) goes in the folder's `lint.py`, as `check(fields)` returning `(severity, message)` findings; `lint_cards.py` runs it once the note's required fields are filled. Standard library only: it ships.
4. Write its four eval cases, one per role, tagged `type:<id>`, and add mock fixtures for its types if a case needs them.
5. Add it to `dev/theme.json`'s `extra_types`, so `mise run lint` checks its templates.
6. `mise run ci` says what's missing. Check a scripted type in AnkiMobile before shipping it.

## The server

The skill supports one MCP server, anki-notes-mcp-server (https://github.com/ledhed2222/anki-notes-mcp-server), with tools like `anki_decks_list` and `anki_notes_create_and_queue`. The AnkiMCP add-on was dropped in 0.8.0 (#51): only a remote server reaches claude.ai and phones, and the server is where the workflow mechanics belong (adding, duplicate skipping, queueing and syncing happen in one `anki_notes_create_and_queue` call), so a second server would mean a second, client-side copy of each. Don't reintroduce local support.

- **Fixtures** are `scripts/testdata/<op>.json`, each the reply of the tool `testdata/operations.json` names, for one small collection. Most were recorded from a live server; `_about` there says which weren't.
- **Calls are checked against the real schemas.** Tests pass every planned call to `fixtures.check_call`, which checks it against the server's saved `tools/list` (`evals/mocks/anki/_tools.json`): the tool exists, required arguments are there, and none is unknown or mistyped.
- **`test_fixtures.py` enforces the rest**: every fixture is listed, every listed tool exists, every `anki_*` tool named in `SKILL.md` or a guide exists, and every tool a script calls exists.
- **Server-side over client-side.** When a workflow step is mechanical (no judgment about the cards), prefer a server tool over a script that prints calls for Claude to relay. Lint and close-match checks stay in the plugin: they enforce the skill's own rules and never need Anki.

When the server's tools change, save its `tools/list` again (start it from its repo; it lists every tool, schema tools included), record any reply whose shape changed into `testdata/`, and run the tests.

## Async

This project strives to be very async: every script here, shipped or eval tooling, runs on `asyncio` with standard-library tools only, and any I/O that doesn't depend on other I/O runs at the same time.

- Entry points are `async def main()` run by `asyncio.run`.
- File reads and writes go through `asyncio.to_thread`; subprocesses through `asyncio.create_subprocess_exec`.
- Independent work runs together with `asyncio.gather`, which keeps results in input order: reads of several saved replies (`replies.read`) or of drafts and pages (`cards.py`), one thread per eval case (`check_cases.py`, `gen_spec.py`), git calls (`record_run.py`).
- The planning scripts print Anki calls in the order Claude must make them, one at a time: they all change one collection, and card order depends on that order.
- Keep pure logic (lint rules, diffing, rendering) synchronous and testable on its own; make only the I/O around it async.

## Where cards go

- Wherever the `anki` tools are connected: written to Anki, then synced.
- Anywhere else, or when the server can't be reached: the skill says so in one line and shows the drafts in chat. When the user says Anki is back, it runs every step on those drafts. Nothing is queued anywhere.
- The skill never deletes notes: it retires them (`anki_notes_retire`: tagged `to-delete`, cards suspended) for the user.

## Evals

- One case per directory under `evals/`. A tool is visible to a case only if it has a mock, and a case's mocks override the suite's file by file. The first ones each reproduce a mistake the owner flagged in a real card review; the rest test the formulation checks, `charters.md`, `note-types.md` and `themes.md`. `evals/SPEC.md` says what each case tests and the pass bar.
- **The harness must start at the repo root**, which `mise run eval` does for you (`claude plugin eval . --trust-plugin -j 8 --judge-model opus`; extra args pass through, e.g. `mise run eval --case <name>`). Results land in `<repo root>/evals/results/<time>/`, because the harness writes under its working directory, not the plugin's. Each case loads only this plugin (`plugins: ["../.."]`); its `anki` server is replaced by the suite's mocks.
- `evals/mocks/anki/` replaces the Anki server for every case. Its `_tools.json` is the real server's `tools/list` for the mocked tools; save it again when those tools change. A case overrides one mock with its own `mocks/anki/<tool>.md`.
- `evals/check_cases.py` checks the rules below that a script can (CI runs it): each case's description, `plugins`, that its allowed Anki tools are the plugin server's, and `Read` (for cases tagged charter, note-type, questionnaire or media); that every allowed Anki tool has a mock, so no call reaches a real Anki; the pairing of trace judges with call graders; and that every JSON mock reply has the keys `_shapes.json` lists for its tool. `_shapes.json` names its source; update it when the server's replies change.
- Mock replies must look like real ones. A reply that disagrees with the request (say, "1 created" for a batch of 6) makes Claude stop to investigate, and the run fails for reasons that have nothing to do with the skill.
- An `llm` grader with `focus: trace` sees only the first and last 12 messages, and long ones are cut in the middle, so it can miss the cards it is meant to judge. A judge of the cards uses `focus: mock_calls`, which sees every call to a mocked tool in full. Keep `focus: trace` for a rule that also needs the reply, and pair it with a `regex` grader on `target: mock_calls`.
- Cases where the skill reads `charters.md`, `note-types.md`, `themes.md`, `media.md` or another file next to `SKILL.md` must list `Read` in `allowed_tools`, or the read is blocked and Claude works without the guide.
- To simulate the server being unreachable, override every shared mock with a connection error (see `evals/remote-unreachable/mocks/anki/`). Leaving the Anki tools out of `allowed_tools` doesn't work: the suite's mocks still serve them.
- `AskUserQuestion` isn't available in headless runs even when allowed, so grade questionnaires from the reply.
- `anki_note_types_get.md` answers per note type from `mocks/anki/fixtures/note_types/`; add a fixture when a case needs another type. The lookup rejects a file name with spaces or accents, so mock note types get plain names (`Reconocimiento`, not `Español Reconocimiento`).
- When a reply must depend on a name with a space (a deck like `AI Engineering`), use a `type: agent` mock with the verbatim reply for each name and the real error for anything else; see `charter-change-minimal/mocks/anki/anki_decks_get.md`. A fixed mock answers every name the same, so a check for an unknown deck gets a charter back.
- LLM judges run on opus. The harness asks for a one-word PASS or FAIL, with a "strict, terse" system prompt, and counts a reply as PASS only if it says PASS and never says FAIL. The default haiku judge flips on long rubrics. A sonnet judge failed runs 3/3 inside the harness that sonnet and opus pass 3/3 given the identical prompt directly (q-why-work, nt-reuse, 2026-12-02); opus judged them correctly in the harness. Runs recorded before 0.10.5 used haiku judges, and the two full runs of 2026-12-02T17 used sonnet.
- Grader regexes are JavaScript: no inline `(?i)`. `tool_used` has no flags field, so spell out both cases (`[nN]ame`).
- **Record every run you mean to keep**: `mise run record evals/results/<time>/aggregate-result.json --note "<why it ran>"`, then commit `evals/history.jsonl` with the change it measured. It prints the overall score and every case that moved since that case's last recorded score; `mise run diff <result.json>` shows the same without recording. `mise run history` lists each current case's scores newest first (`--all` adds removed cases), and `mise run history <case>` shows one case's description and runs; both mark where a case's version changed. The root `evals/results/` is gitignored, so the history file is the only record that lasts. Each recorded run also stores a version (a hash) of every case it ran, from the case's files and the shared mocks. `mise run eval` saves them to `case_versions.json` in the run's results folder before the harness starts, and `record` reads that file, so editing a case between a run and its record is fine. A run started without `mise run eval` has no such file; `record` then hashes the cases as they are and warns. A case whose version changed since its last run is listed as changed and left out of the comparison; there is no version to bump by hand. Runs before 0.8.0 have no versions, so the first run after the suites merged is every case's baseline. Skip throwaway debugging runs. A case runs 3 times, so a move of one run (0.33 or less) is often noise: re-run the case before acting on it.
- A full run is 90 cases at 3 runs each, with and without the plugin; the last measured full run (before the suites merged) was 288 sessions without the `themes` cases, about 25 minutes with `-j 8` and about $60, and the `themes` cases add 108 sessions and roughly $30; run one case with `--case <name>` while iterating, with `--runs 1 --ablation none` for a quick check.
- Most `themes` cases run `build_theme.py`, so they need `--allow-tools Write Bash` (`mise run eval --tag themes --allow-tools Write Bash`). The eval sandbox usually can't run npm, so font cases grade the family names Claude chooses (the strings in its `fetch_font.py --info` calls and theme.json), never whether a font downloaded; a theme falls back to the system font there.

### Adding or changing a case

1. Write `evals/<case>/prompt.md` (with a one-sentence `description`) and its `graders/`.
2. Run it: `mise run eval --case <case>`.
3. Regenerate the spec, `mise run spec`, and commit it with the case. CI fails when `SPEC.md` doesn't match the cases.
