"""Pictures of a hero model in the studio of the other previews, and the same close-up of the normal model and the hero side by side.
    blender -b --factory-startup -P tools/hero/photo.py -- angkot normal.glb hero.glb folder
Writes hero.webp and hero_closeup.webp. SAMPLES and WIDTH change the quality."""
import bpy, math, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f"{HERE}/../lib"]
from exporter import photo, studio
from mathutils import Vector
import views
name, normal, hero, out = sys.argv[sys.argv.index("--") + 1:][:4]; WIDTH, SAMPLES = int(os.environ.get("WIDTH", 1800)), int(os.environ.get("SAMPLES", 160)); os.environ["CPU"] = "1"; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sets = []
for f in normal, hero: old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); sets.append([o for o in bpy.data.objects if o not in old])
bpy.context.view_layer.update(); box = np.array([o.matrix_world @ Vector(c) for o in sets[1] if o.type == "MESH" for c in o.bound_box]); lo, hi = box.min(0), box.max(0); mid = (lo + hi) / 2; B = float(np.linalg.norm(hi - lo)) * .88
cam = studio(B, (WIDTH, WIDTH * 2 // 3), SAMPLES); sc = bpy.context.scene; f = sc.render.image_settings; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .015; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", os.cpu_count()))
def show(i):
    for k, s in enumerate(sets):
        for o in s: o.hide_render = k != i
def shot(i, path, direction, target, distance): show(i); f.file_format = "PNG"; photo(cam, path, direction, target, distance); a = bpy.data.images.load(path); p = np.empty(len(a.pixels), np.float32); a.pixels.foreach_get(p); w, h = a.size; bpy.data.images.remove(a); return p.reshape(h, w, 4)
def write(path, p): h, w = p.shape[:2]; im = bpy.data.images.new("out", w, h, alpha=False); im.pixels.foreach_set(p.ravel()); im.filepath_raw = path; im.file_format = "WEBP"; im.save(quality=88); bpy.data.images.remove(im); print("HERO picture", os.path.basename(path), f"{w} x {h}, {os.path.getsize(path) / 1e3:.0f} kB", flush=True)
v = views.view(name); write(f"{out}/hero.webp", shot(1, f"{out}/_a.png", v["whole"], mid, B * 2.55 * v["away"]))
at = lo + (hi - lo) * np.array(v["at"]); sc.render.resolution_x = sc.render.resolution_y = WIDTH // 2; d = v["span"] * float(np.linalg.norm(hi - lo)) / (cam.data.sensor_width / cam.data.lens); left, right = (shot(i, f"{out}/_{i}.png", v["close"], at, d) for i in (0, 1)); right[:, :4, :3] = 1; write(f"{out}/hero_closeup.webp", np.concatenate([left, right], 1))
for x in "_a", "_0", "_1": os.remove(f"{out}/{x}.png")
