"""Step 4: puts shape and textures together. The parts have the names of the first angkot, so the hero can take its place.
blender -b work/hero.blend --factory-startup -P assemble.py -- work out 8192,4096,2048,1024"""
import sys, os, math, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from mathutils import Matrix, Vector
from bake import *; from pack import swap, write
WORK, OUT, SIZES = sys.argv[sys.argv.index("--") + 1:]; SIZES = [int(x) for x in SIZES.split(",")]; os.makedirs(OUT, exist_ok=True); J = json.load(open(f"{WORK}/hero.json")); SETS = ("outer", "inner", "wheel", "glass"); O = {n: bpy.data.objects[n] for n in (*SETS, "cabin")}
def turn_outward(me):
    """The patches in the window corners were built facing the cabin. Finds them by their shape, eight flat triangles around one corner on the skin, and turns them."""
    import bmesh; from collections import defaultdict
    n = len(me.polygons); T = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", T); T = T.reshape(n, 3); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); N = np.empty(n * 9, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(n, 3, 3); hub = defaultdict(list)
    for i, t in enumerate(T): [hub[v].append(i) for v in t]
    use = np.bincount(T.ravel(), minlength=len(V)); bad = []
    for v, f in hub.items():
        if len(f) != 8 or any(use[w] > 2 for i in f for w in T[i] if w != v): continue  # nothing else hangs on a patch
        p = V[T[f]]; g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]).sum(0); c = V[v]; out = np.array([c[0], 0, 0]) if abs(c[0]) > .70 and abs(c[1]) < 1.80 else np.array([c[0], c[1] - math.copysign(1.5, c[1]), 0])
        if c[2] > .8 and np.ptp(p.reshape(-1, 3), 0).max() < .06 and g @ out < 0: bad += f
    patches = [bad[i:i + 8] for i in range(0, len(bad), 8)]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in bad]; bm.to_mesh(me); bm.free(); me.update(); T2 = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", T2); p = V[T2.reshape(n, 3)[bad]]; g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); N[bad] = (g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12))[:, None]; me.normals_split_custom_set(N.reshape(-1, 3).tolist()); say("window corners turned outward:", len(bad) // 8); return patches
def borrow_paint(me, patches, step=.012):
    """The patches were painted while they still faced the cabin. Gives each one the paint of the panel just beyond its window corner."""
    from mathutils.bvhtree import BVHTree
    n = len(me.polygons); T = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", T); T = T.reshape(n, 3); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); layer = me.uv_layers["Hero"].uv; U = np.empty(n * 6, np.float32); layer.foreach_get("vector", U); U = U.reshape(n, 3, 2)
    P = V[T]; G = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); size = np.linalg.norm(G, axis=1); G /= np.maximum(size, 1e-12)[:, None]; panel = size > 1e-8; panel[[i for f in patches for i in f]] = False; low, high = P.min(1), P.max(1); far, done = [], 0
    for f in patches:
        g = G[f].mean(0); g /= np.linalg.norm(g); v, count = np.unique(T[f], return_counts=True); hub = V[v[count.argmax()]]; away = hub - V[v].mean(0); away -= g * (away @ g); q = hub + away / max(np.linalg.norm(away), 1e-9) * step
        near = np.flatnonzero(panel & (G @ g > .9) & (low < q + .02).all(1) & (high > q - .02).all(1))
        if not len(near): far.append(1.); continue
        at, _, i, d = BVHTree.FromPolygons(P[near].reshape(-1, 3).tolist(), np.arange(len(near) * 3).reshape(-1, 3).tolist()).find_nearest(Vector(q))
        far.append(d); a, b, c = P[near[i]]; ua, ub, uc = U[near[i]].astype(float); M = np.stack([ub - ua, uc - ua], 1) @ np.linalg.pinv(np.stack([b - a, c - a], 1)); U[f] = ua + (np.array(at) - a) @ M.T + (P[f] - hub) @ M.T * .01; done += 1  # one hundredth of the size, so a patch sees a single spot of paint
    layer.foreach_set("vector", U.ravel()); me.update(); say("window corners painted like the panel beside them:", done, "of", len(patches), "farthest", f"{max(far) * 1000:.1f} mm")
