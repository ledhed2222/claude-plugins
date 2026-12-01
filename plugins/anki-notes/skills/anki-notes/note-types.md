# Designing a note type

Read this only when a charter calls for a new note type or a change to one. Whether a subject needs one at all is decided in `charters.md`.

## Design

- **One field per part** of the card: the word, its sentence, the gloss, a hint, the source. A part that's sometimes missing is an optional field the template hides when empty (`{{#Source}}…{{/Source}}`).
- **The answer is typed once.** Every view of it (bolded on one card, blanked on another) comes from the same field through the template.
- **The front never shows the answer.** Check each card's front against a sample note. A back built on `{{FrontSide}}` inherits whatever the front did, so the back of a card whose front hides the answer must render the fields fresh.
- **A production card gets a hint field** that makes exactly one answer right, such as a short gloss in the user's own language shown under the blank. This is `SKILL.md`'s one-right-answer rule built into the type.
- **Plain templates first.** Use CSS and Anki's field filters (`{{text:Field}}` strips pasted HTML) before JavaScript. If a script is unavoidable, keep it self-contained in one IIFE: a back that reuses `{{FrontSide}}` runs it a second time in the same page.
- **The last field is `Feedback`, in no template.** It's where the user, while reviewing, types why a note is badly made; it never shows on a card, only in the note editor. `build_theme.py` adds it to a theme's types; add it to any other type you create. `render_note.py` errors if a template shows it, or if a new type's design or create arguments lack it.
- **Name fields for good.** Templates refer to fields by exact name, accents included.
- Close void tags in templates: `<br />`, `<hr />`.

## Themes

A theme gives a deck its own look, built from how the user says studying it feels and how they'd like it to feel. The point is enjoyment, which keeps people reviewing; never claim it improves recall. If someone says a subject makes them anxious, design for how they want to feel, not for the anxiety.

A theme is a spec, `theme.json`, and `scripts/build_theme.py` (its docstring has the format) turns it into the stylesheet, two note types and a preview. Never hand-write theme CSS:

- **Note types:** `<Deck> · Basic` and `<Deck> · Cloze`, with the stock fields (Front and Back, Text and Extra). The skill fills them as before, and moving the deck's existing notes onto them (Change Note Type, in the browser, by the user) keeps every review. This is the one case where a note type that only changes looks is worth it.
- **What it varies:** the background, text, accent and rule colors, in light and night mode, up to two fonts, and the layout: text size, line spacing, alignment and line length (`layout`). The structure (label, question, rule, answer) stays fixed.
- **Layout** is optional: without it a theme gets the default (20px, left-aligned, 1.6 line spacing, 38em lines). Decide per draft whether to set it, and don't set it on every theme by habit: leave it out when the default suits the cards, and set it when the cards' shape or the mood calls for something else, so the drafts show a mix. When you set it, follow the cards' shape as much as the mood. Short cards (a word, a symbol, a single fact) read well larger and centered, with a narrow measure: `size` 24 to 28, `align: "center"`, `width` 24. Cards with sentences or paragraphs stay left-aligned at 18 to 22 with `width` 34 to 40; a calm or unhurried mood gets more line spacing (`leading` 1.7 to 1.8), a dense technical deck less (1.45 to 1.5). Use `justify` only for long prose and a wide measure: on a phone, justified short lines open wide gaps between words. The script refuses values outside readable ranges.
- **Legibility is enforced:** the script refuses any text or accent color below 4.5:1 contrast against its background in either mode. Pick new colors; don't argue with the check.
- **Alphabets:** set `subsets` to every script the deck's cards use (`latin` covers Spanish, French and German; add `cyrillic` for Russian or Ukrainian, `greek`, `vietnamese`, and the `-ext` subsets for rarer accented letters). Each is a separate small file that a device only loads when a card uses it. Languages these subsets don't cover (Chinese, Japanese, Korean, Arabic, Hebrew, Indic scripts) keep the system font: set both fonts to null.
- **Fonts** are any Google Fonts family, all openly licensed. `build_theme.py` fetches them itself from npm with `fetch_font.py` (npm is reachable from the claude.ai sandbox when Google's font servers aren't); never download fonts another way. Before proposing a family, run `fetch_font.py --info "<Family>"`: it prints the category, alphabets, weights and styles, and the build fails if a font lacks one of the deck's alphabets (Fraunces and Atkinson Hyperlegible have no Cyrillic, for example). The body font gets real bold (`weights: [400, 700]`) since cards bold key terms; set `italic: true` when cards quote or use italics. The build writes each file as `_<family>-<subset>-<weight>[-italic].woff2` (the leading `_` keeps Anki's Check Media from deleting it) and lists them in `media.json`; when saving, store each entry with `anki_media_store` as it is: each names the file's pinned jsdelivr `url`, and the server downloads it. A new server refuses media with `MEDIA_SYNC_IN_PROGRESS` until its first media download finishes: save everything else (the note types work without the files and show the system font), and store the fonts once the user says the download is done (`tools.md` has the details). Everything syncs to every device, so two families at most.

