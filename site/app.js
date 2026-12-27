const $ = id => document.getElementById(id), make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e }
const count = n => n.toLocaleString('en'), size = b => b < 1e5 ? `${Math.round(b / 1e3)} kB` : `${(b / 1e6).toFixed(1)} MB`, long = v => v < .995 ? `${Math.round(v * 100)} cm` : `${v.toFixed(v < 20 ? 1 : 0)} m`
const WIDE = ['landmarks', 'interiors'], UPRIGHT = ['characters', 'heads', 'hair', 'clothing'], STEPS = ['Full', 'LOD1', 'LOD2'], SIZES = ['8k', '4k', '2k', '1k']
let data, shown = [], current, viewer, opened, request = 0, mono = new URLSearchParams(location.search).has('mono'), only = new URLSearchParams(location.search).has('hero'), sharp = '4k', view, paint, colours = '', all = false

function card(a) {
  const facts = [a.size?.[1] >= .01 && `${long(a.size[1])} tall`, a.steps[0]?.tri && `${count(a.steps[0].tri)} triangles`].filter(Boolean).join(', ')
  return make('a', { className: 'card', href: '#' + a.name }, make('img', { src: `thumbs/${a.name}.webp`, alt: '', loading: 'lazy', width: 540, height: 360 }), make('div', {}, make('b', { textContent: a.title }), ...a.hero ? [make('span', { className: 'tag', textContent: '8K' })] : [], make('small', { textContent: facts })))
}
function group(title, about, items, kind) { return make('section', { id: 'c-' + kind, className: WIDE.includes(kind) ? 'wide' : UPRIGHT.includes(kind) ? 'upright' : '' }, make('h2', { textContent: title }), make('p', { textContent: about }), make('div', { className: 'grid' }, ...items.map(card))) }
function draw() {
  const words = $('find').value.toLowerCase().split(/\s+/).filter(Boolean), sort = $('sort').value, title = Object.fromEntries(data.categories.map(c => [c.id, c.title]))
  const hits = data.assets.filter(a => { const t = [a.name.replaceAll('_', ' '), a.name, a.title, a.style, title[a.cat], a.region, a.author].join(' ').toLowerCase(); return (!only || a.hero) && words.every(w => t.includes(w)) })
  const parts = data.categories.map(c => [c, hits.filter(a => a.cat === c.id)]).filter(p => p[1].length)
  $('cats').replaceChildren(...parts.map(([c, m]) => make('a', { href: '#c-' + c.id }, c.title, make('span', { textContent: m.length })))); $('cats').hidden = sort !== 'cat'
  if (!hits.length) {
    const q = $('find').value.trim()
    if (only) { shown = []; return $('list').replaceChildren(make('p', { className: 'state' }, `No model with 8K textures matches “${q}” yet. `, make('button', { type: 'button', className: 'plain', textContent: 'Look in all models', onclick: () => narrow(false) }))) }
    const link = make('a', { href: `${data.hub}/issues/new?${new URLSearchParams({ template: 'asset.yml', title: 'Asset: ' + q, what: q })}`, textContent: 'propose it as a new asset' })
    shown = []; return $('list').replaceChildren(make('p', { className: 'state' }, `Nothing here matches “${q}” yet. Try a shorter word, or `, link, '.'))
  }
  if (sort === 'cat') { shown = parts.flatMap(p => p[1]); $('list').replaceChildren(...parts.map(([c, m]) => group(c.title, c.about, m, c.id))) }
  else {
    const tri = a => a.steps[0]?.tri ?? 0; shown = [...hits].sort({ light: (a, b) => tri(a) - tri(b), heavy: (a, b) => tri(b) - tri(a), tall: (a, b) => (b.size?.[1] ?? 0) - (a.size?.[1] ?? 0) }[sort])
    $('list').replaceChildren(group($('sort').selectedOptions[0].textContent, `${count(shown.length)} assets`, shown, 'all'))
  }
}
async function street() {
  const s = await (await fetch('street.json')).json(), road = document.querySelector('.road'), tall = s.high - s.low; road.style.setProperty('--ratio', s.length / tall)
  for (const a of s.assets) {
    const spot = make('a', { href: '#' + a.name }, make('span', { textContent: `${a.title.split(',')[0]}, ${long(a.height)}` })); spot.style.cssText = `left:${a.x / s.length * 100}%;width:${a.width / s.length * 100}%;bottom:${-s.low / tall * 100}%;height:${Math.min(a.height, s.high) / tall * 100}%`; road.append(spot)
  }
}

