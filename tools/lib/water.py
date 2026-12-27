"""Water that stands still for a moment: ripples, jets, drops, crowns, a stream from a bottle, and bubbles.
The rings come from the law for waves on water, where gravity moves the long ones and surface tension the short ones: a dip is let go, and rings(...) says what the surface looks like a moment later. Sea is such a surface, Sea.map() its directions as a picture, and Sea.pool() a round piece of water that is calm at its rim, so that it also fits into a flat surface.
Whatever touches is one closed body, so light bends through it as it does through water; bubbles inside are hollows in it. Coordinates as in solid.py: s = forward, x = right, z = up, in metres."""
import bpy, math, os, sys, numpy as np
from solid import *
from shapes import to_linear
from release import release
from ground import Plan, SHARP, lit, save
GRAVITY, TENSION, STICKY = 9.81, .0728 / 998, 1.0e-6
def bessel(x):
    """J0, the shape of a round standing wave."""
    x = np.abs(np.asarray(x, float)); t = (np.arange(48) + .5) * np.pi / 48; near = np.minimum(x, 24.); out = np.zeros(x.shape)
    for v in t: out += np.cos(near * math.sin(v))
    far = np.maximum(x, 1.); w = far - np.pi / 4; return np.where(x < 22, out / 48, np.sqrt(2 / (np.pi * far)) * (np.cos(w) * (1 - 9 / (128 * far ** 2)) + np.sin(w) / (8 * far)))
def rings(events, reach, deep=.05, waves=1500):
    """Height of the surface over the distance from the middle. events = (depth, radius, seconds ago) of every dip that was let go; a negative depth is a bump, such as a jet that fell back. Gives (distance, height, slope)."""
    r = np.linspace(0, reach, 1800); h = np.zeros(1800); k = np.linspace(2, 9. / min(e[1] for e in events), waves); w = np.sqrt((GRAVITY * k + TENSION * k ** 3) * np.tanh(k * deep)); A = np.zeros(waves)
    for depth, wide, t in events: r0 = np.linspace(0, wide * 5, 500); h0 = -depth * (1 - (r0 / wide) ** 2) * np.exp(-(r0 / wide) ** 2); A += np.array([(h0 * j).sum() for j in bessel(k[:, None] * r0[None]) * r0]) * (r0[1] - r0[0]) * np.cos(w * t) * np.exp(-2 * STICKY * k * k * t) * k * (k[1] - k[0])
    h = np.concatenate([(A[None] * bessel(q[:, None] * k[None])).sum(1) for q in np.array_split(r, 16)]); return r, h, np.gradient(h, r)
def murmur(seed, terms=7, tall=1.):
    """A smooth random number for every direction, the same after a full turn: no real ring is perfectly round."""
    R = np.random.default_rng(seed); m = np.arange(1, terms + 1); a, p, q = R.normal(size=terms) / m ** .8, R.uniform(0, 6.283, terms), R.normal(0, 90, terms); a = a / np.sqrt((a * a).sum() / 2) * tall; return lambda th, r=0.: sum(a[i] * np.cos(m[i] * th + p[i] + q[i] * r) for i in range(terms))
