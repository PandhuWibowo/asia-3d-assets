"""Iced tea in a pressed warung glass: six cubes of ice with a cloudy heart, cracks, and trains of bubbles float in clear tea, dew runs down the cold wall, and a red straw stands in between.
Light really bends here. Seen from the side the wall of a full glass cannot be told from the tea, so both are one body as far as the tea reaches; the foot and the empty rim are plain glass. The ice displaces the tea, and that is why it looks lighter."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from water import *
from ground import ss, mix, hexa, skin, F32
R0, R1, H, TOP, WALL = .0290, .0360, .1250, .0980, .0022
W = .2400  # metres that the picture of the wall covers
out_r = lambda z: R0 + (R1 - R0) * np.asarray(z, float) / H
RIBS = (.0180, .0240, .0300)
def outside(z):
    """Radius of the outer wall: three pressed rings above the foot."""
    r = out_r(z)
    for q in RIBS: r = r + .00072 * np.exp(-((z - q) / .00125) ** 2)
    return r
STRAW = np.array((.0080, -.0120, .0136)), np.array((-.0080, .0220, .1720)), .00285, .00025
#       half sizes, place (s, x, z), turned by (about z, tilted, rolled): found with a small search, so that nothing touches
ICE = [((.0112, .0108, .0100), (-.00018, -.01545, .09177), (.362, -.085, -.202)), ((.0108, .0112, .0104), (.01496, .00901, .08854), (3.682, .330, -.040)), ((.0114, .0106, .0098), (-.01395, .00851, .09090), (1.468, -.120, .551)),
       ((.0106, .0104, .0104), (.01445, -.00838, .06917), (5.637, -.572, -.264)), ((.0108, .0100, .0102), (-.00436, .01518, .06317), (.122, .187, .204)), ((.0102, .0106, .0098), (-.01103, -.01088, .06277), (4.253, .116, -.077))]
def turned_by(a, b, c): ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c); return np.array(((ca, -sa, 0), (sa, ca, 0), (0, 0, 1.))) @ np.array(((1, 0, 0), (0, cb, -sb), (0, sb, cb))) @ np.array(((cc, 0, sc), (0, 1, 0), (-sc, 0, cc)))
class Cube:
    """A cube of ice that has begun to melt: rounded edges, sides that are a little hollow and wavy."""
    def __init__(q, i): q.h, q.c, turn = (np.array(v) for v in ICE[i]); q.m = turned_by(*turn); q.r = .0034 if i < 3 else .0030; g = np.random.default_rng(40 + i); q.k, q.p = g.normal(0, 1, (4, 3)) * 230, g.uniform(0, 6.283, 4); q.i = i; k = float(np.linalg.norm(q.h)) + .001; q.lo, q.hi = q.c - k, q.c + k
    def own(q, s, x, z): d = (s - q.c[0], x - q.c[1], z - q.c[2]); return [d[0] * q.m[0, k] + d[1] * q.m[1, k] + d[2] * q.m[2, k] for k in range(3)]
    def __call__(q, s, x, z):
        a = q.own(s, x, z); b = [np.abs(v) - h + q.r for v, h in zip(a, q.h)]; d = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in b)) + np.minimum(np.maximum(np.maximum(b[0], b[1]), b[2]), 0) - q.r; wave = sum(np.sin(a[0] * k[0] + a[1] * k[1] + a[2] * k[2] + p) for k, p in zip(q.k, q.p)); n = [v / h for v, h in zip(a, q.h)]; r2 = n[0] ** 2 + n[1] ** 2 + n[2] ** 2
        return d + .00011 * wave + .00055 * np.exp(-(np.maximum(r2 - 1, 0) / .55))
    def field(q, grow=0.): return Field(lambda s, x, z: q(s, x, z) - grow, q.lo, q.hi)
    def inside(q, P): """From the cube's own directions to the glass."""; return np.asarray(P) @ q.m.T + q.c
