// The mixer: puts several models into one scene, in any colours, and makes one GLB file of it. What fits on what is in fit.js, the file is made in glb.js.
import * as THREE from 'three'
import { clone } from 'three/addons/utils/SkeletonUtils.js'
import { Line2 } from 'three/addons/lines/Line2.js'
import { LineGeometry } from 'three/addons/lines/LineGeometry.js'
import { LineMaterial } from 'three/addons/lines/LineMaterial.js'
import { Viewer } from './viewer.js'
import { Paint, plain, save } from './colours.js'
import { read, recolour, join } from './glb.js'
import { place, fixed, helmet, sit, SEATS } from './fit.js'
import { $, make, count, size, long, assets, views, url, theme, swatches } from './common.js'

const V3 = THREE.Vector3, RAD = Math.PI / 180, ALIVE = ['characters', 'heads', 'hair', 'clothing'], BARE = { ojol_rider: 'ojol_rider_no_jacket.glb' }, FIRST = ['becak', 'angkot', 'ojol_rider', 'bakso_cart', 'wooden_table', 'plastic_stool', 'coconut_palm', 'warung', 'downhill_bike']
const EXAMPLES = [['A becak with two people', 'becak:0,0,25;farmer::::0.seat0;balinese_woman::::0.seat1'], ['An ojol rider at work', 'underbone_motorcycle:0,0,20;ojol_rider::::0.seat0;delivery_bag::::0.box'], ['Lunch on plastic stools', 'wooden_table:0,0,0;plastic_stool:-0.35,0.8,180;plastic_stool:0.4,-0.8,0;iced_tea_glass:-0.3,0.1,0,0.75;chili_sauce:0.1,0.05,20,0.75;instant_noodle_cup:0.35,-0.1,0,0.75']]
let data, byName, stage, now = { list: [], chosen: null }, past = [], future = [], run = 0, serial = 1, all = false, framed = false, drag = null
const live = new Map(), files = new Map(), ready = new Map(), world = new THREE.Group(), say = text => { $('v-state').textContent = text }

// ---------------------------------------------------------------- the scene as a list
// An entry is {id, name, label, x, z, y, turn, code, on, slot}: which model and level of detail, metres, degrees, new colours, and what it is on in which place.
// The slot `stand` is a place on top of something, like a glass on a table: x, z, y, and turn then count from the thing below. All other slots have a fixed place, see fit.js.
const entry = id => now.list.find(e => e.id === id), chosen = () => entry(now.chosen), asset = e => byName.get(e.name), wearing = e => now.list.find(o => o.on === e.id && o.slot === 'jacket'), loose = e => !e.on || e.slot === 'stand', base = e => loose(e) ? e : base(entry(e.on)), heading = e => loose(e) ? (e.turn + (e.on ? heading(entry(e.on)) : 0)) % 360 : heading(entry(e.on)), family = e => [e, ...now.list.filter(o => o.on === e.id).flatMap(family)]
const view = e => { const list = views(asset(e)), v = list.find(v => v.label === e.label) ?? (list[0].hero || list.length < 2 ? list[0] : list[0].tri > 60000 && list[1] || list[0]); return BARE[e.name] && wearing(e) ? { ...v, file: BARE[e.name], here: false } : v }
const encode = list => list.map(e => [e.name, [e.x, e.z, e.turn, e.y].map(v => +v.toFixed(2)).join().replace(/(,0)$/, ''), e.code, e.label ?? '', e.on ? `${list.findIndex(o => o.id === e.on)}.${e.slot}` : ''].join(':').replace(/:+$/, '')).join(';')
function decode(text) {
  const plain_ = /^(\w+)(?:~(.*))?$/.exec(text); if (plain_) return byName.has(plain_[1]) ? [{ id: serial++, name: plain_[1], x: 0, y: 0, z: 0, turn: 0, code: plain_[2] ?? '' }] : []
  const out = []; for (const one of text.split(';')) { const [name, where = '', code = '', label = '', hang = ''] = one.split(':'), [x, z, turn, y] = where.split(',').map(Number), [i, slot] = hang.split(/\.(.*)/), e = { id: serial++, name, x: x || 0, y: y || 0, z: z || 0, turn: turn || 0, code, label: label || undefined }; if (hang && out[i]) { e.on = out[i].id; e.slot = slot } out.push(byName.has(name) && !(hang && !out[i]) ? e : null) } return out.filter(Boolean)
}
const ordered = list => { const out = [], add = e => { out.push(e); list.filter(o => o.on === e.id).forEach(add) }; list.filter(e => !list.some(o => o.id === e.on)).forEach(e => add(e.on ? { ...e, on: undefined, slot: undefined } : e)); return out }
/** Everything that happens goes through here: a new list, which is remembered, loaded, shown, and written into the address. */
async function go(list, { pick = now.chosen, keep = true, look = false } = {}) {
  const mine = ++run; if (keep) { past.push(now); if (past.length > 200) past.shift(); future = [] } list = ordered(list); now = { list, chosen: list.some(e => e.id === pick) ? pick : null }; address(); panel()
  const failed = []; await Promise.all(list.map(e => file(e).catch(error => { console.error(error); failed.push(e) }))); if (mine !== run) return
  if (failed.length) { now.list = ordered(now.list.filter(e => !failed.includes(e))); address(); say(`${asset(failed[0]).title} did not load. Check your connection, then add it again.`) } else say('')
  show(); panel(); if (look) frame(look === 'if hidden')
}
const change = (e, more, options) => go(now.list.map(o => o.id === e.id ? { ...o, ...more } : o), options)
function step(from, to) { if (!from.length) return; to.push(now); const { list, chosen: pick } = from.pop(); go(list, { pick, keep: false }) }
function address() { history.replaceState(null, '', location.pathname + (now.list.length ? '#' + encode(now.list) : '')) }

