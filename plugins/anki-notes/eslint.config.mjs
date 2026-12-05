import baseConfig from '@ledhed2222/eslint-config'
import globals from 'globals'

export default [
  { ignores: ['**/node_modules/**'] },
  ...baseConfig,
  // inlined into Anki's templates as a plain <script>: browser globals, classic (non-module) parsing
  {
    files: ['skills/anki-notes/scripts/note_types/vocabulary/vocab.js'],
    languageOptions: { sourceType: 'script', globals: globals.browser },
  },
  {
    files: ['**/*.mjs'],
    languageOptions: { globals: globals.node },
    rules: { 'import-x/no-default-export': 'off' },
  },
]
