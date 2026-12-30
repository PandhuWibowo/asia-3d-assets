#!/usr/bin/env node
// MCP server for Asia 3D Assets: an assistant can search the pack, look at a model, and download it into your project.
// One file without dependencies, for Node.js 20 or newer. It talks over stdin and stdout, reads the catalog from GitHub, and writes only
// inside the folder it was started in, or inside the folder in ASIA_3D_FOLDER.
// How to connect it: https://github.com/PandhuWibowo/asia-3d-assets/wiki/Use-with-an-assistant
import { randomUUID } from 'node:crypto'
import { createWriteStream } from 'node:fs'
import { mkdir, realpath, rename, rm, stat } from 'node:fs/promises'
import { basename, isAbsolute, join, parse, relative, resolve, sep } from 'node:path'
import { createInterface } from 'node:readline'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'

const HUB = 'https://github.com/PandhuWibowo/asia-3d-assets'
const RAW = 'https://raw.githubusercontent.com/PandhuWibowo/asia-3d-assets/main'
const GALLERY = 'https://pandhuwibowo.github.io/asia-3d-assets'
const SERVER = { name: 'asia-3d-assets', title: 'Asia 3D Assets', version: '1.0.0' }
const NEW = '2026-07-28' // from here on there is no handshake: every request carries its version
const OLD = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05']
const KEEP = 3600e3 // ms until the catalog is read again
const INSTRUCTIONS = `Free 3D models of everyday Asia, starting with Indonesia, as GLB files at real size (1 unit = 1 metre, the front faces +Z). Search first, then look at a picture before you choose. Use a lighter version (lod1, lod2) for things far away or on phones. The licence is CC BY 4.0: put the credit line that comes with every asset into the credits of the project.`

// Indonesian words for what the titles say in English
const WORDS = {
  motor: 'motorcycle scooter', mobil: 'mpv pickup angkot suv', sepeda: 'bike', gerobak: 'cart', rumah: 'house joglo', gedung: 'building office tower', toko: 'shop minimarket stall', jalan: 'road', pohon: 'tree palm',
  kursi: 'chair', meja: 'table', orang: 'characters', kepala: 'heads', rambut: 'hair', jaket: 'jacket', helm: 'helmet', sawah: 'paddy rice', padi: 'rice', kelapa: 'coconut', pisang: 'banana', bambu: 'bamboo',
  masjid: 'mosque', gereja: 'church', candi: 'borobudur split_gate', jembatan: 'bridge', pasar: 'market', payung: 'umbrella', polisi: 'police', petani: 'farmer', dokter: 'doctor', lantai: 'floor', kolam: 'pond', air: 'water', kopi: 'coffee', mie: 'noodle', beras: 'rice sack', pos: 'post guard', tiang: 'pole', lampu: 'light lamp', wayang: 'wayang', gamelan: 'gamelan',
}

let kept = { at: 0, assets: [] }
async function get(url) {
  const r = await fetch(url, { signal: AbortSignal.timeout(30e3) })
  if (!r.ok) throw new Error(`${basename(new URL(url).pathname)} could not be loaded (${r.status})`)
  return r
}
async function catalog() {
  if (Date.now() - kept.at > KEEP) {
    try { kept = { at: Date.now(), assets: await (await get(`${RAW}/assets/catalog.json`)).json() } } catch (e) { if (!kept.assets.length) throw e }
  }
  return kept.assets
}
async function find(name) {
  const assets = await catalog(), a = assets.find(a => a.name === name)
  if (a) return a
  const near = search(assets, String(name).replaceAll('_', ' ')).slice(0, 5).map(a => a.name)
  throw new Error(`There is no asset "${name}".${near.length ? ` Did you mean ${near.join(', ')}?` : ' Use search_assets to find its name.'}`)
}

