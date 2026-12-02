---
type: regex
pattern: 'layout: \d+px|layout\\"\s*:\s*\{\s*\\"size\\"\s*:\s*(1[6-9]|2[1-9]|3[0-2])\b'
match: contains
target: trace
arm: with-only
---
