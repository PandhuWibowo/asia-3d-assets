"""Pictures of a hero model in a dark studio, and the same close-up of the normal model and the hero side by side.
    blender -b --factory-startup -P tools/hero/photo.py -- angkot normal.glb hero.glb folder
Writes hero.webp and hero_closeup.webp. SAMPLES and WIDTH change the quality."""
import bpy, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from mathutils import Vector
from stage import Stage
import recipes, views
name, normal, hero, out = sys.argv[sys.argv.index("--") + 1:][:4]; WIDTH, SAMPLES = int(os.environ.get("WIDTH", 1800)), int(os.environ.get("SAMPLES", 160)); os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sets = []
for f in normal, hero: old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); sets.append([o for o in bpy.data.objects if o not in old])
bpy.context.view_layer.update()
def triangles(objects):
    """Corners and materials of everything the objects show."""
    P, M, names = [], [], []
    for o in objects:
        if o.type != "MESH": continue
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); k = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", k); W = np.array(o.matrix_world); P.append((v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3])[t].reshape(-1, 3, 3)); own = [m.name if m else "" for m in me.materials] or [""]; at = len(names); names += own; M.append(k + at)
    return np.concatenate(P), np.concatenate(M), names
P, M, names = triangles(sets[0]); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); kinds = [recipes.sort(n.split(".")[0], 0, 1, 0, False) for n in names]; bonus = np.array([.5 if k == "print" else 0. for k in kinds]); st = Stage(float(np.linalg.norm(hi - lo)), float(lo[2]), WIDTH, WIDTH * 2 // 3, SAMPLES); st.middle = (lo + hi) / 2
def show(i):
    for k, s in enumerate(sets):
        for o in s: o.hide_render = k != i
def shot(i, path, *size): show(i); st.shoot(path, *size); a = bpy.data.images.load(path); p = np.empty(len(a.pixels), np.float32); a.pixels.foreach_get(p); w, h = a.size; bpy.data.images.remove(a); return p.reshape(h, w, 4)
def write(path, p): h, w = p.shape[:2]; im = bpy.data.images.new("out", w, h, alpha=False); im.pixels.foreach_set(p.ravel()); im.filepath_raw = path; im.file_format = "WEBP"; im.save(quality=90); bpy.data.images.remove(im); print("HERO picture", os.path.basename(path), f"{w} x {h}, {os.path.getsize(path) / 1e3:.0f} kB", flush=True)
way = views.view(name)["whole"]; st.place(way, *st.fit(P.reshape(-1, 3)[:: max(1, len(P) // 7000)], way)); write(f"{out}/hero.webp", shot(1, f"{out}/_a.png"))
st.place(*views.closeup(st, name, lo, hi, P, M, bonus), focus=True); side = WIDTH // 2; left, right = (shot(i, f"{out}/_{i}.png", side, side) for i in (0, 1)); right[:, :max(2, WIDTH // 450), :3] = 1; write(f"{out}/hero_closeup.webp", np.concatenate([left, right], 1))
for x in "_a", "_0", "_1": os.remove(f"{out}/{x}.png")