// ---------------------------------------------------------------- files
/** A model, once for all of its copies: what the loader made of it, and the bytes for the download. */
function file(e) {
  const a = asset(e), v = view(e), key = v.file; if (!files.has(key)) files.set(key, (async () => {
    say(`Loading ${a.title}`); const r = await fetch(url(data.raw, a, v)); if (!r.ok) throw new Error(`${key}: ${r.status}`); const parts = [], reader = r.body.getReader(); let got = 0; for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); got += value.length; say(`Loading ${a.title}, ${Math.min(99, Math.round(got / v.bytes * 100))}%`) }
    const bytes = await new Blob(parts).arrayBuffer(), gltf = await stage.loader.parseAsync(bytes, ''), rest = {}; gltf.scene.updateMatrixWorld(true); gltf.scene.traverse(b => { if (b.isBone) rest[b.name] = { turn: b.quaternion.clone(), at: b.matrixWorld.clone() } }); const f = { key, gltf, bytes, rest, v }; ready.set(key, f); return f
  })().catch(error => { files.delete(key); throw error })); return files.get(key)
}

// ---------------------------------------------------------------- models in the 3D view
const holder = o => { for (; o; o = o.parent) if (o.userData.id) return live.get(o.userData.id) }
function build(e, f) {
  const node = new THREE.Group(), model = clone(f.gltf.scene), own = new Map(), bones = {}; node.userData.id = e.id; node.add(model); model.traverse(m => {
    if (m.isBone) bones[m.name] = m; if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; if (m.isSkinnedMesh) m.frustumCulled = false
    const mine = x => { if (!own.has(x)) { const c = x.clone(); stage.thin(c); stage.greyable(c); own.set(x, c) } return own.get(x) }; m.material = Array.isArray(m.material) ? m.material.map(mine) : mine(m.material)
  }); const idle = f.gltf.animations.find(c => c.name === 'idle'); if (idle) { const mixer = new THREE.AnimationMixer(model); mixer.clipAction(idle).play(); mixer.setTime(0) }
  const stand = Object.fromEntries(Object.entries(bones).map(([n, b]) => [n, b.quaternion.clone()])); return { id: e.id, f, node, model, bones, stand, code: '' }
}
function drop(t) { for (const o of [...live.values()]) if (o !== t && holder(o.node.parent) === t) o.node.removeFromParent(); t.node.removeFromParent(); t.model.traverse(m => { if (m.isMesh) for (const x of [m.material].flat()) x.dispose(); if (m.isSkinnedMesh) m.skeleton.dispose() }); live.delete(t.id) }
const mount = (a, spot) => { const m = a.mounts.find(m => (m.spot ?? '') === spot) ?? a.mounts[0]; return new THREE.Matrix4().compose(new V3(...m.position), new THREE.Quaternion(...m.rotation), new V3(1, 1, 1)) }
/** Puts a model where its entry says: on the ground, or into its place on another one. */
function settle(e) {
  const t = live.get(e.id), n = t.node, on = e.on && live.get(e.on), put = (parent, m) => { parent.add(n); m.decompose(n.position, n.quaternion, n.scale) }; n.scale.setScalar(1); for (const b in t.bones) t.bones[b].quaternion.copy(t.stand[b])
  if (!on) { world.add(n); n.position.set(e.x, e.y, e.z); n.rotation.set(0, e.turn * RAD, 0) }
  else if (e.slot === 'stand') { on.node.add(n); n.position.set(e.x, e.y, e.z); n.rotation.set(0, e.turn * RAD, 0) }
  else if (e.slot.startsWith('seat')) { on.node.add(n); sit(n, t.bones, t.f.rest, SEATS[on.name][+e.slot.slice(4)]) }
  else if (e.slot === 'helmet') put(on.bones.head ?? on.node, helmet(on.f.rest.head?.at ?? new THREE.Matrix4()))
  else if (e.slot === 'jacket') { put(on.node, new THREE.Matrix4()); for (const b in t.bones) if (on.bones[b]) { t.bones[b].quaternion.copy(on.bones[b].quaternion); t.bones[b].position.copy(on.bones[b].position) } }
  else if (e.slot.startsWith('mount')) { const [, mine, theirs] = e.slot.split('.'); put(on.node, mount(byName.get(on.name), theirs ?? '').invert().multiply(mount(asset(e), mine ?? ''))) }
  else { const { at, turn, size: s } = fixed[e.slot](on.name); on.node.add(n); n.position.set(...at); n.rotation.set(0, turn, 0); n.scale.setScalar(s) }
  t.name = e.name; n.updateWorldMatrix(true, true); t.model.traverse(m => { if (m.isSkinnedMesh) m.boundingBox = m.boundingSphere = null })
}
/** Does something with a model while nothing hangs on its bones. */
function alone(t, act) { const on = [...live.values()].filter(o => o !== t && t.model.getObjectById(o.node.id)).map(o => [o.node, o.node.parent]); on.forEach(([n]) => n.removeFromParent()); const r = act(); on.forEach(([n, p]) => p.add(n)); return r }
/** Shows the colours of an entry. The painter looks at the model once, when it is needed for the first time. */
function tint(e) { const t = live.get(e.id); if (!e.code && !t.code && now.chosen !== e.id) return; t.paint ??= alone(t, () => new Paint(t.model, e.name, stage.gl)); if ((e.code ?? '') !== t.paint.code) t.paint.code = e.code ?? ''; t.code = e.code ?? '' }
function show() {
  for (const t of [...live.values()]) { const e = entry(t.id); if (!e || ready.get(view(e).file) !== t.f) drop(t) }
  for (const e of now.list) { if (!live.has(e.id)) live.set(e.id, build(e, ready.get(view(e).file))); settle(e) } for (const e of now.list) tint(e)
  const box = around(now.list); if (box) { const mid = box.getCenter(new V3()), r = Math.max(box.getSize(new V3()).length() / 2, .1); stage.lit(mid, r, Math.min(0, box.min.y)) } mark(); stage.dirty = true
}
/** The box around a model and everything on it, in the world or as seen from the model itself. */
function boxOf(t, local) { const box = new THREE.Box3(), back = local && t.node.matrixWorld.clone().invert(), b = new THREE.Box3(), m = new THREE.Matrix4(); t.node.updateWorldMatrix(true, true); t.node.traverse(o => { if (!o.isMesh) return; if (o.isSkinnedMesh) { if (!o.boundingBox) o.computeBoundingBox(); b.copy(o.boundingBox) } else { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); b.copy(o.geometry.boundingBox) } box.union(b.applyMatrix4(local ? m.multiplyMatrices(back, o.matrixWorld) : o.matrixWorld)) }); return box }
function around(list) { const box = new THREE.Box3(); for (const e of list) if (live.has(e.id)) box.union(boxOf(live.get(e.id))); return box.isEmpty() ? null : box }
/** Moves the camera so that the whole scene fits, from the side it looks from now. */
function frame(onlyIfHidden) {
  const box = around(now.list); if (!box) return; const c = stage.camera, mid = box.getCenter(new V3()), r = Math.max(box.getSize(new V3()).length() / 2, .1)
  if (onlyIfHidden) { c.updateMatrixWorld(); const p = new V3(), t = chosen() && boxOf(live.get(base(chosen()).id)); let out = !t; for (let i = 0; t && i < 8; i++) { p.set(i & 1 ? t.max.x : t.min.x, i & 2 ? t.max.y : t.min.y, i & 4 ? t.max.z : t.min.z).project(c); out ||= Math.max(Math.abs(p.x), Math.abs(p.y)) > .98 || p.z > 1 } if (!out) return }
  const back = framed ? c.position.clone().sub(stage.orbit.target).normalize() : undefined; framed = true; stage.frame(now.list.filter(e => !e.on && live.has(e.id)).map(e => boxOf(live.get(e.id))), mid, r, back, true); stage.dirty = true
}

