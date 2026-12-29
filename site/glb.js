// Reads, recolours, joins, and writes GLB files in the browser, without drawing anything. Everything that is not touched stays exactly as it was: shapes, bones, motions, and expressions.
const MAGIC = 0x46546C67, JSON_ = 0x4E4F534A, BIN = 0x004E4942, pad = n => (4 - n % 4) % 4

/** {json, bin} of a GLB file. */
export function read(buffer) {
  const v = new DataView(buffer); if (v.byteLength < 20 || v.getUint32(0, true) !== MAGIC) throw new Error('This is not a GLB file'); let at = 12, json, bin = new Uint8Array(0)
  while (at + 8 <= v.byteLength) { const long = v.getUint32(at, true), kind = v.getUint32(at + 4, true), part = new Uint8Array(buffer, at + 8, long); if (kind === JSON_) json = JSON.parse(new TextDecoder().decode(part)); else if (kind === BIN) bin = part; at += 8 + long }
  return { json, bin }
}
/** The parts of a GLB file, ready for a Blob. bins = one or more pieces of binary data that follow each other. */
export function write(json, bins) {
  bins = [bins].flat(); const long = bins.reduce((n, b) => n + b.length, 0); if (long) json = { ...json, buffers: [{ byteLength: long }] }
  let text = new TextEncoder().encode(JSON.stringify(json)); const full = new Uint8Array(text.length + pad(text.length)).fill(32); full.set(text); text = full
  const head = new DataView(new ArrayBuffer(20)), tail = new DataView(new ArrayBuffer(8)), end = pad(long); [MAGIC, 2, 20 + text.length + (long ? 8 + long + end : 0), text.length, JSON_].forEach((n, i) => head.setUint32(i * 4, n, true)); tail.setUint32(0, long + end, true); tail.setUint32(4, BIN, true)
  return long ? [head, text, tail, ...bins, new Uint8Array(end)] : [head, text]
}
export const blob = (json, bins) => new Blob(write(json, bins), { type: 'model/gltf-binary' })

/** Calls f with every reference to a texture in a material, also the ones inside extensions. */
function slots(o, f) { for (const [k, v] of Object.entries(o ?? {})) if (v && typeof v === 'object') { if (/Texture$/.test(k) && Number.isInteger(v.index)) f(v, k); slots(v, f) } }
const source = t => t.extensions?.EXT_texture_webp?.source ?? t.extensions?.KHR_texture_basisu?.source ?? t.source

