"""Goods and shelters of a traditional market. Same coordinates as scenery.py: x = right, y = back, z = up; fronts face -Y."""
from interior import *
from fields import rows
PLAIN.update(umbrella_a=("#c23b2e", 0, .75, {}), umbrella_b=("#efe5cc", 0, .75, {}), crate_plastic=("#b5442c", 0, .45, {}), notice=("#e9dcbb", 0, .8, {}))
def paint_burlap():
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; k = 2 * np.pi * 40; c = clouds(n, 1.4, 3); weave = np.abs(np.sin(k * x / 2)) * .5 * (1 + np.sign(np.sin(k * y / 2) * np.sin(k * x / 2))) + np.abs(np.sin(k * y / 2)) * .5 * (1 - np.sign(np.sin(k * y / 2) * np.sin(k * x / 2)))
    h = weave + c * .25; rgb = hexa("#a48a5e") * (.62 + .42 * weave + .16 * c)[..., None]; return rgb, h
def burlap_image(): rgb, h = paint_burlap(); return rgb
FOLIAGE["burlap"] = (burlap_image, "#ffffff", None, .95)
def sack(m, closed=False, w=.58, d=.50, h=.62, seed=0):
    """Burlap sack. An open sack has a rolled rim, a closed one is gathered and tied."""
    nu, nv = (56, 26) if m.level == 0 else (28, 13) if m.level == 1 else (12, 6); top = 1.0 if closed else .86
    def f(u, v):
        a = 2 * np.pi * u; t = np.clip(v, 0, 1); belly = .80 + .22 * np.sin(np.pi * np.clip(t, .02, 1) ** .8) - .07 * np.clip((.06 - t) / .06, 0, 1); folds = .016 * np.sin(a * 7 + seed) * (.3 + t) + .012 * np.sin(a * 13 + 5 * t + seed * 2) + .03 * np.sin(2 * a + seed)
        r = belly + folds; z = h * top * t
        if closed: n = np.clip((t - .72) / .16, 0, 1); n = n * n * (3 - 2 * n); r = r * (1 - n) + n * (.13 + .16 * np.clip((t - .88) / .12, 0, 1) * (1 + .35 * np.sin(a * 9))); z = z + 0 * a
        return np.cos(a) * r * w / 2, np.sin(a) * r * d / 2, z + .012 * np.sin(3 * a + seed) * t
    def skin(g, a, b, flip=False):
        V, UV, F = [], [], []
        for j in range(b + 1):
            for i in range(a + 1): V.append(tuple(float(q) for q in g(i / a, j / b))); UV.append((i / a * 4, V[-1][2] / .42 if not flip else j / b * .2))
        for j in range(b):
            for i in range(a): q = j * (a + 1) + i; e = (q, q + 1, q + a + 2, q + a + 1); F.append(e[::-1] if flip else e)
        m.mesh("burlap", V, F, UV, smooth=True)
    skin(f, nu, nv); base = [f(i / nu, 0) for i in range(nu)]; m.mesh("burlap", [tuple(float(q) for q in p) for p in base[::-1]], [range(nu)], [(p[0] * 2, p[1] * 2) for p in base[::-1]])
    if closed: m.tube("rope", [(math.cos(a) * w * .085, math.sin(a) * d * .085, h * .885) for a in np.linspace(0, 2 * np.pi, 17)], .009, 8, 1, caps=False); m.tube("rope", [(0, -d * .085, h * .885), (.05, -d * .2, h * .80), (.03, -d * .26, h * .70)], .006, 6, 1); return
    def rim(u, v): a = 2 * np.pi * u; x, y, z = f(u, 1); q = v * np.pi * 1.5; o = .024 * (1 - np.cos(q)); s = 1 + (o - .012) / (w / 2 * .8); return x * s, y * s, z + .026 * np.sin(q)
    skin(rim, nu, 6 if m.level < 2 else 2)
    def inside(u, v): x, y, z = f(u, 1); s = .97 - .10 * v; return x * s, y * s, z - .11 * v
    skin(inside, nu, 2, True); c = [inside(i / nu, 1) for i in range(nu)]; m.mesh("rice_grain", [tuple(float(q) for q in p) for p in c] + [(0, 0, h * top - .06)], [(i, (i + 1) % nu, nu) for i in range(nu)], [(p[0] * 3, p[1] * 3) for p in c] + [(0, 0)], smooth=True)
