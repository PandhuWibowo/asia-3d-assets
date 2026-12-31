"""People for a close camera. The faces come from tools/heads/faces.npz (made by tools/heads/faces.py): the same nine persons as the normal heads, with real lids, lips, ears, and teeth.
Skin, eyes, and mouth are painted here from the place on the body (complexion.py). Lashes, brows, and beards are single hairs that follow the skin through every expression.
A head has the bones, the expressions, and the origin of the normal model, so it can take its place. Metres, Blender axes: the face looks to -y, its left side is +x. Painting counts in millimetres from between the eyes."""
import bmesh, bpy, json, math, os, re, sys, numpy as np
from functools import lru_cache
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from ground import F32, HERO, PICTURES, SHARP, TMP, hexa, mix, occlusion, save, skin, ss
from complexion import *
from solid import LEVEL
class Heads:
    """The file with the nine heads, and faces that were mixed from them."""
    def __init__(h, path): h.file, h.own = np.load(path), {}; h.files = h.file.files
    def __getitem__(h, k): return h.own[k] if k in h.own else h.file[k]
    def mixed(h, name, parts):
        """A new face. parts = {head: share}; the shares are brought to a sum of one, and one below zero leads away from that head."""
        n, w = [f"head_{k}" for k in parts], np.array(list(parts.values()), float); w /= w.sum(); first = n[int(w.argmax())]; unit = float(h["unit"]); size = [h[k + "_size"].astype(float) for k in n]; o = size[int(w.argmax())][10:13]; own = size[int(w.argmax())].copy(); own[0] = sum(a * s[0] for a, s in zip(w, size)); h.own[name] = (sum(a * (h[k] * unit + s[10:13]) for a, k, s in zip(w, n, size)) - o) / unit; h.own[name + "_size"] = own; h.own[name + "_rim"] = sum(a * h[k + "_rim"].astype(float) for a, k in zip(w, n)); h.own[name + "_neck"] = h[first + "_neck"]; return name
DATA = Heads(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "heads", "faces.npz")); PARTS = [str(x) for x in DATA["parts"]]; MARK = DATA["marks"].astype(int); NAMES = [k[6:] for k in DATA.files if k.startswith("shape_") and not k.endswith("_unit")]
EYES = {"l": (21451, 23021), "r": (23021, 24591)}; FLUID = {"l": (24591, 24795), "r": (24795, 24999)}; LASH = {"l": 25351, "r": 26035}; NO = 65535
SKULL = {"m": np.array((0, .085, .035)), "f": np.array((0, .083, .033))}  # the same hairline as tools/heads/head_base.py, so that every hairstyle fits
HAIRLINE = {"m": [(0, 21), (18, 22), (34, 24), (48, 12), (60, -6), (67, -26), (73, -36), (78, -36), (85, -25), (93, -21), (100, -26), (106, -38), (114, -45), (126, -51), (140, -54), (180, -57)], "f": [(0, 19), (18, 20), (34, 20), (48, 8), (60, -8), (68, -22), (76, -28), (84, -22), (92, -19), (100, -24), (106, -36), (114, -43), (126, -49), (140, -52), (180, -55)]}
def _soft(table): a = np.arange(0, 181.); k = np.array(table, float); e = np.interp(a, k[:, 0], k[:, 1]); g = bell(np.arange(-15, 16) / 5.); return np.convolve(np.pad(e, 15, mode="reflect"), g / g.sum(), "valid")
HAIRLINE = {k: _soft(v) for k, v in HAIRLINE.items()}
def lower_hairline(group, line):
    """The hair of one person begins lower on the forehead or on the temples than on the heads of the pack. line = [(degrees round from the front, degrees lower)]."""
    k = np.array(line, float); HAIRLINE[group] = HAIRLINE[group] - np.interp(np.arange(0, 181.), k[:, 0], k[:, 1]); _reach.cache_clear()
def scalp(x, y, z, group, recede=0.):
    """Degrees above the hairline for a place in millimetres: positive = hair, negative = bare skin."""
    c = SKULL[group] * 1000; a = np.degrees(np.arctan2(np.abs(x - F32(c[0])), -(y - F32(c[1])))); e = np.degrees(np.arctan2(z - F32(c[2]), np.hypot(x - F32(c[0]), y - F32(c[1])))); return (e - np.interp(a, np.arange(0, 181.), HAIRLINE[group]) - recede * bell((a - 28) / 16)).astype(F32)
@lru_cache(8)
def _reach(group, recede):
    """How far every direction from the middle of the skull is from the hairline, in radians, positive = hair. Rows = height -90..90, columns = 0..180 degrees round from the front."""
    k = np.arange(0, 181.); t = np.arange(0, 180.1, .2); line = np.interp(t, k, HAIRLINE[group] + recede * bell((k - 28) / 16)); way = lambda a, e: np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1).astype(F32); a, e = np.meshgrid(k, np.arange(-90, 91.)); d = np.arccos(np.clip((way(np.radians(a), np.radians(e)).reshape(-1, 3) @ way(np.radians(t), np.radians(line)).T).max(1), -1, 1)).reshape(a.shape); return (d * np.where(e > np.interp(a, t, line), 1, -1)).astype(F32)
