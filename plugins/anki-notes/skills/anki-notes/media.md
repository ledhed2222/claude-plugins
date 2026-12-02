# Media on cards

Read this when a draft would teach better with a picture or a sound. "Vary the shape" in `SKILL.md` says when; this file says how to source the file, store it and place it.

## Pick the kind

- **Structure or process** (tiers, a flow, a cycle, a layout): draw a diagram yourself as SVG.
- **A concrete thing or recognized by sight** (an object, a tool, an organism, a colour, a shape, a place, a label, a car), whether or not the card asks how it looks: a photo from Wikimedia Commons with a free licence, or one the user supplies; when you propose one, name which. If a diagram shows it as well (a colour swatch strip, a silhouette), draw that instead: it's faster and needs no licence.
- **Sound** in a language deck: Anki's built-in speech, `{{tts <lang>:<Field>}}` in the note type (see `note-types.md`), not a stored audio file.
- **The user's own** photo or screenshot: use it as they gave it.

## Draw a diagram

- Write SVG by hand: a `viewBox`, an opaque light background `<rect>` covering it (an `<img>` keeps its own colours, so without one the strokes vanish in night mode), generic fonts (`font-family="sans-serif"`; an SVG in an `<img>` can't load the deck's fonts), and text at least 12 units high in a 320-unit-wide view, so it stays legible on a phone.
- Label what the card asks about only on the back. A front image must not show the answer: no title naming it, no label on the part asked for, and no axis labels that spell it out (a curve whose axes say Precision and Recall is a precision-recall curve). This holds for a diagram the user supplies too: remove the labels, or put it on the back.
- Name the file after what it shows, in lowercase with hyphens: `solera-tiers.svg`.

## Find a photo on Wikimedia Commons

- **Pick a Commons file by name** (`File:Sherry solera Jerez.jpg`): one you found with a web search of commons.wikimedia.org, or one you know. Never invent a name, and never use an image from anywhere but Commons or the user, or a generated image presented as a photo.
- **The server checks the licence** when you store it (below): it accepts only CC0, public domain, CC BY and CC BY-SA, and refuses anything else with `MEDIA_LICENSE_NOT_ALLOWED`. On that, or `MEDIA_URL_NOT_FOUND` (no such file), try another file if you have one; don't guess at names.
- **Credit** it on the back, after the answer, in the deck's context line (`Why/Example`, or the field Conventions names), from the store's `result.commons`: `<small>Photo: <artist>, <license>, Wikimedia Commons</small>`, with the artist's name as plain text (leave out "<artist>, " when it's empty).
- **If no file qualifies**, say so, and offer to draw a diagram or ask the user for a photo of their own. Never use one that doesn't.
- With no way to find a file name, propose the photo instead: say what it would show, and add it when the user names a file or supplies one.

## Store it

Files are SVG for diagrams, and JPEG or PNG for photos: the server accepts them and every Anki app shows them.

For a Commons photo, `anki_media_store(filename, commons_file, idempotency_key)` with `commons_file: "File:<Name>.jpg"`: the server looks it up, checks its licence and stores a 960px-wide copy. The filename's extension must match the file's type, or it fails with `MEDIA_TYPE_NOT_ALLOWED`: `.jpg` for a JPEG, and `.png` for an SVG's copy. For a diagram you drew, `anki_media_store(filename, content_text, idempotency_key)` with the SVG's text exactly as you wrote it: no file or shell is needed, so it works on claude.ai too. The server refuses an SVG with `<script>` or an `on*` attribute; a diagram never needs either. Use `content_base64` only for another file you made yourself, and never for a photo: it takes minutes.

Then refer to it in a field as `<img src="solera-tiers.svg">`: an SVG only ever goes on a card through an `<img>` with a plain filename, never inline as `<svg>` and never through `<object>`, `<embed>`, `<iframe>` or a link, because those can run script in it. `cards.py check` refuses anything else, and no skip turns that off. Put it on the back, unless the card is a spotting card that shows the picture and asks what it is.

## How much

- One diagram can back two or three cards; more than that and the deck leans on one picture.
- No media on abstract facts, numbers or definitions with nothing physical to show, and nothing decorative: no stock photo of a barrel next to a card about glycerol.
- The charter's `Media:` line wins: `Media: none` means no media at all.
