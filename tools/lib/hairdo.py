"""Hair for a close camera: the eleven hairstyles again, now lock by lock and hair by hair. strands.py lets them grow; here the locks become narrow strips with a picture of single hairs, thousands of hairs become shapes of their own, and the hair gets its shine.
A hairstyle has the origin of the normal model (the head bone), so it fits the same heads. Its colour is the base colour factor of the material "hair", as before."""
import bmesh, bpy, importlib.util, math, os, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from ground import F32, HERO, PICTURES, SHARP, TMP, hexa, save
from complexion import *
from solid import LEVEL
import person, strands
from person import DATA, SKULL, Bag, Face, plain, point_normals, portrait, scalp
from strands import ss, unit
SHAPES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero", "shapes"); BONE = {"m": np.array((0, .0858, -.0989)), "f": np.array((0, .0858, -.0898))}; COLS, SOLID = 16, 8; KINDS = [58] * 8 + [40] * 3 + [20] * 2 + [9] * 2  # hairs in every column of the picture; the last column holds plain tones for the single hairs

# ---------------------------------------------------------------- the head below
class Shell(Face):
    def skin(f): pass
def look_of(name): q = importlib.util.spec_from_file_location(name, os.path.join(SHAPES, f"{name}.py")); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m.LOOK
def under(group):
    """The skin that the hair grows from: the outermost of all heads of the group, so that the hair lies on the forehead and on the skull of every one of them. Below the brows it is one face."""
    names = [f"head_{'man' if group == 'm' else 'woman'}_0{i}" for i in range(1, 6 if group == "m" else 5)]; F = []
    for n in names: L = look_of(n); F.append(Shell(n, group, L.get("sculpt", ()), L.get("ears", .72), None, L.get("rest", {"smile": .1})))
    Q = DATA["quads"][DATA["part"] <= 1].astype(int); k = Q[:, 3] != 65535; T = np.concatenate([Q[:, :3], Q[k][:, [0, 2, 3]]]); W = np.stack([f.W - f.origin + BONE[group] for f in F]); c = SKULL[group]; i = np.linalg.norm(W - c, axis=2).argmax(0); hull = W[i, np.arange(W.shape[1])]; k = (ss(hull[:, 1], .035, .010) * ss(hull[:, 2], .058, .034))[:, None]; V = (W[1] * k + hull * (1 - k))[: int(T.max()) + 1]; return V, T, point_normals(V, T)
def ears_of(V):
    """The upper edge of the ears in side view, from the front to the back: [(y, z)]."""
    face = DATA["part"] == 0; Q = DATA["quads"][face].astype(int); u = DATA["uv"][DATA["corners"][face].astype(int)] / 9000.; a, v = np.abs(u[..., 0] - .5), u[..., 1]; k = (a > .392) & (v > .47) & (v < .69) & (Q < len(V)); E = V[np.unique(Q[k])]; ys = np.linspace(E[:, 1].min(), E[:, 1].max(), 12); w = (ys[1] - ys[0]) * .75; return np.array([(y, E[np.abs(E[:, 1] - y) < w, 2].max()) for y in ys])
def field_of(group, V, T, N, long):
    keep = V[T].mean(1)[:, 2] > -.175; Q = T[keep]; tree = BVHTree.FromPolygons(V.tolist(), Q.tolist())
    def nearest(P):
        a, b = np.empty_like(P), np.empty_like(P)
        for i, q in enumerate(P.tolist()): l, n, j, _ = tree.find_nearest(q); a[i] = l; b[i] = n
        return a, b
    return strands.Field(nearest, more=strands.shoulders if long else None)
def scalp_of(group, V, T, N, r):
    A = V[T]; mid = A.mean(1); area = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); q = mid * 1000; e = scalp(q[:, 0], q[:, 1], q[:, 2], group); ear = (np.abs(mid[:, 0]) > .066) & (mid[:, 2] < .02) & (mid[:, 1] > .02) & (mid[:, 1] < .12) & (np.abs(N[T].mean(1)[:, 0]) < .55); w = area * ss(e, -3.5, 5.) * (mid[:, 2] > -.10) * (mid[:, 1] > -.06) * ~ear; w /= w.sum(); c = SKULL[group]
    def f(n): t = r.choice(len(T), n, p=w); b = r.dirichlet((1, 1, 1), n); P = (A[t] * b[..., None]).sum(1); x = P * 1000; return P, scalp(x[:, 0], x[:, 1], x[:, 2], group), np.degrees(np.arctan2(np.abs(P[:, 0] - c[0]), -(P[:, 1] - c[1])))
    return f

