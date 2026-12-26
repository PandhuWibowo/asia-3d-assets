"""Fictional Asian heads: blended Rocketbox faces (MIT) with sculpted features, new skin, and a buzz-cut scalp.
blender -b --factory-startup -P head.py -- NAME SOURCES_FOLDER ASSETS_FOLDER"""
import sys, os, json, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../lib"]
from head_base import *; import exporter as K
name, SOURCES, ASSETS = sys.argv[sys.argv.index("--") + 1:][:3]; t0 = time.time(); SIZE = 1024 if K.FAST else 2048
# shape: face shapes to mix. photo: skin photos to mix. Sculpt values are 0 = leave alone, 1 = clearly visible.
HEADS = {
    "head_man_01": dict(title="Man, Southeast Asian, 20s", group="m", shape={"Male_Adult_10": .65, "Male_Adult_17": .35}, photo={"Male_Adult_10": 1}, skin="#a5744f", hair="#17120f", lid=.5, bridge=.6, nose=.9, cheek=.6, jaw=.35, lips=.8),
    "head_man_02": dict(title="Man, East Asian, 20s", group="m", shape={"Male_Adult_10": .75, "Male_Adult_11": .25}, photo={"Male_Adult_10": .7, "Male_Adult_11": .3}, skin="#cf9f7d", hair="#15110f", lid=1.0, bridge=.8, nose=.35, cheek=.9, jaw=-.5, lips=.2),
    "head_man_03": dict(title="Man, South Asian, 30s, bearded", group="m", shape={"Male_Adult_15": .55, "Male_Adult_17": .45}, photo={"Male_Adult_15": 1}, skin="#91623f", hair="#120e0c", lid=0, bridge=-.2, nose=.3, cheek=.1, jaw=0, lips=.4),
    "head_man_04": dict(title="Man, Southeast Asian, 60s", group="m", shape={"Male_Adult_10": .45, "Male_Adult_03": .55}, photo={"Male_Adult_10": 1}, skin="#8f6243", hair="#8d8a86", lid=.7, bridge=.5, nose=1.0, cheek=1.0, jaw=.1, lips=.1, wrinkles=("Male_Adult_03", 1.25), recede=9),
    # The base of the old man that head_parts.py takes apart; there he also gets his hair, brows, and beard.
    "head_man_05": dict(title="Old man, South Asian, 70s", group="m", shape={"Male_Adult_15": .45, "Male_Adult_17": .25, "Male_Adult_03": .30}, photo={"Male_Adult_03": 1}, skin="#6b3d2a", hair="#b9b4aa", brow="#2a201b", lid=1.0, bridge=.1, nose=1.3, cheek=.5, jaw=.35, lips=-.2, wrinkles=("Male_Adult_03", 1.35), old=1.0, mood=.80, beard="#8d8780"),
    "head_woman_01": dict(title="Woman, Southeast Asian, 20s", group="f", shape={"Female_Adult_10": .6, "Female_Adult_03": .4}, photo={"Female_Adult_10": 1}, skin="#b98660", hair="#17110f", lid=.4, bridge=.5, nose=.6, cheek=.5, jaw=-.2, lips=.8),
    "head_woman_02": dict(title="Woman, East Asian, 20s", group="f", shape={"Female_Adult_03": .8, "Female_Adult_10": .2}, photo={"Female_Adult_10": .55, "Female_Adult_09": .45}, skin="#cd9a7a", hair="#14100f", lid=.8, bridge=.7, nose=.15, cheek=.6, jaw=-.8, lips=.4),
    "head_woman_03": dict(title="Woman, South Asian, 30s", group="f", shape={"Female_Adult_10": .5, "Female_Adult_06": .5}, photo={"Female_Adult_10": .6, "Female_Adult_06": .4}, skin="#97684a", hair="#120d0c", lid=0, bridge=-.2, nose=.2, cheek=.1, jaw=0, lips=.7),
    "head_woman_04": dict(title="Woman, Southeast Asian, 60s", group="f", shape={"Female_Adult_06": .7, "Female_Adult_10": .3}, photo={"Female_Adult_06": .7, "Female_Adult_10": .3}, skin="#a57755", hair="#8a8683", lid=.7, bridge=.5, nose=.9, cheek=.7, jaw=.35, lips=0, wrinkles=("Male_Adult_03", 1.1)),
}
C = HEADS[name]; G = C["group"]; OUT = f"{ASSETS}/heads/{name}"; os.makedirs(OUT, exist_ok=True); TMP = os.path.join(bpy.app.tempdir, name); os.makedirs(TMP, exist_ok=True)
RECIPES = {"smile": {"MouthSmileLeft": .8, "MouthSmileRight": .8, "CheekSquintLeft": .5, "CheekSquintRight": .5, "EyeSquintLeft": .25, "EyeSquintRight": .25}, "pout": {"MouthFrownLeft": .9, "MouthFrownRight": .9, "BrowInnerUp": .7, "MouthShrugLower": .35}, "angry": {"BrowDownLeft": 1, "BrowDownRight": 1, "NoseSneerLeft": .4, "NoseSneerRight": .4, "MouthFrownLeft": .4, "MouthFrownRight": .4, "EyeSquintLeft": .3, "EyeSquintRight": .3},
    "blink": {"EyeBlinkLeft": 1, "EyeBlinkRight": 1}, "brows": {"BrowInnerUp": .8, "BrowOuterUpLeft": .9, "BrowOuterUpRight": .9, "EyeWideLeft": .25, "EyeWideRight": .25}, "look_left": {"EyeLookOutLeft": 1, "EyeLookInRight": 1}, "look_right": {"EyeLookInLeft": 1, "EyeLookOutRight": 1}, "look_up": {"EyeLookUpLeft": 1, "EyeLookUpRight": 1}, "look_down": {"EyeLookDownLeft": 1, "EyeLookDownRight": 1},
    **{f"v_{k}": {v: 1} for k, v in dict(a="_aa", i="_I", u="_U", e="_E", o="_O", m="_PP", f="_FF", s="_SS", n="_DD").items()}}