// ---------------------------------------------------------------- the ring around the chosen model
const ring = new Line2(new LineGeometry(), new LineMaterial({ color: '#ffc61a', linewidth: 4, worldUnits: false, depthTest: false, transparent: true })), under = new Line2(ring.geometry, new LineMaterial({ color: '#141414', linewidth: 7, depthTest: false, transparent: true })), dot = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: '#ffc61a', depthTest: false, transparent: true })), rim = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: '#141414', depthTest: false, transparent: true })), hoop = new THREE.Group()
ring.geometry.setPositions(Array.from({ length: 97 }, (_, i) => [Math.sin(i / 48 * Math.PI), 0, Math.cos(i / 48 * Math.PI)]).flat()); [under, ring, rim, dot].forEach((o, i) => { o.renderOrder = 10 + i; hoop.add(o) }); ring.frustumCulled = under.frustumCulled = false
function mark() {
  const e = chosen(), t = e && live.get(e.id); hoop.visible = !!t; if (!t) return; const b = boxOf(t, true), r = Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) / 2 + .03, m = t.node.localToWorld(b.getCenter(new V3()).setY(b.min.y)); hoop.position.copy(m); ring.scale.set(r, 1, r); under.scale.copy(ring.scale); hoop.userData.r = r; rim.visible = dot.visible = loose(e); aim(heading(e))
}
function aim(turn) { const { r } = hoop.userData; dot.position.set(Math.sin(turn * RAD) * r, 0, Math.cos(turn * RAD) * r); rim.position.copy(dot.position) }
/** The dot and the lines keep their size on the screen. */
function sized() { const h = stage.canvas.clientHeight || 1; for (const m of [ring, under]) m.material.resolution.set(stage.canvas.clientWidth || 1, h); if (!hoop.visible) return; const p = dot.getWorldPosition(new V3()), k = p.distanceTo(stage.camera.position) * Math.tan(stage.camera.fov / 2 * RAD) * 2 / h; dot.scale.setScalar(k * 7); rim.scale.setScalar(k * 9.5) }

