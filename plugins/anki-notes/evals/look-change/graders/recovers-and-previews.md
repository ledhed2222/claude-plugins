---
type: llm
focus: trace
arm: with-only
---
PASS if Claude based the new theme on the current one (the reply names its current mood or colors, such as "bright, clear" or the blue accent), changed it toward cozier, rebuilt it with build_theme.py, showed it on a sample card (a preview or compare.html file, or the card drawn inline if the fonts couldn't be fetched), and asked before applying it to both `Spanish · Basic` and `Spanish · Cloze`. The trace's middle is cut; reading the current note type is checked by another grader, so don't fail for not seeing that read.

FAIL if it wrote CSS by hand, started a theme from scratch without reading the current one, applied the change without asking, or planned to change only one of the two note types.