bpy.ops.wm.read_factory_settings(use_empty=True); heads = {n: Head(SOURCES, n) for n in {BASE[G], *C["shape"], *C["photo"]}}; base = heads[BASE[G]]; me = base.mesh; hs = base.slot["head"]
print("CHECK loaded", round(time.time() - t0, 1))

# ---------- Shape ----------
P = blend_faces(base, [(heads[n], w) for n, w in C["shape"].items()]); ids = np.array(sorted(base.uv)); fw = np.zeros(len(P)); fw[ids] = face_weight(np.array([base.uv[i] for i in ids]), .85, 1.2)
def push(cx, cz, r, vec, amount):
    """Move the surface around (|x|, z) in millimetres: vec = (outwards, forwards, up)."""
    global P
    k = np.exp(-(((np.abs(P[:, 0]) - cx) ** 2 + (P[:, 2] - cz) ** 2) / r ** 2)) * fw * (P[:, 1] < .045) * amount / 1000; P = P + np.stack([k * vec[0] * np.tanh(P[:, 0] / .004), -k * vec[1], k * vec[2]], -1)
push(.000, -.004, .013, (0, -3.2, 0), C["bridge"]); push(.000, -.020, .012, (.6, -1.6, 0), C["bridge"]); push(.034, .020, .016, (0, -1.4, 0), C["bridge"])
push(.013, -.043, .010, (2.2, .2, .3), C["nose"]); push(.000, -.040, .009, (0, -1.8, -.6), C["nose"])
push(.017, .003, .006, (0, .5, -2.0), C["lid"]); push(.032, .007, .010, (0, .7, -1.5), C["lid"]); push(.033, .015, .010, (0, 2.0, -.8), C["lid"]); push(.046, .001, .008, (.4, 0, 1.4), C["lid"])
push(.052, -.028, .022, (1.8, 2.6, 0), C["cheek"]); push(.050, -.088, .026, (3.4, 0, 0), C["jaw"]); push(.0, -.112, .016, (0, 1.4, -1.6), -C["jaw"])
push(.0, -.069, .012, (0, 1.3, .15), C["lips"]); push(.0, -.084, .012, (0, 1.7, -.2), C["lips"])
if "old" in C:
    # Bags under the eyes, folds from the nose to the mouth, full cheeks above them, hollow temples, and a round nose tip.
    push(.032, -.013, .008, (0, 1.5, -.4), C["old"]); push(.032, -.023, .007, (0, -1.0, 0), C["old"]); push(.033, -.052, .008, (0, -2.4, 0), C["old"]); push(.045, -.036, .014, (1.2, 2.6, .8), C["old"]); push(.062, .022, .018, (-1.8, -1.0, 0), C["old"]); push(.0, -.041, .009, (0, 2.2, -.9), C["old"]); push(.014, -.044, .007, (1.6, .8, 0), C["old"]); push(.033, .017, .008, (0, 1.6, -1.0), C["old"])
