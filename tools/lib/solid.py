"""Modelling for machines: bodies that flow into each other like cast, forged, and welded metal, flat parts with rounded rims, turned parts, hoses, and screws.
Design coordinates as in shapes.py: s = forward, x = left/right, z = up, in metres. A Piece is a bag of triangles in these coordinates; to_object() turns pieces into a mesh.
DETAIL=0 is the hero model, 1 the normal one, 2 and 3 are the lighter versions."""
import bpy, math, os, numpy as np, openvdb
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from shapes import curve_part, material
LEVEL = [int(os.environ.get("DETAIL", 1))]
ROUND, COUNT, LOOSE = (.62, .30, .20, .14), (.32, .052, .018, .007), (1e-5, 9e-5, 3.5e-4, 1e-3)  # segments, triangles of free forms, and how far an outline may stray
GRID = [1., 1.25, 1.8, 2.6]  # how wide the grid of a free form is, compared to the number in the code
STEP = [0.]  # width of that grid while a light version is made; a rim narrower than it cannot be drawn, so it becomes a sharp edge instead of a ragged one
def fine(r): return 0. if np.isscalar(r) and 0 < r < 1.3 * STEP[0] else r
def seg(n, least=6): return max(least, int(round(n * ROUND[LEVEL[0]] / 2)) * 2)
def pick(*a): return a[min(LEVEL[0], len(a) - 1)]
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
dot = lambda a, b: (a * b).sum(-1)
def ids(P):
    """Equal places get the same number (to a thousandth of a millimetre)."""
    q = np.round(np.asarray(P).reshape(-1, 3) * 1e6).astype(np.int64); q = np.ascontiguousarray(q); return np.unique(q.view(np.dtype((np.void, 24))).ravel(), return_index=True, return_inverse=True)[1:]