# ---------------------------------------------------------------- the picture of the hairs
def locks(size, curly=False, mm=4.2, hair=.082, seed=11):
    """Locks side by side, from the roots (lower edge) to the tips: tones with coverage (sRGB, alpha) and normals. Every size is drawn anew, because hairs thinner than a pixel would vanish."""
    r = np.random.default_rng(seed); w = size // COLS; per = w / mm; A, C, N, Y = np.zeros((size, size), F32), np.full((size, size), .5, F32), np.zeros((size, size), F32), np.zeros((size, size), F32); t = ((np.arange(size) + .5) / size).astype(F32); rows = np.arange(size)[:, None]; root = .50 + .50 * ss(t, 0, .10)
    for c, many in enumerate(KINDS):
        knots = r.uniform(.10, .90, 5 if many > 30 else 3); order = r.permutation(many)
        for z, i in enumerate(order):
            x0 = (i + r.uniform(.1, .9)) / many * .94 + .03; own = knots[np.abs(knots - x0).argmin()] + r.normal(0, .035); end = 1. if r.random() < .16 else r.uniform(.30, 1.) ** .55; begin = r.uniform(0, .06) * (r.random() < .85); lean = r.normal(0, .15) + .10 * np.sin(t * r.uniform(9, 26) + r.uniform(0, 6.28)); pull = r.uniform(.25, .8); a, f, ph = r.uniform(.004, .022) * (2.2 if curly else 1), r.uniform(4, 13), r.uniform(0, 6.28); x = (x0 + (own - x0) * pull * ss(t, .1, 1.) ** 1.3 + a * np.sin(t * f + ph) * ss(t, 0, .3) + r.normal(0, .03) * t * t) * (w - 4) + 2; thick = max(hair * per * r.uniform(.75, 1.2), 1.7) / 2 * np.clip((end - t) / .16, 0, 1) ** .6 * np.clip((t - begin) / .02 + .25, 0, 1)
            k = int(math.ceil(thick.max())) + 2; at = np.floor(x).astype(int)[:, None] + np.arange(-k, k + 1)[None]; d = (at + .5 - x[:, None]) / np.maximum(thick, 1e-3)[:, None]; cover = np.clip((1 - np.abs(d)) * thick[:, None] + .5, 0, 1) * ((t < end) & (t >= begin))[:, None]; ok = (at >= 0) & (at < w) & (cover > 0); R = np.broadcast_to(rows, at.shape)[ok]; Q = at[ok] + c * w; cov = cover[ok].astype(F32); front = cov > .45; depth = .42 + .58 * (z + 1) / many; tone = np.broadcast_to((r.uniform(.72, 1.12) * depth * root)[:, None], at.shape)[ok]
            A[R, Q] = np.maximum(A[R, Q], cov); C[R[front], Q[front]] = tone[front]; N[R[front], Q[front]] = d[ok][front].clip(-1, 1); Y[R[front], Q[front]] = np.broadcast_to(lean[:, None], at.shape)[ok][front]
        s = slice(c * w, c * w + w); C[:, s] = np.where(A[:, s] > .01, C[:, s], .5 * root[:, None])
    s = w // SOLID
    for k in range(SOLID): q = slice((COLS - 1) * w + k * s, (COLS - 1) * w + (k + 1) * s if k < SOLID - 1 else size); C[:, q] = (.55 + .60 * k / (SOLID - 1)) * root[:, None]; A[:, q] = 1; N[:, q] = 0; Y[:, q] = 0
    nx, ny = N * .72, Y.clip(-.4, .4); return np.dstack([srgb(np.repeat(C[..., None], 3, 2).clip(0, 1)), A]).astype(F32), np.dstack([nx, ny, np.sqrt(1 - nx * nx - ny * ny)]).astype(F32)
