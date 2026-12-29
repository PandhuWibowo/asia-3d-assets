"""Swimming pools for houses: mosaic basins, water with small waves, stone rims, wooden decks, plants, and what stands around the water.
Design coordinates as in solid.py: s = towards the viewer, x = to the right seen from the front, z = up, in metres. The ground lies at z = 0 and the basin goes down from there."""
from yacht import *
from ground import caustics, hexa
import scenery
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
box2 = lambda s0, s1, x0, x1: np.array([(s0, x0), (s1, x0), (s1, x1), (s0, x1)], float)
MATERIALS.update({
    "pool_water": ("#2ba6d4", 0, .02, dict(alpha=.40)), "concrete_bed": ("#8d8b86", 0, .9, {}), "concrete_cut": ("#a9a6a0", 0, .85, {}), "wall_dark": ("#4b4b4d", 0, .82, {}), "planter_grey": ("#57575a", 0, .8, {}), "soil_dark": ("#3a2c22", 0, .95, {}),
    "steel_black": ("#1b1c1e", .6, .42, {}), "plastic_white": ("#eef0f0", 0, .35, {}), "chrome": ("#d9dbde", 1, .10, {}), "lamp_warm": ("#ffd9a0", 0, .4, dict(glow=3.)), "glass_clear": ("#cfdde2", 0, .03, dict(alpha=.16)), "trim_black": ("#0c0d10", 0, .22, {}), "plastic_black": ("#17181b", 0, .45, {}), "rubber_black": ("#17171a", 0, .8, {}),
    "lamp_pool": ("#e6f7ff", 0, .3, dict(glow=.6)), "lamp_wall": ("#ffcf8a", 0, .4, dict(glow=6.)), "lamp_strip": ("#ffc873", 0, .4, dict(glow=5.)), "deck_edge": ("#4b2f22", 0, .6, {}), "planter_black": ("#1a1b1d", 0, .28, {}), "leaf_dark": ("#1c2a14", 0, .95, {}), "fruit_lime": ("#7fae35", 0, .38, {}), "water_fall": ("#dff3f6", 0, .03, dict(alpha=.20)), "green_water": ("#2c9a9c", 0, .02, dict(alpha=.34)), "lamp_red": ("#ff2410", 0, .4, dict(glow=5.)), "wall_white": ("#e6e2d9", 0, .88, {}), "wall_sand": ("#a5968a", 0, .88, {})})

# ---------------------------------------------------------------- pictures
def drawn(name, picture, wide, high, rough, height):
    """A material from arrays, with smaller pictures for the lighter versions."""
    q = pick(1, 1, 2, 4); less = lambda a: a if q == 1 or np.isscalar(a) else a[:a.shape[0] // q * q, :a.shape[1] // q * q].reshape(a.shape[0] // q, q, a.shape[1] // q, q, *a.shape[2:]).mean((1, 3)); return textiles.material_of(name, less(picture), wide, high, less(rough), height=less(height))
def mosaic(name, tones, grout="#d3e2e6", n=48, pitch=.025, rough=.09, seed=1, vary=.05, light=0.):
    """Small squares of glass, each with its own tone and a hair out of level, so that they glitter one by one. light = how strongly the net of light shows on it, for the floor under the water."""
    k = 32 if n < 60 else 20; px = n * k; r = np.random.default_rng(seed); x = (np.arange(px) + .5) / k; i = x.astype(int); f = x - i; e = np.minimum(f, 1 - f) * pitch - .0008; ex, ey = e[None], e[:, None]; c = .0020; a, b = np.maximum(c - ex, 0), np.maximum(c - ey, 0); d = np.where((a > 0) & (b > 0), c - np.hypot(a, b), np.minimum(ex, ey)); joint = np.clip(.5 - d / .0005, 0, 1)
    tone = np.array([hexa(t) for t in tones])[r.integers(0, len(tones), (n, n))] * (1 + vary * r.normal(size=(n, n, 1))); col = tone[i][:, i] * (1 + .05 * noise(px, px, 9, 9, seed + 1))[..., None]; col = col * (1 - joint[..., None]) + hexa(grout) * joint[..., None]; col = col * caustics(px, strength=light)[..., None] if light else col
    lean = r.normal(0, .016, (n, n, 2)); high = ((f[None] - .5) * lean[..., 0][i][:, i] + (f[:, None] - .5) * lean[..., 1][i][:, i]) * pitch - .0004 * ss(d, .0016, 0); return drawn(name, np.clip(col, 0, 1), n * pitch, n * pitch, rough * (1 - joint) + .8 * joint, height=high * (1 - joint) - .0011 * joint)
def stone(name, tone, wide=1.2, bands=0., pits=.0, rough=.72, grain=.10, seed=3):
    """Cut stone. bands = how strongly the layers of sandstone show, pits = the small holes of andesite."""
    px = 1024; k = px / wide; big, mid, fine = noise(px, px, .16 * k, .16 * k, seed), noise(px, px, .02 * k, .02 * k, seed + 1), noise(px, px, .0022 * k, .0022 * k, seed + 2); layer = noise(px, px, .010 * k, .35 * k, seed + 3) + .6 * noise(px, px, .03 * k, .6 * k, seed + 4); hole = ss(noise(px, px, .0040 * k, .0040 * k, seed + 5) + .3 * mid, .95, 1.25) * pits
    v = 1 + .06 * big + .05 * mid + grain * fine + .11 * bands * layer; col = hexa(tone) * v[..., None]; col = col * (1 + bands * .05 * layer[..., None] * np.array((1.2, .2, -1.2))); col = col * (1 - .62 * hole[..., None]); return drawn(name, col, wide, wide, np.clip(rough + .06 * mid + .12 * hole, .2, .95), height=.0005 * mid + .00022 * fine - .0016 * hole + .0004 * bands * layer)
def aggregate(name, tone="#c6b08c", chips=("#e6d9bf", "#a98f6d", "#8c7a66", "#d8c4a0", "#f0e8d8"), wide=1., seed=9):
    """Washed concrete: small rounded stones show at its surface."""
    px = 1024; n = 150; k = px // n; r = np.random.default_rng(seed); X = (np.arange(px) + .5) / px * n; i = X.astype(int); best = np.full((px, px), 9., np.float32); who = np.zeros((px, px), int); jx, jy, size = r.uniform(.15, .85, (n, n)), r.uniform(.15, .85, (n, n)), r.uniform(.30, .62, (n, n))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): u, v = (i + a) % n, (i + b) % n; d = np.hypot((X - i)[None] - a - jx[v][:, u], (X - i)[:, None] - b - jy[v][:, u]) / size[v][:, u]; m = d < best; best = np.where(m, d, best); who = np.where(m, v[:, None] * n + u[None], who)
    on = ss(best, 1.05, .85); C = np.array([hexa(c) for c in chips])[r.integers(0, len(chips), n * n)] * r.uniform(.82, 1.12, (n * n, 1)); base = hexa(tone) * (1 + .08 * noise(px, px, 60, 60, seed) + .10 * noise(px, px, 2, 2, seed + 1))[..., None] * .86; return drawn(name, np.clip(base * (1 - on[..., None]) + C[who] * on[..., None], 0, 1), wide, wide, .82 - .15 * on, .0012 * np.sqrt(np.clip(1 - best ** 2 * .9, 0, 1)) * on)
def decking(name, tone, n=8, wide=.14, long=2.4, ribs=10, grey=.12, seed=5):
    """Hardwood boards side by side, each cut from another tree, with fine grooves against slipping. The joints are not in the picture: every board is a body of its own."""
    w, h = 1024, 2048; k = w / (n * wide); X = (np.arange(w) + .5) / w * n; i = X.astype(int); f = X - i; r = np.random.default_rng(seed); g = noise(h, w, .55 * h / long, .0022 * k, seed) * .6 + noise(h, w, .20 * h / long, .0009 * k, seed + 1) * .5; big = noise(h, w, .5 * h / long, .04 * k, seed + 2)
    for j in range(n): on = i == j; q = int(r.integers(h)); g[:, on] = np.roll(g[:, on], q, 0); big[:, on] = np.roll(big[:, on], q, 0)
    own = r.normal(0, 1, (n, 2)); rib = .5 + .5 * np.cos(f * ribs * 2 * np.pi) if ribs else np.zeros(w); flat = ss(np.minimum(f, 1 - f), .03, .07); rib = (rib ** .7 * flat)[None]; col = hexa(tone) * (1 + .20 * g + .10 * big + .15 * own[i, 0])[..., None]; col = col * (1 + .05 * own[i, 1][None, :, None] * np.array((1, .1, -1))); m = col.mean(-1, keepdims=True); col = col + (m * np.array((1.08, 1.02, .97)) - col) * grey; col = col * (1 - .42 * rib[..., None])
    return drawn(name, np.clip(col, 0, 1), n * wide, long, np.clip(.50 + .08 * g + .12 * rib, .2, .95), height=-.0011 * rib + .00012 * g)
def leaf_picture(name, tones, edge=None, wide=.16, veins=0, rough=.42, seed=7, heart=None):
    """Four leaves side by side, base at the bottom. tones = colours from base to tip, edge = colour of the margin, heart = colour at the very base."""
    w, h = 512, 1024; n = 4; r = np.random.default_rng(seed); X = (np.arange(w) + .5) / w * n; i = X.astype(int); f = np.abs((X - i) * 2 - 1)[None]; y = ((np.arange(h) + .5) / h)[:, None]; T = np.array([hexa(t) for t in tones]); at = np.linspace(0, 1, len(T)); col = np.stack([np.interp(y[:, 0], at, T[:, c]) for c in range(3)], -1)[:, None] * np.ones((1, w, 1)); line = noise(h, w, 260, 2.2, seed); cloud = noise(h, w, 60, 26, seed + 1); own = r.normal(0, 1, n)[i][None]
    col = col * (1 + .10 * line + .08 * cloud + .07 * own)[..., None]
    if veins: s = np.abs(((y * veins + f * veins * .28) % 1) - .5) * 2; v = ss(s, .82, .97) * ss(f, 1., .9); col = col + (hexa(tones[-1]) * 1.25 - col) * (v * .35)[..., None]
    if edge: b = ss(f + .16 * line + .05 * cloud, .52, .66); col = col * (1 - b[..., None]) + hexa(edge) * (1 + .06 * line + .05 * own)[..., None] * b[..., None]
    mid = ss(f, .075, .02); col = col + (np.minimum(col * 1.35 + .04, 1) - col) * mid[..., None] * .7
    if heart: q = ss(y, .52, .12)[..., None]; col = col * (1 - q) + hexa(heart) * q
    return drawn(name, np.clip(col, 0, 1), wide, wide * 2, rough, height=.0004 * line * wide - .0012 * mid * wide / .16)

# ---------------------------------------------------------------- texture coordinates
def tiled(p, size, shift=(0., 0.)):
    """Texture coordinates straight from the place, seen from the side each face looks to; size = metres that the picture covers."""
    def f(P, N): a = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1)[:, None, None]; return (np.where(a == 0, P[..., [1, 2]], np.where(a == 1, P[..., [0, 2]], P[..., [1, 0]])) + np.asarray(shift, float)) / size
    return p.uv(f)