### Choosing fonts

Pick from what the deck's cards are made of, then let the mood choose within that:

- **The body font is what the user reads hundreds of times a day.** Choose a face made for reading at text size, in the category that fits the material. Display faces, such as Fraunces at its expressive settings, go only on the deck label.
- **Literary material** (vocabulary in example sentences, quotations, history, philosophy): a text serif, with italics. For example Literata, Source Serif 4, Lora, EB Garamond, PT Serif.
- **Technical material** (engineering, code, data): a clean sans for the body and a monospace for the label and highlighted terms. For example IBM Plex Sans with IBM Plex Mono, or Inter with JetBrains Mono.
- **Formulas and symbols** (math, chemistry): a serif with clear numerals and distinct `l`, `1` and `I`, like Source Serif 4 or Literata.
- **Mood within the category:** warm and unhurried leans to Lora or a soft serif label; calm and quiet to Literata or Source Serif 4 with a muted accent; playful to a rounded sans like Nunito on the label; precise to Plex. If the mood answer was skipped, the material alone decides.

These are starting points, not a list to stay inside. Every family above was checked with `--info`; check anything else the same way.

- **Built in:** dots on the deck label for the stage (`●` in stage 01, `●●●●` in stage 04), and a small "rescued" badge on the back of a card tagged `rescued`.
- **Language decks:** suggest Anki's built-in speech, `{{tts es_ES:Field}}` in the template, which reads a field aloud with the device's own voices. It belongs in a note type with a dedicated sentence field, not in the Basic copy.

### Picking and changing a theme

To pick one: draft two or three `theme.json` files, each a different font pairing as well as a different palette, some with a `layout` and some on the default (one quieter, one bolder; for a literary deck, say, Literata, Lora with a Nunito label, and Source Serif 4). Build each with the deck's sample note as its `sample` (without one, the preview shows a generic English card) and show the previews on it in the deck's own language (in Claude Code, put the builds side by side in one folder, named by their fonts and feel, run `build_theme.py --compare <folder>/compare.html <out dir>...` and open only `compare.html`: it shows every option in one browser tab, each with its fetched fonts; elsewhere, or when a build fails (npm unreachable, say), draw the sample cards inline, so the user still sees each option on the sample note). Ask which they want with the app's question tool, naming each option by its fonts and feel ("Literata, warm paper"). If the user likes one palette but another's fonts, combine them and rebuild. For a new deck, `charters.md` step 8's `anki_decks_setup` call saves the theme: it takes `media.json` and `models.json` entries as they are. For an existing deck, first store every font file the build fetched, or the cards fall back to the system font (the preview loads them from its own folder, Anki only from its media): call `anki_media_store` with each entry of `media.json` as it is. Then create each note type in the build's `models.json`, as in "Build" below. If the deck uses note types the user keeps in a repo, the theme goes into that repo's stylesheet instead, and the user applies it.

