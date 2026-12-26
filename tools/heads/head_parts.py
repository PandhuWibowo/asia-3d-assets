"""Takes a head apart: cuts the skin into nose, lips, ears, and so on, and adds eyeballs, brows, lashes, hair, a moustache, and a beard.
Writes the whole head to heads/NAME and, to heads/NAME_parts, every part as its own file and one file with all parts and the clip "take_apart".
blender -b --factory-startup -P head_parts.py -- NAME ASSETS_FOLDER      (run head.py for the same name first; this replaces its file)"""
import sys, os, json, struct, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../lib"]
from head_base import *; from mathutils.bvhtree import BVHTree; from mathutils import geometry; import exporter as K
name, ASSETS = sys.argv[sys.argv.index("--") + 1:][:2]; t0 = time.time(); OUT = f"{ASSETS}/heads/{name}"; APART = OUT + "_parts"; TMP = os.path.join(bpy.app.tempdir, name); os.makedirs(TMP, exist_ok=True); rng = np.random.default_rng(5)
ORIGIN = np.array((0, .0858, -.0989))  # the head bone, seen from the point between the eyes
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
SCALE = .6 if K.FAST else 1

# ---------- Outlines in UV space: distance from the middle of the face, height ----------
CUTS = {  # in cutting order: what an earlier outline takes is gone for the later ones
    "ear": [(.196, .600), (.200, .645), (.198, .700), (.212, .735), (.262, .742), (.315, .715), (.318, .650), (.290, .595), (.235, .578)],
    "nose": [(0, .745), (.013, .742), (.0165, .722), (.024, .698), (.043, .686), (.053, .668), (.047, .650), (.026, .643), (0, .640)],
    "mouth": [(0, .660), (.040, .655), (.058, .638), (.074, .612), (.076, .594), (.060, .576), (.030, .568), (0, .566)],
    "eyelid": [(.010, .720), (.012, .742), (.030, .757), (.070, .768), (.108, .760), (.128, .738), (.124, .712), (.100, .697), (.066, .690), (.034, .698)],
}
def smooth_outline(p, n=8):
    """Catmull-Rom curve through the points and their mirror image, or through a closed ring."""
    p = np.array(p, float); mid = p[0, 0] == 0; p = np.concatenate([p, (p * (-1, 1))[1:-1][::-1]]) if mid else p; a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0); t = np.linspace(0, 1, n, endpoint=False)[:, None, None]
    return (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3)).transpose(1, 0, 2).reshape(-1, 2)
def inside(p, ring):
    """Signed distance to a closed outline: positive inside."""
    a, b = ring, np.roll(ring, -1, 0); d = b - a; q = p[..., None, :] - a; t = np.clip((q * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1); r = np.linalg.norm(q - t[..., None] * d, axis=-1).min(-1)
    y, x = p[..., None, 1], p[..., None, 0]; odd = (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]) + a[:, 0])).sum(-1) % 2; return np.where(odd == 1, r, -r)
FOREHEAD = np.array([(0, .742), (.03, .752), (.07, .764), (.115, .756), (.15, .742), (.21, .735), (.5, .735)]); JAW = np.array([(0, .570), (.06, .574), (.10, .586), (.15, .604), (.20, .622), (.25, .64), (.5, .64)]); NECK = np.array([(0, .470), (.06, .480), (.11, .503), (.16, .537), (.20, .566), (.25, .584), (.35, .60), (.5, .60)])
def fields(uv, p):
    """One signed field per cut: positive where the vertex belongs to that part."""
    a = np.abs(uv[:, 0] - .5); q = np.stack([a, uv[:, 1]], -1); v = uv[:, 1]; out = {k: inside(q, smooth_outline(c)) for k, c in CUTS.items()}
    out["scalp"] = hairline(p, "m") * .002; out["forehead"] = v - np.interp(a, *FOREHEAD.T); out["neck"] = np.interp(a, *NECK.T) - v; out["jaw"] = np.interp(a, *JAW.T) - v; return out

# ---------- Load the head that head.py made ----------
def load(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]; o = next(o for o in new if o.type == "MESH" and o.name.startswith(name)); rig = next(o for o in new if o.type == "ARMATURE")
    for x in new:
        if x not in (o, rig): bpy.data.objects.remove(x)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); uvl = bm.loops.layers.uv.active; centre = lambda f: sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    kind = {}
    for f in bm.faces: u, v = centre(f); kind[f] = "eye" if math.hypot(u - EYE_UV[0], v - EYE_UV[1]) < .086 and abs(f.calc_center_median().z + ORIGIN[2]) < .02 else "teeth" if u < .24 and v < .42 and f.calc_center_median().y + ORIGIN[1] < .05 else "skin"
    return o, rig, bm, uvl, kind
bpy.ops.wm.read_factory_settings(use_empty=True); src, rig, bm, uvl, kind = load(f"{OUT}/{name}.glb"); shapes = [k.name for k in src.data.shape_keys.key_blocks[1:]]; sl = {s: bm.verts.layers.shape[s] for s in shapes}
co = lambda v: np.array(v.co) + ORIGIN
eyes = {}
for side, sg in (("left", 1), ("right", -1)):
    vs = list({v for f, k in kind.items() if k == "eye" for v in f.verts if v.co.x * sg > 0}); q = np.array([co(v) for v in vs]); A = np.c_[2 * q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; c = s[:3]; r = math.sqrt(s[3] + c @ c); turn = {}
    for e in shapes:
        d = np.array([tuple(v[sl[e]] - v.co) for v in vs])
        if np.abs(d).max() > 1e-5: U, _, W = np.linalg.svd(((q - c)).T @ (q + d - c)); turn[e] = W.T @ np.diag((1, 1, np.sign(np.linalg.det(W.T @ U.T)))) @ U.T
    eyes[side] = c, r, turn; print("CHECK eye", side, np.round(c * 1000, 1), "radius mm", round(r * 1000, 2), "turns with", list(turn))

# ---------- Materials ----------
def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def picture(a, n, srgb=False, png=False):
    im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=png); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; a = a if a.shape[-1] == 4 else np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1); im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); im.filepath_raw = f"{TMP}/{n}.{'png' if png else 'jpg'}"; im.file_format = "PNG" if png else "JPEG"; im.save(quality=90)
    x = bpy.data.images.load(im.filepath_raw); x.alpha_mode = "CHANNEL_PACKED"; x.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; bpy.data.images.remove(im); return x