function search(assets, query) {
  const words = query.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean)
  if (!words.length) return assets
  const scored = assets.map(a => {
    const split = t => t.replaceAll('_', ' ').toLowerCase().split(/[^\p{L}\p{N}]+/u), title = split(`${a.name} ${a.title}`), rest = split(`${a.category} ${a.style ?? ''} ${(a.parts ?? []).join(' ')}`)
    let score = 0, hits = 0
    for (const w of words) {
      const forms = [w, w.replace(/s$/, ''), ...(Object.hasOwn(WORDS, w) ? WORDS[w].split(' ') : [])].filter(f => f.length > 1)
      const s = forms.some(f => title.includes(f)) ? 4 : forms.some(f => title.some(t => t.startsWith(f))) ? 3 : forms.some(f => rest.some(t => t.startsWith(f))) ? 1 : 0
      score += s; hits += s > 0
    }
    return { a, score, all: hits === words.length }
  })
  const whole = scored.some(s => s.all) // models that fit every word; if there are none, those that fit some of them
  const part = s => s.a.category === 'parts' // whole things first: "motor" means the motorcycle before its spare parts
  return scored.filter(s => whole ? s.all : s.score).sort((x, y) => y.score - x.score || part(x) - part(y) || x.a.name.localeCompare(y.a.name)).map(s => s.a)
}

const megabytes = n => `${(n / 1e6).toFixed(n < 1e6 ? 2 : 1)} MB`
const size = a => a.size_m ? { length: a.size_m.length, width: a.size_m.width, height: a.size_m.height } : undefined
function versions(a) {
  const v = {}
  for (const [key, end, triangles] of [['full', '', a.triangles], ['lod1', '_lod1', a.triangles_lod1], ['lod2', '_lod2', a.triangles_lod2]]) {
    const file = `${a.name}${end}.glb`, bytes = a.files?.[file]
    if (bytes) v[key] = { triangles, bytes, url: `${RAW}/${a.folder}/${file}` }
  }
  if (a.hero?.url.startsWith(`${HUB}/releases/download/`)) for (const [key, bytes] of Object.entries(a.hero.files)) v[`hero_${key}`] = { triangles: a.hero.triangles, bytes, url: a.hero.url.replace('{size}', key) }
  return v
}
/** The same line as the button in the gallery copies. */
function credit(a) {
  const line = [`"${a.title}" from Asia 3D Assets by PandhuWibowo${a.author ? ` and ${a.author}` : ''}, ${HUB}, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).`]
  if (a.location) line.push('Outlines and position from OpenStreetMap contributors, ODbL.')
  if (a.based_on?.includes('Rocketbox')) line.push('Contains parts of Microsoft Rocketbox, MIT (see LICENSE-Rocketbox.txt).')
  const face = a.hero && ['heads', 'characters'].includes(a.category)
  if (face) line.push('The hero version contains the face shape of ICT-FaceKit, MIT (see LICENSE-ICT-FaceKit.txt).')
  const notices = [a.based_on?.includes('Rocketbox') && 'LICENSE-Rocketbox.txt', face && 'LICENSE-ICT-FaceKit.txt'].filter(Boolean).map(f => `${RAW}/${f}`)
  return { line: line.join(' '), ...(notices.length === 1 && { include_this_notice: notices[0] }), ...(notices.length > 1 && { include_these_notices: notices }) }
}
const brief = a => ({ name: a.name, title: a.title, category: a.category, size_m: size(a), triangles: a.triangles, hero: Boolean(a.hero), animated: Boolean(a.motion) })

/** The place for a file: inside the folder of the project, also when a link on the way leads elsewhere. */
async function place(folder) {
  const root = await realpath(process.env.ASIA_3D_FOLDER || process.cwd()), to = resolve(root, folder)
  if (root === parse(root).root) throw new Error('This server was started outside of a project. Set ASIA_3D_FOLDER in its settings to the folder that may hold the models.')
  const inside = p => { const r = relative(root, p); return r !== '..' && !r.startsWith(`..${sep}`) && !isAbsolute(r) }
  if (!inside(to)) throw new Error(`"${folder}" lies outside of ${root}. Choose a folder inside of it.`)
  let known = to
  while (!(await stat(known).catch(() => null))) known = resolve(known, '..')
  if (!inside(await realpath(known))) throw new Error(`"${folder}" leads outside of ${root}.`)
  await mkdir(to, { recursive: true })
  return to
}
async function download(url, path, bytes) {
  const part = `${path}.${randomUUID()}.part`
  try {
    const r = await fetch(url, { signal: AbortSignal.timeout(30 * 60e3) })
    if (!r.ok) throw new Error(`${basename(path)} could not be loaded (${r.status})`)
    await pipeline(Readable.fromWeb(r.body), createWriteStream(part, { flags: 'wx' }))
    const got = (await stat(part)).size
    if (got !== bytes) throw new Error(`${basename(path)} came incomplete: ${got} of ${bytes} bytes. Try again.`)
    await rename(part, path)
  } finally { await rm(part, { force: true }) }
}

