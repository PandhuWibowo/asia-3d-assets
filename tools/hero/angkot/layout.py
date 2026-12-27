"""Step 2: the shape. Takes hidden triangles out, unwraps the four texture sets, and saves hero.blend.
blender -b --factory-startup -P layout.py -- work"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maps import *
from soup import *
OUT = sys.argv[sys.argv.index("--") + 1]; SETS = ("outer", "inner", "wheel", "glass"); t0 = time.time(); say = lambda *a: print(f"HERO {time.time() - t0:7.1f}s", *a, flush=True)
GLASS = ("bus_glass", "lamp_glass", "lens_amber", "lens_red"); INNER = ("bus_inner", "arch_dark")
WEIGHT = dict(bus_livery=1.0, bus_black=.8, bus_roof=.45, bus_plate=1.8, bus_sign=1.4, lamp_reflector=.5, rubber_seal=.6, paint_green=.6, aluminium=.65, plastic_black=.6, bulb_frost=.6, mirror_glass=.6, steel_rusty=.6, bus_inner=.6, arch_dark=.5, tyre=1.0, bus_rim=1.15, lens_amber=1.6, lens_red=1.6, lamp_glass=1.6)
b, extra, info = load_design(); P_, places = parts(b, extra); Q = {n: triangulate(m) for n, m in P_.items()}; say("triangles", {n: len(q["T"]) for n, q in Q.items()})
names = lambda q: np.array(q["names"], object)[q["MI"]]
body = names(Q["bodywork"]); solid = keep(Q["bodywork"], ~np.isin(body, GLASS)); V, T = [solid["V"], Q["cabin"]["V"]], [solid["T"], Q["cabin"]["T"] + len(solid["V"])]; n = sum(map(len, V))
for k, p in places.items(): v = Q["wheel"]["V"] * ((1, 1, 1) if "left" in k else (-1, -1, 1)) + p; V.append(v); T.append(Q["wheel"]["T"] + n); n += len(v)
block = np.concatenate(V), np.concatenate(T); S = {}
S["outer"] = keep(Q["bodywork"], ~np.isin(body, GLASS + INNER)); S["inner"] = keep(Q["bodywork"], np.isin(body, INNER)); S["cabin"] = Q["cabin"]; S["glass"] = keep(Q["bodywork"], np.isin(body, GLASS)); w = Q["wheel"]; S["wheel"] = dict(w, V=w["V"] + places["wheel_left_front"])
for k in ("outer", "inner", "cabin", "wheel", "glass"):
    h = hidden(S[k], block, .06 if k != "glass" else .004); before = len(h); S[k] = keep(S[k], ~h); say(k, before, "->", len(S[k]["T"]))
def chart(q):
    """Metres along the skin and up its slope, cut at the four corners."""
    s, z = q["UV"][..., 0] * b.S, q["UV"][..., 1] * b.height; c = b.width / 2 - b.corner + math.pi / 4 * b.corner; m = s.mean(1); seg = np.searchsorted([c, b.mid - c, b.mid + c, b.S - c], m); s = np.where((seg == 4)[:, None], s - b.S, s); H = b.height - .30; up = np.where(z > H, H + .42 * np.arcsin(np.clip((z - H) / .30, 0, 1)), z); return np.stack([s + (seg % 4)[:, None] * 40, up], -1) * b.scale
obs = {}
for k, q in S.items():
    o = obs[k] = build(k, q); me = o.data; hero = me.uv_layers.new(name="Hero"); me.uv_layers.active = hero; hero.active_render = False; me.uv_layers["UVMap"].active_render = True; nm = names(q); skin = np.isin(nm, ("bus_livery", "bus_glass")); own = np.where(skin[:, None, None], chart(q), q["UV"] * b.scale); hero.data.foreach_set("uv", own.astype(np.float32).ravel()); skin = skin | q["C"]; me.polygons.foreach_set("select", ~skin)
    if (~skin).any():
        bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.context.scene.tool_settings.use_uv_select_sync = True; bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
say("unwrapped")
def uvs(k): a = np.empty(len(obs[k].data.loops) * 2, np.float32); obs[k].data.uv_layers["Hero"].data.foreach_get("uv", a); return a.reshape(-1, 3, 2).astype(float)
def slopes(k):
    """For every triangle the 2x2 matrix from metres on the surface to texture coordinates, its two strengths, and its area."""
    P = S[k]["V"][S[k]["T"]].astype(float); u = uvs(k); e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; L = np.linalg.norm(e1, axis=1); x = e1 / np.maximum(L, 1e-12)[:, None]; c = np.cross(e1, e2); A = np.linalg.norm(c, axis=1); y = np.cross(c / np.maximum(A, 1e-15)[:, None], x); D = np.stack([u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]], -1); flat = np.abs(D[:, 0, 0] * D[:, 1, 1] - D[:, 0, 1] * D[:, 1, 0]); ok = (A > 1e-9) & (flat > 1e-13)
    E = np.zeros((len(P), 2, 2)); E[:, 0, 0] = L; E[:, 0, 1] = (e2 * x).sum(1); E[:, 1, 1] = (e2 * y).sum(1); J = np.zeros_like(E); J[ok] = D[ok] @ np.linalg.inv(E[ok]); s = np.zeros((len(P), 2)); s[ok] = np.linalg.svd(J[ok], compute_uv=False); return J, s, A / 2, ok
def pieces(k):
    """Number of the connected piece of the unwrapping for every triangle."""
    T, u = S[k]["T"], uvs(k); key = np.column_stack([T.reshape(-1, 1), np.round(u.reshape(-1, 2) * 2e5)]).astype(np.int64); corner = np.unique(key, axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); lab = np.arange(corner.max() + 1)
    while True:
        new = lab.copy(); np.minimum.at(new, corner.ravel(), np.repeat(lab[corner].min(1), 3)); new = new[new]
        if (new == lab).all(): return np.unique(lab[corner[:, 0]], return_inverse=True)[1]
        lab = new
def stretch(k): J, s, A, ok = slopes(k); return A[ok & (s[:, 0] > 3 * s[:, 1])].sum() / A.sum()
def square(k):
    """Pipes and trims come with a length and a girth that do not match. Scales both to metres, piece by piece."""
    J, s, A, ok = slopes(k); p = pieces(k); n = p.max() + 1; u = uvs(k); K = np.linalg.inv(J[ok]); w = A[ok]; q = p[ok]; size = np.stack([np.bincount(q, np.linalg.norm(K[:, :, i], axis=1) * w, n) for i in (0, 1)], -1) / np.maximum(np.bincount(q, w, n), 1e-15)[:, None]; r = np.bincount(q, s[ok, 0] / s[ok, 1] * w, n) / np.maximum(np.bincount(q, w, n), 1e-15); bad = (r > 1.6) & (size > 0).all(1); size[~bad] = 1; before = stretch(k); obs[k].data.uv_layers["Hero"].data.foreach_set("uv", (u * size[p][:, None]).astype(np.float32).ravel()); say(k, "pieces", n, "squared", int(bad.sum()), f"stretched over 3:1 {before:.1%} -> {stretch(k):.1%}")
def prepare(keys):
    bpy.ops.object.select_all(action="DESELECT")
    for k in keys: square(k); obs[k].select_set(True)
    bpy.context.view_layer.objects.active = obs[keys[0]]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    for k in keys: obs[k].data.uv_layers["Hero"].data.foreach_set("uv", (uvs(k) * np.array([WEIGHT.get(x, 1) for x in names(S[k])])[:, None, None]).astype(np.float32).ravel())
def place(keys, margin, shape="CONCAVE", rotate=True, method="CARDINAL"):
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=rotate, rotate_method=method, scale=True, margin_method="FRACTION", margin=margin, shape_method=shape); bpy.ops.object.mode_set(mode="OBJECT")
    for k in keys:
        u = uvs(k); J, s, A, ok = slopes(k); nm = names(S[k]); say(k, f"stretched over 3:1 {stretch(k):.1%}, uv {u.min():.3f}..{u.max():.3f}, texels a cm at 1K:", {x: round(float(np.average(np.sqrt(s[nm == x, 0] * s[nm == x, 1]), weights=A[nm == x]) * 10.24), 2) for x in S[k]["names"] if (nm == x).any()})
def pack(keys, *how):
    """Blender corrects for the shape of the picture in the active material, and that stretches every piece it rotates. So the materials are away meanwhile."""
    kept = {k: list(obs[k].data.materials) for k in keys}
    for k, m in kept.items():
        for i in range(len(m)): obs[k].data.materials[i] = None
    prepare(keys); place(keys, *how)
    for k, m in kept.items():
        for i, x in enumerate(m): obs[k].data.materials[i] = x
JOBS = dict(outer=(["outer"], .0011, "CONCAVE"), inner=(["inner", "cabin"], .0015, "AABB"), wheel=(["wheel"], .0015, "AABB"), glass=(["glass"], .0015, "AABB")); [pack(*JOBS[k]) for k in SETS]
json.dump(dict(places={k: list(v) for k, v in places.items()}, info=info, scale=b.scale, S=b.S, height=b.height, R=b.R * b.scale), open(f"{OUT}/hero.json", "w")); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name not in obs]
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/hero.blend"); say("shape and layout done")
