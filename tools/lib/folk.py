"""Whole people for a close camera: the head of person.py on a body of body.py, with the visible skin of limbs.py and clothes that are cut, sewn, and draped (wardrobe.py, garb.py).
Skin that the clothes cover is left out. The bones, their names, and their turns are those of the normal characters, so every movement fits.
Metres, Blender axes: the person looks to -y and stands on z = 0. Everything is made in the rest pose; clothes fall around the standing person and are taken back to the rest pose."""
import bpy, json, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import person
from person import *
from body import Body, bent, spread, triangles
from limbs import Limbs, parts_of
from ground import HERO, PICTURES, SHARP, TMP
ANGLES = np.arange(0, 181, 5.); RIM = np.interp(ANGLES, (0, 40, 60, 90, 120, 150, 180), (-.198, -.198, -.188, -.163, -.150, -.156, -.162)); AXIS = dict(m=.0658, f=.0685)

# ---------------------------------------------------------------- the neck
class Neck:
    """Where the head of the face model meets the body. All places are seen from between the eyes, like those of the face."""
    def __init__(n, body, group, seat=(0, .006, 0), keep=None, low=.40):
        """seat: where the eyes of the head come to lie, against the eyes of the body. keep: the faces of the body that the clothes leave free."""
        b = n.b = body; n.group = group; n.eyes = b.eyes.mean(0) + seat; n.rim = RIM; V = b.V - n.eyes; Q = b.Q; mid = V[Q].mean(1); own = np.zeros((len(V), len(b.rig.names))); np.add.at(own, (np.repeat(np.arange(len(V)), 4), b.bone.ravel()), b.share.ravel()); arm = own[:, [i for i, x in enumerate(b.rig.names) if x.startswith(("upperarm", "lowerarm", "hand"))]].sum(1); face = own[:, b.rig.at["head"]]
        k = (mid[:, 2] > -low) & (mid[:, 2] < -.06) & (arm[Q].mean(1) < .75) & ((face[Q].mean(1) < .97) | (mid[:, 1] > .05)); used = np.unique(Q[k]); back = np.full(len(V), -1); back[used] = np.arange(len(used)); many = own.shape[1]; pad = np.zeros((len(used), -many % 3)); W = np.concatenate([own[used], pad], 1); shapes = [V[used], *(W[:, i:i + 3] for i in range(0, W.shape[1], 3))]; faces = back[Q[k]]; uv = [np.zeros((4, 2))] * len(faces); mats = np.asarray(keep)[k].astype(int) if keep is not None else np.ones(len(faces), int); mats[0] = 1
        for _ in range(2 if LEVEL[0] == 0 else 1): shapes, faces, uv, mats = subdivided(shapes, faces.tolist(), uv, mats); uv = list(uv)
        n.V, n.Q, n.shown = shapes[0], faces, mats > 0; n.shown = n.shown | (n.height(n.V[n.Q].mean(1)) > -.034);  # a ring of skin always stays, also under a collar
        n.W = np.concatenate(shapes[1:], 1)[:, :many].clip(0); n.W /= n.W.sum(1, keepdims=True); n.T = quads(n.Q); n.N = point_normals(n.V, n.T); n.tree = BVHTree.FromPolygons(n.V.tolist(), n.T.tolist()); n.solids = []
    def height(n, P):
        """How far above the lower edge of the head a place is."""
        return P[:, 2] - np.interp(np.degrees(np.arctan2(np.abs(P[:, 0]), AXIS[n.group] - P[:, 1])), ANGLES, n.rim)
    def near(n, P):
        """The nearest places on the body, the way outwards there, and the shares of the bones."""
        X, N, W = np.empty_like(P), np.empty_like(P), np.empty((len(P), n.W.shape[1]))
        for i, p in enumerate(P.tolist()): x, _, t, _ = n.tree.find_nearest(p); t = n.T[t]; a, b, c = n.V[t]; x = np.array(x); u, v, w = b - a, c - a, x - a; uu, uv, vv, wu, wv = u @ u, u @ v, v @ v, w @ u, w @ v; d = max(uu * vv - uv * uv, 1e-20); s, r = np.clip(((vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d), 0, 1); k = np.array((max(1 - s - r, 0), s, r)); k /= k.sum(); X[i], N[i], W[i] = x, k @ n.N[t], k @ n.W[t]
        return X, unit(N), W
    def pulled(n, W):
        """The lower part of the neck of the face model comes to lie on the body."""
        h = n.height(W); k = ss(h, .078, .006) * (W[:, 2] < -.07); i = np.flatnonzero(k > 0); W = W.copy(); W[i] += (n.near(W[i])[0] - W[i]) * k[i, None]; return W
    def flat(n, P):
        """The skin around the neck laid out flat: a disc with the neck in the middle."""
        x, y, z = P.T; r = np.hypot(x, y - AXIS[n.group]); a = np.arctan2(x, AXIS[n.group] - y); way = .055 + np.maximum(.016 - n.height(P), -.05) * .62 + np.maximum(r - .062, 0) * .80; return np.stack([way * np.sin(a), -way * np.cos(a)], 1)
    def meet(n, f):
        """After the division: the edge of the head lies exactly on the body, and the skin of the body is sewn to it point by point."""
        from mathutils.geometry import delaunay_2d_cdt
        from garb import away, inside
        def edges(Q): e = np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1); same = e[:, 0] == e[:, 1]; return e, same
        def loops(E):
            """Puts edges in order, one after the other. The longest line comes first."""
            near = {}; [(near.setdefault(a, []).append(b), near.setdefault(b, []).append(a)) for a, b in E.tolist()]; out, left = [], set(near)
            while left:
                a = left.pop(); line_ = [a]; go = True
                while go:
                    go = False
                    for b in near[line_[-1]]:
                        if b in left: left.discard(b); line_.append(b); go = True; break
                out.append(np.array(line_))
            return sorted(out, key=len, reverse=True)
        h = n.height(f.V); low = (f.V[:, 2] < -.07) & np.isin(np.arange(len(f.V)), f.Q[f.M <= 1]); k = ss(h, .030, .004) * low; i = np.flatnonzero(k > 0); X, _, _ = n.near(f.V[i]); f.V[i] += (X - f.V[i]) * k[i, None]
        for d in f.moved.values(): d *= 1 - k[:, None]
        e, same = edges(f.Q[f.M <= 1]); u, c = np.unique(e[~same], axis=0, return_counts=True); u = u[(c == 1) & (f.V[u].mean(1)[:, 2] < -.10)]; L = loops(u)[0]; A = n.flat(f.V[L]); B = n.flat(n.V); far = np.full(len(B), 1.); t = np.flatnonzero(n.height(n.V) > -.06); far[t] = away(B[t], A) * np.where(inside(B[t], A), -1, 1); part = (n.V[:, 2] < -.07)[n.Q].all(1); gone = far[n.Q].min(1) < .0014; seen = n.shown & ~gone & part; e, same = edges(n.Q); e = e[~same]; own = np.tile(np.arange(len(n.Q)), 4)[~same]; o = np.lexsort((e[:, 1], e[:, 0])); e, own = e[o], own[o]; two = np.flatnonzero((e[1:] == e[:-1]).all(1)); a, b = own[two], own[two + 1]; K = e[two][(seen[a] & gone[b]) | (seen[b] & gone[a])]; K = loops(K)[0]
        P = np.concatenate([A, B[K]]); a, b = len(L), len(K); ring = lambda s, m: [(s + q, s + (q + 1) % m) for q in range(m)]; from mathutils import Vector as V2; v, _, T, back, _, _ = delaunay_2d_cdt([V2(q) for q in P.tolist()], ring(0, a) + ring(a, b), [], 0, 1e-9, True); T = np.array([list(q) for q in T]); back = np.array([q[0] if q else -1 for q in back]); mid = np.array([list(q) for q in v])[T].mean(1); T = back[T[inside(mid, B[K]) & ~inside(mid, A)]]; print("FOLK neck sewn:", a, "points of the head,", b, "of the body,", len(T), "triangles", flush=True); T = T[(T >= 0).all(1)]
        n.L, n.seen, n.S = L, seen, n.Q[seen]; own = quads(n.S); used, tri = np.unique(own, return_inverse=True); at = np.full(len(n.V), -1); at[used] = np.arange(len(used)); strip = np.where(T < a, len(used) + T, at[K[np.clip(T - a, 0, b - 1)]]); n.used = used; n.P = np.concatenate([n.V[used], f.V[L]]); n.ST = np.concatenate([tri.reshape(-1, 3), strip]); q = n.P[n.ST]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); mid = q.mean(1); out = np.array([n.near(x[None])[1][0] for x in mid[-len(strip):]]) if len(strip) else np.zeros((0, 3)); turn = np.zeros(len(n.ST), bool); turn[-len(strip):] = (m[-len(strip):] * out).sum(1) < 0; n.ST[turn] = n.ST[turn][:, ::-1]; n.PN = np.concatenate([n.N[used], n.near(f.V[L])[1]]); n.solids = [(n.P, n.ST)]; n.UV = n.flat(n.P); lo, hi = n.UV.min(0), n.UV.max(0); n.UV = ((n.UV - (lo + hi) / 2) / (hi - lo).max() * .985 + .5).clip(.001, .999)
    def chart(n, f, size): return Chart(n.ST, n.UV, n.P * 1000, n.PN, dict(ao=sky(n.P, n.PN, f.tree, 48 if LEVEL[0] == 0 and SHARP > 1 else 20, .07), lid=np.full(len(n.P), 30.)), size)
    def skin(n, b):
        """Adds the bust to the pieces of the head and gives every point of them its bones. At the seam both use the same points."""
        W = np.zeros((b.n, n.W.shape[1])); at = n.b.rig.at["head"]; W[:, at] = 1; V = np.concatenate(b.V); i = np.flatnonzero(V[:, 2] < -.055); W[i] = n.near(V[i])[2]; k = ss(V[i, 2], -.055, -.085)[:, None]; W[i] = W[i] * k; W[i, at] += 1 - k[:, 0]; m = len(n.used); T = np.where(n.ST < m, n.ST + b.n, n.L[np.clip(n.ST - m, 0, len(n.L) - 1)]); b.names.append("skin_bust"); b.V.append(n.V[n.used]); b.T.append(T); b.U.append(n.UV[n.ST]); b.M.append(np.full(len(T), len(b.names) - 1)); b.neck.append(np.zeros(m)); b.n += m; n.shares = np.concatenate([W, n.W[n.used]])

