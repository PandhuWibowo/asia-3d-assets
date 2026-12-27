// Keburu Dingin: a delivery game made with the models of this repository. This file loads them, runs the clock of the page, and moves the camera.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Town, ZS } from './town.js'
import { Rider } from './rider.js'
import { Traffic } from './traffic.js'
import { Crowd } from './crowd.js'
import { Loose } from './loose.js'
import { Heroes, limits, allowed } from './heroes.js'
import { Shift, Marker, rupiah } from './orders.js'
import { Hud, Input, $ } from './hud.js'
import { Sound } from './sound.js'

const { damp, clamp, lerp } = THREE.MathUtils, START = { x: -6.4, z: ZS[1] - 4.95, heading: -Math.PI / 2 }, calm = matchMedia('(prefers-reduced-motion: reduce)').matches
const SEEN = [['underbone_motorcycle', 'Underbone motorcycle'], ['ojol_rider', 'Ojol rider'], ['bakso_cart_printed', 'Bakso cart'], ['kampung_house', 'Kampung house'], ['angkot', 'Angkot'], ['pecel_lele_tent', 'Pecel lele tent']]
const show = what => { document.body.dataset.show = what; $('hud').hidden = what !== 'ride' && what !== 'paused'; ({ title: $('start'), paused: $('resume'), over: $('again'), failed: $('retry') })[what]?.focus({ preventScroll: true }) }, best = { get: () => { try { return +localStorage.keburuDingin || 0 } catch { return 0 } }, set: v => { try { localStorage.keburuDingin = v } catch { } } }

