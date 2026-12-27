// The motorcycle with its rider: how it drives, leans, and bumps into things.
import * as THREE from 'three'
import { flatten, many } from './town.js'

const { clamp, damp, lerp } = THREE.MathUtils, TOP = 15, BACK = 2.6, SEAT = new THREE.Vector3(0, .005, -.2), FORK = new THREE.Vector3(0, .9, -.43).normalize()

/** Bends an arm or a leg so that its end reaches a point. The knee or the elbow turns towards bend. All points are in the world. */
export const reach = (() => {
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), to = new THREE.Vector3(), pole = new THREE.Vector3(), from = new THREE.Vector3(), q = new THREE.Quaternion(), w = new THREE.Quaternion(), up = new THREE.Quaternion()
  const turn = (bone, was, will) => { q.setFromUnitVectors(was.normalize(), will.normalize()); bone.getWorldQuaternion(w).premultiply(q); bone.parent.getWorldQuaternion(up).invert(); bone.quaternion.copy(up.multiply(w)); bone.updateWorldMatrix(false, true) }
  return (upper, lower, end, goal, bend) => {
    upper.getWorldPosition(a); lower.getWorldPosition(b); end.getWorldPosition(c); const l1 = a.distanceTo(b), l2 = b.distanceTo(c); to.copy(goal).sub(a); const d = clamp(to.length(), .05, (l1 + l2) * .999); to.normalize()
    const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d), side = Math.sqrt(Math.max(0, l1 * l1 - along * along)); pole.copy(bend).addScaledVector(to, -bend.dot(to)).normalize(); const joint = from.copy(a).addScaledVector(to, along).addScaledVector(pole, side)
    turn(upper, b.clone().sub(a), joint.clone().sub(a)); lower.getWorldPosition(b); end.getWorldPosition(c); turn(lower, c.clone().sub(b), goal.clone().sub(b))
  }
})()

