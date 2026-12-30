"""The dense faces of the hero people. Bends the face model ICT-FaceKit (MIT, see LICENSE-ICT-FaceKit.txt) until it is one of our heads: the same person, but with real lids, lips, nostrils, ears, and teeth.
blender -b --factory-startup -P tools/heads/faces.py -- ICT_FOLDER ASSETS tools/heads/faces.npz [NAME ...]
ICT_FOLDER = the folder FaceXModel of github.com/USC-ICT/ICT-FaceKit. The finished faces.npz is in the repository, so this runs only when a head changes.
1. The 100 shapes that real faces differ by are mixed until the face lies on ours. 2. A smooth movement brings it closer, more on the neck, which has to meet the body, less on the skull. 3. Eyes, teeth, and lashes follow the skin around them. 4. Every face gets features of its own (OWN), because the normal heads resemble each other."""
import bpy, bmesh, glob, math, os, sys, time, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ICT, ASSETS, OUT, *names = sys.argv[sys.argv.index("--") + 1:]; EYE_UV = (.263, .07); FOLLOW, UNIT = .6, 8e-6  # metres for one step of the stored numbers
names = names or [os.path.basename(p) for p in sorted(glob.glob(f"{ASSETS}/heads/head_*")) if not p.endswith("_parts")]
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
both = lambda n, w: {n + "_L": w, n + "_R": w}
SHAPES = {"smile": {**both("mouthSmile", .8), **both("cheekSquint", .5), **both("eyeSquint", .25)}, "pout": {**both("mouthFrown", .9), **both("browInnerUp", .7), "mouthShrugLower": .35}, "angry": {**both("browDown", 1), **both("noseSneer", .4), **both("mouthFrown", .4), **both("eyeSquint", .3)}, "blink": both("eyeBlink", 1), "brows": {**both("browInnerUp", .8), **both("browOuterUp", .9), **both("eyeWide", .25)},
    "look_left": {"eyeLookOut_L": 1, "eyeLookIn_R": 1}, "look_right": {"eyeLookIn_L": 1, "eyeLookOut_R": 1}, "look_up": both("eyeLookUp", 1), "look_down": both("eyeLookDown", 1), "v_a": {"jawOpen": .5, **both("mouthLowerDown", .15), **both("mouthUpperUp", .12)}, "v_i": {"jawOpen": .12, **both("mouthStretch", .35), **both("mouthSmile", .25), **both("mouthLowerDown", .2)}, "v_u": {"jawOpen": .12, "mouthPucker": .75, "mouthFunnel": .2},
    "v_e": {"jawOpen": .25, **both("mouthStretch", .3), **both("mouthUpperUp", .15), **both("mouthLowerDown", .2)}, "v_o": {"jawOpen": .32, "mouthFunnel": .55, "mouthPucker": .15}, "v_m": {**both("mouthPress", .55), "mouthRollLower": .25, "mouthRollUpper": .25}, "v_f": {"mouthRollLower": .55, "jawOpen": .06, **both("mouthUpperUp", .3)}, "v_s": {"jawOpen": .05, **both("mouthStretch", .3), **both("mouthLowerDown", .3), **both("mouthUpperUp", .2)}, "v_n": {"jawOpen": .14, **both("mouthUpperUp", .15), **both("mouthLowerDown", .15)}}
# 68 marks: jaw 0-16, brows 17-26, nose 27-35, right eye 36-41, left eye 42-47, lips 48-67
LM = [1225, 1888, 1052, 367, 1719, 1722, 2199, 1447, 966, 3661, 4390, 3927, 3924, 2608, 3272, 4088, 3443, 268, 493, 1914, 2044, 1401, 3615, 4240, 4114, 2734, 2509, 978, 4527, 4942, 4857, 1140, 2075, 1147, 4269, 3360, 1507, 1542, 1537, 1528, 1518, 1511, 3742, 3751, 3756, 3721, 3725, 3732, 5708, 5695, 2081, 0, 4275, 6200, 6213, 6346, 6461, 5518, 5957, 5841, 5702, 5711, 5533, 6216, 6207, 6470, 5517, 5966]
HEAD_N = 11248; GROUPS = {"mouth": (11248, 13294), "socket_l": (13294, 13678), "socket_r": (13678, 14062), "gums": (14062, 17039), "teeth": (17039, 21451), "eye_l": (21451, 23021), "eye_r": (23021, 24591), "fluid_l": (24591, 24795), "fluid_r": (24795, 24999), "blend_l": (24999, 25023), "blend_r": (25023, 25047), "shade_l": (25047, 25199), "shade_r": (25199, 25351), "lash_l": (25351, 26035), "lash_r": (26035, 26719)}