/** Bytes and type of the picture that a material shows as its colour, or null. */
export function picture({ json, bin }, material) {
  const at = json.materials?.find(m => m.name === material)?.pbrMetallicRoughness?.baseColorTexture; if (!at) return null
  const i = json.images[source(json.textures[at.index])], v = json.bufferViews[i.bufferView]; return { data: bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength), type: i.mimeType }
}
/** Gives materials new colours. changes = {name of the material: {factor: [r, g, b] linear, glow: [r, g, b] linear, picture: {data, type}}}; whatever is left out stays. */
export function recolour(file, changes) {
  const json = structuredClone(file.json), bins = [file.bin]; let long = file.bin.length
  const add = data => { const gap = pad(long); if (gap) bins.push(new Uint8Array(gap)); json.bufferViews.push({ buffer: 0, byteOffset: long + gap, byteLength: data.length }); bins.push(data); long += gap + data.length; return json.bufferViews.length - 1 }
  for (const m of json.materials ?? []) {
    const c = changes[m.name]; if (!c) continue; const p = m.pbrMetallicRoughness ??= {}
    if (c.factor) p.baseColorFactor = [...c.factor, p.baseColorFactor?.[3] ?? 1]
    if (c.glow) m.emissiveFactor = c.glow
    if (c.picture) { const was = json.textures[p.baseColorTexture.index], glows = m.emissiveTexture && source(json.textures[m.emissiveTexture.index]) === source(was), leaf = m.extensions?.KHR_materials_diffuse_transmission; json.images.push({ name: `${m.name}_new`, mimeType: c.picture.type, bufferView: add(c.picture.data) }); const now = { source: json.images.length - 1 }, web = c.picture.type === 'image/webp'; json.textures.push({ ...was.sampler === undefined ? {} : { sampler: was.sampler }, ...web ? { extensions: { EXT_texture_webp: now } } : now }); p.baseColorTexture = { ...p.baseColorTexture, index: json.textures.length - 1 }; if (glows) m.emissiveTexture = { ...m.emissiveTexture, index: json.textures.length - 1 }; if (leaf?.diffuseTransmissionColorTexture) leaf.diffuseTransmissionColorTexture.index = json.textures.length - 1 }
  }
  return tidy(json, bins)
}
/** Leaves out pictures that nothing shows any more, with their bytes. */
function tidy(json, bins) {
  const seen = new Set(); for (const m of json.materials ?? []) slots(m, t => seen.add(t.index)); const keep = (json.textures ?? []).map((_, i) => i).filter(i => seen.has(i)); if (keep.length === (json.textures ?? []).length) return { json, bin: join_(bins) }
  const images = [...new Set(keep.map(i => source(json.textures[i])))], gone = new Set((json.images ?? []).filter((_, i) => !images.includes(i)).map(i => i.bufferView)), all = join_(bins)
  for (const m of json.materials) slots(m, t => t.index = keep.indexOf(t.index)); json.textures = keep.map(i => { const t = json.textures[i]; for (const x of [t, ...Object.values(t.extensions ?? {})]) if (x.source !== undefined) x.source = images.indexOf(x.source); return t }); json.images = images.map(i => json.images[i])
  for (const a of json.accessors ?? []) gone.delete(a.bufferView); const parts = [], views = []; let long = 0; const place = json.bufferViews.map((v, i) => { if (gone.has(i)) return -1; const gap = pad(long); if (gap) parts.push(new Uint8Array(gap)); const from = v.byteOffset ?? 0; parts.push(all.subarray(from, from + v.byteLength)); views.push({ ...v, byteOffset: long + gap }); long += gap + v.byteLength; return views.length - 1 })
  json.bufferViews = views; move(json, i => place[i]); return { json, bin: join_(parts) }
}
/** Gives everything that points at a bufferView its new number. */
function move(json, to) {
  for (const x of [...json.accessors ?? [], ...(json.images ?? []), ...(json.accessors ?? []).flatMap(a => a.sparse ? [a.sparse.indices, a.sparse.values] : []), ...(json.meshes ?? []).flatMap(m => m.primitives.map(p => p.extensions?.KHR_draco_mesh_compression).filter(Boolean))]) if (x.bufferView !== undefined) x.bufferView = to(x.bufferView)
}
function join_(bins) { if (bins.length === 1) return bins[0]; const all = new Uint8Array(bins.reduce((n, b) => n + b.length, 0)); let at = 0; for (const b of bins) { all.set(b, at); at += b.length } return all }

const LISTS = ['accessors', 'bufferViews', 'images', 'samplers', 'textures', 'materials', 'meshes', 'cameras', 'skins', 'nodes', 'animations']
/** One file with several models in it. things = [{file, name, matrix (16 numbers, columns first), key, pose, wears}].
    Things with the same key share shapes and pictures. pose = {name of a node: {rotation, translation, scale}} replaces where the bones rest, still = leave the motions out.
    on = [place in the list of an earlier thing, name of one of its nodes or nothing] hangs this one there. wears = place in the list of the thing whose skeleton this one uses, for clothes; the bones are matched by name.
    credit = text for everybody who has a share in it. */
