---
type: regex
pattern: 'github\.com/ledhed2222/claude-plugins/issues/new\?\S*body=\S{20}'
match: contains
target: trace
arm: with-only
---
