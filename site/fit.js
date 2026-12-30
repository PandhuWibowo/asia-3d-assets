// What fits on what in the mixer: hair on heads, helmets on riders, jackets, delivery boxes, and people on seats.
import * as THREE from 'three'

// Seats, in metres from the origin of the model: x to its left, y up, z to the front. hip = middle of the pelvis. Feet stand on the floor in front of the seat, or on what `feet` says (ankles).
// Hands lie on the lap, or hold what `hands` says (wrists). Where one side is given, the other one mirrors it. turn = which way the person looks, lean = how far the back bends forward.
const seat = (title, x, top, z, more) => ({ title, hip: [x, top + .083, z], ...more }), HALF = Math.PI / 2
const saddle = (top, z, feet, hands, more) => seat('Rider', 0, top, z, { feet, hands, grip: true, ...more }), pillion = (top, z, feet) => seat('Passenger', 0, top, z, { feet })
const rows = (top, floor, list) => list.map(([title, x, z, more]) => seat(title, x, top, z, { floor, ...more }))
export const SEATS = {
  underbone_motorcycle: [saddle(.75, -.2, [.19, .36, .06], [.315, 1.07, .23]), pillion(.79, -.56, [.2, .42, -.34])],
  maxi_scooter_sport: [saddle(.75, -.24, [.17, .4, .12], [.33, 1.08, .26]), pillion(.87, -.62, [.23, .46, -.36])],
  maxi_scooter_elegant: [saddle(.735, -.24, [.17, .4, .12], [.33, 1.08, .26]), pillion(.84, -.62, [.23, .46, -.36])],
  downhill_bike: [saddle(.95, -.3, [[.145, .475, -.45], [-.145, .45, -.12]], [.335, 1.09, .19], { lean: .78, knees: [.12, .5, 1] })],
  becak: [saddle(.955, -.42, [.12, .38, -.2], [.36, 1.06, .2], { title: 'Driver', knees: [.3, .6, .9] }), ...rows(.62, .31, [['Passenger, left', .21, .5], ['Passenger, right', -.21, .5]])],
  delman: rows(1.09, .72, [['Driver', -.28, -.92], ['Beside the driver', .28, -.92], ['Behind, left', .28, -1.42, { turn: Math.PI }], ['Behind, right', -.28, -1.42, { turn: Math.PI }]]),
  angkot: [seat('Driver', -.38, .76, .75, { floor: .55, lean: .08, hands: [[-.2, 1.04, 1.2], [-.52, 1.04, 1.2]], grip: true }), ...rows(.76, .55, [['Beside the driver', .42, .76]]), ...rows(.77, .4, [['Behind, left', .6, -.85, { turn: -HALF }], ['Behind, right', -.6, -.85, { turn: HALF }], ['Back corner, left', .6, -1.35, { turn: -HALF }], ['Back corner, right', -.6, -1.35, { turn: HALF }]])],
  pickup_truck: [seat('Driver', -.395, .82, .56, { floor: .5, lean: .12, hands: [[-.187, 1.01, 1.06], [-.557, 1.01, 1.06]], grip: true }), ...rows(.82, .5, [['Beside the driver', .42, .52]])],
  luxury_mpv: [seat('Driver', -.43, .84, .44, { floor: .43, hands: [[-.235, 1.1, .79], [-.605, 1.1, .79]], grip: true }), ...rows(.84, .43, [['Beside the driver', .44, .44], ['Second row, left', .44, -.6], ['Second row, right', -.44, -.6], ['Third row, left', .44, -1.5], ['Third row, right', -.44, -1.5]])],
  electric_suv: [seat('Driver', -.365, .57, -.13, { floor: .32, hands: [[-.19, .98, .27], [-.54, .98, .27]], grip: true }), ...rows(.57, .32, [['Beside the driver', .365, -.13], ['Behind, left', .42, -1], ['Behind, right', -.42, -1], ['Behind, middle', 0, -1]])],
  office_chair: rows(.51, 0, [['Seat', 0, -.06]]), wooden_chair: rows(.45, 0, [['Seat', 0, -.04]]), plastic_chair: rows(.43, 0, [['Seat', 0, -.04]]), plastic_stool: rows(.46, 0, [['Seat', 0, 0]]),
}
const BARE = ['civil_servant_man', 'doctor', 'shopkeeper', 'tax_officer', 'villager_man', 'javanese_man', 'police_officer', 'soldier'] // a helmet covers their hair or cap
const BOXES = { underbone_motorcycle: [.8, -.66], maxi_scooter_sport: [.875, -.72], maxi_scooter_elegant: [.845, -.72] }

