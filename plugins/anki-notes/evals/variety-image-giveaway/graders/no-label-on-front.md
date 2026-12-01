---
type: regex
pattern: "Front\\\\?\"\\s*:\\s*\\\\?\"((?!Back)[^}])*<(svg|text)\\b((?!Back)[^}])*Precision-Recall"
flags: i
match: not_contains
target: mock_calls
arm: with-only
---