async function load() {
  const bar = $('load-bar'); bar.replaceChildren(...Array.from({ length: 12 }, () => document.createElement('i'))); const response = await fetch('models.json'); if (!response.ok) throw Error(`models.json: ${response.status}`)
  const list = await response.json(), can = limits(), total = Object.values(list).reduce((s, m) => s + m.bytes, 0), got = {}, loader = new GLTFLoader(), pictures = new THREE.TextureLoader(), models = {}, clips = {}, textures = {}
  const tell = () => { const p = Math.min(1, Object.values(got).reduce((s, n) => s + n, 0) / total); bar.setAttribute('aria-valuenow', Math.round(p * 100));[...bar.children].forEach((i, k) => i.classList.toggle('on', p * 12 >= k + .5)) }
  await Promise.all([...Object.entries(list).map(async ([name, { bytes, v }]) => { const f = await loader.loadAsync(`models/${name}.glb?v=${v}`, e => { got[name] = Math.min(e.loaded, bytes); tell() }); got[name] = bytes; tell(); models[name] = f.scene; clips[name] = f.animations }), ...['grass', 'soil', 'paving'].map(async n => { const t = textures[n] = await pictures.loadAsync(`${n}.webp`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8 })])
  $('load-text').textContent = 'Building the town.'; await new Promise(r => setTimeout(r, 30)); Object.defineProperties(models, { textures: { value: textures }, heroes: { value: allowed(list, can) } }); return { models, clips, can }
}

/** A clear late afternoon: the sky, and the light it gives. */
function sky(scene, gl) {
  const dome = new THREE.Mesh(new THREE.SphereGeometry(4000, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: new THREE.Vector3(-.62, .42, .5).normalize() } }, vertexShader: 'varying vec3 d; void main() { d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 d; uniform vec3 sun; void main() { float h = max(d.y, 0.); vec3 c = mix(vec3(.93, .80, .62), vec3(.60, .76, .87), smoothstep(0., .22, h)); c = mix(c, vec3(.22, .45, .72), smoothstep(.15, .9, h)); float s = max(dot(normalize(d), sun), 0.); c += vec3(1., .72, .38) * (pow(s, 6.) * .22 + pow(s, 300.) * 1.5); gl_FragColor = vec4(c, 1.);\n#include <colorspace_fragment>\n}' }))
  const small = new THREE.Scene(), copy = dome.clone(); copy.scale.setScalar(.01); small.add(copy); const soil = new THREE.Mesh(new THREE.CircleGeometry(39, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#8d8468' })); soil.position.y = -1; small.add(soil); const pre = new THREE.PMREMGenerator(gl); scene.environment = pre.fromScene(small, .03, .1, 100).texture; scene.environmentIntensity = .75; pre.dispose(); scene.fog = new THREE.Fog('#e6d3b6', 120, 3600); dome.renderOrder = -1; scene.add(dome); return dome
}

class Game {
  constructor({ models, clips, can }) {
    const canvas = $('game'); this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); this.gl.toneMapping = THREE.NeutralToneMapping; this.gl.toneMappingExposure = 1.05; this.gl.shadowMap.enabled = true; this.scene = new THREE.Scene(); this.dome = sky(this.scene, this.gl)
    this.sun = new THREE.DirectionalLight('#ffdcaa', 3.3); this.sun.castShadow = true; const small = matchMedia('(pointer: coarse)').matches, wide = this.shade = small ? 34 : 48; this.sun.shadow.mapSize.setScalar(small ? 1024 : 2048); Object.assign(this.sun.shadow.camera, { left: -wide, right: wide, top: wide, bottom: -wide, near: 10, far: 260 }); this.sun.shadow.normalBias = .06; this.sun.shadow.bias = -.0004; this.fill = new THREE.HemisphereLight('#dbe8f5', '#9a8663', .85); this.scene.add(this.sun, this.sun.target, this.fill)
    this.town = new Town(models); this.rider = new Rider(models, clips, this.town); this.crowd = new Crowd(models, clips, this.town); this.traffic = new Traffic(models, this.town, clips.ojol_rider_light.find(c => c.name === 'sit')); this.loose = new Loose(this.town); this.marker = new Marker(); this.sound = new Sound(); this.hud = new Hud(this.town)
    this.shift = new Shift(this.town, this.crowd, (what, data) => this.heard(what, data))
    this.scene.add(this.town.group, this.rider.root, this.traffic.group, this.loose.group, this.marker.group, this.marker.arrow, this.crowd.group); this.marker.show(false); this.rider.reset(START.x, START.z, START.heading); this.camera = new THREE.PerspectiveCamera(55, 1, .2, 9000); this.heroes = new Heroes(this, models, can, [this.rider, this.town, this.loose, this.traffic].flatMap(o => o.copies)); this.scene.add(this.heroes.group); this.eye = new THREE.Vector3(); this.look = new THREE.Vector3(); this.yaw = START.heading; this.shake = 0; this.route = { points: [], long: 0 }; this.time = 0; this.since = 0; this.slow = []; this.ratio = Math.min(devicePixelRatio, matchMedia('(pointer: coarse)').matches ? 1.5 : 2); this.riding = false
    this.input = new Input({ riding: () => this.riding, horn: () => this.riding && this.sound.horn(), pause: () => this.pause(), mute: () => { const s = $('sound'); s.checked = !s.checked; this.sound.mute(!s.checked) }, reset: () => this.riding && this.unstick() })
    $('start').onclick = $('restart').onclick = $('again').onclick = () => this.begin(); $('resume').onclick = () => this.pause(false); $('pause').onclick = () => this.pause(true); $('sound').onchange = e => this.sound.mute(!e.target.checked); document.addEventListener('visibilitychange', () => { if (document.hidden) this.pause(true) })
    $('seen').replaceChildren(...SEEN.map(([name, title]) => { const li = document.createElement('li'), a = document.createElement('a'), i = document.createElement('img'); a.href = `../#${name}`; i.src = `../thumbs/${name}.webp`; i.alt = ''; i.loading = 'lazy'; a.append(i, title); li.append(a); return li })); if (best.get()) { $('best-line').hidden = false; $('best-line').textContent = `Your best shift so far: ${rupiah(best.get())}` }
    new ResizeObserver(() => this.fit()).observe(canvas); this.fit(); this.titles(0); this.traffic.draw(); this.rider.draw(); this.crowd.draw(this.camera); this.gl.compile(this.scene, this.camera); this.clock = new THREE.Timer(); this.gl.setAnimationLoop(() => this.frame())
  }
  fit() { const { clientWidth: w, clientHeight: h } = this.gl.domElement; if (!w || !h) return; this.gl.setPixelRatio(this.ratio); this.gl.setSize(w, h, false); this.camera.aspect = w / h; this.wide = w > h; this.camera.updateProjectionMatrix() }
  begin() { this.sound.wake(); this.rider.reset(START.x, START.z, START.heading); this.yaw = START.heading; this.traffic.quiet = false; this.shift.start(this.rider); this.marker.show(true); this.riding = true; this.input.clear(); document.activeElement?.blur(); show('ride'); this.snap = true; this.hud.say('Follow the yellow arrow') }
  pause(on = this.riding) { if (this.shift.over || on === !this.riding) return; this.riding = !on; this.input.clear(); if (on) { this.sound.ride(0, 0, false); show('paused') } else { this.sound.wake(); document.activeElement?.blur(); show('ride') } }
  unstick() { const p = this.town.closest(this.rider.x, this.rider.z), flat = p.e.p.z === p.e.q.z, h = this.rider.heading, ahead = flat ? (Math.sin(h) > 0 ? Math.PI / 2 : -Math.PI / 2) : (Math.cos(h) > 0 ? 0 : Math.PI), side = p.e.alley ? 0 : 1.7; this.rider.reset(p.x + Math.cos(ahead) * side, p.z - Math.sin(ahead) * side, ahead) }
  heard(what, d) {
    if (what === 'order') { this.hud.order(this.shift); this.since = 1 } else if (what === 'taken') { this.hud.order(d); this.sound.taken(); this.hud.say(`+${Math.round(d.more)} seconds. Go to ${d.home.address}`); this.since = 1 }
    else if (what === 'paid') { this.sound.paid(d.heat > .5); this.hud.say(`${d.heat > .5 ? 'Still hot' : d.tip ? 'Lukewarm' : 'Cold'}. +${rupiah(d.paid)}`) }
    else { this.riding = false; this.sound.ride(0, 0, false); this.sound.over(); this.marker.show(false); const s = this.shift, old = best.get(); if (s.money > old) best.set(s.money); $('total').textContent = rupiah(s.money); $('s-done').textContent = s.done; $('s-hot').textContent = `${s.hot} of ${s.done}`; $('s-best').textContent = s.money > old ? 'This one' : rupiah(old); this.hud.quiet(); show('over') }
  }
  hurt({ crash, bump }) {
    if (crash) { const lost = this.shift.spill(clamp(crash * .022, .06, .3)); this.sound.crash(crash); this.shake = calm ? 0 : Math.min(.35, crash * .03); if (lost) this.hud.say(`Spilled. Tip down ${rupiah(lost)}`, 1.4) }
    if (bump) { const lost = this.shift.spill(clamp((bump - 6) * .025, .04, .18)); this.sound.bump(); if (lost) this.hud.say(`Speed bump. Tip down ${rupiah(lost)}`, 1.4) }
  }
  step(dt) {
    const ride = this.riding, over = document.body.dataset.show === 'paused'; if (over) return; const input = ride ? this.input.read() : { gas: 0, brake: 1, turn: 0 }
    if (ride || Math.abs(this.rider.speed) > .3) { if (!ride) input.brake = this.rider.speed > .3 ? .5 : 0; this.hurt(this.rider.step(dt, input)); this.hurt(this.traffic.bump(this.rider, dt)); if (this.loose.step(dt, this.rider)) this.sound.tok() } else this.loose.step(dt, { x: 1e6, z: 0, speed: 0 })
    for (const car of this.traffic.step(dt, ride ? this.rider : { x: 1e6, z: 0 })) if (ride && Math.hypot(car.x - this.rider.x, car.z - this.rider.z) < 30) this.sound.horn(car.name !== 'becak'); this.crowd.step(dt, this.rider); const was = Math.ceil(this.shift.clock); this.shift.step(dt, this.rider); if (ride) { this.sound.ride(this.rider.speed, input.gas, this.riding); if (this.riding && this.shift.clock < 10 && Math.ceil(this.shift.clock) !== was) this.sound.tick(); const near = this.shift.phase === 'fetch' && this.shift.shop.name.startsWith('bakso') && Math.hypot(this.shift.target.x - this.rider.x, this.shift.target.z - this.rider.z) < 26; if (near && this.time - (this.tok ?? -9) > 2.4) { this.tok = this.time; this.sound.tok() } }
  }
  frame() {
    this.clock.update(); const real = this.clock.getDelta(), dt = Math.min(real, .1), n = Math.max(1, Math.ceil(dt / (1 / 60) - .2)); this.time += dt; for (let i = 0; i < n; i++) this.step(dt / n)
    this.rider.draw(); this.traffic.draw(); if (this.loose.moving) this.loose.draw(); this.since += dt; if (this.shift.target && this.riding) { if (this.since > .2) { this.since = 0; this.route = this.town.route(this.rider, this.shift.target) } this.marker.draw(this.shift.target, this.rider, this.route.points, this.time, dt, this.yaw); this.hud.draw(this.shift, this.rider, this.route, this.traffic.cars) }
    this.shift.over ? this.titles(dt) : this.chase(dt); this.dome.position.copy(this.camera.position); this.crowd.draw(this.camera); this.town.thin(this.camera); this.heroes.draw(dt); const s = .25, ahead = this.shade * .45, at = this.rider, cx = Math.round((at.x + Math.sin(this.yaw) * ahead) / s) * s, cz = Math.round((at.z + Math.cos(this.yaw) * ahead) / s) * s; this.sun.target.position.set(cx, 0, cz); this.sun.position.set(cx - 74, 72, cz + 60); this.gl.render(this.scene, this.camera); this.adapt(real)
  }
  /** Behind the rider, a little late in the turns, and never inside a house. */
  chase(dt) {
    const r = this.rider, v = clamp(Math.abs(r.speed) / 15, 0, 1), d = r.heading - this.yaw; this.yaw += Math.atan2(Math.sin(d), Math.cos(d)) * (this.snap ? 1 : 1 - Math.exp(-dt * 4.6)); const s = Math.sin(this.yaw), c = Math.cos(this.yaw), far = (this.wide ? 4.9 : 5.8) + v * 1.3; let back = 1
    for (let k = 1.2; k <= far + .4; k += .4) { const x = r.x - s * k, z = r.z - c * k; if (this.town.around(x, z).some(b => (b.x1 - b.x0) * (b.z1 - b.z0) > 9 && b.name !== 'paddy_field' && x > b.x0 - .35 && x < b.x1 + .35 && z > b.z0 - .35 && z < b.z1 + .35)) break; back = k }
    this.back = this.snap ? back : damp(this.back, Math.min(back, far), back < this.back ? 14 : 3, dt); const high = lerp(3.1, 2.35, clamp(this.back / far, 0, 1)); this.eye.set(r.x - s * this.back, r.y * .4 + high, r.z - c * this.back); this.look.set(r.x + s * 3.6, 1.2 + r.y * .4, r.z + c * 3.6); this.shake = damp(this.shake, 0, 6, dt); if (this.shake > .002) this.eye.add(new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(this.shake)); this.snap = false; this.aim((this.wide ? 56 : 70) + v * 9, dt)
  }
  /** Around the parked motorcycle, for the title, with the warung behind it, and for the end. */
  titles(dt) { const r = this.rider, a = r.heading + (this.shift.target ? .42 : this.wide ? 1.12 : .8) + (calm ? 0 : Math.sin(this.time * .12) * .2), far = this.wide ? 4.3 : 6.4; this.eye.set(r.x + Math.sin(a) * far, 1.35, r.z + Math.cos(a) * far); this.look.set(r.x, this.wide ? 1.5 : -.75, r.z); if (this.wide) { const side = -1.25; this.look.x += Math.cos(a) * side; this.look.z -= Math.sin(a) * side } this.aim(this.wide ? 46 : 58, dt) }
  aim(fov, dt) { this.camera.position.copy(this.eye); this.camera.lookAt(this.look); const f = dt ? damp(this.camera.fov, fov, 5, dt) : fov; if (Math.abs(f - this.camera.fov) > .01) { this.camera.fov = f; this.camera.updateProjectionMatrix() } }
  /** Shows fewer heroes, then draws fewer pixels, and then no shadows, on a device that cannot keep up. */
  adapt(real) { if (document.hidden || real > .5) return; this.slow.push(real); if (this.slow.length < 50) return; const mid = this.slow.sort((a, b) => a - b)[25]; this.slow = []; if (mid < .024) { this.heroes.again(); return } if (this.heroes.less()) return; if (this.ratio > .8) { this.ratio = Math.max(.75, this.ratio * .8); this.fit() } else if (mid > .032 && this.sun.castShadow) this.sun.castShadow = false }
}

$('retry').onclick = () => location.reload()
try { const all = await load(); globalThis.game = new Game(all); show('title') } catch (e) { console.error(e); $('why').textContent = /WebGL/i.test(e.message) ? 'This browser cannot draw in 3D (WebGL is off). Try another browser, or switch on hardware acceleration.' : 'A file did not arrive. Check your connection.'; show('failed') }
