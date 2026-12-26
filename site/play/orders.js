// The shift: who ordered what, how long is left, and what it pays.
import * as THREE from 'three'

const PEOPLE = [['Bu Lestari', 'villager_woman'], ['Pak Rahmat', 'villager_man'], ['Mbak Nia', 'villager_woman'], ['Mas Eko', 'villager_man'], ['Bu Wati', 'villager_woman'], ['Pak Surya', 'villager_man'], ['Mbak Dewi', 'villager_woman'], ['Mas Fajar', 'villager_man']]
export const START = 40, NEAR = 3.8, SLOW = 4.6
export const rupiah = n => 'Rp' + Math.round(n).toLocaleString('id-ID')

export class Shift {
  constructor(town, people, tell) { this.town = town; this.people = people; this.tell = tell; this.group = new THREE.Group(); for (const p of Object.values(people)) { p.root.visible = false; this.group.add(p.root) } this.over = true; this.target = null }
  start(from) { Object.assign(this, { clock: START, money: 0, done: 0, hot: 0, heat: 1, over: false, last: null, home: null }); this.next(from, true) }
  /** Seconds for a way of so many metres. Later orders are in more of a hurry. */
  time(long) { return long / 9 * Math.max(.35, 1.15 - this.done * .06) }
  pick(list, from, low, high) { const far = list.filter(p => p !== this.shop && p !== this.home).map(p => ({ p, long: this.town.route(from, p.stop).long })), fit = far.filter(f => f.long > low && f.long < high), all = fit.length ? fit : far.sort((a, b) => Math.abs(a.long - low) - Math.abs(b.long - low)).slice(0, 3); return all[Math.random() * all.length | 0] }
  next(from, first) {
    const { p, long } = first ? { p: this.town.shops[0], long: 0 } : this.pick(this.town.shops, from, 45, 150); this.shop = p; this.phase = 'fetch'; this.dish = p.dishes[Math.random() * p.dishes.length | 0]; this.target = p.stop; if (!first) this.clock += this.time(long) + 3
    this.stand('shopkeeper', p); this.tell('order', this)
  }
  stand(name, p) { const one = this.people[name]; one.root.visible = true; one.root.position.set(p.stand.x, this.town.height(p.stand.x, p.stand.z), p.stand.z); one.root.rotation.y = p.face; this.play(one, 'idle') }
  play(one, name) { const to = one.clips[name]; if (one.now === to) return; to.reset().fadeIn(.25).play(); one.now?.fadeOut(.25); one.now = to }
  step(dt, rider) {
    for (const p of Object.values(this.people)) if (p.root.visible) p.mixer.update(dt)
    if (this.over) return; this.clock -= dt; if (this.phase === 'carry') this.heat = Math.max(0, this.heat - dt / this.cools); if (this.clock <= 0) { this.clock = 0; this.over = true; this.tell('over', this); return }
    const d = Math.hypot(rider.x - this.target.x, rider.z - this.target.z); this.close = d < 14; if (d > NEAR || Math.abs(rider.speed) > SLOW) return
    if (this.phase === 'fetch') {
      const { p, long } = this.pick(this.town.homes, rider, 80, 130 + Math.min(130, this.done * 14)), [name, who] = PEOPLE[Math.random() * PEOPLE.length | 0], more = this.time(long) + 4; this.home = p; this.phase = 'carry'; this.who = name; this.heat = 1; this.cools = long / 5.2 + 12; this.fare = Math.round((5000 + long * 55) / 500) * 500; this.target = p.stop; this.clock += more; this.play(this.people.shopkeeper, 'talk')
      this.people.villager_man.root.visible = this.people.villager_woman.root.visible = false; this.stand(who, p); this.guest = this.people[who]; this.tell('taken', { ...this.now(), more })
    } else { const tip = this.tip(), paid = this.fare + tip; this.money += paid; this.done++; if (this.heat > .5) this.hot++; this.play(this.guest, 'talk'); this.tell('paid', { paid, tip, heat: this.heat }); this.next(rider) }
  }
  now() { return { phase: this.phase, dish: this.dish, shop: this.shop, home: this.home, who: this.who } }
  tip() { return Math.round(this.fare * .7 * this.heat / 500) * 500 }
  /** Soup goes over the edge. */
  spill(amount) { if (this.phase !== 'carry' || this.over) return 0; const was = this.tip(); this.heat = Math.max(0, this.heat - amount); return was - this.tip() }
}

/** A ring on the road and a column of light where the rider has to stop. */
export class Marker {
  constructor() {
    const yellow = '#ffc61a'; this.group = new THREE.Group(); this.ring = new THREE.Mesh(new THREE.RingGeometry(NEAR - .35, NEAR, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: yellow, transparent: true, opacity: .95, depthWrite: false })); this.ring.position.y = .16
    const fade = document.createElement('canvas'); fade.width = 1; fade.height = 64; const c = fade.getContext('2d'), g = c.createLinearGradient(0, 0, 0, 64); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,.75)'); c.fillStyle = g; c.fillRect(0, 0, 1, 64)
    this.light = new THREE.Mesh(new THREE.CylinderGeometry(NEAR - .18, NEAR - .18, 5, 40, 1, true).translate(0, 2.6, 0), new THREE.MeshBasicMaterial({ color: yellow, map: new THREE.CanvasTexture(fade), transparent: true, side: THREE.DoubleSide, depthWrite: false, fog: false })); this.group.add(this.ring, this.light)
    // The arrow over the rider lies on a tilted plate that always faces the camera
    const s = new THREE.Shape().moveTo(0, .5).lineTo(.42, -.18).lineTo(.17, -.18).lineTo(.17, -.5).lineTo(-.17, -.5).lineTo(-.17, -.18).lineTo(-.42, -.18).closePath(); const arrow = this.needle = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .09, bevelEnabled: false }).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: yellow, emissive: yellow, emissiveIntensity: .55, roughness: .5 })); arrow.scale.setScalar(.8); this.arrow = new THREE.Group().add(arrow); this.arrow.rotation.order = 'YXZ'; this.arrow.rotation.x = -.85
  }
  show(on) { this.group.visible = this.arrow.visible = on }
  draw(target, rider, points, time, dt, yaw) {
    this.group.position.set(target.x, 0, target.z); this.light.material.opacity = .5 + Math.sin(time * 3) * .08
    let left = 11, at = { x: rider.x, z: rider.z }, to = points.at(-1); for (const p of points) { const d = Math.hypot(p.x - at.x, p.z - at.z); if (d >= left) { to = { x: at.x + (p.x - at.x) * left / d, z: at.z + (p.z - at.z) * left / d }; break } left -= d; at = p }
    if (Math.hypot(target.x - rider.x, target.z - rider.z) < 14) to = target
    const want = Math.atan2(to.x - rider.x, to.z - rider.z), now = want - yaw, was = this.needle.rotation.y; this.needle.rotation.y = was + Math.atan2(Math.sin(now - was), Math.cos(now - was)) * Math.min(1, dt * 9); this.arrow.rotation.y = yaw; this.arrow.position.set(rider.x, rider.y + 2.5, rider.z)
  }
}