# ---------------------------------------------------------------- the dense face
def points(name): return np.array([l.split()[1:4] for l in open(f"{ICT}/{name}.obj") if l.startswith("v ")], np.float32)
turn = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) / 100
if os.path.exists(f"{ICT}/ict.npz"): D = np.load(f"{ICT}/ict.npz"); neutral = D["neutral"]; delta = lambda n: D[n]
else: neutral = points("generic_neutral_mesh"); delta = lambda n: points(n) - neutral
V0 = turn(neutral.astype(float)); B = np.stack([turn(delta(f"identity{i:03d}").astype(float)) for i in range(100)]); T_, Q_, C_, M_, mats = [], [], [], [], []
for l in open(f"{ICT}/generic_neutral_mesh.obj"):
    if l.startswith("vt "): T_.append([float(x) for x in l.split()[1:3]])
    elif l.startswith("usemtl"): mats.append(l.split()[1])
    elif l.startswith("f "): q = [[int(y) - 1 for y in x.split("/")[:2]] for x in l.split()[1:]]; q += [[65535, 65535]] * (4 - len(q)); Q_.append([a for a, _ in q]); C_.append([b for _, b in q]); M_.append(len(mats) - 1)
F, U, FM, TUV = np.array(Q_), np.array(C_), np.array(M_), np.array(T_); four = F[:, 3] != 65535; N_ = len(V0); idx = np.arange(N_); face_uv = np.full((N_, 2), np.nan); k = FM == mats.index("M_Face"); a, b = F[k].ravel(), U[k].ravel(); on = a != 65535; face_uv[a[on]] = TUV[b[on]]; fu, fv = face_uv.T
near_lid = np.hypot((np.abs(fu - .5) - .148) / .070, (fv - .716) / .035) < 1; lips = np.hypot((fu - .5) / .115, (fv - .427) / .040) < 1; nostril = np.hypot((np.abs(fu - .5) - .043) / .030, (fv - .555) / .022) < 1; ear = (np.abs(fu - .5) > .385) & (fv > .44) & (fv < .70); free = np.flatnonzero((idx < HEAD_N) & ~near_lid & ~lips & ~nostril & ~ear)[::2]
last = np.where(four, F[:, 3], F[:, 0]); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], np.c_[F[:, 2], last], np.c_[last, F[:, 0]]]), 1), axis=0); e = E[(E < HEAD_N).all(1) & (E[:, 0] != E[:, 1])]; deg = np.bincount(e.ravel(), minlength=HEAD_N).astype(float); tri = F[(F[:, :3] < HEAD_N).all(1), :3]
def lap(u): out = np.zeros_like(u); np.add.at(out, e[:, 0], u[e[:, 0]] - u[e[:, 1]]); np.add.at(out, e[:, 1], u[e[:, 1]] - u[e[:, 0]]); return out / deg[:, None]
def lap_t(u): u = u / deg[:, None]; out = np.zeros_like(u); np.add.at(out, e[:, 0], u[e[:, 0]] - u[e[:, 1]]); np.add.at(out, e[:, 1], u[e[:, 1]] - u[e[:, 0]]); return out
def spread(d, w, stiff):
    """The smoothest movement that follows d where w is large."""
    A = lambda u: w[:, None] * u + stiff * lap_t(lap(u)); x = np.zeros_like(d); r = w[:, None] * d - A(x); p = r.copy(); rr = (r * r).sum(); small = 1e-16 * max((w[:, None] * d * d).sum(), 1e-12)
    for _ in range(700):
        Ap = A(p); k = rr / max((p * Ap).sum(), 1e-30); x += k * p; r -= k * Ap; n = (r * r).sum()
        if n < small: break
        p = r + n / rr * p; rr = n
    return x