def cut(c, size, mat, wide=1.2, r=.004, seed=0, **k):
    """A block of stone that shows its own part of the picture."""
    return tiled(block_((0, 0, 0), size, mat, r, **k), wide, np.random.default_rng(seed).random(2) * wide).move(*c)

# ---------------------------------------------------------------- the basin
def basin(G, floor, mat, top=-.03, size=1.2, below=None, wide=2.4):
    """Walls and floor of a pool with the outline G, seen from inside. below = the material of the floor, whose picture covers `wide` metres."""
    G = np.asarray(G, float); G = G if area(G) > 0 else G[::-1]; B = np.roll(G, -1, 0); L = np.r_[0, np.cumsum(np.linalg.norm(B - G, axis=1))]; out = []
    for a, b, u0, u1 in zip(G, B, L, L[1:]): d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0], 0)); q = np.array([(*a, floor), (*b, floor), (*b, top), (*a, top)]); w = np.array([(u0, floor), (u1, floor), (u1, top), (u0, top)]) / size; T = [(0, 1, 2), (0, 2, 3)]; P = q[np.array(T)]; W = w[np.array(T)]; ok = np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0]) @ n > 0; out.append(Piece(P if ok else P[:, ::-1], mat, np.broadcast_to(n, P.shape), W if ok else W[:, ::-1]))
    return bag(*out, level_([G], floor, below or mat, uv=lambda A: A[:, ::-1] / (wide if below else size)))
def step(s0, s1, x0, x1, top, floor, mat, size=1.2): """A step or a bench in the basin. Where it meets a wall it goes a little way into it."""; return tiled(block_(((s0 + s1) / 2, (x0 + x1) / 2, (top + floor) / 2 - .01), (abs(s1 - s0), abs(x1 - x0), top - floor + .02), mat, .006), size)
def ripples(seed=1, tall=.007, n=22, waves=(.20, 1.8)):
    """Height and slope of water that somebody has just left. Returns f(s, x) -> (z, dz/ds, dz/dx)."""
    r = np.random.default_rng(seed); L = np.exp(r.uniform(np.log(waves[0]), np.log(waves[1]), n)); a = r.uniform(0, 2 * np.pi, n); K = 2 * np.pi / L[:, None] * np.c_[np.cos(a), np.sin(a)]; p = r.uniform(0, 2 * np.pi, n); A = tall * (L / waves[1]) ** .9 / math.sqrt(n / 4)
    def f(s, x): t = np.multiply.outer(s, K[:, 0]) + np.multiply.outer(x, K[:, 1]) + p; c = np.cos(t) * A; return (np.sin(t) * A).sum(-1), (c * K[:, 0]).sum(-1), (c * K[:, 1]).sum(-1)
    return f
def water(G, z, mat="pool_water", seed=1, tall=.007):
    """The surface of the water inside the outline G."""
    G = np.asarray(G, float); d = pick(.035, .10, .30, 9.); g = dense(G, max(d, .1)); lo, hi = G.min(0), G.max(0); q = np.stack(np.meshgrid(np.arange(lo[0] + d / 2, hi[0], d), np.arange(lo[1] + d / 2, hi[1], d), indexing="ij"), -1).reshape(-1, 2); q = q + (np.arange(len(q)) % 2)[:, None] * d * .01
    if len(q): q = q[is_inside(q, G)]; q = q[line_distance(q, G) > d * .45] if len(q) else q
    A, T = web([g], q); h, a, b = ripples(seed, tall)(A[:, 0], A[:, 1]); P = np.c_[A, z + h][T]; N = unit(np.c_[-a, -b, np.ones(len(a))])[T]; U = A[T][..., ::-1]; bad = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[bad], N[bad], U[bad] = P[bad][:, ::-1], N[bad][:, ::-1], U[bad][:, ::-1]; return Piece(P, mat, N, U)
def earth(outer, holes, low, top=-.032):
    """The piece of ground around the pool, cut out like a cake: a bed of concrete below the deck and its cut sides."""
    G = np.asarray(outer, float); g = np.vstack([G, G[:1]]); P = quads(np.stack([np.c_[g, np.full(len(g), low)], np.c_[g, np.full(len(g), top)]]))[0]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P if (n * (P.mean(1) - np.r_[G.mean(0), 0])).sum() > 0 else P[:, ::-1]; return bag(level_([G, *holes], top, "concrete_bed"), tiled(Piece(P, "concrete_cut", smooth=20), 2.), level_([G], low, "concrete_cut", True))