def grain():
    r = np.random.default_rng(5); n = 512; im = np.ones((n, n, 3)) * hexa("#b8ad93")
    for k in range(9000):
        x, y, a = r.uniform(0, n), r.uniform(0, n), r.uniform(0, np.pi); c = hexa("#efe8d6") * r.uniform(.82, 1.06)
        for t in np.linspace(-6, 6, 13): w = 1.8 * math.sqrt(max(0, 1 - (t / 6.5) ** 2)); px, py = int(x + math.cos(a) * t) % n, int(y + math.sin(a) * t) % n; im[py, px] = c; im[(py + 1) % n, px] = c * (.93 if w > 1 else 1)
    return im
FOLIAGE["rice_grain"] = (grain, "#ffffff", None, .8)
def goods_sack(m):
    with m.at(-.36, .05, 0): sack(m, seed=1)
    with m.at(.36, .02, 0, 20): sack(m, True, seed=3, h=.80)
def wooden_crate(m, w=.62, d=.46, h=.30):
    for x in (-1, 1):
        for y in (-1, 1): m.box("planks_old", (x * (w / 2 - .034), y * (d / 2 - .034), h / 2), (.035, .035, h - .006))
    for i in range(6): rbox(m, "planks_warm", (0, -d / 2 + .02 + (d - .04) * (i + .5) / 6, .018), (w - .03, (d - .04) / 6 - .008, .012), .003, along="x", seg=1)
    for k in range(3):
        z = .055 + k * .094
        for s in (-1, 1): rbox(m, "planks_warm", (0, s * (d / 2 - .008), z), (w, .013, .078), .003, along="x", seg=1); rbox(m, "planks_warm", (s * (w / 2 - .008), 0, z), (.013, d - .03, .078), .003, along="y", seg=1); [m.lathe("metal", [(0, 0), (.004, .001), (0, .002)], 8, 2) for _ in ()]