borrow_paint(O["outer"].data, turn_outward(O["outer"].data))
if "glTF Material Output" not in bpy.data.node_groups: g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); g.nodes.new("NodeGroupInput")
def stuff(s):
    """A material with stand-in pictures. swap() exchanges them for the real ones of every size."""
    m = bpy.data.materials.new(f"angkot_{s}"); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; L = N.links.new; T = []
    for k in ("color", "orm", "normal"): t = N.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(write(f"{WORK}/{s}_{k}", np.full((4, 4, 4 if k == "color" and s == "glass" else 3), .5))); t.image.colorspace_settings.name = "sRGB" if k == "color" else "Non-Color"; T.append(t)
    p, n, g = N.nodes.new("ShaderNodeSeparateColor"), N.nodes.new("ShaderNodeNormalMap"), N.nodes.new("ShaderNodeGroup"); g.node_tree = bpy.data.node_groups["glTF Material Output"]; L(T[0].outputs[0], b.inputs["Base Color"]); L(T[1].outputs[0], p.inputs[0]); L(p.outputs[1], b.inputs["Roughness"]); L(p.outputs[2], b.inputs["Metallic"]); L(p.outputs[0], g.inputs[0]); L(T[2].outputs[0], n.inputs[1]); L(n.outputs[0], b.inputs["Normal"]); m.use_backface_culling = True
    if s == "glass": L(T[0].outputs[1], b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    return m
M = {s: stuff(s) for s in SETS}
for k, o in O.items():
    me = o.data; me.materials.clear(); me.materials.append(M["inner" if k == "cabin" else k]); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.uv_layers.remove(me.uv_layers["UVMap"]); me.uv_layers["Hero"].name = "UVMap"
p0 = Vector(J["places"]["wheel_left_front"]); O["wheel"].data.transform(Matrix.Translation(-p0)); right = O["wheel"].data.copy(); right.transform(Matrix.Rotation(math.pi, 4, "Z")); root = bpy.data.objects.new("angkot", None); bpy.context.scene.collection.objects.link(root)
bpy.ops.object.select_all(action="DESELECT"); [O[k].select_set(True) for k in ("outer", "inner", "glass")]; bpy.context.view_layer.objects.active = O["outer"]; bpy.ops.object.join(); O["outer"].name = "bodywork"; parts = [O["outer"], O["cabin"]]
for k, p in J["places"].items(): x = bpy.data.objects.new(k, O["wheel"].data if "left" in k else right); x.location = p; x.rotation_euler.x = 2.2 if "rear" in k else 0; bpy.context.scene.collection.objects.link(x); parts.append(x)
bpy.data.objects.remove(O["wheel"])
for o in parts: o.parent = root
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts + [root]]; plain = f"{WORK}/plain.glb"; bpy.ops.export_scene.gltf(filepath=plain, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_tangents=True, export_vertex_color="NONE", export_copyright="PandhuWibowo, CC BY 4.0"); F = {s: json.load(open(f"{WORK}/textures_{s}.json")) for s in SETS}; bytes_ = {}
for k in SIZES: bytes_[f"{k // 1024}k"] = swap(plain, f"{OUT}/angkot_hero_{k // 1024}k.glb", {f"{s}_{c}": F[s][str(k if s == "outer" else k // 2)][c] for s in SETS for c in ("color", "orm", "normal")})
json.dump(dict(name="angkot", triangles=sum(len(o.data.polygons) for o in parts), bytes=bytes_), open(f"{OUT}/angkot_hero.json", "w"), indent=1); say("GLB", {k: f"{v / 1e6:.1f} MB" for k, v in bytes_.items()})