def fitting(o, way, kind="inlet"):
    """The small white parts of every pool: inlet (a nozzle in the wall), drain (a grid in the floor), light (a round lamp under water)."""
    if LEVEL[0] > 2: return none()
    r = dict(inlet=.045, drain=.14, light=.105)[kind]; p = [turned([(r, 0), (r, .006), (r * .86, .013), (r * .70, .013), (r * .66, .006), (0, .006)] if kind != "light" else [(r, 0), (r, .010), (r * .88, .020), (r * .80, .020), (r * .78, .012)], "plastic_white" if kind != "light" else "chrome", 32, .001)]
    if kind == "light": p.append(turned([(r * .79, .010), (r * .5, .017), (0, .019)], "lamp_pool", 24, 0))
    if kind == "inlet": p.append(turned([(.020, .006), (.020, .016), (.012, .018), (.011, .008), (0, .008)], "plastic_white", 18, .0008))
    if kind == "drain" and LEVEL[0] < 2: p += [plate(rounded2([(-.092 * c, y - .004), (.092 * c, y - .004), (.092 * c, y + .004), (-.092 * c, y + .004)], .003, 2), .0062, .0085, "trim_black", .0005) for y in np.linspace(-.07, .07, 9) for c in (math.sqrt(1 - (y / .096) ** 2),)]
    return bag(*p).aim(o, way)

# ---------------------------------------------------------------- the deck
def board(s, x0, x1, wide, z=0., thick=.028, mat="deck_dark", k=0, n=8, long=2.4):
    """One board along x with its upper face at z. k = which board of the picture it shows."""
    L = x1 - x0; shift = np.random.default_rng(k).random(); f = lambda P, N: np.stack([(k % n + np.where(np.abs(N[..., 0]) > .7, .015, np.clip(P[..., 0] / wide + .5, .015, .985))) / n, (P[..., 1] + np.where(np.abs(N[..., 1]) > .7, P[..., 2], 0)) / long + shift], -1); return block_((0, 0, 0), (wide, L, thick), mat, .003).uv(f).move(s, (x0 + x1) / 2, z - thick / 2)
def deck(s0, s1, spans, wide=.14, gap=.006, z=0., mat="deck_dark", longest=2.6, seed=1):
    """Rows of boards between s0 and s1. spans(s0 of the row, s1 of the row) = [(x0, x1)] where the deck lies."""
    r = np.random.default_rng(seed); n = max(1, round((s1 - s0) / (wide + gap))); w = (s1 - s0) / n; out = []; k = int(r.integers(99))
    if LEVEL[0] == 3: n = max(1, n // 3); w = (s1 - s0) / n
    for i in range(n):
        a, b = s0 + w * i, s0 + w * (i + 1)
        for x0, x1 in spans(a, b):
            m = max(1, math.ceil((x1 - x0) / longest)); q = np.linspace(x0, x1, m + 1)
            if m > 1 and i % 2: q[1:-1] += (x1 - x0) / m * .5 * (1 if m == 2 else .8) - .3
            for u, v in zip(q, q[1:]): k += 1; j = float(r.normal(0, .0007)); out.append(board((a + b) / 2, u + gap / 3, v - gap / 3, w - gap, z + j, mat=mat, k=k))
    return bag(*out)
def screws(s0, s1, xs, w=.146, z=0.): """The heads of the screws in two lines of every board."""; n = round((s1 - s0) / w); q = (s1 - s0) / n; return bag(*(turned([(.0042, 0), (.0040, .0008), (0, .0009)], "chrome", 8, 0).aim((s0 + q * (i + f), x, z), (0, 0, 1)) for i in range(n) for f in (.25, .75) for x in xs)) if LEVEL[0] < 1 else none()

# ---------------------------------------------------------------- plants
def leaves(B, D, L, W, mat, droop=.4, fold=.22, m=None, seed=1, shape=None, across=None, roll=None):
    """Many leaves at once. B = where they begin, D = the way they start, L and W = length and half the width of each; droop = how far the tip hangs below that way; roll = how far each one is turned around its own middle, in degrees."""
    B, D = np.asarray(B, float), unit(np.asarray(D, float)); n = len(B); L, W = np.broadcast_to(np.asarray(L, float), n), np.broadcast_to(np.asarray(W, float), n)
    if not n: return none()
    m = pick(8, 4, 2, 1) if m is None else m; c = (pick(5, 3, 3, 2) if across is None else across); t = np.linspace(0, 1, m + 1); r = np.random.default_rng(seed); q = np.where(np.abs(D[:, 2:]) > .97, unit(r.normal(size=(n, 3)) * (1, 1, 0)), np.cross(D, (0, 0, 1.))); X = unit(q); g = np.broadcast_to(np.asarray(droop, float), n)
    if roll is not None: k = np.radians(np.broadcast_to(np.asarray(roll, float), n))[:, None]; X = X * np.cos(k) + np.cross(D, X) * np.sin(k)
    C = B[:, None] + D[:, None] * (L[:, None] * t)[..., None]; C[..., 2] -= (g * L)[:, None] * t ** 2; T = unit(np.gradient(C, axis=1)) if m > 1 else np.repeat(D[:, None], 2, 1); Z = np.cross(X[:, None], T); w = (shape or (lambda t: np.maximum(np.sin(np.pi * np.clip(t, 0, 1) ** .72) ** .75, .16 * (1 - t))))(t); a = np.linspace(-1, 1, c)
    off = a[None, None] * (W[:, None] * w)[..., None]; P = C[:, :, None] + X[:, None, None] * off[..., None] + Z[:, :, None] * (np.abs(off) * fold)[..., None]; N = unit(Z[:, :, None] - X[:, None, None] * (np.sign(a) * fold * (np.abs(a) > 0))[None, None, :, None]); N = np.broadcast_to(N, P.shape); k = r.integers(0, 4, n); U = np.stack(np.broadcast_arrays((k[:, None, None] + .5 + a[None, None] * .49) / 4, t[None, :, None]), -1); I = np.arange(P[..., 0].size).reshape(P.shape[:3]); F = np.stack([I[:, :-1, :-1], I[:, :-1, 1:], I[:, 1:, 1:], I[:, 1:, :-1]], -1).reshape(-1, 4); F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); P, N, U = P.reshape(-1, 3)[F], N.reshape(-1, 3)[F], U.reshape(-1, 2)[F]
    bad = dot(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), N.mean(1)) < 0; P[bad], N[bad], U[bad] = P[bad][:, ::-1], N[bad][:, ::-1], U[bad][:, ::-1]; ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-11; return Piece(P[ok], mat, N[ok], U[ok])
def whorl(o, n, L, W, mat, up=78, down=-8, high=.06, droop=.35, seed=1, way=(0, 0, 1), **k):
    """Leaves around the end of a stem, the young ones steep in the middle, the old ones flat below."""
    r = np.random.default_rng(seed); i = np.arange(n); f = (i + .5) / n; a = i * 2.39996 + r.normal(0, .15, n); e = np.radians(up + (down - up) * f ** .85 + r.normal(0, 5, n)); D = np.c_[np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]; w = unit(np.asarray(way, float)); x = unit(np.cross((0, 1., 0), w)); D = D @ np.array([x, np.cross(w, x), w]); B = np.asarray(o, float) - w * (high * f)[:, None]; return leaves(B, D, L * r.uniform(.78, 1.1, n) * (.72 + .28 * np.minimum(f * 3, 1)), W * r.uniform(.85, 1.1, n), mat, droop * r.uniform(.5, 1.4, n), seed=seed, **k)