def material(n, color=None, normal=None, orm=None, tint=None, rough=.6, cut=False, shine=.5):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = shine
    def tex(im): t = N.nodes.new("ShaderNodeTexImage"); t.image = im; return t
    if color:
        t = tex(color); N.links.new(t.outputs[0], b.inputs["Base Color"])
        if cut: g = N.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .4; N.links.new(t.outputs[1], g.inputs[0]); N.links.new(g.outputs[0], b.inputs["Alpha"])
    if tint is not None: b.inputs["Base Color"].default_value = (*(np.array(tint) ** 2.2), 1)
    if normal: nm = N.nodes.new("ShaderNodeNormalMap"); N.links.new(tex(normal).outputs[0], nm.inputs[1]); N.links.new(nm.outputs[0], b.inputs["Normal"])
    if orm: s = N.nodes.new("ShaderNodeSeparateColor"); N.links.new(tex(orm).outputs[0], s.inputs[0]); N.links.new(s.outputs[1], b.inputs["Roughness"]); N.links.new(s.outputs[2], b.inputs["Metallic"])
    return m
skin = next(m for m in src.data.materials if m.name.startswith("skin")); pic = {}
for l in skin.node_tree.links:
    n = l.from_node
    if n.type == "TEX_IMAGE": pic[{"BSDF_PRINCIPLED": "color", "NORMAL_MAP": "normal"}.get(l.to_node.type, "orm")] = n.image
    elif n.type == "MIX" and l.to_node.type == "BSDF_PRINCIPLED": pic["color"] = next(k.from_node.image for k in skin.node_tree.links if k.to_node == n and k.from_node.type == "TEX_IMAGE")
maps = {}
for k, im in pic.items(): im.colorspace_settings.name = "Non-Color"; maps[k] = pixels(im)[..., :3]; im.colorspace_settings.name = "sRGB" if k == "color" else "Non-Color"
flesh = material("inside", tint=hex_rgb("#a3503f"), rough=.55)

def eye_picture(n=1024):
    Y, X = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; r = np.hypot(X, Y); a = np.arctan2(Y, X); R = .36; turn = lambda seed, k: noise(k, seed, n)
    veins = np.zeros((n, n)); g = np.random.default_rng(2)
    for _ in range(46):
        th, rr, w = g.random() * 2 * np.pi, .98, .0035 + .003 * g.random(); end = .46 + .3 * g.random()
        while rr > end: x, y = rr * math.cos(th), rr * math.sin(th); i, j = int((y + 1) / 2 * n), int((x + 1) / 2 * n); s = 8; box = np.s_[max(i - s, 0):i + s, max(j - s, 0):j + s]; veins[box] = np.maximum(veins[box], np.exp(-((X[box] - x) ** 2 + (Y[box] - y) ** 2) / w ** 2) * min(1, (rr - end) * 5)); rr -= .004; th += g.normal() * .012
    white = np.array((.76, .69, .60)) * (1 - .10 * (turn(3, 9) - .5))[..., None]; rim = smoothstep(r, .45, .95)[..., None]; c = white * (1 - rim * np.array((.12, .30, .36))); c = c + (np.array((.60, .22, .18)) - c) * (veins * .6)[..., None]
    f = .5 + .5 * np.sin(a * 58 + 5 * turn(4, 14)) * np.cos(a * 23 + 3); t = np.clip(r / R, 0, 1); iris = np.array((.235, .125, .065)) * (.45 + .75 * f * smoothstep(t, .3, .7) + .5 * np.exp(-((t - .52) / .14) ** 2))[..., None]; iris = iris * (1 - .62 * smoothstep(t, .78, .97))[..., None]; old = np.exp(-((t - 1.0) / .075) ** 2)[..., None] * .5; k = 1 - smoothstep(r, R - .015, R + .02); c = c + (iris - c) * k[..., None]; c = c + (np.array((.46, .47, .48)) - c) * old; return c * smoothstep(r, .105, .130)[..., None] + .008
eye_mat = material("eye", picture(eye_picture(), "eye_color", True), rough=.08)
def strands(n, tones, wiry, seed):
    """Eight clumps of hair side by side, root at the top; brightness and holes between the hairs."""
    W = n // 8; H = np.zeros((n, n)); A = np.zeros((n, n)); t = np.linspace(1, 0, n)
    for c in range(8):
        g = np.random.default_rng(seed + c); m = 27 - c % 3 * 3; x0 = .08 + .84 * g.random(m); lean = (x0.mean() - x0) * .45 + g.normal(size=m) * .10; end = .62 + .38 * g.random(m); X = np.arange(W) + .5; s = np.s_[c * W:c * W + W]
        for i in range(m):
            x = (x0[i] + lean[i] * t ** 1.4 + wiry * np.sin(t * (4 + 7 * g.random()) + 6 * g.random()) * t) * W; w = W * (.0085 + .0075 * g.random()) * np.interp(t, (0, .6, 1), (1.25, 1, .5)); d = np.abs(X[None] - x[:, None]) / w[:, None]; k = np.clip(1.6 - d, 0, 1) * (t < end[i])[:, None]; tone = tones[0] + (tones[1] - tones[0]) * g.random() ** .6; over = k > A[:, s] * .6; H[:, s] = np.where(over & (k > .2), tone * (1 - .30 * np.clip(d, 0, 1) ** 2), H[:, s]); A[:, s] = np.maximum(A[:, s], k)
    H = H * np.interp(t, (0, .25, 1), (.62, 1, 1.05))[:, None]; H = np.where(A > .05, H, np.mean(tones)); return H, np.clip(A * 1.3, 0, 1)
