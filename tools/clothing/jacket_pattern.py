"""Base jacket shape: a loose pattern over the body, simulated as cloth, saved to jacket_pattern.blend.
blender -b --factory-startup -P jacket_pattern.py -- base_jacket.blend jacket_pattern.blend [photo.png]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from shapes import *
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index("--") + 1:]; clear_scene()
with bpy.data.libraries.load(A[0]) as (a, b): b.objects = a.objects
for o in b.objects: bpy.context.scene.collection.objects.link(o)
rig = next(o for o in b.objects if o.type == "ARMATURE"); j = next(o for o in b.objects if o.type == "MESH"); j.modifiers.clear(); j.parent = None; j.data.materials.clear(); NECK = np.array(rig.data.bones["neck_01"].head_local)
body_main = j.copy(); body_main.data = j.data.copy(); body_main.name = "body_main"; bpy.context.scene.collection.objects.link(body_main)
# ---------- New stand-up collar ----------
bm = bmesh.new(); bm.from_mesh(j.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); dl = bm.verts.layers.deform.active; ly = NECK[1] + .002
r = lambda v: math.hypot(v.co.x / 1.06, v.co.y - ly)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: c.z > 1.345 and math.hypot(c.x / 1.06, c.y - ly) < .088)(f.calc_center_median())], context="FACES")
# Drop loose leftovers of the old collar: keep the largest connected part.
pending, parts = set(bm.faces), []
while pending:
    q = [pending.pop()]; g = set(q)
    while q:
        for e in q.pop().edges:
            for f in e.link_faces:
                if f in pending: pending.discard(f); g.add(f); q.append(f)
    parts.append(g)
discard_set = [f for g in parts if g is not max(parts, key=len) for f in g]; print("CHECK parts", sorted(map(len, parts)))
if discard_set: bmesh.ops.delete(bm, geom=discard_set, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
# Trim triangles that stick into the neck hole until every border vertex has exactly two border edges.
while True:
    f = [f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= 2 and f.calc_center_median().z > 1.30]
    if not f: break
    bmesh.ops.delete(bm, geom=f, context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
border = {e for e in bm.edges if e.is_boundary and all(v.co.z > 1.28 and abs(v.co.x) < .2 for v in e.verts)}; e0 = next(iter(border)); L = [e0.verts[0], e0.verts[1]]; wear = {e0}
while True:
    e = next((e for e in L[-1].link_edges if e in border and e not in wear), None)
    if not e: break
    wear.add(e); v = e.other_vert(L[-1])
    if v is L[0]: break
    L.append(v)
# Flatten what is left of the old collar opening on the chest.
for _ in range(14):
    vs = [v for v in bm.verts if v.co.z > 1.27 and v.co.y < .03 and abs(v.co.x) < .115 and not v.is_boundary]; fresh = [sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in vs]
    for v, c in zip(vs, fresh): v.co = v.co.lerp(c, .5)
print("CHECK neck loop", len(L), "leftover", len(border) - len(wear)); gn = {g.name: g.index for g in j.vertex_groups}; prev = L
for t in (.12, .4, .7, 1.0):
    q = []
    for v in L:
        a = math.atan2(v.co.x, -(v.co.y - ly)); c = math.cos(a); target = Vector((math.sin(a) * (.0765 - .004 * t), ly + .006 * c * t - math.cos(a) * (.080 - .004 * t), 1.392 + .062 * t - .016 * c * (1 - .3 * t))); k = min(1, .45 + t * 1.4) if t < .5 else 1; w = bm.verts.new(v.co.lerp(target, k)); w[dl][gn["neck_01"]] = .55 + .25 * t; w[dl][gn["spine_03"]] = .45 - .25 * t; q.append(w)
    for i in range(len(L)): k = (i + 1) % len(L); bm.faces.new((prev[i], prev[k], q[k], q[i]))
    prev = q
def slice_off(co, no):
    """Cut straight and drop the outer side."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
