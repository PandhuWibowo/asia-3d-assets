// The people of the town. Every kind of person is one instanced mesh, and the shader moves the bones, so a full market costs a few draws.
import * as THREE from 'three'
import { dice, XS, ZS, ROAD, KERB } from './town.js'
import { reach } from './rider.js'

const RATE = 15, SEEN = 95, PACE = 1.22, { damp, clamp } = THREE.MathUtils
export const WOMEN = ['villager_woman', 'civil_servant_woman', 'javanese_woman', 'shopkeeper'], MEN = ['villager_man', 'melayu_man', 'farmer', 'civil_servant_man']

const HEAD = 'attribute vec4 bone, weight; attribute vec3 pose; uniform highp sampler2D moves;\nmat4 move(float row, float b) { int x = int(b + .5) * 3, y = int(row + .5); vec4 p = texelFetch(moves, ivec2(x, y), 0), q = texelFetch(moves, ivec2(x + 1, y), 0), r = texelFetch(moves, ivec2(x + 2, y), 0); return mat4(p.x, q.x, r.x, 0., p.y, q.y, r.y, 0., p.z, q.z, r.z, 0., p.w, q.w, r.w, 1.); }\nmat4 body() { mat4 m = mat4(0.); for (int i = 0; i < 4; i++) if (weight[i] > 0.) m += weight[i] * (move(pose.x, bone[i]) * (1. - pose.z) + move(pose.y, bone[i]) * pose.z); return m; }\n'
/** Adds the bones to a material of three.js. */
function moving(material, moves) {
  material.onBeforeCompile = s => { s.uniforms.moves = { value: moves }; s.vertexShader = HEAD + s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = mat3(body()) * objectNormal;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = (body() * vec4(transformed, 1.)).xyz;') }
  material.customProgramCacheKey = () => 'crowd'; return material
}
const skinOf = root => { let s; root.traverse(o => { if (o.isSkinnedMesh) s = o }); return s }
/** Every frame of every clip as one row of matrices. */
function bake(root, clips) {
  const skin = skinOf(root), { bones, boneInverses } = skin.skeleton, mixer = new THREE.AnimationMixer(root), rows = [], where = {}, m = new THREE.Matrix4(), home = new THREE.Matrix4()
  for (const c of clips) {
    const n = Math.max(1, Math.round(c.duration * RATE)), act = mixer.clipAction(c); act.play(); where[c.name] = { from: rows.length, n }
    for (let k = 0; k < n; k++) { mixer.setTime(k / RATE); root.updateMatrixWorld(true); home.copy(root.matrixWorld).invert(); const row = new Float32Array(bones.length * 12); bones.forEach((b, i) => { const e = m.multiplyMatrices(home, b.matrixWorld).multiply(boneInverses[i]).elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) row[i * 12 + r * 4 + c] = e[c * 4 + r] }); rows.push(row) }
    act.stop()
  }
  const data = new Float32Array(rows.length * bones.length * 12); rows.forEach((r, i) => data.set(r, i * r.length)); const moves = new THREE.DataTexture(data, bones.length * 3, rows.length, THREE.RGBAFormat, THREE.FloatType); moves.needsUpdate = true; return { skin, moves, where }
}

/** Somebody who sits on a vehicle, frozen: hands and feet reach the points that the vehicle gives. Returns one part like those of flatten(). */
export function seated(root, sit, { seat, hands, feet, knees = [.35, .8, .8] }, hat) {
  const skin = skinOf(root), mixer = new THREE.AnimationMixer(root), was = root.position.clone(), b = {}, v = new THREE.Vector3(), n = new THREE.Vector3(), m = new THREE.Matrix4(), sum = new THREE.Matrix4(); root.traverse(o => { if (o.isBone) b[o.name] = o })
  mixer.clipAction(sit).play(); mixer.update(0); root.position.fromArray(seat); root.updateMatrixWorld(true)
  for (const [s, k] of [[1, 'l'], [-1, 'r']]) { reach(b['upperarm_' + k], b['lowerarm_' + k], b['hand_' + k], v.set(s * hands[0], hands[1], hands[2]).clone(), new THREE.Vector3(s * .75, -.6, -.3)); reach(b['thigh_' + k], b['calf_' + k], b['foot_' + k], v.set(s * feet[0], feet[1], feet[2]).clone(), new THREE.Vector3(s * knees[0], knees[1], knees[2])) }
  root.updateMatrixWorld(true); const g = skin.geometry.clone(), p = g.attributes.position, q = g.attributes.normal, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, { bones, boneInverses } = skin.skeleton, all = bones.map((o, i) => new THREE.Matrix4().multiplyMatrices(o.matrixWorld, boneInverses[i])), pos = new Float32Array(p.count * 3), nor = new Float32Array(p.count * 3)
  for (let i = 0; i < p.count; i++) { sum.elements.fill(0); for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w) all[si.getComponent(i, k)].elements.forEach((e, j) => sum.elements[j] += e * w) } v.fromBufferAttribute(p, i).applyMatrix4(sum).toArray(pos, i * 3); n.fromBufferAttribute(q, i).transformDirection(sum).toArray(nor, i * 3) }
  g.deleteAttribute('skinIndex'); g.deleteAttribute('skinWeight'); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); const head = m.copy(b.head.matrixWorld).clone(); mixer.stopAllAction(); root.position.copy(was); root.updateMatrixWorld(true)
  return { geometry: g, material: new THREE.MeshLambertMaterial({ map: skin.material.map }), head }
}