def hair_material(n, tint, tones, wiry, seed, size=1024, shine=.4):
    H, A = strands(size, tones, wiry, seed); g = np.gradient(blur(H * A, 1), axis=1) * 2.4; nz = unit(np.stack([-g, g * 0, np.ones_like(g)], -1)) * .5 + .5; return material(n, picture(np.concatenate([np.clip(H[..., None] * hex_rgb(tint), 0, 1), A[..., None]], -1), n + "_color", True, png=True), picture(nz, n + "_normal"), rough=.62, cut=True, shine=shine)
lash_mat = hair_material("lash", "#1c1512", (.5, 1.0), .0, 500, 256, .1); grey = hair_material("hair_grey", "#f4eee2", (.42, 1.0), .045, 100); dark = hair_material("hair_dark", "#6b5a4e", (.22, 1.0), .02, 300, 512)

# ---------- Hair cards ----------
skin_faces = [f for f, k in kind.items() if k == "skin"]; bm.normal_update()
def ground(faces, layers):
    """Triangles of the skin with everything a hair root needs: position, normal, UV, and how the spot moves in every expression."""
    P, N, U, D = [], [], [], {e: [] for e in layers}
    for f in faces:
        L = f.loops
        for i in range(1, len(L) - 1):
            t = (L[0], L[i], L[i + 1]); P.append([co(l.vert) for l in t]); N.append([tuple(l.vert.normal) for l in t]); U.append([tuple(l[uvl].uv) for l in t])
            for e, s in layers.items(): D[e].append([tuple(l.vert[s] - l.vert.co) for l in t])
    return np.array(P), np.array(N), np.array(U), {e: np.array(d) for e, d in D.items()}
GP, GN, GU, GD = ground(skin_faces, sl); tree = BVHTree.FromPolygons([tuple(p) for p in GP.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(GP))])
def beard_mask(a, v):
    q = np.stack([a, v], -1); ring = lambda p: smooth_outline(p); return smoothstep(inside(q, ring(BEARD)), -.004, .010), smoothstep(inside(q, ring(MOUSTACHE)), -.003, .006)
def plant(n, density):
    """n roots spread over the skin, thick where density(position, a, v) is high."""
    m = GP.mean(1); uv = GU.mean(1); w = density(m, np.abs(uv[:, 0] - .5), uv[:, 1]) * np.linalg.norm(np.cross(GP[:, 1] - GP[:, 0], GP[:, 2] - GP[:, 0]), axis=1); t = rng.choice(len(GP), n, p=w / w.sum()); u, v = rng.random((2, n)); f = u + v > 1; u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v); b = np.stack([1 - u - v, u, v], -1)[..., None]
    P, N, U = (GP[t] * b).sum(1), unit((GN[t] * b).sum(1)), (GU[t] * b).sum(1); keep = density(P, np.abs(U[:, 0] - .5), U[:, 1]) > rng.random(n) * .6; return P[keep], N[keep], U[keep], {e: (d[t] * b).sum(1)[keep] for e, d in GD.items()}
