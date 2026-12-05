# Designing a note type

Read this only when a charter calls for a new note type or a change to one. Whether a subject needs one at all is decided in `charters.md`; a deck's look (its theme) is in `themes.md`.

## Design

- **One field per part** of the card: the word, its sentence, the gloss, a hint, the source. A part that's sometimes missing is an optional field the template hides when empty (`{{#Source}}…{{/Source}}`).
- **The answer is typed once.** Every view of it (bolded on one card, blanked on another) comes from the same field through the template.
- **The front never shows the answer.** Check each card's front against a sample note. A back built on `{{FrontSide}}` inherits whatever the front did, so the back of a card whose front hides the answer must render the fields fresh.
- **A production card gets a hint field** that makes exactly one answer right, such as a short gloss in the user's own language shown under the blank. This is `SKILL.md`'s one-right-answer rule built into the type.
- **Plain templates first.** Use CSS and Anki's field filters (`{{text:Field}}` strips pasted HTML) before JavaScript: Anki provides template JavaScript without support or warranty, so a script can break in a later update and must be tested on every client. If a script is unavoidable, keep it self-contained in one IIFE: a back that reuses `{{FrontSide}}` runs it a second time in the same page.
- **Every type has a `Source` field**, shown on the back only when filled (`{{#Source}}…{{/Source}}`): where the note's material comes from, such as a book and chapter, a paper or a docs page. `build_theme.py` adds it to a theme's types; add it to any other type you create. `render_note.py` errors if a new type's design or create arguments lack it.
- **The last field is `Feedback`, in no template.** It's where the user, while reviewing, types why a note is badly made; it never shows on a card, only in the note editor. `build_theme.py` adds it to a theme's types; add it to any other type you create. `render_note.py` errors if a template shows it, or if a new type's design or create arguments lack it.
- **`Source` and `Feedback` are not optional.** When the user's own design leaves them out, add them and say so in one line. Never offer a version without them: every note type the skill creates has both.
- **Name fields for good.** Templates refer to fields by exact name, accents included.

## Propose before building

Check the design first: write the templates (`{"Card 1": {"Front": ..., "Back": ...}}`) and a sample note to a JSON file and run `python3 -I <this skill dir>/scripts/render_note.py <spec.json>`, or for an existing type save its `anki_note_types_get` reply and run `render_note.py <note.json> --templates <reply.json>`. It renders every card, fails when a front shows its answer, a back reuses `{{FrontSide}}` under a scripted front that hides it, or a template shows `Feedback` (and, for a new design, when the note has no `Source` or `Feedback` field), and can't run JavaScript, so a scripted type still needs a preview in Anki. Show the user the type's name and fields, how many cards each note makes and what each asks, the templates, and one sample note as each of its cards' fronts and backs would show it. Build only on a yes.

## Build

- **If the user keeps note types in a repo or folder**, write the templates there and tell them how to apply them. Don't also create them in Anki: two copies drift.
- **Otherwise** create it in Anki: the fields in order, one card template per card, and the CSS.
  - First write the create arguments (`name`, `fields`, `templates`, `css`, `kind`) to a file and run `render_note.py --create <args.json>`; fix every error, since it fails unless `fields` include `Source` and `Feedback` and no template shows `Feedback`. Then call `anki_note_types_change_preview` with `operation: "create"`, `name`, `fields`, `templates` (`name`, `question_format`, `answer_format`) and `css`, then `anki_note_types_create` with the same values and the preview's `confirmation_token`, plus `kind: "cloze"` for a Cloze type. Preview and create one type at a time, never previews in parallel: each create invalidates every other outstanding token. The server refuses a Cloze type unless it has exactly one template whose front names one of its fields as literally `{{cloze:<Field>}}`: no filter chain such as `{{text:cloze:<Field>}}`, though Anki itself accepts one; a theme's `models.json` holds these values.
- Before adding many notes of a new type, have the user preview a few cards in Anki and review one on each device they study on, phone included.
- **Offer the design to the plugin.** Once a new type is created in Anki or written to the user's repo, read `plugin-issues.md` and end that message with a draft and its one question, so the next learner with the same need gets the type built in, as the vocabulary pair was. Skip it for anything one of this skill's `note_types/` folders already covers (a theme's Basic and Cloze, or an extra type such as the vocabulary pair), and for changes to an existing type. Title it `anki-notes note type: <what it is for>`, and give: the subject and the learner's level; why the existing types didn't fit; the fields; the cards and what each asks; the templates; and the sample note from the design check, not one of the user's own notes. Its template is `anki-notes-note-type.md`, and each design opens its own issue. Offer and post it as `plugin-issues.md` says.

## Change

A type the skill made before 0.11.0 has no `Source` field. When the user next changes it, or its deck's theme, offer to add one (before `Feedback`, so `Feedback` stays last) as a field change below.

A change to a note type changes every note of that type. Count them (`anki_note_types_list` gives each type's `note_count`), show the old and new templates or fields, and apply only on a yes.

Note-type changes need the server's schema tools, which older servers can turn off. If a tool below isn't listed, the change can't be made from here: say so in one line, and treat theming as optional.

- **Templates text, CSS and renames** sync normally. Call `anki_note_types_change_preview` with `operation: "update"`, the `note_type_id` and only what changes (`css` to restyle, `templates` for template text, `name` or `fields` to rename), then `anki_note_types_update` with exactly the same values and the preview's `confirmation_token`: the token covers what was sent, so a different set is refused. Anything left out stays as it is (send `css: ""` to clear the CSS), and a field rename also updates the templates that use it. The field and template counts must stay the same.
- **Adding, removing or reordering a field or template** forces a full sync. Preview it with `operation: "fields_update"` and `field_mappings` (every field in its new order; an existing one keeps its `source_ordinal`, a new one has none), or `"templates_update"` with `template_mappings`, then call `anki_note_type_fields_update` or `anki_templates_update` with the mappings and the token. The server asks the user to approve it itself.
  - **`MANUAL_CHANGE_REQUIRED`**: this app can't show the server's approval prompt. The error's `details` hold the field list and `steps` for making the change in Anki Desktop. Show them to the user as they are, numbered, and don't retry.
  - **`CONFIRMATION_DECLINED`**: the user said no. Don't retry, and say the note type is unchanged.

- **Moving notes to another type** is the user's job, in Anki's browser (Change Note Type), never this skill's. It also forces a full sync, so give the user this order, which loses no reviews: (1) sync every other device; (2) make the change in Anki Desktop; (3) sync there, choosing to upload; (4) on every other device, choose to download. Suggest moving notes in batches rather than one at a time.