slice_off((0, 0, .863), (0, 0, -1)); hb = rig.data.bones
for s_ in "lr":
    a, b_ = hb[f"lowerarm_{s_}"].head_local, hb[f"hand_{s_}"].head_local; d = (b_ - a).normalized()
    # The infinite plane also crosses the body, so only the forearm faces are cut.
    fl = [f for f in bm.faces if abs(f.calc_center_median().x) > .40 and f.calc_center_median().x * b_.x > 0]; ge = list({v for f in fl for v in f.verts}) + list({e for f in fl for e in f.edges}) + fl
    bmesh.ops.bisect_plane(bm, geom=ge, plane_co=b_ - d * .008, plane_no=d, clear_outer=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(j.data); bm.free()
# ---------- Loosen and smooth ----------
m = j.modifiers.new("s", "SUBSURF"); m.levels = 2; bpy.context.view_layer.objects.active = j; j.select_set(True); bpy.ops.object.modifier_apply(modifier="s"); me = j.data; N = len(me.vertices)
P0 = np.array([tuple(v.co) for v in me.vertices]); nr = np.array([tuple(v.normal) for v in me.vertices]); x, y, z = np.abs(P0[:, 0]), P0[:, 1], P0[:, 2]
tl = {n: np.array(rig.data.bones[n].head_local) for n in ("upperarm_l", "lowerarm_l", "hand_l")}; arm_part = np.clip((x - .20) / .05, 0, 1); d = tl["hand_l"] - tl["lowerarm_l"]; pj = np.stack([x, y, z], -1); tip = ((pj - tl["hand_l"]) @ (d / np.linalg.norm(d)))
collar = np.clip((z - 1.385) / .03, 0, 1) * (np.hypot(P0[:, 0] / 1.06, y - ly) < .105); hem = np.clip((.900 - z) / .03, 0, 1) * (x < .22); cuff = np.clip((tip + .066) / .02, 0, 1) * (x > .3); neck_part = np.clip((.150 - np.hypot(P0[:, 0], y - ly)) / .05, 0, 1) * (z > 1.30); snug = np.maximum.reduce([collar, hem, cuff, neck_part])
P1 = P0 + nr * (.010 * (1 - snug) + .004 * snug + .006 * arm_part * (1 - cuff))[:, None]; me.vertices.foreach_set("co", P1.astype(np.float32).ravel())
for n, w in (("_snug", snug), ("_pin", np.maximum.reduce([collar, cuff, hem * .9, neck_part * .5]))):
    g = j.vertex_groups.new(name=n)
    for i in range(N):
        if w[i] > .001: g.add([i], float(w[i]), "REPLACE")
# ---------- Cloth simulation ----------
b = body_main; s = b.modifiers.new("s", "SUBSURF"); s.levels = 1; b.modifiers.new("t", "COLLISION"); b.collision.thickness_outer = .003; b.collision.cloth_friction = 12
c = j.modifiers.new("fabric", "CLOTH"); q = c.settings; q.quality = 7; q.mass = .16; q.tension_stiffness = q.compression_stiffness = 28; q.shear_stiffness = 14; q.bending_stiffness = .22; q.tension_damping = q.compression_damping = 12; q.bending_damping = .6; q.air_damping = 2.2; q.vertex_group_mass = "_pin"; q.pin_stiffness = 6; q.vertex_group_shrink = "_snug"; q.shrink_min = -.085; q.shrink_max = .0
k = c.collision_settings; k.collision_quality = 3; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = .003; sc = bpy.context.scene; sc.frame_end = 45; c.point_cache.frame_end = 45
import time; t0 = time.time()
for f in range(1, 46): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get(); h = bpy.data.meshes.new_from_object(j.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); P2 = np.array([tuple(v.co) for v in h.vertices]); print("CHECK sim", round(time.time() - t0, 1), "s, max shift", np.linalg.norm(P2 - P1, axis=1).max().round(3), "nan", np.isnan(P2).any(), "front_side", len(h.polygons))
k_ = np.maximum(collar, cuff)[:, None]; P2 = P2 * (1 - k_) + P1 * k_; h.vertices.foreach_set("co", P2.astype(np.float32).ravel()); j.modifiers.clear(); j.data = h; j.name = h.name = "jacket_pattern"
for n in ("_snug", "_pin"): j.vertex_groups.remove(j.vertex_groups[n])
lg = {g.index for g in j.vertex_groups if g.name.startswith(("upperarm", "lowerarm", "hand"))}; wl = np.array([sum(g.weight for g in v.groups if g.group in lg) for v in h.vertices])
for n, w in (("arm_weight", wl), ("snug", snug), ("collar", collar), ("hem", hem), ("cuff", cuff)): h.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", w.astype(np.float32))
t = h.attributes.new("pattern", "FLOAT_VECTOR", "POINT"); t.data.foreach_set("vector", P0.astype(np.float32).ravel())
body_main.modifiers.clear(); body_main.hide_render = True; bpy.data.libraries.write(A[1], {j, rig, body_main}, compress=True)
if len(A) > 2:
    import exporter as K; K.FAST = True; m = bpy.data.materials.new("x"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.02, .22, .06, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55; h.materials.clear(); h.materials.append(m); h.polygons.foreach_set("material_index", [0] * len(h.polygons)); smooth_all(j, 180); rig.hide_render = True; cam = K.studio(1.1, (1100, 900))
    for i, a in enumerate((0, 30, 180)): K.photo(cam, A[2].replace(".png", f"{i}.png"), (a, 5), (0, 0, 1.17), 3.0)
