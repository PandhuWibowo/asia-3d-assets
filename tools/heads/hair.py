"""Hairstyles made of hair cards: strands grow from the scalp, follow the comb direction and gravity, slide over the head, and are cut to shape.
blender -b --factory-startup -P hair.py -- NAME ASSETS_FOLDER      (build the heads first)"""
import sys, os, json, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../lib"]
from head_base import *; from mathutils.bvhtree import BVHTree; import exporter as K
name, ASSETS = sys.argv[sys.argv.index("--") + 1:][:2]; t0 = time.time(); rng = np.random.default_rng(sum(map(ord, name)))
ORIGIN = {"m": np.array((0, .0858, -.0989)), "f": np.array((0, .0858, -.0898))}; CROWN = np.array((.008, .145, .10))
# comb: how strands leave the scalp. part: x of the parting. top: degrees above the hairline where the long hair starts. cut: (azimuth, height) of the scissors line.
STYLES = {
    "hair_curtain": dict(title="Centre-part curtain hair", group="m", comb="part", part=.0, top=[(0, 0), (60, 8), (75, 34), (180, 44)], cut=[(0, .016), (40, .008), (75, -.004), (110, .0), (180, -.012)], cards=560, length=.19, lift=.62, volume=.017, gravity=.34, width=.0115, clump=.5),
    "hair_textured_fringe": dict(title="Textured fringe with tapered sides", group="m", comb="crown", top=[(0, 0), (55, 6), (75, 30), (120, 32), (180, 40)], cut=[(0, .030), (40, .026), (75, .012), (110, .012), (180, -.012)], cards=620, length=.15, lift=.34, volume=.019, gravity=.26, width=.0095, clump=1.0, messy=.30, jitter=.010),
    "hair_side_swept": dict(title="Side-swept undercut", group="m", comb="swept", part=-.036, top=[(0, 0), (50, 4), (75, 36), (180, 46)], cut=[(0, .040), (50, .022), (90, .010), (180, .0)], cards=560, length=.12, lift=.66, volume=.024, gravity=.13, width=.0105, clump=.6, messy=.10),
    "hair_brush_up": dict(title="Short brush-up with a fade", group="m", comb="up", top=[(0, -1), (50, 4), (75, 24), (180, 34)], cut=None, cards=1000, length=.024, lift=.72, volume=.002, gravity=.0, width=.0070, clump=1.0, messy=.35, jitter=.0),
    "hair_curly_fringe": dict(title="Curly fringe", group="m", comb="crown", top=[(0, 0), (55, 4), (75, 26), (120, 28), (180, 32)], cut=[(0, .022), (40, .018), (75, .006), (110, .006), (180, -.02)], cards=640, length=.15, lift=.42, volume=.028, gravity=.22, width=.0090, clump=.8, messy=.35, jitter=.014, curl=(.0065, 62)),
    "hair_bowl": dict(title="Bowl cut", group="m", comb="crown", top=[(0, 0), (60, 2), (75, 22), (120, 22), (180, 24)], cut=[(0, .031), (45, .030), (80, .020), (110, .010), (180, -.012)], cards=640, length=.18, lift=.22, volume=.015, gravity=.40, width=.0115, clump=.35, jitter=.003),
    "hair_long_straight": dict(title="Long straight, centre part", group="f", comb="part", part=.0, top=[(0, 0), (180, 0)], cut=[(0, -.30), (180, -.33)], cards=760, length=.52, lift=.36, volume=.014, gravity=.50, width=.0130, clump=.4, jitter=.03, ears=.012),
    "hair_long_bangs": dict(title="Long straight with bangs", group="f", comb="part", part=.0, top=[(0, 0), (180, 0)], cut=[(0, -.28), (180, -.31)], cards=720, length=.50, lift=.34, volume=.014, gravity=.50, width=.0130, clump=.4, jitter=.03, bangs=(38, .031)),
    "hair_bob": dict(title="Chin-length bob, side part", group="f", comb="part", part=-.026, top=[(0, 0), (180, 0)], cut=[(0, -.092), (90, -.092), (180, -.080)], cards=760, length=.30, lift=.40, volume=.020, gravity=.46, width=.0125, clump=.4, jitter=.004, tuck=.35),
    "hair_ponytail": dict(title="Ponytail", group="f", comb="tie", tie=(0, .178, .028), top=[(0, 0), (180, 0)], cut=None, cards=620, length=.30, lift=.10, volume=.005, gravity=.0, width=.0120, clump=.3, tail=(230, .30)),
    "hair_wavy_long": dict(title="Long loose waves, side part", group="f", comb="part", part=-.022, top=[(0, 0), (180, 0)], cut=[(0, -.24), (180, -.28)], cards=760, length=.50, lift=.44, volume=.022, gravity=.42, width=.0125, clump=.7, messy=.10, jitter=.035, curl=(.0085, 26)),
}
C = STYLES[name]; G = C["group"]; OUT = f"{ASSETS}/hair/{name}"; os.makedirs(OUT, exist_ok=True); TMP = os.path.join(bpy.app.tempdir, name); os.makedirs(TMP, exist_ok=True); M = 17 if C["length"] > .25 else 11; ALONG = np.linspace(0, 1, M) ** (1.5 if M > 11 else 1); MODEL = "head_man_02" if G == "m" else "head_woman_02"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/heads/{MODEL}/{MODEL}.glb"); head = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(MODEL)); rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
hm = head.data; HV = np.array([tuple(v.co) for v in hm.vertices]) + ORIGIN[G]; HF = [tuple(p.vertices) for p in hm.polygons if "lash" not in hm.materials[p.material_index].name]; tree = BVHTree.FromPolygons([tuple(v) for v in HV], HF)
def nearest(p):
    a, b = np.empty_like(p), np.empty_like(p)
    for i, q in enumerate(p): l, n, _, _ = tree.find_nearest(Vector(q)); a[i], b[i] = l, n
    return a, b
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def curve(table, a): k = np.array(table, float); return np.interp(a, k[:, 0], k[:, 1])

