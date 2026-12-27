// New colours for a model: finds the colours it has, shows other ones in the 3D view, and paints them into the file that is downloaded.
// All sums are made in OKLab, where equal steps look equally large. A picture keeps its grain, dirt, and shade; only the colour moves.
import * as THREE from 'three'
import { read, recolour, picture, blob } from './glb.js'

const MOST = 6, linear = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, screen = v => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v))
const LINEAR = Float32Array.from({ length: 256 }, (_, i) => linear(i / 255)), BYTE = Uint8ClampedArray.from({ length: 4096 }, (_, i) => Math.round(screen(i / 4095) * 255))
export function lab(r, g, b, out = [0, 0, 0]) {
  const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b)
  out[0] = .2104542553 * l + .793617785 * m - .0040720468 * s; out[1] = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s; out[2] = .0259040371 * l + .7827717662 * m - .808675766 * s; return out
}
export function rgb(L, a, b, out = [0, 0, 0]) {
  const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3
  out[0] = 4.0767416621 * l - 3.3077115913 * m + .2309699292 * s; out[1] = -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s; out[2] = -.0041960863 * l - .7034186147 * m + 1.707614701 * s; return out
}
export const toHex = c => '#' + c.map(v => Math.round(screen(clamp(v)) * 255).toString(16).padStart(2, '0')).join(''), fromHex = h => [1, 3, 5].map(i => linear(parseInt(h.slice(i, i + 2), 16) / 255))
const apart = (p, q) => ((p[0] - q[0]) * .45) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2

/** Moves one colour. from, to = lists of colours in OKLab; a colour between two of them moves a part of the way with each.
    Paint under dust, or paler paint, moves only as far as there is paint in it, so dirt, chrome, and rubber stay what they are. Has to say the same as MOVE below. */
function shift(c, from, to, near) {
  let sum = 0; const n = from.length, base = c[0]
  for (let i = 0; i < n; i++) { const f = from[i], d = apart(c, f), w = 1 / (d + 1e-4) ** 2, s = f[1] * f[1] + f[2] * f[2]; sum += w; near[i] = w * (s > .002 ? clamp((c[1] * f[1] + c[2] * f[2]) / s, 0, 1.2) : n > 1 ? 1 - smooth(.012, .04, d) : 1) }
  let L = c[0], a = c[1], b = c[2]
  for (let i = 0; i < n; i++) { const w = near[i] / sum, f = from[i], t = to[i]; L += w * ((t[0] <= f[0] ? base * t[0] / f[0] : 1 - (1 - base) * (1 - t[0]) / Math.max(1 - f[0], 1e-3)) - base); a += w * (t[1] - f[1]); b += w * (t[2] - f[2]) }
  c[0] = L; c[1] = a; c[2] = b; return c
}
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }
const MOVE = `
uniform int paints, paintMark; uniform vec3 paintFrom[${MOST}]; uniform vec3 paintTo[${MOST}];
vec3 toLab(vec3 c) { vec3 q = pow(max(mat3(.4122214708, .2119034982, .0883024619, .5363325363, .6806995451, .2817188376, .0514459929, .1073969566, .6299787005) * c, 0.), vec3(1. / 3.)); return mat3(.2104542553, 1.9779984951, .0259040371, .793617785, -2.428592205, .7827717662, -.0040720468, .4505937099, -.808675766) * q; }
vec3 toRgb(vec3 c) { vec3 q = mat3(1., 1., 1., .3963377774, -.1055613458, -.0894841775, .2158037573, -.0638541728, -1.291485548) * c; q = q * q * q; return clamp(mat3(4.0767416621, -1.2684380046, -.0041960863, -3.3077115913, 2.6097574011, -.7034186147, .2309699292, -.3413193965, 1.707614701) * q, 0., 1.); }
vec3 repaint(vec3 c) {
  if (paints == 0) return paintMark == 0 ? mix(c, vec3(1., .56, .01), .7) : c; vec3 p = toLab(c), q = p; float near[${MOST}], sum = 0., least = 9.; int best = 0;
  for (int i = 0; i < ${MOST}; i++) { if (i >= paints) break; vec3 f = paintFrom[i], e = p - f; e.x *= .45; float d = dot(e, e), k = d + 1e-4, w = 1. / (k * k), s = dot(f.yz, f.yz); sum += w; near[i] = w * (s > .002 ? clamp(dot(p.yz, f.yz) / s, 0., 1.2) : paints > 1 ? 1. - smoothstep(.012, .04, d) : 1.); if (d < least) { least = d; best = i; } }
  if (best == paintMark) return mix(c, vec3(1., .56, .01), .7);
  for (int i = 0; i < ${MOST}; i++) { if (i >= paints) break; vec3 f = paintFrom[i], t = paintTo[i]; float w = near[i] / sum; q.x += w * ((t.x <= f.x ? p.x * t.x / f.x : 1. - (1. - p.x) * (1. - t.x) / max(1. - f.x, 1e-3)) - p.x); q.yz += w * (t.yz - f.yz); }
  return toRgb(q);
}
`
// A screen shows the same picture as its colour and as its light
const EMIT = `#ifdef USE_EMISSIVEMAP
totalEmissiveRadiance *= repaint(texture2D(emissiveMap, vEmissiveMapUv).rgb);
#endif`, vectors = () => ({ value: Array.from({ length: MOST }, () => new THREE.Vector3()) }), numbers = m => m.userData.paint ??= { paints: { value: 0 }, paintMark: { value: -1 }, paintFrom: vectors(), paintTo: vectors() }
/** Teaches a material to show moved colours. Call it from onBeforeCompile. */
export function paintable(material, shader) {
  Object.assign(shader.uniforms, numbers(material)); shader.fragmentShader = MOVE + shader.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = repaint(diffuseColor.rgb);').replace('#include <emissivemap_fragment>', EMIT)
}

