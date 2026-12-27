// Cars that keep to the left, wait for each other at the crossings, and stop for the rider.
import * as THREE from 'three'
import { flatten, split, many, PAINTED, XS, ZS, dice } from './town.js'
import { seated } from './crowd.js'

// Where somebody sits and what the hands and feet hold, in the measures of the vehicle
const MOPED = { seat: [0, .005, -.2], hands: [.315, 1.07, .23], feet: [.19, .36, .06] }, SCOOTER = { seat: [0, -.03, -.24], hands: [.33, 1.08, .26], feet: [.17, .4, .12] }, BECAK = { seat: [0, .2, -.42], hands: [.36, 1.06, .2], feet: [.12, .38, -.2], knees: [.3, .6, .9] }
const LANE = 1.75, KINDS = { ojol: { n: 3, top: 10.5, bike: 'underbone_motorcycle_light', who: 'ojol_rider_light', fit: MOPED, bag: true }, scooter: { n: 2, top: 9.5, bike: 'maxi_scooter_elegant', who: 'civil_servant_man', fit: SCOOTER, hat: true }, scooter_sport: { n: 2, top: 9, bike: 'maxi_scooter_sport', who: 'shopkeeper', fit: SCOOTER, hat: true }, angkot: { n: 3, top: 7.5 }, luxury_mpv: { n: 2, top: 8.5 }, pickup_truck: { n: 2, top: 7.5 }, city_bus: { n: 1, top: 6 }, becak: { n: 2, top: 3, who: 'farmer', fit: BECAK } }, PAINT = ['#f4f4f2', '#23272e', '#7b2226', '#2f5fa8']
/** Where the delivery bag stands on a motorcycle, in its measures. */
export const BAG = new THREE.Matrix4().makeRotationY(Math.PI).scale(new THREE.Vector3(.92, .92, .92)).setPosition(0, .8, -.66)
const HAT = -.02, WAYS = [[1, 0], [0, 1], [-1, 0], [0, -1]], left = ([x, z]) => [z, -x]