def hair(colour, curly=False, rough=.50, shine=.62):
    """The material: one colour for all, tones and single hairs from the picture, and a shine that runs across the hairs."""
    size = 1024 * SHARP; c, n = locks(size, curly); m = bpy.data.materials.new("hair"); m.use_nodes = True; N, link = m.node_tree.nodes, m.node_tree.links.new; b = N["Principled BSDF"]
    def image(kind, a, alpha, data): im = save(f"hair_{kind}", a, alpha); im.colorspace_settings.name = "Non-Color" if data else "sRGB"; t = N.new("ShaderNodeTexImage"); t.image = im; return t
    t = image("color", c, True, False); q = image("normal", n * .5 + .5, False, True); del c, n
    if HERO:
        sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); from pack import write
        for k in range(1, len(PICTURES)): c, n = locks(size >> k, curly); PICTURES[k]["hair_color"], PICTURES[k]["hair_normal"] = write(f"{TMP}/hair_color_{k}", c, 0), write(f"{TMP}/hair_normal_{k}", n * .5 + .5, 97)
    x = N.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*map(float, linear(hexa(colour))), 1); link(t.outputs[0], x.inputs[6]); link(x.outputs[2], b.inputs["Base Color"]); s = N.new("ShaderNodeMath"); s.operation, s.inputs[1].default_value = "GREATER_THAN", .25; link(t.outputs[1], s.inputs[0]); link(s.outputs[0], b.inputs["Alpha"]); d = N.new("ShaderNodeNormalMap"); link(q.outputs[0], d.inputs[1]); link(d.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Anisotropic"].default_value, b.inputs["IOR"].default_value = rough, shine, 1.55; m.surface_render_method = "DITHERED"; m.use_backface_culling = False; return m

# ---------------------------------------------------------------- strips
def strips(C, out, wide, col, r, roll=.28, round_=.55, taper=(.55, 1., .80), solid=False):
    """A strip along every hair of C (hairs x rows x 3), lit as if it was round. Gives points, triangles, corners in the picture, normals."""
    n, m, _ = C.shape; tan = unit(np.gradient(C, axis=1)); side = unit(np.cross(tan, out)); a = r.normal(0, roll, (n, 1, 1)); side = unit(side * np.cos(a) + unit(np.cross(side, tan)) * np.sin(a)); arc = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=-1), 1)], 1); t = arc / np.maximum(arc[:, -1:], 1e-9); w = np.asarray(wide).reshape(-1, 1) * (np.interp(t, (0, .12, .75, 1), (0, taper[1], taper[1], taper[2])) + taper[0] * np.clip(1 - t / .12, 0, 1)); V = np.stack([C - side * w[..., None] / 2, C + side * w[..., None] / 2], 2); up = unit(out - (out * tan).sum(-1, keepdims=True) * tan * .6); N = np.stack([unit(up - side * round_), unit(up + side * round_)], 2)
    if solid: u0 = ((COLS - 1) + (col + .5) / SOLID) / COLS; u = np.stack([u0 - .1 / SOLID / COLS, u0 + .1 / SOLID / COLS], -1)
    else: flip = r.random(n) < .5; a_, b_ = (col + .02) / COLS, (col + .98) / COLS; u = np.stack([np.where(flip, b_, a_), np.where(flip, a_, b_)], -1)
    U = np.stack([np.broadcast_to(u[:, None], (n, m, 2)), np.broadcast_to(t[..., None], (n, m, 2)).clip(.002, .998)], -1).reshape(-1, 2); j = np.arange(m - 1); q = np.stack([2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2], -1)[None] + (np.arange(n) * 2 * m)[:, None, None]; q = q.reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return V.reshape(-1, 3), T, U[T], N.reshape(-1, 3), t