def trim(x, y, z, group, look):
    """A short haircut at places in millimetres: how far from the hairline they are along the skin (positive = hair), how densely hair grows there, and how long it is, both 0..1. The sides and the back of a man are cut shorter towards the edge, so that the skin shines through. look: fade 0..1, fade_mm."""
    X = tuple(np.asarray(q, F32) for q in (x, y, z)); c = SKULL[group] * 1000; dx, dy, dz = (q - F32(k) for q, k in zip(X, c)); flat = np.hypot(dx, dy); a = np.degrees(np.arctan2(np.abs(dx), -dy)).clip(0, 179.99); e = (np.degrees(np.arctan2(dz, flat)) + 90).clip(0, 179.99); G = _reach(group, float(look.get("recede", 0.))); i, j = a.astype(np.int32), e.astype(np.int32); u, v = a - i, e - j
    d = ((G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * v) * np.hypot(flat, dz); wild = d + 2.4 * noise3(X, 11., 31, 2) + .8 * noise3(X, 2.6, 32, 2); side = ss(a, 36, 62) * look.get("fade", 1. if group == "m" else 0.)
    dense = ss(wild, -3.5, 18.) * (1 - side) + ss(wild, -2.5, 6.) * side; long = (.40 + .60 * ss(d, -1, 24)) * (1 - side) + (.20 + .80 * ss(d, 1, look.get("fade_mm", 30.))) * side; return d.astype(F32), dense.astype(F32), long.astype(F32)

# ---------------------------------------------------------------- the shape
def _turn(axis, degrees): c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)); return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)) if axis == "z" else ((1, 0, 0), (0, c, -s), (0, s, c)))
GAZE = dict(look_left=_turn("z", 26), look_right=_turn("z", -26), look_up=_turn("x", -19), look_down=_turn("x", 24))  # how far the eyes turn
class Bag:
    """Pieces of one mesh: points, triangles with their corners in a picture, materials, how much of each point hangs on the neck, and where every expression moves it."""
    def __init__(b): b.V, b.T, b.U, b.M, b.neck, b.D, b.n, b.names = [], [], [], [], [], {}, 0, []
    def add(b, V, T, U, mat, D=None, neck=None):
        if mat not in b.names: b.names.append(mat)
        b.V.append(V); b.T.append(T + b.n); b.U.append(U); b.M.append(np.full(len(T), b.names.index(mat))); b.neck.append(np.zeros(len(V)) if neck is None else neck)
        for k, d in (D or {}).items(): b.D.setdefault(k, []).append((b.n, d))
        b.n += len(V)
    def object(b, name, materials, origin=(0, 0, 0), bones=("neck_01", "head")):
        V, T, U, M = np.concatenate(b.V) - np.asarray(origin), np.concatenate(b.T), np.concatenate(b.U), np.concatenate(b.M); neck = np.concatenate(b.neck); me = bpy.data.meshes.new(name); n = len(T); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(F32).ravel()); me.loops.add(n * 3); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32)); [me.materials.append(materials[k]) for k in b.names]; me.polygons.foreach_set("material_index", M.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(calc_edges=True); me.uv_layers.new(name="UVMap").uv.foreach_set("vector", U.astype(F32).ravel()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if b.D:
            o.shape_key_add(name="Basis")
            for k in NAMES:
                q = V.copy()
                for at, d in b.D.get(k, []): q[at:at + len(d)] += d
                s = o.shape_key_add(name=k, from_mix=False); s.value = 0; s.data.foreach_set("co", q.astype(F32).ravel())
        if bones:
            a, h = (o.vertex_groups.new(name=x) for x in bones); w = np.round(neck, 3)
            for v in np.unique(w):
                i = np.flatnonzero(w == v).tolist()
                if v > 0: a.add(i, float(v), "REPLACE")
                if v < 1: h.add(i, 1 - float(v), "REPLACE")
        return o
def quads(Q): return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
def subdivided(shapes, faces, uv, mats):
    """Catmull-Clark once, the same way for every shape. Gives the shapes, quads, their corners in the picture, and their materials."""
    me = bpy.data.meshes.new("cage"); me.from_pydata([(0, 0, 0)] * len(shapes[0]), [], faces); me.uv_layers.new(name="u").uv.foreach_set("vector", np.concatenate(uv).astype(F32).ravel()); [me.materials.append(bpy.data.materials.new("_")) for _ in range(int(max(mats)) + 1)]; me.polygons.foreach_set("material_index", np.asarray(mats, np.int32)); o = bpy.data.objects.new("cage", me); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; s.uv_smooth = "NONE"; out = []
    for k, V in enumerate(shapes):
        me.vertices.foreach_set("co", np.asarray(V, F32).ravel()); me.update(); o.update_tag(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, F32); m.vertices.foreach_get("co", a); out.append(a.reshape(-1, 3).astype(float))
        if not k: n = len(m.polygons); Q = np.empty(n * 4, np.int32); m.loops.foreach_get("vertex_index", Q); U = np.empty(n * 8, F32); m.uv_layers[0].uv.foreach_get("vector", U); M = np.empty(n, np.int32); m.polygons.foreach_get("material_index", M)
        e.to_mesh_clear()
    bpy.data.objects.remove(o); return out, Q.reshape(-1, 4), U.reshape(-1, 4, 2).astype(float), M
def point_normals(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); out = np.zeros_like(V); [np.add.at(out, T[:, k], n) for k in range(3)]; return unit(out)
def sky(V, N, tree, rays, reach, seed=5):
    """How much of the sky every point sees (0..1)."""
    r = np.random.default_rng(seed); a, b = r.random((rays, 2)).T; d = np.column_stack([np.sqrt(a) * np.cos(2 * np.pi * b), np.sqrt(a) * np.sin(2 * np.pi * b), np.sqrt(1 - a)]); t = unit(np.cross(N, np.where(np.abs(N[:, :1]) > .9, (0, 1., 0), (1., 0, 0)))); q = np.cross(N, t); out = np.empty(len(V))
    for i in range(len(V)): p = Vector(V[i] + N[i] * 2e-4); w = d[:, :1] * t[i] + d[:, 1:2] * q[i] + d[:, 2:] * N[i]; out[i] = sum(tree.ray_cast(p, Vector(x), reach)[0] is None for x in w) / rays
    return out
def ball(q):
    """The ball through most of the points; the cornea does not count."""
    use = np.ones(len(q), bool)
    for _ in range(14): A = np.c_[2 * q[use], np.ones(use.sum())]; s = np.linalg.lstsq(A, (q[use] ** 2).sum(1), rcond=None)[0]; c, r = s[:3], math.sqrt(s[3] + s[:3] @ s[:3]); d = np.abs(np.linalg.norm(q - c, axis=1) - r); use = d < np.quantile(d, .6) + 2e-5
    return c, r
SHELL = [(0, 17.77), (5, 17.70), (10, 17.48), (15, 17.16), (20, 16.80), (24, 16.42), (28, 16.08), (32, 15.86), (38, 15.72), (46, 15.67), (180, 15.67)]  # the front of the eyeball in millimetres by the angle from its axis: the cornea stands out
_a = np.linspace(0, 180, 1801); _k = bell(np.arange(-60, 61) / 22.); _shell = np.convolve(np.pad(np.interp(_a, *np.array(SHELL).T), 60, mode="reflect"), _k / _k.sum(), "valid"); shell = lambda angle: np.interp(angle, _a, _shell)
RIM, PUPIL, IRIS = 6.15, 1.8, 5.75; RIM_AT = float(_a[np.argmax(_shell * np.sin(np.radians(_a)) > RIM)]); BACK = 104.  # millimetres of an eye of normal size, degrees
_k = DATA["part"] == 0; FACE_UV = {int(v): DATA["uv"][c] / 9000. for q, k in zip(DATA["quads"][_k], DATA["corners"][_k]) for v, c in zip(q, k) if v in MARK}; MARKS = np.array([FACE_UV[v] for v in MARK])  # the 68 marks in the picture of the face
LIPS, INNER = curve(MARKS[48:60], 96, True), curve(MARKS[60:68], 72, True)
UV_OF = np.full((len(DATA["head_man_01"]), 2), np.nan); UV_OF[DATA["quads"][_k].ravel()[DATA["quads"][_k].ravel() != NO]] = DATA["uv"][DATA["corners"][_k].ravel()[DATA["quads"][_k].ravel() != NO]] / 9000.  # the picture of the face for every point of the face
class Face:
    """One of the nine heads as numbers: skin, eyes, teeth, and what every expression does to them. Metres, seen from between the eyes."""
    def __init__(f, name, group, sculpt=(), ears=.72, neck=None, rest=None):
        """sculpt: gentle pushes, each (distance from the middle of the picture of the face, height there, how far it reaches in both, (outwards, forwards, upwards) in millimetres). ears: the share of how far the ears stand out that stays. neck: the body below the head (folk.Neck), if there is one. rest: how much of an expression stays in the face when it does nothing, as {"smile": .1}."""
        f.name, f.group, f.below = name, group, neck; size = DATA[name + "_size"].astype(float); f.s, f.R, f.origin = size[0], size[1:10].reshape(3, 3), size[10:13]; f.W = DATA[name] * float(DATA["unit"]) + f.origin; f.D = {n: DATA["shape_" + n] * float(DATA[f"shape_{n}_unit"]) @ f.R.T * f.s for n in NAMES}; f.e = f.s / 1.02 / 1000; f.mm = 209. * f.s / 1.02; f.eye = {}
        for k, (a, _) in EYES.items(): c, _ = ball(f.W[a:a + 770]); out = math.radians(2.6) * (1 if k == "l" else -1); up = math.radians(-1.); f.eye[k] = c, np.array((math.sin(out) * math.cos(up), -math.cos(out) * math.cos(up), math.sin(up)))
        f.W = f.W + sum(k * f.D[n] for n, k in (rest or {}).items()); a, v = np.abs(UV_OF[:, 0] - .5), UV_OF[:, 1]; side = np.nan_to_num(np.tanh((UV_OF[:, 0] - .5) / .02))
        for a0, v0, ra, rv, (out, front, up) in sculpt: k = np.nan_to_num(bell((a - a0) / ra) * bell((v - v0) / rv)) / 1000; f.W += np.column_stack([k * side * out, -k * front, k * up])
        for s in (1, -1):  # the ears lie closer to the head: what stands out from the smooth side of the skull is pushed towards it
            X = f.W[:11248] * (s, 1, 1); near = np.flatnonzero((X[:, 0] > .045 * f.s) & (X[:, 1] > .025) & (X[:, 1] < .125) & (X[:, 2] > -.095) & (X[:, 2] < .04)); P = X[near]; y, z = P[:, 1], P[:, 2]; A = np.column_stack([np.ones(len(P)), y, z, y * y, z * z, y * z]); use = np.ones(len(P), bool)
            for _ in range(12): out = P[:, 0] - A @ np.linalg.lstsq(A[use], P[use, 0], rcond=None)[0]; use = (out < .0025) & (out > -.02)
            ear = ss(y, .050 * f.s, .060 * f.s) * (1 - ss(y, .100 * f.s, .112 * f.s)) * ss(z, -.075 * f.s, -.066 * f.s); f.W[near, 0] -= s * (1 - ears) * ear * np.maximum(out - .002, 0) ** 2 / (np.maximum(out - .002, 0) + .003); f.crisp(near, ear * ss(out, .0015, .005), .85)
        if neck: f.W[:11248] = neck.pulled(f.W[:11248])
        f.skin()
    def crisp(f, who, mask, much, rounds=4, most=.0011):
        """Makes the relief of a part of the skin clearer: every point moves away from the smoothed shape."""
        q = DATA["quads"][DATA["part"] <= 1].astype(int); four = q[:, 3] != NO; e = np.concatenate([q[:, :2], q[:, 1:3], q[four][:, 2:], q[four][:, [3, 0]], q[~four][:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); n = int(q[q != NO].max()) + 1; i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; many = np.maximum(np.bincount(i, minlength=n), 1); S = f.W[:n].copy()
        for _ in range(rounds): S = .35 * S + .65 * np.stack([np.bincount(i, S[j, k], n) for k in range(3)], 1) / many[:, None]
        d = (f.W[:n] - S)[who]; l = np.linalg.norm(d, axis=1, keepdims=True); f.W[who] += much * mask[:, None] * d * np.minimum(1, most / np.maximum(l, 1e-9))
    def skin(f):
        part = DATA["part"]; k = part <= 1; Q, C, M = DATA["quads"][k].astype(int), DATA["corners"][k].astype(int), part[k]; UV = DATA["uv"] / 9000.; neck = DATA[f.name + "_neck"] / 255.; bm = bmesh.new(); layers = [bm.verts.layers.shape.new(n) for n in NAMES]; w = bm.verts.layers.float.new("neck"); u = bm.loops.layers.uv.new("u"); used = np.unique(Q[Q != NO]); at = {}
        for i in used:
            v = bm.verts.new(f.W[i]); v[w] = neck[i]; at[i] = v
            for l, n in zip(layers, NAMES): v[l] = f.W[i] + f.D[n][i]
        for q, c, m in zip(Q, C, M):
            k = q != NO; p = f.W[q[k]]
            if m == 1 and 13294 <= q[0] < 14062 and (p[:, 1] > f.eye["l"][0][1] - .003).all(): continue  # the sockets behind the eyeballs
            x = bm.faces.new([at[i] for i in q[k]]); x.material_index = int(m)
            for l, i in zip(x.loops, c[k]): l[u].uv = UV[i] - (m, 0)
        axis = .0685 if f.group == "f" else .0658; rim = f.below.rim if f.below else DATA[f.name + "_rim"][:, 0]; high = {v: v.co.z - float(np.interp(math.degrees(math.atan2(abs(v.co.x), axis - v.co.y)), np.arange(0, 181, 5), rim)) for v in bm.verts}; new = set()  # the neck ends where that of the normal head ends
        for e in list(bm.edges):
            a, b = e.verts
            if (high[a] < 0) != (high[b] < 0): v = bmesh.utils.edge_split(e, a, high[a] / (high[a] - high[b]))[1]; high[v] = 0.; new.add(v)
        for x in list(bm.faces):
            c = [v for v in x.verts if v in new]
            if len(c) == 2 and not any(e.other_vert(c[0]) is c[1] for e in c[0].link_edges): bmesh.utils.face_split(x, c[0], c[1])
        bmesh.ops.delete(bm, geom=[x for x in bm.faces if min(high[v] for v in x.verts) < 0], context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.verts.index_update(); shapes = [np.array([v.co for v in bm.verts])] + [np.array([v[l] for v in bm.verts]) for l in layers]; faces = [[v.index for v in x.verts] for x in bm.faces]; uv = [np.array([l[u].uv for l in x.loops]) for x in bm.faces]; mats = [x.material_index for x in bm.faces]; w = np.array([v[w] for v in bm.verts]); bm.free()
        (f.V, *moved, extra), f.Q, f.U, f.M = subdivided([*shapes, np.column_stack([w, w, w])], faces, uv, mats) if LEVEL[0] == 0 else f.plain(shapes, w, faces, uv, mats); f.neck = extra[:, 0].clip(0, 1); f.moved = {}
        for n, m in zip(NAMES, moved): d = m - f.V; d[np.linalg.norm(d, axis=1) < 7e-5] = 0; f.moved[n] = d
        if f.below: f.below.meet(f)
        f.T, f.TU, f.TM = quads(f.Q), np.concatenate([f.U[:, [0, 1, 2]], f.U[:, [0, 2, 3]]]), np.r_[f.M, f.M]; ok = np.linalg.norm(np.cross(f.V[f.T[:, 1]] - f.V[f.T[:, 0]], f.V[f.T[:, 2]] - f.V[f.T[:, 0]]), axis=1) > 1e-13; f.T, f.TU, f.TM = f.T[ok], f.TU[ok], f.TM[ok]; f.N = point_normals(f.V, f.T)
    def plain(f, shapes, w, faces, uv, mats):
        """The light copy is not divided. Faces with other than four corners are cut into such."""
        Q, U, M = [], [], []
        for p, u, m in zip(faces, uv, mats):
            for k in range(1, len(p) - 1, 2): j = [0, k, k + 1, min(k + 2, len(p) - 1)]; Q.append([p[i] for i in j]); U.append(u[j]); M.append(m)
        return [*shapes, np.column_stack([w, w, w])], np.array(Q), np.array(U), np.array(M)
    def charts(f, size):
        """The two pictures of the skin as maps of places: the face, and the back of the head with the inside of the mouth."""
        solid = [(f.V, f.T)] + [(V, T) for V, T, *_ in (f.eyeball(k) for k in "lr")] + (f.below.solids if f.below else []); n = np.cumsum([0] + [len(V) for V, _ in solid]); tree = BVHTree.FromPolygons([tuple(v) for V, _ in solid for v in V], [tuple(map(int, t + a)) for (_, T), a in zip(solid, n) for t in T]); f.tree = tree; f.ao = sky(f.V, f.N, tree, 72 if LEVEL[0] == 0 and SHARP > 1 else 24, .07); e = np.unique(np.sort(np.concatenate([f.Q[:, [0, 1]], f.Q[:, [1, 2]], f.Q[:, [2, 3]], f.Q[:, [3, 0]]]), 1), axis=0)
        for _ in range(2): t, c = np.zeros(len(f.V)), np.zeros(len(f.V)); [np.add.at(t, e[:, a], f.ao[e[:, 1 - a]]) for a in (0, 1)]; [np.add.at(c, e[:, a], 1) for a in (0, 1)]; f.ao = .5 * f.ao + .5 * t / np.maximum(c, 1)
        c = np.stack([f.eye[k][0] for k in "lr"]); a = np.stack([f.eye[k][1] for k in "lr"]); d = f.V[:, None] - c; r = np.linalg.norm(d, axis=2); lid = (r / f.e - shell(np.degrees(np.arccos(np.clip((d * a).sum(2) / np.maximum(r, 1e-9), -1, 1)))) ).min(1).clip(-3, 30); f.chart = []
        for m in (0, 1): k = f.TM == m; key = np.column_stack([f.T[k].ravel(), np.round(f.TU[k].reshape(-1, 2) * 20000)]).astype(int); q, first, tri = np.unique(key, axis=0, return_index=True, return_inverse=True); own = q[:, 0]; f.chart.append(Chart(tri.reshape(-1, 3), f.TU[k].reshape(-1, 2)[first], f.V[own] * 1000, f.N[own], dict(ao=f.ao[own], lid=lid[own]), size))
        if f.below: f.chart.append(f.below.chart(f, min(2048, size)))
        k = f.TM == 0; tri = np.flatnonzero(k); m, on = drawn(f.TU[k], np.repeat(np.arange(k.sum(), dtype=np.float32)[:, None, None], 3, 1), 1024); f.which = tri[np.round(filled(m, on)[..., 0]).astype(int).clip(0, k.sum() - 1)]
    def on_skin(f, q):
        """Places in the picture of the face, bound to the skin: the three points of a triangle and their shares."""
        q = np.asarray(q, float); i = (q * 1024).astype(int).clip(0, 1023); t = f.which[i[..., 1], i[..., 0]]; a, b, c = f.TU[t, 0], f.TU[t, 1], f.TU[t, 2]; e, g, p = b - a, c - a, q - a; d = e[..., 0] * g[..., 1] - e[..., 1] * g[..., 0]; w1, w2 = (p[..., 0] * g[..., 1] - g[..., 0] * p[..., 1]) / d, (e[..., 0] * p[..., 1] - p[..., 0] * e[..., 1]) / d; w1, w2 = w1.clip(-.6, 1.6), w2.clip(-.6, 1.6); return f.T[t], np.stack([1 - w1 - w2, w1, w2], -1)
    def lip_distance(f, u, v, loop=None):
        """Millimetres from the edge of the lips in the picture of the face, positive inside. Far away it only says -50."""
        q = LIPS if loop is None else loop; u, v = np.asarray(u, F32), np.asarray(v, F32); shape = u.shape; u, v = np.atleast_2d(u), np.atleast_2d(v); d, _ = to_line(u, v, np.concatenate([q, q[:1]]), .07); return (np.minimum(d * F32(f.mm), 50) * np.where(inside(u, v, q), 1, -1)).reshape(shape).astype(F32)
    at = staticmethod(lambda A, held: (A[held[0]] * held[1][..., None]).sum(-2))
    def eyeball(f, side):
        """The white and the iris in one piece. The iris lies a little deeper, like behind a cornea; the bulge of the cornea is in the normals of the clear coat."""
        fine = LEVEL[0] == 0; rows = [(0, 14.28), (.95, 14.28), (PUPIL - .1, 14.30), (PUPIL + .15, 14.44), (2.7, 14.54), (3.6, 14.66), (4.6, 14.82), (5.3, 14.96), (IRIS, 15.08), (5.97, 15.23)] if fine else [(0, 14.28), (PUPIL, 14.38), (3.8, 14.68), (IRIS, 15.08)]; q = [(r, z, .5 * r / RIM) for r, z in rows]
        for a in np.r_[np.linspace(RIM_AT, 40, 7 if fine else 3), np.linspace(48, BACK, 7 if fine else 4)]: r = float(shell(a)); q.append((r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), .5 + .47 * (a - RIM_AT) / (BACK - RIM_AT)))
        n = 56 if fine else 24; t = np.arange(n) * 2 * np.pi / n; c, ax = f.eye[side]; up = unit(np.array((0, 0, 1.)) - ax * ax[2]); right = np.cross(up, ax); right = right * np.sign(right[0]) * (1 if side == "l" else -1); V, U = [c + ax * q[0][1] * f.e], [(.5, .5)]
        for r, z, k in q[1:]: V += list(c + (np.outer(np.cos(t), right) * r + np.outer(np.sin(t), up) * r + ax * z) * f.e); U += list(np.column_stack([.5 + .5 * k * np.cos(t), .5 + .5 * k * np.sin(t)]))
        V, U = np.array(V), np.array(U); T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for j in range(len(q) - 2): a = 1 + j * n; T += [x for i in range(n) for x in ((a + i, a + n + i, a + n + (i + 1) % n), (a + i, a + n + (i + 1) % n, a + (i + 1) % n))]
        T = np.array(T); g = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]]); T = T if g @ ax > 0 else T[:, ::-1]; D = {k: (V - c) @ m.T + c - V for k, m in GAZE.items()}; return V, T, U[T], D
    def lids(f, n=224):
        """What is open of the left eye, in the picture of the eye: how far every pixel is from the upper and from the lower lid, in millimetres; 0 = under a lid."""
        c, ax = f.eye["l"]; g = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(g, g); k = np.hypot(X, Y); a = np.where(k < .5, np.interp(k / .5 * RIM, (_shell * np.sin(np.radians(_a)))[:400], _a[:400]), RIM_AT + (k - .5) / .47 * (BACK - RIM_AT)); up = unit(np.array((0, 0, 1.)) - ax * ax[2]); right = np.cross(up, ax); right = right * np.sign(right[0]); w = np.radians(a); d = np.sin(w)[..., None] * (X / np.maximum(k, 1e-9))[..., None] * right + np.sin(w)[..., None] * (Y / np.maximum(k, 1e-9))[..., None] * up + np.cos(w)[..., None] * ax; P = c + d * (shell(a) * f.e)[..., None]; T = BVHTree.FromPolygons([tuple(v) for v in f.V], [tuple(map(int, t)) for t in f.T]); open_ = np.zeros((n, n), bool)
        for j, i in zip(*np.nonzero((k < .97) & (a < 80))): open_[j, i] = T.ray_cast(Vector(P[j, i] + d[j, i] * 1e-4), Vector((0, -1, 0)), .05)[0] is None
        e = open_ & ~(np.roll(open_, 1, 0) & np.roll(open_, -1, 0) & np.roll(open_, 1, 1) & np.roll(open_, -1, 1)); E = P[e] / f.e; x = E @ right; z = E @ up; i, j = x.argmin(), x.argmax(); top = z > z[i] + (z[j] - z[i]) * (x - x[i]) / max(x[j] - x[i], 1e-9); Q = P.reshape(-1, 3) / f.e; near = lambda S: np.concatenate([np.sqrt(((Q[s:s + 4096, None] - S[None]) ** 2).sum(2).min(1)) for s in range(0, len(Q), 4096)]).reshape(n, n); return near(E[top]) * open_, near(E[~top]) * open_, open_
    def flesh(f, side):
        """The pink flesh in the inner corner of the eye. Its picture is a corner of that of the eye, outside the white."""
        k = f.W[MARK[42 if side == "l" else 39]]; s = 1 if side == "l" else -1; n, m = (18, 9) if LEVEL[0] == 0 else (10, 5); a, h = np.meshgrid(np.arange(n) * 2 * np.pi / n, np.linspace(0, np.pi / 2, m)); d = np.stack([np.sin(h) * np.cos(a), -np.cos(h), np.sin(h) * np.sin(a)], -1); V = k + np.array((s * 2.5, 1.7, .60)) * f.e + d * np.array((2.7, 1.9, 1.9)) * f.e; V = V + d * (.16 * noise3(tuple((V[..., i] * 1000).astype(F32) for i in range(3)), 1.3, 71, 2) * f.e)[..., None]; r = h / (np.pi / 2) * .060; U = np.stack([.068 + r * np.cos(a), .068 + r * np.sin(a)], -1); T = [x for j in range(m - 1) for i in range(n) for x in ((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))]; V, U, T = V.reshape(-1, 3), U.reshape(-1, 2), np.array(T); T = T[np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-14]; g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T if (g[:, 1] < 0).mean() > .5 else T[:, ::-1]; return V, T, U[T], {}
    def mouth(f):
        """Gums, tongue, and teeth. Both pictures lie side by side in one."""
        out = []
        for k, m in enumerate(("M_GumsTongue", "M_Teeth")): p = DATA["part"] == PARTS.index(m); Q, C = DATA["quads"][p].astype(int), DATA["corners"][p].astype(int); UV = DATA["uv"] / 9000.; b, q = np.array([1, 2, 3]), Q[:, 3] != NO; T, U = np.concatenate([Q[:, :3], Q[q][:, [0, 2, 3]]]), np.concatenate([UV[C[:, :3]], UV[C[q][:, [0, 2, 3]]]]) % 1; ids, T = np.unique(T, return_inverse=True); U[..., 0] = U[..., 0] * .5 + .5 * k; out.append((f.W[ids], T.reshape(-1, 3), U, {n: f.D[n][ids] for n in NAMES}))
        return out

# ---------------------------------------------------------------- hairs
def hairs(P, D, thick, sides=3, taper=(1., .95, .7, .32)):
    """Hairs as thin tubes that end in a point. P = hairs x points x 3; D = the same for the way of every expression; thick = radius in metres (one or one for each hair)."""
    n, k = P.shape[:2]; d = np.gradient(P, axis=1); d = unit(d); a = unit(np.cross(d, unit(np.array((.3, -.9, .4))))); b = np.cross(d, a); w = np.broadcast_to(np.asarray(thick, float).reshape(-1, 1), (n, 1)) * np.interp(np.arange(k - 1) / max(k - 1, 1), np.linspace(0, 1, len(taper)), taper); t = np.arange(sides) * 2 * np.pi / sides
    ring = P[:, :-1, None] + w[..., None, None] * (np.cos(t)[:, None] * a[:, :-1, None] + np.sin(t)[:, None] * b[:, :-1, None]); V = np.concatenate([ring.reshape(n, -1, 3), P[:, -1:]], 1); m = V.shape[1]; T = []
    for j in range(k - 2): T += [x for s in range(sides) for x in ((j * sides + s, j * sides + (s + 1) % sides, (j + 1) * sides + (s + 1) % sides), (j * sides + s, (j + 1) * sides + (s + 1) % sides, (j + 1) * sides + s))]
    T += [((k - 2) * sides + s, (k - 2) * sides + (s + 1) % sides, m - 1) for s in range(sides)]; T = (np.array(T)[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3); along = np.r_[np.repeat(np.arange(k - 1), sides), k - 1]; u = np.column_stack([np.r_[np.tile(np.arange(sides) / sides, k - 1), .5], along / (k - 1)]); U = np.tile(u, (n, 1))[T]; return V.reshape(-1, 3), T, U, {e: q[:, along].reshape(-1, 3) for e, q in D.items()}
def lashes(f, side, look, r):
    """Follow the strips of the face model from the lid to the tip, in small bunches."""
    p = DATA["part"] == PARTS.index("M_EyeLashes"); F, C = DATA["quads"][p].astype(int), DATA["corners"][p].astype(int); uv = np.zeros((len(f.W), 2)); uv[F.ravel() % len(uv)] = DATA["uv"][C.ravel()] / 9000.; out = []; lid = f.V[(np.abs(f.V - f.eye[side][0]).max(1) < .025)]; fine = 1 if LEVEL[0] == 0 else .45
    for k in range(6):
        a = LASH[side] + 114 * k; t = uv[a:a + 114]; col = np.round((t[:, 0] - t[:, 0].min()) / np.ptp(t[:, 0]) * 18).astype(int); row = np.round((t[:, 1].max() - t[:, 1]) / np.ptp(t[:, 1]) * 5).astype(int); G = np.empty((6, 19), int); G[row, col] = np.arange(a, a + 114); ends = [np.linalg.norm(f.W[G[j]][:, None] - lid[None], axis=2).min(1).mean() for j in (0, 5)]; G = G if ends[0] < ends[1] else G[::-1]; upper = k < 3; n = int((60 if upper else 24) * look.get("lashes", 1.) * fine); x = np.sort(r.uniform(.6, 17.4, n)); bunch = np.round(x / 1.15 + r.uniform(-.3, .3, n)) * 1.15; L = (r.uniform(.62, 1., n) if upper else r.uniform(.45, .85, n)) * look.get("lash", .8); s = np.linspace(0, 1, 6 if fine == 1 else 4)[None] * L[:, None]; c = (x[:, None] + (bunch - x)[:, None] * .75 * s ** 1.5 + r.normal(0, .25, n)[:, None] * s).clip(0, 17.999); y = (s * 5).clip(0, 4.999); i, j = c.astype(int), y.astype(int); u, v = (c - i)[..., None], (y - j)[..., None]; pick = lambda A: (A[G[j, i]] * (1 - u) + A[G[j, i + 1]] * u) * (1 - v) + (A[G[j + 1, i]] * (1 - u) + A[G[j + 1, i + 1]] * u) * v
        P = pick(f.W); drop = look.get("lash_drop", 0.); P[..., 2] -= drop * .001 * s ** 2 * (1 if upper else 0); out.append(hairs(P, {e: pick(f.D[e]) for e in NAMES}, (6.4e-5 if upper else 4.2e-5) * r.uniform(.8, 1.15, n), taper=(1., 1., .8, .3)))
    return out
BROW = np.array([(.040, .7760), (.072, .7815), (.112, .7865), (.155, .7900), (.196, .7893), (.230, .7845), (.254, .7790)])  # from the nose outwards, half of the picture
def brow_shape(look):
    """The middle line of a brow and its half width in millimetres."""
    b = look.get("brow", {}); line = BROW.copy(); t = np.linspace(0, 1, 7); line[:, 1] += b.get("up", 0.) + b.get("tip", 0.) * (t - .45) + (b.get("arch", 0.) - (.0045 if look.get("man") else 0.)) * bell((t - .62) / .28) - b.get("tail", 0.) * t ** 3; line[:, 0] = .036 + b.get("gap", 0.) + (line[:, 0] - .036) * b.get("long", 1.); return curve(line, 60), np.interp(np.linspace(0, 1, 60), (0, .10, .3, .6, .85, 1), (3.4, 4.8, 4.9, 4.2, 2.7, 1.0)) * b.get("wide", 1.)
def brow_hairs(look, r, mm, many=1., k=5):
    """The hairs of one brow in the picture of the face: hairs x points x 2, and how thick each is. They stand closest in the middle; towards the nose and towards the temple they become few, short, and fine, so that a brow ends without an edge."""
    line, half = brow_shape(look); b = look.get("brow", {}); s = np.linspace(0, 1, 201); full = np.interp(s, np.linspace(0, 1, 60), half) / half.max() * (.40 + .60 * ss(s, 0, .17)) * (1 - .80 * ss(s, .66, 1.)); n = int(640 * b.get("many", 1.) * many * full.mean()); t = np.interp(r.random(n), np.cumsum(full) / full.sum(), s); w = r.uniform(-1, 1, n) * (1 - .42 * r.random(n)) + (r.random(n) < .06) * r.normal(0, .5, n); i = (t * 58.99).astype(int); g = (t * 58.99 - i)[:, None]; c = line[i] * (1 - g) + line[i + 1] * g; e = unit(line[np.minimum(i + 4, 59)] - line[np.maximum(i - 3, 0)]); up = np.column_stack([-e[:, 1], e[:, 0]]); q = c + up * (w * (half[i] + .55 * ss(t, .7, 1)) / mm)[:, None]
    low = np.interp(t, (0, .10, .3, .6, 1), (78, 60, 36, 24, 12)); high = np.interp(t, (0, .10, .3, .6, 1), (74, 38, 4, -16, -14)); turn = np.radians(low + (high - low) * (w + 1) / 2 + r.normal(0, 11, n)); L = np.interp(t, (0, .15, .5, .8, 1), (5.2, 7.6, 8.4, 6.4, 3.6)) * r.uniform(.55, 1.12, n) * b.get("hair", 1.); Q = [q]; bend = np.radians(np.interp(t, (0, .2, 1), (-34, -26, -12)) * (.8 + .5 * r.random(n)))
    for j in range(1, k): x = turn + bend * (j - .5) / (k - 1); d = np.cos(x)[:, None] * e + np.sin(x)[:, None] * up; Q.append(Q[-1] + d * (L / (k - 1) / mm)[:, None])
    return np.stack(Q, 1), b.get("thick", 1.) * r.uniform(.75, 1.15, n) * (1 - .30 * ss(t, .6, 1.)) * (.85 + .15 * ss(t, 0, .15))
def brows(f, side, look, r):
    """The hairs of one brow on the face; the second piece, if there is one, are those that have turned grey."""
    k = 5 if LEVEL[0] == 0 else 3; Q, thick = brow_hairs(look, r, f.mm, 1. if LEVEL[0] == 0 else .4, k); n = len(Q); Q[..., 0] = .5 + Q[..., 0] * (1 if side == "l" else -1); held = f.on_skin(Q); s = np.linspace(0, 1, k); lift = (.00004 + .00062 * np.sin(np.pi * s ** .72) * r.uniform(.5, 1.35, n)[:, None] + .00022 * s); P = f.at(f.V, held) + f.at(f.N, held) * lift[..., None]; D = {m: f.at(f.moved[m], held) for m in NAMES}; old = r.random(n) < look.get("brow", {}).get("grey", 0.); return [hairs(P[g], {m: d[g] for m, d in D.items()}, 5.2e-5 * thick[g], taper=(1., 1., .75, .25)) for g in (~old, old) if g.any()]
def beard_map(a, v, look):
    """Where a beard grows in the picture of the face: a = distance from the middle, v = height. 0..1."""
    top = np.interp(a, (0, .098, .112, .135, .165, .22, .28, .33, .36, .375), (.536, .528, .505, .470, .452, .456, .500, .565, .640, .700)); m = ss(v, top + .010, top - .014) * ss(v, .150, .205) * ss(a, .385, .368); bare = bell(np.maximum(np.abs(a - .062) - .016, 0) / .012) * bell((v - .335) / .022); return m * (1 - .55 * bare) * (1 - .30 * bell(a / .012) * (v > .50))
def beard(f, look, r, chart):
    """A short beard, hair by hair."""
    b = look["beard"]; n = int(b.get("many", 5200) * (1 if LEVEL[0] == 0 else .35)); q = r.uniform((0, .15), (1, .70), (n * 9, 2)); a = np.abs(q[:, 0] - .5); d = beard_map(a, q[:, 1], look); lip = f.lip_distance(q[:, 0], q[:, 1]); d *= ss(lip, -.9, -2.2); w = chart.map[(q[:, 1] * chart.size).astype(int), (q[:, 0] * chart.size).astype(int)]; area = w[:, 3] * w[:, 5]; d *= area / 209 ** 2 * b.get("cheek", 1.) ** ss(a, .12, .2); q = q[r.random(len(q)) < d.clip(0, 1)][:n]; n = len(q); a = np.abs(q[:, 0] - .5); mm = f.mm; tache = ss(q[:, 1], .490, .505) * ss(a, .125, .11); side = np.sign(q[:, 0] - .5); x = side * (.25 + 1.3 * tache * np.minimum(1, a / .03) + .25 * r.normal(0, 1, n)); d = unit(np.column_stack([x, -np.ones(n) + .2 * r.normal(0, 1, n)])); L = b.get("long", 4.5) * r.uniform(.55, 1.1, n) * (1 - .25 * tache); k = 4 if LEVEL[0] == 0 else 3; s = np.linspace(0, 1, k); Q = q[:, None] + d[:, None] * (s[None] * L[:, None] / mm)[..., None] * .82; held = f.on_skin(Q); P = f.at(f.V, held) + f.at(f.N, held) * (.00003 + L[:, None] / 1000 * .42 * np.sin(s * 1.9) * r.uniform(.6, 1.3, n)[:, None])[..., None]; return [hairs(P, {m: f.at(f.moved[m], held) for m in NAMES}, 4.4e-5 * r.uniform(.75, 1.15, n), taper=(1., .95, .6, .3))]

def ribbons(P, N, wide, D=None):
    """Very fine hairs as narrow strips that end in a point. P = hairs x points x 3 from root to tip, N = the skin below them, wide = metres."""
    n, k = P.shape[:2]; d = unit(P[:, -1] - P[:, 0]); s = unit(np.cross(d, N))[:, None] * (np.broadcast_to(np.asarray(wide, float), n)[:, None, None] / 2) * np.linspace(1, .55, k - 1)[None, :, None]; V = np.concatenate([np.stack([P[:, :-1] - s, P[:, :-1] + s], 2).reshape(n, -1, 3), P[:, -1:]], 1); m = V.shape[1]; T = [x for j in range(k - 2) for x in ((2 * j, 2 * j + 1, 2 * j + 3), (2 * j, 2 * j + 3, 2 * j + 2))] + [(m - 3, m - 2, m - 1)]; T = (np.array(T)[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3); u = np.column_stack([np.r_[np.tile((0., 1.), k - 1), .5], np.r_[np.repeat(np.linspace(0, 1, k)[:-1], 2), 1.]]); along = np.r_[np.repeat(np.arange(k - 1), 2), k - 1]
    return V.reshape(-1, 3), T, np.tile(u, (n, 1))[T], {e: q[:, along].reshape(-1, 3) for e, q in (D or {}).items()}
def spread_out(f, chart, r, n, dense, least=0.):
    """n places in the picture of the face, as many per square millimetre as dense(a, v, maps) says (0..1)."""
    out, have = [], 0
    for _ in range(40):
        q = r.random((n * 6, 2)); w = chart.map[(q[:, 1] * chart.size).astype(int), (q[:, 0] * chart.size).astype(int)]; on = chart.on[(q[:, 1] * chart.size).astype(int), (q[:, 0] * chart.size).astype(int)]; k = dict(zip(chart.names, w.T)); area = k["a"] * k["r"] / 209 ** 2; d = dense(np.abs(q[:, 0] - .5), q[:, 1], k, q) * area * on; q = q[(r.random(len(q)) < d / 1.6) & (d > least)]; out.append(q); have += len(q)
        if have >= n: break
    return np.concatenate(out)[:n]
def combed(f, q, way, L, stand, k, r, bend=.6):
    """Hairs that start at places in the picture of the face and lie along `way` there: points in space from root to tip, and the same for every expression. L in millimetres, stand = how steeply they rise (0..1)."""
    s = np.linspace(0, 1, k); Q = q[:, None] + unit(way)[:, None] * (s[None] * (L * np.sqrt(1 - stand ** 2))[:, None] / f.mm)[..., None]; held = f.on_skin(Q); up = (L * stand)[:, None] / 1000 * (s + bend * s * (1 - s)); P = f.at(f.V, held) + f.at(f.N, held) * (up + 2e-5)[..., None]; first = (held[0][:, 0], held[1][:, 0]); N, D = unit(f.at(f.N, first)), {m: f.at(f.moved[m], held) for m in NAMES}
    lost = np.linalg.norm(np.diff(P, axis=1), axis=2).max(1) * 1000 > 1.5 * L / (len(s) - 1) + 1.5  # the tip fell beside the picture and landed elsewhere on the head: such a hair stands straight up
    P[lost] = P[lost, :1] + N[lost, None] * (L[lost, None] * s * .0004)[..., None]
    for d in D.values(): d[lost] = d[lost, :1]
    return P, N, D
def down(f, look, r, chart):
    """The short, thin, pale hairs that stand all over a face, on the neck, and on the ears."""
    def dense(a, v, k, q):
        lip = f.lip_distance(q[:, 0], q[:, 1]); hl = scalp(k["x"], k["y"], k["z"], f.group, look.get("recede", 0.)); ear = a > .387; d = .42 + .95 * bell((a - .28) / .10) * bell((v - .50) / .20) + .7 * ss(a, .13, .10) * bell((v - .525) / .03) + .5 * ss(a, .18, .30) * ss(v, .76, .86) + .5 * ear - .33 * bell(a / .07) * bell((v - .60) / .06); return d.clip(0, 1.6) * ss(lip, -1.0, -2.2) * ss(k["lid"], 2.6, 5.) * ss(k["ao"], .30, .55) * np.where(ear & (v < .72), 1, ss(hl, -1., -4.))
    n = int(look.get("down", 1.) * 13000); q = spread_out(f, chart, r, n, dense); n = len(q); a, v = np.abs(q[:, 0] - .5), q[:, 1]; side = np.sign(q[:, 0] - .5); high = ss(v, .78, .86); way = np.column_stack([side * (.45 + .75 * high), -1 + 1.25 * high]) + r.normal(0, .22, (n, 2)); jaw = bell((a - .31) / .07) * bell((v - .52) / .16); L = r.gamma(6., 1 / 6., n) * (1.35 + .9 * jaw + .7 * (a > .387)); L = L.clip(.5, 4.2); up, out = r.uniform(.30, .72, n), []
    for k, w in (2, L < 1.9), (3, L >= 1.9): P, N, D = combed(f, q[w], way[w], L[w], up[w], k, r); out.append(ribbons(P, N, r.uniform(2.6e-5, 4.0e-5, len(P)), D))
    return out
def stubble(f, look, r, chart):
    """What a shaved or a very young beard leaves: short dark hairs, most of them on the upper lip and the chin."""
    b = look.get("stubble", {}); grow, thin = b.get("long", .55), b.get("cheeks", .16)
    def dense(a, v, k, q): lip = f.lip_distance(q[:, 0], q[:, 1]); tache = ss(v, .492, .505) * ss(a, .128, .112); chin = bell(a / .075) * bell((v - .285) / .055); return beard_map(a, v, look) * ss(lip, -.9, -2.) * np.maximum(np.maximum(tache * ss(v, .532, .518), .8 * chin), thin) * ss(k["ao"], .45, .7)
    n = int(b.get("many", 1900) * look.get("shadow", 0.) * (1 if LEVEL[0] == 0 else .4)); q = spread_out(f, chart, r, n, dense); n = len(q); a, v = np.abs(q[:, 0] - .5), q[:, 1]; side = np.sign(q[:, 0] - .5); tache = ss(v, .490, .505) * ss(a, .128, .112); way = np.column_stack([side * (.2 + 1.1 * tache * np.minimum(1, a / .03)), -np.ones(n)]) + r.normal(0, .30, (n, 2)); L = r.gamma(5., 1 / 5., n).clip(.4, 2.2) * grow * (1 + b.get("tache", 1.1) * tache); P, N, D = combed(f, q, way, L, r.uniform(.40, .85, n), 3, r); return [ribbons(P, N, r.uniform(5.0e-5, 8.0e-5, n), D)]
def nostrils(f, look, r):
    """A few hairs inside the nose."""
    out = []; n = int(look.get("nose_hair", 1.) * 34)
    for i in (31, 35):
        mid = (f.W[MARK[33]] + f.W[MARK[i]]) / 2 + np.array((0, -.0018, .0005)) * f.s; P, N, T_, B = [], [], [], []
        for _ in range(n * 30):
            if len(P) >= n: break
            o = mid + np.array((r.normal(0, .0021), r.normal(0, .0021), -.006)); d = unit(np.array((r.normal(0, .35), r.normal(.30, .35), 1.))); hit, nn, t, far = f.tree.ray_cast(Vector(o), Vector(d), .03)
            if hit is None or t >= len(f.T) or far < .0085: continue
            hit, nn = np.array(hit), np.array(nn); go = unit((mid + np.array((0, 0, -.0010)) - hit) * np.array((1, 1, 1.)) + r.normal(0, .0012, 3)); L = min(r.uniform(.0012, .0030), .62 * float(np.linalg.norm(mid - hit))); s = np.linspace(0, 1, 5)[:, None]; P.append(hit + go * L * s + np.array((0, 0, -1.)) * L * .28 * s ** 2); N.append(nn); T_.append(t); w = np.linalg.solve(f.V[f.T[t]].T + np.eye(3) * 1e-12, hit); B.append(w / w.sum())
        if P: P, t, w = np.array(P), np.array(T_), np.array(B); out.append(hairs(P, {m: np.repeat((f.moved[m][f.T[t]] * w[..., None]).sum(1)[:, None], 5, 1) for m in NAMES}, 3.0e-5 * r.uniform(.8, 1.2, len(P)), taper=(1., 1., .8, .3)))
    return out
def growth(f, look):
    """For every triangle of the skin: its area in square millimetres where a haircut may grow, else 0, and trim() there."""
    X = f.V[f.T].mean(1); A = np.linalg.norm(np.cross(f.V[f.T[:, 1]] - f.V[f.T[:, 0]], f.V[f.T[:, 2]] - f.V[f.T[:, 0]]), axis=1) * .5e6; ear = (f.TM == 0) & (np.abs(f.TU[..., 0].mean(1) - .5) > .385) & (f.TU[..., 1].mean(1) < .72); A = A * ~ear * (X[:, 2] > -.115); return A * ~look["under"](X) if "under" in look else A, trim(*(X.T * 1000), f.group, look)
def hidden_hair(f, look):
    """Is all the short hair below a cloth or a hat? Then there is less than a square centimetre left of it."""
    if "under" not in look: return False
    A, (_, dense, long) = growth(f, look); return bool((A * dense * ss(long, .22, .52)).sum() < 100)
def rooted(f, W, n, r, wild):
    """n places on the skin, chosen by the weights W of its triangles, with the direction away from the skin and the way the hair lies: from the crown outwards, a little askew."""
    t = r.choice(len(W), n, p=W / W.sum()); b = r.dirichlet((1, 1, 1), n)[..., None]; P = (f.V[f.T[t]] * b).sum(1); N = unit((f.N[f.T[t]] * b).sum(1)); flat = lambda g: unit(g - N * (g * N).sum(1, keepdims=True)); g = flat(P - SKULL[f.group] - np.array((.006, .055, .085))); return P, N, flat(g + .30 * np.cross(N, g) + r.normal(0, wild, (n, 3)))
def shorts(f, look, r):
    """Hair by hair: the edge of the hair and the closely cut sides, where one sees the skin between them."""
    A, (d, dense, long) = growth(f, look); W = A * (dense * ss(long, .80, .40) + .10 * bell((d + 2.5) / 3.)); n = int(min(W.sum() * look.get("per_mm2", 1.25), 26000) * (1 if LEVEL[0] == 0 else .3)); P, N, g = rooted(f, W, n, r, .30); _, _, long = trim(*(P.T * 1000), f.group, look); L = look.get("buzz", 5.5) / 1000 * long * r.gamma(8., 1 / 8., n).clip(.45, 1.7); up = np.clip(r.normal(.40 + .35 * (1 - long), .10, n), .15, .92); side = np.cross(N, g) * r.normal(0, .18, n)[:, None]; out = []
    for k, w in (3, L < .0016), (4, L >= .0016):
        if not w.any(): continue
        s = np.linspace(0, 1, k)[None, :, None]; l = L[w][:, None, None]; Q = P[w][:, None] + g[w][:, None] * l * s * np.sqrt(1 - up[w][:, None, None] ** 2) + N[w][:, None] * l * (up[w][:, None, None] * (1.25 * s - .25 * s * s) - .04 * (s == 0)) + side[w][:, None] * l * s * s; out.append(ribbons(Q, N[w], r.uniform(6.0e-5, 8.8e-5, w.sum()) * (1 if LEVEL[0] == 0 else 1.8)))
    return out

# ---------------------------------------------------------------- the painted face
def strokes(age, seed, look):
    """The lines of a face: (points, width, depth) with places as in the picture of the face, width and depth in millimetres. Half of them are drawn for one side and mirrored with small differences."""
    r = np.random.default_rng(seed); out = []; fresh = look.get("lines", 1.); k = lambda young, old: young * fresh + (old - young * fresh) * age ** 1.3
    def both(p, w, d):
        for s in (-1, 1): q = np.array(p, float) + r.normal(0, .0022 + .0016 * age, (len(p), 2)); q[:, 0] = .5 + s * q[:, 0]; out.append((curve(q, 26), w * r.uniform(.85, 1.15), d * r.uniform(.8, 1.2)))
    def one(p, w, d): q = np.array(p, float) + r.normal(0, .002 + .002 * age, (len(p), 2)); q[:, 0] += .5; out.append((curve(q, 40), w, d))
    both([(.080, .583), (.103, .545), (.126, .497), (.138, .455)], 2.0, k(.17, .85)); both([(.128, .428), (.139, .395), (.141, .355)], 1.6, k(.03, .60)); both([(.083, .697), (.110, .675), (.150, .665), (.192, .674)], 1.8, k(.17, .50)); both([(.098, .686), (.135, .679), (.175, .686), (.205, .703)], .9, k(.12, .34))
    for q, w, d in ([(.4735, .642), (.4750, .615), (.4725, .580), (.468, .548)], 1.5, .80), ([(.4615, .607), (.4630, .585), (.4605, .560), (.452, .541), (.437, .529), (.424, .524)], 1.7, -1.05), ([(.4615, .607), (.4600, .625), (.4530, .641)], 1.3, -.65), ([(.4600, .609), (.4480, .620), (.4320, .626), (.4200, .625)], 1.2, -.75), ([(.4500, .631), (.4380, .637), (.4260, .638)], 1.3, .75), ([(.4110, .607), (.4220, .595), (.4330, .580), (.4370, .566)], 1.2, -.60), ([(.4320, .528), (.4180, .5255)], 1.4, -.75), ([(.4040, .537), (.4080, .523)], 1.0, .75), ([(.3985, .583), (.3990, .564)], 1.6, -.80), ([(.398, .488), (.405, .474)], .9, .50): both(q, w, d * look.get("ear_relief", 1.))  # the ear: groove behind the rim, the inner ridge with its two branches, the hollow between them, the small humps around the opening, and the lobe
    both([(.3835, .600), (.3870, .565), (.3850, .528)], .8, k(.12, .45)); lid = look.get("crease", .8); both([(.092, .7345), (.112, .7475), (.142, .7535), (.176, .7510), (.206, .7395), (.222, .7285)], .95, .62 * lid) if lid else None; both([(.052, .6145), (.0665, .6030), (.0755, .5850), (.0735, .5660), (.0620, .5530)], 1.15, .50)
    if fresh * (1 - age) + age > .2:
        for j in range(3): both([(.105 + .01 * j, .660 - .010 * j), (.150, .648 - .011 * j), (.198 - .006 * j, .660 - .010 * j)], .7, k(.055, .20))
        for j in range(5): x = r.uniform(.105, .19); both([(x - .022, .7035 - .0045 * j - r.uniform(0, .003)), (x, .7000 - .0045 * j), (x + .022, .7035 - .0045 * j + r.uniform(0, .003))], .42, k(.050, .13))
        for a, l in ((-42, .055), (-22, .072), (-4, .080), (15, .070), (36, .055)): a = math.radians(a + r.normal(0, 4)); o = np.array((.214, .717)); q = [o + np.array((math.cos(a), math.sin(a))) * l * t + np.array((0, -.012 * t * t)) for t in (.27, .5, .75, r.uniform(.9, 1.1))]; both(q, 1.0 if age > .3 else .6, k(.055, .34) * r.uniform(.7, 1.1))
    if age > .15:
        for j in range(6): a = r.uniform(.20, .30); b = r.uniform(.50, .62); both([(a, b + .03), (a + .012, b), (a + .008, b - .035)], .7, k(0, .16))
    for j in range(5): v = .850 + .0245 * j + r.normal(0, .003); a, b = r.uniform(.13, .22), r.uniform(.13, .22); w = r.normal(0, .0035, 7); one([(-a + (a + b) * t, v + w[i] + .006 * math.sin(3.1 * t * math.pi)) for i, t in enumerate(np.linspace(0, 1, 7))], 1.5 if age > .3 else 1.0, k(.045, .55) * r.uniform(.6, 1.15))
    both([(.021, .772), (.022, .792), (.027, .822)], 1.3, k(.09, .60)); one([(-.034, .754), (-.012, .749), (.012, .749), (.034, .754)], 1.1, k(.03, .40))
    for v, w, d in ((.196, 1.5, .55), (.148, 1.7, .7), (.098, 1.5, .5)): one([(x, v - .016 * bell(x / .13) + .02 * abs(x) + r.normal(0, .002)) for x in np.linspace(-.27, .27, 9)], w, k(.62, 1.) * d * .5)
    if age > .5:
        for x in np.linspace(-.085, .085, 13): x += r.normal(0, .003); v = float(np.interp(abs(x), (0, .03, .076, .111), (.513, .513, .496, .455))); one([(x, v + .004), (x * 1.05, v + .018), (x * 1.09, v + r.uniform(.026, .036))], .55, k(0, .20)); v = float(np.interp(abs(x), (0, .056, .095), (.358, .364, .385))); one([(x, v - .003), (x * 1.04, v - .016), (x * 1.06, v - .026)], .55, k(0, .14))
    return out + [(curve(np.array(p), 40), w, d) for p, w, d in look.get("strokes", ())]
class Paint:
    """Paints one person. look: skin and hair (sRGB), age 0..1, and how much of beard shadow, freckles, pores, and so on."""
    def __init__(p, face, look): p.f, p.look, p.age = face, look, look.get("age", 0.); p.tone = linear(hexa(look["skin"])).astype(F32); p.hair = linear(hexa(look["hair"])).astype(F32); p.dark = float(np.clip((-math.log(max(p.tone[1], 1e-3)) - .8) / 2.2, 0, 1)); p.seed = sum(map(ord, face.name)); p.group = face.group
    def zones(p, w, face=True):
        """Everything about a place that changes slowly: more or less of both dyes, large lines, lips, hair."""
        f, L, age = p.f, p.look, p.age; X = (w["x"], w["y"], w["z"]); a, v = (np.abs(w["u"] - .5), w["v"]) if face else (np.full(w["u"].shape, 9., F32), np.full(w["u"].shape, -9., F32)); G = lambda x, c, r: bell((x - c) / r); m, b = np.zeros(a.shape, F32), np.zeros(a.shape, F32); warm = (1 - .70 * p.dark) * L.get("blush", 1.)
        cheek, tip, wing, ear = G(a, .195, .085) * G(v, .612, .075), G(a, 0, .042) * G(v, .600, .045), G(a, .062, .024) * G(v, .568, .030), ss(a, .372, .392) * ss(v, .44, .47) * ss(v, .72, .69); fore = ss(v, .80, .88) * ss(a, .42, .30); upper, lower = G(a, .150, .066) * G(v, .744, .021), G(a, .142, .062) * G(v, .692, .020); inner = G(a, .088, .022) * G(v, .716, .024); chin = G(a, 0, .062) * G(v, .312, .045); neck = ss(X[2], -104., -132.); nape = ss(X[1], 62., 100.) * ss(X[2], -40., -90.)
        shade = L.get("lids", .7) + .5 * p.dark; b += (.17 * cheek + .26 * tip + .24 * wing + .19 * ear - .06 * fore + .15 * upper + .14 * lower + .16 * inner + .08 * chin) * warm; m += .07 * fore + (.24 * upper + .22 * lower + .20 * inner) * shade + .05 * neck + .16 * nape + .05 * tip + .07 * wing - .05 * cheek
        lip = f.lip_distance(w["u"], w["v"]) if face else np.full(a.shape, -50., F32); near = np.exp(np.minimum(lip, 0) / 7.) * (lip > -40); m += (.10 + .12 * p.dark) * near; lips = ss(lip, -.55, .85); up = lips * ss(v, .425, .445); C = L.get("lips", (.10, .42)); m += lips * C[0] + up * .12; b += lips * C[1]; roll = bell((lip + 1.1) / .7); m -= .07 * roll; b -= .05 * roll
        # large lines and folds, in millimetres
        h = np.zeros(a.shape, F32)
        if face:
            for q, wide, deep in p.lines:
                r = wide * 4.5 / f.mm; d, s = to_line(w["u"], w["v"], q, r); t = d * F32(f.mm / wide)
                if d.min() < 5: h += F32(deep) * np.where(t < 4.5, (.30 * bell((t - 1.9) / .95) - bell(t)) * np.sin(np.pi * np.clip(s * .94 + .03, 0, 1)) ** .7, 0)
        fold = np.clip(-h / .5, 0, 1); m += .22 * fold ** 1.7; b += .04 * fold * warm
        stub = beard_map(a, v, L) * ss(lip, -.5, -2.4) if face else np.zeros(a.shape, F32); _, dense, long = trim(*X, p.group, L); dense = dense * (1 - ear) * (ss(lip, -30, -40) if face else 1); hair, crop = dense * long, dense * (1 - long)
        brow = np.zeros(a.shape, F32)
        if face: line, half = brow_shape(L); d, s = to_line(a, v, line, .04); hw = np.interp(s, np.linspace(0, 1, 60), half); brow = ss(d * F32(f.mm) / np.maximum(hw, .3), 1.18, .35) * ss(s, 0., .10) * (1 - .88 * ss(s, .58, 1.)) * ss(s, 1., .97) * (d < 5) * L.get("brow", {}).get("shade", .8) * min(1.15, L.get("brow", {}).get("many", 1.))
        pore = .34 + .85 * cheek + 1.05 * tip + 1.0 * wing + .85 * G(a, .05, .04) * G(v, .63, .05) + .30 * fore + .42 * chin - .30 * (upper + lower) - .2 * neck; oil = G(a, 0, .055) * G(v, .66, .12) + .7 * fore + .5 * chin + .4 * wing
        return m, b, h, lip.clip(-30, 30), np.clip(pore, 0, 2), np.clip(oil, 0, 1.2), hair.astype(F32), stub.astype(F32), brow.astype(F32), (upper + lower).astype(F32), cheek.astype(F32), crop.astype(F32)
    def picture(p, tile, size):
        """Colour (sRGB), normals, and occlusion, roughness, metal for one of the two pictures of the skin."""
        f, L, age, c = p.f, p.look, p.age, p.f.chart[tile]; n = min(size, 4096) if tile == 0 else min(size, 2048); n = max(1024, n // (2 if size >= 4096 else 1)); p.lines = strokes(age, p.seed, L) if tile == 0 else []; Z = by_rows(n, lambda r0, r1: [np.stack(p.zones(c.rows(n, r0, r1), tile == 0), -1).astype(F32)])[0]
        if tile == 0: low = Z[..., 2].copy(); k = int(1.2 / f.mm * n) + 1; g = bell(np.arange(-3 * k, 3 * k + 1) / (1.41 * k)); g = (g / g.sum()).astype(F32); low = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3 * k, mode="edge"), g, "valid"), 0, low); low = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3 * k, mode="edge"), g, "valid"), 1, low).astype(F32); Z[..., 2] -= low; p.low = low
        fr, po, st, warm = L.get("freckles", .3), L.get("pores", 1.), L.get("shadow", 0.), (1 - .70 * p.dark) * L.get("blush", 1.); light = float(ss(p.hair.mean(), .06, .22)); hairy = mix(p.hair, p.tone * F32(.20) + p.hair * F32(.18), F32(light)); grey = np.array(L.get("shadow_dye", (.26, .21, .13)), F32)
        def rows(r0, r1):
            w = c.rows(size, r0, r1, 1); X = (w["x"], w["y"], w["z"]); m, b, h, lip, pore, oil, hair, stub, brow, lids, cheek, crop = (sampled(Z, size, r0, r1, 1)[..., k] for k in range(Z.shape[-1])); pore = pore * F32(po); lid = w["lid"]; ao = w["ao"]; lips = ss(lip, -.4, .9)
            big, mid, small = noise3(X, 11., p.seed % 97, 2), noise3(X, 3.6, 2, 2), noise3(X, 1.15, 3, 2); m = m + .085 * big + .085 * mid + .075 * small + .05 * p.age * noise3(X, 6., 12, 3); b = b + (.10 * noise3(X, 15., 13, 2) + .09 * noise3(X, 4.6, 14, 2) + .05 * noise3(X, 1.6, 15, 2)) * warm * (1 + .6 * cheek)
            # pores, the net of fine furrows between them, and the gentle bumps of the flesh
            q = (X[0], X[1], X[2] * F32(.82)); f1, f2, r1, r2 = cells3(q, 1.06, 4); hole = (r1 > .26) * (.45 + .75 * r2); pit = hole * bell(f1 / (.105 + .085 * r2)) * np.minimum(pore, 1.7); g1, g2, r3, _ = cells3((X[0], X[1], X[2] * F32(1.22)), .66, 5); net = bell((g2 - g1) / .085); k1, k2, _, _ = cells3(X, .33, 6); fine = bell((k2 - k1) / .06); soft = 1 - .75 * lips; skin_ = ss(lid, .7, 2.2)
            rise = (.055 * noise3(X, 4.4, 8, 1) + .046 * noise3(X, 1.9, 9, 2) * (.45 + pore)) * soft - (.105 * pit + (.026 + .008 * age) * net * (.6 + .4 * pore) + .008 * fine) * soft * skin_ + .006 * noise3(X, .22, 10, 2)
            # the thin lines of the lids run around the eye
            ring = noise3((lid * F32(1.0), X[0] * F32(.10), X[2] * F32(.05)), .95, 16, 2); rise = rise - (.030 + .085 * age) * lids * ss(np.abs(ring), .16, 0) * skin_
            if age > .3: s1 = np.abs(noise3((X[0] * F32(.42) + X[2] * F32(.55), X[1] * F32(.42), X[2] * F32(.42) - X[0] * F32(.55)), 1.25, 17, 2)); s2 = np.abs(noise3((X[0] * F32(.42) - X[2] * F32(.55), X[1] * F32(.42), X[2] * F32(.42) + X[0] * F32(.55)), 1.5, 18, 2)); rise = rise - .055 * (age - .3) * (ss(s1, .13, 0) + ss(s2, .11, 0)) * soft * skin_ * (.6 + .6 * cheek)
            # lips: creases from the mouth outwards
            x = w["u"] * F32(f.mm); y = w["v"] * F32(f.mm); crease = np.abs(noise3((x + .5 * noise3((x, y, y * 0), 3., 19), y * F32(.13), y * 0), 1.25, 20, 2)); thin = np.abs(noise3((x, y * F32(.16), y * 0 + 5), .55, 21, 2)); groove = lips * ss(lip, 0, 1.6); rise = rise - groove * (.075 * ss(crease, .22, 0) + .028 * ss(thin, .25, 0)) + groove * .02 * noise3(X, .8, 22, 2)
            # moles, freckles, and the roots of the hair
            e1, _, r4, r5 = cells3(X, 16., 23, second=False); rad = .35 + .75 * r5 ** 2; mole = (r4 < L.get("moles", .09)) * ss(e1 + .08 * small, rad, rad * .62) * (1 - lips) * skin_; e2, _, r6, r7 = cells3(X, 3.3, 24, second=False); freck = (r6 < .30 * fr * (.35 + .9 * cheek)) * bell(e2 / (.28 + .30 * r7)) * (1 - lips); m = m + 1.15 * mole + .24 * freck; rise = rise + .06 * mole
            if age > .5: e3, _, r8, r9 = cells3(X, 11., 25, second=False); m = m + (age - .4) * .55 * (r8 < .20) * ss(e3 + .5 * mid + .3 * small, 1.2 + 2.6 * r9, .5) * (1 - lips)
            root = np.zeros(m.shape, F32)
            if st or max(hair.max(), stub.max(), crop.max()) > .01: d1, _, r10, r11 = cells3(X, .62, 26, second=False); root = bell(d1 / (.075 + .04 * r11)) * (r10 > .15)
            cave = np.clip(-(rise + F32(.22) * h) / .085, 0, 1.6); m = m + .15 * cave * soft + .30 * pit * soft + .05 * net * soft + .10 * ss(rise, .02, .12) * -soft; b = b + (.12 * cave + .12 * pit) * warm; edge = ss(lid, 1.05, .30); mid_ = ss(lid, 2.3, 1.1) - edge; b = b + .42 * edge + .16 * mid_; m = m - .16 * edge * (1 - .5 * p.dark) + .22 * mid_ + 1.05 * L.get("lash_line", 1.) * bell((lid - 1.55) / .62)
            shut = 1 - ao; b = b + .28 * shut * warm; m = m + .30 * shut; C = dyed(p.tone, m, b); C = C * np.exp(-grey * ((stub * st + crop * F32(1.5 - light)) * (.45 + 3.6 * root))[..., None]); streak = noise3((X[0] * F32(.35), X[1] * F32(.35), X[2]), .5, 27, 2); thick = np.clip(hair + .40 * hair * (1 - hair) * (streak + .5 * small), 0, 1); k = np.clip(ss(thick, .12, .95) ** 1.15 * .95 + .50 * root * ss(thick, .03, .35) * ss(thick, 1., .5), 0, .975); C = mix(C, hairy, k.astype(F32)); k = np.clip(brow * (.40 + .30 * streak + .12 * small), 0, .8); C = mix(C, p.brow_colour, k.astype(F32)); C = C * (1 - .55 * ss(shut, .35, 1.)[..., None] * np.array((.55, .9, 1.), F32))
            rough = L.get("rough", .57) - .135 * np.minimum(oil, 1) - .10 * lips + .05 * mid + .035 * small + .10 * np.minimum(pit, 1) + .03 * net + .30 * hair - .02 * lids; rough = rough - .06 * lips * ss(lip, 1.5, 4.) + L.get("dry", 0.) * (1 - lips); wet = ss(lid, 1.35, .35); rough = mix(rough, F32(.16), wet); N = c.tilt(rise + h, w, size); cut = (slice(1, -1), slice(1, -1)); return srgb(np.clip(C[cut], 0, 1)).astype(F32), N.astype(F32), np.dstack([np.clip(ao[cut].clip(0, 1) ** .9 * (1 - .22 * np.minimum(cave[cut], 1)), 0, 1), np.clip(rough[cut], .08, 1), np.zeros(ao[cut].shape, F32)]).astype(F32)
        p.brow_colour = linear(hexa(L.get("brow", {}).get("color", L["hair"]))).astype(F32); return by_rows(size, rows, 48)
    def eye(p, size):
        """Iris and white of the eye: colour, normals of the iris, occlusion and roughness, and normals of the wet surface, which has the bulge of the cornea."""
        f, L, age = p.f, p.look, p.age; top, low, _ = f.lids(); dark, light = (linear(hexa(c)).astype(F32) for c in L.get("iris", ("#150b07", "#54301a"))); white = linear(hexa(L.get("white", "#cdc2b8"))).astype(F32); q = np.array([(r, z) for r, z in [(0, 14.28), (.95, 14.28), (PUPIL - .1, 14.30), (PUPIL + .15, 14.44), (2.7, 14.54), (3.6, 14.66), (4.6, 14.82), (5.3, 14.96), (IRIS, 15.08), (5.97, 15.23)]] + [(float(shell(a)) * math.sin(math.radians(a)), float(shell(a)) * math.cos(math.radians(a))) for a in (RIM_AT, RIM_AT + 3)]); t = np.diff(q, axis=0); n = unit(np.column_stack([-t[:, 1], t[:, 0]])); n = unit(np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]])); base = np.degrees(np.arctan2(n[:, 0], n[:, 1])); base[0] = 0; a = _a[:320]; R = _shell[:320] * np.sin(np.radians(a)); H = _shell[:320] * np.cos(np.radians(a)); dome = np.degrees(np.arctan2(-np.gradient(H), np.gradient(R))); per = size * .25 / RIM  # pixels per millimetre in the iris
        def rows(r0, r1):
            gx, gy = ((np.arange(-1, size + 1) + .5) / size * 2 - 1).astype(F32), ((np.arange(r0 - 1, r1 + 1) + .5) / size * 2 - 1).astype(F32); X, Y = np.meshgrid(gx, gy); k = np.maximum(np.hypot(X, Y), 1e-6); C, S = X / k, Y / k; rho = k * F32(2 * RIM); P = (X * 25, Y * 25, X * 0); ring = lambda n, z, seed, o=1: noise3((C * F32(n / 6.283), S * F32(n / 6.283), rho * F32(z) + F32(seed)), 1., seed, o)
            bend = .10 * ring(9, .45, 41, 2); C, S = C - S * bend, S + C * bend; f1, f2, f3 = 1 - np.abs(ring(64, .34, 42, 2)) * 1.9, 1 - np.abs(ring(150, .42, 43, 2)) * 1.8, 1 - np.abs(ring(330, .5, 44)) * 1.7; fib = np.clip(.46 * f1 + .34 * f2 + .20 * f3, 0, 1); t = (rho - F32(PUPIL)) / F32(IRIS - PUPIL); tc = .33 + .045 * ring(14, .1, 45, 2); lace = bell((t - tc) / .055); out = ss(t, tc - .02, tc + .05); c1, _, r1_, r2_ = cells3((C * F32(26 / 6.283), S * F32(26 / 6.283), rho * F32(.62)), 1., 46, second=False); gap = (r1_ < .34) * ss(c1, .46, .24) * ss(t, tc - .02, tc + .05) * ss(t, .86, .66); fold = bell((np.sin(t * 26 + 1.6 * ring(10, .2, 47)) - 1) / .35) * ss(t, .55, .8) * ss(t, 1., .92)
            h = .085 * fib + .055 * lace * (.6 + .4 * f1) - .10 * gap - .028 * fold; g = np.clip(.12 + .80 * fib ** 1.7 * (.55 + .45 * out) + .34 * lace - .55 * gap, 0, 1.15); g = g * (.78 + .30 * bell((t - .28) / .28)); C_ = mix(dark, light, np.clip(g, 0, 1).astype(F32)); ruff = bell((t + .015) / .045); C_ = C_ * (1 - .62 * ruff[..., None]); C_ = C_ * (1 - .74 * ss(t + .03 * ring(40, .1, 48), .70, 1.02)[..., None]); far = ss(k, .5, .95); pink = np.array((.80, .36, .30), F32); w_ = white * np.exp(-.10 * noise3(P, 6., 49, 2))[..., None]; v1 = np.abs(noise3((X * 22 + 1.6 * noise3(P, 3., 50, 2), Y * 34 + 1.6 * noise3(P, 3., 51, 2), X * 0), 4.2, 52, 2)); v2 = np.abs(noise3((X * 22 + 1.0 * noise3(P, 1.4, 53, 2), Y * 34, X * 0 + 4), 1.9, 54, 2)); veins = (.78 * ss(v1, .034, .004) + .52 * ss(v2, .044, .006)) * (.16 + .84 * far) * (.6 + .5 * noise3(P, 5., 55)) * L.get("veins", 1.); w_ = mix(w_, pink * F32(.80), np.clip(veins, 0, .8).astype(F32)); w_ = mix(w_, pink, (.05 + .34 * far * np.abs(X) ** 1.5).astype(F32)); w_ = w_ * np.array((1, 1 - .05 * age, 1 - .16 * age), F32)
            soft = ss(rho + .10 * ring(26, .1, 56, 2), IRIS - .30, IRIS + .62); C_ = mix(C_, w_, soft.astype(F32)); halo = bell((rho - IRIS - .35) / .55); C_ = C_ * (1 - halo[..., None] * np.array((.26, .20, .14), F32)); C_ = mix(C_, np.array((.42, .44, .46), F32), (.55 * max(0, age - .6) / .4 * bell((rho - IRIS + .55) / .42)).astype(F32)); hole = ss(rho * (1 + .010 * ring(30, 0, 57)), PUPIL + .07, PUPIL - .07); C_ = C_ * (1 - hole[..., None]) + .0015; h = h * ss(rho, IRIS + .15, IRIS - .35) * (1 - hole); up, dn = sampled(top.astype(F32), size, r0, r1, 1), sampled(low.astype(F32), size, r0, r1, 1); shade = np.clip(1 - .62 * np.exp(-up / 2.3) - .26 * np.exp(-dn / 1.2), .15, 1); C_ = C_ * (1 - .80 * (1 - shade))[..., None] ** np.array((.8, 1., 1.05), F32)
            meat = ((X < -.72) & (Y < -.72)); lump = noise3((X * 25, Y * 25, X * 0), .9, 60, 2); C_ = np.where(meat[..., None], np.array((.50, .165, .125), F32) * np.exp(-np.stack([.10 * lump, .30 * lump, .26 * lump], -1)), C_); shade = np.where(meat, .8, shade); h = np.where(meat, .10 * lump, h)
            cut = (slice(1, -1), slice(1, -1)); d = h * F32(per / 2); nx, ny = d[1:-1, 2:] - d[1:-1, :-2], d[2:, 1:-1] - d[:-2, 1:-1]; nrm = lambda x, y: (lambda s: np.dstack([-x * s, -y * s, s]))(1 / np.sqrt(1 + x * x + y * y)); fine = .020 * noise3((X * 25, Y * 25, X * 0), 1.7, 58, 2) + .010 * noise3((X * 25, Y * 25, X * 0), .6, 59, 2); fine = np.where(meat, .22 * lump, fine * ss(rho, IRIS + .2, IRIS + 1.4)) * F32(per / 2 * .55); wx, wy = fine[1:-1, 2:] - fine[1:-1, :-2], fine[2:, 1:-1] - fine[:-2, 1:-1]; r_ = rho[cut]; tilt = np.radians(np.where(r_ < RIM + .6, np.interp(r_, R, dome) - np.interp(r_, q[:, 0], base), 0) * ss(r_, RIM + .5, RIM)); X_, Y_ = X[cut] / k[cut], Y[cut] / k[cut]; coat = unit(np.dstack([np.sin(tilt) * X_ - wx, np.sin(tilt) * Y_ - wy, np.cos(tilt)])).astype(F32); return srgb(np.clip(C_[cut], 0, 1)).astype(F32), nrm(nx + .5 * wx, ny + .5 * wy).astype(F32), np.dstack([shade[cut], np.full(shade[cut].shape, .20, F32) + .10 * (1 - soft[cut]), np.zeros(shade[cut].shape, F32)]).astype(F32), coat
        return by_rows(size, rows, 64)
    def mouth(p, size, pieces):
        """Gums and tongue on the left, teeth on the right."""
        out = []
        for k, (V, T, U, _) in enumerate(pieces):
            key = np.column_stack([T.ravel(), np.round(U.reshape(-1, 2) * 20000)]).astype(int); q, first, tri = np.unique(key, axis=0, return_index=True, return_inverse=True); own = q[:, 0]; N = point_normals(V, T); back = ss(V[:, 1], V[:, 1].max() - .012, V[:, 1].min() + .012); c = Chart(tri.reshape(-1, 3), U.reshape(-1, 2)[first], V[own] * 1000, N[own], dict(back=back[own]), min(1024, size))
            def rows(r0, r1):
                w = c.rows(size, r0, r1, 1); X = (w["x"], w["y"], w["z"]); d = .22 + .78 * w["back"].clip(0, 1) ** 1.2; s = noise3(X, 5., 61, 2); t = noise3(X, 1.1, 62, 2)
                if k == 0: C = np.array((.46, .150, .125), F32) * np.exp(np.dstack([.05 * s, .22 * s + .08 * t, .20 * s + .08 * t])); h = .05 * noise3(X, 2.2, 63, 2) + .05 * ss(cells3(X, .75, 64, second=False)[0], .4, .1); rough = .30 + .05 * t
                else: C = np.array((.72, .64, .50), F32) * np.exp(np.dstack([.03 * s, .05 * s, .10 * s + .03 * t])) * np.array((1, 1 - .05 * p.age, 1 - .22 * p.age), F32); h = .012 * noise3((X[0] * 3, X[1], X[2] * F32(.5)), 1.2, 65, 2); rough = .20 + .04 * t
                cut = (slice(1, -1), slice(1, -1)); return srgb(np.clip((C * d[..., None])[cut], 0, 1)).astype(F32), c.tilt(h, w, size).astype(F32), np.dstack([d[cut], rough[cut], np.zeros(d[cut].shape, F32)]).astype(F32)
            out.append(by_rows(size, rows, 64))
        half = size // 2; return [np.concatenate([a[:, :half], b[:, half:]], 1) for a, b in zip(*out)]