def normals(V):
    n = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); out = np.zeros_like(V); [np.add.at(out, tri[:, k], n) for k in range(3)]; return unit(out)
def similar(A, Q, w):
    """Turn, size, and place that carry A onto Q best."""
    w = w / w.sum(); a, q = w @ A, w @ Q; X, Y = A - a, Q - q; U_, S, Vt = np.linalg.svd((X * w[:, None]).T @ Y); d = np.sign(np.linalg.det(Vt.T @ U_.T)); R = Vt.T @ np.diag((1, 1, d)) @ U_.T; s = (S * (1, 1, d)).sum() / (w @ (X ** 2).sum(1)); return s, R, q - s * R @ a
def ball(q): A = np.c_[2 * q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; return s[:3], math.sqrt(s[3] + s[:3] @ s[:3])

# ---------------------------------------------------------------- one of our heads
class Ours:
    def __init__(o, name):
        o.origin = np.array((0, .0858, -.0898 if "woman" in name else -.0989)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/heads/{name}/{name}.glb"); x = max((x for x in bpy.data.objects if x.type == "MESH" and x.name.startswith(("skin", name)) and x.data.materials), key=lambda x: len(x.data.vertices))
        neck = x.vertex_groups["neck_01"].index; bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); uvl = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active; bm.verts.ensure_lookup_table(); P = np.array([v.co for v in bm.verts]) + o.origin; o.neck = np.array([v[dl].get(neck, 0.) for v in bm.verts]); T, K, UV = [], [], []
        for f in bm.faces: u, v = np.mean([l[uvl].uv for l in f.loops], 0); c = f.calc_center_median(); T.append([v_.index for v_ in f.verts]); K.append(1 if math.hypot(u - EYE_UV[0], v - EYE_UV[1]) < .086 and abs(c.z + o.origin[2]) < .02 else 2 if u < .24 and v < .42 and c.y + o.origin[1] < .05 else 3 if f.material_index else 0); UV.append([tuple(l[uvl].uv) for l in f.loops])
        if 1 not in K:  # the old man has eyes of his own
            for y in bpy.data.objects:
                if y.type == "MESH" and y.name.startswith(("eye_left", "eye_right")): n = len(P); y.data.calc_loop_triangles(); P = np.concatenate([P, np.array([y.matrix_world @ v.co for v in y.data.vertices]) + o.origin]); T += [[v + n for v in t.vertices] for t in y.data.loop_triangles]; K += [1] * len(y.data.loop_triangles); UV += [[(0, 0)] * 3] * len(y.data.loop_triangles)
        T, K, UV = np.array(T), np.array(K), np.array(UV); o.P, o.T, o.UV = P, T[K == 0], UV[K == 0]; place = [tuple(p) for p in P]; o.tree = BVHTree.FromPolygons(place, [tuple(t) for t in o.T]); two = K < 2; o.seen, o.kind = BVHTree.FromPolygons(place, [tuple(t) for t in T[two]]), K[two]; o.FN = unit(np.cross(P[o.T[:, 1]] - P[o.T[:, 0]], P[o.T[:, 2]] - P[o.T[:, 0]])); o.eyes = {}
        for side, sg in (("left", 1), ("right", -1)): q = P[np.unique(T[K == 1])]; c, _ = ball(q[q[:, 0] * sg > 0]); o.eyes[side] = o.opening(c[0], c[2])
        edge = {}
        for t in o.T:
            for a, b in ((0, 1), (1, 2), (2, 0)): k = tuple(sorted((t[a], t[b]))); edge[k] = edge.get(k, 0) + 1
        m = P[np.unique([k for k, n in edge.items() if n == 1])]; m = m[(np.abs(m[:, 0]) < .032) & (m[:, 2] < -.055) & (m[:, 2] > -.10) & (m[:, 1] < .02)]; o.mouth = m[m[:, 0].argmax()], m[m[:, 0].argmin()]; n = P[(np.abs(P[:, 0]) < .010) & (P[:, 2] < -.02) & (P[:, 2] > -.058)]; o.nose = n[n[:, 1].argmin()]
    def rim(o, axis):
        """The open lower edge of the neck, where it meets the body: height and distance from the axis for every 5 degrees from the front to the back."""
        key = {}; ids = np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in o.P]); at = {v: np.array(k) for k, v in key.items()}; edge = {}
        for t in ids[o.T]:
            for a, b in ((0, 1), (1, 2), (2, 0)): k = tuple(sorted((t[a], t[b]))); edge[k] = edge.get(k, 0) + 1
        ends = [(at[a], at[b]) for (a, b), n in edge.items() if n == 1 and max(at[a][2], at[b][2]) < -.115 and a != b]; q = np.concatenate([a + (b - a) * t for a, b in ends for t in (np.linspace(0, 1, 9)[:, None],)]); turn_ = np.degrees(np.arctan2(np.abs(q[:, 0]), axis - q[:, 1])); far = np.hypot(q[:, 0], q[:, 1] - axis); return np.array([[np.average(v, weights=np.exp(-((turn_ - a) / 3.5) ** 2) + 1e-12) for v in (q[:, 2], far)] for a in range(0, 181, 5)])
    def opening(o, cx, cz, wide=.024, high=.012, step=.0002):
        """What is seen of an eye from the front: for every column the upper and the lower lid."""
        X, Z = np.arange(cx - wide, cx + wide, step), np.arange(cz - high, cz + high, step); M = np.zeros((len(Z), len(X)), bool)
        for i, x in enumerate(X):
            for j, z in enumerate(Z): n = o.seen.ray_cast(Vector((x, -.2, z)), Vector((0, 1, 0)))[2]; M[j, i] = n is not None and o.kind[n] == 1
        on = np.flatnonzero(M.any(0)); return X, [Z[np.flatnonzero(m)[-1]] if m.any() else 0 for m in M.T], [Z[np.flatnonzero(m)[0]] if m.any() else 0 for m in M.T], on[0], on[-1]
    def lid(o, side, f, upper):
        """A place on a lid: f runs from the inner (0) to the outer corner (1)."""
        X, top, low, a, b = o.eyes[side]; i0, i1 = (a, b) if side == "left" else (b, a); i = int(round(i0 + (i1 - i0) * f)); z = {1: top[i], -1: low[i], 0: (top[i] + low[i]) / 2}[upper]; return np.array(o.seen.ray_cast(Vector((X[i], -.2, z + upper * .0004)), Vector((0, 1, 0)))[0])
    def spot(o, u, v):
        """The place that has this picture coordinate."""
        a, b, c = (o.UV[:, i] for i in range(3)); d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(np.abs(d) < 1e-12, 1e-12, d); w1 = ((u - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (v - a[:, 1])) / d; w2 = ((b[:, 0] - a[:, 0]) * (v - a[:, 1]) - (u - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; i = int(np.argmax(np.minimum(np.minimum(w1, w2), 1 - w1 - w2))); q = o.P[o.T[i]]; return q[0] * (1 - w1[i] - w2[i]) + q[1] * w1[i] + q[2] * w2[i]
    def near(o, q):
        """The nearest places, the directions of the surface there, the distances, and how much the neck bone moves them."""
        a, n, d, w = np.empty_like(q), np.empty_like(q), np.empty(len(q)), np.empty(len(q))
        for i, x in enumerate(q): l, _, k, r = o.tree.find_nearest(Vector(x)); a[i], n[i], d[i] = l, o.FN[k], r; t = o.T[k]; h = 1 / (np.linalg.norm(o.P[t] - np.array(l), axis=1) + 1e-6); w[i] = (h * o.neck[t]).sum() / h.sum()
        return a, n, d, w
def fit(name):
    o = Ours(name); want = {}
    def pin(i, p, w): want[LM[i]] = (np.asarray(p, float), w)
    for side, inner, up, outer, down in (("right", 39, (38, 37), 36, (40, 41)), ("left", 42, (43, 44), 45, (47, 46))):
        pin(inner, o.lid(side, 0., 0), 6); pin(outer, o.lid(side, 1., 0), 6); [pin(i, o.lid(side, f, 1), 6) for i, f in zip(up, (.33, .67))]; [pin(i, o.lid(side, f, -1), 6) for i, f in zip(down, (.33, .67))]
    pin(48, o.mouth[1], 5); pin(54, o.mouth[0], 5); pin(51, o.spot(.5, .6135), 3); pin(57, o.spot(.5, .5785), 3); pin(30, o.nose, 5); pi = np.array(list(want)); pp = np.array([want[i][0] for i in pi]); pw = np.array([want[i][1] for i in pi]); beta = np.zeros(100); s, R, t = similar(V0[pi], pp, pw)
    for it in range(26):
        W = s * (V0 + np.tensordot(beta, B, 1)) @ R.T + t; q = W[free]; a, m, d, _ = o.near(q); ok = (d < np.interp(it, (0, 12), (.020, .0065))) & ((normals(W)[free] * m).sum(1) > .6) & (q[:, 2] > -.178); f = free[ok]; s, R, t = similar((V0 + np.tensordot(beta, B, 1))[np.r_[f, pi]], np.concatenate([a[ok], pp]), np.r_[np.where(np.abs(q[ok, 0]) < .02, .30, .24), pw * 30.])
        # The distance along the direction of the surface counts fully, sliding along it only a little.
        G = np.einsum("kij,lj->kil", B[:, f], s * R); far = a[ok] - s * V0[f] @ R.T - t; mk = m[ok]; A = np.concatenate([np.einsum("kij,ij->ik", G, mk) * .55, G.reshape(100, -1).T * .10, (np.einsum("kij,lj->kil", B[:, pi], s * R) * (pw * 1.3)[None, :, None]).reshape(100, -1).T]); b = np.concatenate([(far * mk).sum(1) * .55, far.ravel() * .10, ((pp - s * V0[pi] @ R.T - t) * (pw * 1.3)[:, None]).ravel()]); beta = np.linalg.solve(A.T @ A + np.interp(it, (0, 20), (.060, .014)) ** 2 * np.eye(100), A.T @ b)
    first = s * (V0 + np.tensordot(beta, B, 1)) @ R.T + t; W = first.copy(); a, m, d, _ = o.near(W[:HEAD_N]); w = ((d < .016) & ((normals(W)[:HEAD_N] * m).sum(1) > .55)).astype(float); w[(near_lid | lips | nostril | ear)[:HEAD_N]] = 0; w *= W[:HEAD_N, 2] > -.182; go = a - W[:HEAD_N]; w[pi] = .8 * pw; go[pi] = pp - W[pi]; z, y = W[:HEAD_N, 2], W[:HEAD_N, 1]
    k = np.where(z < -.150, np.interp(z, (-.185, -.150), (1., FOLLOW)), np.where((y > .06) | (z > .045), .45, FOLLOW)); W[:HEAD_N] += spread(go, w, 400.) * spread(k[:, None], np.ones(HEAD_N), 60.); moved = W[:HEAD_N] - first[:HEAD_N]; kd = KDTree(HEAD_N); [kd.insert(Vector(p), i) for i, p in enumerate(first[:HEAD_N])]; kd.balance()
    for g, (a, b) in GROUPS.items():
        if g.startswith(("eye", "teeth", "gums")): W[a:b] = first[a:b] + moved[{"eye_l": LM[42:48], "eye_r": LM[36:42]}.get(g, [LM[i] for i in (48, 54, 60, 62, 64, 66, 51, 57)])].mean(0)
        else:
            for i in range(a, b): f = kd.find_n(Vector(first[i]), 10); h = np.array([1 / (r + .0006) ** 2 for *_, r in f]); W[i] = first[i] + (h[:, None] * moved[[x[1] for x in f]]).sum(0) / h.sum()
    # the neck ends in the same edge as before, so that the head fits on the bodies
    axis = .0685 if "woman" in name else .0658; rim = o.rim(axis); V = W[:HEAD_N]; turn_ = np.degrees(np.arctan2(np.abs(V[:, 0]), axis - V[:, 1])); steps = np.arange(0, 181, 5); high = V[:, 2] - np.interp(turn_, steps, rim[:, 0]); skin = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(map(int, t)) for t in tri]); wide = []
    for a, (z, r) in zip(np.radians(steps), rim): h = [skin.ray_cast(Vector((0, axis, z + .001)), Vector((sg * math.sin(a), -math.cos(a), 0)), .16)[3] for sg in (1, -1)]; h = [x for x in h if x]; wide.append(np.clip(r - np.mean(h), -.012, .012) if h else np.nan)
    wide = np.array(wide); wide = np.interp(steps, steps[~np.isnan(wide)], wide[~np.isnan(wide)]); k = np.clip((.055 - high) / .050, 0, 1); k = k * k * (3 - 2 * k) * (V[:, 2] < -.06); far = np.maximum(np.hypot(V[:, 0], V[:, 1] - axis), 1e-4); go = (np.interp(turn_, steps, wide) * k / far)[:, None] * np.c_[V[:, 0], V[:, 1] - axis, np.zeros(HEAD_N)]; W[:HEAD_N] += go
    n = normals(W); hair = (W[:HEAD_N, 2] > .05) & (W[:HEAD_N, 1] > .02); q = W[:HEAD_N][hair][::9]; a, m, d, _ = o.near(q); off = ((q - a) * m).sum(1) * 1000; print("FACES", name, "neck moved by", (wide * 1000).round(1)[::6], "mm; the skull against the old one", np.percentile(off, (2, 25, 50, 75, 98)).round(1), "mm", flush=True)
    neck = np.zeros(N_); neck[:HEAD_N] = o.near(W[:HEAD_N])[3]; eyes = [ball(W[a:a + 770][np.linalg.norm(W[a:a + 770] - W[a:b].mean(0), axis=1) > -1]) for a, b in (GROUPS["eye_l"], GROUPS["eye_r"])]; print("FACES", name, "size", round(s, 3), "furthest from an average face", round(float(np.abs(beta).max()), 2), flush=True)
    return W - o.origin, neck, s, R, o.origin, rim
# ---------------------------------------------------------------- features of their own
OWN = {  # how many millimetres longer (+) or shorter (-) a distance becomes
    "head_man_01": dict(jaw=2, cheek=2, nose_wide=2, bridge=-1, lip_up=.6, lip_low=.8, eye_open=.2, brow_out=.5),
    "head_man_02": dict(jaw=-4, chin=-3, cheek=-1, face_long=2, nose_wide=-1, bridge=-1, nose_out=-.5, eye_open=-.7, slant=1.2, eye_gap=1, brow_out=-1.2, lip_up=.2, lip_low=.4),
    "head_man_03": dict(jaw=4, cheek=0, chin=2, face_long=4, nose_wide=0, nose_long=3, nose_out=2.5, bridge=2.5, eye_open=.7, slant=-.6, eye_gap=-1.5, brow_out=2, brow_high=-1.2, lip_low=.5),
    "head_man_04": dict(jaw=1, cheek=4, chin=1, face_long=0, nose_wide=4, nose_long=2, nose_out=.5, bridge=-1, eye_open=-.6, slant=-1, brow_out=1.2, lip_up=-1, lip_low=-1, mouth_wide=2),
    "head_man_05": dict(jaw=-3, cheek=-3, chin=-1, face_long=5, nose_wide=2, nose_long=5, nose_out=3, bridge=2.5, eye_open=-.9, slant=-1.6, brow_out=2.5, brow_high=-1.5, lip_up=-1.5, lip_low=-1.5, mouth_wide=2, chin_out=1.5),
    "head_woman_01": dict(jaw=-6, cheek=0, chin=-4, face_long=-5, chin_high=-1.5, nose_wide=-1, nose_long=-2, nose_out=-.8, bridge=-.5, eye_open=1.5, eye_wide=1.2, brow_out=-2, brow_high=.8, lip_up=1, lip_low=1.4, mouth_wide=-2),
    "head_woman_02": dict(jaw=-8, cheek=-2, chin=-5, face_long=-3, chin_high=-1.5, nose_wide=-3, nose_long=-2, nose_out=-.6, bridge=0, eye_open=.8, eye_wide=1, slant=1, eye_gap=.5, brow_out=-2.2, brow_high=1, lip_up=.6, lip_low=1, mouth_wide=-3),
    "head_woman_03": dict(jaw=-5, cheek=0, chin=-3, face_long=-1, chin_high=-1, nose_wide=-2, nose_long=1.5, nose_out=1.5, bridge=2, eye_open=2, eye_wide=1.8, slant=.4, eye_gap=-.6, brow_out=-.8, brow_high=.4, lip_up=1.2, lip_low=1.8, mouth_wide=0),
    "head_woman_04": dict(jaw=-1, cheek=3, chin=-1, face_long=-4, nose_wide=2, nose_long=0, nose_out=-.5, bridge=-1, eye_open=-.4, slant=-.8, brow_out=-.8, lip_up=-.8, lip_low=-.6, mouth_wide=1)}
def features(P):
    """The distances in a face, from its 68 marks."""
    g = lambda i, a: P[..., i, a]; m = lambda ids, a: P[..., ids, a].mean(-1); x, y, z = 0, 1, 2
    return dict(jaw=g(12, x) - g(4, x), cheek=g(15, x) - g(1, x), chin=g(10, x) - g(6, x), chin_high=g(57, z) - g(8, z), face_long=g(27, z) - g(8, z), nose_wide=g(35, x) - g(31, x), nose_long=g(27, z) - g(33, z), nose_out=g(33, y) - g(30, y), bridge=m([39, 42], y) - g(28, y), mouth_wide=g(54, x) - g(48, x), lip_up=g(51, z) - g(62, z), lip_low=g(66, z) - g(57, z), eye_wide=(g(45, x) - g(42, x) + g(39, x) - g(36, x)) / 2, eye_open=(m([43, 44], z) - m([47, 46], z) + m([37, 38], z) - m([41, 40], z)) / 2, slant=(g(45, z) - g(42, z) + g(36, z) - g(39, z)) / 2, eye_gap=g(42, x) - g(39, x), brow_out=(m([43, 44], y) - m([23, 24], y) + m([37, 38], y) - m([19, 20], y)) / 2, brow_high=(m([23, 24], z) - m([43, 44], z) + m([19, 20], z) - m([37, 38], z)) / 2, chin_out=g(57, y) - g(8, y), even=m(list(range(8)), x) + m(list(range(9, 17)), x))
def own(name, W, s, R):
    """The mix of the 100 shapes, as close to an average face as possible, that gives the face these features. The skull, the ears, and the neck stay, so that hair and bodies still fit."""
    want = OWN.get(name, {}); G = np.einsum("kij,lj->kil", B, s * R); J = features(G[:, LM] * 1000); keys = list(J); J = np.stack([J[k] for k in keys]); w = np.array([1. if k in want or k == "even" else .35 for k in keys]); A = J * w[:, None]; c = A.T @ np.linalg.solve(A @ A.T + .55 ** 2 * np.eye(len(keys)), np.array([want.get(k, 0.) for k in keys]) * w); f = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); return W + np.tensordot(c, G, 1) * ((1 - f(W[:, 1], .030, .085)) * (1 - f(W[:, 2], .055, .105)) * f(W[:, 2], -.150, -.112))[:, None]