def umbrella_only(m, R=1.35, H=2.25):
    """Striped cloth canopy on a pole, seen from both sides."""
    n = 16; k = (6, 4, 2)[m.level]; f = lambda a, u: (math.cos(a) * R * u, math.sin(a) * R * u, H + .02 - .46 * u * u - (.02 * (1 - math.cos(8 * a)) * u if u > .3 else 0)); drop = .11
    for i in range(n):
        c = "umbrella_a" if (i // 2) % 2 else "umbrella_b"; A = [2 * np.pi * (i + e) / n for e in (0, .5, 1)]
        for a0, a1 in zip(A, A[1:]):
            for j in range(k):
                q = [f(a0, j / k), f(a0, (j + 1) / k), f(a1, (j + 1) / k), f(a1, j / k)]; m.mesh(c, q, [(0, 1, 2, 3)], [(0, 0)] * 4); m.mesh(c, [(p[0], p[1], p[2] - .006) for p in q[::-1]], [(0, 1, 2, 3)], [(0, 0)] * 4)
            e0, e1 = f(a0, 1), f(a1, 1); mid = .025 * (a0 != A[0]); w0, w1 = drop - (.03 if a0 == A[0] else 0), drop - (.03 if a1 == A[2] else 0); g = [e0, (e0[0], e0[1], e0[2] - w0), (e1[0], e1[1], e1[2] - w1), e1]; m.mesh(c, g, [(0, 1, 2, 3)], [(0, 0)] * 4); m.mesh(c, [(p[0] * .996, p[1] * .996, p[2]) for p in g[::-1]], [(0, 1, 2, 3)], [(0, 0)] * 4)
    m.tube("aluminium", [(0, 0, .05), (0, 0, H + .06)], .019, 14); m.lathe("aluminium", [(0, H + .05), (.022, H + .05), (.022, H + .08), (0, H + .11)], 14, 1)
    for i in range(8): a = np.pi / 4 * i; m.tube("aluminium", [(p[0], p[1], p[2] - .015) for p in (f(a, u) for u in (.02, .35, .7, .98))], .006, 6, 1); m.tube("aluminium", [(0, 0, H - .55), tuple(np.array(f(a, .55)) - (0, 0, .02))], .005, 6, 1)
    m.lathe("concrete", [(0, 0), (.235, 0), (.235, .05), (.22, .07), (.05, .09), (0, .09)], 28)
def closed_kiosk(m, W=4.9, D=2.9, H=2.4):
    """Corrugated metal kiosk with its roller shutter down and a paper notice."""
    m.box("concrete", (0, 0, .05), (W + .1, D + .1, .10)); y = -D / 2
    for s in (-1, 1): m.quad("roof_metal", *[(s * W / 2, s * e * D / 2, z) for e, z in ((-1, .1), (1, .1), (1, H), (-1, H))])
    m.quad("roof_metal", (W / 2, D / 2, .1), (-W / 2, D / 2, .1), (-W / 2, D / 2, H), (W / 2, D / 2, H)); a = W / 2 - .28
    for s in (-1, 1): m.box("planks_old", (s * (W / 2 - .13), y, H / 2 + .05), (.28, .08, H - .1)); m.box("metal_dark", (s * a, y - .05, 1.08), (.05, .05, 1.96))
    m.box("planks_old", (0, y, H - .16), (W, .08, .32), along="x"); m.box("metal", (0, y - .06, 2.06), (2 * a, .22, .20), 0); prof = [(0, .10)]; n = 24
    for i in range(n): z0 = .14 + 1.84 * i / n; q = 1.84 / n; prof += [(0, z0), (.020, z0 + q * .25), (.024, z0 + q * .5), (.018, z0 + q * .75)] if m.level < 2 else []
    prof += [(0, 1.98)]; V = [(x, y - .012 - p, z) for p, z in prof for x in (-a, a)]; m.mesh("shutter", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], [(p[0] / 1.2, p[2] / 1.2) for p in V]); rbox(m, "metal_dark", (0, y - .035, .12), (2 * a, .06, .05), .008)
    for s in (-.5, .5): m.box("metal_dark", (s, y - .075, .16), (.14, .03, .03), 1)
    rbox(m, "gold_dome", (.5, y - .09, .115), (.05, .025, .055), .008, 1); m.tube("chrome_leg", [(.5 + .015 * math.cos(t), y - .09, .14 + .028 * math.sin(t)) for t in np.linspace(0, np.pi, 9)], .004, 6, 1)
    with m.at(.35, y - .045, 1.32, 0, 0, -3): m.box("notice", (0, 0, 0), (.62, .006, .40)); m.text("sign_text_dark", "TUTUP", .17, -.004, -.065, 0, .002, 2)
    V = 14 if m.level < 2 else 1; m.box("planks_old", (0, y - .3, H - .02), (W + .3, .06, .08), 1, along="x"); top = lambda x, q, dz: (x, q, H + .30 - .25 * (D / 2 + .15 - q) / (D + .6) + dz); x0 = W / 2 + .18
    m.quad("roof_rusty", top(-x0, -D / 2 - .45, .04), top(x0, -D / 2 - .45, .04), top(x0, D / 2 + .15, .04), top(-x0, D / 2 + .15, .04)); m.quad("roof_rusty", top(x0, -D / 2 - .45, 0), top(-x0, -D / 2 - .45, 0), top(-x0, D / 2 + .15, 0), top(x0, D / 2 + .15, 0)); m.quad("roof_rusty", top(-x0, -D / 2 - .45, 0), top(x0, -D / 2 - .45, 0), top(x0, -D / 2 - .45, .04), top(-x0, -D / 2 - .45, .04))
    for s in (-1, 1): m.beam("planks_old", (s * (W / 2 - .04), -D / 2 - .4, H + .02), (s * (W / 2 - .04), D / 2 + .1, H + .25), .06, .08); q = [(s * W / 2, -D / 2, H), (s * W / 2, D / 2, H), (s * W / 2, D / 2, H + .28), (s * W / 2, -D / 2, H + .10)]; m.quad("roof_metal", *(q if s > 0 else q[::-1]))
    m.quad("roof_metal", (W / 2, D / 2, H), (-W / 2, D / 2, H), (-W / 2, D / 2, H + .28), (W / 2, D / 2, H + .28))
