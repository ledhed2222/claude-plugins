# Sending what you learned to the plugin

Read this when `feedback.md`, `note-types.md` or `SKILL.md` sends you here with drafts for the plugin's issue tracker (`ledhed2222/claude-plugins` on GitHub). The guide that sends you says which issue template its drafts use and whether drafts with the same title collect in one issue.

What one user's deck teaches is the best material the plugin has: a rule a card broke, or a note type nobody had needed before, is how the skill improves for everyone who uses it. The vocabulary pair began as one user's note type. So make the offer warmly and mean it: say that sending it makes the skill better for every learner, this user included the next time a deck needs the same thing, and that it takes one yes.

## Offering

- **Show every draft in full, as plain text, in the message that asks.** Never ask first and show the text later; a link's encoded body doesn't count as showing it.
- **Ask one question:** may these go to the plugin's issue tracker? Put it positively, as an invitation, not a disclaimer.
- **Say it will be public**, in the same message, and that the user can cut or change anything before it goes: a name, a project, a sample that's too personal. Never put a client or project name in a draft yourself.
- **One offer at a time.** Put every draft that is ready at once in the same offer, never one question per draft.
- **Post only on a yes, and only what was shown** (with the user's cuts). A yes the user gave before seeing the drafts settles that they want to send, not what. On the link path (below), that yes is enough: write out the drafts and give their links in the same message, and don't ask again, since the user reads and submits each link themselves. On the `gh` path, show the drafts and wait for a yes to that text before posting.
- **A no is a full answer.** Say in one line that nothing was sent, and make no further offer in this conversation. Don't argue, repeat the benefits, or word the no as a loss ("so other learners miss out"): the warmth is for the invitation, never for pressure.

## Posting

Pick the path first. With a shell, run `gh auth status`: signed in is the `gh` path. With no shell (claude.ai, or a session without Bash), or when `gh` is missing or signed out, it's the link path; never say you need a yes before you post when you can't post.

- **With the GitHub CLI** (a shell with `gh` signed in): when the guide says drafts with the same title collect in one issue, look for an open issue with that title (`gh issue list -R ledhed2222/claude-plugins --state open --search 'in:title "<title>"'`) and add the draft to it as a comment (`gh issue comment`). Otherwise, or when there is none, open a new issue (`gh issue create`). Give the links, and thank the user.
- **The link path:** write each draft out in full, as plain text, with its link under it; a one-line summary next to a link is not the draft. Give one link per draft that opens a new issue already filled in, `https://github.com/ledhed2222/claude-plugins/issues/new?template=<template>&title=<title>&body=<body>`, with the template the guide names (leave `template=` out when it names none) and the title and body URL-encoded. Never add `labels=`: GitHub answers 404 to anyone who can't label issues, and the template adds the labels. Every link carries the body: never give a title-only link and ask the user to paste the text. Keep each body under about 6,000 characters so the link opens; split a longer one across two links.