/** A plain word for a colour, so that nobody has to tell the swatches apart by eye. */
export function word([L, a, b]) {
  const c = Math.hypot(a, b), h = (Math.atan2(b, a) * 180 / Math.PI + 360) % 360; if (L < .25 && c < .06) return 'black'; if (c < .028) return L > .92 ? 'white' : L > .74 ? 'light grey' : L > .45 ? 'grey' : 'dark grey'
  const n = h < 12 || h >= 340 ? 'pink' : h < 42 ? 'red' : h < 78 ? 'orange' : h < 112 ? 'yellow' : h < 162 ? 'green' : h < 215 ? 'teal' : h < 282 ? 'blue' : 'purple'
  if (h >= 30 && h < 112 && c < .075) return L > .8 ? 'cream' : L > .55 ? 'beige' : 'brown'; if (n === 'orange' && L < .62) return 'brown'; if (n === 'pink' && L < .5) return 'dark red'; return (L < .42 ? 'dark ' : L > .84 && n !== 'yellow' ? 'light ' : '') + n
}
/** The few colours that make up most of a picture: points = [L, a, b, weight][]. Seeds as far apart as possible, then the usual rounds of averaging. */
export function families(points) {
  const total = points.reduce((s, p) => s + p[3], 0) || 1, mean = list => { let w = 0; const m = [0, 0, 0]; for (const p of list) { w += p[3]; for (let k = 0; k < 3; k++) m[k] += p[k] * p[3] } return w ? [...m.map(v => v / w), w / total] : null }
  let mids = [mean(points)]; if (!mids[0]) return []
  const sorted = () => { const groups = mids.map(() => []); for (const p of points) { let best = 0, d = Infinity; mids.forEach((m, i) => { const e = apart(p, m); if (e < d) { d = e; best = i } }); groups[best].push(p) } return groups }
  while (mids.length < MOST + 2) {
    const far = points.map(p => [Math.min(...mids.map(m => apart(p, m))), p]).filter(x => x[0] > .0085).sort((x, y) => y[0] - x[0]); if (far.reduce((s, x) => s + x[1][3], 0) < total * .02) break
    mids.push(far[Math.floor(far.length * .1)][1].slice(0, 3)); for (let r = 0; r < 6; r++) mids = sorted().map(mean).filter(Boolean)
  }
  for (let again = true; again && mids.length > 1;) { again = false; for (let i = 0; i < mids.length && !again; i++) for (let j = i + 1; j < mids.length; j++) if (apart(mids[i], mids[j]) < .0052) { const [p, q] = [mids[i], mids[j]], w = p[3] + q[3]; mids[i] = [0, 1, 2].map(k => (p[k] * p[3] + q[k] * q[3]) / w).concat(w); mids.splice(j, 1); again = true; break } }
  // The middle of a group is a little washed out by edges and dirt. What most of it looks like is where it is densest.
  const groups = sorted(); mids = mids.map((m, i) => { let c = m; for (let r = 0; r < 3; r++) { const close = groups[i].map(p => [apart(p, c), p]).sort((x, y) => x[0] - y[0]); c = mean(close.slice(0, Math.max(1, Math.ceil(close.length * .5))).map(x => x[1])) ?? c } return [c[0], c[1], c[2], m[3]] })
  return mids.filter(m => m[3] > .012 || mids.length === 1).sort((p, q) => q[3] - p[3]).slice(0, MOST)
}

