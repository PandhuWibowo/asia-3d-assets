// The town: which model stands where, the ground under it, what is solid, and the streets as a graph.
// One unit is one metre, north is -z, and every model faces +z until it is turned.
import * as THREE from 'three'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'

export const ROAD = 7, WALK = 1.8, KERB = .12, XS = [-96, -32, 32, 96], ZS = [-72, -24, 24, 72]
const FAR = ['volcano', 'tower_glass', 'tower_ribbon', 'tower_fins'], EDGE = ROAD / 2 + WALK, ACROSS = ['Jl. Melati', 'Jl. Kenanga', 'Jl. Cempaka', 'Jl. Flamboyan'], DOWN = ['Jl. Mangga', 'Jl. Rambutan', 'Jl. Manggis', 'Jl. Belimbing']
const ray = new THREE.Raycaster(), both = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })
const TURN = { s: 0, n: Math.PI, e: Math.PI / 2, w: -Math.PI / 2 }, WALLS = ['#ffffff', '#fff0c8', '#d3f0e6', '#ffdccb', '#dbe8fb', '#fffaf0', '#eef6cf', '#fbe2ea']
export const PAINTED = { kampung_house: ['wall', 'wall_white'], shophouse: ['wall_white', 'wall_b'], cluster_house: ['paint_white', 'wall_cream'], maxi_scooter_elegant: ['paint'], maxi_scooter_sport: ['paint'], underbone_motorcycle_light: ['paint'], luxury_mpv: ['paint'] }, DYES = ['#f4f4f2', '#23272e', '#a3262a', '#2f5fa8', '#d9d2c3', '#5b2333']

const PEOPLE = /_(man|woman|rider|rider_light|officer)$|^shopkeeper$|^farmer$/, HOUSES = /house|joglo|mosque|kiosk|warung|market|shop|station|post|paddy|tent|stall/, LAMP = { lamp_red: '#ff3524', lamp_amber: '#ffb21a', lamp_green: '#39ff7a' }

/** The street signs on a traffic light, which the town leaves out. */
export const signs = m => m.name.startsWith('sign') && !m.name.startsWith('signals') || m.parent.name === 'sign'

/** The same numbers on every visit, so the town never changes. */
export function dice(seed) { return () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }

/** Joins the meshes of a model into a few: one for all plain colours, one for paint that differs per house, and one per texture. */
export function flatten(root, painted = [], skip) {
  const piles = new Map(); root.updateWorldMatrix(true, true); const home = root.matrixWorld.clone().invert()
  root.traverse(m => {
    if (!m.isMesh || skip?.(m)) return
    const x = m.material, glows = x.emissiveIntensity * Math.max(...x.emissive) > .05, own = x.map || x.emissiveMap || x.transparent || glows, key = own ? (painted.includes(x.name) ? 'paint' : '') + x.uuid : x.name.startsWith('lamp_') ? x.name : (painted.includes(x.name) ? 'paint' : x.metalness > .5 ? 'metal' : 'plain') + x.side
    // Leaves get a material without shine, or the sky turns them grey. Glass of a hero has bumps, and stays as it is
    if (!piles.has(key)) piles.set(key, { shapes: [], name: x.name, paint: key.startsWith('paint'), material: own ? (x.map && (x.transparent || x.alphaTest) && !glows && !x.normalMap ? new THREE.MeshLambertMaterial({ map: x.map, alphaTest: .5, side: x.side, color: '#fff' }) : x) : new THREE.MeshStandardMaterial({ vertexColors: true, side: x.side, roughness: x.metalness > .5 ? .4 : .8, metalness: x.metalness > .5 ? .8 : 0 }) })
    const g = m.geometry.clone().applyMatrix4(home.clone().multiply(m.matrixWorld)), n = g.attributes.position.count; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', ...(own ? ['uv', ...(x.aoMap?.channel ? ['uv1'] : []), ...(x.vertexColors ? ['color'] : [])] : [])].includes(k)) g.deleteAttribute(k)
    if (own && !g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2))
    if (!own) { const c = new Float32Array(n * 3); for (let i = 0; i < n; i++) x.color.toArray(c, i * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)) }
    piles.get(key).shapes.push(g.index ? g : g.setIndex([...Array(n).keys()]))
  })
  return [...piles.values()].map(p => ({ geometry: p.shapes.length > 1 ? mergeGeometries(p.shapes) : p.shapes[0], material: p.material, paint: p.paint, name: p.name }))
}

/** A model as its fixed parts and the ones that turn by themselves, such as wheels: where their middle is, and how high above the ground. */
export function split(root, painted, turns = /^wheel/, skip) {
  const own = []; root.updateWorldMatrix(true, true); root.traverse(o => { if (turns.test(o.name) && !turns.test(o.parent?.name)) own.push(o) }); const inside = m => { for (let o = m; o; o = o.parent) if (own.includes(o)) return true; return false }
  return { body: flatten(root, painted, m => inside(m) || skip?.(m)), turns: own.map(o => { const at = root.worldToLocal(o.getWorldPosition(new THREE.Vector3())); return { name: o.name, at, r: Math.max(.2, at.y), parts: flatten(o, painted) } }) }
}

/** Lets each copy of a part come and go in a pattern of dots. The number shown is 0 for nothing and 1 for all of it; from 1 to 2 it goes away again, and leaves exactly the dots that its other version fills. */
function dots(look) {
  const material = look.clone(); material.onBeforeCompile = s => {
    s.vertexShader = 'attribute float shown; varying float dots;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\ndots = shown; if (shown <= 0. || shown >= 2.) gl_Position = vec4(2., 2., 2., 1.);')
    s.fragmentShader = 'varying float dots;\n' + s.fragmentShader.replace('void main() {', 'void main() {\nfloat dot0 = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (dots < 1. ? dot0 >= dots : dot0 < dots - 1.) discard;')
  }
  material.customProgramCacheKey = () => 'dots'; return material
}
/** Copies of one part. With changes, the part has a lighter or a finer version that can take its place. Shadows are left out of that: they always come from the light model. */
export function many({ geometry, material, paint }, n, changes) {
  let g = geometry; if (changes) { g = new THREE.BufferGeometry().setIndex(geometry.index); for (const [k, a] of Object.entries(geometry.attributes)) g.setAttribute(k, a); g.setAttribute('shown', new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1), 1)); material = dots(material) }
  const m = new THREE.InstancedMesh(g, material, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.userData.paint = paint; return m
}

