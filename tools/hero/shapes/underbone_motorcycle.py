"""Fine shape of the underbone motorcycle: a complete 125 cc machine built part by part in tools/lib/underbone. Invented shape and brand.
The handlebar and both wheels keep the names and the axes of the normal model, so the two can be swapped."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from solid import LEVEL; from exporter import *; from underbone import bike
NAME = "underbone_motorcycle"; folder = f"{sys.argv[sys.argv.index('--') + 1]}/vehicles/{NAME}"; os.makedirs(folder, exist_ok=True); clear_scene(); obs = bike.objects(bike.build()); top = bpy.data.objects.new(NAME, None); bpy.context.scene.collection.objects.link(top)
for o in obs: o.parent = top
bpy.context.view_layer.update()
for o in [top, *obs]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{folder}/{NAME}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False); q = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs]); d = q.max(0) - q.min(0)
json.dump(dict(name=NAME, title="Underbone motorcycle", category="vehicles", style="125 cc class, unbranded", size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=sum(map(triangles, obs)), parts=[o.name for o in obs], material=sorted({m.name for o in obs for m in o.data.materials if m})), open(f"{folder}/info.json", "w"), indent=2)
print("ASSETS", NAME, sum(map(triangles, obs)), d.round(3))