# ---------- Roots ----------
T = np.array([(f[0], f[i], f[i + 1]) for f in HF for i in range(1, len(f) - 1)]); A, B_, C_ = (HV[T[:, i]] for i in range(3)); area = np.linalg.norm(np.cross(B_ - A, C_ - A), axis=1); mid = (A + B_ + C_) / 3; ok = (hairline(mid, G) > -4) & (mid[:, 2] > -.10) & (mid[:, 1] > -.06); area = area * ok
def roots(n):
    """Evenly spread points on the scalp part that carries long hair."""
    t = rng.choice(len(T), n * 14, p=area / area.sum()); u, v = rng.random((2, n * 14)); f = u + v > 1; u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v); p = A[t] + (B_ - A)[t] * u[:, None] + (C_ - A)[t] * v[:, None]; a, _ = polar(p, G); p = p[hairline(p, G) > curve(C["top"], a)]
    keep = [0]; d = np.linalg.norm(p - p[0], axis=1)
    for _ in range(min(n, len(p)) - 1): i = int(d.argmax()); keep.append(i); d = np.minimum(d, np.linalg.norm(p - p[i], axis=1))
    return p[keep]
def grow(p, comb, length, cut, steps=36, lift=None):
    """Grow strands from the roots; returns (strands, points, 3)."""
    n = len(p); _, nn = nearest(p); a0, _ = polar(p, G); lift = C["lift"] if lift is None else lift; layer = rng.random(n); messy = C.get("messy", .04)
    centres = p[rng.choice(n, max(n // 9, 1), replace=False)]; group = np.linalg.norm(p[:, None] - centres[None], axis=-1).argmin(1); wild = unit(rng.normal(size=(len(centres), 3)))[group] * C["clump"] * .22 + rng.normal(size=(n, 3)) * messy * .5
    if comb == "part": s = np.where(p[:, 0] >= C["part"], 1., -1.); back = smoothstep(p[:, 1], .09, .155); flow = np.stack([s * (1 - .88 * back), .10 + .5 * back, -.2 - .8 * back], -1)
    elif comb == "crown": flow = p - CROWN; flow[:, 2] *= .3
    elif comb == "swept": s = np.where(p[:, 0] >= C["part"], 1., -.6); flow = np.stack([s, np.full(n, .55), np.full(n, .1)], -1)
    elif comb == "up": flow = np.stack([p[:, 0] * 3, np.full(n, -.55), np.full(n, .35)], -1)
    elif comb == "front": flow = np.stack([p[:, 0] * 4, np.full(n, -1.), np.full(n, -.3)], -1)
    else: flow = np.array(C["tie"]) - p
    flow = unit(flow); flow = unit(flow - (flow * nn).sum(-1, keepdims=True) * nn); top = smoothstep(hairline(p, G), 4, 50) if comb != "up" else np.ones(n); d = unit(flow * (1 - lift * top)[:, None] + nn * (lift * top)[:, None] + wild); L = length * (1 + .10 * rng.normal(size=n)); h = L / steps; path = [p + nn * .0015]; gap = .0015 + C["volume"] * (.15 + .85 * layer) * (.35 + .65 * top)
    for k in range(steps):
        q = path[-1]
        if comb == "tie": f = np.array(C["tie"]) - q; r = np.linalg.norm(f, axis=1); d = unit(d * .5 + unit(f) * .6); h_ = np.minimum(h, r)
        else: d = unit(d + np.array((0, 0, -1.)) * C["gravity"] * (.25 + 1.2 * k / steps) + wild * .10); h_ = h
        q = q + d * h_[:, None]; l, m = nearest(q); far = ((q - l) * m).sum(-1); near = np.linalg.norm(q - l, axis=1) < .07; need = .0022 + gap * min(1, (k + 1) / 4); push = np.where(near & (q[:, 2] > -.12) & (far < need), need - far, 0); q = q + m * push[:, None]; hug = np.clip(far - gap * 1.25, 0, .02) * near * smoothstep(q[:, 2], -.085, -.045) * .55 * (comb != "up"); q = q - m * hug[:, None]; d = unit(q - path[-1]); path.append(q)
    S = np.stack(path, 1)
    for _ in range(10): S[:, 1:-1] += .5 * ((S[:, :-2] + S[:, 2:]) / 2 - S[:, 1:-1])
    if cut is not None:
        # Scissors: every strand stops where it crosses the cutting line.
        a, _ = polar(S, G); line = curve(cut, a) + (rng.normal(size=n) * C.get("jitter", .006))[:, None]; below = (S[..., 2] < line) & (np.arange(steps + 1) > 2); end = np.where(below.any(1), below.argmax(1), steps).astype(float)
    else: end = np.full(n, float(steps)); end = end if comb != "tie" else np.full(n, float(steps))
    out = np.empty((n, M, 3)); i = np.arange(steps + 1)
    for j in range(n): t = ALONG * end[j]; out[j] = np.stack([np.interp(t, i, S[j, :, c]) for c in range(3)], -1)
    return out
p = roots(C["cards"]); groups = []; edge_ = hairline(p, G)
if C["comb"] in ("part", "tie"):
    # Extra fine strands along the hairline hide the scalp edge.
    q = p[edge_ < 14]; q = np.concatenate([q + rng.normal(size=q.shape) * .0025 for _ in range(2)]); q = nearest(q)[0]; q = q[hairline(q, G) > curve(C["top"], polar(q, G)[0]) - 1]; groups.append((grow(q, C["comb"], C["length"], C["cut"], lift=0), .7))
if "bangs" in C:
    a, _ = polar(p, G); f = (a < C["bangs"][0]) & (p[:, 1] < .045); groups.append((grow(p[~f], "part", C["length"], C["cut"]), 1.0)); q = p[f]; q = np.concatenate([q, q + rng.normal(size=q.shape) * .002]); groups.append((grow(q, "front", .13, [(0, C["bangs"][1]), (60, C["bangs"][1] - .012), (180, -.1)], lift=.08), .85))
else: groups.append((grow(p, C["comb"], C["length"], C["cut"]), 1.0))
if "tail" in C:
    n, L = C["tail"]; tie = np.array(C["tie"]); r = .010 * np.sqrt(rng.random(n)); a = rng.random(n) * 2 * np.pi; t = ALONG; s = np.stack([r * np.cos(a), r * np.sin(a)], -1); spread = 1 + 1.6 * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** .8; ln = L * (1 + .08 * rng.normal(size=n))
    X = s[:, 0, None] * spread; Y = tie[1] - .004 + ln[:, None] * (.09 * np.sin(np.clip(t * 2.2, 0, np.pi / 2)))[None] + s[:, 1, None] * spread * .8 - .02 * t ** 2; Z = tie[2] + .004 * np.sin(np.clip(t * 6, 0, np.pi)) - ln[:, None] * (np.clip(t - .04, 0, 1) ** 1.25)[None] + s[:, 1, None] * .5; groups.append((np.stack([X, Y, Z], -1), 1.0))

# ---------- Cards ----------
V, F, UVS, NRM = [], [], [], []; COLS = 8
for S, k in groups:
    n, m, _ = S.shape; t = ALONG; tan = unit(np.gradient(S, axis=1)); l, nn = nearest(S.reshape(-1, 3)); nn = nn.reshape(S.shape); out = unit(S - SKULL[G][0] * np.array((1, 1, 0)) - np.stack([np.zeros((n, m)), np.zeros((n, m)), np.minimum(S[..., 2], .035)], -1)); close = np.exp(-(np.linalg.norm(S - l.reshape(S.shape), axis=-1) / .03) ** 2)[..., None]; out = unit(nn * close + out * (1 - close))
    if "curl" in C:
        amp, freq = C["curl"]; side = unit(np.cross(tan, out)); arc = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(S, axis=1), axis=-1), 1)], 1); ph = arc * freq * 2 + rng.random((n, 1)) * 2 * np.pi; w = amp * smoothstep(t, .12, .6)[None] * (.7 + .6 * rng.random((n, 1)))
        S = S + side * (w * np.sin(ph))[..., None] + out * (w * (.8 + .8 * np.cos(ph)))[..., None]; tan = unit(np.gradient(S, axis=1))
    side = unit(np.cross(tan, out)); roll = rng.normal(size=(n, 1, 1)) * .22; side = unit(side + out * roll); wd = C["width"] * k * (.75 + .5 * rng.random((n, 1))) * np.interp(t, (0, .15, .75, 1), (.75, 1, 1, .72))[None]; col = rng.integers(0, COLS, n)
    if "tuck" in C: S = S - out * (C["tuck"] * .03 * smoothstep(t, .7, 1.))[None, :, None]
    for i in range(n):
        b = len(V)
        for j in range(m):
            for e, sg in enumerate((-1, 1)): V.append(S[i, j] + side[i, j] * wd[i, j] / 2 * sg); UVS.append(((col[i] + .03 + .94 * e) / COLS, 1 - t[j])); NRM.append(unit(out[i, j] + side[i, j] * sg * .55))
        F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(m - 1)]
