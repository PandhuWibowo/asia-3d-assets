"""Step 3: the textures of one set (outer, inner, wheel, glass), from the largest size down.
blender -b work/hero.blend --factory-startup -P textures.py -- work outer 8192,4096,2048,1024"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from mathutils import Matrix, Vector
from bake import *; from pack import textures; import paint
WORK, SET, SIZES = sys.argv[sys.argv.index("--") + 1:]; SIZES = [int(x) for x in SIZES.split(",")]; J = json.load(open(f"{WORK}/hero.json")); D = bpy.data; w = D.objects["wheel"]; p0 = Vector(J["places"]["wheel_left_front"])
for k, p in J["places"].items():
    if k != "wheel_left_front": x = D.objects.new(k, w.data); x.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(0 if "left" in k else math.pi, 4, "Z") @ Matrix.Translation(-p0); bpy.context.scene.collection.objects.link(x)
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.name = "ground"; D.objects["glass"].hide_render = SET != "glass"  # the road and the other parts throw their shade into the hollows
obs = [D.objects[n] for n in dict(inner=["inner", "cabin"]).get(SET, [SET])]; say(SET, SIZES); hollows, rounded = masks(obs, SIZES[0]); G.masks = as_image("masks", hollows); parts, names = [], []
for o in obs: c = corners(o); own = [m.name for m in o.data.materials]; names += [x for x in own if x not in names]; c["M"] = np.array([names.index(x) for x in own], np.int32)[c["M"]]; parts.append(c)
paint.dress(WORK); R = flat(parts, [D.materials[x] for x in names], SIZES[0]); D.images.remove(G.masks); n = normals(rounded, R["height"], R["scale"], R["cover"]); del rounded
F = textures(SET, WORK, R["color"], R["orm"], n, R["cover"], hollows[..., 1:2], SIZES, alpha=SET == "glass"); json.dump(F, open(f"{WORK}/textures_{SET}.json", "w")); say(SET, "done")