const text = o => ({ type: 'text', text: typeof o === 'string' ? o : JSON.stringify(o, null, 1) })
const NAME = { type: 'string', description: 'The name of the asset, for example "angkot"' }
const READ = { readOnlyHint: true, openWorldHint: true }
const TOOLS = [
  {
    name: 'search_assets', title: 'Search the pack', annotations: READ,
    description: 'Find 3D models by words in English or Indonesian, by category, or by weight. Without words it lists everything.',
    inputSchema: {
      type: 'object', additionalProperties: false,
      properties: {
        query: { type: 'string', description: 'Words such as "food stall", "motor", or "joglo"' },
        category: { type: 'string', description: 'Only this category; list_categories has them all' },
        max_triangles: { type: 'integer', minimum: 1, description: 'Only models that have a version with at most this many triangles' },
        hero: { type: 'boolean', description: 'Only models with a hero version, for pictures from close by' },
        limit: { type: 'integer', minimum: 1, maximum: 100, default: 20 },
      },
    },
    async run({ query = '', category, max_triangles, hero, limit = 20 }) {
      let found = search(await catalog(), query)
      if (category) found = found.filter(a => a.category === category.toLowerCase())
      if (max_triangles) found = found.filter(a => Math.min(...[a.triangles, a.triangles_lod1, a.triangles_lod2].filter(Boolean)) <= max_triangles)
      if (hero) found = found.filter(a => a.hero)
      return [text({ found: found.length, assets: found.slice(0, limit).map(brief) })]
    },
  },
  {
    name: 'list_categories', title: 'List the categories', annotations: READ,
    description: 'The categories of the pack, with the number of models in each.',
    inputSchema: { type: 'object', additionalProperties: false, properties: {} },
    async run() { const n = {}; for (const a of await catalog()) n[a.category] = (n[a.category] ?? 0) + 1; return [text(n)] },
  },
  {
    name: 'get_asset', title: 'Details of an asset', annotations: READ,
    description: 'Everything about one model: real size, parts that can move, all versions with their weight and address, and the credit line.',
    inputSchema: { type: 'object', additionalProperties: false, required: ['name'], properties: { name: NAME } },
    async run({ name }) {
      const a = await find(name), { files, hero, folder, ...rest } = a
      return [text({ ...rest, versions: versions(a), gallery: `${GALLERY}/#${a.name}`, folder: `${HUB}/tree/main/${folder}`, credit: credit(a) })]
    },
  },
  {
    name: 'show_asset', title: 'Look at an asset', annotations: READ,
    description: 'A small picture of one model.',
    inputSchema: { type: 'object', additionalProperties: false, required: ['name'], properties: { name: NAME } },
    async run({ name }) {
      const a = await find(name), r = await get(`${GALLERY}/thumbs/${a.name}.webp`)
      return [{ type: 'image', data: Buffer.from(await r.arrayBuffer()).toString('base64'), mimeType: 'image/webp' }, text(`${a.title}. Turn it around at ${GALLERY}/#${a.name}`)]
    },
  },
  {
    name: 'download_asset', title: 'Download an asset', annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: true, openWorldHint: true },
    description: 'Save one version of a model as a GLB file into a folder of the project. Hero versions can be hundreds of megabytes; get_asset says how large each one is. An existing file with the same name and another size is not replaced unless overwrite is true.',
    inputSchema: {
      type: 'object', additionalProperties: false, required: ['name'],
      properties: {
        name: NAME,
        version: { type: 'string', enum: ['full', 'lod1', 'lod2', 'hero_1k', 'hero_2k', 'hero_4k', 'hero_8k'], default: 'full' },
        folder: { type: 'string', default: 'assets/asia-3d', description: 'Where to save it, inside the project' },
        overwrite: { type: 'boolean', default: false },
      },
    },
    async run({ name, version = 'full', folder = 'assets/asia-3d', overwrite = false }) {
      const a = await find(name), all = versions(a), v = all[version]
      if (!v) throw new Error(`"${name}" has no version "${version}". It has: ${Object.keys(all).join(', ')}.`)
      const path = join(await place(folder), basename(new URL(v.url).pathname)), there = await stat(path).catch(() => null)
      if (there && there.size !== v.bytes && !overwrite) throw new Error(`${path} exists and is different. Set overwrite to true to replace it.`)
      if (there?.size !== v.bytes) await download(v.url, path, v.bytes)
      return [text({ saved: path, size: megabytes(v.bytes), triangles: v.triangles, already_there: there?.size === v.bytes, credit: credit(a) })]
    },
  },
]