export class Rider {
  constructor(models, clips, town) {
    this.town = town; this.root = new THREE.Group(); this.tilt = new THREE.Group(); this.root.add(this.tilt); const bike = models.underbone_motorcycle.getObjectByName('underbone_motorcycle') ?? models.underbone_motorcycle, moves = ['steering', 'wheel_front', 'wheel_rear'], part = {}
    const light = {}, add = (parts, into, name) => { for (const p of parts) { const m = many(p, 1, name in models.heroes); into.add(m); (light[name] ??= []).push([m, 0]) } }, home = o => { while (o && !moves.includes(o.name)) o = o.parent; return o?.name }
    add(flatten(bike, [], home), this.tilt, 'underbone_motorcycle'); for (const n of moves) { const o = bike.getObjectByName(n); part[n] = new THREE.Group(); part[n].position.copy(o.position); add(flatten(o), part[n], 'underbone_motorcycle'); this.tilt.add(part[n]) }
    // The front wheel turns with the handlebar
    this.bar = part.steering; this.front = part.wheel_front; this.rear = part.wheel_rear; this.front.position.sub(this.bar.position); this.bar.add(this.front)
    this.bag = new THREE.Group(); add(flatten(models.delivery_bag), this.bag, 'delivery_bag'); this.bag.position.set(0, .8, -.66); this.bag.rotation.y = Math.PI; this.bag.scale.setScalar(.92); this.tilt.add(this.bag)
    this.man = models.ojol_rider; this.man.position.copy(SEAT); this.tilt.add(this.man); this.man.traverse(m => { if (m.isMesh) { m.castShadow = true; m.frustumCulled = false } }); const mix = new THREE.AnimationMixer(this.man); mix.clipAction(clips.ojol_rider.find(c => c.name === 'sit')).play(); mix.update(0); this.bones = {}
    this.man.traverse(b => { if (b.isBone) { this.bones[b.name] = b; b.userData.rest = b.quaternion.clone() } })
    // The helmet goes on the head, a little smaller than on the shelf
    const hat = new THREE.Group(); add(flatten(models.ojol_helmet), hat, 'ojol_helmet'); hat.position.set(0, -.0196, -.0053); hat.scale.setScalar(.94); this.bones.head.add(hat)
    this.phone(models, add); const turns = Object.fromEntries(moves.map(n => [n, part[n].matrixWorld]))
    this.copies = Object.entries({ underbone_motorcycle: this.tilt, delivery_bag: this.bag, ojol_helmet: hat, smartphone: this.screen }).filter(([name]) => name in models.heroes).map(([name, o]) => ({ name, at: o.matrixWorld, turns, light: light[name], first: true }))
    this.reset(0, 0, 0); this.pose(0)
  }
  /** The phone in its holder on the handlebar, high enough to be seen over the shoulder. */
  phone(models, add) {
    const black = new THREE.MeshStandardMaterial({ color: '#16171a', roughness: .55 }), hold = new THREE.Group(), put = (g, into) => { const m = new THREE.Mesh(g, black); m.castShadow = true; into.add(m) }; this.screen = new THREE.Group(); add(flatten(models.smartphone), this.screen, 'smartphone')
    put(new THREE.BoxGeometry(.085, .1, .012).translate(0, .085, -.012), hold); put(new THREE.BoxGeometry(.09, .014, .03).translate(0, -.004, -.002), hold); hold.add(this.screen); hold.position.set(.19, .56, -.1); hold.rotation.set(-.42, Math.PI, 0, 'YXZ')
    put(new THREE.CylinderGeometry(.008, .008, .18, 8).translate(.19, .466, -.09), this.bar); put(new THREE.BoxGeometry(.034, .034, .036).translate(.19, .372, -.088), this.bar); this.bar.add(hold)
  }
  reset(x, z, heading) { Object.assign(this, { x, z, heading, y: 0, speed: 0, steer: 0, lean: 0, hop: 0, fall: 0, slip: new THREE.Vector2(), spin: 0, bumped: 0, nod: 0 }); this.y = this.town?.height(x, z) ?? 0; this.place(0) }
  /** Hands on the grips and feet on the steps, whatever the handlebar does. */
  pose(turn) {
    const b = this.bones, goal = new THREE.Vector3(), bend = new THREE.Vector3(), q = new THREE.Quaternion(); for (const k in b) b[k].quaternion.copy(b[k].userData.rest)
    this.bar.quaternion.setFromAxisAngle(FORK, turn); this.root.updateWorldMatrix(true, true)
    for (const [s, k] of [[1, 'l'], [-1, 'r']]) {
      this.bar.localToWorld(goal.set(s * .315, 1.035 - .66 + .035, .315 - .44 - .085)); this.tilt.getWorldQuaternion(q); reach(b['upperarm_' + k], b['lowerarm_' + k], b['hand_' + k], goal, bend.set(s * .75, -.6, -.3).applyQuaternion(q))
      this.tilt.localToWorld(goal.set(s * .19, .36, .06)); reach(b['thigh_' + k], b['calf_' + k], b['foot_' + k], goal, bend.set(s * .35, .8, .8).applyQuaternion(q))
      for (const f of ['index', 'middle', 'ring', 'pinky']) for (const [i, a] of [['01', .7], ['02', 1], ['03', .7]]) b[`${f}_${i}_${k}`]?.rotateZ(-a)
    }
  }
  /** One step of driving. input: gas and brake from 0 to 1, back to reverse once it stands, turn from -1 (right) to 1 (left). Returns what happened: { crash, bump }. */
  step(dt, input) {
    const happened = {}, { town } = this, was = this.speed
    if (input.brake) this.speed = this.speed > .1 ? Math.max(0, this.speed - 15 * input.brake * dt) : input.back ? Math.max(-BACK, this.speed - 4 * dt) : Math.min(0, this.speed + 15 * dt); else if (input.gas) this.speed += (this.speed < 0 ? 12 : 7.5 * (1 - Math.max(0, this.speed) / (TOP + 1.2))) * input.gas * dt; else this.speed = damp(this.speed, 0, .55, dt)
    if (!input.gas && !input.brake && Math.abs(this.speed) < .15) this.speed = 0
    this.steer = damp(this.steer, input.turn, 9, dt); const v = Math.abs(this.speed), grip = clamp(v / 2.6, 0, 1) * lerp(2.5, 1.35, clamp(v / TOP, 0, 1)); this.heading += this.steer * grip * Math.sign(this.speed || 1) * dt; if (Math.abs(this.steer) > .5 && v > 10) this.speed -= 2.2 * dt
    let x = this.x + (Math.sin(this.heading) * this.speed + this.slip.x) * dt, z = this.z + (Math.cos(this.heading) * this.speed + this.slip.y) * dt; this.slip.multiplyScalar(Math.exp(-5 * dt))
    // Two circles, one for each wheel, keep the motorcycle out of walls
    for (let pass = 0; pass < 2; pass++) for (const o of [.62, -.55]) {
      const px = x + Math.sin(this.heading) * o, pz = z + Math.cos(this.heading) * o, hit = town.touch(px, pz, .32); if (!hit) continue
      x += hit.x * (hit.deep + .002); z += hit.z * (hit.deep + .002); this.knock(hit.x, hit.z, o, dt, happened, hit.name)
    }
    this.x = x; this.z = z
    // Kerbs, bumps, and small jumps
    const floor = town.height(x, z), rise = floor - this.y; if (this.y > floor + .01 || this.fall > 0) { this.fall -= 14 * dt; this.y += this.fall * dt; if (this.y <= floor) { if (this.fall < -1.6) this.nod = .06; this.y = floor; this.fall = 0 } } else if (rise > 0) { if (rise > .03 && v > 5) this.fall = Math.min(1.6, v * .12); this.y = damp(this.y, floor, 30, dt) } else this.y = floor
    this.bumped = Math.max(0, this.bumped - dt); for (const b of town.bumps) { const along = b.flat ? x - b.x : z - b.z, across = b.flat ? z - b.z : x - b.x; if (Math.abs(along) < .4 && Math.abs(across) < b.wide / 2 && !this.bumped) { this.bumped = .6; if (v > 6.5) { this.fall = Math.min(3.4, v * .24); this.y += .01; happened.bump = v } else this.nod = .03 } }
    this.push = (this.speed - was) / Math.max(dt, .001); this.place(dt); return happened
  }
  /** What a push from a wall or a car does to speed and direction. */
  knock(nx, nz, o, dt, happened, name) {
    const dx = Math.sin(this.heading), dz = Math.cos(this.heading), into = -(dx * nx + dz * nz) * this.speed; if (into <= 0) return
    if (into > 4) { happened.crash = Math.max(happened.crash ?? 0, into); happened.name = name; this.slip.set(nx, nz).multiplyScalar(into * .45); this.speed *= .22; this.nod = .12 }
    else { this.speed -= into * .5 * Math.sign(this.speed); this.heading += Math.sign(dx * nz - dz * nx) * Math.sign(o) * -1.6 * dt * Math.min(1, into) }
  }
  place(dt) {
    const { root, tilt } = this; root.position.set(this.x, this.y, this.z); root.rotation.y = this.heading; this.lean = damp(this.lean, -this.steer * clamp(this.speed / TOP, 0, 1) * .52, 8, dt || 1); tilt.rotation.z = this.lean; this.nod = damp(this.nod, 0, 7, dt); this.hop = damp(this.hop, clamp((this.push ?? 0) * -.004, -.035, .05), 6, dt); tilt.rotation.x = this.hop + this.nod - clamp(this.fall, -2, 3) * .035
    this.spin += this.speed * dt / .283; this.front.rotation.x = this.rear.rotation.x = this.spin
  }
  draw() { this.pose(this.steer * lerp(.5, .1, clamp(Math.abs(this.speed) / TOP, 0, 1))) }
}