PLAIN["sign_text_dark"] = ("#22283a", 0, .7, {})
def paddy_hut(m, W=2.2, D=1.8):
    """Raised resting platform with a thatched gable roof."""
    for x in (-1, 1):
        for y in (-1, 1): p = (x * (W / 2 - .12), y * (D / 2 - .10)); m.tube("bamboo", [(*p, 0), (p[0], p[1], 1.0), (p[0], p[1], 2.12)], [.048, .045, .040], 14); [m.tube("bamboo", [(*p, z), (*p, z + .02)], .051, 14, 1) for z in (.3, .95, 1.4, 1.8)]
    for y in (-1, 1): m.tube("bamboo", [(-W / 2 - .05, y * (D / 2 - .1), .52), (W / 2 + .05, y * (D / 2 - .1), .52)], .036, 10); m.tube("bamboo", [(-W / 2 - .25, y * (D / 2 - .1), 2.1), (W / 2 + .25, y * (D / 2 - .1), 2.1)], .034, 10)
    for i in range(16): r = m.rng.normal(0, .004); m.tube("bamboo", [(-W / 2 + .07 + (W - .14) * i / 15, -D / 2, .59 + r), (-W / 2 + .07 + (W - .14) * i / 15, D / 2, .59 - r)], .034, 8 if m.level < 2 else 4)
    m.tube("bamboo", [(-W / 2, D / 2 - .1, 1.0), (W / 2, D / 2 - .1, 1.0)], .026, 8, 1)
    for x in (-1, 1): m.tube("bamboo", [(x * (W / 2 - .12), -D / 2 + .1, 1.0), (x * (W / 2 - .12), D / 2 - .1, 1.0)], .026, 8, 1); m.tube("bamboo", [(x * (W / 2 - .12), 0, 2.1), (x * (W / 2 - .12), 0, 2.78)], .03, 8, 1); [m.tube("bamboo", [(x * (W / 2 - .12), 0, 2.80), (x * (W / 2 - .12), y * (D / 2 + .4), 1.93)], .024, 8, 1) for y in (-1, 1)]
    a, e, L = W / 2 + .4, D / 2 + .5, 5 if m.level < 2 else 1
    for s in (-1, 1):
        for k in range(L):
            u0, u1 = k / L, min(1.0, (k + 1.35) / L); P = lambda x, u, dz: (x, s * e * u, 2.92 - 1.02 * u + dz); lift = .05 + .012 * k; q = [P(-s * a, u1, lift + .03), P(s * a, u1, lift + .03), P(s * a, u0, lift), P(-s * a, u0, lift)]
            q = q if s < 0 else q; V = q if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[1])).z > 0 else q[::-1]; UV = [(p[0] / 1.6, p[1] * s / 1.2) for p in V]; m.mesh("thatch", V, [(0, 1, 2, 3)], UV); W2 = [(p[0], p[1], p[2] - .06) for p in V[::-1]]; m.mesh("thatch", W2, [(0, 1, 2, 3)], UV[::-1])
            f = [P(-a, u1, lift - .03), P(a, u1, lift - .03), P(a, u1, lift + .03), P(-a, u1, lift + .03)]; m.mesh("thatch", f if s < 0 else [f[1], f[0], f[3], f[2]], [(0, 1, 2, 3)], [(-1, 0), (1, 0), (1, .05), (-1, .05)])
            for x in (-a, a): g = [P(x, u0, lift - .06), P(x, u1, lift - .03), P(x, u1, lift + .03), P(x, u0, lift)]; m.mesh("thatch", g if x * s > 0 else g[::-1], [(0, 1, 2, 3)], [(0, 0), (.5, 0), (.5, .05), (0, .05)])
    m.tube("thatch", [(-a - .02, 0, 2.99), (a + .02, 0, 2.99)], .075, 10)