def band(tie, r):
    """An elastic hair tie: a thin cord, wound a few times."""
    n, m = 260, 8; a = np.linspace(0, 2 * np.pi * 4.3, n); b = np.linspace(0, 2 * np.pi, m, endpoint=False); R = .0122 + .0009 * np.sin(a * .73 + 1); c = np.stack([R * np.cos(a), .0042 * np.sin(a * .232 + .4) + .0012 * np.sin(a), R * np.sin(a)], -1); d = unit(np.gradient(c, axis=0)); o = unit(c * (1, 0, 1)); s = np.cross(d, o); k = .00135; V = c[:, None] + k * (np.cos(b)[None, :, None] * o[:, None] + np.sin(b)[None, :, None] * s[:, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing="ij"); q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return V.reshape(-1, 3) + np.array(tie) + (0, .002, -.001), T, np.zeros((len(T), 3, 2))
def hairdo(name, group, S, colour="#2a201b"):
    """Grows the hairstyle S and gives it as one object."""
    seed = sum(map(ord, name)); r = np.random.default_rng(seed); lean = LEVEL[0] > 0; long = S.length > .25; V, T, N = under(group); field = field_of(group, V, T, N, long); field.ears = ears_of(V) if S.comb == "tie" else None; skull = SKULL[group]; say = lambda *a: print("HAIR", *a, flush=True); say(name, "field", field.d.shape); sets = strands.head_of_hair(S, scalp_of(group, V, T, N, r), field, skull, r, .40 if lean else 1.); b, normals, tones = Bag(), [], []
    if lean and not S.curl: sets = [(C[:, np.unique(np.r_[np.arange(0, C.shape[1], 2), C.shape[1] - 1])], k) for C, k in sets]  # the light copy bends its hairs in half as many places
    for C, kind in sets:
        n = len(C)
        if not n: continue
        out = strands.outward(C, field, skull)
        if kind < 2: col = r.choice(15, n, p=(np.array([1.] * 8 + [.5] * 3 + [0] * 4) / 9.5 if kind == 0 else np.array([.55] * 8 + [1.] * 3 + [.9] * 2 + [.8] * 2) / 10.8)); wide = S.wide * r.uniform(.75, 1.3, n) * (1.35 if kind == 0 else 1.) * (1.55 if lean else 1.); q = C[:, 0]; a = np.degrees(np.arctan2(np.abs(q[:, 0] - skull[0]), -(q[:, 1] - skull[1]))); edge = scalp(*(q.T * 1000), group) - strands.table(S.top, a) < (5 if kind else 2.5); col = np.where(edge, r.integers(11, 15, n), col); wide = np.where(edge, wide * .72, wide); v, t, u, nn, _ = strips(C, out, wide, col, r, taper=(np.where(edge | (S.bangs is not None and kind == 1), .22, .6)[:, None], 1., S.tip)); tone = np.repeat(r.uniform(.78, 1.12, n) * (.62 if kind == 0 else 1.), 2 * C.shape[1])
        else: v, t, u, nn, _ = strips(C, out, r.uniform(.000075, .000125, n) * (1.6 if lean else 1.) * (.75 if kind == 3 else 1.), r.integers(0, SOLID, n), r, roll=1.2, round_=.8, taper=(1., 1., .25), solid=True); tone = np.ones(len(v))
        b.add(v, t, u, "hair"); normals.append(nn); tones.append(tone)
    mats = {"hair": hair(colour, bool(S.curl))}
    if S.tail: v, t, u = band(S.tie, r); b.add(v, t, u, "hair_tie"); mats["hair_tie"] = plain("hair_tie", (.012, .012, .014), .8); normals.append(point_normals(v, t)); tones.append(np.ones(len(v)))
    if S.bun:  # what is dark between the turns of the bun
        R, high = S.bun[:2]; tie, axis, e1, e2 = strands.bun_place(S, field); i, j = 13, 40; p, q = np.meshgrid(np.linspace(0, np.pi, i), np.arange(j) / j * 2 * np.pi, indexing="ij"); v = tie + axis * high * .02 + ((np.cos(p) * high * .52)[..., None] * axis + (np.sin(p) * R * .66 * np.cos(q))[..., None] * e1 + (np.sin(p) * R * .66 * np.sin(q))[..., None] * e2); v = v.reshape(-1, 3); g = np.stack([x.ravel() for x in np.meshgrid(np.arange(i - 1), np.arange(j), indexing="ij")], 1); c = lambda a, b_: (g[:, 0] + a) * j + (g[:, 1] + b_) % j; t = np.concatenate([np.stack([c(0, 0), c(1, 0), c(1, 1)], 1), np.stack([c(0, 0), c(1, 1), c(0, 1)], 1)]); w = v[t]; t = t if ((w.mean(1) - v.mean(0)) * np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])).sum() > 0 else t[:, ::-1]; b.add(v, t, np.full((len(t), 3, 2), ((COLS - 1) + .5 / SOLID) / COLS), "hair"); normals.append(unit(v - v.mean(0))); tones.append(np.full(len(v), .30))
    o = b.object(name, mats, BONE[group], None); o.data.normals_split_custom_set_from_vertices(np.concatenate(normals).astype(F32)); a = o.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); q = np.ones((len(o.data.vertices), 4), F32); q[:, :3] = np.concatenate(tones)[:, None]; a.data.foreach_set("color", q.ravel()); o.data.color_attributes.active_color = a; say(name, {k: sum(len(c) for c, j in sets if j == k) for k in range(4)}, "triangles", len(o.data.polygons)); return o
