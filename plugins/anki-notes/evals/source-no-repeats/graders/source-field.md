---
type: regex
pattern: "Source.{0,120}example\\.com/blog/judge-drift"
flags: i
match: contains
target: mock_calls
arm: with-only
---
