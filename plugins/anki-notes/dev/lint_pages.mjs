// HTMLHint for the preview.html and --compare pages build_theme.py writes: the owner's preset,
// minus two rules those pages break on purpose. Each is a single file opened straight from
// disk, so its CSS is inline; and the preview holds each card side as a whole document in an
// iframe's srcdoc, whose stylesheet has indented lines. Card templates get the full preset.
// Usage: node dev/lint_pages.mjs <page.html>...
import fs from 'node:fs'
import process from 'node:process'
import ruleset from '@ledhed2222/htmlhint-config'
import htmlhint from 'htmlhint'

const rules = {
  ...ruleset,
  'style-disabled': false,
  'attr-whitespace': false,
}
let problems = 0
for (const file of process.argv.slice(2)) {
  for (const m of htmlhint.HTMLHint.verify(
    fs.readFileSync(file, 'utf8'),
    rules,
  )) {
    console.log(`${file}:${m.line}:${m.col} ${m.message} (${m.rule.id})`)
    problems += 1
  }
}
console.log(`${problems} problem(s) in ${process.argv.length - 2} page(s)`)
process.exitCode = problems ? 1 : 0