CUBES = [Cube(i) for i in range(6)]
def straw_gap(s, x, z):
    a, b, r, _ = STRAW; d = b - a; t = np.clip((z - a[2]) / d[2], 0, 1); k = d / np.linalg.norm(d); p = (s - a[0] - d[0] * t, x - a[1] - d[1] * t); return np.sqrt(np.maximum(p[0] ** 2 + p[1] ** 2 - (p[0] * k[0] + p[1] * k[1]) ** 2, 0)) - r
def level(s, x):
    """Height of the tea: it climbs a millimetre up everything that it wets."""
    z = np.full(np.broadcast(s, x).shape, TOP); near = np.exp(-np.maximum(straw_gap(s, x, z), 0) / .0013)
    for q in CUBES[:3]: near = np.maximum(near, np.exp(-np.maximum(q(s, x, z), 0) / .0014))
    return TOP + .0012 * near + .0013 * np.exp(-np.maximum(RIM_IN - np.hypot(s, x), 0) / .0012) + .00006 * np.sin(s * 260 + x * 90 + 1) * (1 - near)
RIM_IN = float(out_r(TOP)) - WALL + .00012
# ---------------------------------------------------------------- what it is made of
def dew(v):
    """Relief of the cold wall: a haze of tiny drops, larger ones that have swallowed their neighbours, and tracks where one ran down."""
    z = v.Y + v.plan.long / 2; u = v.X; g = np.random.default_rng(12); h = .000010 * v.noise(.030, 1, 2); clean, run = np.zeros_like(h), np.zeros_like(h); where = ss(z, .0060, .0150) * ss(z, TOP - .0005, TOP - .0040)
    for k in range(17):
        u0 = -W * .46 + W * .92 * (k + g.uniform(.1, .9)) / 17; hi = g.uniform(.052, .093); lo = max(.009, hi - g.uniform(.016, .060)); w = g.uniform(.0009, .0016); path = u0 + .0011 * np.sin(z * g.uniform(70, 120) + k) + .0005 * np.sin(z * 330 + 2 * k); d = np.abs(u - path); on = ss(d, w * 1.25, w * .9) * ss(z, lo - .0005, lo + .001) * ss(z, hi + .002, hi - .004); clean = np.maximum(clean, on)
        a, b = w * 1.15, w * 1.75; q = 1 - ((u - path) / a) ** 2 - ((z - lo) / np.where(z > lo, b * 1.5, b)) ** 2; run = np.maximum(run, np.where(q > 0, np.sqrt(np.maximum(q, 0) * .5 + .5 * np.maximum(q, 0) ** 2) * a * .52, 0)); run = np.maximum(run, on * .00005 * np.sqrt(np.maximum(1 - (d / (w * 1.25)) ** 2, 0)))
    big = .5 + .5 * v.noise(.022, 2, 3)
    for i, (size, part, tall) in enumerate(((.0066, .20, .34), (.0040, .42, .38), (.0025, .66, .42), (.0016, .80, .44), (.0010, .88, .44), (.00065, .90, .42))):
        if size * v.px < 5: continue
        x, y, _, (a, b, c) = v.cells(size, 5 + i, 3, .80); r = size * (.20 + .24 * a); lean = 1 + .22 * v.noise(size * 1.6, 60 + i, 2); q = 1 - (x * x + (y * np.where(y > 0, .84, 1.06)) ** 2) / (r * r) * lean; h = np.maximum(h, np.where((q > 0) & (b < part * where * (.45 + .75 * big) * (1 - .93 * clean)), np.sqrt(np.maximum(q, 0) * .55 + .45 * np.maximum(q, 0) ** 2) * r * tall, 0))
    return np.maximum(h, run * where)
def red_plastic():
    """The straw was drawn from a nozzle: fine lines along it, a few scuffs."""
    a, b, r, _ = STRAW; long = float(np.linalg.norm(b - a)); p = Plan(2 * math.pi * r, long); p.tile = True
    def f(v): n = v.noise; line = n(.00045, 1, 2, .6, 90.); spot = n(.012, 2, 3); scuff = ss(np.abs(n(.0030, 3, 2, .6, 5.)), .05, .005) * ss(n(.02, 4, 2), .5, 1.3); q = np.s_[1:-1, 1:-1]; c = mix(hexa("#b3131c"), hexa("#cf1f27"), np.clip(.5 + .16 * line + .18 * spot, 0, 1)); c = mix(c, hexa("#de6a68"), scuff * .35); return np.clip(c, 0, 1)[q], lit(.0000035 * line - .000004 * scuff, v.px), np.dstack([1 + 0 * line, np.clip(.24 + .05 * spot + .25 * scuff, .05, 1), 0 * line])[q]
    c, n, o = p.paint(SHARP * 1024 / long / 2 if HERO else 9000, f); skin("plastic_red", c.astype(F32), n.astype(F32), o.astype(F32))
