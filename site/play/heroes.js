// Heroes: the finest versions of some models, with many more triangles and with pictures for bumps, roughness, and metal.
// The game starts without them. They arrive one by one, what looks largest first, and near the camera they take the place of the light models.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { many, split, signs, PAINTED } from './town.js'
import { Squeeze } from './squeeze.js'

const FADE = .35, SOON = 45, ROOM = 40, { clamp } = THREE.MathUtils, VIEW = new THREE.Frustum(), BALL = new THREE.Sphere(), MID = new THREE.Vector3(), AT = new THREE.Matrix4(), TURN = new THREE.Matrix4()

/** What this device can carry: triangles, bytes of pictures, and whether it gets the small files. Even a phone has room for the rider and one angkot. Nothing at all with data saver, on a slow line, or with very little memory. */
export function limits() {
  const line = navigator.connection ?? {}, memory = navigator.deviceMemory ?? 8, small = matchMedia('(pointer: coarse)').matches || memory <= 4 || line.effectiveType === '3g'
  if (line.saveData || matchMedia('(prefers-reduced-data: reduce)').matches || /2g/.test(line.effectiveType) || memory < 2) return null
  return small ? { small, triangles: 6.2e5, pictures: 1.1e8, near: .85 } : { small, triangles: 2.2e6, pictures: 4.2e8, near: 1 }
}
/** The surfaces of a hero that take the paint of each copy. */
const dyed = (name, looks) => name in PAINTED ? looks.filter(n => n.endsWith('paint') || PAINTED[name].includes(n)) : []
/** The heroes that this device can show, by the name of their light model. A model that gets another paint for each copy needs a hero whose paint is a surface of its own. */
export const allowed = (list, limits) => Object.fromEntries(Object.entries(list).filter(([name, { hero }]) => limits && hero && hero.triangles < limits.triangles * (limits.small ? .65 : .4) && (!(name in PAINTED) || dyed(name, hero.looks).length)).map(([name, { hero }]) => [name, hero]))

