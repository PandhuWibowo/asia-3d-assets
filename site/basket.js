// The basket of the gallery: several models in one ZIP with their credits, ready-made packs, and a text that tells an assistant how to use a model.
import { $, make, count, size, long, url, credit, copy } from './common.js'
const SIZES = ['8k', '4k', '2k', '1k'], MUCH = 400e6

// ---------------------------------------------------------------- the ZIP file
const TABLE = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n })
export function crc(bytes) { let c = -1; for (let i = 0; i < bytes.length; i++) c = c >>> 8 ^ TABLE[(c ^ bytes[i]) & 255]; return ~c >>> 0 }
/** A block of numbers, low byte first. list = [place, number, 4 for a long one]. */
const block = (length, list) => { const v = new DataView(new ArrayBuffer(length)); for (const [at, n, wide] of list) wide ? v.setUint32(at, n, true) : v.setUint16(at, n, true); return new Uint8Array(v.buffer) }
/** The pieces of a ZIP file, for a Blob. files = [{ name, data: Uint8Array }]. Nothing is pressed: the models have already arrived, so a smaller file would only cost time. */
export function zip(files, now = new Date()) {
  const time = now.getHours() << 11 | now.getMinutes() << 5 | now.getSeconds() >> 1, day = now.getFullYear() - 1980 << 9 | now.getMonth() + 1 << 5 | now.getDate(), out = [], index = []; let at = 0
  for (const { name, data } of files) {
    const word = new TextEncoder().encode(name), sum = crc(data), n = data.length, same = k => [[k, 20], [k + 2, 0x800], [k + 6, time], [k + 8, day], [k + 10, sum, 4], [k + 14, n, 4], [k + 18, n, 4], [k + 22, word.length]]
    out.push(block(30, [[0, 0x04034b50, 4], ...same(4)]), word, data); index.push(block(46, [[0, 0x02014b50, 4], [4, 20], ...same(6), [42, at, 4]]), word); at += 30 + word.length + n
  }
  const long = index.reduce((n, b) => n + b.length, 0); return [...out, ...index, block(22, [[0, 0x06054b50, 4], [8, files.length], [10, files.length], [12, long, 4], [16, at, 4]])]
}