if "mood" in C: P = P + C["mood"] * sum(w * base.key(k) for k, w in (RECIPES["smile"] | {"EyeSquintLeft": .8, "EyeSquintRight": .8, "BrowInnerUp": .15}).items())
P = drag_mouth(base, P)

# ---------- Mesh: head without hair, plus lashes ----------
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); uvl = bm.loops.layers.uv.active; layers = {e: bm.verts.layers.float_vector.new("key_" + e) for e in RECIPES}; body = bm.verts.layers.float.new("neck")
for e, r in RECIPES.items():
    d = sum(w * base.key(k) for k, w in r.items())
    for v in bm.verts: v[layers[e]] = d[v.index]
for v in bm.verts: v.co = Vector(P[v.index]); v[body] = base.body[v.index]
# Close the mouth: both lip edges meet on one curve and the teeth sit slightly further back.
in_mouth = lambda l: l[uvl].uv.x < .24 and l[uvl].uv.y < .42
near_lips = [v for v in bm.verts if abs(v.co.x) < .032 and -.10 < v.co.z < -.055 and v.co.y < .02 and v.link_loops and v.link_faces[0].material_index == hs]
rim = [v for v in near_lips if any(in_mouth(l) for l in v.link_loops) and not all(in_mouth(l) for l in v.link_loops)]
if rim:
    outer = {v: np.mean([e.other_vert(v).co.z for e in v.link_edges if not all(in_mouth(l) for l in e.other_vert(v).link_loops)] or [v.co.z]) - v.co.z for v in rim}; x = np.array([v.co.x for v in rim]); z = np.array([v.co.z for v in rim]); up = np.array([outer[v] > 0 for v in rim]); inner = np.abs(x) < .024
    fit = [np.polyfit(np.abs(x[k & inner]), z[k & inner], 2) for k in (up, ~up)]; middle = (fit[0] + fit[1]) / 2; print("CHECK lips", len(rim), "gap mm", round(1000 * float(fit[0][2] - fit[1][2]), 2))
    for v, u in zip(rim, up):
        k = 1 - float(smoothstep(abs(v.co.x), .018, .027)); d = (float(np.polyval(middle, abs(v.co.x))) + (-.0013 if u else .0013) - v.co.z) * k; v.co.z += d
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in outer and not all(in_mouth(l) for l in w.link_loops): w.co.z += d * .22
    for v in bm.verts:
        if v.link_loops and v not in outer and all(in_mouth(l) for l in v.link_loops): v.co.y += .006
seen, parts = set(), []
for v in bm.verts:
    if v in seen: continue
    q, stack = [], [v]; seen.add(v)
    while stack:
        a = stack.pop(); q.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); stack.append(b)
    parts.append(q)
