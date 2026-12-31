import { $, make, theme } from './common.js'
// A video opens on this page. Without this script it is a plain link to YouTube.
for (const a of document.querySelectorAll('[data-video]')) a.onclick = e => {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return
  e.preventDefault(); const h = a.querySelector('h3'), title = h?.textContent ?? a.dataset.title
  $('s-title').textContent = title; $('s-title').lang = h?.lang ?? ''; $('s-link').href = a.href
  $('s-film').replaceChildren(make('iframe', { src: `https://www.youtube-nocookie.com/embed/${a.dataset.video}?autoplay=1&rel=0`, title, allow: 'autoplay; encrypted-media; fullscreen; picture-in-picture', referrerPolicy: 'strict-origin-when-cross-origin' }))
  $('screen').classList.toggle('wide', 'wide' in a.dataset); $('screen').showModal()
}
$('screen').addEventListener('close', () => $('s-film').replaceChildren())
$('screen').onclick = e => { if (e.target === $('screen')) $('screen').close() } // a press beside the video
$('s-close').onclick = () => $('screen').close()
// The pictures of a game slide sideways by themselves: with a finger, a wheel, or the arrow keys. This adds two buttons and a counter.
for (const reel of document.querySelectorAll('.reel')) {
  const n = reel.children.length, left = i => reel.children[i].offsetLeft - reel.children[0].offsetLeft
  if (n < 2) continue
  let now = 0, rest; const at = () => Math.min(n - 1, Math.round(reel.scrollLeft / left(1))), told = make('span', { role: 'status', textContent: `1 / ${n}` })
  const turn = (step, sign, label) => make('button', { type: 'button', textContent: sign, ariaLabel: label, onclick: () => { now = (now + step + n) % n; reel.scrollTo({ left: left(now) }) } })
  reel.after(make('div', { className: 'turn' }, told, turn(-1, '←', 'Previous picture'), turn(1, '→', 'Next picture')))
  reel.addEventListener('scroll', () => { const text = `${at() + 1} / ${n}`; if (told.textContent !== text) told.textContent = text; clearTimeout(rest); rest = setTimeout(() => { now = at() }, 150) }, { passive: true })
}
// The search looks at everything a card says, and at the names of its models. Each typed word has to begin a word there.
const plain = t => ' ' + t.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, ' ').trim(), kinds = [['games', 'game', '.game'], ['videos', 'video', '.film'], ['posts', 'post', '#posts li'], ['collections', 'collection', '#collections li']].map(([id, one, all]) => ({ part: $(id), one, cards: [...document.querySelectorAll(all)].map(e => ({ e, text: plain([e.textContent, ...[...e.querySelectorAll('a[href^="./#"]')].map(a => a.hash)].join(' ')) })) }))
$('find').oninput = () => {
  const typed = plain($('find').value).split(' ').filter(Boolean), told = []
  for (const { part, one, cards } of kinds) { let n = 0; for (const c of cards) n += !(c.e.hidden = !typed.every(w => c.text.includes(' ' + w))); part.hidden = !n; if (n) told.push(`${n} ${one}${n > 1 ? 's' : ''}`) }
  $('found').textContent = typed.length ? told.join(', ') : ''; $('nothing').hidden = told.length > 0; $('nothing').querySelector('span').textContent = $('find').value.trim()
}
$('tools').hidden = false; if ($('find').value) $('find').oninput() // a browser may bring back what was typed before
theme($('theme'))