V = np.array(V) - ORIGIN[G]; mesh = bpy.data.meshes.new(name); mesh.from_pydata([tuple(v) for v in V], [], F); uvl = mesh.uv_layers.new(name="UVMap"); idx = np.array([l.vertex_index for l in mesh.loops]); uvl.data.foreach_set("uv", np.array(UVS)[idx].astype(np.float32).ravel()); mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
flip = np.array([np.dot(p_.normal, np.mean([NRM[v] for v in p_.vertices], 0)) < 0 for p_ in mesh.polygons]); mesh.normals_split_custom_set_from_vertices([tuple(q) for q in NRM]); ob = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(ob)

# ---------- Strand texture ----------
R = 1024; W = R // COLS; hh = np.zeros((R, R)); al = np.zeros((R, R)); tt = np.linspace(1, 0, R); wave = 1.0 if "curl" in C else .45
for c in range(COLS):
    r = np.random.default_rng(100 + c); n = 74 - 4 * c; x0 = r.random(n); clump = np.round(x0 * 5) / 5 + r.normal(size=n) * .035; ends = np.where(r.random(n) < .30, 1.0, .55 + .45 * r.random(n)); X = np.arange(W) + .5
    for i in range(n):
        x = (x0[i] + (clump[i] - x0[i]) * tt ** 1.5 * .7 + .018 * wave * np.sin(tt * (5 + 5 * r.random()) + r.random() * 6)) * (W - 8) + 4; w = (1.05 + .8 * r.random()) * np.interp(tt, (0, .55, 1), (1.25, 1., .45)); d = np.abs(X[None] - x[:, None]) / w[:, None]; m = np.clip(1.5 - d, 0, 1) * (tt < ends[i])[:, None]; z = r.random(); s = slice(c * W, c * W + W); over = m > al[:, s] * .5
        hh[:, s] = np.where(over & (m > .25), (.35 + .65 * z) * (1 - .35 * d ** 2), hh[:, s]); al[:, s] = np.maximum(al[:, s], m)