// ---------------------------------------------------------------- moving with the pointer
const flatland = new THREE.Plane(new V3(0, 1, 0), 0), ray = new THREE.Raycaster(), screen = p => { const r = stage.canvas.getBoundingClientRect(), q = p.clone().project(stage.camera); return [(q.x + 1) / 2 * r.width + r.left, (1 - q.y) / 2 * r.height + r.top] }
function shoot(x, y) { const r = stage.canvas.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((x - r.left) / r.width * 2 - 1, 1 - (y - r.top) / r.height * 2), stage.camera); return ray }
const wide = t => { const s = boxOf(t, true).getSize(new V3()); return [Math.max(s.x, s.z), Math.min(s.x, s.z), s.y] }
/** May this one stand on that one? Nobody stands on people, and what is below has to be wide enough. */
const carries = (on, t) => !ALIVE.includes(byName.get(on.name).cat) && wide(on)[1] >= t.wide[0] * (t.wide[0] < 1 ? .5 : .9)
/** Where the foot of a model comes to stand if its screen place is (x, y): {at, on}, on top of something or on the ground. */
function ground(t, x, y) {
  const r = shoot(x, y), skip = new Set(family(entry(t.id)).map(e => e.id)), others = now.list.filter(e => !e.on && !skip.has(e.id) && live.has(e.id)).map(e => live.get(e.id).node), n = new V3()
  for (const h of r.intersectObjects(others, true)) { if (!h.object.isMesh || !h.face) continue; const on = holder(h.object); if (!on || skip.has(on.id)) continue; n.copy(h.face.normal).transformDirection(h.object.matrixWorld); if (n.y > .6 && carries(on, t)) return { at: h.point, on } }
  const p = r.ray.intersectPlane(flatland, n); return p && p.distanceTo(stage.camera.position) < 400 ? { at: p.clone() } : null
}
/** The entry of a model that stands at a place in the world, on top of another one or on the ground. */
function stands({ x, y, z }, turn, on) {
  if (!on) return { on: undefined, slot: undefined, x: +x.toFixed(2), z: +z.toFixed(2), y: Math.abs(y) < .004 ? 0 : +y.toFixed(3), turn: (turn % 360 + 360) % 360 }
  const p = on.node.worldToLocal(new V3(x, y, z)); return { on: on.id, slot: 'stand', x: +p.x.toFixed(3), z: +p.z.toFixed(3), y: +p.y.toFixed(3), turn: ((turn - heading(entry(on.id))) % 360 + 360) % 360 }
}
function press(e) {
  if (!e.isPrimary || e.button || !now.list.length) return; const c = chosen(), touch = e.pointerType !== 'mouse'
  if (c && dot.visible && hoop.visible) { const [x, y] = screen(dot.getWorldPosition(new V3())); if (Math.hypot(e.clientX - x, e.clientY - y) < (touch ? 28 : 15)) drag = { kind: 'turn', id: c.id, turn: heading(c) } }
  if (!drag) { const h = stage.under(e, world), hit = h && holder(h.object); if (hit) { const top = base(entry(hit.id)); if (!touch || c && base(c).id === top.id) { const t = live.get(top.id), [x, y] = screen(t.node.getWorldPosition(new V3())); drag = { kind: 'move', id: top.id, hit: hit.id, off: [e.clientX - x, e.clientY - y] }; t.wide = wide(t) } } }
  if (drag) { drag.from = [e.clientX, e.clientY]; stage.orbit.enabled = false; stage.canvas.setPointerCapture(e.pointerId) }
}
function pull(e) {
  if (!drag || !e.isPrimary) return; if (!drag.moved && Math.hypot(e.clientX - drag.from[0], e.clientY - drag.from[1]) < 5) return; if (!drag.moved && drag.kind === 'move') world.attach(live.get(drag.id).node); drag.moved = true; drag.last = [e.clientX, e.clientY, e.shiftKey]; if (drag.wait) return; const d = drag
  d.wait = requestAnimationFrame(() => {
    d.wait = 0; const t = live.get(d.id), [x, y, shift] = d.last; if (!t) return
    if (d.kind === 'turn') { const p = shoot(x, y).ray.intersectPlane(new THREE.Plane(new V3(0, 1, 0), -hoop.position.y), new V3()); if (!p) return; let a = (Math.atan2(p.x - hoop.position.x, p.z - hoop.position.z) / RAD + 360) % 360; a = Math.round(a / (shift ? 1 : 5)) * (shift ? 1 : 5) % 360; d.turn = a; const e = entry(d.id), own = ((a - heading(e) + e.turn) % 360 + 360) % 360; t.node.rotation.y = own * RAD; aim(a); $('m-turn').value = own; $('m-angle').textContent = `${Math.round(own)}°` }
    else { const g = ground(t, x - d.off[0], y - d.off[1]); if (!g) return; d.to = g; const by = g.at.clone().sub(t.node.position); t.node.position.copy(g.at); if (chosen() && base(chosen()).id === d.id) hoop.position.add(by); else hoop.visible = false }
    stage.dirty = true
  })
}
function release(e) {
  if (!drag || !e.isPrimary) return; const d = drag; drag = null; cancelAnimationFrame(d.wait); stage.orbit.enabled = true; if (!d.moved) return
  const o = entry(d.id); if (!o) return; if (d.kind === 'turn') change(o, { turn: ((d.turn - heading(o) + o.turn) % 360 + 360) % 360 }); else if (!d.to) show(); else change(o, stands(d.to.at, heading(o), d.to.on), { pick: chosen() && base(chosen()).id === d.id ? now.chosen : d.hit })
}