# ---------------------------------------------------------------- short hair on cards
def atlas(size, colour, seed=3, cells=4, many=15, thick=.0125, bend=.10, long=(.30, .99), pepper=0.):
    """cells x cells bunches of hairs that grow from the lower edge; those in the lowest row have only a few hairs, for the edge of the hair. The hairs lean together in tufts, so that a bunch still looks like hair and not like a leaf where single hairs are too thin to be seen. Gives colour with coverage (sRGB, alpha) and normals."""
    r = np.random.default_rng(seed); n = size // cells; A, C, N = np.zeros((size, size), F32), np.full((size, size), .75, F32), np.zeros((size, size), F32); y = (np.arange(n) + .5) / n; x = (np.arange(n) + .5) / n
    for j in range(cells):
        for i in range(cells):
            a, c, h = np.zeros((n, n), F32), np.full((n, n), .75, F32), np.zeros((n, n), F32)
            few = many if j else 4; dark = r.permutation(few) < round(few * pepper); tufts = np.sort((np.arange(5) + r.uniform(.2, .8, 5)) / 5) * .84 + .08; bent = r.normal(0, bend, 5); tall = r.uniform(.72, 1., 5)
            for q in range(few): k = int(r.integers(5)); x0 = tufts[k] + r.uniform(-.085, .085); lean, curl, L, tint, w0 = (tufts[k] - x0) * .72 + r.normal(0, .018), bent[k] + r.normal(0, .025), r.uniform(*long) * tall[k], r.uniform(.7, 1.15) * (.42 if dark[q] else 1.), thick * r.uniform(.8, 1.2); t = y / L; mid = x0 + lean * t + curl * t * t; w = w0 * np.clip(1.02 - t ** 2.2, 0, 1) + .25 / n * (t < 1); d = (x[None] - mid[:, None]) / np.maximum(w, 1e-5)[:, None]; on = np.clip((1 - np.abs(d)) * np.maximum(w, 1e-5)[:, None] * n + .5, 0, 1) * (t < 1)[:, None]; over = on > .3; a = np.maximum(a, on); c = np.where(over, tint * (.70 + .30 * np.minimum(t * 2.2, 1))[:, None], c); h = np.where(over, d.clip(-1, 1), h)
            s = (slice(j * n, j * n + n), slice(i * n, i * n + n)); A[s], C[s], N[s] = a, c, h
    col = np.clip(np.asarray(colour, F32) * C[..., None], 0, 1); nx = N * .75; return np.dstack([srgb(col), A]).astype(F32), np.dstack([nx, np.zeros_like(nx), np.sqrt(1 - nx * nx)]).astype(F32)
