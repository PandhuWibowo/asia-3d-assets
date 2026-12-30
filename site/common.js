// What the gallery and the mixer share: small helpers for the page, sizes in words, addresses of the models, and the list of swatches.
export const $ = id => document.getElementById(id), make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e }
export const count = n => n.toLocaleString('en'), size = b => b < 1e5 ? `${Math.round(b / 1e3)} kB` : `${(b / 1e6).toFixed(1)} MB`, long = v => v < .995 ? `${Math.round(v * 100)} cm` : `${v.toFixed(v < 20 ? 1 : 0)} m`
export const STEPS = ['Full', 'LOD1', 'LOD2']
/** The list of assets, as tools/site/build.py wrote it. */
export async function assets() { const r = await fetch('data.json'); if (!r.ok) throw new Error(r.status); const data = await r.json(); data.assets = data.assets.filter(a => a.steps.length); return data }
/** What the 3D view can show: the hero first, in a light copy, then the levels of detail. */
export const views = a => [...a.hero?.web ? [{ label: 'Hero', hero: true, here: true, file: `${a.name}_hero_web.glb`, tri: a.hero.tri, bytes: a.hero.web }] : [], ...a.steps.map((s, i) => ({ ...s, label: STEPS[i] }))]
export const url = (raw, a, v) => v.here ? `models/${v.file}` : `${raw}/assets/${a.cat}/${a.name}/${v.file}`
/** The line that names the project, for one model or for several. */
export function credit(list, hub) {
  const people = [...new Set(list.map(a => a.author).filter(Boolean))], also = [...new Set(list.map(a => a.also).filter(Boolean))], by = `Asia 3D Assets by PandhuWibowo${people.length ? ` and ${people.join(', ')}` : ''}, ${hub}, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)`
  return [list.length === 1 ? `"${list[0].title}" from ${by}.` : `Made with ${by}: ${list.map(a => a.title).join(', ')}.`, ...also].join(' ')
}
/** Copies a text, and says so on the button for a moment. */
export async function copy(button, text) {
  const was = button.dataset.was ??= button.textContent; let done = true
  try { await navigator.clipboard.writeText(text) } catch { const t = make('textarea', { value: text, className: 'hide' }); (button.closest('dialog') ?? document.body).append(t); t.select(); done = document.execCommand('copy'); t.remove(); button.focus(); if (!done) prompt('Copy this:', text) }
  if (done) button.textContent = 'Copied'; clearTimeout(button.wait); button.wait = setTimeout(() => { button.textContent = was; delete button.dataset.was }, 1600)
}
/** The button that switches between light and dark. */
export function theme(button) {
  const dark = () => (document.documentElement.dataset.theme ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark', label = () => { button.textContent = dark() ? 'Light' : 'Dark'; button.ariaLabel = `Switch to ${dark() ? 'light' : 'dark'} colours` }
  button.onclick = () => { const t = dark() ? 'light' : 'dark'; document.documentElement.dataset.theme = t; try { localStorage.theme = t } catch {} label() }; label()
}
/** A swatch for every colour of a model. The largest ones come first, the rest waits until all is true. redraw() after every change on the screen, changed(done) after a new colour, done = false while the colour is still being chosen. Gives how many there are, and how many are shown. */
export function swatches(box, paint, all, redraw, changed) {
  const FEW = 8, list = paint.parts, few = all ? list : list.slice(0, list.length > FEW + 2 ? FEW : list.length)
  box.replaceChildren(...few.map(p => {
    const input = make('input', { type: 'color', value: paint.changed.get(p.id) ?? p.hex, id: `paint-${p.id}` }), back = make('button', { type: 'button', textContent: 'Undo', ariaLabel: `Original colour for ${p.text}`, hidden: !paint.changed.has(p.id) }), row = make('div', { className: 'swatch' }, make('label', {}, input, make('span', { textContent: p.text })), back)
    const show = on => { paint.mark(on ? p.id : null); redraw() }; row.onpointerenter = e => e.pointerType === 'mouse' && show(true); row.onpointerleave = () => show(false); input.onfocus = () => input.matches(':focus-visible') && show(true); input.onblur = input.onclick = () => show(false)
    input.oninput = () => { show(false); paint.set(p.id, input.value); back.hidden = !paint.changed.has(p.id); redraw(); changed(false) }; input.onchange = () => changed(true); back.onclick = () => { paint.set(p.id); input.value = p.hex; back.hidden = true; input.focus(); redraw(); changed(true) }; return row
  })); return { all: list.length, shown: few.length }
}