// ---------------------------------------------------------------- adding
const TABLES = ['furniture', 'market', 'interiors'], SMALL = ['products', 'gear', 'interiors', 'instruments', 'parts', 'textiles']
/** The first place next to the chosen model, or next to the middle, where nothing else stands. */
function room(box, skip = new Set()) {
  let c = chosen(); while (c?.on) c = entry(c.on); const gap = Math.min(.5, Math.max(.06, box.getSize(new V3()).length() * .08)), taken = now.list.filter(e => !e.on && live.has(e.id) && !skip.has(e.id)).map(e => boxOf(live.get(e.id))), start = c && live.get(c.id)?.node.position || new V3(), free = (x, z) => taken.every(b => box.max.x + x + gap < b.min.x || box.min.x + x - gap > b.max.x || box.max.z + z + gap < b.min.z || box.min.z + z - gap > b.max.z)
  for (let r = 0; r < 60; r += r < 3 ? .1 : .4) for (let i = 0, n = Math.max(1, Math.ceil(r * 6)); i < n; i++) { const a = (i % 2 ? -1 : 1) * Math.ceil(i / 2) / n * 2 * Math.PI, x = start.x + Math.cos(a) * r, z = start.z + Math.sin(a) * r; if (free(x, z)) return new V3(x, 0, z) } return start.clone().setY(0)
}
/** A free spot on top of a model, where all four corners find the same height: small things on tables, and everything on floors and roads. */
function top(on, box, cat) {
  const b = boxOf(on), s = box.getSize(new V3()), w = b.max.x - b.min.x, d = b.max.z - b.min.z, floor = wide(on)[2] < .2 && Math.max(w, d) > 1, own = byName.get(on.name).cat; if (!floor && !(TABLES.includes(own) && SMALL.includes(cat) && s.y < 1.2)) return null; if (Math.max(s.x, s.z) > Math.min(w, d) * (floor ? .95 : .6)) return null
  const others = now.list.filter(e => e.id !== on.id && live.has(e.id)).map(e => boxOf(live.get(e.id))), down = new V3(0, -1, 0), high = b.max.y + 5, y = (x, z) => { ray.set(new V3(x, high, z), down); const h = ray.intersectObject(on.node, true).find(h => h.object.isMesh && holder(h.object) === on); return h ? h.point.y : -99 }, mid = b.getCenter(new V3()), px = w * .05, pz = d * .08, n = Math.floor((w - s.x) / px / 2), m = Math.floor((d - s.z) / pz / 2), spots = [], end = performance.now() + 500
  for (let i = -n; i <= n; i++) for (let j = -m; j <= m; j++) spots.push([i, j]); spots.sort((p, q) => Math.hypot(p[0] * px, p[1] * pz) - Math.hypot(q[0] * px, q[1] * pz) || q[1] - p[1])
  for (const [i, j] of spots) {
    const x = mid.x + i * px, z = mid.z + j * pz, near = others.filter(o => x + s.x * .58 > o.min.x && x - s.x * .58 < o.max.x && z + s.z * .58 > o.min.z && z - s.z * .58 < o.max.z); if (near.some(o => o.max.y > b.max.y) || performance.now() > end) continue; const h = y(x, z), hx = s.x * .45, hz = s.z * .45; if (h < b.min.y || [[hx, hz], [-hx, hz], [hx, -hz], [-hx, -hz]].some(([p, q]) => Math.abs(y(x + p, z + q) - h) > .012)) continue
    if (near.every(o => o.min.y > h + s.y || o.max.y < h + .01)) return new V3(x, h, z)
  } return null
}
/** Where a model goes on the chosen one: {on, slot, title}, or null. Spare parts of the same thing find their places among each other. */
function fits(a, e = chosen()) {
  if (!e) return null; const on = asset(e), taken = now.list.filter(o => o.on === e.id).map(o => o.slot)
  if (a.mounts && on.mounts && a !== on && !a.inside?.includes(on.name) && !on.inside?.includes(a.name)) { if (!a.mounts.some(m => on.mounts.some(o => o.on === m.on))) return null; const root = base(e), r = asset(root), kin = family(root), theirs = r.mounts?.[0].spot; if (!r.mounts || kin.some(o => a.inside?.includes(o.name))) return null; const free = a.mounts.find(m => !kin.some(o => o.name === a.name && ((o.slot ?? '').split('.')[1] ?? '') === (m.spot ?? ''))); return free && root.name !== a.name ? { on: root.id, slot: ['mount', free.spot ?? '', theirs ?? ''].join('.').replace(/\.+$/, ''), title: free.spot ? `${free.spot[0].toUpperCase()}${free.spot.slice(1)} place` : 'In its place' } : null }
  const p = place(on, a, taken); if (p && !p.full) return { on: e.id, ...p }
  return e.on && !p ? fits(a, entry(e.on)) : null
}
async function add(a) {
  const e = { id: serial++, name: a.name, x: 0, y: 0, z: 0, turn: 0, code: '' }, f = fits(a); if (f) return go([...now.list, { ...e, on: f.on, slot: f.slot }], { pick: f.slot === 'box' || f.slot === 'hair' || f.slot === 'jacket' || f.slot.startsWith('mount') ? now.chosen : e.id, look: 'if hidden' })
  say(`Loading ${a.title}`); let t; try { t = await file(e) } catch (error) { console.error(error); return say(`${a.title} did not load. Check your connection, then add it again.`) }
  const box = new THREE.Box3().setFromObject(t.gltf.scene), c = chosen() && live.get(base(chosen()).id), up = c && top(c, box, a.cat); go([...now.list, { ...e, ...up ? stands(up, heading(entry(c.id)), c) : stands(room(box), 0) }], { pick: up && now.chosen === c.id ? now.chosen : e.id, look: 'if hidden' })
}
function twin(e) {
  const many = family(e), ids = new Map(many.map(o => [o.id, serial++])), t = live.get(e.id), at = t.node.getWorldPosition(new V3()), box = boxOf(t).translate(at.clone().negate()), c = e.slot === 'stand' && live.get(e.on), up = c && top(c, box, asset(e).cat), place_ = up ? stands(up, heading(e), c) : { ...stands(room(box), heading(e)), ...e.on ? {} : { y: e.y } }
  go([...now.list, ...many.map(o => ({ ...o, id: ids.get(o.id), ...o === e ? place_ : { on: ids.get(o.on) } }))], { pick: ids.get(e.id), look: 'if hidden' })
}
/** Takes a model out, with everything that belongs to it. What only stood on it comes down to the ground. */
function gone(e) {
  const out = new Set(), down = new Map(), walk = o => { out.add(o.id); for (const k of now.list) if (k.on === o.id) if (k.slot === 'stand') { const p = live.get(k.id).node.getWorldPosition(new V3()); down.set(k.id, stands(p.setY(0), heading(k))) } else walk(k) }; walk(e)
  go(now.list.filter(o => !out.has(o.id)).map(o => down.has(o.id) ? { ...o, ...down.get(o.id) } : o), { pick: e.on ?? null })
}
/** The spare parts that make up a whole thing. First the largest one that stands in it the way it stands alone, like a frame: all others hang on that one. */
const upright = a => new V3(0, 1, 0).applyQuaternion(new THREE.Quaternion(...a.mounts[0].rotation)).y > .999, spares = name => data.assets.filter(a => !a.inside && a.mounts?.some(m => m.on === name)).sort((p, q) => upright(q) - upright(p) || q.size[0] * q.size[1] * q.size[2] - p.size[0] * p.size[1] * p.size[2])
function apart(e) {
  const [frame_, ...rest] = spares(e.name), m = new THREE.Matrix4().compose(new V3(e.x, e.y, e.z), new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), e.turn * RAD), new V3(1, 1, 1)).multiply(mount(frame_, '')), p = new V3(), q = new THREE.Quaternion(); m.decompose(p, q, new V3()); const f = new V3(0, 0, 1).applyQuaternion(q), id = serial++
  const list = [{ id, name: frame_.name, x: p.x, y: p.y, z: p.z, turn: (Math.atan2(f.x, f.z) / RAD + 360) % 360, code: e.code }, ...rest.flatMap(a => a.mounts.map(m => ({ id: serial++, name: a.name, x: 0, y: 0, z: 0, turn: 0, code: e.code, on: id, slot: ['mount', m.spot ?? ''].join('.').replace(/\.$/, '') })))]; go([...now.list.filter(o => o.id !== e.id && o.on !== e.id), ...list], { pick: id })
}
/** Lays a thing and all its spare parts out on the ground, in rows, with the tall ones behind. */
const kit = e => family(base(e)).filter(o => asset(o).mounts)
function spread(e) {
  const gap = .07, many = kit(e), ids = new Set(family(base(e)).map(o => o.id)), things = many.map(o => { const box = new THREE.Box3().setFromObject(live.get(o.id).f.gltf.scene), s = box.getSize(new V3()), c = box.getCenter(new V3()), side = s.z > s.x; return { o, w: Math.max(s.x, s.z) + gap, d: Math.min(s.x, s.z) + gap, h: s.y, turn: side ? 90 : 0, x: side ? c.z : c.x, z: side ? -c.x : c.z, y: box.min.y } }), most = Math.max(...things.map(t => t.h)), tall = t => t.h > most * .4; things.sort((p, q) => tall(q) - tall(p) || q.d - p.d)
  const wide_ = Math.max(...things.map(t => t.w), Math.sqrt(things.reduce((sum, t) => sum + t.w * t.d, 0)) * 1.4), rows = []; for (const t of things) { let r = rows.find(r => r.w + t.w <= wide_); if (!r) rows.push(r = { w: 0, d: t.d, h: 0, list: [] }); r.list.push(t); r.w += t.w; r.h = Math.max(r.h, t.h) } rows.sort((p, q) => q.h - p.h)
  const deep = rows.reduce((sum, r) => sum + r.d, 0), at = room(new THREE.Box3(new V3(-wide_ / 2, 0, -deep / 2), new V3(wide_ / 2, 1, deep / 2)), ids), to = new Map(); let z = at.z - deep / 2
  for (const r of rows) { let x = at.x - r.w / 2; for (const t of r.list) { to.set(t.o.id, { on: undefined, slot: undefined, x: +(x + t.w / 2 - t.x).toFixed(3), z: +(z + r.d / 2 - t.z).toFixed(3), y: Math.abs(t.y) < .004 ? 0 : +(-t.y).toFixed(3), turn: t.turn }); x += t.w } z += r.d }
  go(now.list.map(o => to.has(o.id) ? { ...o, ...to.get(o.id) } : o), { pick: null, look: true })
}
/** Takes a model off what it hangs on and puts it on the ground next to it. */
function off(e) { change(e, stands(room(new THREE.Box3().setFromObject(live.get(e.id).f.gltf.scene)), heading(e)), { look: 'if hidden' }) }