class Sea:
    """The surface of a pool with the radius R: height at the place (s, x). No ring is perfectly round (uneven), and towards the rim the water calms down. extra(s, x) adds height."""
    def __init__(w, R, events, deep=None, uneven=.03, seed=1, calm=.42, edge=.0005, extra=None, wrinkles=.000006): w.R, w.deep, w.edge, w.extra, w.still, w.wrinkles = R, deep or R, edge, extra, calm, wrinkles; r, w.h, w.g = rings(events, R * 1.15, .05); w.step = r[1]; w.n1, w.n2 = murmur(seed, 6, uneven), murmur(seed + 1, 9, min(uneven * 6, .5))
    def line(w, q):
        """Height and slope at the distance q, smooth enough for a picture of 8192 pixels."""
        t = np.clip(q / w.step, 0, len(w.h) - 1.001); i = t.astype(int); f = t - i; a, b, c, d = w.h[i], w.h[i + 1], w.g[i] * w.step, w.g[i + 1] * w.step; return a + f * (c + f * (3 * (b - a) - 2 * c - d + f * (2 * (a - b) + c + d))), w.g[i] * (1 - f) + w.g[i + 1] * f
    def __call__(w, s, x): s, x = np.broadcast_arrays(np.asarray(s, float), np.asarray(x, float)); r, th = np.hypot(s, x), np.arctan2(x, s); near = r * r / (r * r + .00006); c = np.clip((w.R - r) / (w.R * w.still), 0, 1); return (w.line(r * (1 + w.n1(th, r) * near))[0] * (1 + w.n2(th, r * .4) * near) + (w.extra(s, x) if w.extra else 0)) * c * c * (3 - 2 * c)
    def map(w):
        """Directions of the surface from above as a normal map. Its corners lie outside the pool and stay flat: everything that is not the surface takes its texture coordinates there."""
        p = Plan(2 * w.R, 2 * w.R); f = lambda v: (lit(w(-v.Y, v.X) + w.wrinkles * (v.noise(.011, 5, 3, .5) + .35 * v.noise(.0026, 6, 2)) * np.clip((w.R - np.hypot(v.X, v.Y)) / .006, 0, 1), v.px).astype(np.float32),); return p.paint(SHARP * 512 / w.R, f, 128)[0]
    def uv(w, P): return np.stack([P[..., 1], -P[..., 0]], -1) / (2 * w.R) + .5
    def pool(w, *bodies, rc=0., h=.0003, count=None, blend=.0015):
        """The pool as one closed body. bodies = what grows out of it inside the radius rc: jets, walls. Outside rc the points stand in rings, close enough for the waves, and the normal map draws the rest."""
        n, dr = pick(420, 180, 96, 48), pick(.0007, .0014, .0030, .0075); th = np.linspace(0, 2 * np.pi, n + 1); C, S = np.cos(th), np.sin(th); C[-1], S[-1] = C[0], S[0]; e = w.edge; out = []
        def turn(r, z, nr, nz): r, z, nr, nz = (np.asarray(v, float)[:, None] for v in (r, z, nr, nz)); g = np.stack([r * C, r * S, np.broadcast_to(z, (len(r), n + 1))], -1); return g, np.stack([nr * C, nr * S, np.broadcast_to(nz, (len(r), n + 1))], -1)
        R0 = rc + dr if bodies else 0.; rows = np.linspace(R0, w.R - e, max(3, round((w.R - e - R0) / dr) + 1)); g, _ = turn(rows, rows * 0, rows * 0, rows * 0 + 1); g[..., 2] = w(g[..., 0], g[..., 1]); g[:, -1] = g[:, 0]; top = Piece(quads(g)[0], "water"); top.N[:] = (0, 0, 1); top.U = w.uv(top.P)
        r1 = w.R - e; a = np.linspace(0, np.pi / 2, pick(9, 6, 4, 3)); u = np.linspace(0, np.pi / 2, pick(64, 32, 16, 8))[1:]; r, z, nr, nz = np.r_[r1 + e * np.sin(a), w.R * np.cos(u)], np.r_[-e + e * np.cos(a), -e - w.deep * np.sin(u)], np.r_[np.sin(a), w.deep * np.cos(u)], np.r_[np.cos(a), -w.R * np.sin(u)]; q = np.hypot(nr, nz); g, N = turn(r, z, nr / q, nz / q); side = still(Piece(quads(g)[0], "water", N=quads(N)[0]))  # below, the pool is half a ball: light that comes in near the middle leaves it straight, so no wall and no bottom mirrors the sky into the rings
        if not bodies: return bag(top, side)
        k = h * GRID[LEVEL[0]]; L = rc * 1.05 + 3 * k; q = np.linspace(-L, L, 90); m = w(q[:, None], q[None]); low = float(m.min()) - 8 * k
        base = Field(lambda s, x, z: np.maximum(np.maximum((z - w(s, x)) / np.sqrt(1 + w.line(np.hypot(s, x))[1] ** 2), low - z), np.maximum(np.abs(s), np.abs(x)) - L), (-L, -L, low), (L, L, float(m.max()) + k)); f = join(blend, base, *bodies); p = solid(f, h, "water", count); q = p.P[p.P[..., 2].max(1) > low + 3 * k]; above = (q[..., 2] - w(q[..., 0], q[..., 1])).min(1) > .0009; P = np.concatenate([round_off(q[~above], rc), q[above]])  # a crown may lean out over the circle
        on = np.abs(np.hypot(P[..., 0], P[..., 1]) - rc) < 1e-7; z = w(P[..., 0], P[..., 1]); P[..., 2] = np.where(on, z, P[..., 2]); loop = P[on]; loop = loop[ids(loop)[0]]; loop = loop[np.argsort(np.arctan2(loop[:, 1], loop[:, 0]))]; first = np.stack([(rc + dr) * C, (rc + dr) * S, 0 * C], -1)[:-1]; first[:, 2] = w(first[:, 0], first[:, 1]); seam = Piece(zipped(loop, first), "water"); seam.N[:] = (0, 0, 1); seam.U = w.uv(seam.P); return bag(still(exact(Piece(P, "water"), f, k)), seam, top, side)
