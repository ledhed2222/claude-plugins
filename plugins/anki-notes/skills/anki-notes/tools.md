# Anki tools

Read this once per session, before the first Anki call. Cards reach Anki through the plugin's `anki` MCP server, a hosted anki-notes-mcp-server. It syncs with AnkiWeb itself, so Anki needn't be open anywhere.

| Operation | Tool |
|---|---|
| List decks | `anki_decks_list` (page while `has_more`: the next `offset` is this one plus the reply's `limit`, which can be smaller than the one you sent) |
| Read a charter | `anki_decks_get(name)`: its `description`, and its `id` for saving (`name` is the full deck path, matched without regard to case) |
| Save a charter | `anki_decks_update(deck_id, description)`: it also turns on Anki's "Interpret as Markdown" for the deck |
| Set up a new deck | `anki_decks_setup(name, charter, stages, note_types, media)`: see `charters.md` step 8 |
| Create a deck | `anki_decks_create(name)` |
| Deck summary | `anki_notes_summary(deck)`: one row per note (`id`, `note_type`, `first_field`, `type`, `media`), for `cards.py check`; the whole deck in one reply unless `has_more` (then the next `offset` is this one plus the reply's `limit`) |
| Search notes | `anki_notes_search(query, limit, offset)`: each item has the first field, note type and tags; add `include_fields: true` for every field |
| Read notes in full | `anki_notes_search(query: "nid:<id>,<id>,...", include_fields: true)`, one call per page; `anki_notes_get(note_id)` for one note |
| Add cards | `anki_notes_create_and_queue(notes)`: the call `cards.py check` prints |
| Change a note's fields | `anki_notes_update_fields(note_id, fields)` |
| Tag notes | `anki_notes_add_tags(note_ids, tags: ["a", "b"])` |
| Retire notes | `anki_notes_retire(note_ids)`: tags them `to-delete` and suspends their cards, for the user to delete |
| Rebuild a stage | `anki_stage_apply(deck, items, tags)`: see `stage-rebuild.md` |
| List note types | `anki_note_types_list` |
| Read a note type | `anki_note_types_get(note_type_id)`: fields, templates and CSS |
| Store a media file | `anki_media_store(filename, url)`; for a Commons photo, `(filename, commons_file: "File:<Name>")`; for an SVG you drew, `(filename, content_text)` with its text as written; otherwise `(filename, content_base64)` |
| Sync | `anki_sync()`, only when a write's receipt says `remote_synced: false` (the server syncs each write itself) |

Note-type changes are in `note-types.md`.

- **Sync before the first read.** The server syncs with AnkiWeb on every write but not on reads, so its copy can miss changes made on another device since its last write (a deck deleted in Anki Desktop still shows up). Pass `sync_before: true` on the first read of a session, normally "List decks".
- **Saving replies for the scripts.** The scripts never reach Anki: you make each call and save its reply's JSON to a scratch file. Several replies can go in one file, one after another (every page of a search, say), or on stdin as `-`.
- **Adding cards.** `anki_notes_create_and_queue` takes up to 50 notes of `{"deck": "<Subject>::<Stage>", "note_type", "fields", "tags", "first"}` by name. It creates them in one atomic batch that skips duplicates, moves the cards of `first` notes ahead of every new card already queued, and syncs. Its `result.notes` is in request order: `created` (with `note_id`) or `duplicate` (with `duplicate_of`, the note it repeats). Any other problem fails the whole call, with an error naming `notes[i]`, and nothing is written:
  - a deck that doesn't exist (`NOT_FOUND`, `notes[i]: deck`): if it is a stage the charter lists or the user just approved, send the same call again with `create_subdecks: true`, which creates a missing stage one level below an existing subject deck and lists it in `result.decks_created`. Never add `create_subdecks` otherwise: a misspelled stage would become a stray deck. A missing subject deck is a new subject: propose its charter first;
  - fields that don't match the note type: a note's `fields` must name every field of its type and no others (stock `Basic` is `Front`, `Back`; stock `Cloze` is `Text`, `Back Extra`). For any other type, read its fields with `anki_note_types_get`, fix the drafts and check again.
- **Ids, not names, for other writes.** A charter read by name gives that deck's `id`; other deck ids come from `anki_decks_list`, and note type ids from `anki_note_types_list`.
- **Every other write takes an `idempotency_key`.** `anki_notes_create_and_queue`, `anki_stage_apply` and `anki_decks_setup` derive one from the request when none is sent, so re-sending the same call after a failure applies it at most once. Give one to any other write you make by hand; `anki_notes_retire` without one gets a random key, so a resend retires again (harmless). A key whose first try failed with `INTERNAL_ERROR` stays failed: re-sending it returns `"state": "outcome_unknown"` and does nothing. Then check whether the write landed (search for the note, or `anki_media_get` the file), and if it didn't, send it again with `-retry1` appended to the key. An add sent without a key has a derived one, so retry it with the same notes and an explicit key of your own, such as `cards-<topic>-retry1`.
- **`RESPONSE_TOO_LARGE`** means one page didn't fit the server's response limit: ask again with half the `limit`. The server already trims a page that would be too big to fewer items (the reply's `limit` says how many), so this only happens when a single note is too large.
- **Errors carry a `code`.** `MANUAL_CHANGE_REQUIRED` and `CONFIRMATION_DECLINED` are in `note-types.md`. On `AUTHENTICATION_FAILED`, `MEDIA_SYNC_FAILED`, `NETWORK_ERROR` or `SYNC_*`, stop and tell the user: the server needs fixing, not the cards. On `FULL_SYNC_REQUIRED`, stop too, and don't re-add anything: the write was saved on the server but not synced, because another device changed a note type's structure, and AnkiWeb and the server now each hold changes the other lacks. Tell the user the cards are on the server but not on AnkiWeb yet, and that resolving it means a full sync in one direction, which loses the other side's changes. That choice is theirs; never pick a direction.
- **Media waits for a media sync.** While the server syncs media with AnkiWeb (all of it, the first time it starts), the `anki_media_*` tools return `MEDIA_SYNC_IN_PROGRESS` (a write may first wait a few seconds); deck, note and card tools work as usual. Don't retry the media call and don't stop the rest: say in one line that the server is still syncing media (the number before `↓` in `details.media_sync.added` is how many files it has so far), and store the file when the user says it's done (or when `anki_status` no longer reports a media sync in progress), with the same `idempotency_key`.
- **Media by `url` or `commons_file`**: the server downloads the file itself, only from the hosts its tool description lists, and on jsdelivr only from a URL that names an exact version. On `MEDIA_LICENSE_NOT_ALLOWED` (a Commons file without a free licence), `MEDIA_URL_HOST_NOT_ALLOWED`, `MEDIA_URL_NOT_PINNED`, `MEDIA_URL_NOT_FOUND`, `MEDIA_TYPE_NOT_ALLOWED`, `MEDIA_TOO_LARGE` or `MEDIA_DOWNLOAD_FAILED`, say which file and why in one line; don't paste a photo or font as base64 instead.
- **Resending after an interruption** is safe: the derived key applies the same notes at most once, and a card the deck already holds comes back as a duplicate. When a duplicate's `duplicate_of` is a note the interrupted run added, report the card as added, not as a repeat.