for q in parts:
    c = np.array([tuple(v.co) for v in q]); slot = {f.material_index for v in q for f in v.link_faces}; lash = slot == {base.slot["opacity"]} and np.abs(c[:, 2]).max() < .03 and c[:, 1].max() < .05
    if not lash and (hs not in slot or c[:, 1].mean() > .12 or slot == {base.slot["opacity"]}): bmesh.ops.delete(bm, geom=q, context="VERTS")
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in (hs, base.slot["opacity"])], context="FACES"); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, .06, -.185), plane_no=(0, -.42, -1), clear_outer=True); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
if G == "f":
    # The female base has a bun; cut it off, close the hole, and give the skull the male shape at 95 %.
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if -.095 < v.co.z < .012 and v.co.y > .168 + .42 * v.co.z and abs(v.co.x) < .06], context="VERTS"); edge = [e for e in bm.edges if e.is_boundary and all(v.co.y > .10 and v.co.z > -.12 for v in e.verts)]; made = bmesh.ops.holes_fill(bm, edges=edge, sides=0)["faces"]; made = bmesh.ops.triangulate(bm, faces=made)["faces"]
    bm.verts.ensure_lookup_table(); q = min((v for v in bm.verts if v.link_loops and v.link_faces[0].material_index == hs), key=lambda v: (v.co - Vector((.03, .15, .09))).length); patch = q.link_loops[0][uvl].uv.copy(); q = min((v for v in bm.verts if v.link_loops and v.link_faces[0].material_index == hs), key=lambda v: (v.co - Vector((.03, .11, -.12))).length); bare = q.link_loops[0][uvl].uv.copy()
    for f in made:
        # The patch borrows one spot of the scalp or neck texture.
        f.material_index = hs; spot = patch if hairline(np.array(f.calc_center_median()), G) > 0 else bare
        for l in f.loops: l[uvl].uv = spot + Vector((.004 * l.vert.co.x / .05, .004 * l.vert.co.z / .05))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
def scalp(v): return float(hairline(np.array(v.co), G))
hairy = [(v, float(smoothstep(scalp(v), -12, 6))) for v in bm.verts if v.co.z > -.08 and not v.is_boundary and v.link_faces[0].material_index == hs and abs(polar(np.array(v.co), G)[1]) < 91 and scalp(v) > -12]
for _ in range(4 if G == "m" else 12):
    new = [sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v, _ in hairy]
    for (v, w), c in zip(hairy, new): v.co = v.co.lerp(c, w * .5)
if G == "f":
    from mathutils.bvhtree import BVHTree
    ref = Head(SOURCES, BASE["m"]); centre = Vector(SKULL["f"][0]); tree = BVHTree.FromPolygons([tuple(q * .95) for q in ref.P], [tuple(f.vertices) for f in ref.mesh.polygons]); ref.discard()
    for v, w in hairy:
        d = (v.co - centre).normalized(); hit = tree.ray_cast(centre + d * .25, -d)[0]
        if hit: v.co = v.co.lerp(hit, w)
    for _ in range(3):
        new = [sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v, _ in hairy]
        for (v, w), c in zip(hairy, new): v.co = v.co.lerp(c, .4)
bm.normal_update()
mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
co = lambda m: np.array([tuple(v.co) for v in m.vertices]); X = co(mesh); keys = {e: np.array([tuple(d.vector) for d in mesh.attributes["key_" + e].data]) for e in RECIPES}; neck = np.array([d.value for d in mesh.attributes["neck"].data])
for e in RECIPES: mesh.attributes.remove(mesh.attributes["key_" + e])
o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; s.boundary_smooth = "PRESERVE_CORNERS"
def smooth(coords):
    mesh.vertices.foreach_set("co", coords.astype(np.float32).ravel()); mesh.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
final = smooth(X); X2 = co(final); keys2 = {}
for e, d in keys.items(): m = smooth(X + d); keys2[e] = co(m) - X2; bpy.data.meshes.remove(m)
low = mesh; low.vertices.foreach_set("co", X.astype(np.float32).ravel()); o.modifiers.clear()

