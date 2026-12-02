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
  var SEPARATOR = '|'
  var GAP = '[…]'
  var LETTER = '\\p{L}\\p{M}'

  function esc(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  }

  // the text without diacritics, and for each folded character the index it came from
  function fold(text) {
    var out = ''
    var map = []
    for (var i = 0; i < text.length; i++) {
      var f = text[i].normalize('NFD').replace(/\p{M}/gu, '')
      for (var j = 0; j < f.length; j++) {
        out += f[j]
        map.push(i)
      }
    }
    map.push(text.length)
    return { text: out, map: map }
  }

  function build(targets) {
    var alts = targets.map(function (t) {
      return esc(t).replace(/\s+/g, '\\s+')
    })
    return new RegExp('(^|[^' + LETTER + '])(' + alts.join('|') + ')(?![' + LETTER + '])', 'giu')
  }

  function highlight(root, targets, loose, hide) {
    var re = build(
      loose
        ? targets.map(function (t) {
            return fold(t).text
          })
        : targets,
    )
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false)
    var nodes = []
    var hits = 0
    while (walker.nextNode()) {
      nodes.push(walker.currentNode)
    }
    nodes.forEach(function (node) {
      var text = node.nodeValue
      var f = loose ? fold(text) : null
      var s = loose ? f.text : text
      var frag = null
      var last = 0
      var m
      re.lastIndex = 0
      while ((m = re.exec(s)) !== null) {
        var a = m.index + m[1].length
        var b = a + m[2].length
        if (loose) {
          a = f.map[a]
          b = f.map[b]
        }
        if (!frag) {
          frag = document.createDocumentFragment()
        }
        frag.appendChild(document.createTextNode(text.slice(last, a)))
        var el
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
    var host = document.getElementById('sentence')
    var wordEl = document.getElementById('word')
    if (!host || !wordEl) {
      return
    }
    var hide = host.getAttribute('data-mode') === 'production'
    var targets = (wordEl.textContent || '')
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
    if (!highlight(host, targets, false, hide) && !highlight(host, targets, true, hide)) {
      host.classList.add('no-match')
    }
  }

  main()
})()