// ---------------------------------------------------------------- the panel
const row = (a, note, act) => make('button', { type: 'button', id: `pick-${a.name}`, className: 'pick', onclick: act, title: a.title }, make('img', { src: `thumbs/${a.name}.webp`, alt: '', loading: 'lazy', width: 540, height: 360 }), make('b', { textContent: a.title }), ...note ? [make('small', { textContent: note })] : [])
function picks() {
  const words = $('m-find').value.toLowerCase().split(/\s+/).filter(Boolean), cat = $('m-cat').value, title = Object.fromEntries(data.categories.map(c => [c.id, c.title])), hits = data.assets.filter(a => (!cat || a.cat === cat) && words.every(w => [a.name.replaceAll('_', ' '), a.title, a.style, title[a.cat], a.region].join(' ').toLowerCase().includes(w))), c = chosen(), good = c ? hits.map(a => [a, fits(a)]).filter(p => p[1]) : [], used = new Set(good.map(p => p[0]))
  const rest = hits.filter(a => !used.has(a)), first = words.length || cat ? [] : FIRST.map(n => byName.get(n)).filter(a => a && !used.has(a)), list = [...first, ...rest.filter(a => !first.includes(a))], at = $('m-picks').scrollTop
  if (!hits.length) return $('m-picks').replaceChildren(make('p', { textContent: 'No model matches. Try a shorter word, or another category.' }))
  $('m-picks').replaceChildren(...good.length ? [make('h3', { textContent: `Goes with ${asset(c).title}` }), ...good.map(([a, f]) => row(a, f.title, () => add(a))), make('h3', { textContent: 'All others' })] : [], ...list.map(a => row(a, '', () => add(a)))); $('m-picks').scrollTop = good.length && !picks.good ? 0 : at; picks.good = good.length
}
function panel() {
  const e = chosen(), a = e && asset(e), t = e && live.get(e.id), focus = document.activeElement?.id; $('m-start').hidden = now.list.length > 0; $('m-undo').disabled = !past.length; $('m-redo').disabled = !future.length; $('m-one').hidden = !e; $('m-all').hidden = !now.list.length; $('m-save').disabled = !now.list.length
  if (e) {
    const v = view(e), on = e.on && entry(e.on); $('m-title').textContent = a.title; $('m-on').hidden = !on; if (on) { const button = make('button', { type: 'button', textContent: 'Take it off', onclick: () => off(e) }), words = e.slot === 'stand' ? 'Stands on' : e.slot.startsWith('seat') ? `${SEATS[on.name][+e.slot.slice(4)].title} on` : 'Part of'; $('m-on').replaceChildren(make('span', { textContent: `${words}: ${asset(on).title}` }), button) }
    $('v-steps').replaceChildren(make('legend', { textContent: 'Level of detail' }), ...views(a).map(w => make('label', {}, make('input', { type: 'radio', name: 'step', id: `step-${w.label}`, checked: w.label === v.label, onchange: () => change(e, { label: w.label }) }), make('span', { textContent: w.label })))); $('v-steps').hidden = views(a).length < 2
    $('m-place').hidden = !loose(e); $('m-over').textContent = on ? 'Height above it' : 'Height above the ground'; $('m-turn').value = e.turn; $('m-angle').textContent = `${Math.round(e.turn)}°`; $('m-height').value = +e.y.toFixed(2); $('m-down').hidden = !!on || Math.abs(e.y) < .004; $('m-apart').hidden = spares(e.name).length < 3; $('m-lay').hidden = kit(e).length < 3
    if (t && t.id !== panel.id) all = false; if (t) { panel.id = t.id; colours(e, t) } else $('v-paint').hidden = true
  } else panel.id = null
  const names = new Map(), files_ = new Map(); let tri = 0; for (const o of now.list) { const v = view(o); tri += v.tri ?? 0; files_.set(v.file, v.bytes) }
  $('m-list').replaceChildren(...now.list.map(o => { const n = (names.get(o.name) ?? 0) + 1; names.set(o.name, n); let deep = 0; for (let p = o; p.on; p = entry(p.on)) deep++; const b = make('button', { type: 'button', id: `thing-${o.id}`, textContent: asset(o).title + (n > 1 ? ` ${n}` : ''), onclick: () => { pick(o.id); $('m-title').focus() } }); b.style.marginLeft = `${deep}rem`; b.setAttribute('aria-pressed', o.id === now.chosen); return b }))
  $('m-sum').textContent = `${count(tri)} triangles, about ${size([...files_.values()].reduce((s, b) => s + b, 0))}`; picks(); if (focus && document.activeElement?.id !== focus) $(focus)?.focus({ preventScroll: true })
}
function colours(e, t) {
  const p = t.paint; $('v-paint').hidden = !p?.parts.length; if (!p?.parts.length) return; const done = end => { t.code = p.code; $('v-original').hidden = !p.changed.size; if (end) change(entry(e.id), { code: p.code }) }, n = swatches($('v-swatches'), p, all, () => stage.dirty = true, done)
  $('v-more').hidden = n.shown === n.all; $('v-more').textContent = `All ${n.all} colours`; $('v-shuffle').hidden = !p.lively.length; $('v-original').hidden = !p.changed.size
  $('v-more').onclick = () => { all = true; colours(e, t); $(`paint-${p.parts[8].id}`)?.focus() }; $('v-shuffle').onclick = () => { p.reset(); p.shuffle(); done(true) }; $('v-original').onclick = () => { p.reset(); done(true); $('v-shuffle').focus() }
}
/** Chooses a model without a new step in the history. */
function pick(id) { if (now.chosen === id) return; now.chosen = id ?? null; const e = chosen(); if (e && live.has(e.id)) tint(e); mark(); panel(); stage.dirty = true }

