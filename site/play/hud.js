// What lies over the view: the order, the clock, the map, and the ways to steer.
import { XS, ZS, ROAD } from './town.js'
import { rupiah } from './orders.js'

export const $ = id => document.getElementById(id)
const put = (id, text) => { const e = $(id); if (e.textContent !== text) e.textContent = text }, time = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

export class Input {
  constructor(on) {
    this.keys = new Set(); this.turn = 0; this.touch = false; this.braking = false; this.on = on; const used = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'KeyW', 'KeyA', 'KeyS', 'KeyD']
    addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (on.riding() && used.includes(e.code)) { e.preventDefault(); this.keys.add(e.code); if (this.touch) this.fingers(false) } if (e.repeat) return; ({ KeyH: on.horn, KeyP: on.pause, Escape: on.pause, KeyM: on.mute, KeyR: on.reset })[e.code]?.() })
    addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => this.clear())
    addEventListener('pointerdown', e => { if (e.pointerType === 'touch') this.fingers(true) }, true); if (matchMedia('(hover: none) and (pointer: coarse)').matches) this.fingers(true)
    const pad = $('steer'), slide = e => { const r = pad.getBoundingClientRect(), x = Math.max(-1, Math.min(1, (e.clientX - r.left - r.width / 2) / (r.width * .34))); this.slide = -x; $('knob').style.transform = `translateX(${x * r.width * .3}px)` }, let_go = () => { this.slide = 0; $('knob').style.transform = '' }
    pad.onpointerdown = e => { pad.setPointerCapture(e.pointerId); slide(e) }; pad.onpointermove = e => { if (pad.hasPointerCapture(e.pointerId)) slide(e) }; pad.onpointerup = pad.onpointercancel = let_go; this.slide = 0
    const hold = (id, down, up) => { const b = $(id); b.onpointerdown = e => { b.setPointerCapture(e.pointerId); b.classList.add('down'); down() }; b.onpointerup = b.onpointercancel = () => { b.classList.remove('down'); up?.() } }; hold('t-brake', () => this.braking = true, () => this.braking = false); hold('t-horn', () => on.horn())
  }
  fingers(on) { this.touch = on; $('touch').hidden = !on; document.body.classList.toggle('touch', on) }
  clear() { this.keys.clear(); this.braking = false; this.slide = 0; $('knob').style.transform = '' }
  read() {
    const k = (...c) => c.some(c => this.keys.has(c)), back = k('ArrowDown', 'KeyS') || this.braking, brake = back || k('Space')
    return { gas: k('ArrowUp', 'KeyW') || this.touch && !brake ? 1 : 0, brake: brake ? 1 : 0, back, turn: this.touch ? Math.sign(this.slide) * Math.abs(this.slide) ** 1.4 : (k('ArrowLeft', 'KeyA') ? 1 : 0) - (k('ArrowRight', 'KeyD') ? 1 : 0) }
  }
}

export class Hud {
  constructor(town) {
    this.town = town; this.map = $('map'); this.pen = this.map.getContext('2d'); const K = this.K = 4, M = this.M = 16, c = this.plan = document.createElement('canvas'); c.width = (XS[3] - XS[0] + M * 2) * K; c.height = (ZS[3] - ZS[0] + M * 2) * K; const p = c.getContext('2d'); p.lineCap = 'round'
    for (const [alley, colour, wide] of [[true, '#5d5d59', 3.4], [false, '#a9a9a3', ROAD]]) { p.strokeStyle = colour; p.lineWidth = wide * K; for (const l of town.lines) if (l.alley === alley) { p.beginPath(); p.moveTo((l.a.x - XS[0] + M) * K, (l.a.z - ZS[0] + M) * K); p.lineTo((l.b.x - XS[0] + M) * K, (l.b.z - ZS[0] + M) * K); p.stroke() } }
  }
  order(s) { const carry = s.phase === 'carry'; put('o-step', carry ? 'Deliver' : 'Pick up'); put('o-what', carry ? `${s.dish} for ${s.who}` : s.dish); put('o-where', carry ? s.home.address : `${s.shop.title}, ${s.shop.where}`); $('heat').hidden = !carry }
  say(text, long = 2.2) { const e = $('say'); e.textContent = text; e.classList.add('on'); clearTimeout(this.timer); this.timer = setTimeout(() => e.classList.remove('on'), long * 1000) }
  quiet() { clearTimeout(this.timer); $('say').classList.remove('on') }
  draw(shift, rider, route, cars) {
    put('clock', time(shift.clock)); $('clock').classList.toggle('late', shift.clock < 10.5); put('money', rupiah(shift.money)); put('speed', `${Math.round(Math.abs(rider.speed) * 3.6)} km/h`); put('o-far', `${Math.max(0, Math.round(route.long / 5) * 5)} m`)
    if (shift.phase === 'carry') { $('heat-bar').style.transform = `scaleX(${shift.heat.toFixed(3)})`; put('tip', shift.tip() ? `Tip ${rupiah(shift.tip())}` : 'Cold, no tip') } put('street', this.town.closest(rider.x, rider.z).e.name)
    const box = this.map, dpr = Math.min(devicePixelRatio, 2), w = Math.round(box.clientWidth * dpr); if (!w) return; if (box.width !== w) box.width = box.height = w
    const c = this.pen, zoom = w / 105, { K, M } = this; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, w); c.translate(w / 2, w * .62); c.rotate(rider.heading + Math.PI); c.scale(zoom, zoom); c.translate(-rider.x, -rider.z); c.drawImage(this.plan, XS[0] - M, ZS[0] - M, this.plan.width / K, this.plan.height / K)
    c.strokeStyle = '#ffc61a'; c.lineWidth = 3; c.lineJoin = c.lineCap = 'round'; c.beginPath(); c.moveTo(rider.x, rider.z); for (const p of route.points) c.lineTo(p.x, p.z); c.lineTo(shift.target.x, shift.target.z); c.stroke(); c.fillStyle = '#fff'; for (const o of cars) { c.save(); c.translate(o.x, o.z); c.rotate(-o.heading); c.fillRect(-o.half.x, -o.half.z, o.half.x * 2, o.half.z * 2); c.restore() }
    // The goal stays on the rim when it is too far away
    const a = rider.heading + Math.PI, dx = shift.target.x - rider.x, dz = shift.target.z - rider.z; let x = w / 2 + (dx * Math.cos(a) - dz * Math.sin(a)) * zoom, y = w * .62 + (dx * Math.sin(a) + dz * Math.cos(a)) * zoom; const m = 9 * dpr; x = Math.max(m, Math.min(w - m, x)); y = Math.max(m, Math.min(w - m, y)); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#ffc61a'; c.strokeStyle = '#141414'; c.lineWidth = 2 * dpr; c.beginPath(); c.arc(x, y, 6 * dpr, 0, 7); c.fill(); c.stroke()
    c.translate(w / 2, w * .62); c.fillStyle = '#fff'; c.strokeStyle = '#141414'; c.beginPath(); c.moveTo(0, -9 * dpr); c.lineTo(6.5 * dpr, 7 * dpr); c.lineTo(0, 3.5 * dpr); c.lineTo(-6.5 * dpr, 7 * dpr); c.closePath(); c.fill(); c.stroke()
  }
}