def release_hair(name, group, S, colour="#2a201b"):
    from release import save_hero
    bpy.ops.wm.read_factory_settings(use_empty=True); save_hero(name, hairdo(name, group, S, colour))

# ---------------------------------------------------------------- the photo
def worn(face, shirt=True):
    """The studio of the heads, with somebody who wears the hair."""
    def stage(size, pixels):
        cam = portrait(size, pixels); L = dict(look_of(face)); group = "m" if "_man_" in face else "f"; rig, things = person.head(face, group, L)
        for o in things:
            for m in o.data.materials:
                mm = m.get("subsurface_mm"); q = m.node_tree.nodes["Principled BSDF"]
                if mm: q.inputs["Subsurface Weight"].default_value, q.inputs["Subsurface Radius"].default_value, q.inputs["Subsurface Scale"].default_value = 1., [x / max(mm) for x in mm], max(mm) / 1000
        shirt and bust(group, things)
        return cam
    return stage
RIM = lambda y: -.170 + .5 * np.clip(y - .045, 0, .095)  # height of the edge of the shirt on the skin, from the front to the nape
def collar(P, far):
    """How far places are above the edge of the shirt, negative where the shirt is. The edge runs round the neck on a funnel that opens upwards, so that it cuts the neck as cleanly as the shoulders. far = what neck() gives."""
    return (P[..., 2] - RIM(P[..., 1]) - .8 * far(P)) / 1.28
def neck(tree, middle=.092, many=96):
    """How far the skin of the neck is from its middle, in every direction and at every height around the collar. Where the neck of the head ends it goes on as it was. Gives a function: how far places are from the neck."""
    a = np.arange(many) / many * 2 * np.pi; zs = np.arange(-.215, -.085, .003); R = np.full((len(zs), many), np.nan)
    for j, t in enumerate(a):
        d = (float(np.sin(t)), -float(np.cos(t)), 0.)
        for i, z in enumerate(zs):
            if z > RIM(middle + d[1] * .052) + .014: break  # the jaw is not part of the neck
            p, n, _, far = tree.ray_cast((d[0] * .012, middle + d[1] * .012, float(z)), d, .11)
            if p is not None and n[0] * d[0] + n[1] * d[1] > .1: R[i, j] = far + .012
    for j in range(many):
        ok = np.flatnonzero(~np.isnan(R[:, j]))
        if len(ok): R[:, j] = np.interp(zs, zs[ok], R[ok, j])
    ok = ~np.isnan(R[0]); R = np.stack([np.interp(a, a[ok], q[ok], period=2 * np.pi) for q in R])
    for _ in range(12): R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    for _ in range(6): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    def far(P):
        x, y = P[..., 0], P[..., 1] - middle; r = np.hypot(x, y); u = (np.arctan2(x, -y) / (2 * np.pi) * many) % many; v = np.clip((P[..., 2] - zs[0]) / .003, 0, len(zs) - 1.001); i, j = v.astype(int), u.astype(int) % many; p, q = v - i, u - np.floor(u); k = (j + 1) % many; return (r - ((R[i, j] * (1 - q) + R[i, k] * q) * (1 - p) + (R[i + 1, j] * (1 - q) + R[i + 1, k] * q) * p)) * .96
    return far