export class Heroes {
  /** A copy is { name, at, light }: at is the matrix of the place where it stands, which its owner keeps up to date, and light the parts of its light model, each with the number of the copy.
   *  offset is a place within that, turns are the matrices of its wheels, colour is its paint, and first is set for what belongs to the rider. */
  constructor({ gl, scene, camera }, models, limits, copies) {
    Object.assign(this, { gl, scene, camera, limits, copies, group: new THREE.Group(), kinds: new Map(), pictures: new Map(), share: 1, used: 0, shown: 0, time: 0, calm: 0, rest: 8, tried: false, busy: false, waits: [] })
    for (const c of copies) {
      const hero = models.heroes[c.name]; let k = this.kinds.get(hero.file)
      if (!k) { const box = new THREE.Box3().setFromObject(models[c.name]), long = box.getSize(MID).length(); this.kinds.set(hero.file, k = { ...hero, state: 'away', tries: 0, again: 0, far: Infinity, dyed: dyed(c.name, hero.looks), mid: box.getCenter(new THREE.Vector3()), radius: long * .55, reach: (9 + long * 5) * limits.near, copies: [] }) }
      k.copies.push(Object.assign(c, { show: 0, on: false, seen: false }))
    }
    if (copies.length && Squeeze.works(gl)) try { this.squeeze = new Squeeze(gl) } catch (e) { console.warn('Heroes with smaller pictures:', e.message) }
    gl.domElement.addEventListener('webglcontextlost', () => { this.share = 0; for (const k of this.kinds.values()) if (k.state === 'ready') this.drop(k) })
  }
  /** Chooses who gets the fine version, and puts it where the light model stands. */
  draw(dt) {
    if (!this.copies.length) return; const { camera } = this, near = []; this.time += dt; this.shown = 0; for (const go of this.waits.splice(0)) go()
    camera.updateMatrixWorld(); VIEW.setFromProjectionMatrix(AT.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
    for (const k of this.kinds.values()) {
      k.far = Infinity; k.large = 0
      for (const c of k.copies) {
        MID.copy(k.mid); if (c.offset) MID.applyMatrix4(c.offset); const far = MID.applyMatrix4(c.at).distanceTo(camera.position); k.far = Math.min(k.far, far - k.reach); k.large = Math.max(k.large, k.radius / far); if (k.state !== 'ready') continue
        const stay = c.on ? 1.12 : 1; c.was = c.seen; c.seen = VIEW.intersectsSphere(BALL.set(MID, k.radius)); c.large = c.first ? 9 : k.radius / far * stay; c.on = false; if (c.seen && (c.first || far < k.reach * stay)) near.push([c, k])
      }
    }
    // What looks largest goes first, or the cups on a counter would leave nothing for the angkot behind them.
    let left = this.limits.triangles * this.share; for (const [c, k] of near.sort((a, b) => b[0].large - a[0].large)) if (k.triangles <= left) { left -= k.triangles; c.on = true }
    for (const k of this.kinds.values()) if (k.state === 'ready') {
      let n = 0
      for (const c of k.copies) {
        // Whatever is in view fades over. What comes into view is right from the start.
        const show = n === ROOM ? 0 : c.seen && c.was ? clamp(c.show + (c.on ? dt : -dt) / FADE, 0, 1) : +c.on; if (show !== c.show) { c.show = show; this.dim(c) } if (!show) continue
        AT.copy(c.at); if (c.offset) AT.multiply(c.offset)
        for (const { mesh, turn, at } of k.parts) { mesh.setMatrixAt(n, turn ? c.turns?.[turn] ?? TURN.makeTranslation(at).premultiply(AT) : AT); mesh.geometry.attributes.shown.setX(n, show); if (mesh.userData.paint) mesh.setColorAt(n, c.colour) } n++
      }
      for (const { mesh } of k.parts) { mesh.count = n; mesh.visible = n > 0; if (n) for (const a of [mesh.instanceMatrix, mesh.instanceColor, mesh.geometry.attributes.shown]) if (a) a.needsUpdate = true }
      this.shown += n; if (!n && !this.share) this.drop(k)
    }
    this.more()
  }
  /** Takes away from the light model what its hero shows. */
  dim(c) { for (const [mesh, i] of c.light) { const a = mesh.geometry.attributes.shown; a.setX(i, c.show ? 1 + c.show : 1); a.needsUpdate = true } }
  /** Fetches the next one that is needed soon, a bus before a cup, and forgets one that is far away if there are too many. */
  async more() {
    if (this.busy || !this.share) return; const all = [...this.kinds.values()], next = all.filter(k => k.state === 'away' && k.far < SOON && k.again <= this.time).sort((a, b) => b.large - a.large)[0]; if (!next) return
    if (this.used > this.limits.pictures) { const old = all.filter(k => k.state === 'ready' && k.far > SOON * 1.4).sort((a, b) => b.far - a.far)[0]; if (!old) return; this.drop(old) }
    this.busy = true; next.state = 'coming'; try { await this.fetch(next); next.state = 'ready' } catch { next.state = 'away'; next.again = ++next.tries < 3 ? this.time + 20 : Infinity } this.busy = false
  }
  /** The work of getting one ready is spread over many frames, so that the ride stays smooth. */
  async fetch(k) {
    const { gl, camera, scene, squeeze } = this, small = this.limits.small || !squeeze, looks = new Map(), pictures = new Set(), used = new Set(), parts = []
    if (!this.loader) { const { DRACOLoader } = await import('three/addons/loaders/DRACOLoader.js'); this.loader = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.188.0/examples/jsm/libs/draco/gltf/').setWorkerLimit(2)) }
    const { scene: root } = await this.loader.loadAsync(`heroes/${k.file}${small ? '_small' : ''}.glb?v=${k.v}`)
    root.traverse(m => { if (!m.isMesh) return; const x = m.material; if (!looks.has(x)) looks.set(x, small && x.isMeshPhysicalMaterial ? new THREE.MeshStandardMaterial().copy(x) : x); m.material = looks.get(x) })
    for (const x of looks.values()) for (const [slot, t] of Object.entries(x)) if (t?.isTexture) {  // houses with the same planks and plaster share the pictures of them
      const key = `${t.name} ${t.channel}`; let p = this.pictures.get(key); used.add(t.image)
      if (!p) { await this.frame(); const { width, height } = t.image, less = squeeze?.pack(t, small ? 2 : 8); p = { key, t: less ?? t, n: 0, size: width * height * (less ? 1.34 : 5.4) }; if (!less) { t.anisotropy = 2; gl.initTexture(t) } this.pictures.set(key, p); this.used += p.size }
      if (p.t !== t) x[slot] = p.t
      if (!pictures.has(p)) { pictures.add(p); p.n++ }
    }
    for (const i of used) i.close?.()
    await this.frame(); const { body, turns } = split(root, k.dyed, /^(wheel|steering)/, k.file === 'traffic_light' ? signs : null)
    const add = (p, turn, at) => { const mesh = many(p, ROOM, true); mesh.count = 0; mesh.castShadow = false; if (p.paint) mesh.setColorAt(0, new THREE.Color()); parts.push({ mesh, turn, at }) }; for (const p of body) add(p); for (const t of turns) for (const p of t.parts) add(p, t.name, t.at)
    await gl.compileAsync(new THREE.Group().add(...parts.map(p => p.mesh)), camera, scene); for (const { mesh } of parts) { await this.frame(); this.group.add(mesh) } await this.frame()
    Object.assign(k, { parts, pictures })
  }
  frame() { return new Promise(go => this.waits.push(go)) }
  drop(k) {
    for (const c of k.copies) { if (c.show) { c.show = 0; this.dim(c) } c.on = c.seen = false } for (const { mesh } of k.parts) { mesh.removeFromParent(); mesh.geometry.dispose(); mesh.material.dispose(); mesh.dispose() }
    for (const p of k.pictures) if (!--p.n) { p.t.dispose(); this.used -= p.size; this.pictures.delete(p.key) } Object.assign(k, { state: 'away', parts: null, pictures: null })
  }
  /** Shows fewer of them, and in the end none. Returns false if there was nothing to gain. */
  less() { const some = this.shown > 0; this.share = this.share > .3 ? this.share / 2 : 0; this.calm = 0; if (this.tried) { this.tried = false; this.rest *= 2 } return some }
  /** Shows more again after a while without trouble, for a device that was busy with something else. The while gets longer every time that this was too much. */
  again() { if (this.share < 1 && ++this.calm > this.rest) { this.calm = 0; this.tried = true; this.share = this.share ? this.share * 2 : .25 } }
}