def round_off(P, rc):
    """The triangles inside a circle; new corners lie exactly on it."""
    r = np.hypot(P[..., 0], P[..., 1]); keep = r <= rc; n = keep.sum(1); out = [P[n == 3]]
    def on(p, q): d = q - p; A, B, C = (d[:, :2] ** 2).sum(1), (p[:, :2] * d[:, :2]).sum(1), (p[:, :2] ** 2).sum(1) - rc * rc; m = p + d * ((-B + np.sqrt(np.maximum(B * B - A * C, 0))) / np.maximum(A, 1e-20))[:, None]; m[:, :2] *= rc / np.hypot(m[:, 0], m[:, 1])[:, None]; return m
    for k in (1, 2):
        T, K = P[n == k], keep[n == k]; t = np.argmax(K if k == 1 else ~K, 1); a, b, c = (T[np.arange(len(T)), (t + i) % 3] for i in range(3))
        if k == 1: out.append(np.stack([a, on(a, b), on(a, c)], 1))
        else: x, y = on(b, a), on(c, a); out += [np.stack([x, b, c], 1), np.stack([x, c, y], 1)]
    return np.concatenate(out)
def zipped(a, b):
    """Triangles between two rings of points around the upright axis, a inside and b outside, both sorted by their angle."""
    A, B = (np.unwrap(np.arctan2(q[:, 1], q[:, 0])) for q in (a, b)); j0 = int(np.argmin(np.abs((B - A[0] + np.pi) % (2 * np.pi) - np.pi))); b, B = np.roll(b, -j0, 0), np.unwrap(np.roll(B, -j0)); B += A[0] + ((B[0] - A[0] + np.pi) % (2 * np.pi) - np.pi) - B[0]; A, B = np.r_[A, A[0] + 2 * np.pi], np.r_[B, B[0] + 2 * np.pi]; i = j = 0; out = []; n, m = len(a), len(b)
    while i < n or j < m:
        if j >= m or (i < n and A[i + 1] <= B[j + 1]): out.append((a[i], b[j % m], a[(i + 1) % n])); i += 1
        else: out.append((a[i % n], b[j], b[(j + 1) % m])); j += 1
    return np.array(out)
def still(p, wide=.12):
    """Texture coordinates in a corner of the picture, where the normal map is flat."""
    if len(p.P): ax = np.abs(np.cross(p.P[:, 1] - p.P[:, 0], p.P[:, 2] - p.P[:, 0])).argmax(1); lo, hi = p.P.reshape(-1, 3).min(0), p.P.reshape(-1, 3).max(0); q = (p.P - lo) / max(float((hi - lo).max()), 1e-9); p.U = np.where((ax == 0)[:, None, None], q[..., [1, 2]], np.where((ax == 1)[:, None, None], q[..., [0, 2]], q[..., [1, 0]])) * wide + .008
    return p