# ---------- Textures ----------
low.calc_loop_triangles(); uv = np.empty(len(low.loops) * 2, np.float32); low.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); tris = [t for t in low.loop_triangles if t.material_index == hs]; Q, inside = raster(np.array([uv[list(t.loops)] for t in tris]), np.array([X[list(t.vertices)] for t in tris]), SIZE // 2); Q = Q.repeat(2, 0).repeat(2, 1).astype(np.float64); Q = np.stack([blur(Q[..., i], 1) for i in range(3)], -1)
V, U = np.mgrid[0:SIZE, 0:SIZE] / SIZE; UV = np.stack([U, V], -1); small = (U < .36) & (V < .42) & ((U < .15) | (V < .17)); eye = np.hypot(U - EYE_UV[0], V - EYE_UV[1]) < .078; px = SIZE / 2048
photo = sum(w * heads[n].image("head_color", SIZE)[..., :3].astype(np.float64) for n, w in C["photo"].items()); b_color = base.image("head_color", SIZE)[..., :3].astype(np.float64); b_normal = base.image("head_normal", SIZE)[..., :3].astype(np.float64); first = heads[max(C["photo"], key=C["photo"].get)]; f_normal = first.image("head_normal", SIZE)[..., :3].astype(np.float64)
core = face_weight(UV, .3, .6); w = face_weight(UV, .78 if G == "m" else .70, 1.02); mean = lambda c, m: np.average(c.reshape(-1, 3), axis=0, weights=np.clip(m, 1e-9, None).ravel()); tone = hex_rgb(C["skin"]) * .9
cheeks = (np.hypot((np.abs(U - .5) - .075) / .03, (V - .645) / .03) < 1).astype(float); photo = photo * (tone / mean(photo, cheeks)); even = luminance(photo)[..., None] / luminance(tone) * tone; photo = photo * .68 + even * .32; b_skin = b_color * (tone / mean(b_color, cheeks)); ear = smoothstep(-np.hypot((np.abs(U - .5) - .255) / .050, (V - .655) / .068), -1.05, -.75)
# New skin wherever the source photo shows hair, clothing, or jewellery.
pores = 1 + .07 * (noise(700, 1, SIZE) - .5) + .10 * (noise(120, 2, SIZE) - .5) + .10 * (noise(18, 3, SIZE) - .5); plain = tone * pores[..., None] * (1 - .05 * noise(9, 4, SIZE))[..., None]
color = plain + (b_skin * .97 - plain) * ear[..., None]; color = color + (photo - color) * w[..., None]
if "wrinkles" in C:
    old = Head(SOURCES, C["wrinkles"][0]) if C["wrinkles"][0] not in heads else heads[C["wrinkles"][0]]; L = luminance(old.image("head_color", SIZE)[..., :3].astype(np.float64)); lines = np.clip(blur(L, 1) / np.maximum(blur(L, int(24 * px)), .05), .5, 1.3); k = face_weight(UV, .7, 1.1)
    for x, y, a, c in ((.44, .725, .045, .022), (.56, .725, .045, .022), (.5, .595, .06, .025), (.5, .645, .045, .02)): k = k * smoothstep(np.hypot((U - x) / a, (V - y) / c), .9, 1.5)
    color *= (1 + (lines ** C["wrinkles"][1] - 1) * k)[..., None]; f_normal = f_normal + (old.image("head_normal", SIZE)[..., :3] - .5) * (k * .9)[..., None]; heads[C["wrinkles"][0]] = old
hl = hairline(Q, G, C.get("recede", 0)) + 5 * (noise(90, 5, SIZE) - .5) + 4 * (noise(260, 6, SIZE) - .5); buzz = smoothstep(hl, -5, 7) * ~small; stubble = np.random.default_rng(3).random((SIZE, SIZE)); stubble = blur(stubble, 1); stubble = np.clip((stubble - stubble.mean()) / stubble.std() * .5 + .5, 0, 1)
hair = hex_rgb(C["hair"]); color = color + (hair * (.8 + .6 * stubble)[..., None] - color) * (buzz * (.74 + .24 * stubble))[..., None]
if "brow" in C:
    a, v = np.abs(U - .5), V - .745 - .012 * np.sin(np.clip((np.abs(U - .5) - .03) / .09, 0, 1) * 2.4); g = np.exp(-(v / .0085) ** 4) * smoothstep(a, .022, .040) * (1 - smoothstep(a, .100, .124)); color = color + (hex_rgb(C["brow"]) * (.8 + .6 * stubble)[..., None] - color) * (g * (.35 + .4 * stubble))[..., None]
elif C["hair"] > "#5": g = face_weight(UV, .8, 1.1) * smoothstep(-luminance(color), -.26, -.12) * (np.abs(V - .725) > .018) * (V > .5); color = color + (hair * .8 - color) * (g * .55)[..., None]
source_eye = base.image("head_color", SIZE)[..., :3].astype(np.float64); color[small] = source_eye[small]; color[eye & small] = source_eye[eye & small]; iris = smoothstep(-np.hypot(U - EYE_UV[0], V - EYE_UV[1]), -.034, -.026); L = luminance(color)[..., None]; color = color + (L * np.array((.36, .23, .165)) - color) * iris[..., None]
if "old" in C:
    H = wrinkle_map(SIZE) * C["old"]; rough_skin = (noise(520, 21, SIZE) - .5) * .30 + (noise(210, 22, SIZE) - .5) * .30; nose_ = np.exp(-(((U - .5) / .035) ** 2 + ((V - .682) / .035) ** 2)); H = H + rough_skin * face_weight(UV, .8, 1.1) * (.55 + 1.5 * nose_); f_normal[..., :2] -= np.stack(np.gradient(H)[::-1], -1) * .62 * (SIZE / 2048); m = (w * ~small)[..., None]
    red = np.exp(-(((U - .5) / .05) ** 2 + ((V - .69) / .045) ** 2)) + .6 * np.exp(-(((np.abs(U - .5) - .085) / .03) ** 2 + ((V - .665) / .028) ** 2)); blotch = noise(34, 23, SIZE) - .5
    color = color * (1 + m * (np.clip(blur(H, 1), -1.2, .5) * .34 + blotch * .16)[..., None] * (1.0, 1.12, 1.2)) * (1 + m * red[..., None] * (.05, -.05, -.05)); eyes_ = np.exp(-(((np.abs(U - .5) - .070) / .040) ** 2 + ((V - .712) / .022) ** 2)); color = color * (1 - m * .30 * eyes_[..., None])
if "old" in C:
    # The photos have a dark hole where the eye is, and a closed lid would show it: fill it with skin.
    g = 1 - smoothstep(np.hypot((np.abs(U - .5) - .070) / .036, (V - .721) / .0165), .75, 1.05); color = color + (tone * .62 * pores[..., None] - color) * (g * ~small)[..., None]
if "beard" in C:
    # Grey roots and shadow under the beard that head_parts.py grows.
    a = np.abs(U - .5); g = smoothstep(V, .455, .475 + .55 * np.clip(a - .05, 0, 1)) * (1 - smoothstep(V, .552, .572)) * (a < .2); g = np.maximum(g, np.exp(-((a - .186) / .016) ** 4) * smoothstep(V, .55, .57) * (1 - smoothstep(V, .72, .75))); g = np.maximum(g, np.exp(-(((V - .630) / .014) ** 4 + (a / .062) ** 6))); color = color + (hex_rgb(C["beard"]) * (.55 + .5 * stubble)[..., None] - color) * (blur(g, int(10 * px)) * .62)[..., None]
flat = np.array((.5, .5, 1.)); normal = flat + (b_normal - flat) * np.maximum(ear, small)[..., None]; normal = normal + (f_normal - normal) * (w * ~small)[..., None]; normal[..., :2] += ((np.stack(np.gradient(stubble)[::-1], -1)) * -.35 * buzz[..., None])
wet = smoothstep(-np.hypot(U - EYE_UV[0], V - EYE_UV[1]), -.075, -.06); lips = np.exp(-(((U - .5) / .042) ** 2 + ((V - .595) / .014) ** 2)); oil = np.exp(-(((U - .5) / .05) ** 2 + ((V - .70) / .09) ** 2)); rough = .60 - .10 * oil - .14 * lips + .06 * (noise(300, 8, SIZE) - .5); rough = rough + (.78 - rough) * buzz; rough = np.where(small, .55, rough) + (.12 - np.where(small, .55, rough)) * wet
def save(a, n, srgb=False):
    im = bpy.data.images.new(n, a.shape[1], a.shape[0]); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones(a.shape[:2] + (1,))], -1).astype(np.float32).ravel()); im.filepath_raw = f"{TMP}/{n}.jpg"; im.file_format = "JPEG"; im.save(quality=92); x = bpy.data.images.load(im.filepath_raw); x.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; return x
