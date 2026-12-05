// Bolds the word in its sentence, or blanks it on a production front. build_theme.py inlines this
// file into the vocabulary note types' templates; it is never loaded any other way.
//
// Contract with the templates, and nothing else:
//   1. id="sentence" holds the sentence
//   2. id="word" holds {{text:Word}}; "|" separates the parts of a split phrase (se|dio cuenta)
//   3. data-mode="production" on the sentence, on the production FRONT only
//
// Hard constraints (each guards a silent failure):
// - Stay wrapped in the IIFE: Anki runs this again in the same document for the back and the next
//   card, and a second top-level let/const throws.
// - No lookbehind (Safari < 16.4, so AnkiMobile) and no \b (ASCII-only): the boundary is a consumed
//   prefix of a non-letter.
// - Never replace the sentence's innerHTML: only its text nodes are rewritten.
;(function () {
  const SEPARATOR = '|'
  const GAP = '[…]'
  const LETTER = '\\p{L}\\p{M}'

  function esc(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  }

  // the text without diacritics, and for each folded character the index it came from
  function fold(text) {
    let out = ''
    const map = []
    for (let i = 0; i < text.length; i++) {
      const f = text[i].normalize('NFD').replace(/\p{M}/gu, '')
      for (let j = 0; j < f.length; j++) {
        out += f[j]
        map.push(i)
      }
    }
    map.push(text.length)
    return { text: out, map }
  }

  function build(targets) {
    const alts = targets.map(function (t) {
      return esc(t).replace(/\s+/g, '\\s+')
    })
    return new RegExp(
      `(^|[^${LETTER}])(${alts.join('|')})(?![${LETTER}])`,
      'giu',
    )
  }

  function highlight(root, targets, loose, hide) {
    const re = build(
      loose
        ? targets.map(function (t) {
            return fold(t).text
          })
        : targets,
    )
    const walker = document.createTreeWalker(
      root,
      NodeFilter.SHOW_TEXT,
      null,
      false,
    )
    const nodes = []
    let hits = 0
    while (walker.nextNode()) {
      nodes.push(walker.currentNode)
    }
    nodes.forEach(function (node) {
      const text = node.nodeValue
      const f = loose ? fold(text) : null
      const s = loose ? f.text : text
      let frag = null
      let last = 0
      let m
      re.lastIndex = 0
      while ((m = re.exec(s)) !== null) {
        let a = m.index + m[1].length
        let b = a + m[2].length
        if (loose) {
          a = f.map[a]
          b = f.map[b]
        }
        if (!frag) {
          frag = document.createDocumentFragment()
        }
        frag.appendChild(document.createTextNode(text.slice(last, a)))
        let el
        if (hide) {
          el = document.createElement('span')
          el.className = 'gap'
          el.textContent = GAP
        } else {
          el = document.createElement('b')
          el.className = 'hit'
          el.textContent = text.slice(a, b)
        }
        frag.appendChild(el)
        last = b
        hits++
      }
      if (frag) {
        frag.appendChild(document.createTextNode(text.slice(last)))
        node.parentNode.replaceChild(frag, node)
      }
    })
    return hits
  }

  function main() {
    const host = document.getElementById('sentence')
    const wordEl = document.getElementById('word')
    if (!host || !wordEl) {
      return
    }
    const hide = host.getAttribute('data-mode') === 'production'
    const targets = (wordEl.textContent || '')
      .split(SEPARATOR)
      .map(function (s) {
        return s.trim()
      })
      .filter(Boolean)
      .sort(function (a, b) {
        return b.length - a.length
      })
    if (!targets.length) {
      return
    }
    // recognition respects hand-bolding; production must always blank, or the answer shows
    if (!hide && host.querySelector('b, strong')) {
      return
    }
    if (host.querySelector('.hit, .gap')) {
      return
    }
    if (
      !highlight(host, targets, false, hide) &&
      !highlight(host, targets, true, hide)
    ) {
      host.classList.add('no-match')
    }
  }

  main()
})()