/** What the 3D view can show: the hero first, in a light copy, then the levels of detail. */
const views = a => [...a.hero?.web ? [{ label: 'Hero', hero: true, here: true, file: `${a.name}_hero_web.glb`, tri: a.hero.tri, bytes: a.hero.web }] : [], ...a.steps.map((s, i) => ({ ...s, label: STEPS[i] }))]
const url = (a, v) => v.here ? `models/${v.file}` : `${data.raw}/assets/${a.cat}/${a.name}/${v.file}`
const say = text => { $('v-state').textContent = text }
/** The address holds the name of the asset and, after a wave, its new colours. */
const asked = () => { const [name, code = ''] = decodeURIComponent(location.hash.slice(1)).split('~'); return { name, code } }
function options(select, first, list) { select.replaceChildren(new Option(first, ''), ...list.map(n => new Option(n.replaceAll('_', ' '), n))); select.parentElement.hidden = !list.length }
function facts(a) {
  $('v-facts').replaceChildren(...[
    ['Triangles', view.tri && count(view.tri)], ['File', size(view.hero ? a.hero.files[sharp] : view.bytes)], ['Width', a.size && long(a.size[0])], ['Height', a.size && long(a.size[1])], ['Length', a.size && long(a.size[2])], ['Name', a.name], ['Region', a.region], ['Made by', a.author]
  ].filter(f => f[1]).flatMap(([k, v]) => [make('dt', { textContent: k }), make('dd', { textContent: v })]))
}
async function load(a, v) {
  const mine = ++request; view = v; facts(a); links(a); say('Loading the model')
  try {
    viewer ??= new (await import('./viewer.js')).Viewer($('canvas')); if (mine !== request) return
    const done = await viewer.show(url(a, v), n => mine === request && say(`Loading ${Math.min(99, Math.round(n / v.bytes * 100))}%`), () => mine === request, current?.framed === a.name); if (!done) return
    current = { framed: a.name }; $('v-kerb-text').textContent = `Kerb for scale, one block is ${done.block}`; $('v-lid-row').hidden = !done.lid; viewer.mono(mono); viewer.ceiling($('v-lid').checked); viewer.mesh($('v-wire').checked); viewer.kerb($('v-kerb').checked)
    const { Paint } = await import('./colours.js'); paint = new Paint(viewer.model, a.name, viewer.gl); if (colours) paint.code = colours; swatches(); viewer.dirty = true; viewer.onpress = hit => { const p = hit && !mono && paint.hit(hit); if (p) reveal(p.id) }
    options($('v-motion'), 'Still', done.motions); options($('v-face'), 'Neutral', done.faces); $('v-act').hidden = !done.motions.length && !done.faces.length
    if (done.motions.includes('idle')) { $('v-motion').value = 'idle'; viewer.play('idle') }
    say('')
  } catch (e) { console.error(e); if (mine === request) say(viewer ? 'This model did not load. Check your connection, or download the file.' : 'The 3D view could not start in this browser. The downloads still work.') }
}
/** A swatch for every colour of the model. The largest ones come first, the rest waits behind a button. */
function swatches() {
  const FEW = 8, list = paint.parts, few = all ? list : list.slice(0, list.length > FEW + 2 ? FEW : list.length); $('v-paint').hidden = mono || !list.length
  $('v-swatches').replaceChildren(...few.map(p => {
    const input = make('input', { type: 'color', value: paint.changed.get(p.id) ?? p.hex, id: `paint-${p.id}` }), back = make('button', { type: 'button', textContent: 'Undo', ariaLabel: `Original colour for ${p.text}`, hidden: !paint.changed.has(p.id) }), row = make('div', { className: 'swatch' }, make('label', {}, input, make('span', { textContent: p.text })), back)
    const show = on => { paint.mark(on ? p.id : null); viewer.dirty = true }; row.onpointerenter = e => e.pointerType === 'mouse' && show(true); row.onpointerleave = () => show(false); input.onfocus = () => input.matches(':focus-visible') && show(true); input.onblur = input.onclick = () => show(false)
    input.oninput = () => { show(false); paint.set(p.id, input.value); back.hidden = !paint.changed.has(p.id); viewer.dirty = true; coloured() }; back.onclick = () => { paint.set(p.id); input.value = p.hex; back.hidden = true; input.focus(); viewer.dirty = true; coloured() }; return row
  }))
  $('v-more').hidden = few.length === list.length; $('v-more').textContent = `All ${list.length} colours`; $('v-shuffle').hidden = !paint.lively.length; coloured()
}
/** Keeps the address, the download, and the way to the mixer in step with the colours. */
function coloured() {
  const was = !!colours; colours = paint.code; $('v-original').hidden = !colours; const to = opened.name + (colours && '~' + colours); if (asked().name === opened.name) history.replaceState(null, '', location.pathname + location.search + '#' + to); $('v-mix').href = 'mix.html#' + to; if (was !== !!colours) links(opened)
}
function reveal(id) { if (!$(`paint-${id}`)) { all = true; swatches() } const e = $(`paint-${id}`); e.focus(); e.scrollIntoView({ block: 'nearest' }); paint.mark(id); viewer.dirty = true; setTimeout(() => { paint?.mark(null); viewer.dirty = true }, 700) }
/** Paints a file and hands it over. from = an address or a file that was downloaded before. */
async function hand(from, name, button) {
  const text = button.textContent; button.disabled = true; $('v-making').textContent = 'Painting the file'
  try {
    const { painted, save } = await import('./colours.js'), data = from instanceof Blob ? await from.arrayBuffer() : await (async () => { const r = await fetch(from); if (!r.ok) throw new Error(r.status); return r.arrayBuffer() })()
    save(await painted(data, paint, view.hero && !(from instanceof Blob) ? viewer.file : null), name); $('v-making').textContent = `${name} is in your downloads`
  } catch (e) { console.error(e); $('v-making').textContent = from instanceof Blob ? 'This file could not be painted. Choose a GLB of this model.' : 'The file did not arrive. Check your connection and try again.' }
  button.disabled = false; button.textContent = text
}
/** The downloads while the model has new colours: made here in the browser, from the same files. */
function repainted(a) {
  const button = (text, act, className = '') => { const b = make('button', { type: 'button', className, textContent: text }); b.onclick = () => act(b); return b }, name = end => `${a.name}${end}_my_colours.glb`
  if (!view.hero) return offer(...a.steps.map((s, i) => button(i ? STEPS[i] : 'Download GLB in these colours', b => hand(url(a, s), name(i ? `_lod${i}` : ''), b), i ? '' : 'main')))
  const file = make('input', { type: 'file', accept: '.glb', hidden: true }), larger = button('Paint a downloaded 8K or 4K file', () => file.click(), 'wide'); file.onchange = () => { if (file.files[0]) hand(file.files[0], file.files[0].name.replace(/\.glb$/, '_my_colours.glb'), larger); file.value = '' }
  offer(button('Download 2K hero in these colours', b => hand(url(a, view), name('_hero_2k'), b), 'main'), link(`Get the ${sharp.toUpperCase()} file`, `${data.hub}/releases/download/${a.hero.release}/${a.name}_hero_${sharp}.glb`), larger, file)
}
/** The main download stays in view at the bottom, the others follow the text. */
const offer = (main, ...rest) => { $('v-main').replaceChildren(main); $('v-get').replaceChildren(...rest) }
const link = (text, href, className = '') => make('a', { href, className, textContent: text })
function links(a) {
  const at = `${data.raw}/assets/${a.cat}/${a.name}/`, grey = `${data.hub}/releases/download/monochrome/`; $('v-making').textContent = ''
  const hero = view?.hero && !mono, big = `${data.hub}/releases/download/${a.hero?.release}/${a.name}_hero_`; $('v-sizes').hidden = !hero
  if (hero) $('v-sizes').replaceChildren(make('legend', { textContent: 'Texture size' }), ...SIZES.map(k => make('label', {}, make('input', { type: 'radio', name: 'sharp', checked: k === sharp, onchange: () => { sharp = k; facts(a); colours ? repainted(a) : download() } }), make('span', { textContent: k.toUpperCase() }))))
  if (colours && !mono) return repainted(a)
  const download = () => offer(link(`Download ${sharp.toUpperCase()} hero, ${size(a.hero.files[sharp])}`, `${big}${sharp}.glb`, 'main'), link('Which size?', `${data.hub}/wiki/Hero-models`), link('All files', `${data.hub}/tree/main/assets/${a.cat}/${a.name}`))
  if (hero) return download()
  offer(...mono
    ? [link('Download in black and white, ZIP', `${grey}${a.name}.zip`, 'main'), link(`All of ${data.categories.find(c => c.id === a.cat).title}`, `${grey}all-${a.cat}.zip`), link('Every ZIP', `${data.hub}/releases/tag/monochrome`)]
    : [link(`Download GLB, ${size(a.steps[0].bytes)}`, at + a.steps[0].file, 'main'), ...a.steps.slice(1).map((s, i) => link(`${STEPS[i + 1]}, ${size(s.bytes)}`, at + s.file)), ...a.blend ? [link('Blender file', at + a.name + '.blend')] : [], link('All files', `${data.hub}/tree/main/assets/${a.cat}/${a.name}`)])
}
function open(a, code) {
  opened = a; colours = code; all = false; paint = null; $('v-paint').hidden = true; $('v-mix').href = 'mix.html#' + a.name
  $('v-title').textContent = a.title; $('v-style').textContent = a.style; $('v-note').textContent = a.notes; document.title = `${a.title}, Asia 3D Assets`
  const list = views(a), first = list[0].hero || list.length < 2 ? list[0] : list[1]; $('v-steps').replaceChildren(make('legend', { textContent: 'Level of detail' }), ...list.map(v => make('label', {}, make('input', { type: 'radio', name: 'step', checked: v === first, onchange: () => load(a, v) }), make('span', { textContent: v.label }))))
  $('v-credit').onclick = async () => { const text = `"${a.title}" from Asia 3D Assets by PandhuWibowo${a.author ? ` and ${a.author}` : ''}, ${data.hub}, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).${a.also ? ' ' + a.also : ''}`; try { await navigator.clipboard.writeText(text); $('v-credit').textContent = 'Copied' } catch { prompt('Copy this credit line:', text) } setTimeout(() => $('v-credit').textContent = 'Copy the credit line', 1600) }
  if (!$('viewer').open) $('viewer').showModal(); $('viewer').querySelector('aside').scrollTop = 0; $('v-act').hidden = true; load(a, first)
}
function step(by) { const list = shown.length ? shown : data.assets, i = list.findIndex(a => a.name === asked().name); location.replace('#' + list[(i + by + list.length) % list.length].name) }
function route() { if (!data) return; const { name, code } = asked(), a = data.assets.find(a => a.name === name); if (a) open(a, code); else if ($('viewer').open) $('viewer').close() }
$('viewer').addEventListener('close', () => { request++; viewer?.clear(); document.title = 'Asia 3D Assets'; if (data.assets.some(a => a.name === asked().name)) history.replaceState(null, '', location.pathname + location.search) })
$('v-close').onclick = () => $('viewer').close(); $('v-prev').onclick = () => step(-1); $('v-next').onclick = () => step(1)
$('v-wire').onchange = e => viewer?.mesh(e.target.checked); $('v-lid').onchange = e => viewer?.ceiling(e.target.checked); $('v-kerb').onchange = e => viewer?.kerb(e.target.checked); $('v-motion').onchange = e => viewer?.play(e.target.value); $('v-face').onchange = e => viewer?.face(e.target.value)
/** The switches sit in the address, so a link keeps them. */
function address() { const on = [mono && 'mono', only && 'hero'].filter(Boolean).join('&'); history.replaceState(null, '', location.pathname + (on && '?' + on) + location.hash) }
function narrow(on) { only = $('only').checked = on; address(); draw() }
/** Black and white for the whole page. */
function drain(on) {
  mono = on; document.documentElement.classList.toggle('mono', on); $('mono').checked = $('v-mono').checked = on
  address(); viewer?.mono(on); if ($('viewer').open) { links(opened); if (paint) $('v-paint').hidden = on || !paint.parts.length }
}
$('v-more').onclick = () => { all = true; swatches(); $(`paint-${paint.parts[8].id}`)?.focus() }; $('v-shuffle').onclick = () => { paint.reset(); paint.shuffle(); swatches(); viewer.dirty = true }; $('v-original').onclick = () => { paint.reset(); swatches(); viewer.dirty = true; $('v-shuffle').focus() }
$('mono').onchange = $('v-mono').onchange = e => drain(e.target.checked); drain(mono); $('only').checked = only; $('only').onchange = e => narrow(e.target.checked)
$('find').oninput = draw; $('sort').onchange = draw; addEventListener('hashchange', route)
addEventListener('keydown', e => { if (e.key === '/' && !$('viewer').open && !/INPUT|SELECT/.test(e.target.tagName)) { e.preventDefault(); $('find').focus() } })
const dark = () => (document.documentElement.dataset.theme ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark', label = () => { $('theme').textContent = dark() ? 'Light' : 'Dark'; $('theme').ariaLabel = `Switch to ${dark() ? 'light' : 'dark'} colours` }
$('theme').onclick = () => { const t = dark() ? 'light' : 'dark'; document.documentElement.dataset.theme = t; try { localStorage.theme = t } catch {} label() }; label()
street().catch(console.error)
try { const r = await fetch('data.json'); if (!r.ok) throw new Error(r.status); data = await r.json(); data.assets = data.assets.filter(a => a.steps.length); $('count').textContent = `${count(data.assets.length)} free`; $('only-row').hidden = !data.assets.some(a => a.hero); draw(); route() }
catch (e) { console.error(e); $('list').replaceChildren(make('p', { className: 'state' }, 'The asset list did not load. Reload the page, or open the ', make('a', { href: 'https://github.com/PandhuWibowo/asia-3d-assets/blob/main/CATALOG.md', textContent: 'catalogue on GitHub' }), '.')) }