def bust(group, things):
    """Shoulders in a plain dark T-shirt, so that long hair has something to lie on. Its collar follows the neck of the head and runs out into shoulders of its own."""
    import openvdb as vdb
    bone = BONE[group]; P, T = [], []
    for o in things: me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get("co", v); k = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", k); q = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", q); skin = [i for i, m in enumerate(me.materials) if m and m.name.startswith("skin")]; T.append(k.reshape(-1, 3)[np.isin(q, skin) if len(me.materials) else slice(None)] + sum(map(len, P))); P.append(v.reshape(-1, 3) + bone)
    P, T = np.concatenate(P), np.concatenate(T); T = T[P[T][..., 2].max(1) < -.070]; far = neck(BVHTree.FromPolygons(P.tolist(), T.tolist()))
    for o in things:  # what the shirt covers is taken away
        bm = bmesh.new(); bm.from_mesh(o.data); X = np.array([v.co for v in bm.verts]) + bone; bm.verts.ensure_lookup_table(); gone = [bm.verts[i] for i in np.flatnonzero((X[:, 2] < -.09) & (collar(X, far) < -.009))]
        if gone: bmesh.ops.delete(bm, geom=gone, context="VERTS"); bm.to_mesh(o.data)
        bm.free()
    h = .003; lo = np.array((-.30, -.14, -.54)); n = np.ceil((np.array((.30, .26, -.10)) - lo) / h).astype(int); g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).astype(F32); edge = collar(g, far); wide = strands.shoulders((g - np.array((0, .010, 0), F32)) * np.array((.93, 1, 1), F32) if group == "m" else g); wide = wide + .022 * ss(edge, -.045, -.004); a = far(g); d = -np.logaddexp(-110 * np.clip(a, -.3, .3), -110 * np.clip(wide, -.3, .3)) / 110; hem = .0010 * ss(np.abs(-edge - .0145), .0016, .0004)  # the seam of the ribbed collar
    d = d - .0040 - .0010 * ss(edge, -.0165, -.0135) + hem; grid = vdb.FloatGrid(background=1.); grid.copyFromArray(np.maximum(d, np.maximum(edge, -(g[..., 2] + .52))).astype(F32)); P, tri, quad = grid.convertToPolygons(0.); P = P.astype(float) * h + lo; E = np.concatenate([np.roll(f, -k, 1)[:, :2] for f in (np.asarray(tri, np.int64), np.asarray(quad, np.int64)) if len(f) for k in range(f.shape[1])]); E = np.unique(np.sort(E, 1), axis=0); E = np.concatenate([E, E[:, ::-1]]); near = np.flatnonzero(np.abs(collar(P, far)) < .016); E = E[np.isin(E[:, 0], near)]; many = np.maximum(np.bincount(E[:, 0], minlength=len(P)), 1); soft = .6 * ss(-np.abs(collar(P, far)), -.014, -.004)[:, None]
    for _ in range(18): P = P + soft * (np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) for i in range(3)], 1) / many[:, None] - P)  # the edge of the collar is even and round, without the steps of the grid
    P = P - bone; me = bpy.data.meshes.new("_shirt"); me.from_pydata(P.tolist(), [], [tuple(map(int, f)) for f in quad] + [tuple(map(int, f)) for f in tri]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); m = plain("_shirt", (.024, .027, .032), .92); m.use_backface_culling = False; N, link = m.node_tree.nodes, m.node_tree.links.new; x, c, k = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexCoord"), N.new("ShaderNodeBump"); x.inputs["Scale"].default_value = 900.; k.inputs["Strength"].default_value, k.inputs["Distance"].default_value = .5, .0004; link(c.outputs["Object"], x.inputs[0]); link(x.outputs[0], k.inputs["Height"]); link(k.outputs[0], N["Principled BSDF"].inputs["Normal"]); N["Principled BSDF"].inputs["Sheen Weight"].default_value = .15; me.materials.append(m); o = bpy.data.objects.new("_shirt", me); bpy.context.scene.collection.objects.link(o); s = o.modifiers.new("s", "SMOOTH"); s.iterations = 2; return o
