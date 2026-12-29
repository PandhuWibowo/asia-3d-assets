import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { paintable } from './colours.js'

// What clear water sees around it, from straight down (-1) to straight up (1): a bright horizon, or the light that falls into deep water. The same as in tools/lib/water.py.
const SKIES = {
  sky: [[-1, '#0b2f6b'], [-.45, '#2a66b8'], [-.1, '#8fbce6'], [0, '#e2f1ff'], [.1, '#f3faff'], [.24, '#a8cdf0'], [.55, '#3a76c4'], [1, '#123a7c']],
  deep: [[-1, '#01131c'], [-.5, '#032a38'], [-.1, '#064a5c'], [.15, '#08667a'], [.5, '#0c8a94'], [.8, '#35c0b4'], [.95, '#a8f5e4'], [1, '#ffffff']],
}

const SUN = new THREE.Vector3(.55, 1.15, .8)

// Light that falls through a leaf from behind, as KHR_materials_diffuse_transmission describes it. three.js does not know that extension yet, so its two sums of soft light are wrapped here:
// a share of what falls on the back comes out at the front, in the colours of the leaf. The shadow is looked up a little closer to the sun, or every leaf would stand in its own shadow.
const BEHIND = 'KHR_materials_diffuse_transmission', GIVEN = 'const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight', HANDED = 'geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight'
const LEAF = `#include <lights_physical_pars_fragment>
uniform float behind; uniform vec3 behindTint;
void RE_Direct_Leaf(const in IncidentLight directLight, ${GIVEN}) {
  vec3 before = reflectedLight.directDiffuse; RE_Direct_Physical(directLight, ${HANDED});
  reflectedLight.directDiffuse = mix(reflectedLight.directDiffuse, before + saturate(-dot(geometryNormal, directLight.direction)) * directLight.color * BRDF_Lambert(material.diffuseColor * behindTint), behind);
}
void RE_IndirectDiffuse_Leaf(const in vec3 irradiance, ${GIVEN}) {
  vec3 before = reflectedLight.indirectDiffuse; RE_IndirectDiffuse_Physical(irradiance, ${HANDED});
  #ifdef USE_ENVMAP
  reflectedLight.indirectDiffuse = mix(reflectedLight.indirectDiffuse, before + getIBLIrradiance(-geometryNormal) * BRDF_Lambert(material.diffuseColor * behindTint), behind);
  #endif
}
#undef RE_Direct
#undef RE_IndirectDiffuse
#define RE_Direct RE_Direct_Leaf
#define RE_IndirectDiffuse RE_IndirectDiffuse_Leaf`, CLOSER = `{ vec4 kept = worldPosition; worldPosition.xyz += closer;
#include <shadowmap_vertex>
worldPosition = kept; }`