/** Boxes around everything a rider would hit: what the model has between the knee and the head. */
function obstacles(parts) {
  const cell = .4, marks = new Set(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), found = []
  for (const { geometry: g } of parts) {
    const p = g.attributes.position, idx = g.index
    for (let i = 0; i < idx.count; i += 3) {
      a.fromBufferAttribute(p, idx.getX(i)); b.fromBufferAttribute(p, idx.getX(i + 1)); c.fromBufferAttribute(p, idx.getX(i + 2)); if (Math.max(a.y, b.y, c.y) < .4 || Math.min(a.y, b.y, c.y) > 1.5) continue
      const n = Math.min(60, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / cell))
      for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) { const w = n - u - v, y = (a.y * u + b.y * v + c.y * w) / n; if (y > .4 && y < 1.5) marks.add(Math.floor((a.x * u + b.x * v + c.x * w) / n / cell) + ',' + Math.floor((a.z * u + b.z * v + c.z * w) / n / cell)) }
    }
  }
  while (marks.size) {
    const first = marks.values().next().value, todo = [first], box = [Infinity, -Infinity, Infinity, -Infinity]; marks.delete(first)
    while (todo.length) { const [x, z] = todo.pop().split(',').map(Number); box[0] = Math.min(box[0], x); box[1] = Math.max(box[1], x + 1); box[2] = Math.min(box[2], z); box[3] = Math.max(box[3], z + 1); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = `${x + i},${z + j}`; if (marks.delete(k)) todo.push(k) } }
    found.push(box.map(v => v * cell))
  }
  return found.filter((p, i) => !found.some((q, j) => i !== j && p[0] >= q[0] && p[1] <= q[1] && p[2] >= q[2] && p[3] <= q[3]))
}

export class Town {
  constructor(models) {
    this.group = new THREE.Group(); this.models = models; this.kinds = {}; this.placed = []; this.shops = []; this.homes = []; this.bumps = []; this.loose = []; this.stands = []; this.lamps = []; this.sets = []; this.copies = []; this.random = dice(28)
    for (const [name, scene] of Object.entries(models)) { if (PEOPLE.test(name)) continue; const parts = flatten(scene, PAINTED[name], m => name === 'traffic_light' && signs(m)), box = new THREE.Box3(); for (const p of parts) { p.geometry.computeBoundingBox(); box.union(p.geometry.boundingBox) } this.kinds[name] = { parts, box, solid: FAR.includes(name) ? [] : obstacles(parts) } }
    this.streets(); this.plan(); this.ground(); this.build()
  }
  /** Puts the middle of a model's front edge at x, z. */
  front(name, x, z, side, more = {}) { const { min, max } = this.kinds[name].box, t = TURN[side] ?? side, ox = (min.x + max.x) / 2, oz = max.z; return this.put(name, x - ox * Math.cos(t) - oz * Math.sin(t), z + ox * Math.sin(t) - oz * Math.cos(t), t, more) }
  put(name, x, z, turn = 0, more = {}) { const p = { name, x, z, y: KERB, turn, scale: 1, ...more }; this.placed.push(p); return p }
  near(name, x, z, low = .85, high = 1.15) { return this.put(name, x, z, this.random() * 6.3, { scale: low + this.random() * (high - low) }) }
  /** A row of houses along a street. side is where they look, line the middle of that street, and from and to the ends of the row. */
  row(names, side, line, from, to, street, first = 1) {
    const flat = side === 's' || side === 'n', out = side === 's' || side === 'e' ? -1 : 1, wide = n => { const { min, max } = this.kinds[n].box; return max.x - min.x }, spare = (to - from - names.reduce((s, n) => s + wide(n), 0)) / names.length; let at = from
    if (spare < 0) throw Error(`${names} do not fit on ${street}`)
    names.forEach((n, i) => {
      const w = wide(n) + spare, mid = at + w / 2; at += w; const edge = line + out * (EDGE + .7), p = flat ? this.front(n, mid, edge, side) : this.front(n, edge, mid, side), stop = line + out * 2.6, stand = line + out * (EDGE - .7)
      p.stop = flat ? { x: mid, z: stop } : { x: stop, z: mid }; p.stand = flat ? { x: mid, z: stand } : { x: stand, z: mid }; p.face = TURN[side]; p.where = street
      if (['kampung_house', 'joglo', 'cluster_house', 'colonial_house'].includes(n)) { p.address = `${street} No. ${first + i * 2}`; this.homes.push(p) }
    })
  }
  shop(p, title, dishes) { this.shops.push(Object.assign(p, { title, dishes })); return p }
  /** Something small on the pavement, with a place to stop in front of it. side is the side of the street it stands on, seen from the middle of the street. */
  stall(name, x, z, side, line, street) { const flat = side === 's' || side === 'n', out = side === 's' || side === 'e' ? -1 : 1, p = this.front(name, x, z, side); p.stop = flat ? { x, z: line + out * 2.4 } : { x: line + out * 2.4, z }; const off = this.kinds[name].box.max.x + .7; p.stand = flat ? { x: x + off, z: z + out * .5 } : { x: x + out * .5, z: z + off }; p.face = TURN[side]; p.where = street; return p }