HERO = os.environ.get("HERO")
def paint():
    p = Plan(W, W / 2); bump = p.paint(SHARP * 1024 / W, lambda v: (lit(dew(v) * ss(np.abs(v.X), W * .497, W * .480), v.px).astype(np.float32),), 128)[0]
    clear("tea", 1.42, (.9905, .9620, .9120), .0044, bump, .05, (.84, .53, .23)); clear("glass", 1.5, (.80, .93, .90), .20, thick=.004, color=(.97, .99, .985)); clear("ice", 1.31, (.90, .97, 1.), .30, thick=.015, color=(.97, .99, 1.)); red_plastic()
# ---------------------------------------------------------------- shapes
def around(r, z, mat, uv=False, n=None):
    """A skin turned around the axis, r and z from the top to the bottom of its outside; the seam stands at the back."""
    r, z = np.asarray(r, float), np.asarray(z, float); m = n or pick(256, 128, 64, 32); th = np.linspace(0, 2 * np.pi, m + 1); C, S = -np.cos(th), -np.sin(th); C[-1], S[-1] = C[0], S[0]; g = np.stack([r[:, None] * C, r[:, None] * S, np.broadcast_to(z[:, None], (len(r), m + 1))], -1); dr, dz = np.gradient(r), np.gradient(z); L = np.maximum(np.hypot(dr, dz), 1e-12); N = np.stack([(-dz / L)[:, None] * C, (-dz / L)[:, None] * S, np.broadcast_to((dr / L)[:, None], (len(r), m + 1))], -1); p = Piece(quads(g)[0], mat, N=quads(N)[0])
    if uv: U = np.stack(np.broadcast_arrays(th[None] / (2 * np.pi) * .94 + .03, z[:, None] / (W / 2)), -1); p.U = quads(g, U)[1]; return p
    return still(p, .02)
def tea():
    """One closed body: the wall as far as the tea stands behind it, the floor of the glass, and the free surface with the hollows in which the ice lies."""
    z = np.r_[np.linspace(TOP, .034, pick(14, 8, 4, 2)), np.linspace(.034, .0145, pick(76, 30, 12, 3))[1:]]; wall = around(outside(z), z, "tea", True); a = np.linspace(0, np.pi / 2, pick(14, 8, 4, 2)); r = float(outside(.0145)); q = .0039; foot = around(np.r_[r - q + q * np.cos(a), np.linspace(r - q, 0, 6)[1:]], np.r_[.0145 - q * np.sin(a), np.full(5, .0145 - q)], "tea")
    f = lambda s, x, z: np.minimum((z - level(s, x)) * .9, 9); L = RIM_IN * 1.05 + .001; low = .036; k = .00072 * GRID[LEVEL[0]]
    def body(s, x, z):
        d = np.maximum(f(s, x, z), low - z)
        for c in CUBES: d = np.maximum(d, -(c(s, x, z) + .00016))
        return np.maximum(d, np.maximum(np.abs(s), np.abs(x)) - L)
    p = solid(Field(body, (-L, -L, low), (L, L, TOP + .006)), .00072, "tea", pick(150000, 60000, 20000, 6000)); P = p.P[p.P[..., 2].max(1) > low + 3 * k]; P = round_off(P, RIM_IN); on = np.abs(np.hypot(P[..., 0], P[..., 1]) - RIM_IN) < 1e-7; edge = float(level(np.array(RIM_IN), np.array(0.))); P[..., 2] = np.where(on, edge, P[..., 2]); loop = P[on]; loop = loop[ids(loop)[0]]; loop = loop[np.argsort(np.arctan2(loop[:, 1], loop[:, 0]))]
    n = pick(256, 128, 64, 32); t = np.linspace(0, 2 * np.pi, n, endpoint=False); ring_ = np.stack([-np.cos(t), -np.sin(t), 0 * t], 1); r1 = float(outside(TOP)); first = ring_ * (RIM_IN + .00012) + (0, 0, edge); first = first[np.argsort(np.arctan2(first[:, 1], first[:, 0]))]; seam = Piece(zipped(loop, first), "tea"); seam.N[:] = (0, 0, 1); lid = around([RIM_IN + .00012, RIM_IN + .0004, r1], [edge, TOP, TOP], "tea", n=n); lid = lid.over() if lid.N[..., 2].mean() < 0 else lid
    return bag(still(exact(Piece(P, "tea"), Field(body, (-L, -L, low), (L, L, TOP + .006)), k), .02), still(seam, .02), lid, wall, foot)