// ---------------------------------------------------------------- words that go with the models
/** CREDITS.txt: the line to copy first, then every model with what else has to be said about it. */
export function credits(list, data) {
  return `${credit(list, data.hub)}

This line belongs where people can see it, for example on the credits screen of your game or in the description of your video. If you changed a model, add the word "modified".

The models in this file:

${list.map(a => [`${a.title}${a.author ? `, by ${a.author}` : ''}`, `  ${data.home}#${a.name}`, a.also && `  ${a.also}`, a.notes && `  ${a.notes}`].filter(Boolean).join('\n')).join('\n\n')}
`
}
/** What an assistant has to know to put models into a project: addresses, sizes, which way is up, what moves, and the credit. */
export function brief(list, data) {
  const metres = v => `${+v.toFixed(2)} m`, one = a => {
    const [full, ...light] = a.steps, at = s => `${data.raw}/assets/${a.cat}/${a.name}/${s.file}`, weigh = s => `${s.tri ? `${count(s.tri)} triangles, ` : ''}${size(s.bytes)}`, hero = a.hero && SIZES.filter(k => a.hero.files[k])
    return [`${a.title}${a.style ? ` (${a.style})` : ''}`, `- Model: ${at(full)} (${weigh(full)})`, ...light.map((s, i) => `- Lighter version ${i + 1}, for the distance: ${at(s)} (${weigh(s)})`),
      a.size && `- Size: ${metres(a.size[0])} wide, ${metres(a.size[1])} high, ${metres(a.size[2])} long`, a.parts && `- Separate objects inside: ${a.parts.join(', ')}`,
      a.motion && `- Animations: ${a.motion.map(m => a.speed?.[m] > .1 ? `${m} (${a.speed[m]} m/s)` : m).join(', ')}`, a.faces && `- Morph targets of the face: ${a.faces.join(', ')}`,
      hero && `- Only for close views, with larger textures (${hero.map(k => k.toUpperCase()).join(', ')}): ${data.hub}/releases/download/${a.hero.release}/${a.name}_hero_${hero.includes('2k') ? '2k' : hero[0]}.glb (${size(a.hero.files[hero.includes('2k') ? '2k' : hero[0]])}, change 2k in the name for another size)`].filter(Boolean).join('\n')
  }
  const loose = list.some(a => ['heads', 'hair'].includes(a.cat))
  return `Add ${list.length > 1 ? `these ${list.length} 3D models` : 'this 3D model'} to my project.

${list.map(one).join('\n\n')}

About the files
- GLB with PBR materials. They need no special glTF extension to load.
- One unit is one metre and everything is at its real size, so do not scale a model to make it fit. Y is up, the front faces +Z, and the origin is on the ground in the middle.${loose ? '\n- Heads and hair are different: their origin is the head bone, so hair goes on a head without moving it.' : ''}
- Download the files into the project. Do not load them from GitHub while the game runs.
- The licence is CC BY 4.0. Show this line where players can see it, for example on a credits screen:

${credit(list, data.hub)}
`
}

// ---------------------------------------------------------------- the basket on the page
const read = () => { try { return JSON.parse(localStorage.basket ?? '[]') } catch { return [] } }
/** data = what data.json holds. changed(names) runs after every change of the basket, shown(kind, names) when a list opens or closes. */
export function basket(data, changed, shown) {
  const by = new Map(data.assets.map(a => [a.name, a])), known = names => [...new Set(Array.isArray(names) ? names : [])].filter(n => by.has(n)); let mine = known(read()), now, stop
  const weight = (names, light) => names.flatMap(n => by.get(n).steps.slice(0, light ? 3 : 1)).reduce((n, s) => n + s.bytes, 0), many = n => `${count(n)} ${n === 1 ? 'model' : 'models'}`
  function keep(names) { mine = known(names); try { localStorage.basket = JSON.stringify(mine) } catch {} bar(); changed(mine) }
  function bar() { $('b-bar').hidden = !mine.length; document.body.classList.toggle('carrying', !!mine.length); $('b-sum').textContent = `${many(mine.length)} in the basket` }
  const list = () => now.names.map(n => by.get(n)), idle = () => { $('b-zip').disabled = !now.names.length; $('b-zip').textContent = `Download ZIP, ${size(weight(now.names, $('b-light').checked))}` }
  function draw() {
    $('b-title').textContent = now.title; $('b-about').textContent = now.names.length ? now.about ?? 'Everything comes in one ZIP file, with the credits written for you.' : 'Nothing in here yet. Press Add on a model, or start with a pack.'
    $('b-list').replaceChildren(...now.names.map(n => {
      const a = by.get(n), gone = make('button', { type: 'button', textContent: 'Remove', ariaLabel: `Remove ${a.title}` }); gone.onclick = () => { const i = now.names.indexOf(n); now.names = now.names.filter(m => m !== n); if (now.mine) keep(now.names); draw(); ($('b-list').children[Math.min(i, now.names.length - 1)]?.querySelector('button') ?? $('b-close')).focus() }
      return make('li', {}, make('img', { src: `thumbs/${n}.webp`, alt: '', loading: 'lazy', width: 540, height: 360 }), make('div', {}, make('a', { href: '#' + n, textContent: a.title, onclick: () => $('bag').close() }), make('small', { textContent: [a.size?.[1] >= .01 && `${long(a.size[1])} tall`, size(weight([n], $('b-light').checked))].filter(Boolean).join(', ') })), gone)
    }))
    const missing = now.names.filter(n => !mine.includes(n)); $('b-other').hidden = now.mine ? !mine.length : !missing.length; $('b-other').textContent = now.mine ? 'Empty the basket' : `Add ${missing.length === now.names.length ? 'all' : missing.length} to my basket`
    $('b-tools').hidden = $('b-row').hidden = !now.names.length; $('b-much').hidden = weight(now.names, $('b-light').checked) < MUCH; if (!stop) idle()
  }
  function open(what) { now = { ...what, names: known(what.names) }; $('b-making').textContent = ''; draw(); if (!$('bag').open) $('bag').showModal(); $('b-list').scrollTop = 0; shown(now) }
  const own = () => open({ title: 'Your basket', names: mine, mine: true })
  /** One file, tried twice. */
  async function get(address, signal) { for (let last = false; ; last = true) try { const r = await fetch(address, { signal }); if (!r.ok) throw new Error(r.status); return new Uint8Array(await r.arrayBuffer()) } catch (e) { if (last || signal.aborted) throw e } }
  async function pack() {
    const models = list(), light = $('b-light').checked, extra = [...new Set(models.flatMap(a => a.also.match(/LICENSE-[\w-]+\.txt/g) ?? []))], end = now.id ?? `${models.length}-models`; stop = new AbortController(); const { signal } = stop
    const jobs = [...models.flatMap(a => a.steps.slice(0, light ? 3 : 1).map(s => ({ name: `${a.name}/${s.file}`, from: url(data.raw, a, s) }))), ...extra.map(f => ({ name: f, from: `${data.raw}/${f}` }))], files = Array(jobs.length); let next = 0, done = 0; $('b-zip').disabled = true; $('b-making').textContent = ''
    const tell = () => $('b-zip').textContent = `Fetching file ${Math.min(done + 1, jobs.length)} of ${jobs.length}`; tell()
    try {
      await Promise.all(Array.from({ length: 4 }, async () => { while (next < jobs.length) { const i = next++; try { files[i] = { name: jobs[i].name, data: await get(jobs[i].from, signal) } } catch (e) { e.file ??= jobs[i].name; throw e } done++; tell() } }))
      const file = new Blob(zip([{ name: 'CREDITS.txt', data: new TextEncoder().encode(credits(models, data)) }, ...files].map(f => ({ ...f, name: `asia-3d-assets/${f.name}` }))), { type: 'application/zip' }), name = `asia-3d-assets-${end}.zip`, a = make('a', { href: URL.createObjectURL(file), download: name })
      document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); $('b-making').textContent = `${name} is in your downloads`
    } catch (e) { if (!signal.aborted) { stop.abort(); console.error(e); $('b-making').textContent = `${e.file ?? 'A file'} did not arrive, so there is no ZIP yet. Check your connection and try again.` } }
    stop = null; if ($('bag').open) idle()
  }
  $('b-open').onclick = own; $('b-close').onclick = () => $('bag').close(); $('b-zip').onclick = pack; $('b-light').onchange = draw
  $('b-brief').onclick = e => copy(e.currentTarget, brief(list(), data)); $('b-credit').onclick = e => copy(e.currentTarget, credit(list(), data.hub))
  $('b-link').onclick = e => copy(e.currentTarget, `${data.home}?${now.id && now.names.length === now.whole ? `pack=${now.id}` : `models=${now.names.join(',')}`}`)
  $('b-other').onclick = () => { if (!now.mine) { keep([...mine, ...now.names]); return own() } keep([]); now.names = []; draw(); $('b-close').focus() }
  $('bag').addEventListener('close', () => { stop?.abort(); shown(null) }); addEventListener('storage', e => { if (e.key === 'basket') { mine = known(read()); bar(); changed(mine); if (now?.mine && $('bag').open) { now.names = mine; draw() } } }); bar()
  return {
    has: n => mine.includes(n), turn: n => keep(mine.includes(n) ? mine.filter(m => m !== n) : [...mine, n]), weight,
    pack: p => open({ id: p.id, title: p.title, about: p.about, names: p.models, whole: p.models.length }), sent: names => open({ title: 'Models for you', about: 'Somebody picked these models and sent you the link.', names })
  }
}