def cards(n, density, flow, length, width, lift, curl=0., rows=4, drop=0., spread=.25, clump=0., gap=.0008):
    """Grow short strips of hair. flow(P, N, U) is the combing direction, lift how far they stand off the skin."""
    P, N, U, D = plant(int(n), density); k = len(P); f = flow(P, N, U); f = unit(f - (f * N).sum(-1, keepdims=True) * N); wild = rng.normal(size=(k, 3)) * spread
    if clump: c = P[rng.choice(k, max(k // 14, 1), replace=False)]; wild += rng.normal(size=c.shape)[np.linalg.norm(P[:, None] - c[None], axis=-1).argmin(1)] * clump
    ln = length(P, U) * rng.uniform(.72, 1.22, k); d = unit(f * (1 - lift) + N * lift + wild * (1 - .3 * lift)); bend = unit(rng.normal(size=(k, 3))) * curl; path = [P - N * .0006]; h = ln / (rows - 1)
    for j in range(rows - 1):
        d = unit(d + (f * .22 + np.array((0, 0, -1.)) * drop) + bend * (1 if j % 2 else -.6)); d = unit(d + f * np.maximum(.35 - (d * f).sum(-1, keepdims=True), 0)); q = path[-1] + d * h[:, None]
        for i, x in enumerate(q):
            l, m, _, _ = tree.find_nearest(Vector(x)); far = (Vector(x) - l).dot(m); need = gap + .0012 * j
            if far < need: q[i] = np.array(x) + np.array(m) * (need - far)
        path.append(q)
    S = np.stack(path, 1); tan = unit(np.gradient(S, axis=1)); out = unit(N[:, None] + .35 * unit(S - np.array((0, .07, .02)))); roll = rng.normal(size=(k, 1, 1)) * .55; side = unit(np.cross(tan, out)); side = unit(side + out * roll); w = width * rng.uniform(.75, 1.3, (k, 1)) * np.interp(np.linspace(0, 1, rows), (0, .4, 1), (.8, 1, .85))[None]; col = rng.integers(0, 8, k); t = np.linspace(0, 1, rows)
    V = np.stack([S - side * w[..., None] / 2, S + side * w[..., None] / 2], 2); nn = np.stack([unit(out - side * .45), unit(out + side * .45)], 2); uv = np.empty((k, rows, 2, 2)); uv[..., 0] = ((col[:, None] + .02)[:, None] + np.array((0, .96))) / 8; uv[..., 1] = (1 - t)[None, :, None]
    return dict(V=V, N=nn, uv=uv, D=D)
def curve_mask(a, v): m = .752 + .014 * np.sin(np.clip((a - .028) / .092, 0, 1) * 2.3); return np.exp(-((v - m) / np.interp(a, (.028, .06, .12), (.0062, .0060, .0034))) ** 4) * smoothstep(a, .022, .034) * (1 - smoothstep(a, .108, .126))
BEARD = [(.200, .742), (.182, .738), (.168, .705), (.158, .672), (.138, .640), (.112, .616), (.092, .604), (.082, .588), (.066, .574), (.036, .570), (.0, .573), (.0, .455), (.05, .466), (.10, .488), (.15, .522), (.190, .562), (.200, .60), (.202, .66)]
BEARD = [(-.03, .573)] + BEARD[10:11] + BEARD[9::-1] + BEARD[:-8:-1] + [(-.03, .457)]; MOUSTACHE = [(-.02, .646), (.0, .646), (.030, .649), (.056, .634), (.078, .608), (.086, .586), (.074, .584), (.052, .600), (.026, .608), (.0, .610), (-.02, .610)]
side = lambda P: np.sign(P[:, 0])[:, None] * np.array((1., 0, 0)); down = np.array((0, 0, -1.))
def crown(P, N, U): q = P - np.array((.012, .150, .115)); q = q + np.cross(q, np.array((0, 0, 1.))) * .35; q[:, 2] *= .4; return unit(q) + down * .25
def hair_density(P, a, v): h = hairline(P, "m") + rng.normal(size=len(P)) * 2.2; ear = np.hypot((a - .255) / .062, (v - .655) / .080) < 1; return smoothstep(h, -3, 9) * ~ear * (P[:, 2] > -.105)
hair = cards(3000 * SCALE, hair_density, crown, lambda P, U: .0085 + .0085 * smoothstep(P[:, 2], .0, .085), .0070, .17, curl=.34, rows=4, spread=.24, clump=.30)
chin = lambda P, U: smoothstep(-P[:, 1], -.02, .012) * smoothstep(-P[:, 2], .070, .105)
beard = cards(2700 * SCALE, lambda P, a, v: beard_mask(a, v)[0], lambda P, N, U: down + side(P) * (.25 + .5 * smoothstep(np.abs(P[:, 0]), .02, .06))[:, None] + np.array((0, -.15, 0)), lambda P, U: .0095 + .0165 * chin(P, U) + .005 * smoothstep(-P[:, 2], .04, .08), .0080, .32, curl=.50, rows=4, drop=.10, spread=.30, clump=.30)
moustache = cards(900 * SCALE, lambda P, a, v: beard_mask(a, v)[1], lambda P, N, U: down * .8 + side(P) * (.35 + .7 * smoothstep(np.abs(P[:, 0]), .004, .03))[:, None], lambda P, U: .0150 + .004 * smoothstep(np.abs(P[:, 0]), .01, .03), .0064, .26, curl=.30, rows=4, drop=.12, spread=.22, clump=.2)
def brow(sg): return cards(300 * SCALE, lambda P, a, v: curve_mask(a, v) * (P[:, 0] * sg > 0), lambda P, N, U: side(P) + np.array((0, 0, 1.)) * np.interp(np.abs(P[:, 0]), (.012, .03, .05), (.9, .15, -.55))[:, None], lambda P, U: np.full(len(P), .0080), .0034, .16, curl=.12, rows=3, spread=.16)
def join(*cs): return {k: np.concatenate([c[k] for c in cs]) if k != "D" else {e: np.concatenate([c["D"][e] for c in cs]) for e in cs[0]["D"]} for k in cs[0]}

# ---------- Lashes: from the rim of the lids ----------
def lashes(sg):
    c, r, _ = eyes["left" if sg > 0 else "right"]; best = {}
    for v in {v for f in skin_faces for v in f.verts}:
        # The edge of a lid is the skin closest to the pupil in each direction.
        d = co(v) - c; l = np.linalg.norm(d)
        if l < r * 1.3 and d[1] < -r * .3: b = int((math.atan2(d[2], d[0]) + np.pi) / (2 * np.pi) * 26) % 26; t = math.acos(-d[1] / l); best[b] = min(best.get(b, (9, None)), (t, v), key=lambda q: q[0])
    ring = [best[b][1] for b in sorted(best)]; V, NN, UVS, D = [], [], [], {e: [] for e in shapes}
    for v0, v1 in zip(ring, ring[1:] + ring[:1]):
        a, b = co(v0), co(v1); m = (a + b) / 2; upper = m[2] > c[2] + .0005; n = max(1, int(np.linalg.norm(b - a) / (.00050 if upper else .0022))); ln = .0068 if upper else .0024
        for t in rng.random(n):
            p = a + (b - a) * t; x = np.clip((p[0] - c[0]) / r, -1, 1); d = unit(np.array((x * .75 + rng.normal() * .16, -1., (.05 if upper else -.35) + rng.normal() * .08))); s = unit(np.cross(d, (0, 0, 1.))) * .0010; up = np.array((0, 0, .0016 if upper else -.0006)); col = rng.integers(0, 8); L = ln * rng.uniform(.7, 1.1); V.append([[p - s, p + s], [p + d * L * .55 - s, p + d * L * .55 + s], [p + d * L + up - s, p + d * L + up + s]]); NN.append([[(0, -.5, .85)] * 2] * 3); UVS.append([[((col + .02 + .96 * j) / 8, 1 - i / 2) for j in (0, 1)] for i in range(3)])
            for q in shapes: D[q].append(np.array(v0[sl[q]] - v0.co) * (1 - t) + np.array(v1[sl[q]] - v1.co) * t)
    return dict(V=np.array(V), N=np.array(NN), uv=np.array(UVS), D={k: np.array(v) for k, v in D.items()}) if V else None
brows = {s: brow(g) for s, g in (("left", 1), ("right", -1))}; lash = {s: lashes(g) for s, g in (("left", 1), ("right", -1))}; print("CHECK cards", len(hair["V"]), len(beard["V"]), len(moustache["V"]), [len(b["V"]) for b in brows.values()], [len(b["V"]) if b else 0 for b in lash.values()], round(time.time() - t0, 1), "s")

# ---------- Building objects ----------
def obj(n, V, F, uv, normals, mats, slot=None, keys=None):
    """uv and normals are per face corner; positions come in measured from the eyes and leave measured from the head bone."""
    m = bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in np.asarray(V) - ORIGIN], [], [tuple(f) for f in F]); m.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel()); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    for x in mats: m.materials.append(x)
    if slot is not None: m.polygons.foreach_set("material_index", np.asarray(slot, np.int32))
    m.normals_split_custom_set([tuple(q) for q in normals]); o = bpy.data.objects.new(n, m); bpy.context.scene.collection.objects.link(o)
    if keys:
        o.shape_key_add(name="Basis"); base = np.asarray(V) - ORIGIN
        for e, d in keys.items(): k = o.shape_key_add(name=e, from_mix=False); k.value = 0; k.data.foreach_set("co", (base + d).astype(np.float32).ravel())
    return o