export class Crowd {
  constructor(models, clips, town) {
    this.town = town; this.group = new THREE.Group(); this.kinds = {}; this.people = []; this.random = dice(77)
    for (const [key, root] of Object.entries(models)) if (skinOf(root) && key !== 'ojol_rider') { const { skin, moves, where } = bake(root, clips[key]), g = new THREE.BufferGeometry(), a = skin.geometry.attributes; g.setIndex(skin.geometry.index); for (const [to, from] of [['position', 'position'], ['normal', 'normal'], ['uv', 'uv'], ['bone', 'skinIndex'], ['weight', 'skinWeight']]) g.setAttribute(to, a[from]); this.kinds[key.replace('_light', '')] = { g, moves, where, map: skin.material.map, all: [] } }
    // The one who sells and those who wait for food; the shift moves them about
    this.cast = { seller: this.add('shopkeeper', 0, 0, 0, 'idle', { on: false }), ...Object.fromEntries([...WOMEN.slice(0, 3), ...MEN].map(k => [k, this.add(k, 0, 0, 0, 'idle', { on: false })])) }; this.fill()
    for (const k of Object.values(this.kinds)) {
      const n = Math.max(1, k.all.length); k.pose = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage); k.g.setAttribute('pose', k.pose); const m = k.mesh = new THREE.InstancedMesh(k.g, moving(new THREE.MeshLambertMaterial({ map: k.map }), k.moves), n)
      m.customDepthMaterial = moving(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), k.moves); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(m)
    }
  }
  add(kind, x, z, turn = 0, clip = 'idle', more = {}) { const p = { kind, x, z, y: this.town.height(x, z), turn, clip, t: this.random() * 9, from: null, fade: 1, on: true, size: .96 + this.random() * .08, aside: new THREE.Vector2(), way: null, face: turn, ...more }; this.people.push(p); this.kinds[kind].all.push(p); return p }
  play(p, clip) { if (p.clip === clip) return; p.from = this.frame(p); p.fade = 0; p.clip = clip; p.t = 0 }
  frame(p) { const c = this.kinds[p.kind].where[p.clip]; return c.from + Math.floor(p.t * RATE) % c.n }
  any(list) { return list[this.random() * list.length | 0] }

  /** Who is where: sellers and buyers, neighbours who talk, ojol riders who wait, and people on the pavements. */
  fill() {
    const { town } = this, all = [...WOMEN, ...MEN], r = this.random, at = (p, x, z) => { const c = Math.cos(p.turn), s = Math.sin(p.turn); return [p.x + x * c + z * s, p.z - x * s + z * c] }, near = (n, f) => town.placed.filter(p => p.name === n).forEach(f)
    near('market_stall', (p, i) => { const { min, max } = town.kinds.market_stall.box, [x, z] = at(p, .3, min.z + .35); this.add(i % 3 ? 'shopkeeper' : 'villager_woman', x, z, p.turn, i % 2 ? 'idle' : 'talk'); for (let k = 0; k < 1 + (i % 2); k++) { const [bx, bz] = at(p, -.8 + k * 1.3 + r() * .4, max.z + .55 + r() * .3); this.add(this.any(all), bx, bz, p.turn + Math.PI + (r() - .5) * .7, r() < .5 ? 'talk' : 'idle') } })
    // Neighbours in front of a house, in twos
    near('kampung_house', (p, i) => { if (i % 4 !== 1) return; const [x, z] = at(p, -1.9, town.kinds.kampung_house.box.max.z - .1), [a, b] = at(p, -.7, town.kinds.kampung_house.box.max.z + .15), t = Math.atan2(a - x, b - z); this.add(this.any(WOMEN), x, z, t, 'talk'); this.add(this.any(all), a, b, t + Math.PI, 'idle') })
    for (const s of town.stands) this.add('ojol_rider', s.x, s.z, s.turn, s.clip)
    this.add('police_officer', XS[1] + 4.7, ZS[1] + 4.7, -.8, 'idle')
    // The pavements
    this.ways = this.pavements(); const long = this.ways.reduce((s, w) => s + w.long, 0); for (const w of this.ways) for (let k = 0, n = w.busy ?? Math.max(1, Math.round(w.long / long * 30)); k < n; k++) this.add(this.any(all), 0, 0, 0, 'walk', { way: w, s: (k + r() * .7) / n * w.long, go: r() < .5 ? 1 : -1, pace: .88 + r() * .24 })
    for (const p of this.people) if (p.way) this.walk(p, 0)
  }
  /** Lines to walk along: around every block, on the far side of the outer streets, and through the market. Each keeps clear of what stands on the pavement. */
  pavements() {
    const h = ROAD / 2, ways = [], add = (corners, closed, offs, busy) => {
      const pts = [], n = corners.length
      for (let i = 0; i < (closed ? n : n - 1); i++) { const a = corners[i], b = corners[(i + 1) % n], long = Math.hypot(b.x - a.x, b.z - a.z), dx = (b.x - a.x) / long, dz = (b.z - a.z) / long; for (let d = 0; d < long; d += .5) { const x = a.x + dx * d, z = a.z + dz * d, off = offs.find(o => !this.town.touch(x - dz * o, z + dx * o, .3)); pts.push(off === undefined ? null : { x: x - dz * off, z: z + dx * off }) } }
      let runs; if (closed && pts.every(Boolean)) runs = [pts]; else { const k = pts.indexOf(null); if (closed && k > 0) pts.push(...pts.splice(0, k)); runs = [[]]; for (const p of pts) p ? runs.at(-1).push(p) : runs.at(-1).length && runs.push([]); closed = false }
      for (const run of runs) { if (run.length < 24) continue; for (let t = 0; t < 4; t++) for (let i = closed ? 0 : 1; i < run.length - (closed ? 0 : 1); i++) { const a = run[(i - 1 + run.length) % run.length], c = run[(i + 1) % run.length], b = run[i], m = { x: (a.x + b.x * 2 + c.x) / 4, z: (a.z + b.z * 2 + c.z) / 4 }; if (!this.town.touch(m.x, m.z, .26)) run[i] = m } const at = [0]; for (let i = 1; i <= run.length - (closed ? 0 : 1); i++) at.push(at[i - 1] + Math.hypot(run[i % run.length].x - run[i - 1].x, run[i % run.length].z - run[i - 1].z)); ways.push({ run, at, closed, long: at.at(-1), busy }) }
    }, box = (x0, x1, z0, z1) => [{ x: x0, z: z0 }, { x: x1, z: z0 }, { x: x1, z: z1 }, { x: x0, z: z1 }], side = [0, -.55, .35, -.8], m = h + 1.15
    for (const i of [0, 1, 2]) for (const j of [0, 1, 2]) add(box(XS[i] + m, XS[i + 1] - m, ZS[j] + m, ZS[j + 1] - m), true, side)
    add([{ x: XS[0], z: ZS[0] - m }, { x: XS[3], z: ZS[0] - m }], false, side.map(o => -o)); add([{ x: XS[0], z: ZS[3] + m }, { x: XS[3], z: ZS[3] + m }], false, side); add([{ x: XS[0] - m, z: ZS[0] }, { x: XS[0] - m, z: ZS[3] }], false, side); add([{ x: XS[3] + m, z: ZS[0] }, { x: XS[3] + m, z: ZS[3] }], false, side.map(o => -o))
    add(box(-23, 23, -5.6, 5.2), true, [0, .6, 1.1, -.6, -1.1], 7); add([{ x: 0, z: -17 }, { x: 0, z: 17 }], false, [1.4, .8, 2, -1], 2); return ways
  }
  walk(p, d) {
    const w = p.way; p.s += d * p.go; if (w.closed) p.s = (p.s % w.long + w.long) % w.long; else if (p.s < 0 || p.s > w.long) { p.go *= -1; p.s = clamp(p.s, 0, w.long) }
    const i = Math.min(w.at.length - 2, p.s / w.long * (w.at.length - 1) | 0); let k = i; while (k > 0 && w.at[k] > p.s) k--; while (k < w.at.length - 2 && w.at[k + 1] < p.s) k++; const a = w.run[k], b = w.run[(k + 1) % w.run.length], t = (p.s - w.at[k]) / (w.at[k + 1] - w.at[k] || 1); p.x = a.x + (b.x - a.x) * t; p.z = a.z + (b.z - a.z) * t; p.face = Math.atan2((b.x - a.x) * p.go, (b.z - a.z) * p.go)
  }
  /** Everybody goes on with what they do, and makes room for the rider. */
  step(dt, rider) {
    const fast = Math.abs(rider.speed ?? 0), dx = Math.sin(rider.heading ?? 0) * Math.sign(rider.speed || 1), dz = Math.cos(rider.heading ?? 0) * Math.sign(rider.speed || 1), tx = new THREE.Vector2()
    for (const p of this.people) {
      if (!p.on) continue; let x = p.x + p.aside.x, z = p.z + p.aside.y; const rx = x - rider.x, rz = z - rider.z, far = rx * rx + rz * rz; tx.set(0, 0); let hurry = 0
      if (far < 200) { const ahead = rx * dx + rz * dz, off = rx * dz - rz * dx, s = Math.sign(off) || 1; if (ahead > -1.4 && ahead < 1.6 + fast * .75 && Math.abs(off) < 1.25) { const need = 1.35 - Math.abs(off); tx.set(p.aside.x + dz * s * need, p.aside.y - dx * s * need); hurry = 1 } else if (far < 9) { tx.copy(p.aside); hurry = .5 } }
      if (p.way && !hurry) this.walk(p, PACE * p.pace * dt); const was = p.aside.length(); p.aside.x = damp(p.aside.x, tx.x, hurry === 1 ? 9 : 2.2, dt); p.aside.y = damp(p.aside.y, tx.y, hurry === 1 ? 9 : 2.2, dt)
      x = p.x + p.aside.x; z = p.z + p.aside.y; if (was > .02 || hurry) { const hit = this.town.touch(x, z, .24); if (hit && p.way) { p.aside.x += hit.x * hit.deep; p.aside.y += hit.z * hit.deep } const gx = p.x + p.aside.x - rider.x, gz = p.z + p.aside.y - rider.z, d = Math.hypot(gx, gz); if (d < .75 && d > .001) { p.aside.x += gx / d * (.75 - d); p.aside.y += gz / d * (.75 - d) } }
      if (p.way) this.play(p, hurry === .5 ? 'idle' : 'walk'); const want = hurry ? Math.atan2(-rx, -rz) : p.face; p.turn += Math.atan2(Math.sin(want - p.turn), Math.cos(want - p.turn)) * (1 - Math.exp(-dt * 7)); p.t += dt * (p.clip === 'walk' ? (p.pace ?? 1) / p.size : 1); p.fade = Math.min(1, p.fade + dt * 4)
    }
  }
  draw(camera) {
    const at = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), s = new THREE.Vector3(), ahead = camera.getWorldDirection(new THREE.Vector3())
    for (const k of Object.values(this.kinds)) {
      let n = 0
      for (const p of k.all) {
        if (!p.on) continue; const x = p.x + p.aside.x, z = p.z + p.aside.y, cx = x - camera.position.x, cz = z - camera.position.z, d = Math.hypot(cx, cz); if (d > SEEN || (d > 9 && cx * ahead.x + cz * ahead.z < 0)) continue
        k.mesh.setMatrixAt(n, at.compose(v.set(x, this.town.height(x, z) + (p.up ?? 0), z), q.setFromAxisAngle(up, p.turn), s.setScalar(p.size))); const c = k.where[p.clip], f = p.t * RATE % c.n, i = Math.floor(f); p.fade < 1 && p.from !== null ? k.pose.setXYZ(n, p.from, c.from + i, p.fade) : k.pose.setXYZ(n, c.from + i, c.from + (i + 1) % c.n, f - i); n++
      }
      k.mesh.count = n; k.mesh.visible = n > 0; k.mesh.instanceMatrix.needsUpdate = k.pose.needsUpdate = true
    }
  }
}