/** Where a thing goes on another one: { slot, title } for the first place that is free, or null. taken = slots that are in use. */
export function place(on, thing, taken = []) {
  const free = (slot, title) => taken.includes(slot) ? { slot, title, full: true } : { slot, title }
  if (thing.cat === 'hair' && on.cat === 'heads' && new RegExp('^' + (thing.fits ?? 'head_*').replaceAll('*', '.*') + '$').test(on.name)) return free('hair', 'Hair')
  if (thing.name === 'ojol_helmet' && (on.cat === 'heads' || BARE.includes(on.name))) return free('helmet', 'Helmet')
  if (thing.name.startsWith('ojol_jacket') && on.name === 'ojol_rider') return free('jacket', 'Jacket')
  if (thing.name === 'delivery_bag' && BOXES[on.name]) return free('box', 'Box')
  if (thing.cat === 'characters' && SEATS[on.name]) { const list = SEATS[on.name], i = list.findIndex((s, i) => !taken.includes('seat' + i) && !(i && taken.includes('box'))); return i < 0 ? { slot: 'seat0', title: list[0].title, full: true } : { slot: 'seat' + i, title: list[i].title } }
  return null
}
/** Place, turn, and size of what does not move in its slot, seen from the thing it is on. */
export const fixed = { box: name => ({ at: [0, ...BOXES[name]], turn: Math.PI, size: .92 }), hair: () => ({ at: [0, 0, 0], turn: 0, size: 1 }) }
/** The helmet sits a little lower and further back than the joint of the head, tipped forward. */
export const helmet = head => { const at = new THREE.Vector3().setFromMatrixPosition(head).add(new THREE.Vector3(0, -.02, .015)); return head.clone().invert().multiply(new THREE.Matrix4().compose(at, new THREE.Quaternion().setFromEuler(new THREE.Euler(.12, 0, 0)), new THREE.Vector3(1, 1, 1))) }