/** Says what is wrong with the arguments, or nothing. Covers what the schemas above use. */
function wrong(schema, args) {
  if (typeof args !== 'object' || args === null || Array.isArray(args)) return 'the arguments have to be an object'
  for (const k of schema.required ?? []) if (args[k] === undefined) return `"${k}" is missing`
  for (const [k, v] of Object.entries(args)) {
    const p = Object.hasOwn(schema.properties, k) ? schema.properties[k] : null
    if (!p) return `"${k}" is not known; there is ${Object.keys(schema.properties).join(', ') || 'nothing to set'}`
    if (p.type === 'integer' ? !Number.isInteger(v) : typeof v !== p.type) return `"${k}" has to be of type ${p.type}`
    if (p.enum && !p.enum.includes(v)) return `"${k}" has to be one of ${p.enum.join(', ')}`
    if (v < p.minimum || v > p.maximum) return `"${k}" has to be between ${p.minimum} and ${p.maximum ?? 'any number'}`
  }
}

class Refused extends Error { constructor(code, message, data) { super(message); this.code = code; this.data = data } }
const meta = { _meta: { 'io.modelcontextprotocol/serverInfo': SERVER } }, lasting = { ttlMs: KEEP, cacheScope: 'public' }
async function answer(method, params = {}) {
  const version = params._meta?.['io.modelcontextprotocol/protocolVersion']
  if (version !== undefined && version !== NEW && !OLD.includes(version)) throw new Refused(-32022, 'Unsupported protocol version', { supported: [NEW, ...OLD], requested: version })
  switch (method) {
    case 'server/discover': return { resultType: 'complete', supportedVersions: [NEW], capabilities: { tools: {} }, instructions: INSTRUCTIONS, ...lasting, ...meta }
    case 'initialize': return { protocolVersion: OLD.includes(params.protocolVersion) ? params.protocolVersion : OLD[0], capabilities: { tools: {} }, serverInfo: SERVER, instructions: INSTRUCTIONS }
    case 'ping': if (version === NEW) break; return {}
    case 'tools/list': return { resultType: 'complete', tools: TOOLS.map(({ run, ...t }) => t), ...lasting, ...meta }
    case 'tools/call': {
      const tool = TOOLS.find(t => t.name === params.name), args = params.arguments ?? {}
      if (!tool) throw new Refused(-32602, `Unknown tool: ${params.name}`)
      const problem = wrong(tool.inputSchema, args)
      try {
        if (problem) throw new Error(problem)
        return { resultType: 'complete', content: await tool.run(args), isError: false, ...meta }
      } catch (e) { return { resultType: 'complete', content: [text(e.message)], isError: true, ...meta } }
    }
  }
  throw new Refused(-32601, `Method not found: ${method}`)
}

const cancelled = new Set(), busy = new Set()
const send = m => process.stdout.write(JSON.stringify({ jsonrpc: '2.0', ...m }) + '\n')
async function handle(line) {
  let m
  try { m = JSON.parse(line) } catch { return send({ id: null, error: { code: -32700, message: 'Parse error' } }) }
  if (typeof m?.method !== 'string') return m?.id !== undefined && !('result' in m) && !('error' in m) ? send({ id: m.id, error: { code: -32600, message: 'Invalid request' } }) : undefined
  if (m.id === undefined) { if (m.method === 'notifications/cancelled' && busy.has(m.params?.requestId)) cancelled.add(m.params.requestId); return }
  busy.add(m.id)
  let reply
  try { reply = { id: m.id, result: await answer(m.method, m.params) } } catch (e) { reply = { id: m.id, error: { code: e.code ?? -32603, message: e.message, ...(e.data && { data: e.data }) } } }
  busy.delete(m.id)
  if (!cancelled.delete(m.id)) send(reply)
}
const lines = createInterface({ input: process.stdin }), work = new Set()
lines.on('line', line => { if (line.trim()) { const p = handle(line).finally(() => work.delete(p)); work.add(p) } })
lines.on('close', async () => { await Promise.allSettled(work); process.exit(0) })