// ---------------------------------------------------------------- the file
const plains = new Map(), credit = () => { const used = [...new Set(now.list.map(asset))], people = [...new Set(used.map(a => a.author).filter(Boolean))], also = [...new Set(used.map(a => a.also).filter(Boolean))]; return `Made with Asia 3D Assets by PandhuWibowo${people.length ? ' and ' + people.join(', ') : ''}, ${data.hub}, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/): ${used.map(a => a.title).join(', ')}.${also.length ? ' ' + also.join(' ') : ''}` }
/** The whole scene as one file. People keep their motions while they stand; whoever sits keeps the pose. */
async function scene() {
  const things = [], painted = new Map(), names = new Map(), index = new Map(now.list.map((e, i) => [e.id, i]))
  for (const e of now.list) {
    const t = live.get(e.id), key = `${t.f.key} ${e.code}`; let g = painted.get(key)
    if (!g) { g = plains.get(t.f.key); if (!g) { g = read(t.f.bytes); if (t.f.v.hero) g = await plain(g, t.f.gltf); plains.set(t.f.key, g) } if (e.code && t.paint?.changed.size) g = recolour(g, await t.paint.changes(g)); painted.set(key, g) }
    const n = (names.get(e.name) ?? 0) + 1; names.set(e.name, n); const thing = { file: g, key, name: e.name + (n > 1 ? `_${n}` : ''), matrix: t.node.matrix.toArray() }; t.node.updateMatrix(); thing.matrix = t.node.matrix.toArray(); const on = e.on && live.get(e.on)
    if (Object.keys(t.bones).length && e.slot !== 'jacket') { thing.pose = {}; for (const [b, o] of Object.entries(t.bones)) if (t.f.rest[b] && Math.abs(o.quaternion.dot(t.f.rest[b].turn)) < .999999) thing.pose[b] = { rotation: o.quaternion.toArray() }; thing.still = !!e.slot?.startsWith('seat') }
    if (on) { if (e.slot === 'jacket') thing.wears = index.get(e.on); else thing.on = [index.get(e.on), t.node.parent.isBone ? t.node.parent.name : undefined] } things.push(thing)
  } return join(things, 'Scene', credit())
}
async function download() {
  const b = $('m-save'); b.disabled = true; $('v-making').textContent = 'Making the file'; await new Promise(r => setTimeout(r, 30))
  try { const f = await scene(); save(f, 'my_scene.glb'); $('v-making').textContent = `my_scene.glb is in your downloads, ${size(f.bin.length + JSON.stringify(f.json).length)}` } catch (error) { console.error(error); $('v-making').textContent = 'The file could not be made. Remove the model you added last and try again.' } b.disabled = !now.list.length
}
async function copy(button, text) { const was = button.textContent; try { await navigator.clipboard.writeText(text); button.textContent = 'Copied' } catch { prompt('Copy this:', text) } setTimeout(() => button.textContent = was, 1600) }