# ---------------------------------------------------------------- bones and meshes
def hang(o, W, names):
    """Gives the points of a mesh their bones: W = points x bones."""
    W = np.asarray(W, float); o4 = np.argsort(-W, 1)[:, :4]; s = np.take_along_axis(W, o4, 1); s /= s.sum(1, keepdims=True); s = np.round(s * 255).astype(int)
    for b in np.unique(o4[s > 0]):
        g = o.vertex_groups.new(name=names[b]); hit = (o4 == b) & (s > 0); i, k = np.nonzero(hit); v = s[i, k]; order = np.argsort(v, kind="stable"); i, v = i[order], v[order]; cut = np.flatnonzero(np.diff(v)) + 1
        for part, val in zip(np.split(i, cut), np.split(v, cut)): g.add(part.tolist(), int(val[0]) / 255, "REPLACE")
def shares(bone, share, many): W = np.zeros((len(bone), many)); np.add.at(W, (np.repeat(np.arange(len(bone)), bone.shape[1]), bone.ravel()), share.ravel()); return W
ONE = {"beret_side", "beret_top"},  # parts that are one surface with two pictures: where they meet the light must not break
def seamless(V, T, M, kinds):
    """Lets the parts of ONE share the points along their common line. M = the number of the material of every triangle, kinds = their names."""
    T = np.array(T)
    for group in ONE: on = np.isin(M, [i for i, k in enumerate(kinds) if k in group]); own = np.unique(T[on]); _, first, same = np.unique(np.round(np.asarray(V)[own] * 1e6).astype(np.int64), axis=0, return_index=True, return_inverse=True); to = np.arange(len(V)); to[own] = own[first][same.ravel()]; T[on] = to[T[on]]
    return T