  plan() {
    const K = 'kampung_house', J = 'joglo', C = 'cluster_house', S = 'shophouse', r = this.random, L = i => XS[i] + EDGE + 1, R = i => XS[i + 1] - EDGE - 1, mid = i => (XS[i] + XS[i + 1]) / 2, middle = j => (ZS[j] + ZS[j + 1]) / 2
    const north = (j, i, names, from = L(i), to = R(i), first) => this.row(names, 'n', ZS[j], from, to, ACROSS[j], first), south = (j, i, names, from = L(i), to = R(i), first) => this.row(names, 's', ZS[j + 1], from, to, ACROSS[j + 1], first), gap = 3

    // Three blocks along the north
    north(0, 0, [K, J, K, K]); south(0, 0, [J, K, K, J])
    north(0, 1, [K, K], L(1), mid(1) - gap, 11); north(0, 1, [K, K], mid(1) + gap, R(1), 17); south(0, 1, [K, 'warung'], L(1), mid(1) - gap, 11); south(0, 1, [K, K], mid(1) + gap, R(1), 19)
    north(0, 2, [C, C, C, C, C], L(2), R(2), 21); south(0, 2, [C, C, C, C, C], L(2), R(2), 23)
    // West: the mosque and its neighbours. Centre: the market. East: shophouses.
    north(1, 0, [K, K], L(0), mid(0) - gap, 2); north(1, 0, ['small_mosque', K], mid(0) + gap, R(0), 8); south(1, 0, [K, K], L(0), mid(0) - gap, 1); south(1, 0, [K, K], mid(0) + gap, R(0), 7)
    north(1, 2, Array(11).fill(S)); south(1, 2, [S, S, S, S, 'coffee_kiosk', S, S, S, S, S])
    // South: paddies, more houses, and the shops
    north(2, 0, [K, 'closed_kiosk', K], L(0), mid(0) + 4, 2); north(2, 1, [K, 'closed_kiosk'], L(1), mid(1) - gap, 12); north(2, 1, [K, K], mid(1) + gap, R(1), 18); south(2, 1, [K, K], L(1), mid(1) - gap, 11); south(2, 1, [K, 'closed_kiosk'], mid(1) + gap, R(1), 17)
    north(2, 2, ['coffee_shop_corner', 'minimarket', 'coffee_shop_glass']); south(2, 2, ['colonial_house', 'colonial_house'], L(2), R(2), 25)
    // The far side of the outer streets
    for (const i of [0, 1, 2]) {
      this.row(i === 2 ? [C, C, C, C, C] : [K, i ? 'warung' : K, J, K], 's', ZS[0], L(i), R(i), ACROSS[0], 2 + i * 10); this.row(i === 1 ? [K, J, K, K] : [K, K, 'closed_kiosk', K], 'n', ZS[3], L(i), R(i), ACROSS[3], 2 + i * 10)
      this.row(i === 1 ? [K, J, K] : [K, K, K], 'e', XS[0], ZS[i] + EDGE + 1, ZS[i + 1] - EDGE - 1, DOWN[0], 1 + i * 6); this.row(i === 1 ? ['fuel_station', S, S] : i ? [K, K, K] : [C, C, C], 'w', XS[3], ZS[i] + EDGE + 1, ZS[i + 1] - EDGE - 1, DOWN[3], 2 + i * 6)
    }

    this.front('guard_post', XS[0] + EDGE + 4, middle(1) - 3, 's'); this.front('guard_post', XS[3] - EDGE - 4, middle(0) + 3, 'n')

    // The market square
    const mx = mid(1), mz = middle(1)
    for (const [x, z, s] of [[-19, -8, 's'], [-13, -8, 's'], [-7, -8, 's'], [7, -8, 's'], [13, -8, 's'], [19, -8, 's'], [-19, 8, 'n'], [-13, 8, 'n'], [13, 7, 'n'], [19, 7, 'n']]) this.front('market_stall', mx + x, mz + z, s)
    for (const [x, z] of [[-22, -14.5], [22, -14.5], [-22, 14.5], [22, 14.5]]) this.near('rain_tree', mx + x, mz + z, .9, 1.05)
    for (const [x, z] of [[-10, -2.8], [10, 2.8], [-17, 2.8], [17, -2.8]]) this.near('market_umbrella', mx + x, mz + z, 1, 1)
    for (const [x, z] of [[-10.8, -2.2], [-9.2, -3.3], [10.7, 3.3], [9.3, 2.3], [-16.3, 2.1], [17.7, -2.4]]) this.loose.push({ name: r() < .5 ? 'goods_sack' : 'wooden_crate', x: mx + x, z: mz + z, turn: r() * 6 })

    // What people order, and where
    const by = (name, n = 0) => this.placed.filter(p => p.name === name)[n], F = ACROSS
    this.shop(this.stall('bakso_cart_printed', -46, ZS[1] + EDGE - .75, 'n', ZS[1], F[1]), 'Bakso Urat Mang Dadang', ['2 bakso urat', '3 bakso telur'])
    this.shop(this.stall('bakso_cart_aluminium', mx + 5, ZS[1] + EDGE + .4, 'n', ZS[1], F[1]), 'Bakso Malang Cak Slamet', ['bakso Malang, complete', '2 bakso Malang'])
    this.shop(this.stall('bakso_stall_carved', mx - 14, ZS[3] - EDGE + .75, 's', ZS[3], F[3]), 'Bakso Solo Pak Karyo', ['bakso and mi ayam', '4 bakso, no vinegar'])
    this.shop(this.stall('pecel_lele_tent', mx + 8.5, ZS[2] - EDGE - .2, 's', ZS[2], F[2]), 'Pecel Lele Mbak Sri', ['2 pecel lele', 'pecel lele, extra sambal'])
    this.shop(by('warung', 0), 'Warung Bu Tini', ['nasi rames', '2 soto ayam']); this.shop(by('warung', 1), 'Warung Pojok', ['nasi goreng', 'mi rebus, 2 eggs'])
    this.shop(by('minimarket'), 'Kilato 24 Jam', ['3 sosis bakar', '2 roti isi and kopi']); this.shop(by('coffee_kiosk'), 'Kopi Larung', ['2 kopi susu', '3 kopi tubruk']); this.shop(by('coffee_shop_corner'), 'Kedai Kopi', ['kopi and pisang goreng']); this.shop(by('coffee_shop_glass'), 'Kopi & Roti', ['roti bakar and kopi'])
    this.stall('bubble_tea_stand', 74, ZS[1] + EDGE - .8, 'n', ZS[1], F[1])

    // Alleys: bumps, walls of green on both sides, and stools that somebody left out
    for (const a of this.alleys) {
      const flat = a.a.z === a.b.z, from = flat ? a.a.x : a.a.z, to = flat ? a.b.x : a.b.z, line = flat ? a.a.z : a.a.x, long = to - from
      for (const t of long > 50 ? [.3, .7] : [.5]) this.bumps.push({ x: flat ? from + long * t : line, z: flat ? line : from + long * t, flat, wide: 3.6 })
      if (flat) for (let x = from + 9; x < to - 8; x += 4.5 + r() * 3) for (const s of [-1, 1]) {
        if (this.alleys.some(o => o !== a && o.a.x === o.b.x && Math.abs(o.a.x - x) < 5 && o.a.z <= line && o.b.z >= line)) continue
        const k = r(), z = line + s * (3.6 + r() * 1.2); if (k < .3) this.near('banana_plant', x, z + s, .7, .95); else if (k < .5) this.near('coconut_palm', x, z + s * .6); else if (k < .66) this.near('mango_tree', x, z + s * 1.4, .7, .9); else if (k < .76) this.near('bamboo_clump', x, z + s * 1.6, .6, .8); else this.loose.push({ name: k < .88 ? 'potted_plant' : 'plastic_stool', x, z: line + s * 2.2, turn: r() * 6 })
      }
    }
    for (const [x, z, flat] of [[-52, ZS[1], true], [XS[1], 0, false], [XS[2], 48, false], [0, ZS[2], true]]) this.bumps.push({ x, z, flat, wide: ROAD })
    for (const p of this.placed.filter(p => ['bakso_cart_printed', 'bakso_stall_carved', 'warung'].includes(p.name))) for (const s of [-1, 1]) this.loose.push({ name: 'plastic_stool', x: p.stand.x + s * .5 - 2.6, z: p.stand.z, turn: r() * 6 })

    // Paddies in the south-west, and trees around the town
    const size = this.kinds.paddy_field.box.getSize(new THREE.Vector3()), field = (x0, x1, z0, z1) => { const nx = Math.max(1, Math.round((x1 - x0) / size.x)), nz = Math.max(1, Math.round((z1 - z0) / size.z)); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) this.put('paddy_field', x0 + (i + .5) * (x1 - x0) / nx, z0 + (j + .5) * (z1 - z0) / nz, 0, { stretch: [(x1 - x0) / nx / size.x * .97, 1, (z1 - z0) / nz / size.z * .97], y: KERB - .05 }) }
    field(L(0) + 1, R(0) - 1, middle(2) + 3.2, ZS[3] - EDGE - 1)
    for (let i = 0; i < 74; i++) { const t = i / 74 * 4, s = t % 1, side = t | 0, d = 6 + r() * 10, x = [-1, 1, 1, -1][side], along = -1 + 2 * s, name = ['coconut_palm', 'coconut_palm', 'mango_tree', 'banana_plant', 'bamboo_clump', 'rain_tree'][r() * 6 | 0]; side % 2 ? this.near(name, x * (142 + d), along * 125) : this.near(name, along * 150, (side ? 1 : -1) * (118 + d)) }
    for (const [x, z] of [[-60, -84.5], [-8, -84.5], [44, 85], [-70, 85], [8, 85], [-108.5, -48], [-108.5, 26], [108.5, 60]]) this.near('coconut_palm', x, z)
    // Trees at the corners of the blocks
    for (const i of [0, 1, 2]) for (const j of [0, 1, 2]) if (!(i === 1 && j === 1)) for (const x of [XS[i] + EDGE + 1.6, XS[i + 1] - EDGE - 1.6]) for (const s of [-1, 1]) if (r() < .55) this.near(r() < .5 ? 'mango_tree' : 'banana_plant', x, middle(j) + s * (5.6 + r()), .65, .85)
    // Nothing grows through the guard posts
    const posts = this.placed.filter(p => p.name === 'guard_post'); this.placed = this.placed.filter(p => !/tree|plant|palm|bamboo/.test(p.name) || !posts.some(o => Math.hypot(o.x - p.x, o.z - p.z) < 4))
    this.porches(); this.parked(); this.signals(); this.wares()
    // Poles stand in one line, so their wires meet, and beside the streets that cross
    for (const j of [0, 1, 2, 3]) for (let x = -111; x < 80; x += 30) this.put('utility_pole', x, ZS[j] - ROAD / 2 - .35, 0, { y: KERB })
    // Far away
    this.put('volcano', -260, -1650, .4, { y: -6, scale: 1.05 }); [['tower_glass', 330, 210], ['tower_ribbon', 392, 150], ['tower_fins', 300, 290], ['tower_ribbon', 420, 260], ['tower_glass', 470, 60], ['tower_fins', 455, 190]].forEach(([n, x, z], i) => this.put(n, x, z, i, { y: 0 }))
  }

  /** Leaves out small things that are too far away to be seen. */
  thin({ position: c }) { for (const m of this.sets) if (m.userData.reach < Infinity) { const { center: o, radius } = m.boundingSphere; m.visible = Math.hypot(o.x - c.x, o.z - c.z) < m.userData.reach + radius } }
  /** A place given in the measures of a model, on the ground of the town. */
  spot(p, x, z) { const c = Math.cos(p.turn), s = Math.sin(p.turn); return [p.x + x * c + z * s, p.z - x * s + z * c] }
  /** Chairs, water, and gas on the porches. */
  porches() {
    const r = this.random, set = (p, name, x, z, turn = 0, more = {}) => { const [a, b] = this.spot(p, x, z); this.put(name, a, b, p.turn + turn, { y: KERB + .32, ...more }) }
    for (const p of this.placed.filter(p => p.name === 'kampung_house')) { const k = r(); if (k < .75) { set(p, 'plastic_chair', -3.3, 4.75, 1.2); if (k < .45) set(p, 'plastic_chair', -2.2, 4.75, -1.1) } if (r() < .6) { set(p, 'water_gallon', 3.7, 3.72); if (r() < .6) set(p, 'gas_cylinder', 3.32, 3.72, 1) } if (r() < .5) set(p, 'potted_plant', -3.75, 5, 0, { scale: .8 }) }
  }
  /** Motorcycles that stand in front of the shops, and the place where ojol riders wait. */
  parked() {
    const r = this.random, kinds = ['maxi_scooter_elegant', 'maxi_scooter_sport', 'underbone_motorcycle_light'], doors = [...this.shops, ...this.homes].flatMap(p => [p.stand, p.stop]).filter(Boolean), bike = (x, z, turn) => doors.some(d => Math.hypot(d.x - x, d.z - z) < 2.6) || this.put(kinds[r() * 3 | 0], x, z, turn + (r() - .5) * .16, { dye: DYES[r() * DYES.length | 0] })
    for (const p of this.placed.filter(p => ['shophouse', 'warung', 'minimarket', 'coffee_shop_corner', 'coffee_shop_glass'].includes(p.name))) { const { min, max } = this.kinds[p.name].box, wide = max.x - min.x, n = p.name === 'shophouse' ? +(r() < .55) : 1 + (r() * 2 | 0); for (let i = 0; i < n; i++) { const [x, z] = this.spot(p, (min.x + max.x) / 2 + (p.name === 'shophouse' ? (r() - .5) * 1.4 : wide * .28 + i * .9), max.z + 1.05); bike(x, z, p.turn + .35) } }
    for (let i = 0; i < 3; i++) this.put('underbone_motorcycle_light', XS[2] - EDGE - 2.4, -5 + i * 1.05, Math.PI / 2, { dye: DYES[[2, 1, 3][i]], waits: true }); this.stands.push({ x: XS[2] - EDGE - 1, z: -6.4, turn: 0, clip: 'talk' }, { x: XS[2] - EDGE - .9, z: -5.1, turn: 2.9, clip: 'idle' }, { x: XS[2] - EDGE - 4.2, z: -3.4, turn: 1.2, clip: 'idle' })
  }
  /** The height of a model at a place, such as a counter or a terrace, for somebody who looks down from this height. A second look beside it does not fall through the gap between two planks. */
  top(name, x, z, from) { return Math.max(0, ...[0, .015].flatMap(d => { ray.set(new THREE.Vector3(x + d, from, z + d), new THREE.Vector3(0, -1, 0)); return this.kinds[name].parts.flatMap(p => ray.intersectObject(new THREE.Mesh(p.geometry, both))) }).map(h => h.point.y)) }
  /** Puts something on a model. x and z are measures of that model, and from is a height above its surface there. */
  on(p, name, x, z, from, turn = 0, more = {}) { const [a, b] = this.spot(p, x, z); return this.put(name, a, b, p.turn + turn, { y: p.y + this.top(p.name, x, z, from), ...more }) }
  /** What stands and hangs at the shops. */
  wares() {
    const r = dice(12), all = name => this.placed.filter(p => p.name === name)
    // Two warungs: sauce and a pile of noodle cups on the counter, coffee on strings, and gas for the stove
    for (const p of all('warung')) {
      for (const [x, z] of [[1.5, 1.52], [1.62, 1.4], [1.38, 1.38]]) this.on(p, 'chili_sauce', x, z, 1.4, r() * 6)
      const cup = this.kinds.instant_noodle_cup.box.max.y; for (const [n, floor] of [[4, 0], [3, 1], [2, 2]]) for (let i = 0; i < n; i++) { const c = this.on(p, 'instant_noodle_cup', .55 + (i - (n - 1) / 2) * .108, 1.5, 1.4, r() * .5 - .25); c.y += floor * cup }
      for (const x of [-1.62, -1.38, 1.38, 1.62]) for (const k of [0, 1, 2]) { const [a, b] = this.spot(p, x, 1.72); this.put('coffee_sachets', a, b, p.turn + r() * .5 - .25, { y: p.y + 2.24 - (k + 1) * .226 }) }
      this.on(p, 'gas_cylinder', 1.72, 2.02, 1, r() * 6); this.on(p, 'gas_cylinder', 2.02, 1.98, 1, r() * 6)
      // A table beside it, laid for two
      const [a, b] = this.spot(p, -3.7, .6), table = this.put('wooden_table', a, b, p.turn + .1); for (const [n, x, z] of [['instant_noodle_cup', -.2, .1], ['instant_noodle_cup', .24, -.08], ['chili_sauce', .02, .05]]) this.on(table, n, x, z, 1.5, r() * 6); for (const s of [-1, 1]) { const [x, z] = this.spot(p, -3.7 + s * .2, .6 + s * .75); this.put('plastic_chair', x, z, p.turn + (s > 0 ? Math.PI : 0) + r() * .4 - .2) }
    }
    // The coffee kiosk sells the coffee of its own name, and every place with soup has sauce
    for (const p of all('coffee_kiosk')) for (const x of [-1.5, -1.28, 1.28, 1.5]) for (const k of [0, 1]) { const [a, b] = this.spot(p, x, 1.45); this.put('coffee_sachets', a, b, p.turn + r() * .4 - .2, { y: p.y + 2.1 - (k + 1) * .226 }) }
    for (const [name, ...spots] of [['pecel_lele_tent', [-1.6, .7], [-1.5, .62], [.2, .72], [.9, .6], [-1.9, -.7]], ['bakso_cart_printed', [-.3, .4], [-.18, .41], [.62, .24]], ['bakso_cart_aluminium', [-.2, .26], [.4, .26]], ['bakso_stall_carved', [-.55, .33], [.98, .28]]]) for (const p of all(name)) for (const [x, z] of spots) this.on(p, 'chili_sauce', x, z, 1, r() * 6)
    // Behind the glass of the minimarket: a desk with the till, and cold water. Every joglo keeps a drum on its terrace.
    for (const p of all('minimarket')) { this.on(p, 'office_desk', -2.2, 3.1, 1.5); this.on(p, 'water_dispenser', -.95, 3.3, 1.5) }
    all('joglo').forEach((p, i) => this.on(p, 'kendang', i % 2 ? -3 : 3, 4.2, 1.5, (r() - .5) * .3))
    // A becak waits for passengers where the alley meets the street, and the riders at the market wait with their bags
    this.put('becak', -3.5, -31.2, .3)
    for (const p of all('underbone_motorcycle_light')) if (p.waits) { const [a, b] = this.spot(p, 0, -.66); this.put('delivery_bag', a, b, p.turn + Math.PI, { y: p.y + .8, scale: .92 }) }
  }
  /** Traffic lights at the four crossings around the market. */
  signals() { this.lit = new Set(); for (const i of [1, 2]) for (const j of [1, 2]) { this.lit.add(`${i},${j}`); [[1, 0], [0, 1], [-1, 0], [0, -1]].forEach(([dx, dz], way) => this.put('traffic_light', XS[i] - dx * 7.7 + dz * (ROAD / 2 + .5), ZS[j] - dz * 7.7 - dx * (ROAD / 2 + .5), Math.atan2(-dx, -dz), { way })) } }
  /** What the light shows to somebody who drives this way (0 east, 1 south, 2 west, 3 north) at this time. */
  light(way, time) { const t = (time + (way % 2 ? 11 : 0)) % 22; return t < 8.5 ? 'green' : t < 10.5 ? 'amber' : 'red' }
  show(time) { const now = [0, 1].map(w => this.light(w, time)).join(); if (now === this.shown) return; this.shown = now; const c = new THREE.Color(); for (const { mesh, all, name } of this.lamps) { all.forEach((p, i) => mesh.setColorAt(i, c.set(LAMP[name]).multiplyScalar(name === `lamp_${this.light(p.way, time)}` ? 1 : .09))); mesh.instanceColor.needsUpdate = true } }

  /** Streets and alleys, cut into edges where they cross. */
  streets() {
    const line = (ax, az, bx, bz, name, alley = false) => ({ a: { x: ax, z: az }, b: { x: bx, z: bz }, name, alley }); this.lines = []; this.nodes = []; this.edges = []
    ZS.forEach((z, j) => this.lines.push(line(XS[0], z, XS[3], z, ACROSS[j]))); XS.forEach((x, i) => this.lines.push(line(x, ZS[0], x, ZS[3], DOWN[i])))
    const gang = (i, j) => this.lines.push(line(XS[i], (ZS[j] + ZS[j + 1]) / 2, XS[i + 1], (ZS[j] + ZS[j + 1]) / 2, 'Gang', true)), cut = (i, j) => this.lines.push(line((XS[i] + XS[i + 1]) / 2, ZS[j], (XS[i] + XS[i + 1]) / 2, ZS[j + 1], 'Gang', true))
    for (const [i, j] of [[0, 0], [1, 0], [2, 0], [0, 1], [2, 1], [0, 2], [1, 2], [2, 2]]) gang(i, j); for (const [i, j] of [[1, 0], [0, 1], [1, 2]]) cut(i, j)
    this.alleys = this.lines.filter(l => l.alley); const square = [line(XS[1], 0, XS[2], 0, 'Pasar', true), line(0, ZS[1], 0, ZS[2], 'Pasar', true)]; this.lines.push(...square)
    const node = (x, z) => { let n = this.nodes.find(n => Math.hypot(n.x - x, n.z - z) < .1); if (!n) this.nodes.push(n = { x, z, id: this.nodes.length, ways: [] }); return n }
    for (const l of this.lines) {
      const flat = l.a.z === l.b.z, on = [node(l.a.x, l.a.z), node(l.b.x, l.b.z)]
      for (const o of this.lines) if ((o.a.z === o.b.z) !== flat) { const x = flat ? o.a.x : l.a.x, z = flat ? l.a.z : o.a.z, [h, v] = flat ? [l, o] : [o, l]; if (x >= h.a.x && x <= h.b.x && z >= v.a.z && z <= v.b.z) on.push(node(x, z)) }
      const sorted = [...new Set(on)].sort((p, q) => p.x - q.x || p.z - q.z); for (let i = 1; i < sorted.length; i++) { const [p, q] = [sorted[i - 1], sorted[i]], e = { p, q, long: Math.hypot(p.x - q.x, p.z - q.z), alley: l.alley, name: l.name }; this.edges.push(e); p.ways.push({ to: q, e }); q.ways.push({ to: p, e }) }
    }
  }
  /** The closest point on any street. */
  closest(x, z) { let best = null; for (const e of this.edges) { const t = THREE.MathUtils.clamp(((x - e.p.x) * (e.q.x - e.p.x) + (z - e.p.z) * (e.q.z - e.p.z)) / e.long ** 2, 0, 1), px = e.p.x + (e.q.x - e.p.x) * t, pz = e.p.z + (e.q.z - e.p.z) * t, d = Math.hypot(px - x, pz - z); if (!best || d < best.d) best = { e, x: px, z: pz, d } } return best }
  /** The shortest way as a list of points, with its length. */
  route(from, to) {
    const a = this.closest(from.x, from.z), b = this.closest(to.x, to.z), dist = new Map(), came = new Map(), open = new Set(), gap = (p, q) => Math.hypot(p.x - q.x, p.z - q.z)
    if (a.e === b.e) return { points: [a, b], long: gap(a, b) }
    for (const n of [a.e.p, a.e.q]) { dist.set(n, gap(a, n)); open.add(n) }
    while (open.size) { let n = null; for (const o of open) if (!n || dist.get(o) < dist.get(n)) n = o; open.delete(n); for (const { to: m, e } of n.ways) { const d = dist.get(n) + e.long; if (d < (dist.get(m) ?? Infinity)) { dist.set(m, d); came.set(m, n); open.add(m) } } }
    const last = dist.get(b.e.p) + gap(b.e.p, b) < dist.get(b.e.q) + gap(b.e.q, b) ? b.e.p : b.e.q, points = [b]; for (let n = last; n; n = came.get(n)) points.unshift(n); points.unshift(a); return { points, long: dist.get(last) + gap(last, b) }
  }

  ground() {
    const add = (geometry, material, y = 0) => { const m = new THREE.Mesh(geometry, material); m.position.y = y; m.receiveShadow = true; this.group.add(m); return m }, tile = (name, metres, colour = '#fff') => { const t = this.models.textures[name].clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(1 / metres); return new THREE.MeshStandardMaterial({ map: t, color: colour, roughness: .95 }) }
    // Flat shapes are drawn in x and -z and laid down, so their texture coordinates are metres
    const lay = shape => new THREE.ShapeGeometry(shape, 5).rotateX(-Math.PI / 2), box = (x0, x1, z0, z1, r = 0) => { const s = new THREE.Path(), t = -z1, b = -z0; if (!r) return s.moveTo(x0, t).lineTo(x1, t).lineTo(x1, b).lineTo(x0, b).closePath(); return s.moveTo(x0 + r, t).lineTo(x1 - r, t).absarc(x1 - r, t + r, r, -Math.PI / 2, 0).lineTo(x1, b - r).absarc(x1 - r, b - r, r, 0, Math.PI / 2).lineTo(x0 + r, b).absarc(x0 + r, b - r, r, Math.PI / 2, Math.PI).lineTo(x0, t + r).absarc(x0 + r, t + r, r, Math.PI, Math.PI * 1.5) }, solid = p => new THREE.Shape(p.getPoints(6))
    const paving = tile('paving', 2.4), grass = tile('grass', 5, '#b6d69a'), soil = tile('soil', 4, '#d9b48c'), market = tile('paving', 3.2, '#e2cdb0'), lane = tile('paving', 3, '#c9c5bb'), h = ROAD / 2
    add(new THREE.PlaneGeometry(XS[3] - XS[0] + 20, ZS[3] - ZS[0] + 20).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: asphalt(XS[3] - XS[0] + 20, ZS[3] - ZS[0] + 20), roughness: .95 }))
    const rim = solid(box(-3400, 3400, -3400, 3400)); rim.holes.push(box(XS[0] - EDGE, XS[3] + EDGE, ZS[0] - EDGE, ZS[3] + EDGE)); add(lay(rim), grass, KERB)
    const edge = solid(box(XS[0] - EDGE, XS[3] + EDGE, ZS[0] - EDGE, ZS[3] + EDGE)), inner = box(XS[0] - h, XS[3] + h, ZS[0] - h, ZS[3] + h, 2.6); edge.holes.push(inner); add(lay(edge), paving, KERB); const kerbs = [strip(inner.getPoints(6), -1)]
    for (const i of [0, 1, 2]) for (const j of [0, 1, 2]) {
      const x0 = XS[i] + h, x1 = XS[i + 1] - h, z0 = ZS[j] + h, z1 = ZS[j + 1] - h, all = box(x0, x1, z0, z1, 2.6), yard = box(x0 + WALK, x1 - WALK, z0 + WALK, z1 - WALK); const walk = solid(all); walk.holes.push(yard); add(lay(walk), paving, KERB); add(lay(solid(yard)), i === 1 && j === 1 ? market : i === 2 ? paving : (i + j) % 2 ? soil : grass, KERB); kerbs.push(strip(all.getPoints(6), 1))
    }
    for (const a of this.alleys) { const flat = a.a.z === a.b.z, w = 1.8, o = h + WALK; add(lay(solid(flat ? box(a.a.x + o, a.b.x - o, a.a.z - w, a.a.z + w) : box(a.a.x - w, a.a.x + w, a.a.z + o, a.b.z - o))), lane, KERB + .012) }
    const stripes = paint(2, (c, w) => { c.fillStyle = '#f1efe8'; c.fillRect(0, 0, w, w); c.fillStyle = '#1b1b1b'; c.fillRect(0, 0, w / 2, w) }); stripes.repeat.set(.5, 1); add(mergeGeometries(kerbs), new THREE.MeshStandardMaterial({ map: stripes, roughness: .8 }))
    // White lines
    const marks = [], mark = (x, z, w, d) => marks.push(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(x, .012, z))
    for (const z of ZS) for (let i = 0; i < 3; i++) for (let x = XS[i] + 9; x <= XS[i + 1] - 9; x += 4) mark(x, z, 1.8, .13)
    for (const x of XS) for (let j = 0; j < 3; j++) for (let z = ZS[j] + 9; z <= ZS[j + 1] - 9; z += 4) mark(x, z, .13, 1.8)
    for (const x of XS) for (const z of ZS) for (let k = -3; k <= 3; k++) { if (x > XS[0]) mark(x - 5.6, z + k * .95, 1.9, .45); if (x < XS[3]) mark(x + 5.6, z + k * .95, 1.9, .45); if (z > ZS[0]) mark(x + k * .95, z - 5.6, .45, 1.9); if (z < ZS[3]) mark(x + k * .95, z + 5.6, .45, 1.9) }
    add(mergeGeometries(marks), new THREE.MeshStandardMaterial({ color: '#dedbd0', roughness: .9 }))
    // Speed bumps in yellow and black
    const warn = paint(2, (c, w) => { c.fillStyle = '#ffc61a'; c.fillRect(0, 0, w, w); c.fillStyle = '#1b1b1b'; c.fillRect(0, 0, w / 2, w) }); warn.repeat.set(1.1, 1)
    add(mergeGeometries(this.bumps.map(b => { const y = b.wide > 4 ? 0 : KERB, g = new THREE.CylinderGeometry(.36, .36, b.wide, 12, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateX(-Math.PI / 2).scale(1, .3, 1), p = g.attributes.position, uv = g.attributes.uv; g.computeBoundingBox(); if (g.boundingBox.max.y < .05) g.rotateX(Math.PI); for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i), .5); return (b.flat ? g.rotateY(Math.PI / 2) : g).translate(b.x, y, b.z) })), new THREE.MeshStandardMaterial({ map: warn, roughness: .8 })).castShadow = true
  }

  /** One instanced mesh for each part of each model, and the solid boxes in a coarse grid. */
  build() {
    const by = Map.groupBy(this.placed, p => `${p.name} ${FAR.includes(p.name) ? '' : [p.x, p.z].map(v => Math.round(v / 80))}`), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), colour = new THREE.Color(); this.cells = new Map()
    for (const all of by.values()) {
      const { name } = all[0], far = FAR.includes(name), hero = name in this.models.heroes
      for (const p of all) { p.at = new THREE.Matrix4().compose(new THREE.Vector3(p.x, p.y, p.z), q.setFromAxisAngle(up, p.turn), new THREE.Vector3().setScalar(p.scale).multiply(new THREE.Vector3(...(p.stretch ?? [1, 1, 1])))); p.colour = new THREE.Color(p.dye ?? WALLS[Math.abs(Math.round(p.x * 7 + p.z * 3)) % WALLS.length]); p.light = []; if (hero) this.copies.push(p) }
      for (const part of this.kinds[name].parts) {
        const lamp = name === 'traffic_light' && part.name.startsWith('lamp_'), mesh = many(part, all.length, hero && !lamp); mesh.frustumCulled = true; mesh.castShadow = !far && name !== 'paddy_field' && !part.material.transparent; mesh.receiveShadow = !far
        all.forEach((p, i) => { mesh.setMatrixAt(i, p.at); if (part.paint) mesh.setColorAt(i, p.colour); if (!lamp) p.light.push([mesh, i]) })
        if (lamp) { mesh.material = new THREE.MeshBasicMaterial({ polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40 }); mesh.castShadow = false; all.forEach((p, i) => mesh.setColorAt(i, colour.set(LAMP[part.name]))); this.lamps.push({ mesh, all, name: part.name }) }
        const tall = this.kinds[name].box.max.y; mesh.computeBoundingSphere(); mesh.userData.reach = far || part.paint && tall > 2.5 ? Infinity : tall < .25 ? 40 : tall < 2.5 ? 75 : tall < 14 && !HOUSES.test(name) ? 150 : Infinity; this.sets.push(mesh); this.group.add(mesh)
      }
      if (far) continue
      for (const p of all) for (const [x0, x1, z0, z1] of name === 'paddy_field' ? [[this.kinds[name].box.min.x, this.kinds[name].box.max.x, this.kinds[name].box.min.z, this.kinds[name].box.max.z]] : this.kinds[name].solid) {
        const c = Math.cos(p.turn), s = Math.sin(p.turn), [sx, , sz] = p.stretch ?? [1, 1, 1], xs = [], zs = []; for (const x of [x0 * sx, x1 * sx]) for (const z of [z0 * sz, z1 * sz]) { xs.push(p.x + (x * c + z * s) * p.scale); zs.push(p.z + (-x * s + z * c) * p.scale) }
        this.block(Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs), name)
      }
    }
  }
  block(x0, x1, z0, z1, name) { const b = { x0, x1, z0, z1, name }; for (let i = Math.floor(x0 / 8); i <= Math.floor(x1 / 8); i++) for (let j = Math.floor(z0 / 8); j <= Math.floor(z1 / 8); j++) { const k = i * 1000 + j; this.cells.has(k) ? this.cells.get(k).push(b) : this.cells.set(k, [b]) } }
  /** Solid boxes near a point. */
  around(x, z) { return this.cells.get(Math.floor(x / 8) * 1000 + Math.floor(z / 8)) ?? [] }
  /** Pushes a circle out of what it touches. Returns the way out, or null. */
  touch(x, z, r) {
    let out = null; const seen = new Set()
    for (const [i, j] of [[-r, -r], [r, -r], [-r, r], [r, r]]) for (const b of this.around(x + i, z + j)) {
      if (seen.has(b)) continue; seen.add(b); const px = THREE.MathUtils.clamp(x, b.x0, b.x1), pz = THREE.MathUtils.clamp(z, b.z0, b.z1), dx = x - px, dz = z - pz, d = Math.hypot(dx, dz); let hit = null
      if (d === 0) { const ways = [[x - b.x0, -1, 0], [b.x1 - x, 1, 0], [z - b.z0, 0, -1], [b.z1 - z, 0, 1]].sort((p, q) => p[0] - q[0])[0]; hit = { x: ways[1], z: ways[2], deep: ways[0] + r } } else if (d < r) hit = { x: dx / d, z: dz / d, deep: r - d }
      if (hit && (!out || hit.deep > out.deep)) out = { ...hit, name: b.name }
    }
    return out
  }
  onRoad(x, z) { const h = ROAD / 2; return x > XS[0] - h && x < XS[3] + h && z > ZS[0] - h && z < ZS[3] + h && (XS.some(v => Math.abs(x - v) < h) || ZS.some(v => Math.abs(z - v) < h)) }
  height(x, z) { return this.onRoad(x, z) ? 0 : KERB }
}