def cards(P, N, G, wide, long, stand, r, cells=4, few=None):
    """A card for every root: P = places, N = directions away from the skin, G = the way the hair lies. The cards are lit like the head below them."""
    n = len(P); d = unit(G * np.sqrt(1 - stand[:, None] ** 2) + N * stand[:, None]); s = unit(np.cross(d, N)); w, l = (np.broadcast_to(np.asarray(x, float), n)[:, None] for x in (wide, long)); a = P - N * np.minimum(.0003, l * .1); q = np.stack([a - s * w / 2, a + s * w / 2, a + s * w / 2 + d * l, a - s * w / 2 + d * l], 1); up = unit(np.cross(s, d)); V = q.reshape(-1, 3); c = r.integers(cells, cells * cells, n) if few is None else np.where(few, r.integers(0, cells, n), r.integers(cells, cells * cells, n)); u0, v0 = (c % cells) / cells, (c // cells) / cells; k = 1 / cells; e = .004; uv = np.stack([np.column_stack([u0 + e, v0 + e]), np.column_stack([u0 + k - e, v0 + e]), np.column_stack([u0 + k - e, v0 + k - e]), np.column_stack([u0 + e, v0 + k - e])], 1)
    T = (np.array([(0, 1, 2), (0, 2, 3)])[None] + np.arange(n)[:, None, None] * 4).reshape(-1, 3); normal = unit(N * .8 + up * .35); return V, T, uv.reshape(-1, 2)[T], np.repeat(normal, 4, 0)
def buzz(f, look, r):
    """Hair of a few millimetres: bunches of it on cards, all over the scalp where it is long enough."""
    A, (_, dense, long) = growth(f, {k: v for k, v in look.items() if k != "under"}); W = A * dense * ss(long, .22, .52); whole = W.sum(); W = W * ~look["under"](f.V[f.T].mean(1)) if "under" in look else W; n = int(look.get("cards", 20000) * (1 if LEVEL[0] == 0 else .7) * W.sum() / whole); P, N, g = rooted(f, W, n, r, .17); _, dense, long = trim(*(P.T * 1000), f.group, look); return cards(P, N, g, look.get("bunch", .0036), look.get("buzz", 5.5) / 1000 * r.uniform(.8, 1.15, n) * long, np.clip(r.normal(.42, .06, n) + .25 * (1 - long), .25, .85), r, few=dense * long + r.normal(0, .10, n) < .52)

# ---------------------------------------------------------------- putting it together
SOFT = (3.6, 1.45, .80)  # in pale skin; head() shortens it for darker skin, where melanin swallows most of it. How far red, green, and blue light wander below the skin, in millimetres. GLB files have no standard way to say it, so it is noted in the extras of the materials; tools/hero/thin.py uses it for the photos
NECK = {"m": (0, .0203, -.0662), "f": (0, .0156, -.0686)}
def wet(m, normal, rough=.03):
    """A clear coat with directions of its own: the film of tears."""
    b, N, link = m.node_tree.nodes["Principled BSDF"], m.node_tree.nodes, m.node_tree.links.new; b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 1., rough; im = save(f"{m.name}_coat_normal", normal * .5 + .5); im.colorspace_settings.name = "Non-Color"; t, q = N.new("ShaderNodeTexImage"), N.new("ShaderNodeNormalMap"); t.image = im; link(t.outputs[0], q.inputs[1]); link(q.outputs[0], b.inputs["Coat Normal"])
def cut_out(m, limit=.2):
    """Hair is either there or not, so nothing has to be sorted. The limit is low, because hairs are thinner than a pixel from two steps away: with .5 they would all vanish there."""
    b, N, link = m.node_tree.nodes["Principled BSDF"], m.node_tree.nodes, m.node_tree.links.new; l = b.inputs["Alpha"].links[0]; s = l.from_socket; m.node_tree.links.remove(l); q = N.new("ShaderNodeMath"); q.operation, q.inputs[1].default_value = "GREATER_THAN", limit; link(s, q.inputs[0]); link(q.outputs[0], b.inputs["Alpha"]); m.surface_render_method = "DITHERED"
def plain(name, colour, rough=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*map(float, colour), 1.), rough; m.use_backface_culling = True; return m
def head(name, group, look, neck=None, face=None):
    """Builds and paints one head. Gives the skeleton and its meshes. With a neck (folk.Neck) the head sits on a body: then the skeleton is left to the body. face = whose face it is, if not that of `name`."""
    size = 1024 * SHARP; look = {"man": group == "m", "rest": {"smile": .10}, **look}; f = Face(face or name, group, look.get("sculpt", ()), look.get("ears", .72), neck, look["rest"]); f.charts(min(2048, size)); p = Paint(f, look); r = np.random.default_rng(p.seed); mats = {}; say = lambda *a: print("HEAD", *a, flush=True)
    c, n, o = p.picture(0, size); mats["skin_face"] = skin("skin_face", c, n, o); del c, n, o; c, n, o = p.picture(1, max(512, size // 2)); mats["skin_head"] = skin("skin_head", c, n, o); del c, n, o; say("skin painted")
    if neck: c, n, o = p.picture(2, max(512, size // 2)); mats["skin_bust"] = skin("skin_bust", c, n, o); del c, n, o
    for k in ("skin_face", "skin_head", "skin_bust")[:3 if neck else 2]: mats[k]["subsurface_mm"] = [float(x) * look.get("soft", .46 - .20 * p.dark) for x in SOFT]; mats[k].node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.4
    c, n, o, w = p.eye(max(512, size // 2)); mats["eye"] = skin("eye", c, n, o); wet(mats["eye"], w); mats["eye"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .12; pieces = f.mouth(); mats["mouth"] = skin("mouth", *p.mouth(max(512, size // 4), pieces)); say("eyes and mouth painted")
    k = p.f.TM == 0; uv = np.zeros((len(f.V), 2)); uv[f.T[k].ravel()] = f.TU[k].reshape(-1, 2); on = np.zeros(len(f.V), bool); on[f.T[k].ravel()] = True; q = (uv * len(p.low)).astype(int).clip(0, len(p.low) - 1); f.V = f.V + f.N * (p.low[q[:, 1], q[:, 0]] * on / 1000)[:, None]; f.N = point_normals(f.V, f.T)  # the wide folds become shape
    b = Bag()
    b.V.append(f.V); b.T.append(f.T); b.U.append(f.TU); b.M.append(f.TM); b.neck.append(f.neck); b.names = ["skin_face", "skin_head"]; b.n = len(f.V); b.D = {e: [(0, f.moved[e])] for e in NAMES}
    for s in "lr": b.add(*f.eyeball(s)[:3], "eye", f.eyeball(s)[3]); b.add(*f.flesh(s)[:3], "eye", {})
    for x in pieces: b.add(*x[:3], "mouth", x[3])
    mats["lashes"], mats["brows"] = plain("lashes", linear(hexa(look.get("lash_color", "#0c0908"))), .45), plain("brows", p.brow_colour * .9, .5)
    for s in "lr":
        for V, T, U, D in lashes(f, s, look, r): b.add(V, T, U, "lashes", D)
        for q, (V, T, U, D) in zip(("brows", "brows_grey"), brows(f, s, look, r)): b.add(V, T, U, q, D)
    if "brows_grey" in b.names: mats["brows_grey"] = plain("brows_grey", linear(hexa(look["brow"].get("grey_color", "#b8b3ab"))), .5)
    if LEVEL[0] == 0:
        mats["down"] = plain("down", mix(p.tone, linear(hexa(look.get("down_color", "#7a5a44"))).astype(F32), F32(.6)), .38); mats["down"].use_backface_culling = False
        for V, T, U, D in down(f, look, r, f.chart[0]): b.add(V, T, U, "down", D)
        for V, T, U, D in nostrils(f, look, r): b.add(V, T, U, "brows", D)
    if look.get("shadow", 0) > .2 and "beard" not in look:
        mats["stubble"] = plain("stubble", p.hair, .45); mats["stubble"].use_backface_culling = False
        for V, T, U, D in stubble(f, look, r, f.chart[0]): b.add(V, T, U, "stubble", D)
    if "beard" in look:
        mats["beard"] = plain("beard", linear(hexa(look["beard"].get("color", look["hair"]))), .5)
        for V, T, U, D in beard(f, look, r, f.chart[0]): b.add(V, T, U, "beard", D)
    origin, bones = (neck.eyes * -1, None) if neck else (f.origin, ("neck_01", "head"))
    if neck: neck.skin(b)
    o = b.object(name, mats, origin, bones)
    if hidden_hair(f, look): say("no hair shows"); return (p, b, [o]) if neck else (skeleton(group, [o]), [o])
    n = max(1024, min(2048, size // 4)); c, w = atlas(n, p.hair, pepper=look.get("pepper", .50 * float(ss(p.hair.mean(), .06, .22)))); mats["scalp_hair"] = skin("scalp_hair", c, w, None, True, True, .6); cut_out(mats["scalp_hair"])
    if p.hair.mean() > .10: mats["scalp_hair"].name = "scalp_hair_pale"  # light goes through it (tools/hero/thin.py)
    if HERO:  # thin hairs would vanish in small pictures, so none goes below 1K
        for x in ("scalp_hair_color", "scalp_hair_normal"):
            for k in range(1, len(PICTURES)):
                if n >> k < 1024: PICTURES[k][x] = PICTURES[k - 1][x]
    V, T, U, N = buzz(f, look, r); g = Bag(); g.add(V, T, U, "scalp_hair"); mats["fine_hair"] = plain("fine_hair", p.hair, .5); mats["fine_hair"].use_backface_culling = False; fine = shorts(f, look, r); N = np.concatenate([N] + [point_normals(V, T) for V, T, *_ in fine])
    for V, T, U, _ in fine: g.add(V, T, U, "fine_hair")
    h = g.object(f"{name}_buzz_cut", mats, origin, bones); h.data.normals_split_custom_set_from_vertices(N.astype(F32)); rig = None if neck else skeleton(group, [o, h]); say("built,", {m.name: int((np.array([x.material_index for x in y.data.polygons]) == i).sum()) for y in (o, h) for i, m in enumerate(y.data.materials)}); return (p, b, [o, h]) if neck else (rig, [o, h])
def skeleton(group, things):
    arm = bpy.data.armatures.new("Armature"); rig = bpy.data.objects.new("Armature", arm); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); n, h = arm.edit_bones.new("neck_01"), arm.edit_bones.new("head"); n.head, n.tail, h.head, h.tail = NECK[group], (0, 0, 0), (0, 0, 0), (0, 0, .2); h.parent = n; bpy.ops.object.mode_set(mode="OBJECT")
    for o in things: o.parent = rig; o.modifiers.new("Armature", "ARMATURE").object = rig
    return rig
def slim(file, hairy=("lashes", "brows", "beard", "down", "stubble"), moving=None):
    """Rewrites the numbers of a GLB without what nobody sees: expressions keep only the points they really move, hairs need no directions of their own for them, and shares and picture places take fewer bytes. moving = (body, names of clips): the movements that are added."""
    from pack import split
    j, data = split(file); A, B, blob, views, new = j["accessors"], j["bufferViews"], bytearray(), [], []; KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def raw(v, kind, count, at=0): v = B[v]; return np.frombuffer(data, KIND[kind], count, v.get("byteOffset", 0) + at)
    def read(i):
        a = A[i]; n, w = a["count"], WIDE[a["type"]]; out = raw(a["bufferView"], a["componentType"], n * w, a.get("byteOffset", 0)).reshape(n, w).copy() if "bufferView" in a else np.zeros((n, w), KIND[a["componentType"]])
        if "sparse" in a: s = a["sparse"]; out[raw(s["indices"]["bufferView"], s["indices"]["componentType"], s["count"], s["indices"].get("byteOffset", 0))] = raw(s["values"]["bufferView"], a["componentType"], s["count"] * w, s["values"].get("byteOffset", 0)).reshape(-1, w)
        return out
    def store(b, target=None): blob.extend(b"\0" * (-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({"target": target} if target else {}))); blob.extend(b); return len(views) - 1
    def keep(i, target=34962): a = dict(A[i]); a.pop("sparse", None); a.pop("byteOffset", None); a["bufferView"] = store(read(i).tobytes(), target); new.append(a); return len(new) - 1
    def packed(v, kind, w): v = np.pad(v, ((0, 0), (0, -v.shape[1] * v.itemsize % 4 // v.itemsize))); new.append(dict(bufferView=store(v.tobytes(), 34962), componentType=kind, normalized=True, count=len(v), type=w)); return len(new) - 1
    def moves(i, least):
        v = read(i); v[np.linalg.norm(v, axis=1) < least] = 0; at = np.flatnonzero(v.any(1)); n = len(v); a = dict(componentType=5126, count=n, type="VEC3", min=v.min(0).tolist(), max=v.max(0).tolist()); size = 2 if n < 65536 else 4
        if len(at) * (12 + size) < n * 12:
            if len(at): a["sparse"] = dict(count=len(at), indices=dict(bufferView=store(at.astype(np.uint16 if size == 2 else np.uint32).tobytes()), componentType=5123 if size == 2 else 5125), values=dict(bufferView=store(v[at].tobytes())))
            else: a["sparse"] = dict(count=1, indices=dict(bufferView=store(np.zeros(1, np.uint16).tobytes()), componentType=5123), values=dict(bufferView=store(np.zeros(3, np.float32).tobytes())))
        else: a["bufferView"] = store(v.tobytes(), 34962)
        new.append(a); return len(new) - 1
    for m in j["meshes"]:
        for p in m["primitives"]:
            k = j["materials"][p["material"]]; at = p["attributes"]; hair = k["name"] in hairy
            if "normalTexture" not in k: at.pop("TANGENT", None)
            for n in list(at):
                if n == "WEIGHTS_0": w = read(at[n]).astype(float); w = np.floor(w / np.maximum(w.sum(1, keepdims=True), 1e-9) * 255 + .5); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); at[n] = packed(w.astype(np.uint8), 5121, "VEC4")
                elif n == "COLOR_0" and A[at[n]]["componentType"] == 5123: c = np.round(read(at[n]) / 257.).astype(np.uint8); at[n] = packed(np.column_stack([c[:, :3], c[:, 3] if c.shape[1] > 3 else np.full(len(c), 255, np.uint8)]), 5121, "VEC4")
                elif n == "TEXCOORD_0" and (u := read(at[n])).min() >= 0 and u.max() <= 1: at[n] = packed(np.round(u * 65535).astype(np.uint16), 5123, "VEC2")
                else: at[n] = keep(at[n])
            p["indices"] = keep(p["indices"], 34963)
            for t in p.get("targets", []):
                t["POSITION"] = moves(t["POSITION"], 1.6e-4 if k["name"] == "down" else 6e-5)
                if "NORMAL" in t:
                    if hair: del t["NORMAL"]
                    else: t["NORMAL"] = moves(t["NORMAL"], .025)
    for s in j.get("skins", []): s["inverseBindMatrices"] = keep(s["inverseBindMatrices"], None)
    for im in j.get("images", []): v = B[im["bufferView"]]; im["bufferView"] = store(data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
    if moving:
        import gait
        body, clips = moving; rig, f = body.rig, body.frame; at = {n["name"]: i for i, n in enumerate(j["nodes"])}; j["animations"] = []
        def plainly(v, kind, w, **more): new.append(dict(bufferView=store(v.tobytes()), componentType=kind, count=len(v), type=w, **more)); return len(new) - 1
        faces = [(i, j["meshes"][n["mesh"]]["extras"]["targetNames"]) for i, n in enumerate(j["nodes"]) if "mesh" in n and j["meshes"][n["mesh"]]["primitives"][0].get("targets")]
        for c in clips:
            D, hips, J_, info = body.clip(c); Q, way, held = gait.local(f, rig.parent, rig.turn, D, hips, J_); n = len(D); k = np.r_[np.arange(n), 0]; t = (np.arange(n + 1) / gait.M.FPS).astype(np.float32); time = plainly(t, 5126, "SCALAR", min=[0.], max=[float(t[-1])]); a = dict(name=c, samplers=[], channels=[], extras=dict(speed_m_s=round(float(info["speed"]), 3)))
            def track(node, path, out): a["channels"].append(dict(sampler=len(a["samplers"]), target=dict(node=node, path=path))); a["samplers"].append(dict(input=time, output=out, interpolation="LINEAR"))
            for b, name in enumerate(rig.names): q = Q[k, b]; q[-1] *= 1 if q[-1] @ q[-2] >= 0 else -1; track(at[name], "rotation", plainly(np.round(q * 32767).astype(np.int16), 5122, "VEC4", normalized=True))
            track(at["pelvis"], "translation", plainly((np.array(j["nodes"][at["pelvis"]].get("translation", (0, 0, 0))) + way[k]).astype(np.float32), 5126, "VEC3"))
            for b, x in held.items(): track(at[rig.names[b]], "translation", plainly(x[k].astype(np.float32), 5126, "VEC3"))
            for i, names in faces: track(i, "weights", plainly(gait.faces(f, D, names, sum(map(ord, c + body.name)), c.startswith("talk"))[k].astype(np.float32).ravel(), 5126, "SCALAR"))
            j["animations"].append(a)
    blob.extend(b"\0" * (-len(blob) % 4)); j["accessors"], j["bufferViews"], j["buffers"] = new, views, [dict(byteLength=len(blob))]; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    with open(file, "wb") as f: f.write(b"glTF" + np.array([2, 28 + len(t) + len(blob), len(t)], np.uint32).tobytes() + b"JSON" + t + np.array([len(blob)], np.uint32).tobytes() + b"BIN\0" + bytes(blob))
def save_person(name, rig, things, moving=None):
    """Like save_hero in release.py, with bones, expressions, and movements."""
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); from pack import split, swap
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in (rig, *things)]; file = f"{TMP}/plain.glb"; bpy.ops.export_scene.gltf(filepath=file, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_skins=True, export_morph=True, export_morph_normal=True, export_tangents=True, export_extras=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_copyright="PandhuWibowo, CC BY 4.0. Shape of the face: ICT-FaceKit, MIT, (c) 2020 USC Institute for Creative Technologies" + (". Shape of the body: MakeHuman, CC0. Movements: mocap.cs.cmu.edu" if moving else "")); slim(file, moving=moving); kept = {im["name"] for im in split(file)[0]["images"]}; out = {}; count = sum(len(o.data.polygons) for o in things)
    for i, files in enumerate(PICTURES): k = f"{SHARP >> i}k"; out[k] = swap(file, f"{HERO}/{name}_hero_{k}.glb", {n: files[n] for n in kept if n in files})
    json.dump(dict(name=name, triangles=count, bytes=out), open(f"{HERO}/{name}_hero.json", "w"), indent=1); print("HERO GLB", name, count, {k: f"{v / 1e6:.1f} MB" for k, v in out.items()}, flush=True)
def release_head(name, group, look): bpy.ops.wm.read_factory_settings(use_empty=True); save_person(name, *head(name, group, look))
def portrait(size, pixels, at=(0, -.105, .085), exposure=.0):
    """A photo studio: a large soft lamp beside the camera, a pale board on the other side, a strip light on hair and ears from behind, and a grey canvas far behind."""
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.use_adaptive_sampling, c.use_denoising, c.max_bounces, c.transparent_max_bounces = True, True, 10, 48; r.resolution_x, r.resolution_y, r.resolution_percentage = *pixels, 100; v = sc.view_settings; v.view_transform, v.look, v.exposure = "AgX", "AgX - Medium High Contrast", exposure; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.62, .70, .80, 1), .10; mid = Vector(at)
    def lamp(name, place, wide, high, watts, colour): d = bpy.data.lights.new(name, "AREA"); d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", wide, high, watts, colour; o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = mid + Vector(place); o.rotation_euler = (mid - o.location).to_track_quat("-Z", "Y").to_euler(); return o
    lamp("_key", (-.95, -1.15, .75), .80, 1.05, 30., (1., .97, .94)); lamp("_fill", (1.5, -1.1, .1), 1.4, 1.8, 7.5, (.86, .93, 1.)); lamp("_rim", (.95, 1.05, .62), .25, 1.3, 26., (.95, .97, 1.)); lamp("_top", (-.8, .9, 1.0), .6, .6, 9., (1., .97, .93))
    m = plain("_canvas", (.10, .105, .11), 1.); N, link = m.node_tree.nodes, m.node_tree.links.new; b = N["Principled BSDF"]; n, k, q = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeTexCoord"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 1.1, 3.; k.color_ramp.elements[0].position, k.color_ramp.elements[1].position = .3, .72; k.color_ramp.elements[0].color, k.color_ramp.elements[1].color = (.045, .055, .060, 1), (.17, .175, .165, 1); link(q.outputs["Object"], n.inputs[0]); link(n.outputs[0], k.inputs[0]); link(k.outputs[0], b.inputs["Base Color"]); me = bpy.data.meshes.new("_canvas"); me.from_pydata([(-6, 2.6, -3), (6, 2.6, -3), (6, 2.6, 4), (-6, 2.6, 4)], [], [(0, 1, 2, 3)]); me.materials.append(m); m.use_backface_culling = False; sc.collection.objects.link(bpy.data.objects.new("_canvas", me)); d = bpy.data.lights.new("_spot", "AREA"); d.size, d.energy = 1.2, 42.; o = bpy.data.objects.new("_spot", d); sc.collection.objects.link(o); o.location = mid + Vector((-.9, 1.2, -.9)); o.rotation_euler = (Vector((-.35, 2.6, .25)) - o.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam")); sc.collection.objects.link(cam); sc.camera = cam; D = cam.data; D.lens, D.sensor_width, D.clip_start = 85, 36, .02; e = bpy.data.objects.new("_focus", None); sc.collection.objects.link(e); e.location = (-.031, -.112, .098); D.dof.use_dof, D.dof.focus_object, D.dof.aperture_fstop = True, e, 7.1; return cam