To change a theme, including its size, spacing or alignment, edit its `theme.json` (its mood and colors are in the comment at the top of the CSS), rebuild, store its font files as on save if the fonts, weights or alphabets changed, and apply the new CSS to both note types, as in "Change" below.

## Propose before building

Check the design first: write the templates (`{"Card 1": {"Front": ..., "Back": ...}}`) and a sample note to a JSON file and run `python3 -I <this skill dir>/scripts/render_note.py <spec.json>`, or for an existing type save its `anki_note_types_get` reply and run `render_note.py <note.json> --templates <reply.json>`. It renders every card, fails when a front shows its answer, a back reuses `{{FrontSide}}` under a scripted front that hides it, or a template shows `Feedback` (and, for a new design, when the note has no `Feedback` field), and can't run JavaScript, so a scripted type still needs a preview in Anki. Show the user the type's name and fields, how many cards each note makes and what each asks, the templates, and one sample note as each of its cards' fronts and backs would show it. Build only on a yes.

## Build

- **If the user keeps note types in a repo or folder**, write the templates there and tell them how to apply them. Don't also create them in Anki: two copies drift.
- **Otherwise** create it in Anki: the fields in order, one card template per card, and the CSS.
  - First write the create arguments (`name`, `fields`, `templates`, `css`, `kind`) to a file and run `render_note.py --create <args.json>`; fix every error, since it fails unless `fields` include `Feedback` and no template shows it. Then call `anki_note_types_change_preview` with `operation: "create"`, `name`, `fields`, `templates` (`name`, `question_format`, `answer_format`) and `css`, then `anki_note_types_create` with the same values and the preview's `confirmation_token`, plus `kind: "cloze"` for a Cloze type. Preview and create one type at a time, never previews in parallel: each create invalidates every other outstanding token. The server refuses a Cloze type unless it has exactly one template whose front names one of its fields as literally `{{cloze:<Field>}}`: no filter chain such as `{{text:cloze:<Field>}}`, though Anki itself accepts one; a theme's `models.json` holds these values.
- Before adding many notes of a new type, have the user preview a few cards in Anki and review one on each device they study on, phone included.

## Change

A change to a note type changes every note of that type. Count them (search notes with `note:"<type>"`), show the old and new templates or fields, and apply only on a yes.

Note-type changes need the server's schema tools, which a deployment turns on separately: `admin` in `MCP_SCOPES` and `ANKI_ALLOW_SCHEMA_CHANGES`, plus `ANKI_ALLOW_FULL_SYNC` for field and template changes. If a tool below isn't listed, the change can't be made from here: say so in one line, and treat theming as optional.

- **Templates text, CSS and renames** sync normally. Call `anki_note_types_change_preview` with `operation: "update"`, the `note_type_id` and only what changes (`css` to restyle, `templates` for template text, `name` or `fields` to rename), then `anki_note_types_update` with exactly the same values and the preview's `confirmation_token`: the token covers what was sent, so a different set is refused. Anything left out stays as it is (send `css: ""` to clear the CSS), and a field rename also updates the templates that use it. The field and template counts must stay the same.
- **Adding, removing or reordering a field or template** forces a full sync. Preview it with `operation: "fields_update"` and `field_mappings` (every field in its new order; an existing one keeps its `source_ordinal`, a new one has none), or `"templates_update"` with `template_mappings`, then call `anki_note_type_fields_update` or `anki_templates_update` with the mappings and the token. The server asks the user to approve it itself.
  - **`MANUAL_CHANGE_REQUIRED`**: this app can't show the server's approval prompt. The error's `details` hold the field list and `steps` for making the change in Anki Desktop. Show them to the user as they are, numbered, and don't retry.
  - **`CONFIRMATION_DECLINED`**: the user said no. Don't retry, and say the note type is unchanged.

- **Moving notes to another type** is the user's job, in Anki's browser (Change Note Type), never this skill's. It also forces a full sync, so give the user this order, which loses no reviews: (1) sync every other device; (2) make the change in Anki Desktop; (3) sync there, choosing to upload; (4) on every other device, choose to download. Suggest moving notes in batches rather than one at a time.