// A hero has one picture for everything solid: its parts are called by their colour alone
const titled = (n, asset) => { if (n === asset + '_main') return ''; if (n === asset + '_clear') return 'Glass'; const t = (n.startsWith(asset + '_') ? n.slice(asset.length + 1) : n).replaceAll('_', ' ').trim() || n; return t[0].toUpperCase() + t.slice(1) }, canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c }
/** Reads a picture into numbers, no larger than most on its longer side. */
function pixels(image, most = Infinity) { const k = Math.min(1, most / Math.max(image.width, image.height)), w = Math.max(1, Math.round(image.width * k)), h = Math.max(1, Math.round(image.height * k)), c = canvas(w, h), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(image, 0, 0, w, h); return { w, h, c, x, data: x.getImageData(0, 0, w, h) } }

/** The colours of a loaded model. parts = [{id, name, word, hex, seen, members: [{material, from}]}], what one sees most of comes first, and real colours before black, white, and grey.
    asset = its name in the pack, gl = a renderer that may be used for a moment to find out what can be seen. */
export class Paint {
  constructor(model, asset, gl) {
    this.model = model; this.materials = new Map(); const seen = this.survey(model, gl), all = [...seen.values()].reduce((s, r) => s + r.count, 0) || 1; let list = []
    for (const [name, r] of seen) {
      const x = this.materials.get(name)[0], base = x.color.toArray(), share = r.count / all, title = titled(name, asset)
      if (!x.map?.image || !r.points.length) { const l = lab(...base); list.push({ name: title, lab: l, hex: toHex(base), seen: share, members: [{ material: name, from: null }] }); continue }
      for (const f of families(r.points)) list.push({ name: title, lab: f.slice(0, 3), hex: toHex(rgb(f[0], f[1], f[2])), seen: share * f[3], members: [{ material: name, from: f.slice(0, 3) }] })
    }
    // The same real colour on two materials, like a body and its roof, is one choice. Black, white, and grey parts stay apart.
    list.sort((p, q) => q.seen - p.seen); this.parts = []; for (const p of list) { const twin = Math.hypot(p.lab[1], p.lab[2]) > .05 && this.parts.find(q => apart(p.lab, q.lab) < .0009 && Math.abs(p.lab[0] - q.lab[0]) < .06 && !q.members.some(m => m.material === p.members[0].material)); if (twin) { twin.members.push(...p.members); twin.seen += p.seen; if (p.name && twin.name && !twin.name.includes(' and ')) twin.name += ` and ${p.name[0].toLowerCase()}${p.name.slice(1)}` } else this.parts.push(p) }
    const weight = p => p.seen * (Math.hypot(p.lab[1], p.lab[2]) > .045 ? 3 : 1); this.parts.sort((p, q) => weight(q) - weight(p)).forEach((p, i) => { p.id = i; p.word = word(p.lab); const last = p.word.split(' ').pop(); p.text = !p.name ? p.word[0].toUpperCase() + p.word.slice(1) : p.name.toLowerCase().includes(last) ? p.name : `${p.name}, ${p.word}` }); this.changed = new Map()
  }
  /** Looks at the model from all sides and counts what each material shows, and in which colours. */
  survey(model, gl) {
    const N = 144, meshes = [], ids = new Map(), plain = [], numbered = [], out = new Map(); model.updateWorldMatrix(true, true)
    model.traverse(m => {
      if (!m.isMesh) return; const own = [m.material].flat(); meshes.push([m, m.material]); for (const x of own) {
        if (!this.materials.has(x.name)) { this.materials.set(x.name, []); out.set(x.name, { count: .5, points: [] }) } if (!this.materials.get(x.name).includes(x)) this.materials.get(x.name).push(x); x.userData.was ??= { color: x.color.clone(), glow: x.emissive?.clone() }
        if (ids.has(x)) continue; const i = plain.length, look = { side: x.side, map: x.map, alphaTest: x.map && (x.transparent || x.alphaTest) ? .4 : 0, toneMapped: false, fog: false }; ids.set(x, i); const root = '#include <opaque_fragment>', a = new THREE.MeshBasicMaterial({ ...look, color: x.userData.was.color }), b = new THREE.MeshBasicMaterial({ ...look })
        a.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace(root, root + '\ngl_FragColor = vec4(sqrt(clamp(diffuseColor.rgb, 0., 1.)), 1.);') }; b.onBeforeCompile = s => { s.uniforms.number = { value: i }; s.fragmentShader = 'uniform float number;\n' + s.fragmentShader.replace(root, root + '\ngl_FragColor = vec4((number + 1.) / 255., 0., 0., 1.);') }; plain.push(a); numbered.push(b)
      }
    })
    const names = [...ids.keys()].map(x => x.name), box = new THREE.Box3().setFromObject(model), mid = box.getCenter(new THREE.Vector3()), r = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 1e-3), eye = new THREE.OrthographicCamera(-r, r, r, -r, r * .01, r * 4), into = new THREE.WebGLRenderTarget(N, N), scene = new THREE.Scene(), home = model.parent, was = { clear: gl.getClearColor(new THREE.Color()), alpha: gl.getClearAlpha(), shadow: gl.shadowMap.enabled, target: gl.getRenderTarget() }, dress = to => { for (const [m, own] of meshes) m.material = Array.isArray(own) ? own.map(x => to[ids.get(x)]) : to[ids.get(own)] }, A = new Uint8Array(N * N * 4), B = new Uint8Array(N * N * 4)
    scene.add(model); gl.shadowMap.enabled = false; gl.setClearColor(0, 0); gl.setRenderTarget(into)
    for (const [x, y, z] of [[.6, .35, 1], [-.6, .35, 1], [.9, .5, -.8], [-.9, .5, -.8], [1, .1, .1], [-1, .1, .1], [0, .15, 1], [0, 1, .3]]) {
      eye.position.set(x, y, z).normalize().multiplyScalar(r * 2).add(mid); eye.lookAt(mid); for (const [to, data] of [[plain, A], [numbered, B]]) { dress(to); gl.clear(); gl.render(scene, eye); gl.readRenderTargetPixels(into, 0, 0, N, N, data) }
      for (let i = 0; i < N * N; i++) { const n = B[i * 4] - 1, at = out.get(names[n]); if (!at) continue; at.count++; if (at.points.length < 6000 || Math.random() < .2) { const c = lab((A[i * 4] / 255) ** 2, (A[i * 4 + 1] / 255) ** 2, (A[i * 4 + 2] / 255) ** 2); c.push(1); at.points.length < 6000 ? at.points.push(c) : at.points[Math.random() * 6000 | 0] = c } }
    }
    for (const [m, own] of meshes) m.material = own; home ? home.add(model) : model.removeFromParent(); gl.setRenderTarget(was.target); gl.setClearColor(was.clear, was.alpha); gl.shadowMap.enabled = was.shadow; into.dispose(); [...plain, ...numbered].forEach(m => m.dispose())
    for (const [name, r] of out) { const x = this.materials.get(name)[0]; if (x.map?.image && r.points.length < 40) r.points = this.whole(x) } return out
  }
  /** Colours from all over a picture, for a part that hides inside. */
  whole(x) { const { data } = pixels(x.map.image, 64), c = x.userData.was.color, out = []; for (let i = 0; i < data.data.length; i += 4) if (data.data[i + 3] > 100) out.push([...lab(LINEAR[data.data[i]] * c.r, LINEAR[data.data[i + 1]] * c.g, LINEAR[data.data[i + 2]] * c.b), 1]); return out }
  /** All colours that share a material, with the ones they turn into. */
  of(material) { return this.parts.flatMap(p => p.members.filter(m => m.material === material && m.from).map(m => ({ id: p.id, from: m.from, to: this.changed.has(p.id) ? lab(...fromHex(this.changed.get(p.id))) : m.from }))) }
  /** Shows a new colour for one part; without hex it goes back to its own. */
  set(id, hex) {
    const p = this.parts[id]; if (!hex || hex === p.hex) { this.changed.delete(id); hex = null } else this.changed.set(id, hex)
    for (const m of p.members) for (const x of this.materials.get(m.material)) { if (m.from) { this.tell(x); continue } const { color, glow } = x.userData.was; x.color.copy(color); if (hex) x.color.setRGB(...fromHex(hex)); if (glow) x.emissive.copy(hex && glow.getHex() ? shine(fromHex(hex), glow) : glow) }
  }
  tell(x, lit = -1) { const u = numbers(x), mine = this.of(x.name), i = mine.findIndex(q => q.id === lit); u.paintMark.value = i; u.paints.value = i >= 0 || mine.some(q => this.changed.has(q.id)) ? mine.length : 0; mine.forEach((q, k) => { u.paintFrom.value[k].fromArray(q.from); u.paintTo.value[k].fromArray(q.to) }) }
  /** Lights up one part, so that one sees what a swatch belongs to; without id nothing. */
  mark(id) { const p = this.parts[id]; for (const [name, list] of this.materials) { const m = p?.members.find(m => m.material === name); for (const x of list) { if (x.map && this.of(name).length) this.tell(x, m ? id : -1); else numbers(x).paintMark.value = m ? 0 : -1 } } }
  reset() { for (const id of [...this.changed.keys()]) this.set(id) }
  /** What Shuffle may change: real colours. Black, white, grey, skin, and hair stay. */
  get lively() { return this.parts.filter(p => Math.hypot(p.lab[1], p.lab[2]) >= .045 && !p.members.some(m => /skin|head|face|lash|brow|eye|hair/.test(m.material))) }
  /** Turns all of them by the same angle, so that they still go together. */
  shuffle(turn = Math.random() * 5 + .6) { for (const p of this.lively) { const [L, a, b] = p.lab; const c = Math.cos(turn), s = Math.sin(turn); this.set(p.id, toHex(rgb(L, a * c - b * s, a * s + b * c))) } }
  /** The part that was hit in the 3D view. */
  hit({ object, face, uv }) {
    const x = [object.material].flat()[face?.materialIndex ?? 0], mine = this.of(x.name); if (!mine.length || !uv || !x.map) return this.parts.find(p => p.members.some(m => m.material === x.name))
    const { w, h, data } = pixels(x.map.image, 1024), u = uv.x - Math.floor(uv.x), v = uv.y - Math.floor(uv.y), j = (Math.min(h - 1, Math.floor(v * h)) * w + Math.min(w - 1, Math.floor(u * w))) * 4, base = x.userData.was.color, c = lab(LINEAR[data.data[j]] * base.r, LINEAR[data.data[j + 1]] * base.g, LINEAR[data.data[j + 2]] * base.b); return this.parts[mine.reduce((p, q) => apart(c, q.from) < apart(c, p.from) ? q : p).id]
  }
  /** Short text for an address, like bus_livery.2f7d5a=ffc61a: material, its own colour, new colour. A hero has other materials, there the own colour finds the part. */
  get code() { return [...this.changed].map(([id, hex]) => `${this.parts[id].members[0].material}.${this.parts[id].hex.slice(1)}=${hex.slice(1)}`).join(',') }
  set code(text) {
    this.reset(); for (const one of text.split(',')) {
      const m = /^([\w.-]+)\.([0-9a-f]{6})=([0-9a-f]{6})$/.exec(one); if (!m) continue; const c = lab(...fromHex('#' + m[2])), same = this.parts.filter(p => p.members.some(q => q.material === m[1])), near = (same.length ? same : this.parts.filter(p => apart(c, p.lab) < .012)).sort((p, q) => apart(c, p.lab) - apart(c, q.lab))[0]; if (near) this.set(near.id, '#' + m[3])
    }
  }
  /** What recolour() in glb.js needs for this file. Pictures are painted anew in their full size. */
  async changes(file) {
    const out = {}; for (const id of this.changed.keys()) for (const { material, from } of this.parts[id].members) {
      if (out[material]) continue; const { color, glow } = this.materials.get(material)[0].userData.was
      if (!from) { const c = fromHex(this.changed.get(id)); out[material] = { factor: c, ...glow?.getHex() ? { glow: shine(c, glow).toArray() } : {} }; continue }
      const old = picture(file, material), mine = this.of(material); if (old) out[material] = { factor: [1, 1, 1], picture: await repaint(old, mine.map(q => q.from), mine.map(q => q.to), color.toArray()) }
    } return out
  }
}
const shine = (c, was) => { const m = Math.max(...c, 1e-3), k = Math.max(was.r, was.g, was.b); return new THREE.Color(c[0] / m * k, c[1] / m * k, c[2] / m * k) }
/** The same sum as in the 3D view, for every pixel. Neighbours are often the same, so the last answers are kept. */
async function repaint({ data, type }, from, to, base) {
  const image = await createImageBitmap(new Blob([data], { type }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), { c, x, data: d } = pixels(image), p = d.data, near = new Float64Array(MOST), v = [0, 0, 0], keys = new Int32Array(65536).fill(-1), kept = new Uint32Array(65536), out = new Uint32Array(p.buffer); image.close()
  for (let i = 0; i < out.length; i++) {
    const n = out[i], k = n & 0xffffff, s = Math.imul(k, 0x9E3779B1) >>> 16; if (keys[s] !== k) { lab(LINEAR[p[i * 4]] * base[0], LINEAR[p[i * 4 + 1]] * base[1], LINEAR[p[i * 4 + 2]] * base[2], v); shift(v, from, to, near); rgb(v[0], v[1], v[2], v); keys[s] = k; kept[s] = BYTE[clamp(v[0]) * 4095 | 0] | BYTE[clamp(v[1]) * 4095 | 0] << 8 | BYTE[clamp(v[2]) * 4095 | 0] << 16 } out[i] = n & 0xff000000 | kept[s]
    if (!(i & 4194303) && i) await new Promise(r => setTimeout(r))
  }
  x.putImageData(d, 0, 0); const b = await new Promise(r => c.toBlob(r, type, .97)); return { data: new Uint8Array(await b.arrayBuffer()), type: b.type }
}
/** The model as a file, in the colours that are on the screen. */
export async function painted(buffer, paint, gltf) { let file = read(buffer); if (gltf) file = await plain(file, gltf); return paint.changed.size ? recolour(file, await paint.changes(file)) : file }
/** The same file without Draco and WebP, because not every engine reads them. gltf = what the loader made of it. */
export async function plain(file, gltf) {
  const json = structuredClone(file.json), bins = [], views = []; let long = 0
  const add = (data, more = {}) => { const gap = (4 - long % 4) % 4; if (gap) bins.push(new Uint8Array(gap)); views.push({ buffer: 0, byteOffset: long + gap, byteLength: data.byteLength, ...more }); bins.push(new Uint8Array(data.buffer, data.byteOffset, data.byteLength)); long += gap + data.byteLength; return views.length - 1 }, NAMES = { position: 'POSITION', normal: 'NORMAL', uv: 'TEXCOORD_0', uv1: 'TEXCOORD_1', color: 'COLOR_0' }, done = new Set()
  gltf.scene.traverse(m => {
    const at = m.isMesh && gltf.parser.associations.get(m); if (!at || done.has(at.meshes + '/' + (at.primitives ?? 0))) return; done.add(at.meshes + '/' + (at.primitives ?? 0)); const p = json.meshes[at.meshes].primitives[at.primitives ?? 0], g = m.geometry
    for (const [k, name] of Object.entries(NAMES)) { const a = g.attributes[k]; if (!a || p.attributes[name] === undefined) continue; const x = json.accessors[p.attributes[name]]; x.bufferView = add(a.array, { target: 34962 }); x.componentType = 5126; delete x.byteOffset; delete x.normalized; if (name === 'POSITION') { g.computeBoundingBox(); x.min = g.boundingBox.min.toArray(); x.max = g.boundingBox.max.toArray() } }
    if (g.index) { const x = json.accessors[p.indices], a = g.index.array; x.bufferView = add(a, { target: 34963 }); x.componentType = a.BYTES_PER_ELEMENT === 2 ? 5123 : 5125; delete x.byteOffset } delete p.extensions?.KHR_draco_mesh_compression; if (p.extensions && !Object.keys(p.extensions).length) delete p.extensions
  })
  for (const i of json.images ?? []) { const v = file.json.bufferViews[i.bufferView]; let data = file.bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength), type = i.mimeType; if (type === 'image/webp') { const image = await createImageBitmap(new Blob([data], { type }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), { c, data: d } = pixels(image); let clear = false; for (let k = 3; k < d.data.length && !clear; k += 4) clear = d.data[k] < 255; const b = await new Promise(r => c.toBlob(r, clear ? 'image/png' : 'image/jpeg', .95)); image.close(); data = new Uint8Array(await b.arrayBuffer()); type = b.type } i.bufferView = add(data); i.mimeType = type }
  for (const t of json.textures ?? []) if (t.extensions?.EXT_texture_webp) { t.source = t.extensions.EXT_texture_webp.source; delete t.extensions }
  const gone = ['KHR_draco_mesh_compression', 'EXT_texture_webp']; for (const k of ['extensionsUsed', 'extensionsRequired']) { json[k] = (json[k] ?? []).filter(e => !gone.includes(e)); if (!json[k].length) delete json[k] }
  const all = new Uint8Array(long); let at = 0; for (const b of bins) { all.set(b, at); at += b.length } json.bufferViews = views; return { json, bin: all }
}
export const save = (file, name) => { const a = document.createElement('a'), url = URL.createObjectURL(blob(file.json, file.bin)); a.href = url; a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 60000) }
