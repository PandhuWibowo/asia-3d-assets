"""The grounds of AEON Mall BSD City: parking lot, Sakura Park, gates, covered walk, loading yard, ring road, trees, and hedges.
Roads, paths, and roofs follow OpenStreetMap. Rows of bays follow the 2015 floor map. Plants follow aerial photos up to 2024."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from aeon_mall_bsd import *
SURFACES.update({"lawn": ("#6d9a45", 0, 1, "stain", 14), "road": ("#4a4b4d", 0, .9, "stain", 12), "bay": ("#55565a", 0, .9, "stain", 10), "paver": ("#a89f8d", 0, .9, "paving", 5), "kerb": ("#c9c5b8", 0, .9, None, 1), "line_yellow": ("#e0b62a", 0, .8, None, 1), "hedge_red": ("#7a2f35", 0, 1, "stain", 3), "hedge_lime": ("#a7b83a", 0, 1, "stain", 3), "tree_a": ("#43742f", 0, 1, None, 1), "tree_b": ("#598a38", 0, 1, None, 1), "tree_c": ("#35612d", 0, 1, None, 1), "flower": ("#d9577f", 0, 1, None, 1), "fence_wood": ("#6f4a33", 0, .8, None, 1)})
AISLES = [-142.4, -125.2, -110.2, -97, -78.7, -62.1, -47.2, -30.5, -15.2, .1]  # mapped lanes of the parking lot
def ribbon(m, mat, line, width, z, z1=None):
    """Flat strip along a line, with mitred corners."""
    q = [Vector(p) for p in line]; q = [p for i, p in enumerate(q) if not i or (p - q[i - 1]).length > .05]; L, R = [], []
    for i, p in enumerate(q):
        a = (p - q[i - 1]).normalized() if i else None; c = (q[i + 1] - p).normalized() if i < len(q) - 1 else None; a, c = a or c, c or a; n = Vector((-a.y, a.x)) + Vector((-c.y, c.x)); n = n / max(.6, n.length_squared / 2) * width / 2; L.append(p + n); R.append(p - n)
    for i in range(len(q) - 1):
        if z1 is None: m.face(mat, (*R[i], z), (*R[i + 1], z), (*L[i + 1], z), (*L[i], z))
        else: m.face(mat, (*R[i], z1), (*R[i + 1], z1), (*L[i + 1], z1), (*L[i], z1)); m.face(mat, (*R[i], z), (*R[i + 1], z), (*R[i + 1], z1), (*R[i], z1)); m.face(mat, (*L[i + 1], z), (*L[i], z), (*L[i], z1), (*L[i + 1], z1))
def disc(m, mat, x, y, r, z, seg=20): a = np.linspace(0, 2 * math.pi, m.pick(seg, 10, 6), endpoint=False); m.face(mat, *[(x + r * math.cos(t), y + r * math.sin(t), z) for t in a])
def crowned(m, x, y, high, wide, leaf=None):
    """Street tree: a trunk with branches under a broad crown of leaf clumps."""
    g = m.rng; leaf = leaf or m.any(["tree_a", "tree_a", "tree_b", "tree_c"]); lift = high * .42; m.lathe("brown", [(.16, 0), (.1, lift + .6)], x, y, m.pick(6, 4, 3), top=False)
    for k in range(m.pick(8, 4, 1)):
        t = k * 2.4 + g.uniform(0, .5); d = 0 if k == 0 else wide * g.uniform(.22, .33); r = wide * (g.uniform(.24, .32) if m.level < 2 else .46); z = lift + (high - lift) * (g.uniform(.2, .45) if k else .55); p = (x + d * math.cos(t), y + d * math.sin(t)); m.level == 0 and k and m.rod("brown", (x, y, lift * .8), (*p, z), .045, 3)
        m.lathe(leaf, [(r * .45, z - r * .55), (r, z - r * .1), (r * .78, z + r * .45), (.05, z + r * .72)], *p, m.pick(8, 6, 5), m.level == 0, turn=g.uniform(0, 60))
def hedge(m, mat, line, width=1.2, high=.7): ribbon(m, mat, line, width, 0, high)
def arch(m, x, y, turn=0, wide=3.2, high=3.4):
    with m.at(x, y, 0, turn): a = np.linspace(0, math.pi, m.pick(9, 5, 3)); q = [(-wide / 2 * math.cos(t), high - wide / 2 + wide / 2 * math.sin(t)) for t in a]; q = [(-wide / 2, 0)] + q + [(wide / 2, 0)]; [m.rod("steel_white", (u, 0, v), (s, 0, w), .06, 4) for (u, v), (s, w) in zip(q, q[1:])]
def lamp(m, x, y, high=8): m.level < 2 and (m.lathe("steel_dark", [(.11, 0), (.06, high)], x, y, 5), m.box("steel_dark", x, x + 1.5, y - .05, y + .05, high - .1, high), m.box("led_white", x + .8, x + 1.5, y - .12, y + .12, high - .16, high - .1, bottom=True))
def gate(m, name, lanes, along, masts=5):
    """Parking gate: white flat roof hung from masts, with ticket booths and barriers. along: 'x' or 'y', the way cars drive."""
    q = SITE[name]; x0, x1, y0, y1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, d = (y1 - y0, x1 - x0) if along == "x" else (x1 - x0, y1 - y0)
    with m.group("gates"), m.at(cx, cy, 0, 90 if along == "x" else 0):
        m.box("steel_white", -w / 2, w / 2, -d / 2, d / 2, 5, 5.35, bottom=True); m.box("road", -w / 2 - 1, w / 2 + 1, -d / 2 - 7, d / 2 + 7, .05, .1)
        for i in range(masts):
            u = (i / (masts - 1) - .5) * (w - 1.4); m.cube("steel_white", u, 0, 0, .4, .4, 8.4); m.level < 2 and [m.rod("steel_white", (u, 0, 8.2), (u, s * d * .46, 5.35), .07, 4) for s in (-1, 1)]; m.level == 0 and m.box("steel_white", u - .12, u + .12, -d / 2, d / 2, 5.35, 5.6)
        for i in range(lanes):
            u = ((i + .5) / lanes - .5) * w; m.cube("kerb", u + w / lanes / 2 - .5, 0, .1, .9, d * .8, .2); m.level < 2 and (m.cube("panel_white", u + w / lanes / 2 - .5, 0, .3, 1, 1.7, 2.3), m.cube("car_glass", u + w / lanes / 2 - .5, 0, 1.3, 1.04, 1.4, .9), m.cube("sign_blue", u, 0, 4.4, w / lanes * .7, .08, .5), m.cube("yellow", u + w / lanes / 2 - 1.05, 1.6, .3, .2, .3, .9), m.rod("red", (u + w / lanes / 2 - 1.1, 1.6, 1.1), (u - w / lanes / 2 + .5, 1.6, 1.1), .05, 4))
def lot(m):
    q = ccw(SITE["lot"]); dense = m.level == 0
    with m.group("parking_lot"):
        m.slab("bay", q, z=.06); m.path("kerb", q, .3, 0, .22, True)
        def bay(x, y, s, fill=.93):  # one bay to the side s of an island at x
            dense and m.face("line_white", (x, y - 1.27, .08), (x + s * 5, y - 1.27, .08), (x + s * 5, y - 1.17, .08), (x, y - 1.17, .08)); m.rng.random() < fill and car(m, x + s * 2.6, y, .06, 0 if s > 0 else 180)
        for a, c in zip(AISLES, AISLES[1:]):
            x = (a + c) / 2; low, high = (52, 84.5) if a < -110 else (38, 83.5)
            if abs(x + 91) < 14 and a > -111 and c < -78: continue  # the covered walk takes this strip
            m.face("line_yellow", (x - .12, low, .085), (x + .12, low, .085), (x + .12, high, .085), (x - .12, high, .085)); n = int((high - low) / 2.5)
            for i in range(n):
                y = low + (i + .5) * 2.5
                if i % 5 == 4 and a > -111: m.cube("kerb", x, y, 0, 1.5, 1.5, .25); crowned(m, x, y, m.rng.uniform(5, 7), m.rng.uniform(4.6, 6.4), m.any(["tree_a", "tree_b"]))
                [bay(x, y, s, .93 if i % 5 != 4 or a < -111 else .5) for s in (-1, 1)]
            if dense: [m.face("sign_white", (x0 - .15, y, .085), (x0 + .15, y, .085), (x0 + .15, y + 2, .085), (x0 - .15, y + 2, .085)) or m.face("sign_white", (x0 - .5, y + 2, .085), (x0 + .5, y + 2, .085), (x0, y + 3, .085)) for x0 in (c,) for y in (50, 70)]
        for x in np.arange(-150, 5, 2.5):  # single rows along the north and south edges
            for y, s in ((91.3, -1), (44.5 if x < -106 else 29.6, 1)):
                if abs(x + 91) < 4 or (y < 40 and (abs(x + 48) < 4 or abs(x + 16) < 4 or abs(x + 84) < 4)): continue
                dense and m.face("line_white", (x - 1.25, y - 2.4, .08), (x - 1.15, y - 2.4, .08), (x - 1.15, y + 2.4, .08), (x - 1.25, y + 2.4, .08)); m.rng.random() < .9 and car(m, x, y, .06, 90 * s)
        for x in np.arange(-146, 6, 12.5): crowned(m, x, 95.2, m.rng.uniform(5, 7), 5.4); lamp(m, x + 4, 94.6)
    with m.group("covered_walk"):  # Glass-roofed walk from the park to the store entrance
        x, y0, y1 = -91, 14.4, 83.5; m.box("paver", x - 2.2, x + 2.2, y0, y1, .02, .14); m.box("glass_light", x - 2.3, x + 2.3, y0, y1, 3.5, 3.58, bottom=True); [m.box("steel_white", x + s * 2.3 - .1, x + s * 2.3 + .1, y0, y1, 3.36, 3.62, bottom=True) for s in (-1, 1)]
        for y in np.arange(y0 + 1, y1, m.pick(3.9, 7.8, 24)): [m.cube("steel_white", x + s * 1.9, y, .1, .14, .14, 3.3) for s in (-1, 1)]; dense and m.box("steel_white", x - 2.4, x + 2.4, y - .06, y + .06, 3.58, 3.72)
def park(m):
    """Sakura Park: looping paths, two round plazas, a white gazebo, light arches, and flower beds."""
    q = ccw(SITE["park"]); dense = m.level == 0; A, B = (-91.4, 106.8), (-67, 106.8)
    with m.group("park"):
        m.slab("lawn", q, z=.05); [ribbon(m, "paver", line, 2.3, .09) for kind, _, line in SITE["roads"] if kind == "footway" and all(y > 90 and x < -30 for x, y in line)]
        for (x, y), r in ((A, 4.4), (B, 3.6)): disc(m, "paver", x, y, r, .11, 24); disc(m, "floor_wood", x, y, r * .55, .13, 24)
        for t in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            c = [(2.2 * math.cos(u) if u > 0 else 2.2, 2.9 + 1.7 * math.sin(u)) for u in np.linspace(0, math.pi / 2 - .05, m.pick(6, 3, 2))]; m.rod("steel_white", (A[0] + 2.2 * math.cos(t), A[1] + 2.2 * math.sin(t), .1), (A[0] + 2.2 * math.cos(t), A[1] + 2.2 * math.sin(t), 2.9), .08, 5); [m.rod("steel_white", (A[0] + r * math.cos(t), A[1] + r * math.sin(t), z), (A[0] + s * math.cos(t), A[1] + s * math.sin(t), w), .045, 4) for (r, z), (s, w) in zip(c, c[1:])]
        [m.lathe("steel_white", [(2.26, z), (2.26, z + .1)], *A, m.pick(20, 10, 8), top=False) for z in (2.85,)]; m.tube("stone_grey", *B, .1, .7, 1.8, 14); m.tube("glass_blue", *B, .7, .72, 1.5, 14); m.tube("stone_grey", *B, .7, 1.7, .25, 8, .6)
        [arch(m, x, 106.9, 90) for x in np.arange(-110, -96, 2.6)]; [arch(m, x, 106.6, 90) for x in np.arange(-60, -42, 2.6)]
        for i, (x, y) in enumerate(spots(q, m.pick(34, 34, 18), 2.4, 12)):
            if min(math.hypot(x - c[0], y - c[1]) for c in (A, B)) < 6: continue
            crowned(m, x, y, m.rng.uniform(5.5, 9), m.rng.uniform(4.5, 7.5), "blossom" if i % 9 == 0 else None)
        for x in np.arange(-126, -30, 8): hedge(m, m.any(["hedge", "hedge_red", "hedge_lime"]), [(x, 96.6), (x + 3, 97.4), (x + 6, 96.8)], 1.1, .55)
        m.level < 2 and [(m.bench(x, y, t, 1.8)) for x, y, t in ((-97, 110, 40), (-86, 110, -40), (-72, 111, 30), (-61, 103, 20), (-80, 103.4, 0), (-104, 103.4, 0))]
        if dense:
            for x, y in spots(q, 160, 1, 31): m.lathe("flower" if m.rng.random() < .5 else "hedge_lime", [(.22, .05), (.3, .22), (.04, .4)], x, y, 5)
    with m.group("mall_sign"):  # ÆON monument on a planted mound at the street corner
        x, y = -140, 117.2; m.lathe("lawn", [(8.5, .02), (6.4, .8), (3.4, 1.15)], x, y, m.pick(24, 12, 8), False); m.lathe("hedge", [(6.6, .5), (6.5, 1.3)], x, y, m.pick(24, 12, 8), False, top=False); m.box("black", x - 5, x + 5, y - .5, y + .5, .9, 1.7); m.text("sign_magenta", "ÆON", (x, y + .3, 1.7), 3.2, 180, .5); [m.lathe("flower", [(.5, .4), (.6, .8), (.1, 1.1)], x + 7.4 * math.cos(t), y + 7.4 * math.sin(t), 6) for t in np.linspace(0, 6.28, m.pick(26, 12, 0))]
        for i, c in enumerate(("red", "sign_white", "sign_magenta")): px = -128 + i * 2.2; m.lathe("steel_white", [(.06, 0), (.04, 9)], px, 117.6, 5); m.box(c, px, px + 1.7, 117.58, 117.62, 7.6, 8.8); c == "red" and m.box("sign_white", px, px + 1.7, 117.57, 117.63, 7.6, 8.2)
        m.cube("steel_dark", -156.5, 84, 0, .7, .7, 4.6)
        with m.at(-156.5, 84, 0, 60): m.box("black", -5.4, 5.4, -.4, .4, 4.4, 10); m.box("screen", -5.1, 5.1, .4, .46, 4.7, 9.7); m.box("screen", -5.1, 5.1, -.46, -.4, 4.7, 9.7); m.level < 2 and [m.box(m.any(["teal", "sign_white", "blue"]), u, u + 2.6, .46, .49, v, v + 1.6) for u, v in ((-4.6, 5.2), (-1.3, 6.8), (1.9, 5.4))]
        with m.at(-172, 33.6, 0, 100): m.box("black", -6.5, 6.5, -.25, .25, 0, .7); m.text("sign_magenta", "ÆON MALL", (0, -.2, .7), 1.5, 0, .3)
def yard(m):
    """Loading yard with trucks and a timber fence, and the motorcycle parking under solar roofs."""
    dense = m.level == 0
    with m.group("loading_yard"):
        q = [(-180, -44), (-176, -70), (-154.6, -70), (-154.6, -6), (-166, -4), (-170, -14)]; q = ccw(q); m.slab("concrete", q, z=.1); f = [(-166, -4), (-170, -14), (-180, -44), (-176, -70)]
        for a, c in zip(f, f[1:]):
            n = m.pick(int(math.dist(a, c) / .4), 1, 1); [m.bar("fence_wood", Vector(a).lerp(Vector(c), i / n), Vector(a).lerp(Vector(c), (i + .82) / n), .08, 0, 2.4) for i in range(n)] if n > 1 else m.bar("fence_wood", a, c, .1, 0, 2.4)
        for i in range(11):
            y = -64 + i * 4.2; x = -172 + (i % 2) * .6
            if not inside(q, x, y, 3): continue
            with m.at(x, y, .1, 180): m.box("white", -3.4, 1.6, -1.05, 1.05, .8, 3.2, bottom=True); m.rects(m.any(["white", "red", "blue", "yellow"]), [(1.7, 3.3, -.95, .95, .5), (1.7, 3.2, -.95, .95, 1.4), (1.7, 2.8, -.88, .88, 2.2)]); m.level < 2 and (m.box("car_glass", 2.86, 3.12, -.8, .8, 1.45, 2.05), [m.cube("rubber", u, v, 0, .8, .25, .8) for u in (-2.4, 2.4) for v in (-.9, .9)])
        for i in range(5): car(m, -159.5, -10 - i * 2.8, .1, 0)
    with m.group("motorcycle_parking"):
        q = ccw(SITE["moto"]); m.slab("paver", q, z=.08)
        for x, y0, y1 in ((-165, -103, -78), (-158.5, -115, -78), (-152.5, -117, -93), (-145, -117, -94), (-138, -117, -94), (-131, -126, -94)):
            m.face("solar", (x - 1.9, y0, 2.6), (x + 1.9, y0, 3), (x + 1.9, y1, 3), (x - 1.9, y1, 2.6)); m.face("steel_white", (x - 1.9, y1, 2.5), (x + 1.9, y1, 2.9), (x + 1.9, y0, 2.9), (x - 1.9, y0, 2.5)); m.level < 2 and [m.cube("steel_white", x, y, 0, .12, .12, 2.75) for y in np.arange(y0 + 1, y1, 5)]
            for y in np.arange(y0 + .5, y1 - .3, m.pick(.85, 1.7, 99)):
                for s in (-1, 1): m.rng.random() < .85 and motorbike(m, x + s * 1.05, y, 0 if s > 0 else 180)
def motorbike(m, x, y, turn):
    c = m.any(["red", "black", "blue", "white", "grey", "black"])
    with m.at(x, y, .08, turn):
        if m.level: return m.box(c, -.8, .8, -.18, .18, .15, .95)
        m.rects(c, [(-.7, .35, -.14, .14, .35), (-.75, .3, -.16, .16, .7)]); m.box("black", -.72, .15, -.14, .14, .7, .8); m.rects(c, [(.35, .65, -.2, .2, .4), (.42, .56, -.17, .17, 1.02)]); m.box("black", .45, .5, -.34, .34, 1.02, 1.07); [m.rings("rubber", [[(u + .28 * math.cos(t), v, .28 + .28 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)] for v in (.05, -.05)], bottom=True) for u in (-.6, .62)]
def roads(m):
    site = ccw(SITE["site"]); dense = m.level == 0
    with m.group("ground"):
        m.slab("lawn", site, [shrink(ccw(SITE["mall"]), .985)], .02)
        plaza = ccw([(-150, 3.6), (-50, 3.6), (-50, -7), (24.8, -7.9), (22, 10), (9, 13), (-100, 14.4), (-130, 10)]); m.slab("paver", plaza, z=.05); m.slab("paver", ccw([(33, 24), (71.4, 37), (71.7, 100), (56, 92), (40, 78), (30, 56)]), z=.05); m.slab("paver", ccw([(71.7, 89), (146, 88.6), (146, 97), (71.7, 98)]), z=.05)
        for kind, sub, line in SITE["roads"]:
            if kind == "service" and sub != "parking_aisle": ribbon(m, "road", line, 7 if len(line) > 3 else 6, .07 + .002 * (len(line) % 5))
            elif kind == "footway" and not all(y > 90 and x < -30 for x, y in line): ribbon(m, "paver", line, 2, .1)
        long = max((l for k, _, l in SITE["roads"] if k == "service"), key=len)
        if dense:  # dashed centre lines and kerbs along the ring road
            for a, c in zip(long, long[1:]):
                a, c = Vector(a), Vector(c); L = (c - a).length; d = (c - a) / L; n = Vector((-d.y, d.x)) * .07
                for u in np.arange(1, L - 2, 5): p, q = a + d * u, a + d * (u + 2.2); m.face("sign_white", (*(p - n), .1), (*(q - n), .1), (*(q + n), .1), (*(p + n), .1))
        for s in (-1, 1): m.level < 2 and [m.bar("kerb", a, c, .25, 0, .2) for a, c in zip(*(lambda q: (q, q[1:]))([tuple(p) for p in side(long, s * 3.6)]))]
        for x, y, t in ((-91, 22.2, 0), (-56, 17.4, 0), (9.6, 20, 90), (60, 101.5, 90)):  # zebra crossings
            with m.at(x, y, 0, t): m.level < 2 and [m.box("sign_white", u, u + .5, -3, 3, .1, .115) for u in np.arange(-2, 2, 1)]
    with m.group("boundary"):
        wall = [p for p in side(long, -6.2) if p[1] < -78]; [m.bar("concrete", a, c, .2, 0, 2.2) for a, c in zip(wall, wall[1:])]
        for p, q in zip(wall, wall[1:]): L = math.dist(p, q); dense and [m.cube("grey", *Vector(p).lerp(Vector(q), u / L), 0, .3, .3, 2.35) for u in np.arange(0, L, 3)]
    with m.group("trees"):
        for d, step, k in ((5.6, 9, .9), (-9.5, 11, .7)):
            for a, c in zip(side(long, d), side(long, d)[1:]):
                L = math.dist(a, c); [crowned(m, p.x, p.y, m.rng.uniform(6, 10), m.rng.uniform(5, 8)) for u in np.arange(2, L, step) for p in (Vector(a).lerp(Vector(c), u / L),) if m.rng.random() < k and clear(p, 2.2)]; [lamp(m, *Vector(a).lerp(Vector(c), u / L)) for u in np.arange(6, L, 27) if clear(Vector(a).lerp(Vector(c), u / L), 1)]
        for x, y in spots(ccw([(-196, -40), (-183, -22), (-168, -2), (-158, 1), (-152, -2), (-181, -72), (-190, -76)]), m.pick(26, 26, 10), 1.5, 5): clear((x, y), 2.5) and crowned(m, x, y, m.rng.uniform(6, 10), m.rng.uniform(5, 7.5), "tree_c")
        for x in np.arange(-128, 22, 7.6): y = 11.6 if x < -50 else 8.6; -92 < x < -64 or crowned(m, x, y, m.rng.uniform(5.5, 9), m.rng.uniform(4.5, 6.5))
        for x, y in ((14, 82), (17, 30), (14, 44), (20, 62), (40, 100), (52, 97), (63, 92), (72, 104), (84, 106), (118, 106), (132, 108), (146, 106), (12, 104), (18, 108), (-8, 120), (-24, 108), (52, 116), (66, 113), (120, 118), (30, 26), (41, 17)): clear((x, y), 1.2) and crowned(m, x, y, m.rng.uniform(5, 8.5), m.rng.uniform(4, 6))
    with m.group("planting"):
        for i, c in enumerate(("hedge", "hedge_red", "hedge_lime", "hedge")): hedge(m, c, [(-157 + i * 1.7 + 1.6 * math.sin(t / 7), 46 + t) for t in np.linspace(0, 36, m.pick(14, 8, 3))], 1.3, .5 + .12 * i)
        for x0, x1, y, c in ((-128, -96, 9.4, "hedge"), (-62, -46, 9.4, "hedge_red"), (-44, 20, 6.4, "hedge"), (-44, 20, 5.2, "hedge_lime"), (74, 144, 94.6, "hedge"), (-190, -168, 27.6, "hedge_lime")): hedge(m, c, [(x0, y), (x1, y)], 1.1, .7)
        for q in ([(-50, -170), (-104, -152), (-104, -160), (-60, -178)], [(4, -158), (60, -160), (68, -166), (8, -176)], [(-128, -132), (-109, -140), (-109, -152), (-120, -146)]):
            for x, y in spots(ccw(q), m.pick(46, 20, 5), 1, 9): clear((x, y), 1) and m.lathe(m.any(["hedge", "tree_b", "hedge", "tree_c"]), [(.8, 0), (1.4, .7), (.9, 1.5), (.1, 1.9)], x, y, m.pick(7, 6, 5), False)
        if m.level < 2:
            for i in range(9): x = 66 - (i % 3) * 4.4; y = 73 + (i // 3) * 5; m.lathe(m.any(["red", "pink", "red"]), [(1.7, 2.3), (.05, 3)], x, y, 8, False); m.cube("steel", x, y, 0, .06, .06, 2.3); m.dining(x, y, 0, 4, "slat", "white", 1)  # parasols of the cafe terrace
            for x in np.arange(-42, 20, 4.2): m.dining(x, 1.6, 0, 4, "slat", "black", 1)
    with m.group("small_roofs"):
        for n_, h, c in (("curved_roof", 3.2, "panel_white"), ("hut_ne", 3.4, "roof_grey"), ("hut_n", 3, "roof_grey"), ("pavilion", 3.4, "roof_tan"), ("hut_sw", 3.4, "blue")): q = ccw(SITE[n_]); m.prism(c, q, h, h + .35); m.slab(c, q, z=h, down=True); c != "panel_white" and m.prism("wall_white", shrink(q, .82), 0, h); c == "panel_white" and [m.tube("steel_white", *p, 0, h, .12, 6) for p in shrink(q, .86)]
def side(line, d):
    q = [Vector(p) for p in line]; out = []
    for i, p in enumerate(q): a = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); out.append(tuple(p + Vector((-a.y, a.x)) * d))
    return out
ROADS = [(Vector(a), Vector(c)) for kind, _, line in SITE["roads"] if kind == "service" for a, c in zip(line, line[1:])]; SOLID = [ccw(SITE[k]) for k in ("mall", "south", "east", "lot", "moto", "rotunda", "park", "gate_w", "gate_sw", "gate_n1", "gate_n2", "gate_ne")]
def clear(p, gap):
    """True where a plant stands free of roads and buildings, inside the site."""
    p = Vector(p[:2])
    for a, c in ROADS:
        t = max(0, min(1, (p - a).dot(c - a) / max(1e-6, (c - a).length_squared)))
        if (p - a.lerp(c, t)).length < 3.4 + gap * .6: return False
    return inside(ccw(SITE["site"]), *p) and not any(inside(q, *p) or any((p - (Vector(a).lerp(Vector(c), max(0, min(1, (p - Vector(a)).dot(Vector(c) - Vector(a)) / (Vector(c) - Vector(a)).length_squared))))).length < gap for a, c in edges(q)) for q in SOLID)
def ground(m):
    m.matrix = Matrix.Rotation(math.radians(TURN), 4, "Z"); roads(m); lot(m); park(m); yard(m); gate(m, "gate_w", 4, "x"); gate(m, "gate_sw", 2, "y", 4); gate(m, "gate_n1", 3, "x"); gate(m, "gate_n2", 4, "x"); gate(m, "gate_ne", 2, "x", 4)
if __name__ == "__main__":
    export_landmark(sys.argv[sys.argv.index("--") + 1], "aeon_mall_bsd_grounds", ground, dict(title="Grounds of AEON Mall BSD City, Tangerang", style="parking lot, Sakura Park, gates, roads, trees, and hedges", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180), goes_with="landmarks/aeon_mall_bsd"), photo_=((165, 30, .9, (-50, 60, 0)), (200, 34, 1.0, (0, 40, 0)), (300, 30, .9, (-120, -60, 0)), (180, 70, 1.7)), make=Mall, small="keep")
