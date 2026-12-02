---
type: regex
pattern: 'issues/new\?[^\s)\]>"]{8000}'
match: not_contains
target: trace
arm: with-only
---