def card_object(n, c, mat, keys=(), every=1, wide=1.):
    V, N, uv = c["V"][::every], c["N"][::every], c["uv"][::every]; k, r = V.shape[:2]; mid = V.mean(2, keepdims=True); V = mid + (V - mid) * wide; i = np.arange(k * r * 2).reshape(k, r, 2); F = np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 1], i[:, 1:, 0]], -1).reshape(-1, 4); f = F.ravel()
    return obj(n, V.reshape(-1, 3), F, uv.reshape(-1, 2)[f], N.reshape(-1, 3)[f], [mat], keys={e: np.repeat(c["D"][e][::every], r * 2, 0) for e in keys if np.abs(c["D"][e]).max() > .0007})
def eyeball(n, side, keys=(), rings=16, around=28):
    c, r, turn = eyes[side]; th = np.concatenate([np.linspace(0, .62, rings // 2, endpoint=False), np.linspace(.62, np.pi, rings - rings // 2 + 1)]); V = [(0, 0, -1.)]; T = [0.]
    for t in th[1:-1]:
        for a in np.linspace(0, 2 * np.pi, around, endpoint=False): V.append((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))); T.append(t)
    V.append((0, 0, 1.)); T.append(np.pi); V, T = np.array(V), np.array(T); V = np.stack([V[:, 0], V[:, 2], V[:, 1]], -1); R = 1 + .010 * (1 - smoothstep(T, .08, .42)); uv = np.stack([V[:, 0], V[:, 2]], -1) / np.maximum(np.hypot(V[:, 0], V[:, 2]), 1e-9)[:, None] * np.minimum(T / (math.asin(.0061 / r) / .36), .98)[:, None] * .5 + .5; m = len(th) - 2; g = lambda i, j: 1 + i * around + j % around; F = [(0, g(0, j), g(0, j + 1)) for j in range(around)] + [(g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)) for i in range(m - 1) for j in range(around)] + [(len(V) - 1, g(m - 1, j + 1), g(m - 1, j)) for j in range(around)]
    f = np.concatenate([np.array(x) for x in F]); q = V * (R * r)[:, None] * np.where(V[:, 1:2] > 0, (1, .7, 1), 1); return obj(n, q * .985 + c, F, uv[f], V[f], [eye_mat], keys={e: (q @ turn[e].T - q) * .985 for e in keys if e in turn} | ({"blink": np.tile((0, .0014, 0), (len(q), 1))} if "blink" in keys else {}))  # a closed lid lies flatter than the ball

# ---------- The whole head ----------
def skin_object(bm, uvl, kind, layers, n, which=("skin",), mat=None):
    faces = [f for f, k in kind.items() if k in which]; vs = list(dict.fromkeys(v for f in faces for v in f.verts)); at = {v: i for i, v in enumerate(vs)}; bm.normal_update()
    return obj(n, [co(v) for v in vs], [[at[v] for v in f.verts] for f in faces], [tuple(l[uvl].uv) for f in faces for l in f.loops], [tuple(l.vert.normal) for f in faces for l in f.loops], [mat or skin], keys={e: np.array([tuple(v[s] - v.co) for v in vs]) for e, s in layers.items()})
def tie(objects, neck_of):
    """Everything follows the head bone; the skin of the neck blends into the neck bone, as in the other heads."""
    for o in objects:
        a, g = o.vertex_groups.new(name="neck_01"), o.vertex_groups.new(name="head"); w = neck_of(o) if "skin" in o.name else np.zeros(len(o.data.vertices))
        for i, v in enumerate(w):
            if v > 0: a.add([i], float(v), "REPLACE")
            g.add([i], 1 - float(v), "REPLACE")
        o.modifiers.new("Armature", "ARMATURE").object = rig; o.parent = rig
def weights(src):
    g = src.vertex_groups["neck_01"].index; P = np.array([tuple(v.co) for v in src.data.vertices]); w = np.array([next((x.weight for x in v.groups if x.group == g), 0.) for v in src.data.vertices]); from mathutils.kdtree import KDTree; kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); return lambda o: np.array([w[kd.find(v.co)[1]] for v in o.data.vertices])