def exact(p, f, h):
    """Takes the direction of every corner from the body itself: in water every facet of the triangles would show as an edge in the reflections."""
    first, v = ids(p.P); P = p.P.reshape(-1, 3)[first]; e = h * .15
    def look(g): a = P[g]; return np.stack([f(*(a[:, k] + (e if k == i else 0) for k in range(3))) - f(*(a[:, k] - (e if k == i else 0) for k in range(3))) for i in range(3)], 1)
    key = np.floor(P / .012).astype(int); order = np.lexsort(key.T); parts = np.array_split(order, len(P) // 2500 + 1); N = np.empty_like(P)
    for g, n in zip(parts, POOL.map(look, parts)): N[g] = n
    N = unit(N); p.N = N[v].reshape(-1, 3, 3); F = unit(np.cross(p.P[:, 1] - p.P[:, 0], p.P[:, 2] - p.P[:, 0])); bad = dot(p.N, F[:, None]) < .05; p.N[bad] = np.repeat(F[:, None], 3, 1)[bad]; return p
def free(f, h, mat="water", count=None): return still(exact(solid(f, h, mat, count), f, h * GRID[LEVEL[0]]))
def column(points, at=(0., 0.), lean=(0., 0.), sway=0., seed=3):
    """A body turned around an upright line: points = (radius, height) from the bottom to the top. lean and sway bend it a little."""
    P = np.asarray(points, float); g = poly(np.r_[[(0, P[0, 1])], P, [(0, P[-1, 1])]], curve=6, sharp=(0, 1, len(P), len(P) + 1)); n1, n2 = murmur(seed, 4, sway), murmur(seed + 1, 4, sway); z0, z1 = P[:, 1].min(), P[:, 1].max(); w = 6.283 / max(z1 - z0, 1e-6) * .5; R = P[:, 0].max() + abs(sway) * 3 + max(map(abs, lean)) * (z1 - z0)
    def f(s, x, z): k = np.clip((z - z0) / (z1 - z0), 0, 1.2); return g(np.hypot(s - at[0] - lean[0] * k * (z1 - z0) - n1(z * w) * k, x - at[1] - lean[1] * k * (z1 - z0) - n2(z * w) * k), z)
    return Field(f, (at[0] - R, at[1] - R, z0), (at[0] + R, at[1] + R, z1))
def drop(c, r, flat=0., egg=0., spin=0., tilt=0.):
    """A free drop. It swings between flat and long (flat) and is a little pointed at one end (egg)."""
    c = np.asarray(c, float); a, b = math.radians(spin), math.radians(tilt); axis = np.array((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
    def f(s, x, z): p, q, w = s - c[0], x - c[1], z - c[2]; d = np.sqrt(p * p + q * q + w * w) + 1e-9; m = (p * axis[0] + q * axis[1] + w * axis[2]) / d; return d - r * (1 - flat * (1.5 * m * m - .5) + egg * (2.5 * m ** 3 - 1.5 * m))
    k = r * (1.05 + abs(flat) + abs(egg)); return Field(f, c - k, c + k)
def thread(points, radii, beads=0., seed=1, count=6):
    """A thin arm of water along a path that thickens into beads, the way every thin jet does before it breaks up."""
    P = np.asarray(points, float); q = curve_part(np.c_[P, np.asarray(radii, float)], False, 8); R = np.random.default_rng(seed); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; r = q[:, 3] * (1 + beads * np.sin(s / s[-1] * count * 6.283 + R.uniform(0, 6)) * np.clip(s / s[-1] * 1.5, 0, 1)); A, B, ra, rb = q[:-1, :3], q[1:, :3], r[:-1], r[1:]; D = B - A; L = (D * D).sum(1)
    def f(s, x, z):
        out = np.full(np.broadcast(s, x, z).shape, 9.)
        for a, d, l, u, v in zip(A, D, L, ra, rb): p, y, w = s - a[0], x - a[1], z - a[2]; t = np.clip((p * d[0] + y * d[1] + w * d[2]) / l, 0, 1); out = np.minimum(out, np.sqrt((p - d[0] * t) ** 2 + (y - d[1] * t) ** 2 + (w - d[2] * t) ** 2) - (u + (v - u) * t))
        return out
    m = r.max(); return Field(f, q[:, :3].min(0) - m, q[:, :3].max(0) + m)
def crown(rad, high, fingers=17, seed=5, flare=.42, foot=.0013, thin=.0005, bead=.0010, z0=0.):
    """The wall of water that a drop throws up around its crater: thin, opening outwards, with a round rim from which fingers grow. Gives (bodies, where the fingers end, which way they point)."""
    R = np.random.default_rng(seed); at = (np.arange(fingers) + R.uniform(-.34, .34, fingers)) * 2 * np.pi / fingers; tall = R.uniform(.12, .42, fingers); wide = np.pi / fingers * R.uniform(.50, .75, fingers); n1, n2 = murmur(seed + 1, 5, .035), murmur(seed + 2, 6, .09)
    top = lambda th: high * (1 + n2(th) + sum(t * np.exp(-(((th - a + np.pi) % (2 * np.pi) - np.pi) / w) ** 2) for a, t, w in zip(at, tall, wide))); line = lambda th, z: rad * (1 + n1(th) + flare * np.clip((z - z0) / high, 0, 1.9) ** 1.7)
    def f(s, x, z): r, th = np.hypot(s, x), np.arctan2(x, s); H = top(th); t = np.clip((z - z0) / high, 0, 1.9); lean = rad * flare * 1.7 * t ** .7 / high; k = 1 / np.sqrt(1 + lean * lean); q = np.minimum(t * high / H, 1); wall = np.abs(r - line(th, np.minimum(z, z0 + H))) * k - (thin + (foot - thin) * (1 - q) ** 2); wall = np.maximum(wall, (z - z0 - H) * k); lip = np.hypot((r - line(th, z0 + H)) * k, (z - z0 - H) * 1.) - bead * .72; return np.maximum(fillet(wall, lip, .0008), z0 - .004 - z)
    b = rad * (1.2 + flare * 2.4) + bead; bodies = [Field(f, (-b, -b, z0 - .004), (b, b, z0 + high * 1.9 + bead))]; ends = []; ways = []
    for a, t in zip(at, tall):
        H = float(top(a)); r = float(line(a, z0 + H)); lean = rad * flare * 1.7 * (H / high) ** .7 / high; d = unit(np.array([lean, 0, 1.])); L = high * R.uniform(.22, .75) * (.6 + t); sag = np.array([.35, 0, -.18]) * L * R.uniform(.5, 1.2); k = np.linspace(0, 1, 7); q = np.array([r, 0, z0 + H]) + np.outer(k * L, d) + np.outer(k ** 2, sag); w = a + k * R.normal(0, .09); q = np.stack([q[:, 0] * np.cos(w), q[:, 0] * np.sin(w), q[:, 2]], 1); e = bead * R.uniform(.62, 1.); radii = np.interp(k, (0, .25, .7, 1), (e * .95, e * .62, e * .50, e * .62)); bodies.append(thread(q, radii, .10, seed + len(ends), 2)); bodies.append(drop(q[-1], e * R.uniform(1.0, 1.35), -.06)); ends.append(q[-1]); ways.append(unit(q[-1] - q[-2]))
    return bodies, np.array(ends), np.array(ways)
def spray(ends, ways, n, size, seed=9, reach=(.004, .040)):
    """Drops that tore off the fingers and fly on: near ones large, far ones small, all on curved paths."""
    R = np.random.default_rng(seed); i = R.integers(0, len(ends), n); d = reach[0] + (reach[1] - reach[0]) * R.random(n) ** 1.6; w = unit(ways[i] + R.normal(0, .16, (n, 3))); P = ends[i] + w * d[:, None]; P[:, 2] -= 5.5 * d ** 2; return P, size * (.32 + .68 * R.random(n) ** 2.2) * (1.15 - .6 * d / reach[1])
_BALL = {}
def ball_mesh(n):
    """A ball of triangles of equal size, unit radius; n = how often its 20 faces are split."""
    if n not in _BALL:
        g = (1 + 5 ** .5) / 2; V = unit(np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float)); T = V[np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])]
        for _ in range(n): m = unit((T + np.roll(T, -1, 1)) / 2); a, b, c = T[:, 0], T[:, 1], T[:, 2]; x, y, z = m[:, 0], m[:, 1], m[:, 2]; T = np.concatenate([np.stack(q, 1) for q in ((a, x, z), (x, b, y), (z, y, c), (x, y, z))])
        _BALL[n] = T
    return _BALL[n]