I = save(color, "head_color", True), save(normal, "head_normal"), save(np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1), "head_orm")
def material(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; return m, N, N.nodes["Principled BSDF"]
skin, N, b = material("skin"); T = [N.nodes.new("ShaderNodeTexImage") for _ in I]; nm = N.nodes.new("ShaderNodeNormalMap"); sep = N.nodes.new("ShaderNodeSeparateColor")
for t, i in zip(T, I): t.image = i
for a, c in ((T[0].outputs[0], b.inputs["Base Color"]), (T[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs["Normal"]), (T[2].outputs[0], sep.inputs[0]), (sep.outputs[1], b.inputs["Roughness"]), (sep.outputs[2], b.inputs["Metallic"])): N.links.new(a, c)
mats = [skin]
if base.slot["opacity"] >= 0:
    lash, N, b = material("lashes"); a = base.image("opacity_color", 1024); a[..., :3] = hex_rgb("#0d0a09"); im = bpy.data.images.new("lashes", 1024, 1024, alpha=True); im.pixels.foreach_set(a.ravel()); im.filepath_raw = f"{TMP}/lashes.png"; im.file_format = "PNG"; im.save(); t = N.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(im.filepath_raw); N.links.new(t.outputs[0], b.inputs["Base Color"]); N.links.new(t.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .7; mats.append(lash)

# ---------- Skeleton, expressions, export ----------
origin = Vector(base.head); arm = bpy.data.armatures.new("Armature"); rig = bpy.data.objects.new("Armature", arm); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
n_ = arm.edit_bones.new("neck_01"); n_.head, n_.tail = Vector(base.neck) - origin, (0, 0, 0); h_ = arm.edit_bones.new("head"); h_.head, h_.tail = (0, 0, 0), (0, 0, .2); h_.parent = n_; bpy.ops.object.mode_set(mode="OBJECT")
def finish(m, n, shapes, w):
    m.name = n; idx = np.array([0 if p.material_index == hs else 1 for p in m.polygons], np.int32); m.materials.clear(); [m.materials.append(x) for x in mats]; m.polygons.foreach_set("material_index", idx); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); c = co(m) - np.array(origin); m.vertices.foreach_set("co", c.astype(np.float32).ravel())
    x = bpy.data.objects.new(n, m); bpy.context.scene.collection.objects.link(x); x.shape_key_add(name="Basis")
    for e, d in shapes.items(): k = x.shape_key_add(name=e, from_mix=False); k.value = 0; k.data.foreach_set("co", (c + d).astype(np.float32).ravel())
    a, g = x.vertex_groups.new(name="neck_01"), x.vertex_groups.new(name="head")
    for i, v in enumerate(np.clip(w, 0, 1)): a.add([i], float(v), "REPLACE"); g.add([i], 1 - float(v), "REPLACE")
    x.modifiers.new("Armature", "ARMATURE").object = rig; x.parent = rig; return x
hd = finish(final, name, keys2, np.array([d.value for d in final.attributes["neck"].data])); bpy.data.objects.remove(o)
for h in heads.values(): h.discard()
def export(ob, f):
    bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); ob.select_set(True)
    for a in [a.name for a in ob.data.attributes if a.name in ("neck",)]: ob.data.attributes.remove(ob.data.attributes[a])
    bpy.ops.export_scene.gltf(filepath=f, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_morph=True, export_morph_normal=True, export_image_format="AUTO")
def count(ob): return sum(len(p.vertices) - 2 for p in ob.data.polygons)
export(hd, f"{OUT}/{name}.glb"); info = dict(name=name, title=C["title"], category="heads", fits="male hairstyles" if G == "m" else "female hairstyles", based_on="blend of Microsoft Rocketbox faces (MIT), reshaped; not a real person", triangles=count(hd), expressions=list(RECIPES), bones=["neck_01", "head"], origin="head bone, at the base of the skull")
cam = K.studio(.62, (900, 900)); cam.data.lens = 85; rig.location.z = .16; rig.hide_render = True
for i, a in enumerate(() if os.environ.get("NOPHOTO") else (28, 0, 90)): K.photo(cam, f"{OUT}/preview{'' if not i else '_%d' % i}.png", (a, 3), (0, -.02, .20), 1.25)
hd.data.shape_keys.key_blocks["smile"].value = 1; os.environ.get("NOPHOTO") or K.photo(cam, f"{OUT}/preview_3.png", (12, 3), (0, -.02, .20), 1.25); hd.data.shape_keys.key_blocks["smile"].value = 0; rig.location.z = 0
if not K.FAST: l1 = finish(low, name + "_lod1", {e: keys[e] for e in ("smile", "blink", "v_a", "v_o")}, neck); export(l1, f"{OUT}/{name}_lod1.glb"); info["triangles_lod1"] = count(l1)
json.dump(info, open(f"{OUT}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], round(time.time() - t0, 1), "s")