def whole(bm, uvl, kind, layers, src, every=1, wide=1., detail=1.):
    e = list(layers); obs = [skin_object(bm, uvl, kind, layers, "skin"), skin_object(bm, uvl, kind, layers, "teeth", ("teeth",))]
    for s in ("left", "right"): obs += [eyeball(f"eye_{s}", s, e, int(16 * detail), int(28 * detail)), card_object(f"brow_{s}", brows[s], dark, e, every, wide)] + ([card_object(f"lashes_{s}", lash[s], lash_mat, e, every, wide)] if lash[s] else [])
    obs += [card_object("hair", hair, grey, e, every, wide), card_object("moustache", moustache, grey, e, every, wide), card_object("beard", beard, grey, e, every, wide)]; tie(obs, weights(src)); return obs
def count(obs): return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)
def export(path, obs, **k):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_image_format="AUTO", **{"export_animations": False, "export_morph": True, "export_morph_normal": True, **k})
def slim(path):
    """Hair cards keep their own shading when the face moves, so the normals stored per expression can go; that is a third of the file."""
    d = open(path, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]; hairy = {i for i, m in enumerate(g["materials"]) if m["name"].startswith(("hair", "lash"))}; keep = set()
    for m in g["meshes"]:
        for p in m["primitives"]:
            if p.get("material") in hairy:
                for t in p.get("targets", []): t.pop("NORMAL", None)
            keep |= {p["indices"], *p["attributes"].values(), *(i for t in p.get("targets", []) for i in t.values())}
    for q in g.get("skins", []): keep.add(q["inverseBindMatrices"])
    for a in g.get("animations", []): keep |= {i for q in a["samplers"] for i in (q["input"], q["output"])}
    new = {o: i for i, o in enumerate(sorted(keep))}; g["accessors"] = [g["accessors"][i] for i in sorted(keep)]
    for m in g["meshes"]:
        for p in m["primitives"]: p["indices"] = new[p["indices"]]; p["attributes"] = {k: new[i] for k, i in p["attributes"].items()}; p.update({"targets": [{k: new[i] for k, i in t.items()} for t in p["targets"]]} if "targets" in p else {})
    for q in g.get("skins", []): q["inverseBindMatrices"] = new[q["inverseBindMatrices"]]
    for a in g.get("animations", []):
        for q in a["samplers"]: q["input"], q["output"] = new[q["input"]], new[q["output"]]
    users = [q for a in g["accessors"] for q in (a, a.get("sparse", {}).get("indices"), a.get("sparse", {}).get("values")) if q and "bufferView" in q] + [q for q in g["images"] if "bufferView" in q]; order = sorted({q["bufferView"] for q in users}); out = b""; views = []
    for i in order: v = g["bufferViews"][i]; o = v.get("byteOffset", 0); views.append(v | {"byteOffset": len(out)}); out += b[o:o + v["byteLength"]]; out += bytes(-len(out) % 4)
    at = {o: i for i, o in enumerate(order)}
    for q in users: q["bufferView"] = at[q["bufferView"]]
    g["bufferViews"] = views; g["buffers"][0]["byteLength"] = len(out); j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); open(path, "wb").write(b"glTF" + struct.pack("<II", 2, 28 + len(j) + len(out)) + struct.pack("<I", len(j)) + b"JSON" + j + struct.pack("<I", len(out)) + b"BIN\0" + out)
src.hide_render = True; head = whole(bm, uvl, kind, sl, src); print("CHECK whole", count(head), round(time.time() - t0, 1), "s")

# ---------- Cutting the skin ----------
cut = bmesh.new(); at = {}; cuv = cut.loops.layers.uv.new("UVMap"); nl = cut.verts.layers.float_vector.new("n")
for f in skin_faces:
    for v in f.verts:
        if v not in at: at[v] = cut.verts.new(co(v)); at[v][nl] = v.normal
    g = cut.faces.new([at[v] for v in f.verts])
    for l, m in zip(g.loops, f.loops): l[cuv].uv = m[uvl].uv
label = {f: None for f in cut.faces}
for part in ("ear", "nose", "mouth", "eyelid", "scalp", "forehead", "neck", "jaw"):
    vs = list({v for f, k in label.items() if k is None for v in f.verts}); uv = np.array([tuple(next(l for l in v.link_loops)[cuv].uv) for v in vs]); val = dict(zip(vs, fields(uv, np.array([tuple(v.co) for v in vs]))[part])); step = {}
    for e in {e for f, k in label.items() if k is None for e in f.edges}:
        a, b = e.verts; x, y = val[a], val[b]
        if x * y < 0: t = x / (x - y); (step.setdefault(a, []).append(t) if t < .12 else step.setdefault(b, []).append(1 - t) if t > .88 else None)
    for v in step: val[v] = 0.
    for e in [e for e in {e for f, k in label.items() if k is None for e in f.edges} if val[e.verts[0]] * val[e.verts[1]] < 0]:
        a, b = e.verts; t = val[a] / (val[a] - val[b]); n = a[nl].lerp(b[nl], t).normalized(); _, w = bmesh.utils.edge_split(e, a, t); w[nl] = n; val[w] = 0.
    for f in [f for f, k in list(label.items()) if k is None and f.is_valid]:
        z = [v for v in f.verts if val[v] == 0]
        if len(z) >= 2 and any(val[v] > 0 for v in f.verts) and any(val[v] < 0 for v in f.verts):
            for a, b in ((a, b) for i, a in enumerate(z) for b in z[i + 1:]):
                if not any(b in e.verts for e in a.link_edges): new, _ = bmesh.utils.face_split(f, a, b); label[new] = None; break
    for f, k in label.items():
        if k is None and sum(val[v] for v in f.verts) > 0: label[f] = part