def balls(C, r, mat="water", inside=False, shell=0., wobble=0., flat=0., seed=1, fine=.0008, most=5):
    """Many balls at once, for bubbles and spray. inside = hollows in a body of water. shell = a hollow in every ball, that many times its size: a bubble that carries its own skin of water. wobble and flat = how far large ones are from round; small ones stay round, since the surface tension holds them."""
    C, r = np.asarray(C, float).reshape(-1, 3), np.asarray(r, float).ravel(); n_ = len(r); R = np.random.default_rng(seed); k = pick(.6, 1.4, 3., 6.); lv = np.clip(np.ceil(np.log2(np.maximum(r * 1.05 / (fine * k), .26))), 0, max(pick(most, most - 1, most - 2, 1), 0)).astype(int); big = np.clip((r - .0012) / .006, 0, 1); A = unit(R.normal(size=(n_, 5, 3))); a = R.normal(size=(n_, 5)); up = unit(R.normal(size=(n_, 3)) * .35 + (0, 0, 1)); q = flat * (.35 + .65 * R.random(n_)) * big; w = wobble * big; out = []
    for n in np.unique(lv):
        on = np.flatnonzero(lv == n); T = ball_mesh(int(n)); D = T.reshape(-1, 3)
        def push(D): c = np.einsum("mai,vi->mav", A[on], D); u = np.einsum("mi,vi->mv", up[on], D); return 1 - q[on, None] * (u * u * 1.5 - .5) - q[on, None] * .35 * np.minimum(u, 0) ** 2 + (w[on, None, None] * a[on][..., None] * np.sin(c * np.array((2., 2.7, 3.4, 4.4, 5.6))[None, :, None] + a[on][..., None] * 9) * np.array((.10, .08, .06, .035, .02))[None, :, None]).sum(1)
        s = push(D); e = 1e-3; t1 = unit(np.cross(D, (.31, .57, .76))); t2 = np.cross(D, t1); g1, g2 = (push(unit(D + e * t1)) - s) / e, (push(unit(D + e * t2)) - s) / e; N = unit(D[None] * s[..., None] - g1[..., None] * t1[None] - g2[..., None] * t2[None])
        for size, hollow in ((1., inside), *(((shell, True),) if shell else ())): p = Piece((D[None] * s[..., None] * r[on][:, None, None] * size + C[on][:, None]).reshape(-1, 3, 3), mat, N=N.reshape(-1, 3, 3).copy()); out.append(p.over() if hollow else p)
    return still(bag(*out)) if out else Piece(np.zeros((0, 3, 3)), mat)