tone = np.clip(.55 + .5 * hh, 0, 1) * np.interp(tt, (0, .12, 1), (.62, 1, 1))[:, None]; tone = np.where(al > .05, tone, .6); gx = np.gradient(blur(hh, 1), axis=1) * 2.2; nz = np.stack([-gx, np.zeros_like(gx), np.ones_like(gx)], -1); nz = unit(nz) * .5 + .5
def save(rgb, a, n):
    im = bpy.data.images.new(n, R, R, alpha=a is not None); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.concatenate([np.clip(rgb, 0, 1), (a if a is not None else np.ones((R, R)))[..., None]], -1).astype(np.float32).ravel()); e = "png" if a is not None else "jpg"; im.filepath_raw = f"{TMP}/{n}.{e}"; im.file_format = "PNG" if e == "png" else "JPEG"; im.save(quality=90); return bpy.data.images.load(im.filepath_raw)
I = save(tone[..., None].repeat(3, 2), np.clip(al * 1.25, 0, 1), "hair_strands"), save(nz, None, "hair_normal"); I[1].colorspace_settings.name = "Non-Color"
mt = bpy.data.materials.new("hair"); mt.use_nodes = True; N = mt.node_tree; b = N.nodes["Principled BSDF"]; t1, t2, mx, nm, ro = (N.nodes.new(x) for x in ("ShaderNodeTexImage", "ShaderNodeTexImage", "ShaderNodeMix", "ShaderNodeNormalMap", "ShaderNodeMath")); t1.image, t2.image = I; mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*(hex_rgb("#2b221d") ** 2.2), 1)
ro.operation = "GREATER_THAN"; ro.inputs[1].default_value = .42; [N.links.new(*q) for q in ((t1.outputs[0], mx.inputs[6]), (mx.outputs[2], b.inputs["Base Color"]), (t1.outputs[1], ro.inputs[0]), (ro.outputs[0], b.inputs["Alpha"]), (t2.outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs["Normal"]))]; b.inputs["Roughness"].default_value = .42; mesh.materials.append(mt)
if "tail" in C:
    bm = bmesh.new(); q = np.array(C["tie"]) - ORIGIN[G] + np.array((0, .001, -.001)); M_ = 20; ring = [[bm.verts.new((q[0] + (.0135 + .0045 * math.cos(v)) * math.cos(u), q[1] + .0045 * math.sin(v), q[2] + (.0135 + .0045 * math.cos(v)) * math.sin(u))) for v in np.linspace(0, 2 * np.pi, 8, endpoint=False)] for u in np.linspace(0, 2 * np.pi, M_, endpoint=False)]
    for i in range(M_):
        for j in range(8): bm.faces.new((ring[i][j], ring[i][(j + 1) % 8], ring[(i + 1) % M_][(j + 1) % 8], ring[(i + 1) % M_][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m2 = bpy.data.meshes.new("hair_tie"); bm.to_mesh(m2); bm.free(); m2.polygons.foreach_set("use_smooth", [True] * len(m2.polygons)); mm = bpy.data.materials.new("hair_tie"); mm.use_nodes = True; mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.02, .02, .025, 1); m2.materials.append(mm); tie_ob = bpy.data.objects.new("hair_tie", m2); bpy.context.scene.collection.objects.link(tie_ob); obs = [ob, tie_ob]
else: obs = [ob]

# ---------- Export ----------
def export(f):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.ops.export_scene.gltf(filepath=f, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO")
def count(): return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
export(f"{OUT}/{name}.glb"); info = dict(name=name, title=C["title"], category="hair", fits="head_man_*" if G == "m" else "head_woman_*", triangles=count(), hair_cards=sum(len(s) for s, _ in groups), origin="head bone, same as the heads: attach at zero offset", recolor="base color factor of the 'hair' material")
long_ = C["cut"] is not None and C["cut"][0][1] < -.2 or "tail" in C; cam = K.studio(.62, (900, 900)); cam.data.lens = 85; rig.hide_render = True; lift_ = .34 if long_ else .16
for o in [rig] + obs: o.location.z += lift_
target, far = ((0, .0, lift_ - .05), 1.75) if long_ else ((0, .0, lift_ + .05), 1.25)
for i, a in enumerate((32, 0, 90, 180)): K.photo(cam, f"{OUT}/preview{'' if not i else '_%d' % i}.png", (a, 4), target, far)
for o in obs: o.location.z -= lift_
if not K.FAST:
    # Lighter version: every second card, slightly wider.
    bm = bmesh.new(); bm.from_mesh(mesh); bm.verts.ensure_lookup_table(); drop = [v for v in bm.verts if (v.index // (2 * M)) % 2]; bmesh.ops.delete(bm, geom=drop, context="VERTS"); bm.verts.ensure_lookup_table()
    for i in range(0, len(bm.verts), 2): a, b2 = bm.verts[i].co.copy(), bm.verts[i + 1].co.copy(); c = (a + b2) / 2; bm.verts[i].co, bm.verts[i + 1].co = c + (a - c) * 1.5, c + (b2 - c) * 1.5
    bm.to_mesh(mesh); bm.free(); export(f"{OUT}/{name}_lod1.glb"); info["triangles_lod1"] = count()
json.dump(info, open(f"{OUT}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], round(time.time() - t0, 1), "s")
