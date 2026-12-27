// Stools, crates, and pots that fly when somebody rides into them, and are back in place a while later.
import * as THREE from 'three'
import { KERB, many } from './town.js'

export class Loose {
  constructor(town) {
    this.group = new THREE.Group(); this.things = town.loose.map(t => ({ ...t, y: town.height(t.x, t.z), home: { ...t }, at: new THREE.Matrix4(), light: [], v: new THREE.Vector3(), spin: new THREE.Vector3(), q: new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), t.turn), away: 0 })); this.sets = []
    for (const [name, all] of Map.groupBy(this.things, t => t.name)) for (const part of town.kinds[name].parts) { const m = many(part, all.length, name in town.models.heroes); this.group.add(m); this.sets.push({ m, all }); all.forEach((t, i) => t.light.push([m, i])) }
    this.copies = this.things.filter(t => t.name in town.models.heroes); this.draw()
  }
  step(dt, rider) {
    let hits = 0; this.moving = false; const turn = new THREE.Quaternion(), axis = new THREE.Vector3()
    for (const t of this.things) {
      if (!t.away) { const dx = t.x - rider.x, dz = t.z - rider.z; if (dx * dx + dz * dz > .9 || Math.abs(rider.speed) < 1.5) continue; const v = rider.speed; t.v.set(Math.sin(rider.heading) * v * .8 + dx * 2.5, 2.2 + Math.abs(v) * .22, Math.cos(rider.heading) * v * .8 + dz * 2.5); t.spin.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(16); t.away = 9; hits++ }
      this.moving = true; t.away -= dt; if (t.away <= 0) { Object.assign(t, { x: t.home.x, z: t.home.z, y: KERB, away: 0 }); t.q.setFromAxisAngle(axis.set(0, 1, 0), t.turn); continue }
      t.v.y -= 11 * dt; t.x += t.v.x * dt; t.y += t.v.y * dt; t.z += t.v.z * dt; const w = t.spin.length(); if (w > .01) t.q.premultiply(turn.setFromAxisAngle(axis.copy(t.spin).divideScalar(w), w * dt)); if (t.y < .16) { t.y = .16; t.v.y = Math.abs(t.v.y) * .35; t.v.x *= .7; t.v.z *= .7; t.spin.multiplyScalar(.55) }
    }
    return hits
  }
  draw() { const one = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3(); for (const t of this.things) t.at.compose(p.set(t.x, t.y, t.z), t.q, one); for (const { m, all } of this.sets) { all.forEach((t, i) => m.setMatrixAt(i, t.at)); m.instanceMatrix.needsUpdate = true } }
}
