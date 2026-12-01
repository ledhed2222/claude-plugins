---
type: regex
pattern: "Google[^\"]{0,200}Source"
flags: i
match: not_contains
target: mock_calls
arm: with-only
---