def shade(P, angle=40):
    """Normals of the corners: the faces around a point share one while they turn less than `angle`. Large faces count more, so flat sides stay flat next to rounded rims."""
    n = len(P); c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(c, axis=1); F = c / np.maximum(area, 1e-20)[:, None]; e = unit(np.roll(P, -1, 1) - P); w = (np.arccos(np.clip(-dot(e, np.roll(e, 1, 1)), -1, 1)) * area[:, None]).ravel() + 1e-20
    first, v = ids(P); v = v.ravel(); order = np.argsort(v, kind="stable"); count = np.bincount(v, minlength=len(first)); start = np.r_[0, np.cumsum(count)[:-1]]; out = np.empty((n * 3, 3)); lim = math.cos(math.radians(angle))
    for k in np.unique(count):
        g = np.flatnonzero(count == k)
        for part in np.array_split(g, max(1, len(g) * k * k // 4000000)): rows = order[start[part][:, None] + np.arange(k)]; f = F[rows // 3]; near = np.einsum("gia,gja->gij", f, f) > lim; near |= np.eye(k, dtype=bool); out[rows] = np.einsum("gij,gj,gja->gia", near, w[rows], f)
    bad = np.linalg.norm(out, axis=1) < 1e-14; out[bad] = np.repeat(F, 3, 0)[bad]; return unit(out).reshape(-1, 3, 3)
NAMES, SHADE = [], {}  # SHADE[material] = function (places n x 3, as Blender counts them) -> how much light the colour gives back there, n x 3, 0..1: dirt and wear that belong to a place, not to a picture
def number(name):
    if name not in NAMES: NAMES.append(name)
    return NAMES.index(name)
class Piece:
    """Triangles: places P, normals N, texture coordinates U, material numbers M."""
    def __init__(p, P, mat, N=None, U=None, smooth=40): p.P = np.asarray(P, float).reshape(-1, 3, 3); n = len(p.P); p.N = shade(p.P, smooth) if N is None else np.asarray(N, float).reshape(-1, 3, 3); p.U = np.full((n, 3, 2), np.nan) if U is None else np.asarray(U, float).reshape(-1, 3, 2); p.M = np.full(n, number(mat)) if isinstance(mat, str) else np.asarray(mat)
    def copy(p): q = object.__new__(Piece); q.P, q.N, q.U, q.M = p.P.copy(), p.N.copy(), p.U.copy(), p.M.copy(); return q
    def to(p, o=(0, 0, 0), a=(1, 0, 0), b=(0, 1, 0), c=(0, 0, 1)):
        """Places the piece: o = where its zero goes, a, b, c = what its s, x, and z directions become."""
        A = np.array([a, b, c], float); q = p.copy(); q.P = p.P @ A + np.asarray(o, float); q.N = unit(p.N @ np.linalg.inv(A).T); return q._flip() if np.linalg.det(A) < 0 else q
    def _flip(p): p.P, p.N, p.U = p.P[:, ::-1], p.N[:, ::-1], p.U[:, ::-1]; return p
    def over(p):
        """The same surface seen from its other side."""
        q = p.copy()._flip(); q.N = -q.N; return q
    def aim(p, o, axis, up=(0, 0, 1)):
        """Turns the x direction, along which plates and turned parts are made, to `axis`."""
        b = unit(np.asarray(axis, float)); u = np.asarray(up, float); u = u if abs(b @ unit(u)) < .98 else np.array((1., 0, 0)); a = unit(np.cross(b, u)); return p.to(o, a, b, np.cross(a, b))
    def move(p, *o): return p.to(o)
    def turn(p, degrees, axis=(0, 1, 0), at=(0, 0, 0)): k = unit(np.asarray(axis, float)); t = math.radians(degrees); c, s = math.cos(t), math.sin(t); R = [unit_ * c + np.cross(k, unit_) * s + k * (k @ unit_) * (1 - c) for unit_ in np.eye(3)]; at = np.asarray(at, float); return p.to(at - at @ np.array(R), *R)
    def mirror(p): return p.to(b=(0, -1, 0))
    def both(p): return bag(p, p.mirror())
    def ring(p, n, axis=(0, 1, 0), at=(0, 0, 0), start=0): return bag(*(p.turn(start + 360 * i / n, axis, at) for i in range(n)))
    def paint(p, mat, where=None): q = p.copy(); q.M[slice(None) if where is None else where(p.P.mean(1))] = number(mat); return q
    def uv(p, f): q = p.copy(); q.U = np.asarray(f(p.P, p.N), float); return q
    def box(p): return p.P.reshape(-1, 3).min(0), p.P.reshape(-1, 3).max(0)
def bag(*pieces):
    """Several pieces as one."""
    out = []
    for p in pieces: out += [p] if isinstance(p, Piece) else [bag(*p)] if p else []
    q = object.__new__(Piece); none = dict(P=np.zeros((0, 3, 3)), N=np.zeros((0, 3, 3)), U=np.zeros((0, 3, 2)), M=np.zeros(0, int))
    for k in "PNUM": setattr(q, k, np.concatenate([getattr(p, k) for p in out]) if out else none[k])
    return q
def to_object(name, *pieces, at=(0, 0, 0)):
    """A Blender object whose origin sits at `at`. Triangles without texture coordinates get box projected ones, 1 unit = 1 metre."""
    p = bag(*pieces); P = p.P - np.asarray(at, float); ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-13; v = ids(P)[1].reshape(-1, 3); ok &= (v[:, 0] != v[:, 1]) & (v[:, 1] != v[:, 2]) & (v[:, 0] != v[:, 2]); P, N, U, M = P[ok], p.N[ok], p.U[ok].copy(), p.M[ok]; n = len(P);  # Blender crashes on a triangle that uses a point twice
    no = np.isnan(U[:, 0, 0]); ax = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1); plain = np.where((ax == 0)[:, None, None], P[..., [1, 2]], np.where((ax == 1)[:, None, None], P[..., [0, 2]], P[..., [1, 0]])); U[no] = plain[no]
    turn = lambda a: np.stack([a[..., 1], -a[..., 0], a[..., 2]], -1); first, v = ids(P); v = v.reshape(-1, 3); again = np.ones(n, bool); again[np.unique(np.sort(v, 1), axis=0, return_index=True)[1]] = False; own, w = np.unique(v[again], return_inverse=True); v[again] = len(first) + w.reshape(-1, 3); first = np.r_[first, first[own]]  # the back of a leaf gets points of its own, or the export drops it as a double
    me = bpy.data.meshes.new(name); me.vertices.add(len(first)); me.vertices.foreach_set("co", turn(P).reshape(-1, 3)[first].astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set("vertex_index", v.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32)); used, slot = np.unique(M, return_inverse=True)
    for i in used: me.materials.append(material(NAMES[i]))
    me.polygons.foreach_set("material_index", slot.astype(np.int32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.uv.foreach_set("vector", U.astype(np.float32).ravel()); me.normals_split_custom_set(turn(N).reshape(-1, 3).astype(np.float32)); o = bpy.data.objects.new(name, me); o.location = (at[1], -at[0], at[2]); bpy.context.scene.collection.objects.link(o)
    if any(NAMES[i] in SHADE for i in used):
        Q = turn(P).reshape(-1, 3) + np.array(o.location); c = np.ones((n * 3, 4), np.float32); at_ = np.repeat(M, 3)
        for i in used:
            if NAMES[i] in SHADE: k = at_ == i; c[k, :3] = SHADE[NAMES[i]](Q[k])
        me.color_attributes.new("Color", "BYTE_COLOR", "CORNER").data.foreach_set("color", np.clip(c, 0, 1).ravel()); me.update()
    return o

# ---------------------------------------------------------------- bodies as distance fields: negative inside, positive outside
class Field:
    def __init__(f, fn, lo, hi): f.fn, f.lo, f.hi = fn, np.asarray(lo, float), np.asarray(hi, float)
    def __call__(f, s, x, z): return f.fn(s, x, z)
    def grow(f, d): return Field(lambda s, x, z: f.fn(s, x, z) - d, f.lo - d, f.hi + d)
    def both(f): lo, hi = f.lo.copy(), f.hi.copy(); m = max(abs(lo[1]), abs(hi[1])); lo[1], hi[1] = -m, m; side = 1 if f.lo[1] + f.hi[1] > 0 else -1; return Field(lambda s, x, z: f.fn(s, np.abs(x) * side, z), lo, hi)
    def to(f, o=(0, 0, 0), a=(1, 0, 0), b=(0, 1, 0), c=(0, 0, 1)):
        """The body placed at o; a, b, c = directions of its own s, x, and z (at right angles)."""
        A = np.array([a, b, c], float); o = np.asarray(o, float); K = np.array([[(f.lo, f.hi)[i][0], (f.lo, f.hi)[j][1], (f.lo, f.hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ A + o
        def fn(s, x, z): q = (s - o[0], x - o[1], z - o[2]); return f.fn(*(A[i, 0] * q[0] + A[i, 1] * q[1] + A[i, 2] * q[2] for i in range(3)))
        return Field(fn, K.min(0), K.max(0))
NEAR = .010
def _gap(f, s, x, z): return max(max(f.lo[i] - np.max(a), np.min(a) - f.hi[i]) for i, a in enumerate((s, x, z)))
def fillet(a, b, r): return np.minimum(a, b) if r <= 0 else np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))
def rim(a, b, r): r = fine(r); return np.maximum(a, b) if r <= 0 else np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))
def join(r, *fs):
    """One body from several; r = radius of the hollow edge where they meet."""
    def fn(s, x, z):
        out, away = None, 9.
        for f in fs:
            g = _gap(f, s, x, z)
            if g > NEAR + r: away = min(away, g); continue
            d = f.fn(s, x, z); out = d if out is None else fillet(out, d, r)
        return np.full(np.broadcast_shapes(np.shape(s), np.shape(x), np.shape(z)), away) if out is None else out
    return Field(fn, np.min([f.lo for f in fs], 0), np.max([f.hi for f in fs], 0))
def cut(r, a, *bs):
    """a without the others; r = radius of the rim that the cut leaves."""
    def fn(s, x, z):
        d = a.fn(s, x, z)
        for b in bs:
            if _gap(b, s, x, z) <= NEAR + r: d = rim(d, -b.fn(s, x, z), r)
        return d
    return Field(fn, a.lo, a.hi)
def within(r, a, *bs):
    def fn(s, x, z):
        d = a.fn(s, x, z)
        for b in bs: d = rim(d, b.fn(s, x, z), r)
        return d
    return Field(fn, np.max([f.lo for f in (a, *bs)], 0), np.min([f.hi for f in (a, *bs)], 0))
def weld(a, b, size, along, pitch=.0052, deep=.85, high=.0011):
    """The bead of a weld where a and b meet, `size` wide on either of them. along(s, x, z) = metres along the seam; the hand of the welder leaves one scale after another."""
    def fn(s, x, z):
        if max(_gap(a, s, x, z), _gap(b, s, x, z)) > NEAR + size: return np.full(np.broadcast_shapes(np.shape(s), np.shape(x), np.shape(z)), .05)
        p, q = a.fn(s, x, z), b.fn(s, x, z); u = (p - q) / size; k = 0. if LEVEL[0] else deep * (np.sqrt(np.clip(1 - (2 * ((along(s, x, z) / pitch + np.minimum(u * u, 1.5) * .5) % 1) - 1) ** 2, 0, 1)) - .72)
        return np.maximum((fillet(p, q, size * .85) - high * (1 - np.minimum(u * u, 4)) * (1 + k)) * .75, np.hypot(p, q) - size * 1.5)
    return Field(fn, np.maximum(a.lo, b.lo) - size * 2, np.minimum(a.hi, b.hi) + size * 2)
def ball(c, r): c = np.asarray(c, float); return Field(lambda s, x, z: np.sqrt((s - c[0]) ** 2 + (x - c[1]) ** 2 + (z - c[2]) ** 2) - r, c - r, c + r)
def _flat(p, q, r): r = fine(r); p, q = p + r, q + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
def rod(a, b, r, r2=None, edge=0., hollow=0.):
    """Round bar from a to b, radius r at a and r2 at b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; r2 = r if r2 is None else r2; m = max(r, r2); side = m * np.sqrt(np.maximum(1 - d * d, 0)) + 1e-9
    def fn(s, x, z):
        p, q, w = s - a[0], x - a[1], z - a[2]; t = p * d[0] + q * d[1] + w * d[2]; R = np.sqrt(np.maximum(p * p + q * q + w * w - t * t, 0)); wall = r + (r2 - r) * np.clip(t / L, 0, 1); g = _flat(R - wall, np.abs(t - L / 2) - L / 2, edge); return np.maximum(g, hollow - R) if hollow else g
    return Field(fn, np.minimum(a, b) - side, np.maximum(a, b) + side)
def block(c, half, r=0.):
    c, h = np.asarray(c, float), np.asarray(half, float)
    def fn(s, x, z): e = fine(r); p, q, w = np.abs(s - c[0]) - h[0] + e, np.abs(x - c[1]) - h[1] + e, np.abs(z - c[2]) - h[2] + e; return np.sqrt(np.maximum(p, 0) ** 2 + np.maximum(q, 0) ** 2 + np.maximum(w, 0) ** 2) + np.minimum(np.maximum(np.maximum(p, q), w), 0) - e
    return Field(fn, c - h, c + h)
def half(point, normal, size=2.): p, n = np.asarray(point, float), unit(np.asarray(normal, float)); return Field(lambda s, x, z: (s - p[0]) * n[0] + (x - p[1]) * n[1] + (z - p[2]) * n[2], p - size, p + size)
# flat shapes: functions of (s, z), with a box
class Flat:
    def __init__(f, fn, lo, hi): f.fn, f.lo, f.hi = fn, np.asarray(lo, float), np.asarray(hi, float)
    def __call__(f, s, z): return f.fn(s, z)
    def __or__(a, b): return Flat(lambda s, z: np.minimum(a(s, z), b(s, z)), np.minimum(a.lo, b.lo), np.maximum(a.hi, b.hi))
    def __sub__(a, b): return Flat(lambda s, z: np.maximum(a(s, z), -b(s, z)), a.lo, a.hi)
    def __and__(a, b): return Flat(lambda s, z: np.maximum(a(s, z), b(s, z)), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))
    def join(a, b, r): return Flat(lambda s, z: fillet(a(s, z), b(s, z), r), np.minimum(a.lo, b.lo), np.maximum(a.hi, b.hi))
    def cut(a, b, r): return Flat(lambda s, z: rim(a(s, z), -b(s, z), r), a.lo, a.hi)
    def grow(a, d): return Flat(lambda s, z: a(s, z) - d, a.lo - d, a.hi + d)
def _segments(s, z, A, B):
    """Squared distance to every segment, and where on it the nearest point is."""
    s, z = np.asarray(s, float)[..., None], np.asarray(z, float)[..., None]; d = B - A; L = np.maximum((d ** 2).sum(1), 1e-18); p, q = s - A[:, 0], z - A[:, 1]; t = np.clip((p * d[:, 0] + q * d[:, 1]) / L, 0, 1); return (p - t * d[:, 0]) ** 2 + (q - t * d[:, 1]) ** 2, t
def poly(points, r=0., curve=0, sharp=()):
    """Polygon; r = radius of its outer corners, curve = points per step of a smooth line through the points."""
    G = np.asarray(points, float)[:, :2]; G = curve_part(G, True, curve, sharp)[:, :2] if curve else G; G = shrink(G, r) if r else G; H = np.roll(G, -1, 0)
    def fn(s, z):
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); d, _ = _segments(s, z, G, H); a, b = G[:, 1] > z[..., None], H[:, 1] > z[..., None]; dz = H[:, 1] - G[:, 1]; w = (H[:, 0] - G[:, 0]) * (z[..., None] - G[:, 1]) / np.where(dz == 0, 1e-15, dz) + G[:, 0]; inside = ((a != b) & (s[..., None] < w)).sum(-1) % 2 == 1; return np.sqrt(d.min(-1)) * np.where(inside, -1, 1) - r
    return Flat(fn, G.min(0) - r, G.max(0) + r)
def round_(c, r): return Flat(lambda s, z: np.hypot(s - c[0], z - c[1]) - r, np.array(c, float) - r, np.array(c, float) + r)
def bar(points, w):
    """A line of the width 2 w (one number, or one for every point) with round ends."""
    G = np.asarray(points, float); W = np.broadcast_to(np.asarray(w, float), (len(G),)); A, B = G[:-1, :2], G[1:, :2]
    def fn(s, z): s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); d, t = _segments(s, z, A, B); return (np.sqrt(d) - (W[:-1] + (W[1:] - W[:-1]) * t)).min(-1)
    return Flat(fn, G[:, :2].min(0) - W.max(), G[:, :2].max(0) + W.max())
def slab(shape, x0, x1, edge=0., axis="x"):
    """A flat shape made thick along x (shape of s and z), s (shape of x and z), or z (shape of s and x)."""
    m, h = (x0 + x1) / 2, abs(x1 - x0) / 2; l, u = shape.lo, shape.hi
    if axis == "x": return Field(lambda s, x, z: _flat(shape(s, z), np.abs(x - m) - h, edge), (l[0], m - h, l[1]), (u[0], m + h, u[1]))
    if axis == "s": return Field(lambda s, x, z: _flat(shape(x, z), np.abs(s - m) - h, edge), (m - h, l[0], l[1]), (m + h, u[0], u[1]))
    return Field(lambda s, x, z: _flat(shape(s, x), np.abs(z - m) - h, edge), (l[0], l[1], m - h), (u[0], u[1], m + h))
def area(G): return .5 * np.sum(G[:, 0] * np.roll(G[:, 1], -1) - np.roll(G[:, 0], -1) * G[:, 1])
def shrink(G, d):
    """Moves a closed outline inwards (d < 0: outwards)."""
    G = np.asarray(G, float); e = np.roll(G, -1, 0) - G; e = e / np.maximum(np.linalg.norm(e, axis=1), 1e-12)[:, None]; n = np.c_[-e[:, 1], e[:, 0]] * np.sign(area(G)); m = n + np.roll(n, 1, 0); return G + m / np.maximum((m * m).sum(1) / 2, .35)[:, None] * d
class Tube(Field):
    """A tube whose section changes along a line in a plane x = constant: rows (s, z, half width, half height, corner radius, x of the middle)."""
    def __init__(t, rows, n=10, section=None, end=0., sides=1):
        R = np.asarray(rows, float); R = np.c_[R, np.zeros(len(R))] if R.shape[1] == 5 else R; q = t.q = curve_part(R, False, n) if len(R) > 2 else np.linspace(R[0], R[1], n); t.section = section or t.plain; t.sides = sides; t.end = end; d = np.gradient(q[:, :2], axis=0); t.T = unit(d); t.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; m = q[:, 2:4].max(); lo, hi = q[:, :2].min(0) - m, q[:, :2].max(0) + m; X = np.abs(q[:, 5]).max() + q[:, 2].max(); x0 = -X if sides == 2 or not q[:, 5].any() else (q[:, 5] - q[:, 2]).min(); x1 = X if sides == 2 or not q[:, 5].any() else (q[:, 5] + q[:, 2]).max(); super().__init__(t.body, (lo[0], x0, lo[1]), (hi[0], x1, hi[1]))
    @staticmethod
    def plain(u, v, a, b, r): return _flat(np.abs(u) - a, np.abs(v) - b, np.minimum(r, np.minimum(a, b)))
    def place(t, s, z):
        """(offset to the left of the line, how far beyond its ends, metres along it, section values)"""
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); q = t.q; d, f = _segments(s, z, q[:-1, :2], q[1:, :2]); i = d.argmin(-1); w = np.take_along_axis(f, i[..., None], -1)[..., 0]; mid = lambda a: a[i] * (1 - w) + a[i + 1] * w; T0, T1 = mid(t.T[:, 0]), mid(t.T[:, 1]); p0, p1 = s - mid(q[:, 0]), z - mid(q[:, 1]); v = T0 * p1 - T1 * p0; on = mid(t.s); end = (i == 0) & (w <= 0) | (i == len(q) - 2) & (w >= 1); v = np.where(end, v, np.sign(v) * np.sqrt(np.take_along_axis(d, i[..., None], -1)[..., 0])); return v, np.where(end, np.abs(T0 * p0 + T1 * p1), -np.minimum(on, t.s[-1] - on)), on, [mid(q[:, k]) for k in range(2, 6)]
    def body(t, s, x, z): v, e, on, (a, b, r, c) = t.place(s, z); return rim(t.section((np.abs(x) if t.sides == 2 else x) - c, v, a, b, r), e, t.end)
    def around(t, s, x, z): v, _, _, (a, b, r, c) = t.place(s, z); return np.arctan2(v / b, ((np.abs(x) if t.sides == 2 else x) - c) / a) * (a + b) / 2
def crest(top=.75, bottom=.62, r=.006):
    """Section of a formed tube: widest at a ridge in the middle of the side, narrower above and below."""
    def f(u, v, a, b, _):
        u = np.abs(u); out = rim(v - b, -v - b, 0)
        for k, sign in ((top, 1), (bottom, -1)): n = np.hypot(b, a * (1 - k)); out = rim(out, (u * b + sign * v * a * (1 - k) - a * b) / n, r)
        return out
    return f
POOL = ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1))
def solid(f, h, mat, count=None, smooth=38, true=True, out_of=None, exact=False, crisp=False):
    """The surface of a field, looked at every h metres; count = triangles of the hero model; out_of = a body in which nothing is needed; exact = normals from the field itself, so that wide smooth surfaces mirror without a ripple; crisp = the points near a sharp edge or in a narrow groove are pulled onto its line. The normal version always gets that."""
    B = 24; h = h * GRID[LEVEL[0]]; crisp = LEVEL[0] == 1 or crisp and not LEVEL[0]; STEP[0] = h if LEVEL[0] == 1 else 0.; lo, hi = np.floor((f.lo - 2 * h) / (h * B)).astype(int), np.ceil((f.hi + 2 * h) / (h * B)).astype(int); ax = [(np.arange(a, b) + .5) * B * h for a, b in zip(lo, hi)]; c = np.broadcast_to(f(ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]), [len(a) for a in ax]); near = np.argwhere(np.abs(c) < B * h * 1.05 + 3 * h) + lo; w = 3 * h; G = openvdb.FloatGrid(background=w); G.gridClass = openvdb.GridClass.LEVEL_SET
    def look(o): a = [(np.arange(o[i] * B, o[i] * B + B)) * h for i in range(3)]; d = f(a[0][:, None, None], a[1][None, :, None], a[2][None, None, :]); return o, np.clip(np.broadcast_to(d, (B, B, B)), -w, w).astype(np.float32)
    for o, d in POOL.map(look, near):
        if d.min() < w and d.max() > -w: G.copyFromArray(np.ascontiguousarray(d), ijk=tuple(int(k) * B for k in o))
    G.signedFloodFill(); p, _, q = G.convertToPolygons(0., 0.); p = p.astype(float) * h; q = q[:, ::-1]; T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if out_of: c = p[T].mean(1); T = T[np.concatenate(list(POOL.map(lambda g: out_of(*g.T), np.array_split(c, len(c) // 3000 + 1)))) > -.0005]; use, T = np.unique(T, return_inverse=True); p, T = p[use], T.reshape(-1, 3)
    goal = int(count * COUNT[LEVEL[0]]) if count else None
    if crisp: p = onto_edges(f, p, T, h)
    if goal and goal < len(T): p, T = fewer(p, T, goal)
    if true: p = settle(f, p, h)
    if crisp: p = onto_edges(f, p, T, h, 2)
    q = Piece(p[T], mat, smooth=smooth)
    if exact and not LEVEL[0]: q.N = true_normals(f, p, T, h, q.N, math.cos(math.radians(smooth * .6)))
    STEP[0] = 0.; return q
def true_normals(f, p, T, h, N, near):
    """Normals from the field itself, where they fit the shading N. A point on a rounded rim leans as the rim does, and a long triangle of the flat side next to it would carry that lean far into the flat side. There the normal does not change evenly between the corner and the middle of the triangle, and the corner gets the normal that the inside of its own triangle leads to."""
    def at(a, e):
        order = np.lexsort(np.floor(a / .04).astype(int).T); parts = np.array_split(order, len(order) // 2000 + 1); out = np.empty_like(a)
        for part, n in zip(parts, POOL.map(lambda i: slope(f, a[i], e), parts)): out[part] = n
        return unit(out)
    P = p[T]; c = P.mean(1); n = at(p, h * .5)[T]; way = unit(2 * at(((P + c[:, None]) / 2).reshape(-1, 3), h * .12).reshape(-1, 3, 3) - at(c, h * .12)[:, None]); F = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))[:, None]
    long = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1)[:, None]; even = np.linalg.norm(n - way, axis=2) < np.minimum(.026, 1.6e-4 / long)  # a lean of one degree at the end of a side bends it by two thousandths of its length
    return np.where((even & (dot(n, N) > near))[..., None], n, np.where((~even & (dot(way, F) > near))[..., None], way, N))
def by_place(p):
    """Groups of points that lie close together, so that a field can skip everything far away from them."""
    key = np.floor(p / .04).astype(int); order = np.lexsort(key.T); cuts = np.flatnonzero(np.any(np.diff(key[order], axis=0), axis=1)) + 1; return [g for part in np.split(order, cuts) for g in np.array_split(part, len(part) // 3000 + 1)]
def slope(f, a, e): return np.stack([f(*(a[:, k] + (e if k == i else 0) for k in range(3))) - f(*(a[:, k] - (e if k == i else 0) for k in range(3))) for i in range(3)], 1) / (2 * e)
def onto_edges(f, p, T, h, rounds=3):
    """Every triangle knows the plane of the surface at its middle; a point goes where the planes of its triangles meet. On a smooth surface that is where it already is, next to an edge it is the edge."""
    e = h * .12
    for _ in range(rounds):
        c = p[T].mean(1); n = np.empty_like(c)
        def one(g):
            a = c[g]
            for _ in range(2): m = slope(f, a, e); L = np.maximum((m * m).sum(1), .3); a = a - m * np.clip(f(a[:, 0], a[:, 1], a[:, 2]) / L, -h * .5, h * .5)[:, None]
            return g, a, unit(slope(f, a, e))
        for g, a, m in POOL.map(one, by_place(c)): c[g], n[g] = a, m
        w = np.linalg.norm(np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]), axis=1) ** .5 + 1e-9; A = np.einsum("fi,fj->fij", n, n).reshape(-1, 9) * w[:, None]; b = n * ((n * c).sum(1) * w)[:, None]; v = T.ravel(); N = len(p); add = lambda q: np.stack([np.bincount(v, np.repeat(q[:, i], 3), N) for i in range(q.shape[1])], 1); weight = np.bincount(v, np.repeat(w, 3), N) * .035 + 1e-12
        x = np.linalg.solve(add(A).reshape(-1, 3, 3) + np.eye(3) * weight[:, None, None], (add(b) + p * weight[:, None])[..., None])[..., 0]; d = x - p; p = p + d * np.minimum(1, h * .7 / np.maximum(np.linalg.norm(d, axis=1), 1e-12))[:, None]
    return p
def settle(f, p, h, rounds=2):
    """Moves points exactly onto the surface."""
    e = h * .25
    for _ in range(rounds):
        groups = by_place(p)
        def one(g):
            a = p[g]; d = f(a[:, 0], a[:, 1], a[:, 2]); n = slope(f, a, e); L = np.maximum((n * n).sum(1), .3); return g, a - n * np.clip(d / L, -h * .6, h * .6)[:, None]
        new = p.copy()
        for g, a in POOL.map(one, groups): new[g] = a
        p = new
    return p
def fewer(p, T, count):
    """Keeps the shape with fewer triangles."""
    me = bpy.data.meshes.new("fewer"); me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype(np.float32).ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, len(T) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); o = bpy.data.objects.new("fewer", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("m", "DECIMATE"); m.ratio = count / len(T); m.use_collapse_triangulate = True; d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d).data; e.calc_loop_triangles(); V = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", V); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return V.reshape(-1, 3).astype(float), t.reshape(-1, 3)

# ---------------------------------------------------------------- plates, turned parts, hoses, screws
def ring2(r, n=48, c=(0, 0), start=0.): t = np.linspace(0, 2 * np.pi, seg(n, 8), endpoint=False) + math.radians(start); return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]
def hexagon(r, c=(0, 0), start=0.): t = np.arange(6) * np.pi / 3 + math.radians(start); return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]
def simpler(G, tol):
    """Leaves out points that lie on the line between their neighbours."""
    G = np.asarray(G, float); keep = np.ones(len(G), bool); n = len(G)
    if n < 9: return G
    a = int(np.argmax(np.linalg.norm(G - G.mean(0), axis=1))); G = np.roll(G, -a, 0); b = int(np.argmax(np.linalg.norm(G - G[0], axis=1))); keep = np.zeros(n + 1, bool); keep[[0, b, n]] = True; Q = np.vstack([G, G[:1]]); todo = [(0, b), (b, n)]
    while todo:
        i, j = todo.pop()
        if j - i < 2: continue
        d = Q[j] - Q[i]; L = np.linalg.norm(d) or 1e-12; r = Q[i + 1:j] - Q[i]; e = np.abs(r[:, 0] * d[1] - r[:, 1] * d[0]) / L; k = int(e.argmax())
        if e[k] > tol: keep[i + 1 + k] = True; todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return Q[:-1][keep[:-1]]
def smooth2(points, n=8, sharp=()): return curve_part(np.asarray(points, float)[:, :2], True, n, sharp)[:, :2]
def rounded2(points, r, n=6):
    """Polygon with round corners; r = one radius, or one for every corner."""
    G = np.asarray(points, float)[:, :2]; R = np.broadcast_to(np.asarray(r, float), (len(G),)); out = []; n = max(1, int(round(n * pick(1, .6, .4, .25))))
    for i, p in enumerate(G):
        a, b = G[i - 1] - p, G[(i + 1) % len(G)] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a / la, b / lb; k = math.acos(np.clip(a @ b, -1, 1)) / 2
        if R[i] <= 0 or k > 1.5: out.append(p); continue
        d = min(R[i] / math.tan(k), la * .49, lb * .49); r_ = d * math.tan(k); c = p + unit(a + b) * (r_ / math.sin(k)); u, w = p + a * d - c, p + b * d - c; t0 = math.atan2(u[1], u[0]); dt = (math.atan2(w[1], w[0]) - t0 + math.pi) % (2 * math.pi) - math.pi; out += [c + r_ * np.array((math.cos(t0 + dt * j / n), math.sin(t0 + dt * j / n))) for j in range(n + 1)]
    return np.array(out)
def filled(loops):
    """Triangles between an outline and its holes, as numbers of the points of all loops in a row."""
    P = np.vstack(loops); E, k = [], 0
    for g in loops: E += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]; k += len(g)
    c = P.mean(0); size = np.abs(P - c).max(); v, _, F, back, *_ = delaunay_2d_cdt([Vector(p) for p in (P - c) / size], E, [], 1, 1e-7); V = np.array([tuple(p) for p in v]) * size + c; T = np.array([f for f in F if len(f) == 3], int); m = V[T].mean(1); inside = np.zeros(len(T), bool)
    for g in loops: h = np.roll(g, -1, 0); a, b = g[:, 1] > m[:, 1:], h[:, 1] > m[:, 1:]; dz = np.where(h[:, 1] == g[:, 1], 1e-15, h[:, 1] - g[:, 1]); inside ^= ((a != b) & (m[:, :1] < (h[:, 0] - g[:, 0]) * (m[:, 1:] - g[:, 1]) / dz + g[:, 0])).sum(1) % 2 == 1
    T = T[inside]; near = np.array([b[0] if b else -1 for b in back]); new = near < 0; near[new] = len(P) + np.arange(new.sum()); A = np.vstack([P, V[new]]); T = near[T]; w = A[T]; turn = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]) < 0; T[turn] = T[turn][:, ::-1]; return A, T
def plate(loops, x0, x1, mat, edge=.0004, smooth=40, back=None):
    """Flat part between x0 and x1 with rounded rims: loops[0] is the outline, the others are holes. back = other material for the side at x0."""
    loops = [np.asarray(g, float)[:, :2] for g in (loops if isinstance(loops, (list, tuple)) else [loops])]; loops = [simpler(g, LOOSE[LEVEL[0]]) for g in loops]; loops = [g if (area(g) > 0) == (i == 0) else g[::-1] for i, g in enumerate(loops)]; edge = 0 if LEVEL[0] == 3 else min(edge, abs(x1 - x0) * .45); x0, x1 = min(x0, x1), max(x0, x1); n = pick(3, 1, 1)
    inner = [shrink(g, edge if i == 0 else -edge) for i, g in enumerate(loops)] if edge else loops; A, T = filled(inner); lid = lambda x: np.stack([A[:, 0], np.full(len(A), x), A[:, 1]], 1); top, low = lid(x1)[T][:, ::-1], lid(x0)[T]; out = [top, low]; steps = [(1 - math.sin(t), 1 - math.cos(t)) for t in np.linspace(0, math.pi / 2, n + 1)] if edge else [(0., 0.)]
    for i, g in enumerate(loops):
        rows = [np.stack([q[:, 0], np.full(len(q), x), q[:, 1]], 1) for q, x in [(shrink(g, edge * a * (1 if i == 0 else -1)) if edge * a else g, x1 - edge * b) for a, b in steps] + [(shrink(g, edge * a * (1 if i == 0 else -1)) if edge * a else g, x0 + edge * b) for a, b in steps[::-1]]]
        if edge: rows[0][:, [0, 2]] = rows[-1][:, [0, 2]] = inner[i]
        for a, b in zip(rows, rows[1:]): c, d = np.roll(a, -1, 0), np.roll(b, -1, 0); out += [np.stack([a, c, b], 1), np.stack([c, d, b], 1)]
    p = Piece(np.concatenate(out), mat, smooth=smooth)
    if back: p.M[len(top):len(top) + len(low)] = number(back)
    return p
def eased(line, r, n=3):
    """A turned profile with its corners broken, as every machined edge is."""
    L = np.asarray(line, float); out = [L[0]]; n = pick(n, 1, 1)
    for i in range(1, len(L) - 1):
        p, a, b = L[i], L[i - 1] - L[i], L[i + 1] - L[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 1e-9 or lb < 1e-9: continue
        a, b = a / la, b / lb; k = math.acos(np.clip(a @ b, -1, 1)) / 2; d = min(r / max(math.tan(k), 1e-3), la * .45, lb * .45)
        if k > 1.35 or LEVEL[0] > 2: out.append(p); continue
        u, w = p + a * d, p + b * d; out += [(1 - t) ** 2 * u + 2 * t * (1 - t) * p + t * t * w for t in np.linspace(0, 1, n + 1)]
    return np.array(out + [L[-1]])
def turned(line, mat, n=64, edge=.0004, smooth=38, least=8, flat=False):
    """Turned part around the x direction: line = [(radius, x)] with x rising along the outside."""
    L = eased(line, edge) if edge else np.asarray(line, float); k = seg(n, least); t = np.linspace(0, 2 * np.pi, k + 1); C = np.stack([np.cos(t), np.sin(t)], 1); g = np.stack([L[:, None, 0] * C[None, :, 0], np.broadcast_to(L[:, None, 1], (len(L), k + 1)), L[:, None, 0] * C[None, :, 1]], -1); g[:, -1] = g[:, 0]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; u = np.stack(np.broadcast_arrays(t[None] / (2 * np.pi), s[:, None]), -1); P, U = quads(g, u); return Piece(P, mat, U=None, smooth=smooth)
def quads(g, u=None):
    """Triangles of a grid of points, and of its texture coordinates."""
    cells = lambda a: np.concatenate([np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:]], 2).reshape(-1, 3, a.shape[-1]), np.stack([a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], 2).reshape(-1, 3, a.shape[-1])]); return cells(g), cells(u) if u is not None else None
def path3(points, n=8, closed=False): Q = np.asarray(points, float); return curve_part(Q, closed, n) if len(Q) > 2 else np.linspace(Q[0], Q[1], 2)
def frames(q, closed=False, up=(0, 0, 1)):
    """Two directions across a path at every point, without twist."""
    T = np.gradient(q, axis=0)
    if closed: T = np.roll(q, -1, 0) - np.roll(q, 1, 0)
    T = unit(T); a = np.cross(T[0], up); a = unit(a if np.linalg.norm(a) > .1 else np.cross(T[0], (1, 0, 0))); A = [a]
    for t in T[1:]: a = unit(A[-1] - t * (A[-1] @ t)); A.append(a)
    A = np.array(A); return A, np.cross(T, A)
def hose(points, r, mat, n=12, steps=8, section=None, smooth=50, ends=True, up=(0, 0, 1), exact=False, threads=0):
    """Hose, wire, or bar along points (s, x, z); r = radius, one number or one for every point. section = outline to use instead of a circle, scaled by r. threads = how many threads lie side by side around it: then it has texture coordinates, the place across them (0 to threads) and along them (metres)."""
    Q = np.asarray(points, float); R = np.broadcast_to(np.asarray(r, float), (len(Q),)); q = np.c_[Q, R] if exact or len(Q) < 3 else curve_part(np.c_[Q, R], False, max(2, int(round(steps * pick(1, .7, .5, .3))))); A, B = frames(q[:, :3], up=up)
    if section is None: t = np.linspace(0, 2 * np.pi, seg(n, pick(8, 6, 5, 4)), endpoint=False); S = np.c_[np.cos(t), np.sin(t)]
    else: S = np.asarray(section, float); S = S if area(S) > 0 else S[::-1]
    S1 = np.vstack([S, S[:1]]); g = q[:, None, :3] + (A[:, None] * S1[None, :, :1] + B[:, None] * S1[None, :, 1:]) * q[:, None, 3:]; g[:, -1] = g[:, 0]; far = lambda X: np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; P, U = quads(np.swapaxes(g, 0, 1), np.stack(np.meshgrid(far(S1) / far(S1)[-1] * threads, far(q[:, :3]), indexing="ij"), -1) if threads else None); out = [P]
    if ends: _, T = filled([S]); out += [g[0, :-1][T][:, ::-1], g[-1, :-1][T]]
    P = np.concatenate(out); U = np.concatenate([U, np.full((len(P) - len(U), 3, 2), (.5, 0.))]) if threads else None; c = np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0]); m = q[:2, :3].mean(0); turn = c @ (P[0].mean(0) - m) < 0; P, U = (P[:, ::-1], U[:, ::-1] if threads else None) if turn else (P, U)
    if ends:  # the lids look away from the path
        k = len(out[0]); T0 = q[1, :3] - q[0, :3]; T1 = q[-1, :3] - q[-2, :3]; a = len(out[1])
        for i, j, t in ((k, k + a, -T0), (k + a, len(P), T1)):
            if np.cross(P[i, 1] - P[i, 0], P[i, 2] - P[i, 0]) @ t < 0: P[i:j] = P[i:j, ::-1].copy()
    return Piece(P, mat, None, U, smooth=smooth)
def screw(o, axis, d, h, mat="bolt", key=.5, deep=.6, style="cap", n=24):
    """Head of a screw standing on o and looking along axis: d = diameter, h = height, key = size of the hexagon in it."""
    r = d / 2; k = r * key; deep = h * deep; n = seg(n, 12); n = max(12, n // 6 * 6)
    if LEVEL[0] >= 2: return turned([(r, 0), (r, h), (0, h)], mat, 10, 0, least=pick(8, 8, 8, 5)).aim(o, axis)
    if LEVEL[0] == 1:  # broken edge, and a hexagon that goes into the head
        L = {"cap": [(r, 0), (r, h * .86), (r * .9, h)], "dome": [(r, 0), (r, h * .35), (r * .66, h)], "sunk": [(r * .55, -h * .8), (r, 0), (r * .94, h * .15)]}[style]; top = L[-1][1]; t = np.arange(13) * np.pi / 6; hexr = k * np.where(np.arange(13) % 2, 1, math.cos(np.pi / 6)); g = np.stack([np.stack([q * np.cos(t), np.full(13, x), q * np.sin(t)], 1) for q, x in L + [(hexr, top), (hexr, top - deep)]]); g[:, -1] = g[:, 0]; a = np.arange(1, 11, 2); floor = g[-1][np.stack([a * 0 + 1, a, a + 2], 1)[1:-1]]; return Piece(np.concatenate([quads(g)[0], floor]), mat, smooth=35).aim(o, axis)
    line = {"cap": [(r, 0), (r, h), (k * 1.25, h)], "dome": [(r, 0), (r, h * .25), (r * .86, h * .72), (r * .55, h * .97), (k * 1.25, h)], "sunk": [(r * .55, -h * .8), (r, 0), (r, h * .15), (k * 1.25, h * .15)]}[style]; top = line[-1][1]; L = eased(line, r * .12); t = np.linspace(0, 2 * np.pi, n + 1); ang = lambda R, x: np.stack([R * np.cos(t), np.full(n + 1, x), R * np.sin(t)], 1); hexr = k / np.maximum(np.cos((t % (np.pi / 3)) - np.pi / 6), .5) * math.cos(np.pi / 6)
    g = np.stack([ang(a, x) for a, x in L] + [ang(hexr * 1.04, top), ang(hexr, top - k * .05), ang(hexr, top - deep), ang(hexr * 0, top - deep - k * .25)]); g[:, -1] = g[:, 0]; return Piece(quads(g)[0], mat, smooth=35).aim(o, axis)
def coil(a, b, r, wire, turns, mat, n=12, flat=.8):
    """Spring from a to b: r = radius of its middle line; the first and last turn lie flat."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; u = unit(np.cross(d, (0, 1, 0))); w = np.cross(d, u); m = int(turns * seg(max(40, 3.4 * n), 12)); t = np.linspace(0, turns, m + 1); e = np.clip(np.minimum(t, turns - t) / flat, 0, 1); rise = np.interp(np.minimum(t, turns - t), (0, flat, turns / 2), (0, wire * 1.05 * flat / 1.0 * .5, L / 2)); y = np.where(t <= turns / 2, rise, L - rise); q = a + d * y[:, None] + (u * np.cos(2 * np.pi * t)[:, None] + w * np.sin(2 * np.pi * t)[:, None]) * r; return hose(q, wire, mat, n, exact=True)