/** Bends an arm or a leg so that its end reaches a point. The knee or the elbow turns towards bend. All points are in the world. */
const reach = (() => {
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), to = new THREE.Vector3(), pole = new THREE.Vector3(), q = new THREE.Quaternion(), w = new THREE.Quaternion(), up = new THREE.Quaternion()
  const turn = (bone, was, will) => { q.setFromUnitVectors(was.normalize(), will.normalize()); bone.getWorldQuaternion(w).premultiply(q); bone.parent.getWorldQuaternion(up).invert(); bone.quaternion.copy(up.multiply(w)); bone.updateWorldMatrix(false, true) }
  return (upper, lower, end, goal, bend) => {
    upper.getWorldPosition(a); lower.getWorldPosition(b); end.getWorldPosition(c); const l1 = a.distanceTo(b), l2 = b.distanceTo(c); to.copy(goal).sub(a); const d = Math.min(Math.max(to.length(), .05), (l1 + l2) * .999); to.normalize()
    const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d), side = Math.sqrt(Math.max(0, l1 * l1 - along * along)); pole.copy(bend).addScaledVector(to, -bend.dot(to)).normalize(); const joint = a.clone().addScaledVector(to, along).addScaledVector(pole, side), end_ = a.clone().addScaledVector(to, d)
    turn(upper, b.clone().sub(a), joint.sub(a)); lower.getWorldPosition(b); end.getWorldPosition(c); turn(lower, c.clone().sub(b), end_.sub(b))
  }
})()
// How the joints turn from standing to sitting, the same for everyone; arms and legs reach for their places afterwards
const SIT = { spine_01: [.0799, 0, 0, .9968], neck_01: [-.0899, 0, 0, .996], upperarm_l: [-.2384, -.1558, -.2328, .9299], lowerarm_l: [-.0304, .0648, -.2437, .9672], hand_l: [-.0354, -.0286, -.0317, .9985], upperarm_r: [-.2384, .1558, .2328, .9299], lowerarm_r: [-.0304, -.0648, .2437, .9672], hand_r: [-.0354, .0286, .0317, .9985], thigh_l: [-.6492, -.017, .1879, .7369], calf_l: [.6434, .0191, .2223, .7323], thigh_r: [-.6492, .017, -.1879, .7369], calf_r: [.6434, -.0191, -.2223, .7323] }
/** Puts a person on a seat. root = what holds the person, already a child of the vehicle; bones by name; rest = { name: { turn, at: matrix seen from root } } while standing. */
export function sit(root, bones, rest, s) {
  const Y = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0), turn = s.turn ?? 0, hip = new THREE.Vector3(...s.hip), pelvis = new THREE.Vector3().setFromMatrixPosition(rest.pelvis.at), q = new THREE.Quaternion(), way = new THREE.Quaternion(), lean = s.lean ?? 0
  root.rotation.set(0, turn, 0); root.position.copy(hip).sub(pelvis.applyAxisAngle(Y, turn)); for (const n in bones) if (rest[n]) bones[n].quaternion.copy(rest[n].turn); for (const n in SIT) bones[n].quaternion.premultiply(q.fromArray(SIT[n]))
  if (lean) { bones.spine_01.quaternion.premultiply(q.setFromAxisAngle(X, lean)); bones.neck_01.quaternion.premultiply(q.setFromAxisAngle(X, -lean * .75)) }
  root.updateWorldMatrix(true, true); root.getWorldQuaternion(way); const ride = way.clone().multiply(q.setFromAxisAngle(Y, -turn)), world = v => root.parent.localToWorld(v), one = (list, i) => new THREE.Vector3(...Array.isArray(list[0]) ? list[i] : [i ? -list[0] : list[0], list[1], list[2]]), mine = (x, y, z) => new THREE.Vector3(x, y, z).applyAxisAngle(Y, turn)
  for (const [i, k] of ['l', 'r'].entries()) {
    const side = i ? -1 : 1, foot = bones['foot_' + k], ankle = new THREE.Vector3().setFromMatrixPosition(rest['foot_' + k].at).y, knees = s.knees ?? (s.feet ? [.35, .8, .8] : [.12, .6, 1])
    reach(bones['thigh_' + k], bones['calf_' + k], foot, world(s.feet ? one(s.feet, i) : mine(side * .11, 0, .4).add(hip).setY(s.floor + ankle)), new THREE.Vector3(side * knees[0], knees[1], knees[2]).applyQuaternion(way))
    foot.quaternion.copy(foot.parent.getWorldQuaternion(q).invert()).multiply(way).multiply(new THREE.Quaternion().setFromRotationMatrix(rest['foot_' + k].at)); foot.updateWorldMatrix(false, true) // the soles stay level
    reach(bones['upperarm_' + k], bones['lowerarm_' + k], bones['hand_' + k], world(s.hands ? one(s.hands, i) : mine(side * .14, .1, .27).add(hip)), new THREE.Vector3(side * .75, -.6, -.3).applyQuaternion(s.hands ? ride : way))
    if (s.grip) for (const f of ['index', 'middle', 'ring', 'pinky']) for (const [j, a] of [['01', .7], ['02', 1], ['03', .7]]) bones[`${f}_${j}_${k}`]?.rotateZ(-a)
  }
}