export class Traffic {
  constructor(models, town, sit) {
    this.town = town; this.group = new THREE.Group(); this.cars = []; this.random = dice(5); this.busy = new Map(); this.sets = []; this.copies = []; const spots = [], { heroes } = models
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let w = 0; w < 4; w++) if (this.open(i + WAYS[w][0], j + WAYS[w][1])) spots.push([i, j, w]); this.quiet = true; spots.sort(() => this.random() - .5)
    for (const [name, { n, top, bike, who, fit, bag, hat }] of Object.entries(KINDS)) {
      const model = bike ?? name, root = models[model], { body, turns } = split(root, PAINTED[model]), box = new THREE.Box3().setFromObject(root), add = (parts, name) => parts.map(p => { const m = many(p, n, name in heroes); this.group.add(m); return m }), own = add(body, model), wheels = turns.map(t => ({ ...t, parts: add(t.parts, model) }))
      const on = who ? this.crew(models, models[who], sit, fit, bag, hat).map(({ name, parts, offset }) => ({ name, offset, parts: add(parts, name) })) : [], set = { name, body: [...own, ...on.flatMap(o => o.parts)], wheels, cars: [] }, paint = i => new THREE.Color(PAINT[(i + this.sets.length) % PAINT.length])
      set.body.forEach(m => { if (m.userData.paint) for (let i = 0; i < n; i++) m.setColorAt(i, paint(i)) })
      for (let i = 0; i < n; i++) { const [a, b, w] = spots.pop(), car = { name, top, bike: !!bike, lane: bike ? 2.45 : LANE, lean: 0, half: { x: box.max.x - .12, z: (box.max.z - box.min.z) / 2 }, mid: (box.max.z + box.min.z) / 2, node: [a, b], way: w, v: top * .6, spin: 0, wait: 0, cross: null, rest: 8 + this.random() * 20 }; this.go(car); car.s = this.random() * car.path.long * .6; this.move(car); set.cars.push(car); this.cars.push(car)
        car.at = new THREE.Matrix4(); car.turns = Object.fromEntries(wheels.map(w => [w.name, new THREE.Matrix4()])); for (const { name, parts, offset } of [{ name: model, parts: [...own, ...wheels.flatMap(w => w.parts)] }, ...on]) if (name in heroes) this.copies.push({ name, offset, at: car.at, turns: car.turns, colour: paint(i), light: parts.map(m => [m, i]) }) }
      this.sets.push(set)
    }
    // Until the shift starts, an angkot stands on the street of the title, and nobody else drives there
    for (const car of this.cars) if (this.closed(...car.node, car.way)) { car.way = 2; this.go(car) }
    this.first = this.cars.find(c => c.name === 'angkot'); Object.assign(this.first, { node: [1, 1], way: 0, v: 0 }); this.go(this.first); this.first.s = 1.5; this.move(this.first)
  }
  closed(i, j, way) { return this.quiet && i === 1 && j === 1 && way === 0 }
  /** Who drives, with a helmet and a delivery bag where it needs them. The parts of each are in the measures of the vehicle, and offset is where they were moved to. */
  crew(models, root, sit, fit, bag, hat) {
    const one = seated(root, sit, fit), all = [{ parts: [one] }]
    if (hat) { const h = flatten(models.ojol_helmet), offset = new THREE.Matrix4().makeRotationX(.12).setPosition(new THREE.Vector3().setFromMatrixPosition(one.head).add(new THREE.Vector3(0, HAT, .015))); for (const p of h) { p.geometry.applyMatrix4(offset); if (p.material.vertexColors) { const c = p.geometry.attributes.color; for (let i = 0; i < c.count; i++) { const g = (c.getX(i) + c.getY(i) + c.getZ(i)) / 3; c.setXYZ(i, g * .9, g * .9, g) } } } all.push({ parts: h }) }
    if (bag) { const parts = flatten(models.delivery_bag); for (const p of parts) p.geometry.applyMatrix4(BAG); all.push({ name: 'delivery_bag', parts, offset: BAG }) }
    return all
  }
  open(i, j) { return i >= 0 && i < 4 && j >= 0 && j < 4 }
  /** The straight part from one crossing to just before the next. */
  go(car) { const [i, j] = car.node, d = WAYS[car.way], l = left(d), k = car.lane, a = { x: XS[i] + d[0] * 7 + l[0] * k, z: ZS[j] + d[1] * 7 + l[1] * k }; car.to = [i + d[0], j + d[1]]; const b = { x: XS[car.to[0]] - d[0] * 7.4 + l[0] * k, z: ZS[car.to[1]] - d[1] * 7.4 + l[1] * k }; car.path = { a, b, long: Math.hypot(b.x - a.x, b.z - a.z) }; car.s = 0; car.next = this.choose(car) }
  choose(car) { const [i, j] = car.to, ways = [0, 1, 2, 3].filter(w => w !== (car.way + 2) % 4 && this.open(i + WAYS[w][0], j + WAYS[w][1]) && !this.closed(i, j, w)); return ways[this.random() * ways.length | 0] }
  /** The curve over a crossing. */
  turn(car) { const [i, j] = car.to, d = WAYS[car.way], e = WAYS[car.next], l = left(d), m = left(e), k = car.lane, a = car.path.b, b = { x: XS[i] + e[0] * 7 + m[0] * k, z: ZS[j] + e[1] * 7 + m[1] * k }, straight = car.next === car.way, c = straight ? { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 } : { x: XS[i] + (l[0] + m[0]) * k, z: ZS[j] + (l[1] + m[1]) * k }; car.path = { a, b, c, long: Math.hypot(c.x - a.x, c.z - a.z) * .5 + Math.hypot(b.x - c.x, b.z - c.z) * .5 + Math.hypot(b.x - a.x, b.z - a.z) * .5 }; car.s = 0 }
  move(car) {
    const { a, b, c, long } = car.path, t = Math.min(1, car.s / long), u = 1 - t; let dx, dz
    if (c) { car.x = u * u * a.x + 2 * u * t * c.x + t * t * b.x; car.z = u * u * a.z + 2 * u * t * c.z + t * t * b.z; dx = u * (c.x - a.x) + t * (b.x - c.x); dz = u * (c.z - a.z) + t * (b.z - c.z) } else { car.x = a.x + (b.x - a.x) * t; car.z = a.z + (b.z - a.z) * t; dx = b.x - a.x; dz = b.z - a.z }
    car.heading = Math.atan2(dx, dz)
  }
  /** Room in front of a car, as a speed that still lets it stop. */
  room(car, x, z, half, side) { const s = Math.sin(car.heading), c = Math.cos(car.heading), rx = x - car.x, rz = z - car.z, ahead = rx * s + rz * c, off = Math.abs(rx * c - rz * s); if (ahead <= 0 || ahead > 22 || off > car.half.x + side) return Infinity; const gap = ahead - car.half.z - half - 1; return gap <= 0 ? 0 : Math.sqrt(2 * 3.4 * gap) }
  step(dt, rider) {
    const heard = []; this.time = (this.time ?? 0) + dt
    for (const car of this.cars) {
      let want = car.path.c && car.next !== car.way ? Math.min(car.top, 4.2) : car.top; const seen = this.room(car, rider.x, rider.z, .9, .55); want = Math.min(want, seen)
      // Only the cars going the same way matter: one car at a time is on a crossing
      for (const o of this.cars) if (o !== car) { const [dx, dz] = WAYS[car.path.c ? car.next : car.way]; if (Math.cos(o.heading - Math.atan2(dx, dz)) > .7) want = Math.min(want, this.room(car, o.x, o.z, o.half.z, .5)) }
      if (this.quiet && car === this.first) want = car.rest = 0
      // An angkot stops wherever it likes, to wait for passengers
      if (car.name === 'angkot' && !car.path.c) { car.rest -= dt; if (car.rest < 0) { want = 0; if (car.rest < -4) car.rest = 14 + this.random() * 22 } }
      const key = String(car.path.c ? car.cross : car.to), left = car.path.long - car.s
      const stop = !car.path.c && left < 14 && this.busy.get(key) !== car && this.town.lit.has(key) && this.town.light(car.way, this.time) !== 'green'; if (stop) want = Math.min(want, left < .4 ? 0 : Math.sqrt(2 * 3.4 * left))
      if (!car.path.c && left < 14) { const owner = this.busy.get(key); if (!owner) { if (!stop) if (left < 9 && !this.cars.some(o => o !== car && !o.path.c && o.way === car.way && String(o.to) === key && o.path.long - o.s < left)) this.busy.set(key, car) } else if (owner !== car) want = Math.min(want, left < .4 ? 0 : Math.sqrt(2 * 3.4 * left)) }
      car.v += THREE.MathUtils.clamp(want - car.v, -9 * dt, 2.6 * dt); if (car.v < .02) car.v = 0; car.wait = seen < .5 && car.v < .3 ? car.wait + dt : 0; if (car.wait > 1.6) { car.wait = -4; heard.push(car) }
      car.s += car.v * dt; car.spin += car.v * dt
      if (car.s >= car.path.long) { if (!car.path.c) { if (this.busy.get(key) !== car) { car.s = car.path.long; car.v = 0 } else { car.cross = String(car.to); this.turn(car) } } else { this.busy.delete(car.cross); car.node = car.to; car.way = car.next; this.go(car) } }
      const was = car.heading; this.move(car); if (car.bike) { const turn = Math.atan2(Math.sin(car.heading - was), Math.cos(car.heading - was)) / Math.max(dt, .001); car.lean = THREE.MathUtils.damp(car.lean, THREE.MathUtils.clamp(-turn * car.v * .05, -.4, .4), 6, dt) }
    }
    return heard
  }
  /** Keeps the rider out of the cars. Returns a crash as step() in rider.js does. */
  bump(rider, dt) {
    const happened = {}
    for (const car of this.cars) for (const o of [.62, -.55]) {
      const px = rider.x + Math.sin(rider.heading) * o - car.x, pz = rider.z + Math.cos(rider.heading) * o - car.z, s = Math.sin(car.heading), c = Math.cos(car.heading), side = px * c - pz * s, ahead = px * s + pz * c - car.mid, r = .3, ox = car.half.x + r - Math.abs(side), oz = car.half.z + r - Math.abs(ahead); if (ox <= 0 || oz <= 0) continue
      let nx, nz, deep; if (ox < oz) { const k = Math.sign(side) || 1; nx = c * k; nz = -s * k; deep = ox } else { const k = Math.sign(ahead) || 1; nx = s * k; nz = c * k; deep = oz }
      rider.x += nx * deep; rider.z += nz * deep; const shove = (s * nx + c * nz) * car.v; if (shove > 1.5) { rider.slip.set(nx, nz).multiplyScalar(shove * .8); happened.crash = Math.max(happened.crash ?? 0, shove); happened.name = car.name }
      rider.knock(nx, nz, o, dt, happened, car.name)
    }
    return happened
  }
  draw() {
    const turn = new THREE.Matrix4(), tilt = new THREE.Euler(0, 0, 0, 'YXZ'); this.town.show(this.time ?? 0)
    for (const set of this.sets) { set.cars.forEach((car, i) => { const { at, turns } = car; at.makeRotationFromEuler(tilt.set(0, car.heading, car.lean)).setPosition(car.x, 0, car.z); for (const m of set.body) m.setMatrixAt(i, at); for (const { name, at: p, r, parts } of set.wheels) { const w = turns[name].makeTranslation(p).multiply(turn.makeRotationX(car.spin / r)).premultiply(at); for (const m of parts) m.setMatrixAt(i, w) } }); for (const m of [...set.body, ...set.wheels.flatMap(w => w.parts)]) m.instanceMatrix.needsUpdate = true }
  }
}
