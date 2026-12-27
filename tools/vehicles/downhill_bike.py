"""Downhill bike with 27.5 inch wheels and 200 mm of travel at both ends. Shape and colours follow photos of a production bike, all brands on it are invented (BRANDS in tools/lib/downhill/livery.py).
Steering, both wheels, cranks, pedals, swingarm, and link are parts of their own that turn around the right places. DETAIL=0 builds the fine model that the hero is made from."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from solid import LEVEL; from exporter import *; from downhill import bike
NAME = "downhill_bike"; folder = f"{sys.argv[sys.argv.index('--') + 1]}/vehicles/{NAME}"; os.makedirs(folder, exist_ok=True); first = LEVEL[0]
def write(level):
    """Builds the bike at one level of detail and saves it."""
    LEVEL[0] = level; clear_scene(); obs = bike.objects(bike.build()); top = bpy.data.objects.new(NAME, None); bpy.context.scene.collection.objects.link(top); obs[0].parent = top; bpy.context.view_layer.update()
    for o in [top, *obs]: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{NAME}{f'_lod{level - 1}' if level > 1 else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False); return obs
lighter = {} if FAST else {f"triangles_lod{k - 1}": sum(map(triangles, write(k))) for k in (3, 2)}; obs = write(first); q = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs]); lo, hi = q.min(0), q.max(0); d = hi - lo
info = dict(name=NAME, title="Downhill bike", category="vehicles", style="27.5 inch wheels, 200 mm travel, invented brands", size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=sum(map(triangles, obs)), parts=[o.name for o in obs], material=sorted({m.name for o in obs for m in o.data.materials if m}), **dict(sorted(lighter.items())))
json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", NAME, info["triangles"], info["size_m"])
if not FAST:
    B = float(np.linalg.norm(d)) * .88; cam = studio(B); mid = (lo + hi) / 2; P_ = lambda s, x, z: (x, -s, z)
    for i, (way, at, far) in enumerate((((-50, 10), mid, B * 2.35), ((-90, 3), mid, B * 2.35), ((-66, 20), P_(-.07, 0, .54), 1.0), ((38, 12), mid, B * 2.35), ((-108, 12), P_(-.50, -.05, .36), .95), ((-26, 14), P_(.30, 0, .90), 1.15))): photo(cam, f"{folder}/preview{f'_{i}' if i else ''}.png", way, at, far)
