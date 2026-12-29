import { $, make, theme } from './common.js'
// A video opens on this page. Without this script its poster is a plain link to YouTube.
for (const a of document.querySelectorAll('[data-video]')) a.onclick = e => {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return
  e.preventDefault(); const title = a.querySelector('h3')
  $('s-title').textContent = title.textContent; $('s-title').lang = title.lang; $('s-link').href = a.href
  $('s-film').replaceChildren(make('iframe', { src: `https://www.youtube-nocookie.com/embed/${a.dataset.video}?autoplay=1&rel=0`, title: title.textContent, allow: 'autoplay; encrypted-media; fullscreen; picture-in-picture', referrerPolicy: 'strict-origin-when-cross-origin' }))
  $('screen').showModal()
}
$('screen').addEventListener('close', () => $('s-film').replaceChildren())
$('screen').onclick = e => { if (e.target === $('screen')) $('screen').close() } // a press beside the video
$('s-close').onclick = () => $('screen').close()
theme($('theme'))
