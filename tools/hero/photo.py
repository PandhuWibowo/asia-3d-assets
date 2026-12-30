"""Pictures of a hero model in a dark studio, and the same close-up of the normal model and the hero side by side.
    blender -b --factory-startup -P tools/hero/photo.py -- angkot normal.glb hero.glb folder
Writes hero.webp and hero_closeup.webp. SAMPLES and WIDTH change the quality. A script with VIEWS and STAGE (and CLOSE for the comparison), like those of the water and the plants, is photographed in its own surroundings. BOTH = True: the first picture shows the front and, beside it, the back, for people."""
import bpy, importlib.util, math, os, pathlib, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from mathutils import Matrix, Vector
from stage import Stage
import large, recipes, thin, views
name, normal, hero, out = sys.argv[sys.argv.index("--") + 1:][:4]; WIDTH, SAMPLES = int(os.environ.get("WIDTH", 1800)), int(os.environ.get("SAMPLES", 160)); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sets = []
for f in normal, hero: old, before = set(bpy.data.objects), set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=f); sets.append([o for o in bpy.data.objects if o not in old]); thin.glow(f, [m for m in bpy.data.materials if m not in before])
bpy.context.view_layer.update(); large.coloured(sets[1])
def triangles(objects):
    """Corners and materials of everything the objects show."""
    P, M, names = [], [], []
    for o in objects:
        if o.type != "MESH": continue
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); k = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", k); W = np.array(o.matrix_world); P.append((v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3])[t].reshape(-1, 3, 3)); own = [m.name if m else "" for m in me.materials] or [""]; at = len(names); names += own; M.append(k + at)
    return np.concatenate(P), np.concatenate(M), names