out, t0 = {}, time.time()
for n in names:
    W, neck, s, R, origin, rim = fit(n); W = own(n, W + origin, s, R) - origin; out[n + "_rim"] = rim.astype(np.float32); out[n] = np.round(W / UNIT).astype(np.int16); out[n + "_neck"] = np.round(np.clip(neck, 0, 1) * 255).astype(np.uint8); out[n + "_size"] = np.r_[s, R.ravel(), origin].astype(np.float32)
    assert np.abs(W).max() < 32767 * UNIT, "too large for the stored numbers"
for n, r in SHAPES.items():
    d = turn(sum(w * delta(k).astype(float) for k, w in r.items())); d[np.linalg.norm(d, axis=1) < 2e-5] = 0; k = np.abs(d).max() / 32000; out["shape_" + n], out["shape_" + n + "_unit"] = np.round(d / k).astype(np.int16), np.float32(k)
np.savez_compressed(OUT, unit=np.float32(UNIT), quads=F.astype(np.uint16), corners=U.astype(np.uint16), uv=np.round(TUV * 9000).astype(np.uint16), part=FM.astype(np.uint8), parts=np.array(mats), marks=np.array(LM, np.uint16), **out); print("FACES written", OUT, f"{os.path.getsize(OUT) / 1e6:.1f} MB", round(time.time() - t0), "s")