def glass():
    """The empty rim above the tea, with a round lip, and the thick foot below it, hollow underneath with rays pressed into it."""
    z = np.linspace(H - .0011, TOP - .0003, pick(9, 5, 3, 2)); a = np.linspace(np.pi, 0, pick(17, 9, 5, 3)); thin = .00095; c = float(out_r(H - .0011)) - thin; lip = np.stack([c + thin * np.cos(a), H - .0011 + thin * np.sin(a)], 1); inner = np.stack([out_r(z[::-1]) - np.interp(z[::-1], (TOP, H - .0011), (WALL, 2 * thin)), z[::-1]], 1); outer = np.stack([out_r(z), z], 1); G = np.r_[inner[:-1], lip, outer[1:], inner[:1]]; rim_ = around(G[:, 0], G[:, 1], "glass")
    r = float(outside(.0145)); q = .0039 - .00016; b = np.linspace(np.pi / 2, 0, pick(14, 8, 4, 2)); cup = np.stack([np.r_[np.linspace(0, r - .0039, 6)[:-1], r - .0039 + q * np.cos(b)], np.r_[np.full(5, .0145 - q), .0145 - q * np.sin(b)]], 1); side = np.linspace(.0145, .0036, pick(12, 6, 3, 2)); e = np.linspace(0, np.pi / 2, pick(9, 5, 3, 2)); r0 = float(out_r(.0036)); under = np.stack([np.r_[outside(side)[1:], r0 - .0036 + .0036 * np.cos(e)[1:], np.linspace(r0 - .0046, 0, pick(26, 12, 5, 2))], np.r_[side[1:], .0036 - .0036 * np.sin(e)[1:], .0016 * ss(np.linspace(r0 - .0046, 0, pick(26, 12, 5, 2)), r0 - .0046, r0 - .0110)]], 1)
    m = pick(256, 128, 64, 32); th = np.linspace(0, 2 * np.pi, m + 1); K = np.r_[cup, under]; C, S = -np.cos(th), -np.sin(th); C[-1], S[-1] = C[0], S[0]; g = np.stack([K[:, :1] * C, K[:, :1] * S, np.broadcast_to(K[:, 1:], (len(K), m + 1))], -1).copy(); star = np.r_[np.zeros(len(cup)), ss(under[:, 0], .0245, .0190) * ss(under[:, 0], .0010, .0060) * (under[:, 1] < .0017) * (np.arange(len(under)) > len(side) + len(e) - 2)][:, None]; g[..., 2] += star * .0011 * np.abs(((th * 16 / (2 * np.pi)) % 1) * 2 - 1); g[:, -1] = g[:, 0]; foot = sheet(g, "glass"); foot = foot if (foot.N[len(foot.N) // 2:][..., 2].mean() < 0) else foot.over()
    return bag(rim_, still(foot, .02))
def ice():
    out = []; g = np.random.default_rng(21)
    for q in CUBES:
        body = exact(solid(q.field(), .00066, "ice", pick(26000, 9000, 2600, 700)), q.field(), .00066 * GRID[LEVEL[0]]); out.append(still(body, .02))
        n = pick(210, 60, 14, 0)
        if not n: continue
        d = unit(g.normal(size=(n, 3))) * np.minimum(np.abs(g.normal(0, .42, (n, 1))), .80); r = .00007 + .00030 * g.random(n) ** 3.2; P = d * q.h * (1, 1, .9); out.append(balls(q.inside(P), r, "ice", inside=True, wobble=0., seed=q.i, fine=.00045, most=3))  # the cloudy heart: air that the frost drove inwards
        for _ in range(pick(26, 8, 2, 0)):  # needles of air that point away from the heart
            v = unit(g.normal(size=3)); a, b = (v * q.h * t for t in sorted(g.uniform(.25, .80, 2))); L = float(np.linalg.norm(b - a))
            if L > .0012: m = pick(6, 5, 4, 3); t = np.linspace(0, 1, m); k = np.linspace(0, 2 * np.pi, 7); u = unit(np.cross(v, (.3, .5, .8))); w = np.cross(v, u); rr = np.maximum(g.uniform(.00005, .00011) * np.sqrt(np.maximum(1 - (2 * t - 1) ** 4, 0)), 1e-6); G = q.inside((a + (b - a) * t[:, None])[:, None] + rr[:, None, None] * (np.cos(k)[None, :, None] * u + np.sin(k)[None, :, None] * w)); G[:, -1] = G[:, 0]; s_ = sheet(G, "ice"); mid = G.mean(1).repeat(1, 0); far = (s_.P.mean(1) - q.inside((a + b) / 2)); s_ = s_ if (s_.N.mean(1) * far).sum() < 0 else s_.over(); out.append(still(s_, .02))
        for _ in range(pick(2, 1, 0, 0)):  # a crack: a thin gap that mirrors
            v, c = unit(g.normal(size=3)), g.uniform(-.28, .28, 3) * q.h; u = unit(np.cross(v, (.4, .1, .8))); w = np.cross(v, u); big = g.uniform(.0042, .0072); n1, n2 = murmur(int(g.integers(1, 9999)), 5, .22), g.uniform(0, 6.283, 2); t, k = np.linspace(0, 1, pick(13, 6)), np.linspace(0, 2 * np.pi, pick(41, 17)); T, K = np.meshgrid(t, k, indexing="ij"); rad = T * big * (1 + n1(K)); a, b = rad * np.cos(K), rad * np.sin(K); bend = .00045 * np.sin(a * 420 + n2[0]) + .0005 * np.sin(b * 360 + n2[1]) + 26 * a * b
            for side in (1, -1): gap = side * .000022 * np.sqrt(np.maximum(1 - T ** 2, 0)); X = q.inside(c + a[..., None] * u + b[..., None] * w + (bend + gap)[..., None] * v); X[:, -1] = X[:, 0]; s_ = sheet(X, "ice"); s_ = s_ if (s_.N.mean((0, 1)) @ (q.m @ v)) * side < 0 else s_.over(); out.append(still(s_, .02))
    return bag(*out)
def bubbles():
    """Small bubbles at the surface, along the wall and between the cubes."""
    g = np.random.default_rng(31); C, r = [], []; n = pick(120, 40, 8, 0)
    for k in range(n * 6):
        if len(C) == n: break
        q = .00022 + .00062 * g.random() ** 2.4; a = g.uniform(0, 6.283); d = (RIM_IN - .0006 - q * 1.2) if k % 5 < 3 else g.uniform(.004, RIM_IN - .002); s, x = d * math.cos(a), d * math.sin(a); z = float(level(np.array(s), np.array(x))) - q * 1.15 - .00004
        if min(float(c(s, x, z)) for c in CUBES[:3]) > q * 1.3 and float(straw_gap(s, x, z)) > q * 1.2 and all(math.dist((s, x, z), c) > (q + e) * 1.05 for c, e in zip(C, r)): C.append((s, x, z)); r.append(q)
    for _ in range(pick(60, 16, 0, 0)):  # and some that hold on to the ice below
        c = CUBES[int(g.integers(0, 6))]; v = unit(g.normal(size=3)); t = np.linspace(.6, 1.9, 60)[:, None] * v * c.h; P = c.inside(t); d = c(P[:, 0], P[:, 1], P[:, 2]); q = .00018 + .00030 * g.random() ** 2; i = int(np.argmax(d > q * 1.1)); p = P[i]
        if d[i] > q and p[2] < TOP - .003 and np.hypot(p[0], p[1]) + q < out_r(p[2]) - WALL - .0005 and min(float(o(*p)) for o in CUBES) > q * 1.05 and float(straw_gap(*p)) > q * 1.2 and all(math.dist(p, b) > (q + e) * 1.05 for b, e in zip(C, r)): C.append(tuple(p)); r.append(q)
    return balls(C, r, "tea", inside=True, wobble=.4, seed=4, fine=.0005, most=3)
def straw():
    a, b, r, thick = STRAW; d = unit(b - a); u = unit(np.cross(d, (0, 1., 0))); w = np.cross(d, u); L = float(np.linalg.norm(b - a)); m = pick(48, 24, 12, 8); k = np.linspace(0, 2 * np.pi, m + 1); C, S = np.cos(k), np.sin(k); C[-1], S[-1] = C[0], S[0]; e = .00008; line = [(r - e, L), (r, L - e), *((r, t) for t in np.linspace(L - .001, .001, pick(24, 8, 3, 2))), (r, e), (r - e, 0), (r - thick + e, 0), (r - thick, e), *((r - thick, t) for t in np.linspace(.001, L - .001, pick(24, 8, 3, 2))), (r - thick, L - e), (r - thick + e, L), (r - e, L)]
    g = np.stack([a + d * t + q * (C[:, None] * u + S[:, None] * w) for q, t in line]); p = sheet(g, "plastic_red", np.stack([np.broadcast_to(k / (2 * np.pi), (len(line), m + 1)), np.broadcast_to(np.array([t for _, t in line])[:, None] / L, (len(line), m + 1))], -1)); c = p.P.mean(1); far = c - a - d * ((c - a) @ d)[:, None]; first = len(p.P) // 4; return p if (p.N.mean(1)[:first] * far[:first]).sum() > 0 else p.over()
def build(): return bag(tea(), glass(), ice(), bubbles(), straw())
# ---------------------------------------------------------------- the table in the shade of a warung
def table(large, res=(1200, 800)):
    """A worn wooden table with daylight from behind, so that the tea glows; what lies behind is out of focus."""
    import exporter
    c = exporter.studio(large, res, 160); sc = bpy.context.scene; q = sc.cycles; q.max_bounces, q.transmission_bounces, q.glossy_bounces, q.diffuse_bounces, q.transparent_max_bounces, q.sample_clamp_indirect = 32, 28, 10, 4, 12, 12; sc.view_settings.exposure = .15
    for o in [o for o in sc.objects if o.name.startswith(("_l", "_floor"))]: bpy.data.objects.remove(o)
    N = sc.world.node_tree; N.nodes.clear(); link = N.links.new; out, bg, co, blot, ramp, sep, up, m = (N.nodes.new("ShaderNode" + k) for k in ("OutputWorld", "Background", "TexCoord", "TexNoise", "ValToRGB", "SeparateXYZ", "MapRange", "Mix")); blot.inputs["Scale"].default_value, blot.inputs["Detail"].default_value, blot.inputs["Roughness"].default_value = 3.1, 1.2, .4; link(co.outputs["Generated"], blot.inputs["Vector"]); link(blot.outputs[0], ramp.inputs[0]); E = ramp.color_ramp.elements
    for i, (t, h) in enumerate(((.36, "#2c3a24"), (.48, "#667a4c"), (.57, "#a9b588"), (.66, "#f3f1dc"))): e = E[i] if i < 2 else E.new(t); e.position = t; e.color = (*to_linear(h), 1)
    link(co.outputs["Generated"], sep.inputs[0]); link(sep.outputs[2], up.inputs[0]); up.inputs[1].default_value, up.inputs[2].default_value = .10, .55; m.data_type = "RGBA"; link(up.outputs[0], m.inputs[0]); link(ramp.outputs[0], m.inputs[6]); m.inputs[7].default_value = (.80, .88, .95, 1); link(m.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .80; link(bg.outputs[0], out.inputs[0])
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = "_table"; o.scale = (large * 7, large * 4.4, .03); o.location = (0, large * .55, -.015); w = bpy.data.materials.new("_wood"); w.use_nodes = True; N = w.node_tree; link = N.links.new; b = N.nodes["Principled BSDF"]; co, mp, grain, fine, ramp, sep, wave, gap, dark, bump = (N.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "TexNoise", "ValToRGB", "SeparateXYZ", "Math", "MapRange", "Mix", "Bump")); sharp, pores, mp2, worn = (N.nodes.new("ShaderNode" + k) for k in ("TexNoise", "MapRange", "Mapping", "Mix")); link(co.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (large * 7 * 3.2, large * 4.4 * 46, 1); link(mp.outputs[0], grain.inputs["Vector"]); link(mp.outputs[0], fine.inputs["Vector"])
    link(co.outputs["Object"], mp2.inputs[0]); mp2.inputs["Scale"].default_value = (large * 7 * 26, large * 4.4 * 900, 1); link(mp2.outputs[0], sharp.inputs["Vector"]); sharp.inputs["Scale"].default_value, sharp.inputs["Detail"].default_value = 1.0, 5; link(sharp.outputs[0], pores.inputs[0]); pores.inputs[1].default_value, pores.inputs[2].default_value, pores.inputs[3].default_value, pores.inputs[4].default_value = .34, .52, .46, 1.; grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value, grain.inputs["Roughness"].default_value, grain.inputs["Distortion"].default_value = 1.0, 12, .62, 1.0; fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 7, 6; link(grain.outputs[0], ramp.inputs[0]); E = ramp.color_ramp.elements
    for i, (t, h) in enumerate(((.30, "#3d2413"), (.47, "#6d4524"), (.58, "#8d5f35"), (.74, "#a87c4c"))): e = E[i] if i < 2 else E.new(t); e.position = t; e.color = (*to_linear(h), 1)
    link(co.outputs["Object"], sep.inputs[0]); wave.operation = "PINGPONG"; link(sep.outputs[1], wave.inputs[0]); wave.inputs[1].default_value = .0955; gap.inputs[1].default_value, gap.inputs[2].default_value = .0012, .0030; link(wave.outputs[0], gap.inputs[0]); dark.data_type = "RGBA"; dark.inputs[6].default_value = (.012, .007, .004, 1); link(gap.outputs[0], dark.inputs[0]); worn.data_type = "RGBA"; worn.blend_type = "MULTIPLY"; worn.inputs[0].default_value = 1; link(ramp.outputs[0], worn.inputs[6]); link(pores.outputs[0], worn.inputs[7]); link(worn.outputs[2], dark.inputs[7]); link(dark.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .42; bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .45, .0006; link(pores.outputs[0], bump.inputs["Height"]); link(bump.outputs[0], b.inputs["Normal"]); o.data.materials.append(w)
    for (a, u), d, wide, high, watts, tint in (((154, 40), 3.4, 2.2, 1.6, 150, (1, .93, .82)), ((-122, 24), 3.0, .5, 1.9, 46, (.95, .98, 1)), ((-38, 46), 3.6, 1.8, 1.8, 46, (.92, .96, 1)), ((62, 20), 3.2, .35, 1.9, 16, (1, .97, .92))): L = bpy.data.lights.new("_lamp", "AREA"); L.color = tint; L.shape = "RECTANGLE"; L.size, L.size_y, L.energy = wide * large, high * large, watts * large * large; o = bpy.data.objects.new("_lamp", L); sc.collection.objects.link(o); a, u = math.radians(a), math.radians(u); v = Vector((math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u))); o.location = v * d * large + Vector((0, 0, .06)); o.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    c.data.lens = 70; c.data.clip_start, c.data.clip_end = large * .02, large * 60; return c
VIEWS, STAGE = ((25, 12, 0, 0, .080, .60), (0, 40)), table
CLOSE = (25, 24, .002, 0, .098, .235)
if __name__ == "__main__": release("iced_tea_glass", "products", "Glass of iced tea", paint, build, VIEWS, stage=STAGE)
