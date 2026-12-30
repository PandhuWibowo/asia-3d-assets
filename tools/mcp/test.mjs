// Tests the MCP server without the internet: node tools/mcp/test.mjs
// The server starts as a real process and gets the catalog of this copy of the repository; the models themselves are zeros of the right size.
import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { mkdir, mkdtemp, readFile, readdir, realpath, rm, symlink, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'

const HERE = fileURLToPath(new URL('.', import.meta.url)), CATALOG = join(HERE, '../../assets/catalog.json'), NEW = '2026-07-28'
const assets = JSON.parse(await readFile(CATALOG)), work = await realpath(await mkdtemp(join(tmpdir(), 'mcp-'))), project = join(work, 'project')
await mkdir(project); await mkdir(join(work, 'other')); await symlink(join(work, 'other'), join(project, 'link'), 'junction')

// This part runs inside the server, in front of its own code: it answers in place of GitHub
const github = `
import { readFileSync } from 'node:fs'
const catalog = readFileSync(${JSON.stringify(CATALOG)}, 'utf8'), assets = JSON.parse(catalog), raw = 'https://raw.githubusercontent.com/PandhuWibowo/asia-3d-assets/main/', size = new Map()
for (const a of assets) { for (const [f, n] of Object.entries(a.files)) size.set(raw + a.folder + '/' + f, n); for (const [k, n] of Object.entries(a.hero?.files ?? {})) size.set(a.hero.url.replace('{size}', k), Math.min(n, 1000)) }
globalThis.fetch = async url => {
  if (url === raw + 'assets/catalog.json') return new Response(process.env.TEST_NO_CATALOG ? 'gone' : catalog, { status: process.env.TEST_NO_CATALOG ? 503 : 200 })
  if (/^https:\\/\\/pandhuwibowo\\.github\\.io\\/asia-3d-assets\\/thumbs\\/\\w+\\.webp$/.test(url)) return new Response('picture')
  return size.has(url) ? new Response(new Uint8Array(size.get(url))) : new Response('', { status: 404 })
}`

function start(env = {}, cwd = project) {
  const p = spawn(process.execPath, ['--import', `data:text/javascript,${encodeURIComponent(github)}`, join(HERE, 'server.mjs')], { cwd, env: { ...process.env, ASIA_3D_FOLDER: '', ...env }, stdio: ['pipe', 'pipe', 'inherit'] })
  const waiting = new Map(), stray = []; let last = 0
  createInterface({ input: p.stdout }).on('line', l => { const m = JSON.parse(l); waiting.has(m.id) ? waiting.get(m.id)(m) : stray.push(m); waiting.delete(m.id) })
  const say = line => p.stdin.write(line + '\n')
  const ask = (method, params, id = ++last) => new Promise(done => { waiting.set(id, done); say(JSON.stringify({ jsonrpc: '2.0', id, method, params })) })
  return { ask, say, stray, end: () => new Promise(done => { p.on('exit', done); p.stdin.end() }) }
}
const stamp = { _meta: { 'io.modelcontextprotocol/protocolVersion': NEW, 'io.modelcontextprotocol/clientCapabilities': {} } }
const s = start(), call = async (name, args, server = s) => (await server.ask('tools/call', { name, arguments: args, ...stamp })).result
const read = async (name, args, server) => { const r = await call(name, args, server); assert.equal(r.isError, false, r.content[0].text); return JSON.parse(r.content[0].text) }
const refused = async (name, args, words, server) => { const r = await call(name, args, server); assert.equal(r.isError, true, `${name} ${JSON.stringify(args)} should be refused`); assert.match(r.content[0].text, words) }
const find = async args => (await read('search_assets', args)).assets.map(a => a.name)
const tests = {
  async 'one version everywhere'() { const p = JSON.parse(await readFile(join(HERE, 'package.json'))), { version } = (await s.ask('initialize', { protocolVersion: '2025-11-25' })).result.serverInfo; assert.equal(p.version, version); assert.deepEqual(Object.values(p.bin), ['server.mjs']) },
  async 'clients without a handshake'() {
    const d = (await s.ask('server/discover', stamp)).result; assert.deepEqual(d.supportedVersions, [NEW]); assert.equal(d.resultType, 'complete'); assert.ok(d.ttlMs > 0 && d.cacheScope === 'public')
    const t = (await s.ask('tools/list', stamp)).result; assert.equal(t.resultType, 'complete'); assert.ok(t.ttlMs > 0 && t.cacheScope); assert.ok(t.tools.every(t => t.name && t.description && t.inputSchema.type === 'object' && !t.run))
    const e = (await s.ask('tools/list', { _meta: { 'io.modelcontextprotocol/protocolVersion': '1900-01-01' } })).error; assert.equal(e.code, -32022); assert.ok(e.data.supported.includes(NEW)); assert.equal(e.data.requested, '1900-01-01')
    assert.equal((await s.ask('ping', stamp)).error.code, -32601)
  },
  async 'clients with a handshake'() {
    for (const [asked, got] of [['2025-11-25', '2025-11-25'], ['2025-06-18', '2025-06-18'], ['2024-11-05', '2024-11-05'], ['2099-01-01', '2025-11-25']]) { const r = (await s.ask('initialize', { protocolVersion: asked, capabilities: {}, clientInfo: { name: 'test', version: '1' } })).result; assert.equal(r.protocolVersion, got); assert.equal(r.serverInfo.name, 'asia-3d-assets') }
    s.say('{"jsonrpc":"2.0","method":"notifications/initialized"}'); assert.deepEqual((await s.ask('ping')).result, {}); assert.equal((await s.ask('tools/list')).result.tools.length, 5)
  },
  async 'wrong messages'() {
    assert.equal((await s.ask('nothing')).error.code, -32601); assert.equal((await s.ask('tools/call', { name: 'constructor', arguments: {} })).error.code, -32602); assert.equal((await s.ask('tools/call')).error.code, -32602)
    const other = start(); for (const l of ['no json', '{"jsonrpc":"2.0","id":"a"}', '[]', 'null', '5', '{"jsonrpc":"2.0","id":7,"result":{}}', '']) other.say(l)
    assert.equal((await other.ask('ping')).error, undefined); assert.equal(await other.end(), 0); assert.deepEqual(other.stray.map(m => m.error.code), [-32700, -32600])
  },
  async search() {
    assert.equal((await read('search_assets', {})).found, assets.length); assert.equal((await find({ limit: 3 })).length, 3)
    for (const [query, name] of [['angkot', 'angkot'], ['food stall', 'warung'], ['motor', 'underbone_motorcycle'], ['pohon', 'mango_tree'], ['rumah', 'joglo'], ['MASJID', 'istiqlal_mosque']]) if (assets.some(a => a.name === name)) assert.ok((await find({ query })).includes(name), `"${query}" does not find ${name}`)
    assert.deepEqual(await find({ query: 'constructor tostring' }), []); assert.ok((await read('search_assets', { category: 'vehicles', limit: 100 })).assets.every(a => a.category === 'vehicles')); assert.ok((await read('search_assets', { hero: true, limit: 100 })).assets.every(a => a.hero))
    for (const a of (await read('search_assets', { max_triangles: 500, limit: 100 })).assets) { const c = assets.find(c => c.name === a.name); assert.ok([c.triangles, c.triangles_lod1, c.triangles_lod2].some(n => n <= 500)) }
    assert.equal(Object.values(await read('list_categories', {})).reduce((a, b) => a + b), assets.length)
    for (const [args, words] of [[{ limit: 0 }, /between 1 and 100/], [{ limit: '5' }, /type integer/], [{ query: 5 }, /type string/], [{ colour: 'red' }, /not known/], [[], /object/]]) await refused('search_assets', args, words)
  },
  async 'every asset has a version, a place, and a credit'() {
    const all = await Promise.all(assets.map(a => read('get_asset', { name: a.name })))
    for (const [i, d] of all.entries()) {
      const a = assets[i]; assert.ok(d.versions.full.bytes > 0 && d.versions.full.url.endsWith(`/${a.name}.glb`), a.name); if (a.hero) assert.ok(d.versions.hero_1k, a.name)
      assert.ok(d.credit.line.startsWith(`"${a.title}" from Asia 3D Assets by PandhuWibowo`) && d.credit.line.includes('CC BY 4.0')); if (a.author) assert.ok(d.credit.line.includes(` and ${a.author},`)); if (a.location) assert.match(d.credit.line, /OpenStreetMap/); const notices = [d.credit.include_this_notice, ...(d.credit.include_these_notices ?? [])].filter(Boolean); if (['characters', 'heads'].includes(a.category) || a.name.startsWith('ojol_jacket')) assert.ok(notices.length, a.name)
      if (a.category === 'heads' && a.hero) assert.ok(notices.some(n => n.endsWith('LICENSE-ICT-FaceKit.txt')), a.name)
    }
    await refused('get_asset', { name: 'plastic_stol' }, /Did you mean .*plastic_stool/); await refused('get_asset', {}, /"name" is missing/)
    const p = (await call('show_asset', { name: 'becak' })).content[0]; assert.deepEqual([p.type, p.mimeType, Buffer.from(p.data, 'base64').toString()], ['image', 'image/webp', 'picture'])
  },
  async download() {
    const a = assets.find(a => a.name === 'plastic_stool'), args = { name: a.name }, folder = join(project, 'assets/asia-3d')
    const twice = await Promise.all([read('download_asset', args), read('download_asset', args)]); assert.ok(twice.every(d => d.saved === join(folder, 'plastic_stool.glb') && d.credit.line))
    assert.equal((await readFile(join(folder, 'plastic_stool.glb'))).length, a.files['plastic_stool.glb']); assert.equal((await read('download_asset', args)).already_there, true); assert.deepEqual(await readdir(folder), ['plastic_stool.glb'])
    await writeFile(join(folder, 'plastic_stool_lod1.glb'), 'my own work'); await refused('download_asset', { ...args, version: 'lod1' }, /exists and is different/); assert.equal(await readFile(join(folder, 'plastic_stool_lod1.glb'), 'utf8'), 'my own work'); await read('download_asset', { ...args, version: 'lod1', overwrite: true })
    assert.match((await read('download_asset', { ...args, folder: '..models/new' })).saved, /\.\.models/)
    for (const folder of ['..', '../other', join(work, 'other'), 'link', 'link/deeper', 'a/../../other']) await refused('download_asset', { ...args, folder }, /outside of/)
    assert.deepEqual(await readdir(join(work, 'other')), [])
    const hero = assets.find(a => a.hero && Math.min(...Object.values(a.hero.files)) > 1000); await refused('download_asset', { name: hero.name, version: 'hero_1k', folder: 'hero' }, /incomplete/); assert.deepEqual(await readdir(join(project, 'hero')), [])
    const plain = assets.find(a => !a.hero); await refused('download_asset', { name: plain.name, version: 'hero_8k' }, /has no version/); await refused('download_asset', { ...args, version: 'big' }, /one of/)
  },
  async 'the folder in the settings'() {
    const set = start({ ASIA_3D_FOLDER: join(work, 'other') }); assert.equal((await read('download_asset', { name: 'plastic_stool', folder: '.' }, set)).saved, join(work, 'other/plastic_stool.glb')); await set.end()
    const nowhere = start({}, '/'); await refused('download_asset', { name: 'plastic_stool' }, /ASIA_3D_FOLDER/, nowhere); await nowhere.end()
  },
  async 'a cancelled request gets no answer'() {
    const c = start(); c.say(JSON.stringify({ jsonrpc: '2.0', id: 'x', method: 'tools/call', params: { name: 'show_asset', arguments: { name: 'becak' } } })); c.say(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/cancelled', params: { requestId: 'x' } })); await c.ask('ping'); assert.equal(await c.end(), 0); assert.deepEqual(c.stray, [])
  },
  async 'no connection'() { const c = start({ TEST_NO_CATALOG: '1' }); await refused('search_assets', {}, /could not be loaded \(503\)/, c); await c.end() },
}
let bad = 0
try { for (const [name, test] of Object.entries(tests)) try { await test(); console.log(`ok     ${name}`) } catch (e) { bad++; console.log(`ERROR  ${name}: ${e.message.split('\n').slice(0, 6).join(' ')}`) } } finally { await s.end(); await rm(work, { recursive: true, force: true }) }
process.exitCode = bad ? 1 : 0