P, M, names = triangles(sets[0]); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); kinds = [recipes.sort(n.split(".")[0], 0, 1, 0, False) for n in names]; bonus = np.array([.5 if k == "print" else 0. for k in kinds])
class Own:
    """The place and the views that an asset brings along."""
    def __init__(s, path, size): sys.path.append(os.path.join(HERE, "..", "lib")); q = importlib.util.spec_from_file_location("own", path); m = importlib.util.module_from_spec(q); os.environ["CPU"] = "1"; q.loader.exec_module(m); s.views, s.size = [*m.VIEWS, *([m.CLOSE] if hasattr(m, "CLOSE") else [])], size; s.near, s.both = hasattr(m, "CLOSE"), getattr(m, "BOTH", False); s.cam = m.STAGE(size, (WIDTH, WIDTH * 2 // 3)); r = bpy.context.scene.render; c = bpy.context.scene.cycles; c.samples = SAMPLES * 2; c.adaptive_threshold = .008; r.threads_mode, r.threads, r.image_settings.file_format = "FIXED", int(os.environ.get("THREADS", os.cpu_count())), "PNG"; s.W, s.H = WIDTH, WIDTH * 2 // 3
    def place(s, view, near=1.):
        v = s.views[view]; t = Vector(v[2:5]) if len(v) > 2 else Vector((*((lo + hi) / 2)[:2], (lo + hi)[2] / 4)); a, e = math.radians(v[0]), math.radians(v[1]); out = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); far = v[5] if len(v) > 2 else s.size * 1.25
        if len(v) == 2 and (hi - lo)[2] > .45 * (hi - lo)[:2].max(): t, far = s.fit(np.array(out))
        s.cam.location = t + out * far * near; s.cam.rotation_euler = (-out).to_track_quat("-Z", "Y").to_euler()
    def fit(s, out, fill=.86):
        """The middle and the distance at which something tall fills the picture without being cut off."""
        X = P.reshape(-1, 3)[:: max(1, len(P) // 9000)]; right = np.cross(-out, (0, 0, 1.)); right /= np.linalg.norm(right); up = np.cross(right, -out); half = s.cam.data.sensor_width / 2 / s.cam.data.lens; sides = [(right, half * fill), (up, half * s.H / s.W * fill)]; t = (lo + hi) / 2
        for _ in range(4):
            far = max(float((np.abs((X - t) @ d) / w + (X - t) @ out).max()) for d, w in sides); deep = far - (X - t) @ out
            for d, w in sides: k = (X - t) @ d / deep; t = t + d * float(k.max() + k.min()) / 2 * far
        return Vector(t), far
    shoot = Stage.shoot; sc = property(lambda s: bpy.context.scene)
class Room(Stage):
    """The inside of a room, seen with a wide lens in the light of its own lamps and of a pale sky behind its openings."""
    def __init__(s, *a, light=.9):
        super().__init__(*a); s.back.hide_render = True; N = s.sc.world.node_tree; b = N.nodes["Background"]; [N.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value, b.inputs[1].default_value = (.78, .88, 1., 1.), 1.1; s.sc.view_settings.exposure = light; s.sc.cycles.adaptive_threshold = .008
        for o, _ in s.lights: o.hide_render = True
    def stand(s, at, to, lens): s.cam.location = at; s.cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); D = s.cam.data; D.lens, D.clip_start, D.dof.use_dof = lens, .02, False
own = next((p for p in [*sorted(pathlib.Path(HERE).glob(f"shapes/{name}.py")), *sorted(pathlib.Path(HERE).parent.glob(f"*/{name}.py"))] if "\nVIEWS, STAGE = " in p.read_text()), None)
def show(i):
    for k, s in enumerate(sets):
        for o in s: o.hide_render = k != i
def shot(i, path, *size): show(i); st.shoot(path, *size); a = bpy.data.images.load(path); p = np.empty(len(a.pixels), np.float32); a.pixels.foreach_get(p); w, h = a.size; bpy.data.images.remove(a); return p.reshape(h, w, 4)
def write(path, p): h, w = p.shape[:2]; im = bpy.data.images.new("out", w, h, alpha=False); im.pixels.foreach_set(p.ravel()); im.filepath_raw = path; im.file_format = "WEBP"; im.save(quality=90); bpy.data.images.remove(im); print("HERO picture", os.path.basename(path), f"{w} x {h}, {os.path.getsize(path) / 1e3:.0f} kB", flush=True)
V = views.view(name); room = "inside" in V
if own: st = Own(own, float(np.linalg.norm(hi - lo))); st.place(0)
elif room: st = Room(float(np.linalg.norm(hi - lo)), float(lo[2]), WIDTH, WIDTH * 2 // 3, SAMPLES * 3, light=V["light"]); st.stand(*V["inside"], V["lens"][0])
else: st = Stage(float(np.linalg.norm(hi - lo)), float(lo[2]), WIDTH, WIDTH * 2 // 3, SAMPLES); st.middle = (lo + hi) / 2; way = views.view(name)["whole"]; st.place(way, *st.fit(P.reshape(-1, 3)[:: max(1, len(P) // 7000)], way))
def turn():
    """The models show their back, and with the second call their front again."""
    for o in [o for s in sets for o in s if o.parent is None]: o.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ o.matrix_world
    bpy.context.view_layer.update()
if own and st.both: half = WIDTH // 2, WIDTH * 2 // 3; front = shot(1, f"{out}/_a.png", *half); turn(); st.place(1); back = shot(1, f"{out}/_a.png", *half); turn(); write(f"{out}/hero.webp", np.concatenate([front, back], 1))
else: write(f"{out}/hero.webp", shot(1, f"{out}/_a.png"))
if own: st.place(*(-1,) if st.near else (0, .62))
elif room: st.stand(*V["near"], V["lens"][1])
else: st.place(*views.closeup(st, name, lo, hi, P, M, bonus), focus=True)
side = WIDTH // 2; left, right = (shot(i, f"{out}/_{i}.png", side, side) for i in (0, 1)); right[:, :max(2, WIDTH // 450), :3] = 1; write(f"{out}/hero_closeup.webp", np.concatenate([left, right], 1))
for x in "_a", "_0", "_1": os.remove(f"{out}/{x}.png")