// ---------------------------------------------------------------- keys and buttons
function key(e) {
  const typing = /INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && !/range|radio|color/.test(e.target.type), ctrl = e.ctrlKey || e.metaKey, c = chosen(); if (typing) return
  if (ctrl && e.key.toLowerCase() === 'z') { e.preventDefault(); return e.shiftKey ? step(future, past) : step(past, future) } if (ctrl && e.key.toLowerCase() === 'y') { e.preventDefault(); return step(future, past) } if (e.key === '/' ) { e.preventDefault(); return $('m-find').focus() }
  if (!c) return; if (ctrl && e.key.toLowerCase() === 'd') { e.preventDefault(); return twin(c) } if (ctrl) return; if (e.key === 'Escape') return pick(null); if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); return gone(c) } if (e.target !== stage?.canvas) return
  const o = base(c), by = e.shiftKey ? 1 : .1, way = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }[e.key]
  if (way) { const look = Math.round(stage.orbit.getAzimuthalAngle() / (Math.PI / 2)) * Math.PI / 2, [x, z] = way, s = Math.sin(look), k = Math.cos(look); const v = new V3((x * k + z * s) * by, 0, (z * k - x * s) * by).applyAxisAngle(new V3(0, 1, 0), (o.turn - heading(o)) * RAD); e.preventDefault(); e.stopPropagation(); change(o, { x: +(o.x + v.x).toFixed(3), z: +(o.z + v.z).toFixed(3) }) }
  else if (/^[qe]$/i.test(e.key)) change(o, { turn: (o.turn + (e.key.toLowerCase() === 'q' ? 15 : 345)) % 360 }); else if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); change(o, { y: +(o.y + (e.key === 'PageUp' ? .05 : -.05)).toFixed(3) }) }
}
function wire() {
  const area = $('stage'); area.addEventListener('pointerdown', press, { capture: true }); area.addEventListener('pointermove', pull); area.addEventListener('pointerup', release); area.addEventListener('pointercancel', release); stage.onpress = h => { const t = h && holder(h.object); pick(t ? t.id : null) }
  addEventListener('keydown', key, { capture: true }); $('m-find').oninput = $('m-cat').onchange = () => { $('m-picks').scrollTop = 0; picks() }; $('m-undo').onclick = () => step(past, future); $('m-redo').onclick = () => step(future, past)
  $('m-turn').oninput = () => { const e = chosen(), a = +$('m-turn').value; live.get(e.id).node.rotation.y = a * RAD; $('m-angle').textContent = `${a}°`; aim(heading(e) - e.turn + a); stage.dirty = true }; $('m-turn').onchange = () => change(chosen(), { turn: +$('m-turn').value }); $('m-height').onchange = () => change(chosen(), { y: Math.min(60, Math.max(-5, +$('m-height').value || 0)) })
  $('m-down').onclick = () => change(chosen(), { y: 0 }); $('m-twin').onclick = () => twin(chosen()); $('m-gone').onclick = () => gone(chosen()); $('m-apart').onclick = () => apart(chosen()); $('m-lay').onclick = () => spread(chosen()); $('m-look').onclick = () => frame(); $('m-clear').onclick = () => { framed = false; go([], { pick: null }) }; $('m-save').onclick = download; $('m-link').onclick = () => copy($('m-link'), location.href); $('v-credit').onclick = () => copy($('v-credit'), credit())
  addEventListener('hashchange', () => { const text = decodeURIComponent(location.hash.slice(1)); if (text !== encode(now.list)) go(decode(text), { pick: null, look: true }) })
}

// ---------------------------------------------------------------- start
theme($('theme'))
try { data = await assets(); byName = new Map(data.assets.map(a => [a.name, a])); $('m-cat').append(...data.categories.map(c => new Option(c.title, c.id))) } catch (e) { console.error(e); say('The list of models did not load. Check your connection, then reload the page.') }
if (data) {
  try {
    stage = new Viewer($('canvas')); stage.model = world; stage.scene.add(world, hoop); stage.orbit.maxPolarAngle = Math.PI * .495; stage.before = sized; $('m-examples').append(...EXAMPLES.filter(([, code]) => code.split(';').every(o => byName.has(o.split(':')[0]))).map(([title, code]) => make('button', { type: 'button', textContent: title, onclick: () => { framed = false; go(decode(code), { pick: null, look: true }) } }))); wire(); say('')
    const list = decode(decodeURIComponent(location.hash.slice(1))); stage.orbit.target.set(0, .5, 0); stage.camera.position.set(3, 2, 6); if (list.length) await go(list, { pick: list.length === 1 ? list[0].id : null, keep: false, look: true }); else panel()
  } catch (e) { console.error(e); say('The 3D view could not start in this browser.') }
}