sided = lambda f: "left" if sum(v.co.x for v in f.verts) > 0 else "right"
label = {f: (f"{k or 'cheek'}_{sided(f)}" if k in (None, "ear", "eyelid") else k) for f, k in label.items()}
loose = set()
def tidy():
    """Small islands join the neighbour they touch most, so every part is one piece."""
    for _ in range(3):
        seen = set(); groups = {}
        for f in label:
            if f in seen: continue
            q, stack = [], [f]; seen.add(f)
            while stack:
                a = stack.pop(); q.append(a)
                for e in a.edges:
                    for b in e.link_faces:
                        if b not in seen and label[b] == label[f]: seen.add(b); stack.append(b)
            groups.setdefault(label[f], []).append(q)
        for k, g in groups.items():
            for q in sorted(g, key=len)[:-1]:
                near = [label[b] for f in q for e in f.edges for b in e.link_faces if label[b] != k]
                if near: new = max(set(near), key=near.count); label.update({f: new for f in q})
                else: print("CHECK loose", k, len(q), np.round(np.mean([np.array(f.calc_center_median()) for f in q], 0) * 1000), [tuple(round(x, 2) for x in q[0].loops[0][cuv].uv)]); loose.update(q)
tidy(); label = {f: k for f, k in label.items() if f not in loose}; names = sorted(set(label.values())); print("CHECK cut", {k: sum(v == k for v in label.values()) for k in names}, round(time.time() - t0, 1), "s")

# ---------- Solid parts ----------
THICK = {"nose": .0022, "eyelid_left": .0016, "eyelid_right": .0016, "mouth": .0024, "ear_left": 0, "ear_right": 0}
def solid(part):
    """The cut skin with a back side and an edge, so it is a real piece and not a sheet; its textures are cropped to what it uses."""
    faces = [f for f, k in label.items() if k == part]; vs = list(dict.fromkeys(v for f in faces for v in f.verts)); at = {v: i for i, v in enumerate(vs)}; P = np.array([tuple(v.co) for v in vs]); N = np.array([tuple(v[nl]) for v in vs]); F = [[at[v] for v in f.verts] for f in faces]; uv = [np.array([tuple(l[cuv].uv) for l in f.loops]) for f in faces]; own = set(faces)
    edges = {(at[l.vert], at[l.link_loop_next.vert]) for f in faces for l in f.loops if sum(g in own for g in l.edge.link_faces) == 1}; n = len(P); NI = N.copy(); near = [[at[e.other_vert(v)] for e in v.link_edges if e.other_vert(v) in at] for v in vs]
    for _ in range(6): NI = unit(np.array([NI[i] + NI[q].mean(0) if q else NI[i] for i, q in enumerate(near)]))
    allF, alluv, nor, slot = list(F), [q for u in uv for q in u], [N[i] for f in F for i in f], [0] * len(F); t = THICK.get(part, .0035)
    if t:
        V = np.concatenate([P, P - NI * t])
        for f in F: allF.append([i + n for i in f[::-1]]); nor += [-NI[i] for i in f[::-1]]; alluv += [(0, 0)] * len(f); slot.append(1)
        for a, b in edges: q = [b, a, a + n, b + n]; m = unit(np.cross(V[a] - V[b], V[b + n] - V[b])); allF.append(q); nor += [m] * 4; alluv += [(0, 0)] * 4; slot.append(1)
    else:
        # The ear is hollow behind: close the opening with a lid sunk a little into the head.
        rim = sorted({i for e in edges for i in e}); c = P[rim].mean(0); V = np.concatenate([P, P[rim], c[None]]); back = {i: n + j for j, i in enumerate(rim)}; m = unit(np.array((-np.sign(c[0]), .25, 0)))
        for a, b in edges: allF.append([back[b], back[a], len(V) - 1]); nor += [m] * 3; alluv += [(0, 0)] * 3; slot.append(1)
    U = np.array([q for u in uv for q in u]); R = maps["color"].shape[0]; lo = np.clip(np.floor(U.min(0) * R).astype(int) - 6, 0, R); hi = np.clip(np.ceil(U.max(0) * R).astype(int) + 6, 0, R); step = max(1, int(np.ceil(max(hi - lo) / (1024 * SCALE)))); hi = lo + (hi - lo) // step * step
    def crop(a): q = a[lo[1]:hi[1], lo[0]:hi[0]]; h, w = q.shape[0] // step, q.shape[1] // step; return q.reshape(h, step, w, step, -1).mean((1, 3))
    m = material(f"skin_{part}", picture(crop(maps["color"]), part + "_color", True), picture(crop(maps["normal"]), part + "_normal"), picture(crop(maps["orm"]), part + "_orm")); alluv = np.array(alluv, float); k = np.repeat(slot, [len(f) for f in allF]) == 0; alluv[k] = (alluv[k] * R - lo) / (hi - lo); return obj(part, V, allF, alluv, nor, [m, flesh], slot)
def crop_faces(o, m_name):
    """Same crop for the mouth lining, which keeps its own faces."""
    uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(float); R = maps["color"].shape[0]; lo = np.clip(np.floor(uv.min(0) * R).astype(int) - 4, 0, R); hi = np.clip(np.ceil(uv.max(0) * R).astype(int) + 4, 0, R); c = lambda a: a[lo[1]:hi[1], lo[0]:hi[0]]; o.data.materials.clear(); o.data.materials.append(material(m_name, picture(c(maps["color"]), m_name + "_color", True), picture(c(maps["normal"]), m_name + "_normal"), picture(c(maps["orm"]), m_name + "_orm"))); o.data.uv_layers[0].data.foreach_set("uv", ((uv * R - lo) / (hi - lo)).astype(np.float32).ravel()); return o
parts = [solid(p) for p in names] + [crop_faces(skin_object(bm, uvl, kind, {}, "teeth_", ("teeth",)), "teeth")]
for s in ("left", "right"):
    parts += [eyeball(f"eyeball_{s}", s), card_object(f"eyebrow_{s}", brows[s], dark)]
    if lash[s]: parts.append(card_object(f"eyelashes_{s}", lash[s], lash_mat))
