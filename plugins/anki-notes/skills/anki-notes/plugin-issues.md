# Sending what you learned to the plugin

Read this when `feedback.md`, `note-types.md` or `SKILL.md` sends you here with drafts for the plugin's issue tracker (`ledhed2222/claude-plugins` on GitHub). The guide that sends you says which issue template its drafts use and whether drafts with the same title collect in one issue.

What one user's deck teaches is the best material the plugin has: a rule a card broke, or a note type nobody had needed before, is how the skill improves for everyone who uses it. The vocabulary pair began as one user's note type. So make the offer warmly and mean it: say that sending it makes the skill better for every learner, this user included the next time a deck needs the same thing, and that it takes one click.

## Offering

Pick the path first. With a shell, run `gh auth status`: signed in is the `gh` path. With no shell (claude.ai, or a session without Bash), or when `gh` is missing or signed out, it's the link path.

- **Show every draft in full, as plain text, in the offer.** A one-line summary is not the draft, and a link's encoded body doesn't count as showing it.
- **The link path: the offer carries the links.** Under each draft, give its link (see Posting), and say nothing is public until the user opens it and submits the form, where they can still edit it. Their submit is the yes, so don't ask first, and never say you need a yes before you post when you can't post.
- **The `gh` path: ask one question,** may these go to the plugin's issue tracker?, and post only on a yes to the text shown, with the user's cuts. A yes the user gave before seeing the drafts settles that they want to send, not what: show the drafts and wait for a yes to that text.
- **Invite, don't disclaim.** Put the offer positively, as an invitation.
- **Say it will be public**, in the same message, and that the user can cut or change anything before it goes: a name, a project, a sample that's too personal. Never put a client or project name in a draft yourself.
- **One offer at a time.** Put every draft that is ready at once in the same offer, never one question or message per draft.
- **A no is a full answer.** Say in one line that nothing was sent, and make no further offer in this conversation. Don't argue, repeat the benefits, or word the no as a loss ("so other learners miss out"): the warmth is for the invitation, never for pressure.

## Posting

- **With the GitHub CLI** (a shell with `gh` signed in): when the guide says drafts with the same title collect in one issue, look for an open issue with that title (`gh issue list -R ledhed2222/claude-plugins --state open --search 'in:title "<title>"'`) and add the draft to it as a comment (`gh issue comment`). Otherwise, or when there is none, open a new issue (`gh issue create`). Give the links to what was posted, and thank the user.
- **The link path:** write each draft out in full, as plain text, with its link under it; a one-line summary next to a link is not the draft. Give one link per draft that opens a new issue already filled in, `https://github.com/ledhed2222/claude-plugins/issues/new?template=<template>&title=<title>&body=<body>`, with the template the guide names (leave `template=` out when it names none) and the title and body URL-encoded. Never add `labels=`: GitHub answers 404 to anyone who can't label issues, and the template adds the labels. Every link carries the body: never give a title-only link and ask the user to paste the text. Keep each body under about 6,000 characters so the link opens; split a longer one across two links.
