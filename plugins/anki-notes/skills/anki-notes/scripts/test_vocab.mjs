// vocab.js in jsdom: `mise run test-js`. jsdom is not WKWebView, so passing here is necessary, not
// sufficient: check a template change in AnkiMobile before moving notes onto it.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { test } from 'node:test'
import { JSDOM } from 'jsdom'

const SCRIPT = fs.readFileSync(
  path.join(import.meta.dirname, 'vocab.js'),
  'utf8',
)

function render(sentence, word, mode, runs = 1) {
  const attr = mode ? ` data-mode="${mode}"` : ''
  const dom = new JSDOM(
    `<!doctype html><div id="sentence"${attr}>${sentence}</div><div id="word">${word}</div>`,
    { runScripts: 'outside-only' },
  )
  for (let i = 0; i < runs; i++) {
    dom.window.eval(SCRIPT)
  }
  return dom.window.document.getElementById('sentence')
}

const hits = (el) => [...el.querySelectorAll('b.hit')].map((n) => n.textContent)

test('bolds every occurrence, including at the start', () => {
  assert.deepEqual(hits(render('Frenó, y frenó otra vez.', 'frenó')), [
    'Frenó',
    'frenó',
  ])
})

test('does not match inside a longer word', () => {
  assert.deepEqual(hits(render('El ciudadano quiso dar un paseo.', 'dar')), [
    'dar',
  ])
})

test('falls back to an accent-insensitive match', () => {
  assert.deepEqual(hits(render('El taxista frenó de golpe.', 'freno')), [
    'frenó',
  ])
})

test('a split phrase is found part by part', () => {
  assert.deepEqual(hits(render('Se lo dio cuenta.', 'se|dio cuenta')), [
    'Se',
    'dio cuenta',
  ])
})

test('keeps the sentence markup', () => {
  const el = render('El <i>taxista</i> frenó.', 'frenó')
  assert.equal(el.querySelector('i').textContent, 'taxista')
  assert.deepEqual(hits(el), ['frenó'])
})

test('recognition respects hand-bolding', () => {
  const el = render('El taxista <b>frenó</b>.', 'frenó')
  assert.equal(el.querySelectorAll('.hit').length, 0)
})

test('production blanks a hand-bolded word', () => {
  const el = render('El taxista <b>frenó</b>.', 'frenó', 'production')
  assert.equal(el.querySelectorAll('.gap').length, 1)
  assert.ok(!el.textContent.includes('frenó'), el.innerHTML)
})

test('production blanks a phrase as one gap per part', () => {
  const el = render('Se dio cuenta.', 'se|dio cuenta', 'production')
  assert.equal(el.querySelectorAll('.gap').length, 2)
  assert.ok(!/dio|cuenta/i.test(el.textContent), el.innerHTML)
})

test('a Russian word in a Cyrillic sentence is found and blanked', () => {
  const el = render('Я не знаю, где он.', 'знаю', 'production')
  assert.ok(!el.textContent.includes('знаю'), el.innerHTML)
  assert.deepEqual(hits(render('Знаю, знаешь.', 'знаю')), ['Знаю'])
})

test('a stress mark in the sentence still matches, and stays on the bolded word', () => {
  assert.deepEqual(hits(render('Я не зна́ю.', 'знаю')), ['зна́ю'])
})

test('no match marks the sentence', () => {
  assert.ok(render('El taxista frenó.', 'paró').classList.contains('no-match'))
})

test('running twice in one document neither throws nor double-processes', () => {
  assert.deepEqual(hits(render('El taxista frenó.', 'frenó', '', 2)), ['frenó'])
})