def lathe(r, z, mat="water", n=160):
    """A body turned around the upright axis with exact directions: r and z from the top to the bottom."""
    r, z = np.asarray(r, float), np.asarray(z, float); m = pick(n, n // 2, n // 4, n // 8); th = np.linspace(0, 2 * np.pi, m + 1); C, S = np.cos(th), np.sin(th); C[-1], S[-1] = C[0], S[0]; dr, dz = np.gradient(r), np.gradient(z); L = np.maximum(np.hypot(dr, dz), 1e-12); nr, nz = -dz / L, dr / L; ring = lambda a, b: np.stack([a[:, None] * C, a[:, None] * S, np.broadcast_to(b[:, None], (len(a), m + 1))], -1); return still(Piece(quads(ring(r, z))[0], mat, N=quads(ring(nr, nz))[0]))
def collar(r0, r1, z, droop, thin, seed=2, about=0.):
    """What is left of a crown after it fell: a thin sheet around the foot of a jet, longer on two sides."""
    n = murmur(seed, 5, .16); reach = lambda th: r0 + (r1 - r0) * np.clip(.48 + .52 * np.cos(2 * (th - about)) + n(th), .10, 1.2)
    def f(s, x, q): r, th = np.hypot(s, x), np.arctan2(x, s); R = reach(th); t = np.clip((r - r0) / (r1 - r0), 0, 1.3); mid = z - droop * t ** 1.5 + .0004 * np.sin(3 * th + 1); return rim(np.abs(q - mid) * .85 - thin * (1.25 - .55 * t), r - R, thin * .8)
    b = r1 * 1.3; return Field(f, (-b, -b, z - droop * 1.6 - thin * 2), (b, b, z + thin * 2 + .0005))
def sheet(G, mat, U=None):
    """A closed or open skin from a grid of points: rows along a profile, columns around, the last column the same as the first. The directions come from the grid itself."""
    a = np.gradient(G, axis=0); c = np.empty_like(G); c[:, 1:-1] = G[:, 2:] - G[:, :-2]; c[:, 0] = c[:, -1] = G[:, 1] - G[:, -2]; N = np.cross(a, c); weak = np.linalg.norm(N, axis=-1) < 1e-14; N = unit(N)
    for j in (0, -1):
        if weak[j].any(): N[j] = unit(N[1 if j == 0 else -2].mean(0, keepdims=True))
    P, U = quads(G, U); return Piece(P, mat, N=quads(N)[0], U=U)
def stream(points, wide, thin, turns, start=0.):
    """A stream that fell from a lip, flat at first: surface tension pulls its rims together, they overshoot, and so it turns into a chain of links that stand across each other. wide and thin = half its size at the first and the last point."""
    q = curve_part(np.asarray(points, float), False, 10); A, B = q[:-1], q[1:]; D = B - A; L = (D * D).sum(1); at = np.r_[0, np.cumsum(np.sqrt(L))]; at /= at[-1]; T = unit(D); X = unit(np.cross(T, (1., 0, 0))); Y = np.cross(T, X); m = max(wide) * 1.6
    def f(s, x, z):
        shape = np.broadcast(s, x, z).shape; p = np.stack(np.broadcast_arrays(s, x, z), -1).reshape(-1, 1, 3); r = p - A[None]; t = np.clip((r * D).sum(-1) / L, 0, 1); e = r - D * t[..., None]; d2 = (e * e).sum(-1); i = d2.argmin(1); k = np.arange(len(i)); e, t = e[k, i], t[k, i]; w = at[i] * (1 - t) + at[i + 1] * t; u, v, ax = (e * Y[i]).sum(-1), (e * X[i]).sum(-1), (e * T[i]).sum(-1); size = np.sqrt((wide[0] * (1 - w) + wide[1] * w) * (thin[0] * (1 - w) + thin[1] * w)); flat = (wide[0] / thin[0]) ** .5 * (1 - w) + (wide[1] / thin[1]) ** .5 * w; c = np.cos((w * turns + start) * 2 * np.pi); a, b = size * flat ** c, size * flat ** -c
        k = np.sqrt((u / a) ** 2 + (v / b) ** 2); g = np.sqrt((u / a ** 2) ** 2 + (v / b ** 2) ** 2); d = np.where(k < .25, -np.minimum(a, b) * .75, k * (k - 1) / np.maximum(g, 1e-9)); end = (i == 0) & (t <= 0) | (i == len(L) - 1) & (t >= 1); return np.where(end, np.hypot(np.maximum(d, 0), ax), d).reshape(shape)
    return Field(f, q.min(0) - m, q.max(0) + m)
def spun(points, lift=0.):
    """A body turned around the upright axis through z = 0 from corner points (radius, height)."""
    g = poly(np.asarray(points, float)); r = max(p[0] for p in points) + lift; return Field(lambda s, x, z: g(np.hypot(s, x), z) - lift, (-r, -r, min(p[1] for p in points) - lift), (r, r, max(p[1] for p in points) + lift))
# ---------------------------------------------------------------- what it is made of
def clear(name, ior=1.333, tint=(.62, .86, .95), far=.35, bump=None, thick=.02, color=(.93, .975, 1.), strength=1.):
    """Light passes through and bends. tint = what is left of white light after `far` metres; thick = how much water programs without real light paths should think of; programs that know no bent light at all show a shiny pale body."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b, link = N.nodes["Principled BSDF"], N.links.new; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0; b.inputs["IOR"].default_value = ior; b.inputs["Transmission Weight"].default_value = 1; m.use_backface_culling = False
    if far: v = N.nodes.new("ShaderNodeVolumeAbsorption"); v.inputs["Color"].default_value = (*tint, 1); v.inputs["Density"].default_value = 1 / far; link(v.outputs[0], N.nodes["Material Output"].inputs["Volume"])
    g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    if not any(n.bl_idname == "NodeGroupInput" for n in g.nodes): g.nodes.new("NodeGroupInput")
    if "Thickness" not in g.interface.items_tree: g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    x = N.nodes.new("ShaderNodeGroup"); x.node_tree = g; x.inputs["Thickness"].default_value = thick
    if bump is not None: t, n = N.nodes.new("ShaderNodeTexImage"), N.nodes.new("ShaderNodeNormalMap"); t.image = save(f"{name}_normal", bump * np.float32(.5) + np.float32(.5)); t.image.colorspace_settings.name = "Non-Color"; n.inputs[0].default_value = strength; link(t.outputs[0], n.inputs[1]); link(n.outputs[0], b.inputs["Normal"])
    return m
# ---------------------------------------------------------------- how it is photographed
SKY = ((-1., "#0b2f6b"), (-.45, "#2a66b8"), (-.10, "#8fbce6"), (.0, "#e2f1ff"), (.10, "#f3faff"), (.24, "#a8cdf0"), (.55, "#3a76c4"), (1., "#123a7c"))
def studio(large, res=(1200, 800), sky=SKY, power=1.15, exposure=.0, sun=None, lamp=(.78, .91, 1)):
    """Water shows what is around it and nothing else: a bright horizon that fades to blue above and below, and two soft windows for the highlights. No floor, so nothing throws a shadow. sun = (around, up, width in degrees, strength, colour) of a glow in the sky."""
    import exporter
    c = exporter.studio(large, res, 96); sc = bpy.context.scene; sc.cycles.max_bounces = 24; sc.cycles.transmission_bounces = 20; sc.cycles.glossy_bounces = 8; sc.cycles.sample_clamp_indirect = 8; sc.view_settings.exposure = exposure
    for o in [o for o in sc.objects if o.name.startswith(("_l", "_floor"))]: bpy.data.objects.remove(o)
    N = sc.world.node_tree; N.nodes.clear(); out, bg, ramp, line, co, sep = (N.nodes.new(x) for x in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeValToRGB", "ShaderNodeMapRange", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ")); link = N.links.new; link(co.outputs["Generated"], sep.inputs[0]); link(sep.outputs[2], line.inputs[0]); line.inputs[1].default_value = -1; link(line.outputs[0], ramp.inputs[0]); link(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = power; link(bg.outputs[0], out.inputs[0]); E = ramp.color_ramp.elements
    for i, (z, h) in enumerate(sky): e = E[i] if i < 2 and i < len(E) else E.new(z * .5 + .5); e.position = z * .5 + .5; e.color = (*to_linear(h), 1)
    if sun: a, u = math.radians(sun[0]), math.radians(sun[1]); d, m, x, y = (N.nodes.new(k) for k in ("ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix")); d.operation = "DOT_PRODUCT"; link(co.outputs["Generated"], d.inputs[0]); d.inputs[1].default_value = (math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u)); link(d.outputs["Value"], m.inputs[0]); m.inputs[1].default_value, m.inputs[2].default_value = math.cos(math.radians(sun[2])), 1; x.operation = "POWER"; link(m.outputs[0], x.inputs[0]); x.inputs[1].default_value = 2.2; y.data_type = "RGBA"; y.blend_type = "ADD"; y.clamp_result = False; k = N.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; link(x.outputs[0], k.inputs[0]); k.inputs[1].default_value = 1; link(k.outputs[0], y.inputs[0]); link(ramp.outputs[0], y.inputs[6]); y.inputs[7].default_value = (*(v * sun[3] for v in to_linear(sun[4])), 1); link(y.outputs[2], bg.inputs[0])
    for name, (a, u), d, wide, high, watts in (("window", (-52, 48), 2.6, .9, 1.3, 26), ("strip", (128, 30), 2.4, .30, 1.5, 16)): L = bpy.data.lights.new("_" + name, "AREA"); L.color = lamp; L.shape = "RECTANGLE"; L.size, L.size_y, L.energy = wide * large, high * large, watts * large * large; o = bpy.data.objects.new("_" + name, L); sc.collection.objects.link(o); a, u = math.radians(a), math.radians(u); v = Vector((math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u))); o.location = v * d * large; o.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    c.data.lens = 70; c.data.clip_start, c.data.clip_end = large * .01, large * 80; return c
DEEP = ((-1., "#01131c"), (-.5, "#032a38"), (-.1, "#064a5c"), (.15, "#08667a"), (.5, "#0c8a94"), (.80, "#35c0b4"), (.95, "#a8f5e4"), (1., "#ffffff"))
def sea(large, res=(1200, 800)): """Under water: light only from above, dark green below."""; return studio(large, res, DEEP, 1.2, .1, (204, 37, 23, 1.5, "#7cf0d8"), (.50, 1, .92))