parts += [card_object("hair_", hair, grey), card_object("moustache_", moustache, grey), card_object("beard_", beard, grey)]
for o in parts:
    # Every part turns around its own middle, and its place in the head is the position of its node.
    q = np.array([tuple(v.co) for v in o.data.vertices]); c = Vector((q.min(0) + q.max(0)) / 2); o.data.transform(__import__("mathutils").Matrix.Translation(-c)); o.location = c; o["part"] = o.name.strip("_")
PARTS = {o["part"]: o for o in parts}; print("CHECK parts", len(parts), count(parts), round(time.time() - t0, 1), "s")

# ---------- Taking the head apart ----------
MOVE = dict(hair=(0, .02, .165), scalp=(0, .05, .078), forehead=(0, -.035, .078), nose=(0, -.150, -.004), mouth=(0, -.115, -.030), moustache=(0, -.185, -.026), teeth=(0, -.055, -.040), beard=(0, -.065, -.150), jaw=(0, -.020, -.085), neck=(0, .030, -.150), ear=(.105, .01, .0), cheek=(.075, -.030, -.012), eyelid=(.034, -.100, .034), eyeball=(.026, -.085, -.010), eyebrow=(.030, -.120, .066), eyelashes=(.034, -.145, .034))
def moved(p, k=1.):
    kind_, _, s = p.rpartition("_") if p.endswith(("_left", "_right")) else (p, "", ""); d = np.array(MOVE[kind_]) * k; return Vector((d[0] * (-1 if s == "right" else 1), d[1], d[2]))
home = {p: o.location.copy() for p, o in PARTS.items()}
def spread(k):
    for p, o in PARTS.items(): o.location = home[p] + moved(p, k)
def show(which):
    for o in head: o.hide_render = which != "head"
    for o in parts: o.hide_render = which == "head"

if __name__ == "__main__":
    sc = bpy.context.scene; sc.render.fps = 24; os.makedirs(APART, exist_ok=True)
    if not K.FAST or os.environ.get("ALL"):
        os.makedirs(f"{APART}/parts", exist_ok=True)
        for p, o in PARTS.items(): n = o.name; o.name = p + "." if bpy.data.objects.get(p) not in (None, o) else p; other = bpy.data.objects.get(p); (setattr(other, "name", "_" + p) if other and other != o else None); o.name = p; o.data.name = p; export(f"{APART}/parts/{p}.glb", [o]); (setattr(other, "name", p + "_whole") if other and other != o else None)
    clip = bpy.data.actions.new("take_apart")
    for p, o in PARTS.items():
        a = o.animation_data_create(); a.action = clip; a.action_slot = clip.slots.new("OBJECT", p)
        for frame, k in ((1, 0), (13, 0), (49, 1), (97, 1), (133, 0), (145, 0)): o.location = home[p] + moved(p, k); o.keyframe_insert("location", frame=frame)
    sc.frame_start, sc.frame_end = 1, 145; export(f"{APART}/{name}_parts.glb", parts, export_animations=True, export_animation_mode="ACTIONS", export_morph=False)
    for o in parts: o.animation_data_clear()
    for o in head: o.name = o.name.removesuffix("_whole")
    export(f"{OUT}/{name}.glb", [rig] + head); info = json.load(open(f"{OUT}/info.json")); info |= dict(title="Old man, South Asian, 70s, with hair and beard", triangles=count(head), based_on="blend of Microsoft Rocketbox faces (MIT), reshaped, with new eyes, wrinkles, and hair; not a real person", objects=sorted(o.name for o in head)); slim(f"{OUT}/{name}.glb"); info.pop("fits", None)
    pieces = dict(name=name + "_parts", title="Old man's head in %d parts" % len(parts), category="heads", based_on=info["based_on"], triangles=count(parts), parts=sorted(PARTS), clips=["take_apart"], origin="every part turns around its own middle; the position of its node puts it back in place"); json.dump(pieces, open(f"{APART}/info.json", "w"), indent=2, ensure_ascii=False)
    if not os.environ.get("NOPHOTO"):
        sc.frame_set(1); cam = K.studio(.62, (900, 900)); cam.data.lens = 85; rig.location.z = .16; lift = Vector((0, 0, .16)); home = {p: h + lift for p, h in home.items()}
        def smile(v):
            for o in head:
                if o.data.shape_keys and "smile" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["smile"].value = v
        show("head"); K.photo(cam, f"{OUT}/preview.png", (28, 3), (0, -.02, .205), 1.12); show("parts"); home = {p: h + Vector((0, 0, .16)) for p, h in home.items()}; spread(1); [K.photo(cam, f"{APART}/{f}.png", a, (0, -.05, .36), 1.72) for f, a in (("preview", (32, 9)), ("preview_1", (0, 3)), ("preview_2", (90, 4)))]; show("head"); K.photo(cam, f"{OUT}/preview_1.png", (0, 1), (0, -.02, .205), 1.12); smile(.7); K.photo(cam, f"{OUT}/preview_2.png", (-35, 3), (0, -.02, .205), 1.12); smile(0); K.photo(cam, f"{OUT}/preview_3.png", (90, 2), (0, .02, .205), 1.12); rig.location.z = 0
    low = f"{OUT}/{name}_lod1.glb"
    if not K.FAST and os.path.exists(low):
        for o in head: bpy.data.objects.remove(o)
        old = rig; src1, rig, bm1, uv1, kind1 = load(low); bpy.data.objects.remove(old); sl1 = {k.name: bm1.verts.layers.shape[k.name] for k in src1.data.shape_keys.key_blocks[1:]}
        for f in (hair, beard, moustache, *brows.values(), *(l for l in lash.values() if l)): f["D"] = {e: f["D"][e] for e in sl1}
        l1 = whole(bm1, uv1, kind1, sl1, src1, every=3, wide=1.7, detail=.6); export(low, [rig] + l1); slim(low); info["triangles_lod1"] = count(l1)
    json.dump(info, open(f"{OUT}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], round(time.time() - t0, 1), "s")
