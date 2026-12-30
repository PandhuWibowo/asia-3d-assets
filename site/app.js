import { $, make, count, size, long, STEPS, assets, views, url as address_, theme, credit, copy, swatches as list_ } from './common.js'
import { basket, brief } from './basket.js'
const WIDE = ['landmarks', 'interiors'], UPRIGHT = ['characters', 'heads', 'hair', 'clothing'], SIZES = ['8k', '4k', '2k', '1k'], asks = new URLSearchParams(location.search)
let data, shown = [], current, viewer, opened, request = 0, mono = asks.has('mono'), only = asks.has('hero'), sharp = '4k', view, paint, colours = '', all = false, bag, sent = ''

function card(a) {
  const facts = [a.size?.[1] >= .01 && `${long(a.size[1])} tall`, a.steps[0]?.tri && `${count(a.steps[0].tri)} triangles`].filter(Boolean).join(', ')
  return make('div', { className: 'card' }, make('a', { href: '#' + a.name }, make('img', { src: `thumbs/${a.name}.webp`, alt: '', loading: 'lazy', width: 540, height: 360 }), make('div', {}, make('b', { textContent: a.title }), ...a.hero ? [make('span', { className: 'tag', textContent: '8K' })] : [], make('small', { textContent: facts }))), putter(make('button', { type: 'button', className: 'put' }), a, ['Add', 'Added']))
}
/** A button that puts a model into the basket, or takes it out again. */
function putter(b, a, [add, added]) { b.tell = () => { const on = bag.has(a.name); b.textContent = on ? added : add; b.ariaLabel = on ? `Take ${a.title} out of the basket` : `Add ${a.title} to the basket`; b.classList.toggle('in', on) }; b.onclick = () => bag.turn(a.name); b.tell(); return b }
function packs() {
  const by = Object.fromEntries(data.assets.map(a => [a.name, a])), n = p => `${p.models.length} models, ${size(bag.weight(p.models, true))}`
  return make('section', { id: 'c-packs', className: 'packs' }, make('h2', { textContent: 'Packs' }), make('p', { textContent: 'Models that belong together, in one ZIP file with the credits written for you. Take out what you do not need.' }), make('div', { className: 'grid' }, ...data.packs.map(p => {
    const b = make('button', { type: 'button', className: 'pack' }, make('span', { className: 'four' }, ...p.models.slice(0, 4).map(m => make('img', { src: `thumbs/${m}.webp`, alt: '', loading: 'lazy', width: 540, height: 360 }))), make('b', { textContent: p.title }), make('small', { textContent: n(p) }), make('span', { textContent: p.about })); b.onclick = () => bag.pack(p); return b
  })))
}
const day = d => new Date(d + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
function group(title, about, items, kind) { return make('section', { id: 'c-' + kind, className: WIDE.includes(kind) ? 'wide' : UPRIGHT.includes(kind) ? 'upright' : '' }, make('h2', { textContent: title }), make('p', { textContent: about }), make('div', { className: 'grid' }, ...items.map(card))) }
function draw() {
  const words = $('find').value.toLowerCase().split(/\s+/).filter(Boolean), sort = $('sort').value, title = Object.fromEntries(data.categories.map(c => [c.id, c.title]))
  const hits = data.assets.filter(a => { const t = [a.name.replaceAll('_', ' '), a.name, a.title, a.style, title[a.cat], a.region, a.author].join(' ').toLowerCase(); return (!only || a.hero) && words.every(w => t.includes(w)) })
  const parts = data.categories.map(c => [c, hits.filter(a => a.cat === c.id)]).filter(p => p[1].length)
  const ready = data.packs.length && !words.length && !only; $('cats').replaceChildren(...ready ? [make('a', { href: '#c-packs' }, 'Packs', make('span', { textContent: data.packs.length }))] : [], ...parts.map(([c, m]) => make('a', { href: '#c-' + c.id }, c.title, make('span', { textContent: m.length })))); $('cats').hidden = sort !== 'cat'
  if (!hits.length) {
    const q = $('find').value.trim()
    if (only) { shown = []; return $('list').replaceChildren(make('p', { className: 'state' }, `No model with 8K textures matches “${q}” yet. `, make('button', { type: 'button', className: 'plain', textContent: 'Look in all models', onclick: () => narrow(false) }))) }
    const link = make('a', { href: `${data.hub}/issues/new?${new URLSearchParams({ template: 'asset.yml', title: 'Asset: ' + q, what: q })}`, textContent: 'propose it as a new asset' })
    shown = []; return $('list').replaceChildren(make('p', { className: 'state' }, `Nothing here matches “${q}” yet. Try a shorter word, or `, link, '.'))
  }
  if (sort === 'cat') { shown = parts.flatMap(p => p[1]); $('list').replaceChildren(...ready ? [packs()] : [], ...parts.map(([c, m]) => group(c.title, c.about, m, c.id))) }
  else if (sort === 'new') { const days = [...new Set(hits.map(a => a.added))].sort().reverse().map(d => [d, hits.filter(a => a.added === d)]); shown = days.flatMap(d => d[1]); $('list').replaceChildren(...days.map(([d, m]) => group(day(d), `${count(m.length)} ${m.length > 1 ? 'models' : 'model'}`, m, d))) }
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

const url = (a, v) => address_(data.raw, a, v)
const say = text => { $('v-state').textContent = text }
/** The address holds the name of the asset and, after a wave, its new colours. */
const asked = () => { const [name, code = ''] = decodeURIComponent(location.hash.slice(1)).split('~'); return { name, code } }
function options(select, first, list) { select.replaceChildren(new Option(first, ''), ...list.map(n => new Option(n.replaceAll('_', ' '), n))); select.parentElement.hidden = !list.length }
function facts(a) {
  $('v-facts').replaceChildren(...[
    ['Triangles', view.tri && count(view.tri)], ['File', size(view.hero ? a.hero.files[sharp] : view.bytes)], ['Width', a.size && long(a.size[0])], ['Height', a.size && long(a.size[1])], ['Length', a.size && long(a.size[2])], ['Name', a.name], ['Region', a.region], ['Made by', a.author], ['Added', a.added && day(a.added)]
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
/** The swatches of the open model, and the buttons under them. */
function swatches() {
  const n = list_($('v-swatches'), paint, all, () => viewer.dirty = true, coloured); $('v-paint').hidden = mono || !n.all
  $('v-more').hidden = n.shown === n.all; $('v-more').textContent = `All ${n.all} colours`; $('v-shuffle').hidden = !paint.lively.length; coloured()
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
  $('v-credit').onclick = () => copy($('v-credit'), credit([a], data.hub)); $('v-brief').onclick = () => copy($('v-brief'), brief([a], data)); putter($('v-put'), a, ['Add to basket', 'In the basket'])
  const game = ([name, to]) => make('li', {}, link(name, to)), used = a.used ?? []; $('v-used').hidden = !used.length; $('v-games').replaceChildren(...used.slice(0, 6).map(game)); $('v-rest').hidden = used.length < 7; $('v-rest').open = false; $('v-rest').firstElementChild.textContent = `and ${used.length - 6} more`; $('v-others').replaceChildren(...used.slice(6).map(game))
  if (!$('viewer').open) $('viewer').showModal(); $('viewer').querySelector('aside').scrollTop = 0; $('v-act').hidden = true; load(a, first)
}
function kept() { for (const b of document.querySelectorAll('.put')) b.tell?.(); if (opened) $('v-put').tell() }
function step(by) { const list = shown.length ? shown : data.assets, i = list.findIndex(a => a.name === asked().name); location.replace('#' + list[(i + by + list.length) % list.length].name) }
function route() { if (!data) return; const { name, code } = asked(), a = data.assets.find(a => a.name === name); if (a) open(a, code); else if ($('viewer').open) $('viewer').close() }
$('viewer').addEventListener('close', () => { request++; viewer?.clear(); document.title = 'Asia 3D Assets'; if (data.assets.some(a => a.name === asked().name)) history.replaceState(null, '', location.pathname + location.search) })
$('v-close').onclick = () => $('viewer').close(); $('v-prev').onclick = () => step(-1); $('v-next').onclick = () => step(1)
$('v-wire').onchange = e => viewer?.mesh(e.target.checked); $('v-lid').onchange = e => viewer?.ceiling(e.target.checked); $('v-kerb').onchange = e => viewer?.kerb(e.target.checked); $('v-motion').onchange = e => viewer?.play(e.target.value); $('v-face').onchange = e => viewer?.face(e.target.value)
/** The switches sit in the address, so a link keeps them. */
function address() { const on = [mono && 'mono', only && 'hero', $('sort').value === 'new' && 'new', sent].filter(Boolean).join('&'); history.replaceState(null, '', location.pathname + (on && '?' + on) + location.hash) }
function narrow(on) { only = $('only').checked = on; address(); draw() }
/** Black and white for the whole page. */
function drain(on) {
  mono = on; document.documentElement.classList.toggle('mono', on); $('mono').checked = $('v-mono').checked = on
  address(); viewer?.mono(on); if ($('viewer').open) { links(opened); if (paint) $('v-paint').hidden = on || !paint.parts.length }
}
$('v-more').onclick = () => { all = true; swatches(); $(`paint-${paint.parts[8].id}`)?.focus() }; $('v-shuffle').onclick = () => { paint.reset(); paint.shuffle(); swatches(); viewer.dirty = true }; $('v-original').onclick = () => { paint.reset(); swatches(); viewer.dirty = true; $('v-shuffle').focus() }
$('mono').onchange = $('v-mono').onchange = e => drain(e.target.checked); drain(mono); $('only').checked = only; $('only').onchange = e => narrow(e.target.checked)
$('find').oninput = draw; $('sort').onchange = () => { address(); draw() }; addEventListener('hashchange', route)
addEventListener('keydown', e => { if (e.key === '/' && !$('viewer').open && !/INPUT|SELECT/.test(e.target.tagName)) { e.preventDefault(); $('find').focus() } })
theme($('theme'))
street().catch(console.error)
try { data = await assets(); $('count').textContent = `${count(data.assets.length)} free`; const near = data.assets.filter(a => a.hero).length; if (near) $('heroes').textContent = `${count(near)} of them also come with 8K textures. `; $('only-row').hidden = !near; 
  $('sort').querySelector('[value=new]').hidden = !data.assets.some(a => a.added); if (asks.has('new') && data.assets.some(a => a.added)) $('sort').value = 'new'
  bag = basket(data, kept, now => { sent = now?.id ? `pack=${now.id}` : now && !now.mine ? `models=${now.names.join(',')}` : ''; address() }); draw(); route()
  const p = data.packs.find(p => p.id === asks.get('pack')), names = (asks.get('models') ?? '').split(',').filter(n => data.assets.some(a => a.name === n)); if (!asked().name) { if (p) bag.pack(p); else if (names.length) bag.sent(names) } }
catch (e) { console.error(e); $('list').replaceChildren(make('p', { className: 'state' }, 'The asset list did not load. Reload the page, or open the ', make('a', { href: 'https://github.com/PandhuWibowo/asia-3d-assets/blob/main/CATALOG.md', textContent: 'catalogue on GitHub' }), '.')) }