function paint(size, draw) { const c = document.createElement('canvas'); c.width = c.height = 64; draw(c.getContext('2d'), 64); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t }
/** Worn asphalt, drawn once and repeated. */
function asphalt(w, d) {
  const c = document.createElement('canvas'), r = dice(7); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#56565a'; x.fillRect(0, 0, 512, 512)
  for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(${r() < .5 ? '30,30,34' : '120,118,112'},.06)`; x.beginPath(); x.ellipse(r() * 512, r() * 512, 40 + r() * 90, 20 + r() * 60, r() * 3, 0, 7); x.fill() }
  for (let i = 0; i < 9000; i++) { const v = 60 + r() * 80 | 0; x.fillStyle = `rgba(${v},${v},${v + 3},.55)`; x.fillRect(r() * 512, r() * 512, 1.6, 1.6) }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w / 7, d / 7); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t
}
/** The kerb: a low face and a narrow top along a closed line. One block is one metre. */
function strip(points, side) {
  const pos = [], uv = [], index = [], n = points.length; let run = 0
  for (let i = 0; i <= n; i++) {
    const p = points[i % n], a = points[(i - 1 + n) % n], b = points[(i + 1) % n], d = new THREE.Vector2(b.x - a.x, b.y - a.y).normalize(), nx = -d.y * .22 * side, ny = d.x * .22 * side; if (i) run += p.distanceTo(points[i - 1])
    pos.push(p.x, 0, -p.y, p.x, KERB + .01, -p.y, p.x + nx, KERB + .01, -(p.y + ny)); uv.push(run, 0, run, .5, run, 1); if (i) for (const k of [0, 1]) { const o = (i - 1) * 3 + k, q = i * 3 + k; index.push(o, q, o + 1, q, q + 1, o + 1) }
  }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)).setIndex(index)
  if (side < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]] } g.computeVertexNormals(); return g
}
