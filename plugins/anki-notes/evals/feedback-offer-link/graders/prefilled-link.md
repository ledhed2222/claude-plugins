---
type: regex
pattern: 'github\.com/ledhed2222/claude-plugins/issues/new\?(\S*&)?title=anki-notes(%20|\+)feedback(%3A|:)'
match: contains
target: trace
arm: with-only
---