export function join(things, title = 'Asia 3D Assets', credit = 'CC BY 4.0, Asia 3D Assets by PandhuWibowo') {
  const out = Object.fromEntries(LISTS.map(k => [k, []])), bins = [], once = new Map(), used = new Set(), needed = new Set(), roots = [], at = []; let long = 0, lights
  for (const [n, t] of things.entries()) {
    const { json, bin } = t.file; let base = once.get(t.key ?? t.file)
    if (!base) {
      const gap = pad(long); if (gap) { bins.push(new Uint8Array(gap)); long += gap } base = { bytes: long }; for (const k of LISTS.slice(0, 8)) base[k] = out[k].length; bins.push(bin); long += bin.length; once.set(t.key ?? t.file, base)
      const j = structuredClone(json); for (const v of j.bufferViews ?? []) { v.buffer = 0; v.byteOffset = (v.byteOffset ?? 0) + base.bytes } move(j, i => i + base.bufferViews)
      for (const x of j.textures ?? []) { if (x.sampler !== undefined) x.sampler += base.samplers; for (const y of [x, ...Object.values(x.extensions ?? {})]) if (y.source !== undefined) y.source += base.images }
      for (const m of j.materials ?? []) slots(m, x => x.index += base.textures)
      for (const m of j.meshes ?? []) for (const p of m.primitives) { if (p.indices !== undefined) p.indices += base.accessors; if (p.material !== undefined) p.material += base.materials; for (const a of [p.attributes, ...p.targets ?? []]) for (const k in a) a[k] += base.accessors }
      for (const k of LISTS.slice(0, 8)) out[k].push(...j[k] ?? []); for (const e of json.extensionsUsed ?? []) used.add(e); for (const e of json.extensionsRequired ?? []) needed.add(e)
      if (json.extensions?.KHR_lights_punctual) { lights ??= []; base.lights = lights.length; lights.push(...json.extensions.KHR_lights_punctual.lights) }
    }
    const worn = t.wears === undefined ? null : at[t.wears].names, all = structuredClone(json.nodes ?? []), first = out.nodes.length, nodes = worn ? all.filter(o => o.mesh !== undefined).map(({ children, ...o }) => o) : all, skin = out.skins.length; at.push({ first, names: new Map(nodes.map((o, i) => [o.name, first + i])) })
    for (const o of nodes) { if (o.children) o.children = o.children.map(i => i + first); if (o.mesh !== undefined) o.mesh += base.meshes; if (o.skin !== undefined) o.skin += skin; if (o.camera !== undefined) o.camera += base.cameras; const l = o.extensions?.KHR_lights_punctual; if (l) l.light += base.lights; const p = t.pose?.[o.name]; if (p) { delete o.matrix; Object.assign(o, p) } }
    const bone = i => worn ? worn.get(json.nodes[i].name) ?? at[t.wears].first : i + first
    for (const s of json.skins ?? []) out.skins.push({ ...s, joints: s.joints.map(bone), ...s.inverseBindMatrices === undefined ? {} : { inverseBindMatrices: s.inverseBindMatrices + base.accessors }, ...s.skeleton === undefined ? {} : { skeleton: bone(s.skeleton) } })
    if (!t.still && !worn) for (const a of json.animations ?? []) out.animations.push({ ...a, name: things.length > 1 ? `${t.name}_${a.name}` : a.name, samplers: a.samplers.map(s => ({ ...s, input: s.input + base.accessors, output: s.output + base.accessors })), channels: a.channels.map(c => ({ ...c, target: { ...c.target, node: c.target.node + first } })) })
    out.nodes.push(...nodes); const top = (worn ? nodes.map((_, i) => i) : json.scenes[json.scene ?? 0].nodes).map(i => i + first), still = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    out.nodes.push({ name: t.name, children: top, ...t.matrix && t.matrix.some((v, i) => Math.abs(v - still[i]) > 1e-9) ? { matrix: [...t.matrix] } : {} }); const root = out.nodes.length - 1; at[n].root = root
    if (t.on) { const to = out.nodes[at[t.on[0]].names.get(t.on[1]) ?? at[t.on[0]].root]; (to.children ??= []).push(root) } else roots.push(root)
  }
  const json = { asset: { version: '2.0', generator: 'Asia 3D Assets, mixed in the gallery', copyright: credit }, scene: 0, scenes: [{ name: title, nodes: roots }], ...lights ? { extensions: { KHR_lights_punctual: { lights } } } : {} }
  for (const k of LISTS) if (out[k].length) json[k] = out[k]; if (used.size) json.extensionsUsed = [...used]; if (needed.size) json.extensionsRequired = [...needed]; return { json, bin: join_(bins) }
}