def mesh(name, V, T, U, mats, M=None, N=None):
    """A mesh from arrays. N = directions of the points, where they are not those of the faces."""
    n = len(T); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, F32).ravel()); me.loops.add(n * 3); me.loops.foreach_set("vertex_index", np.asarray(T, np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32)); [me.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]
    if M is not None: me.polygons.foreach_set("material_index", np.asarray(M, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(calc_edges=True); me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.asarray(U, F32).ravel()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N, F32))
    return o
def bones(rig, J, things):
    """The skeleton: bones turned like those of the normal characters, at the joints of this body."""
    from mathutils import Matrix
    arm = bpy.data.armatures.new("Armature"); o = bpy.data.objects.new("Armature", arm); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); made = []
    for i, n in enumerate(rig.names):
        e = arm.edit_bones.new(n); e.head, e.tail = (0, 0, 0), (0, .06, 0); m = np.eye(4); m[:3, :3], m[:3, 3] = rig.turn[i], J[i]; e.matrix = Matrix(m.tolist()); made.append(e)
        if rig.parent[i] >= 0: e.parent = made[rig.parent[i]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for t in things: t.parent = o; t.modifiers.new("Armature", "ARMATURE").object = o
    return o

# ---------------------------------------------------------------- a whole person
class Bare(person.Face):
    """Only the shape of a head, without its skin."""
    def skin(f): pass
class Folk:
    """head: whose face (a head of tools/heads). body: one of tools/people/bodies.npz. tall = metres without shoes, lift = height of the soles."""
    def __init__(p, name, group, face, body, look, tall=None, lift=0., seat=(0, .006, 0)):
        from wardrobe import Figure
        if look.get("hairline"): person.lower_hairline(group, look["hairline"])
        bpy.ops.wm.read_factory_settings(use_empty=True); p.name, p.group, p.face, p.look, p.seat = name, group, face, dict(man=group == "m", **look), seat; p.b = Body(body, group, tall, lift); p.f = Figure(p.b); p.cloth, p.extra, p.mats = [], [], {}; p.r = np.random.default_rng(sum(map(ord, name))); p.eyes = p.b.eyes.mean(0) + seat; p.at = p.b.rig.at; p.count = {}; p.say = lambda *a: print("FOLK", *a, flush=True)
        W = Bare(face, group, p.look.get("sculpt", ()), p.look.get("ears", .72), None, p.look.get("rest")).W; q = DATA["quads"][DATA["part"] <= 1].astype(int); T = np.concatenate([q[:, [0, 1, 2]], q[q[:, 3] != NO][:, [0, 2, 3]]]); p.skin_of_head = W, T; p.skull = W, T[(W[T][..., 2].min(1) > -.12)]
    def throat(p):
        """The neck of the head as it will be joined to the body, in the standing pose: what a collar goes around."""
        from wardrobe import four
        n = Neck(p.b, p.group, p.seat); W, T = p.skin_of_head; T = T[((W[T][..., 2] < -.055) & (W[T][..., 1] > -.050)).all(1)]; used, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); V = n.pulled(W[used]); T = T[n.height(V[T].mean(1)) > -.002]; return p.b.there(V + n.eyes, *four(n.near(V)[2])), T
    def upright(p):
        """The head as it stands on the body in the standing pose: (points, triangles, and what brings any place on the head there, seen from between the eyes)."""
        from wardrobe import four
        n = Neck(p.b, p.group, p.seat); W, T = p.skin_of_head; V = n.pulled(W); k = ss(n.height(W), .078, .006) * (W[:, 2] < -.07); own = np.zeros((len(V), len(p.at))); own[:, p.at["head"]] = 1 - k; i = np.flatnonzero(k > 0); own[i] += n.near(V[i])[2][:, :len(p.at)] * k[i, None]; one = np.zeros((1, 1), int) + p.at["head"]
        return p.b.there(V + n.eyes, *four(own)), T, lambda P: p.b.there(np.asarray(P, float) + n.eyes, np.repeat(one, len(P), 0), np.ones((len(P), 1)))
    def wear(p, g, name, arms=(), turned=(), double=(), strips=(), thick=.0009, rounds=30, hem=.018, buttons=(), covers=True):
        """Takes a draped garment (garb.Garment in the standing pose): gives its points their bones, its edges a hem, and remembers what it covers. arms = the pieces that follow the arms."""
        import cloths
        f = p.f; names = [x.name for x in g.pieces]; X = g.X.astype(float); sl = np.zeros(g.n, bool); to = np.zeros(g.n, bool); on = np.isin(np.array(names)[g.piece], [n for n in names if n.startswith(tuple(arms) or ("-",))]); sl[g.who[on]] = True; to[g.who[~on]] = True; W = np.zeros((g.n, len(p.at)))
        for who, part in ((to, f.arm < .8), (sl & ~to, f.arm > .25)):
            if who.any(): W[who] = f.shares(X[who], part & (f.head < .5), 0, (np.zeros(0, int), np.zeros(0, int)), True)
        from wardrobe import evened, four
        W = evened(W, g.edge, rounds); bone, share = four(W); U, scale = cloths.packed(g); N = g.normals(); who, lift, T, uv = cloths.made(g, U, turned, hem, thick, double, strips); V = X[who] + N[who] * lift[:, None]; c = dict(name=name, g=g, U=U, scale=scale, who=who, S=V, T=T, uv=uv, bone=bone[who], share=share[who], N=N, W=W, turned=turned, hem=hem, arm=W[:, [i for n, i in p.at.items() if n.startswith(("upperarm", "lowerarm", "hand"))]].sum(1), covers=covers); p.cloth.append(c); p.say(name, len(V), "points", len(T), "triangles")
        for piece, x, y, *more in buttons: i, w, _ = cloths.spot(g, piece, x, y); n = unit((N[i] * w[:, None]).sum(0)); a = (X[i] * w[:, None]).sum(0) + n * (more[0] if more else 0.); up = unit(np.array((0, 0, 1.)) - n * n[2]); c.setdefault("buttons", []).append((a, n, up, four((W[i] * w[:, None]).sum(0)[None])))
        return c
    def covered(p):
        """Which faces of the body are hidden: rays from the skin outwards. An arm that hangs beside the body is not covered by the clothes of the body, so only sleeves count for it."""
        b, f = p.b, p.f; hit = np.zeros(len(b.V), bool); N = point_normals(b.S, triangles(b.Q)); tree = {}
        for arm in (True, False):
            Vs, Ts, n = [], [], 0
            for c in p.cloth:
                if not c["covers"]: continue
                g = c["g"]; T = g.who[g.T]; T = T[c["arm"][T].mean(1) > .15] if arm else T; Vs.append(g.X); Ts.append(T + n); n += g.n
            tree[arm] = BVHTree.FromPolygons(np.concatenate(Vs).tolist(), np.concatenate(Ts).tolist()) if Ts and sum(map(len, Ts)) else None
        side = [np.zeros(3), *(.55 * np.array(q) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]
        for i in range(len(b.V)):
            t = tree[bool(f.arm[i] > .5)]
            if t is None or f.head[i] > .5: continue
            o = Vector(b.S[i] + N[i] * -.004); hit[i] = sum(t.ray_cast(o, Vector(unit(N[i] + d)), .16)[0] is not None for d in side) >= 6
        free = ~hit
        for _ in range(3): q = free[b.Q].any(1); free[np.unique(b.Q[q])] = True
        part = parts_of(b); of = lambda word: np.array([str(q).startswith(word) for q in part]); hand = of("hand"); keep = free[b.Q].any(1) | hand
        if p.shod:
            foot = of("foot"); keep &= ~foot
            if p.shod is not True:  # open shoes: the instep that looks out of them stays
                V, T = (np.concatenate(x) for x in ([v for v, _ in p.shod], [np.asarray(t) + n for (_, t), n in zip(p.shod, np.cumsum([0] + [len(v) for v, _ in p.shod]))])); shoe = BVHTree.FromPolygons(V.tolist(), T.tolist()); seen = np.zeros(len(b.V), bool)
                for i in np.unique(b.Q[foot]): o = Vector(b.S[i] - N[i] * .002); seen[i] = sum(shoe.ray_cast(o, Vector(unit(N[i] + d)), .05)[0] is not None for d in side) < 6
                seen[np.unique(b.Q[seen[b.Q].any(1)])] = True; keep |= foot & seen[b.Q].any(1)
        return keep
    shod, hair = False, None  # shod: the feet are inside shoes; for open shoes the shoes themselves, [(points, triangles)] on the standing person. hair: (hairstyle of hairstyles.py, colour)
    def under_hair(p):
        """The look without the short hair that nobody sees below the long hair of a hairstyle."""
        if not p.hair or "under" in p.look: return p.look
        import hairdo, strands; S = p.cut(); mid = hairdo.SKULL[p.group]; return {**p.look, "under": lambda P: hairdo.scalp(*(P.T * 1000), p.group) - strands.table(S.top, np.degrees(np.arctan2(np.abs(P[:, 0] - mid[0]), -(P[:, 1] - mid[1])))) > 16}
    def cut(p):
        import hairstyles
        return {**hairstyles.STYLES, **hairstyles.STYLES_OF_PEOPLE}[p.hair[0]][1]
    def finish(p, size=None):
        """Builds the skin that shows, the head, and the meshes of the clothes. Gives the skeleton and all meshes."""
        import cloths
        from wardrobe import four
        b, r = p.b, p.r; size = size or 1024 * SHARP; keep = p.covered(); neck = Neck(b, p.group, p.seat, keep); p.limbs = l = Limbs(b, p.look, keep, sum(map(ord, p.name))); p.say("skin that shows:", l.names, len(l.T), "triangles"); pic, bag, things = head(p.name, p.group, p.under_hair(), neck, p.face); names = b.rig.names; hang(things[0], neck.shares, names); [o.vertex_groups.new(name="head").add(list(range(len(o.data.vertices))), 1., "REPLACE") for o in things[1:]]
        c, n, o = l.paint(size); m = skin("skin_limbs", c, n, o); del c, n, o; m["subsurface_mm"] = [float(x) * p.look.get("soft", .46 - .20 * pic.dark) for x in SOFT]; m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.4; nail = skin("nail", *l.nail_picture(min(2048, max(512, size // 4)))); nail.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .35; nail.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .18; N = l.nails(); at = np.cumsum([0, len(l.V)] + [len(x[0]) for x in N]); V = np.concatenate([l.V] + [x[0] for x in N]); T = np.concatenate([l.T] + [x[1] + a for x, a in zip(N, at[1:])]); U = np.concatenate([l.U] + [x[2] for x in N]); M = np.r_[np.zeros(len(l.T), int), np.ones(sum(len(x[1]) for x in N), int)]; W = np.concatenate([shares(l.bone, l.share, len(names))] + [np.eye(len(names))[[x[3]] * len(x[0])] for x in N]); o = mesh(f"{p.name}_skin", V, T, U, [m, nail], M); hang(o, W, names); things.append(o); h = l.hairs(r)
        if h: q = plain("body_hair", linear(hexa(p.look["hair"])) * 1.5, .45); q.use_backface_culling = False; o = mesh(f"{p.name}_body_hair", *h[:3], q); hang(o, shares(*h[3:], len(names)), names); things.append(o)
        p.say("skin painted"); solids = [(b.there(l.V, l.bone, l.share), l.T)] + [(c["S"], c["T"]) for c in p.cloth]; k = np.cumsum([0] + [len(v) for v, _ in solids]); tree = BVHTree.FromPolygons(np.concatenate([v for v, _ in solids]).tolist(), np.concatenate([t + a for (_, t), a in zip(solids, k)]).tolist())
        for c in p.cloth:
            g = c["g"]; X = g.X.astype(float); top = np.zeros(g.n); np.maximum.at(top, c["who"], ((c["S"] - X[c["who"]]) * c["N"][c["who"]]).sum(1)); ao = sky(X + c["N"] * top[:, None], c["N"], tree, 96 if LEVEL[0] == 0 else 64, .14); I, J = g.edge  # seen from the uppermost layer: a pocket lies on the shirt and is not in its own shade
            for _ in range(5): t = np.bincount(np.r_[I, J], np.r_[ao[J], ao[I]], g.n) / np.maximum(np.bincount(np.r_[I, J], minlength=g.n), 1); ao = .5 * ao + .5 * t
            pics = cloths.woven(g, c["U"], c["scale"], size, ao=ao, hems=[x[:2] for x in c["turned"]], hem=c["hem"] * 1000, **c["paint"]); tone = linear(pics[0][::8, ::8, :3].reshape(-1, 3).mean(0)); m = skin(c["name"], *pics, both=True); del pics; B = m.node_tree.nodes["Principled BSDF"]; B.inputs["Sheen Weight"].default_value, B.inputs["Sheen Roughness"].default_value, B.inputs["Sheen Tint"].default_value = 1., .5, (*(c["paint"].get("fuzz", .12) * (.5 + .5 * float(x) / float(max(tone))) for x in tone), 1.)  # GLB files know no weight of the sheen, only its colour
            mats, V, T, U, M, bone, share = [m], c["S"], c["T"], c["uv"], np.zeros(len(c["T"]), int), c["bone"], c["share"]
            for v, t_, u, w in c.get("more", ()): bn, sh = four(w); T = np.vstack([T, t_ + len(V)]); V, U, M, bone, share = np.vstack([V, v]), np.concatenate([U, u]), np.r_[M, np.zeros(len(t_), int)], np.vstack([bone, bn]), np.vstack([share, sh])
            if "buttons" in c:
                q = plain("button", linear(hexa(c.get("button", "#3a3026"))), .28); q.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .4; mats += [q, plain("button_thread", linear(hexa(c.get("button_thread", "#c9bda6"))), .8)]; BV, BT, BU, BM = cloths.button(); up = c.get("button_lift", .0017)
                for a, n, v, (bn, sh) in c["buttons"]: t = r.uniform(0, 6.3); y = v * math.cos(t) + np.cross(n, v) * math.sin(t); x = np.cross(y, n); T = np.vstack([T, BT + len(V)]); V = np.vstack([V, a + n * up + BV[:, :1] * x + BV[:, 1:2] * y + BV[:, 2:] * n]); U = np.concatenate([U, BU]); M = np.r_[M, BM + 1]; bone, share = np.vstack([bone, np.repeat(bn, len(BV), 0)]), np.vstack([share, np.repeat(sh, len(BV), 0)])
            o = mesh(f"{p.name}_{c['name']}", b.back(V, bone, share), T, U, mats, M); hang(o, shares(bone, share, len(names)), names); things.append(o); p.say(c["name"], "painted")
        for title, maker, pictures in p.extra:
            parts = maker(p, l); kinds = list(dict.fromkeys(x[0] for x in parts)); mats = []
            for k in kinds: q = pictures[k](size); mats.append(skin(k, *q[:3]) if isinstance(q, tuple) else q); [mats[-1].node_tree.nodes["Principled BSDF"].inputs[a].__setattr__("default_value", v) for a, v in (q[3] if isinstance(q, tuple) and len(q) > 3 else {}).items()]
            at = np.cumsum([0] + [len(x[1]) for x in parts]); V = np.concatenate([x[1] for x in parts]); T = np.concatenate([x[2] + a for x, a in zip(parts, at)]); U = np.concatenate([x[3] for x in parts]); M = np.concatenate([np.full(len(x[2]), kinds.index(x[0])) for x in parts]); W = np.zeros((len(V), len(names)))
            for x, a in zip(parts, at):
                w = x[4]
                if isinstance(w, tuple): W[a:a + len(x[1]), w[0]] += 1 - w[2]; W[a:a + len(x[1]), w[1]] += w[2]
                elif isinstance(w, np.ndarray): W[a:a + len(x[1])] = w
                else: W[a:a + len(x[1]), w] = 1
            o = mesh(f"{p.name}_{title}", V, seamless(V, T, M, kinds), U.clip(0, 1), mats, M); hang(o, W, names); things.append(o)
        if p.hair:
            import hairdo
            style, colour, *_ = (*p.hair, None) if len(p.hair) == 1 else p.hair; o = hairdo.hairdo(style, p.group, p.cut(), colour or "#2a201b"); o.name = o.data.name = f"{p.name}_hair"; o.data.transform(__import__("mathutils").Matrix.Translation(Vector(p.eyes + hairdo.BONE[p.group]))); o.vertex_groups.new(name="head").add(list(range(len(o.data.vertices))), 1., "REPLACE"); things.append(o)
        rig = bones(b.rig, b.J, things); p.rig, p.things = rig, things; p.say("triangles:", {o.name: len(o.data.polygons) for o in things}); return rig, things
    def save(p, clips=("idle", "wait", "talk", "talk_2", "walk", "stroll", "run")): rig, things = p.finish(); save_person(p.name, rig, things, (p.b, clips))
def posed(rig, body):
    """Brings the skeleton into the standing pose of the body."""
    from mathutils import Matrix
    r = body.rig; E, G = np.tile(np.eye(4), (len(r.names), 1, 1)), np.tile(np.eye(4), (len(r.names), 1, 1)); E[:, :3, :3], E[:, :3, 3] = r.turn, body.J; G[:, :3, :3], G[:, :3, 3] = body.D @ r.turn, body.j; inv = np.linalg.inv
    for i, n in enumerate(r.names): q = r.parent[i]; a, b = (E[i], G[i]) if q < 0 else (inv(E[q]) @ E[i], inv(G[q]) @ G[i]); rig.pose.bones[n].matrix_basis = Matrix((inv(a) @ b).tolist())
WHOLE, CLOSE = ((-22, 4, 0, 0, .87, 4.7), (22, 4, 0, 0, .87, 4.7)), (-26, 5, .0, -.04, 1.45, 1.25)  # for photo.py: from the front and, turned round, from the back; then head, collar, and chest
def standing(size, pixels):
    """The studio of `portrait` for a whole person: the same lamps, further away, and a floor. People who were loaded from a file stand as at the beginning of their quiet clip."""
    cam = portrait(size, pixels, at=(0, -.05, 1.0)); mid = Vector((0, -.05, 1.0)); cam.data.dof.use_dof = False; sc = bpy.context.scene
    for l in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name != "_spot"]: l.location = Vector((0, -.05, 1.05)) + (l.location - mid) * 2.1; l.data.size *= 2.1; l.data.size_y *= 2.1; l.data.energy *= 4.4
    me = bpy.data.meshes.new("_floor"); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 2.6, 0), (-9, 2.6, 0)], [], [(0, 1, 2, 3)]); me.materials.append(plain("_floor", (.16, .165, .17), .8)); sc.collection.objects.link(bpy.data.objects.new("_floor", me)); bpy.data.objects["_canvas"].location.z = 1.2; bpy.data.objects["_canvas"].scale.x = 1.5
    for o in [o for o in bpy.data.objects if o.type == "ARMATURE" and o.animation_data]:
        d = o.animation_data; quiet = next((x for t in d.nla_tracks for x in t.strips if t.name.split(".")[0].endswith("idle") or x.action and x.action.name.split(".")[0].endswith("idle") or x.action and x.action.name.startswith("idle")), None)
        for t in d.nla_tracks: t.mute = True
        if quiet:
            d.action = quiet.action
            if hasattr(d, "action_slot") and quiet.action_slot: d.action_slot = quiet.action_slot
        print("HERO stands", o.name, d.action.name if d.action else "without a clip", flush=True)
    sc.frame_set(1); return cam