export class Viewer {
  constructor(canvas) {
    this.canvas = canvas; this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); this.gl.setPixelRatio(Math.min(devicePixelRatio, 2)); this.gl.toneMapping = THREE.NeutralToneMapping; this.gl.shadowMap.enabled = true
    this.scene = new THREE.Scene(); const light = new THREE.PMREMGenerator(this.gl); this.room = light.fromScene(new RoomEnvironment(), .04).texture; light.dispose(); this.surround(null)
    this.sun = new THREE.DirectionalLight('#fff4e2', 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.radius = 3; this.scene.add(this.sun, this.sun.target)
    this.floor = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .28 })); this.floor.receiveShadow = true; this.scene.add(this.floor)
    this.camera = new THREE.PerspectiveCamera(32, 1, .1, 100); this.orbit = new OrbitControls(this.camera, canvas); this.orbit.enableDamping = true; this.orbit.listenToKeyEvents(canvas); this.orbit.addEventListener('change', () => this.dirty = true)
    // A short press without moving is a question about the part under it
    let down; canvas.addEventListener('pointerdown', e => { down = e.isPrimary ? [e.clientX, e.clientY, e.timeStamp] : null }); canvas.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6 && e.timeStamp - down[2] < 500) this.onpress?.(this.under(e)); down = null })
    this.grey = { value: 0 }; this.closer = { value: new THREE.Vector3() }; this.clock = new THREE.Timer(); this.loader = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.188.0/examples/jsm/libs/draco/gltf/')); new ResizeObserver(() => this.fit()).observe(canvas.parentElement); this.fit(); this.gl.setAnimationLoop(() => this.tick())
  }
  /** Clear things show what lies behind them, and an empty page would turn water into white paint. So water gets a sky, and everything else the room and no background. */
  surround(kind) {
    const s = this.scene; if (!kind) { s.environment = this.room; s.environmentIntensity = .6; s.background = null; return }
    const { env, back } = (this.skies ??= {})[kind] ??= (() => {
      const c = document.createElement('canvas'); c.width = 4; c.height = 1024; const g = c.getContext('2d'), fill = g.createLinearGradient(0, 1024, 0, 0); for (const [z, hex] of SKIES[kind]) fill.addColorStop(Math.asin(z) / Math.PI + .5, hex); g.fillStyle = fill; g.fillRect(0, 0, 4, 1024)
      const back = new THREE.CanvasTexture(c); back.colorSpace = THREE.SRGBColorSpace; back.mapping = THREE.EquirectangularReflectionMapping; const around = new THREE.Scene(), lamp = (power, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(power, power, power), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); around.add(m) }
      around.background = back; lamp(9, -3.6, 4.4, 2.8, 1.8, 2.6); lamp(7, 3.6, 2.6, -2.8, .5, 2.6); const light = new THREE.PMREMGenerator(this.gl), env = light.fromScene(around, 0, .1, 50).texture; light.dispose(); return { env, back }
    })(); s.environment = env; s.environmentIntensity = 1; s.background = back
  }
  /** Water and glass in a scene of other things: no light passes through them, they are thin and shiny instead. */
  thin(material) { if (!material.transmission) return; material.transmission = 0; material.thickness = 0; material.transparent = true; material.opacity = .34; material.depthWrite = false; material.color.multiply(new THREE.Color(.72, .88, 1)) }
  fit() { const { clientWidth: w, clientHeight: h } = this.canvas.parentElement; if (!w || !h) return; this.gl.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.dirty = true }
  tick() { this.clock.update(); if (!this.model) return; const dt = Math.min(this.clock.getDelta(), .1); this.orbit.update(); if (this.action) { this.mixer.update(dt); this.dirty = true } if (this.dirty) { this.before?.(); this.gl.render(this.scene, this.camera); this.dirty = false } }
  clear() {
    for (const o of [this.model, this.ruler]) if (o) { this.scene.remove(o); o.traverse(m => { if (!m.isMesh) return; m.geometry.dispose(); for (const x of [m.material].flat()) { for (const v of Object.values(x)) if (v?.isTexture) { v.dispose(); v.image?.close?.() } x.dispose() } }) }
    this.model = this.ruler = this.action = this.mixer = null; this.gl.renderLists.dispose(); this.gl.clear()
  }
  /** What the pointer is over: the nearest visible mesh with the triangle that was hit. */
  under({ clientX, clientY }, among = this.model) { if (!among) return; const r = this.canvas.getBoundingClientRect(), ray = this.ray ??= new THREE.Raycaster(); ray.setFromCamera(new THREE.Vector2((clientX - r.left) / r.width * 2 - 1, 1 - (clientY - r.top) / r.height * 2), this.camera); return ray.intersectObject(among, true).find(h => { for (let o = h.object; o; o = o.parent) if (!o.visible) return false; return h.object.isMesh }) }
  /** Loads a model. alive() tells whether it is still wanted; keep leaves the camera where it is. */
  async show(url, progress, alive, keep) {
    const file = await this.loader.loadAsync(url, e => progress(e.loaded)); if (!alive()) return null; this.file = file
    this.clear(); this.model = file.scene; this.scene.add(file.scene); this.clips = file.animations; this.mixer = new THREE.AnimationMixer(file.scene); this.faces = []
    const clear = []; file.scene.traverse(m => { for (const x of [m.material ?? []].flat()) if (x.transmission) clear.push(x) }); this.surround(clear.length ? clear.some(x => x.name === 'bubble') ? 'deep' : 'sky' : null); this.floor.visible = !clear.length; for (const x of clear) x.side = THREE.DoubleSide
    file.scene.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = !clear.length; if (m.isSkinnedMesh) m.frustumCulled = false; for (const x of [m.material].flat()) this.greyable(x); if (m.morphTargetDictionary) this.faces.push(m) }); this.lid = file.scene.getObjectByName('ceiling')
    const box = new THREE.Box3().setFromObject(file.scene, true), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3()), r = Math.max(size.length() / 2, .01), wide = Math.max(size.x, size.y, size.z)
    const block = wide < .3 ? .01 : wide < 2.5 ? .1 : wide < 70 ? 1 : wide < 700 ? 10 : 100; this.ruler = this.blocks(block, size, mid, box); this.scene.add(this.ruler)
    this.lit(mid, r, box.min.y)
    if (!keep) this.frame(box.clone().expandByObject(this.ruler), mid, r)
    this.dirty = true; return { lid: !!this.lid, block: block < 1 ? `${block * 100} cm` : `${block} m`, motions: this.clips.map(c => c.name).sort(), faces: [...new Set(this.faces.flatMap(m => Object.keys(m.morphTargetDictionary)))] }
  }
  /** Sun, shadow, and floor for things of radius r around mid that stand at the height low. */
  lit(mid, r, low) {
    this.floor.position.set(mid.x, low - r * .0015, mid.z); this.floor.scale.setScalar(r * 12); this.sun.target.position.copy(mid); this.sun.position.copy(mid).addScaledVector(SUN, r * 2); this.closer.value.copy(SUN).multiplyScalar(r * .004); const c = this.sun.shadow.camera; c.left = c.bottom = -r * 1.35; c.right = c.top = r * 1.35; c.near = r * .1; c.far = r * 6; c.updateProjectionMatrix(); this.sun.shadow.normalBias = r * .002; this.sun.shadow.bias = -.0004
  }
  /** Moves the camera so that the box, or a list of boxes, just fits. back = from the model to the camera. The model keeps turning around its own middle, unless aside lets the camera move to the side as well. */
  frame(box, mid, r, back = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(77), THREE.MathUtils.degToRad(30)), aside) {
    const right = new THREE.Vector3(0, 1, 0).cross(back).normalize(), up = back.clone().cross(right), v = Math.tan(THREE.MathUtils.degToRad(this.camera.fov / 2)), h = v * this.camera.aspect, look = mid.clone(), p = new THREE.Vector3(), boxes = [box].flat(); let far = 0
    for (let pass = 0; pass < 4; pass++) {
      let low = Infinity, high = -Infinity, first = Infinity, last = -Infinity; const each = f => { for (const b of boxes) for (let i = 0; i < 8; i++) f(p.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(look)) }
      far = 0; each(p => far = Math.max(far, p.dot(back) + Math.max(Math.abs(p.dot(right)) / h, Math.abs(p.dot(up)) / v) / .9)); each(p => { const d = far - p.dot(back), y = p.dot(up) / d, x = p.dot(right) / d; low = Math.min(low, y); high = Math.max(high, y); first = Math.min(first, x); last = Math.max(last, x) }); if (pass < 3) { look.y += (low + high) / 2 * far; if (aside) look.addScaledVector(right, (first + last) / 2 * far) }
    }
    this.orbit.target.copy(look); this.camera.position.copy(look).addScaledVector(back, far); this.camera.near = far / 400; this.camera.far = far * 12; this.camera.updateProjectionMatrix(); this.orbit.maxDistance = far * 4; this.orbit.minDistance = r * .05
  }
  blocks(b, size, mid, box) {
    const n = Math.max(3, Math.ceil(size.x / b) + 1), g = new THREE.BoxGeometry(b * .985, b * .2, b * .24), black = new THREE.MeshStandardMaterial({ color: '#111', roughness: .7 }), white = new THREE.MeshStandardMaterial({ color: '#eee', roughness: .7 }), all = new THREE.Group()
    for (let i = 0; i < n; i++) { const m = new THREE.Mesh(g, i % 2 ? black : white); m.position.set(mid.x + (i - (n - 1) / 2) * b, box.min.y + b * .1, box.max.z + b * .45); m.castShadow = m.receiveShadow = true; all.add(m) }
    return all
  }
  /** Lets a material lose its colours by luminance in linear light, the same sum as tools/monochrome.py. */
  greyable(material) {
    const grey = v => `${v} = mix(${v}, vec3(dot(${v}, vec3(.2126, .7152, .0722))), grey);`
    const leaf = material.userData.gltfExtensions?.[BEHIND]; if (leaf) material.customProgramCacheKey = () => 'leaf' + material.onBeforeCompile
    material.onBeforeCompile = s => {
      if (leaf) { s.uniforms.behind = { value: leaf.diffuseTransmissionFactor ?? 0 }; s.uniforms.behindTint = { value: new THREE.Color().fromArray(leaf.diffuseTransmissionColorFactor ?? [1, 1, 1]) }; s.uniforms.closer = this.closer; s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', LEAF); s.vertexShader = 'uniform vec3 closer;\n' + s.vertexShader.replace('#include <shadowmap_vertex>', CLOSER) }
      s.uniforms.grey = this.grey; s.fragmentShader = 'uniform float grey;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + grey('diffuseColor.rgb')).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + grey('totalEmissiveRadiance')); paintable(material, s)
    }
  }
  mono(on) { this.grey.value = +on; this.sun.color.set(on ? '#fff' : '#fff4e2'); this.dirty = true }
  mesh(on) { this.model?.traverse(m => { if (m.isMesh) for (const x of [m.material].flat()) x.wireframe = on }); this.dirty = true }
  ceiling(on) { if (this.lid) this.lid.visible = on; this.dirty = true }
  kerb(on) { if (this.ruler) this.ruler.visible = on; this.dirty = true }
  play(name) { this.mixer?.stopAllAction(); const c = this.clips?.find(c => c.name === name); this.action = c ? this.mixer.clipAction(c).play() : null; this.dirty = true }
  face(name) { for (const m of this.faces ?? []) m.morphTargetInfluences.fill(0), name in m.morphTargetDictionary && (m.morphTargetInfluences[m.morphTargetDictionary[name]] = 1); this.dirty = true }
}