def song(o, stems=8, high=.42, wide=.20, seed=1, mat="leaf_song"):
    """Dracaena reflexa, in Indonesian gardens a row of yellow-green tufts: thin stems, each with a head of narrow striped leaves."""
    r = np.random.default_rng(seed); out = []; stems = pick(stems, stems, max(3, stems * 2 // 3), max(2, stems // 3))
    for j in range(stems):
        a = j * 2.39996 + r.uniform(-.3, .3); q = wide * math.sqrt((j + .3) / stems); h = high * r.uniform(.62, 1.) * (1 - .30 * j / stems); foot = np.array((q * .35 * math.cos(a), q * .35 * math.sin(a), 0)); tip = np.array((q * math.cos(a), q * math.sin(a), h)); d = unit(tip - foot + (0, 0, .15))
        if LEVEL[0] < 2: out.append(hose([foot - (0, 0, .03), (foot + tip) / 2 + (0, 0, .03), tip], .006, "bark_green", n=6, steps=3))
        out.append(whorl(tip, pick(34, 26, 14, 7), .165, .0125 * pick(1, 1, 1.4, 2.4), mat, high=.13, droop=.30, seed=int(r.integers(1e6)), way=d, across=pick(3, 3, 2, 2), m=pick(6, 3, 2, 1)))
    return bag(*out).move(*o)
def frangipani(o, high=2.7, seed=4, rounds=4, lean=(.10, .16), bloom=.45):
    """Kamboja: a smooth grey trunk that forks again and again like antlers, bare up to the ends, where long leaves and white flowers with a yellow heart sit."""
    r = np.random.default_rng(seed); wood, tips = [], []; rounds = pick(rounds, rounds, rounds, rounds - 1); one = high / (1 + .80 + .80 * .74 + .5 + .36)
    def grow(p, d, L, w, k):
        q = p + d * L; mid = (p + q) / 2 + r.normal(0, .035 * L, 3); wood.append(hose([p - d * w * .4, mid, q], [w, w * .86, w * .80], "bark_grey", n=pick(18, 14 if k == rounds else 10, 7, 5), steps=pick(8, 5, 3, 2)))
        if k == 0: tips.append((q, d)); return
        n = 3 if r.random() < (.55 if k > 1 else .30) else 2; a0 = r.uniform(0, 6.283); x = unit(np.cross(d, (.3, 1., .2))); y = np.cross(d, x)
        for i in range(n): a = a0 + 6.283 * i / n + r.normal(0, .25); t = math.radians(r.uniform(30, 47)); e = unit(d * math.cos(t) + (x * math.cos(a) + y * math.sin(a)) * math.sin(t) + (0, 0, .22)); grow(q - d * w * .3, e, L * r.uniform(.66, .82), w * .70, k - 1)
    grow(np.array((0, 0, -.04)), unit(np.array((*lean, 1.))), one, .062, rounds); out = [*wood]; more = pick(1, 1, 1, 2)
    for i, (q, d) in enumerate(tips[::more]):
        out.append(whorl(q, pick(15, 12, 9, 6), .27, .038 * pick(1, 1, 1.15, 1.6), "leaf_frangipani", up=66, down=-14, high=.05, droop=.42, seed=100 + i, way=unit(d + (0, 0, .5)), fold=.16))
        if r.random() < bloom and LEVEL[0] < 3:
            for j in range(int(r.integers(3, 8))): a = j * 2.4; w = unit(np.array((math.cos(a), math.sin(a), 1.1))); c = q + (0, 0, .05) + w * r.uniform(.06, .11); out.append(flower(c, w, .036, seed=int(r.integers(1e6))))
    return bag(*out).move(*o)
def flower(o, way, L, seed=1):
    """Five petals, each a little over its neighbour."""
    w = unit(np.asarray(way, float)); x = unit(np.cross(w, (.2, 1., .1))); y = np.cross(w, x); a = np.arange(5) * 2 * np.pi / 5; D = x * np.cos(a)[:, None] + y * np.sin(a)[:, None] + w * .38; return leaves(np.repeat(np.asarray(o, float)[None], 5, 0), D, L, L * .36, "petal_white", droop=0., fold=.10, m=pick(4, 2, 1, 1), across=pick(5, 3, 2, 2), seed=seed, shape=lambda t: np.where(t < .5, .25 + 1.3 * t, np.sqrt(np.clip(1 - ((t - .58) / .44) ** 2, .02, 1)) * .92))

def broad(o, high=.42, stems=4, seed=1, mat="leaf_broad"):
    """A pot plant with wide spotted leaves on short stems, as dumb cane and aglaonema have."""
    r = np.random.default_rng(seed); out = []
    for j in range(pick(stems, stems, stems, 2)): a = j * 2.4 + r.uniform(-.3, .3); h = high * r.uniform(.45, .8); q = .055 * math.sqrt(j); foot = np.array((q * math.cos(a), q * math.sin(a), -.02)); tip = foot + (.05 * math.cos(a), .05 * math.sin(a), h); out += [hose([foot, (foot + tip) / 2 + (0, 0, .01), tip], .010, "bark_green", n=8, steps=3), whorl(tip, pick(11, 9, 7, 4), .27, .052 * pick(1, 1, 1.1, 1.5), mat, up=74, down=6, high=.17, droop=.42, fold=.20, seed=int(r.integers(1e6)), way=unit(tip - foot + (0, 0, .4)))]
    return bag(*out).move(*o)
def blades(o, n=46, L=.55, W=.016, seed=1, mat="leaf_yucca", up=84, down=-12, droop=.10, fold=.35, high=.10, trunk=0.):
    """A tuft of stiff pointed leaves: yucca with thin ones, agave with few, wide, thick ones. trunk = height of its bare stem."""
    c = np.array((0, 0, trunk)); r = np.random.default_rng(seed); p = [whorl(c + (0, 0, high), int(n * pick(1.2, 1., .5, .22)), L, W * pick(1, 1, 1.5, 2.6), mat, up=up, down=down, high=high, droop=droop, fold=fold, seed=seed, shape=lambda t: np.interp(t, (0, .25, .55, .85, 1), (.72, 1., .92, .45, .02)), m=pick(7, 4, 2, 1), across=pick(5, 3, 3, 2))]
    if trunk: p.append(hose([(0, 0, -.03), (.02 * r.normal(), .02 * r.normal(), trunk * .5), (0, 0, trunk + high)], [.034, .028, .026], "bark_grey", n=10, steps=4))
    return bag(*p).move(*o)
def dragon(o, high=1.7, seed=1, stems=3):
    """A dragon tree: thin bare stems that fork once or twice, each with a tuft at its end."""
    r = np.random.default_rng(seed); out = []
    for j in range(stems):
        a = 2.1 * j + r.uniform(0, .6); foot = np.array((.05 * math.cos(a), .05 * math.sin(a), -.03)); k = foot + (.12 * math.cos(a), .12 * math.sin(a), high * r.uniform(.42, .60)); out.append(hose([foot, (foot + k) / 2 + r.normal(0, .025, 3), k], [.020, .017, .015], "bark_grey", n=8, steps=5))
        for i in range(2 if LEVEL[0] < 3 else 1): b = a + (1.1 if i else -1.0) + r.uniform(-.3, .3); t = k + (.24 * math.cos(b), .24 * math.sin(b), high * r.uniform(.24, .44)); out += [hose([k - (0, 0, .02), (k + t) / 2 + (.05 * math.cos(b), .05 * math.sin(b), -.02), t], [.014, .012, .012], "bark_grey", n=7, steps=4), blades(t - (0, 0, .08), 38, .34, .010, int(r.integers(1e6)), "leaf_dragon", droop=.30, down=-25, high=.10)]
    return bag(*out).move(*o)
def fern(o, n=16, L=.55, seed=1, mat="leaf_fern"):
    """Slim arching fronds in a funnel, each a feather of narrow leaflets that are turned a little, so that light and shade fall between them; far away a frond is one leaf."""
    r = np.random.default_rng(seed); m = pick(20, 14, 5, 0); a = np.arange(n) * 2.4 + r.uniform(-.2, .2, n); e = np.radians(r.uniform(38, 74, n)); D = np.c_[np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]; L = L * r.uniform(.7, 1.1, n); few = slice(None, None, pick(1, 1, 1, 2)); D, L = D[few], L[few]; n = len(L)  # the same fronds in every version
    if not m: return leaves(np.zeros((n, 3)), D, L, L * .17, mat, .62, m=2, seed=seed).move(*o)
    out = []; t = (np.arange(m) + .8) / m; B, W, S, H, turn = [], [], [], [], []
    for d, l in zip(D, L):
        c = d * (l * t)[:, None]; c[:, 2] -= .62 * l * t ** 2; g = unit(np.gradient(c, axis=0)); x = unit(np.cross(g, (0, 0, 1.))); up = unit(np.cross(x, g))
        for k in (1, -1): B.append(c); W.append(unit(x * k + g * .42 + up * .22 + r.normal(0, .05, c.shape))); S.append(l * .17 * np.sin(np.pi * np.clip(t * .92 + .10, 0, 1)) ** .8 + .012); H.append(np.full(m, l / m * pick(.31, .36, .56))); turn.append(k * pick(24, 24, 6) + r.normal(0, 7, m))
        out.append(sweep(np.vstack([(0, 0, 0), c[pick(0, 1)::pick(1, 2)]]), .0025, "bark_green", n=pick(5, 3))) if LEVEL[0] < 2 else None
    edge = ((0, .12, .5, .85, 1), (.35, 1, .92, .5, .06)) if LEVEL[0] < 2 else ((0, 1), (1, .4))
    out.append(leaves(np.concatenate(B), np.concatenate(W), np.concatenate(S), np.concatenate(H), mat, .22, .12, m=pick(4, 2, 1), across=pick(3, 2, 2), seed=seed, roll=np.concatenate(turn), shape=lambda t: np.interp(t, *edge))); return bag(*out).move(*o)
def hedge(o, size, n=420, leaf=.045, seed=1, mat="leaf_hedge"):
    """A clipped little shrub: leaves on the outside of a round body, dark twigs inside."""
    r = np.random.default_rng(seed); n = int(n * pick(1.4, 1., .4, .10)); q = unit(r.normal(size=(n, 3))); q[:, 2] = np.abs(q[:, 2]); h = np.asarray(size, float) / 2 * (1, 1, 2); lump = 1 + .13 * np.sin(q @ np.array((5., 3, 4)) + seed) + .10 * np.sin(q @ np.array((-4., 7, 2)) + 2 * seed); P = q * h * (lump * r.uniform(.80, 1., n))[:, None]; D = unit(q + r.normal(0, .55, (n, 3)) + (0, 0, .35)); k = leaf * pick(1, 1, 1.6, 3.2)
    t = np.linspace(0, np.pi / 2, pick(7, 5, 4, 3)); return bag(leaves(P, D, k * r.uniform(.7, 1.2, n), k * .30, mat, .25, m=pick(3, 2, 1, 1), across=pick(3, 2, 2, 2), seed=seed), turned([(math.cos(a) * .80, math.sin(a) * .80) for a in t], "leaf_dark", 18, 0, smooth=70).aim((0, 0, 0), (0, 0, 1)).to(a=(h[0], 0, 0), b=(0, h[1], 0), c=(0, 0, h[2]))).move(*o)
def lawn(G, z, each=900, seed=1):
    """Short grass: a green ground and single blades."""
    G = np.asarray(G, float); r = np.random.default_rng(seed); lo, hi = G.min(0), G.max(0); n = int(np.prod(hi - lo) * each * pick(2., 1., .25, 0)); q = r.uniform(lo, hi, (n, 2)); q = q[is_inside(q, G)] if n else q; n = len(q); out = [level_([G], z, "turf_green", uv=lambda A: A[:, ::-1] / 1.)]
    if n: k = pick(1, 1.6, 2.6); out.append(leaves(np.c_[q, np.full(n, z - .003)], np.c_[r.normal(0, .5, (n, 2)), np.ones(n)], r.uniform(.022, .042, n), .0016 * k, "leaf_grass_short", .35, m=pick(2, 1, 1), across=2, seed=seed, shape=lambda t: np.interp(t, (0, 1), (1, .08))))
    return bag(*out)
def box_planter(o, wide=.52, high=.62, foot=.36, mat="planter_black"):
    """A square pot that gets wider towards its rim."""
    a = lambda w, r: round_([(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)], r, 4); rows = [(foot - .01, 0.), (foot, .01), (wide, high - .03), (wide, high - .004), (wide - .008, high), (wide - .055, high), (wide - .06, high - .06)]; g = np.array([np.c_[a(w, .018), np.full(len(a(w, .018)), z)] for w, z in rows]); g = np.concatenate([g, g[:, :1]], 1); P = quads(g)[0]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P if (n * (P.mean(1) * (1, 1, 0)))[: len(P) // 2].sum() > 0 else P[:, ::-1]; return bag(Piece(P, mat, smooth=30), level_([a(wide - .058, .018)], high - .055, "soil_dark")).move(*o)
def pot(o, r=.16, h=.24, mat="pot_stone"):
    """A round pot with a thick rim and earth inside."""
    return bag(tiled(turned([(r * .72, 0), (r * .92, h * .35), (r, h * .72), (r * .98, h - .012), (r * .96, h), (r * .82, h), (r * .80, h - .03)], mat, 44, .003), .5), turned([(r * .82, h - .035), (0, h - .025)], "soil_dark", 24, 0)).aim((0, 0, 0), (0, 0, 1)).move(*o)
def crumbs(G, z):
    """Lumps of soil and bark on the planter bed."""
    if LEVEL[0] > 1: return []
    from ground import rock, strew
    r = np.random.default_rng(5); n = pick(1500, 420); lo, hi = G.min(0), G.max(0); q = r.uniform(lo, hi, (n * 3, 2)); q = q[is_inside(q, G)][:n]; q = q[line_distance(q, G) > .025]; shapes = [rock(k, .25, 9, .7, 0) for k in range(4)]; P = np.stack([q[:, 1], -q[:, 0], np.full(len(q), z)], 1); return [strew(P, r.uniform(.014, .042, len(q)), shapes, "soil_dark", 4)]
def lime(o, high=1.7, wide=.55, seed=1, fruits=16):
    """A young lime tree: a thin trunk, a loose round crown of small shining leaves, and green fruits between them."""
    r = np.random.default_rng(seed); c = np.array((.03, .02, high - wide * .80)); fork = np.array((.02, .01, high * .38)); out = [hose([(0, 0, -.03), fork / 2 + (.015, -.01, 0), fork], [.021, .018, .016], "bark_grey", n=10, steps=4)]; k = pick(24, 16, 9, 4); d = unit(r.normal(size=(k, 3)) + (0, 0, .25)); B, D = [], []
    for v in d:
        e = c + v * wide * r.uniform(.62, .92) * (1, 1, .92); m = (fork + e) / 2 + (0, 0, .06); out.append(hose([fork, m, e], [.010, .007, .003], "bark_grey", n=pick(8, 6, 4, 3), steps=pick(5, 4, 2, 1))); n = pick(80, 62, 26, 11); t = r.uniform(.35, 1., n)[:, None]; b = np.where(t < .6, fork + (m - fork) * t / .6, m + (e - m) * (t - .6) / .4) + r.normal(0, .055, (n, 3)); B.append(b); D.append(unit(v * .5 + r.normal(0, .6, (n, 3)) + (0, 0, .30)))
    B, D = np.concatenate(B), np.concatenate(D); g = pick(1, 1, 1.5, 2.6); L = r.uniform(.055, .088, len(B)) * g; out.append(leaves(B, D, L, L * .27, "leaf_lime", .35, .20, m=pick(4, 2, 1, 1), across=pick(3, 2, 2, 2), seed=seed))
    for v in (unit(r.normal(size=(fruits, 3)) - (0, 0, .3)) if LEVEL[0] < 3 else ()): w = .023 * r.uniform(.85, 1.15); a = np.linspace(-1, 1, pick(12, 7, 5)); out.append(turned([(w * math.sqrt(max(0, 1 - x * x)) + (.0005 if abs(x) < 1 else 0), w * 1.12 * x) for x in a], "fruit_lime", pick(18, 12, 7), 0, smooth=70).aim(c + v * wide * .86 * (1, 1, .9), unit(np.array((*r.normal(0, .25, 2), 1.)))))
    return bag(*out).move(*o)
def bowl(o, r=.27, h=.20, mat="stone_pale"):
    """A round bowl of stone, full to the rim."""
    return bag(tiled(turned([(0, 0), (r * .42, 0), (r * .46, .012), (r * .78, h * .40), (r * .97, h * .82), (r, h), (r * .985, h + .010), (r * .90, h + .010), (r * .88, h - .02), (r * .80, h - .05), (0, h - .07)], mat, pick(72, 48, 24, 12), .003), .8), turned([(r * .885, h - .008), (0, h - .008)], "pool_water", pick(72, 48, 24, 12), 0)).aim((0, 0, 0), (0, 0, 1)).move(*o)
def fall(o, out=.30, down=.7, wide=.085):
    """A thin sheet of water that leaves the lip of a bowl along s and gets narrower as it falls."""
    n = pick(28, 14, 6, 3); t = np.linspace(0, 1, n + 1); y = np.linspace(-1, 1, pick(9, 5, 3, 2)); w = wide * (1 - .45 * t ** .7); s = out * t; z = -down * t ** 2; thin = .004 * (1 - .4 * t); wave = lambda k: .0045 * np.sin(15 * t[:, None] + 4 * y[None] + k) * t[:, None] ** .5 + .003 * np.sin(31 * t[:, None] - 9 * y[None] + 2 * k); P = lambda e: np.stack([s[:, None] + e * thin[:, None] * (1 - y[None] ** 2) + wave(0), w[:, None] * y[None] / 2, np.broadcast_to(z[:, None], (n + 1, len(y))) + e * thin[:, None] * .5], -1); a = textiles.grid(P(1), np.zeros((n + 1, len(y), 2)), "water_fall"); a = a if a.N[..., 0].mean() > 0 else a.over(); b = textiles.grid(P(-1), np.zeros((n + 1, len(y), 2)), "water_fall"); b = b if b.N[..., 0].mean() < 0 else b.over(); return bag(a, b).move(*o)
def river(seed, squash=.55, finer=0):
    """A stone that water has rounded, about 1 m long: a ball of twenty triangles pulled out of shape. Returns (places, triangles)."""
    r = np.random.default_rng(seed); g = (1 + 5 ** .5) / 2; V = unit(np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float)); T = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(finer): e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, at = np.unique(e, axis=0, return_inverse=True); a, b, c = (at.reshape(-1).reshape(3, -1) + len(V)); V = np.vstack([V, unit(V[u[:, 0]] + V[u[:, 1]])]); T = np.vstack([np.c_[T[:, 0], a, c], np.c_[T[:, 1], b, a], np.c_[T[:, 2], c, b], np.c_[a, b, c]])
    k = r.normal(0, 1.4, (3, 3)); V = V * (1 + .07 * np.sin(V @ k.T + r.uniform(0, 6, 3)).sum(1))[:, None] * (.5, .5 * r.uniform(.62, .92), .5 * squash * r.uniform(.8, 1.2)); return V / np.ptp(V, 0).max(), T
def pebbles(G, z, n, sizes=(.03, .075), mat="pebble_grey", seed=1, holes=(), layers=1, squash=.55):
    """River stones that fill the outline G, the large ones first, so that few of them share a place."""
    from ground import strew
    r = np.random.default_rng(seed); n = int(n * pick(1.15, 1., .45, .12)); grow = pick(1, 1, 1.35, 2.4); G = np.asarray(G, float); lo, hi = G.min(0), G.max(0); d = np.sort(np.exp(r.uniform(np.log(sizes[0]), np.log(sizes[1]), n)))[::-1] * grow; at = []; cell = {}; w = sizes[1] * grow
    for k in d:
        for _ in range(24):
            q = r.uniform(lo, hi); c = tuple((q / w).astype(int))
            if not is_inside(q[None], G)[0] or line_distance(q[None], G)[0] < k * .42 or any(is_inside(q[None], h)[0] for h in holes): continue
            if all(np.hypot(*(q - p)) > (k + m) * .40 for i in (-1, 0, 1) for j in (-1, 0, 1) for p, m in cell.get((c[0] + i, c[1] + j), ())): at.append((*q, k)); cell.setdefault(c, []).append((q, k)); break
    a = np.array(at); shapes = [river(k, squash, 0 if LEVEL[0] else 1) for k in range(7)]; return strew(np.c_[a[:, 1], -a[:, 0], np.full(len(a), z)], a[:, 2], shapes, mat, seed, tilt=.22, sink=.12, smooth=170)

# ---------------------------------------------------------------- steel, glass, and lamps
def along(p, path, wide, long):
    """Texture coordinates for a bar along a path: the grain follows it."""
    q = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    def f(P, N): X = P.reshape(-1, 3); m = X.reshape(-1, 3, 3).mean(1); i = np.concatenate([((c[:, None, :2] - (q[:-1] + q[1:])[None, :, :2] / 2) ** 2).sum(-1).argmin(1) for c in np.array_split(m, max(1, len(m) // 2000))]); i = np.repeat(i, 3); d = unit(q[i + 1] - q[i]); t = L[i] + ((X - q[i]) * d).sum(-1); w = np.where(np.abs(N.reshape(-1, 3)[:, 2]) > .6, ((X - q[i]) * np.cross(d, (0, 0, 1.))).sum(-1), X[:, 2]); return np.stack([w / wide, t / long], -1).reshape(-1, 3, 2)
    return p.uv(f)
def ladder(o, wide=.50, deep=1.05, high=.72, out=.46):
    """The steel ladder of a pool: two bent tubes that stand on the deck and reach into the water, with grooved treads. It faces the water along -s; o = the edge of the basin."""
    p = []; q = [(out, 0), (out, high * .55), (out * .82, high * .93), (out * .42, high), (.02, high * .84), (-.13, high * .45), (-.15, -.05), (-.15, -deep)]
    for e in (1, -1): p += [hose([(s, e * wide / 2, z) for s, z in q], .0215, "chrome", n=20, steps=9), turned([(.052, 0), (.052, .008), (.044, .018), (.024, .026), (.0225, .04)], "chrome", 30, .002).aim((out, e * wide / 2, 0), (0, 0, 1)), turned([(.024, 0), (.024, .03), (.018, .036), (0, .036)], "rubber_black", 18, .002).aim((-.15, e * wide / 2, -deep - .015), (0, 0, 1))]
    for i in range(3 if LEVEL[0] < 3 else 0):
        z = -.18 - .27 * i; p.append(block_((-.15, 0, z), (.085, wide - .03, .026), "chrome", .008))
        if LEVEL[0] < 2: p += [block_((-.15 + x, 0, z + .0145), (.006, wide - .10, .003), "rubber_black", .001) for x in (-.024, -.012, 0, .012, .024)]
    return bag(*p).move(*o)
def balustrade(path, high=.92, every=.95, top="wood_rail"):
    """A garden rail along (s, x, z): flat black posts, glass between them, and a handrail of wood."""
    q = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; near = lambda t: np.stack([np.interp(t, L, q[:, i]) for i in range(3)], -1); n = max(1, round(L[-1] / every)); at = np.linspace(.03, L[-1] - .03, n + 1); up = np.array((0, 0, 1.)); box = lambda w, h, r=.006: rounded2([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 3); line = straight(near(np.linspace(0, L[-1], max(3, int(L[-1] / pick(.04, .08, .3, .9))))), pick(0, .001, .008, .05)); rail_ = line + up * (high - .025)
    p = [along(sweep(rail_, 0, top, section=box(.075, .05, .012), smooth=46), rail_, .60, 2.4), sweep(line + up * (high - .062), 0, "steel_black", section=box(.040, .012, .002), smooth=30)]
    if LEVEL[0] < 3: p += [sweep(line + up * z, 0, "steel_black", section=box(.030, .022, .003), smooth=30) for z in (high - .19, .10)]
    for a, b in zip(at, at[1:]): g = straight(near(np.linspace(a + .035, b - .035, pick(18, 9, 4, 2))), pick(0, .001, .01, .05)); p.append(sweep(g + up * (high - .20 + .11) / 2, 0, "glass_clear", section=box(.008, high - .325, .001), smooth=40))
    for t in at: d = unit(near(t + .02) - near(t - .02)); p.append(block_((0, 0, high / 2 - .03), (.045, .022, high - .06), "steel_black", .003).turn(math.degrees(math.atan2(d[1], d[0])), (0, 0, 1)).move(*near(t)))
    return bag(*p)
def uplight(o, way=(0, 0, 1)):
    """A small spot in the garden bed that shines on a plant."""
    return bag(turned([(.030, 0), (.034, .02), (.034, .075), (.030, .085), (.026, .085), (.025, .070)], "steel_black", 24, .001).aim(o, way), turned([(.0255, .071), (0, .073)], "lamp_wall", 18, 0).aim(o, way)) if LEVEL[0] < 3 else none()
def wall_lamp(o, way, r=.042, h=.17):
    """A black tube on the wall that shines up and down."""
    w = unit(np.asarray(way, float)); c = np.asarray(o, float) + w * (r + .035); p = [turned([(r * .86, .012), (r, .0), (r, h), (r * .86, h - .012)], "steel_black", 32, .0015).aim(c - (0, 0, h / 2), (0, 0, 1)), block_(np.asarray(o, float) + w * .02, (.045, .045, .06) if abs(w[0]) > .5 else (.045, .045, .06), "steel_black", .004)]; p += [turned([(r * .87, 0), (0, .004)], "lamp_wall", 24, 0).aim(c + (0, 0, e * (h / 2 - .011)), (0, 0, e)) for e in (1, -1)]; return bag(*p)

# ---------------------------------------------------------------- furniture
def bistro_chair(o, turn=0.):
    """A black garden chair: a frame of bent steel tube, seat and back woven from flat bands. It looks along s."""
    f = lambda q, r=.011, **k: hose(q, r, "steel_black", n=pick(12, 8, 6, 4), steps=pick(8, 5, 3, 2), **k); p = []
    for e in (1, -1): p += [f([(.25, e * .24, 0), (.225, e * .235, .30), (.20, e * .25, .60), (.10, e * .275, .665), (-.08, e * .262, .668), (-.18, e * .232, .675), (-.246, e * .211, .68)]), f([(-.27, e * .20, 0), (-.215, e * .20, .30), (-.20, e * .205, .43), (-.235, e * .215, .64), (-.285, e * .19, .82), (-.295, e * .13, .88), (-.30, 0, .895)])]
    t = np.linspace(0, 2 * np.pi, pick(40, 24, 12, 8), endpoint=False); ring = np.c_[.225 * np.cos(t), .225 * np.sin(t), np.full(len(t), .435)]; p.append(sweep(ring, .010, "steel_black", True, n=8)); disc = np.c_[.222 * np.cos(t), .222 * np.sin(t)]; p.append(tiled(slab_(disc, .430, .440, "wicker_black", .003), .10)); y = np.linspace(-1, 1, pick(17, 9, 5, 3)); z = np.linspace(.52, .87, pick(9, 5, 3, 2)); Y, Z = np.meshgrid(y, z, indexing="ij"); half = np.interp(Z, (.52, .64, .80, .87), (.20, .212, .195, .135)); back = np.stack([np.interp(Z, (.43, .64, .82, .89), (-.20, -.235, -.285, -.30)) - .018 * (1 - Y ** 2), Y * half, Z], -1); W = np.stack([Y * half, Z], -1) / .10
    p.append(textiles.grid(back, W, "wicker_black")); return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def sunbed(o, turn=0., cloth="sling_black"):
    """A sun bed of bent steel tube with one long piece of cloth. The head end is raised; it looks along s."""
    q = [(-1.0, .62), (-.86, .56), (-.42, .30), (-.20, .27), (.55, .29), (.92, .26), (1.02, .22)]; p = []; f = lambda g, r=.013: hose(g, r, "steel_black", n=pick(14, 10, 6, 4), steps=pick(8, 5, 3, 2))
    for e in (1, -1): p += [f([(s, e * .30, z) for s, z in q]), f([(-.62, e * .30, .42), (-.70, e * .32, .20), (-.66, e * .33, .015), (-.50, e * .33, .015)]), f([(.62, e * .30, .285), (.72, e * .32, .15), (.70, e * .33, .015), (.54, e * .33, .015)])]
    p += [f([(-1.0, -.30, .62), (-1.012, 0, .626), (-1.0, .30, .62)]), f([(1.02, -.30, .22), (1.03, 0, .216), (1.02, .30, .22)]), f([(-.58, -.33, .015), (-.58, .33, .015)], .010), f([(.62, -.33, .015), (.62, .33, .015)], .010)]
    c = curve_part(np.c_[np.array(q)[:, 0], 0 * np.arange(len(q)), np.array(q)[:, 1]], False, pick(10, 5, 3, 2)); y = np.linspace(-1, 1, pick(17, 9, 5, 3)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; X = c[:, None] + np.stack([0 * y, y * .293, .012 - .020 * (1 - y ** 2)], -1)[None]; U = np.stack(np.broadcast_arrays(y[None] * .293, L[:, None]), -1) / .10; p.append(textiles.grid(X, U, cloth)); X2 = X - (0, 0, .004); p.append(textiles.grid(X2, U, cloth, flip=True)); return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def parasol(o, r=1.35, high=2.35, mat="canvas_navy"):
    """A garden umbrella: a pole in a heavy foot, eight ribs, and cloth that hangs a little between them."""
    n, m = pick(12, 7, 3, 1), pick(10, 6, 3, 2); out = []; top, low = high, high - .52
    for k in range(8):
        a0, a1 = 2 * np.pi * k / 8, 2 * np.pi * (k + 1) / 8; u = np.linspace(0, 1, n + 1)[:, None]; v = np.linspace(.035, 1, m + 1)[None]; A = np.stack([math.cos(a0) * (1 - u) + math.cos(a1) * u, math.sin(a0) * (1 - u) + math.sin(a1) * u], -1) * r; sag = .045 * 4 * u * (1 - u) * v ** 1.5; g = np.stack([A[..., 0] * v, A[..., 1] * v, top + (low - top) * v ** 1.12 - sag], -1); W = np.stack(np.broadcast_arrays(u * v * 1.03, v * 1.4), -1); q = textiles.grid(g, W, mat); q = q if q.N[..., 2].mean() > 0 else q.over(); out += [q, q.over().move(0, 0, -.003)]
        e = g[:, -1]; fl = np.stack([e, e * (1.004, 1.004, 1) + np.c_[0 * u, 0 * u, -.13 - .012 * np.sin(u * np.pi * 3)]]); f = textiles.grid(fl, np.stack([np.c_[u, 0 * u], np.c_[u, 0 * u + .13]]), mat); f = f if (f.N * f.P * (1, 1, 0)).sum() > 0 else f.over(); out += [f, f.over()]
        c = np.array((math.cos(a0), math.sin(a0)))
        if LEVEL[0] < 3: rib = lambda t: np.array((*(c * r * t), top + (low - top) * t ** 1.12 - .014)); out += [hose([rib(t) for t in (.03, .35, .7, .985)], .0075, "steel_black", n=6, steps=3), bar_((*(c * .035), low - .02), rib(.52), .006, "steel_black", 6)]
    return bag(*out, bar_((0, 0, .06), (0, 0, top + .02), .021, "steel_black", 16), turned([(.02, 0), (.034, .02), (.026, .05), (0, .075)], "steel_black", 16, .002).aim((0, 0, top), (0, 0, 1)), turned([(.045, low - .06), (.045, low + .01)], "steel_black", 16, .002).aim((0, 0, 0), (0, 0, 1)), turned([(.27, 0), (.27, .045), (.24, .06), (.045, .07), (.036, .28), (.022, .29)], "steel_black", 40, .004).aim((0, 0, 0), (0, 0, 1))).move(*o)
def fence(path, high=1.12, wide=1.15):
    """Panes of glass without a frame, each held by two steel clamps on the ground."""
    q = np.asarray(path, float); out = []
    for a, b in zip(q, q[1:]):
        L = float(np.linalg.norm(b - a)); n = max(1, round(L / wide)); d = (b - a) / L; w = L / n; ang = math.degrees(math.atan2(d[1], d[0]))
        for i in range(n):
            c = a + d * w * (i + .5); out.append(block_((0, 0, .07 + high / 2), (w - .035, .012, high), "glass_clear", .002).turn(ang, (0, 0, 1)).move(*c))
            if LEVEL[0] < 3: out += [block_((e * w * .30, 0, .075), (.052, .052, .15), "chrome", .006).turn(ang, (0, 0, 1)).move(*c) for e in (1, -1)]
    return bag(*out)
def ledges(s0, s1, x, z0, z1, mat="slate", seed=1, high=.030, face=1):
    """A wall of thin split stones that lie on each other, every one a little further out or in. It looks along +x."""
    r = np.random.default_rng(seed); rows = max(2, round((z1 - z0) / (high * pick(1, 1, 2.2, 9)))); h = (z1 - z0) / rows; out = []
    for j in range(rows):
        q = [s0]
        while q[-1] < s1 - .12: q.append(min(s1, q[-1] + r.uniform(.10, .30) * pick(1, 1, 1.8, 4)))
        q[-1] = s1; out += [cut(((a + b) / 2, x + (d := float(r.uniform(.022, .046))) / 2, z0 + h * (j + .5)), (b - a - .002, d, h - .002), mat, .6, .003, seed=seed * 999 + j * 31 + i) for i, (a, b) in enumerate(zip(q, q[1:])) if b - a > .01]
    return bag(*out)
def bistro_table(o, r=.32, h=.70):
    """A small round table with a glass top on three bent legs."""
    t = np.linspace(0, 2 * np.pi, pick(64, 40, 16, 10), endpoint=False); g = np.c_[r * np.cos(t), r * np.sin(t)]; p = [slab_(g * .985, h - .006, h + .002, "glass_clear", .002), sweep(np.c_[g, np.full(len(t), h - .004)], .011, "steel_black", True, n=8)]; p += [hose([(r * .86 * math.cos(a), r * .86 * math.sin(a), 0), (.05 * math.cos(a), .05 * math.sin(a), h * .48), (r * .90 * math.cos(a), r * .90 * math.sin(a), h - .012)], .011, "steel_black", n=pick(12, 8, 6, 4)) for a in (.3, .3 + 2.0944, .3 + 4.1888)]; return bag(*p).move(*o)
def wicker(name="wicker_black", tone="#232427", n=10, wide=.10):
    """Flat bands that go over and under each other."""
    px = 640; X = (np.arange(px) + .5) / px * n; i = X.astype(int); f = X - i; u, v = f[None], f[:, None]; over = ((i[None] + i[:, None]) % 2).astype(bool); a = np.where(over, u, v); c = np.where(over, v, u); body = np.sqrt(np.clip(1 - (2 * c - 1) ** 2 * .9, 0, 1)); high = np.cos((a - .5) * np.pi) * body; hole = ss(np.abs(np.broadcast_to(c, high.shape) * 2 - 1), .93, .99); col = hexa(tone) * (.55 + .6 * high)[..., None] * (1 - .7 * hole[..., None]); return drawn(name, col, wide, wide, .48, height=.0012 * high - .0008 * hole)

# ---------------------------------------------------------------- pictures of the finished pool
def outdoors(size, low, res=(1200, 800), sun=(46, 48)):
    """Daylight on a pale floor below the cut-out ground."""
    cam = scenery.outdoors(size, res); cam.data.lens = 70; bpy.data.objects["_floor"].location.z = low; bpy.data.objects["_sun"].rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1])); return cam
def finish(name, title, style, build, shots, before, low, evening=None):
    """The model with its lighter copies, info.json, and pictures in the ground. The origin lies at the height of the deck, not at the lowest point."""
    photos = not os.environ.get("NOPHOTO"); os.environ["NOPHOTO"] = "1"; release(name, title, style, build, shots, before, category="buildings"); folder = f"{sys.argv[sys.argv.index('--') + 1]}/buildings/{name}"; f = f"{folder}/info.json"; info = json.load(open(f)); info["origin"] = f"the ground around the pool lies at the height 0, the basin goes {-low:.2f} m down"; json.dump(info, open(f, "w"), indent=2, ensure_ascii=False)
    if photos: pictures(folder, shots, low, evening)
def pictures(folder, shots, low, evening=None):
    """shots = (degrees around, degrees up), and for a close look dict(at=(s, x, z), far=metres). evening(size, low) lights the scene for the night and gives back the camera and its lights; day=True takes one picture in daylight. LOOK="around,up,s,x,z,far ..." takes other close pictures instead, for the work on the model."""
    if os.environ.get("LOOK"): shots = [(v[0], v[1], dict(at=v[2:5], far=v[5])) for v in ([float(x) for x in q.split(",")] for q in os.environ["LOOK"].split())]; os.environ["SHOW"] = ",".join(map(str, range(len(shots))))
    q = places([o for o in bpy.data.objects if o.type == "MESH"]); lo, hi = q.min(0), q.max(0); size = float(np.linalg.norm(hi - lo)) * .88; cam = evening(size, low)[0] if evening else outdoors(size, low); which = [int(k) for k in os.environ.get("SHOW", "").split(",") if k] or range(1 if FAST else len(shots))
    for i in which:
        a, e, *more = shots[i]; k = more[0] if more else {}
        if k.get("day") and evening:
            for o in [o for o in bpy.data.objects if o.name.startswith("_")]: bpy.data.objects.remove(o)
            cam = outdoors(size, low)
        if "at" in k: s, x, z = k["at"]; look, far = np.array((x, -s, z)), k["far"]
        else: look, far = seen(q[::5], (a, e), .92, (1200, 800))
        print("VIEW", i, a, e, *np.round(look, 2), round(float(far), 2)); photo(cam, f"{folder}/preview{f'_{i}' if i else ''}.png", (a, e), look, far)
