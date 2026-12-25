"""AEON Mall BSD City, Tangerang: facades, roofs, and both parking buildings, modelled after aerial photos from 2015 to 2024."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from mall import *; from plans import PLANS; from aeon_site import SITE
P = PLANS["aeon"]; TURN = 11.3; Q = SITE["mall"]
SURFACES.update({"panel_dark": ("#35393d", .1, .55, "blocks", 9), "car_glass": ("#26282a", .1, .15, None, 1), "panel_white": ("#f3f3f0", 0, .5, "blocks", 14), "panel_grey": ("#d6d9da", .1, .5, "blocks", 9), "roof_tan": ("#c4b79d", 0, .8, "stain", 26), "roof_grey": ("#97958e", 0, .9, "stain", 22), "solar": ("#1c2940", .2, .2, "paving", 8), "deck": ("#b3ada0", 0, .9, "stain", 20), "shade": ("#33322f", 0, 1, None, 1), "gold_letters": ("#b1863c", .5, .4, None, 1), "glass_light": ("#a9c3c6", .1, .15, None, 1)})
LOW, NORTH, WALL, STORE = 23.6, 24.4, 25, 28  # parapet heights, estimated: middle wing, cinema block, AEON MALL wall, AEON store
class Face:
    """A facade seen from outside. u runs to the right along the wall, from a in direction d."""
    def __init__(self, m, a, d): self.m = m; self.a = Vector(a); self.d = Vector(d).normalized(); self.n = Vector((self.d.y, -self.d.x))
    def at(self, u, out, z): p = self.a + self.d * u + self.n * out; return (p.x, p.y, z)
    def p(self, mat, u0, u1, z0, z1, out=.15, back=0):
        f = [self.at(u, out, z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]; g = [self.at(u, back, z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]; self.m.face(mat, *f); [self.m.face(mat, f[k], f[(k + 1) % 4], g[(k + 1) % 4], g[k]) for k in range(4)]
    def glass(self, u0, u1, z0, z1, out=.12, mat="glass_blue", step=2.4, rows=2):
        self.p(mat, u0, u1, z0, z1, out)
        if self.m.level == 0:
            n = max(1, round((u1 - u0) / step)); [self.p("steel_white", u0 + (u1 - u0) * i / n - .05, u0 + (u1 - u0) * i / n + .05, z0, z1, out + .07, out) for i in range(n + 1)]; [self.p("steel_white", u0, u1, z0 + (z1 - z0) * i / rows - .05, z0 + (z1 - z0) * i / rows + .05, out + .05, out) for i in range(rows + 1)]
    def words(self, mat, words, u, z, size, out=.3): x, y, _ = self.at(u, out, 0); self.m.text(mat, words, (x, y, z), size, math.degrees(math.atan2(self.n.x, -self.n.y)), .25)
def ccw(q): q = [tuple(p) for p in q]; return q if sum(p[0] * r[1] - r[0] * p[1] for p, r in edges(q)) > 0 else q[::-1]
def body(m, plan, h, wall, roof, parapet=1.1):
    """Walls with a parapet around a sunken flat roof."""
    m.rings(wall, [[(*p, z) for p in plan] for z in (0, h)], top=False); i = offset(plan, -.5); n = len(plan)
    for j in range(n): k = (j + 1) % n; m.face("panel_white", (*plan[j], h), (*plan[k], h), (*i[k], h), (*i[j], h)); m.face("concrete", (*i[j], h - parapet), (*i[j], h), (*i[k], h), (*i[k], h - parapet))
    m.slab(roof, i, z=h - parapet)
def fan_unit(m, x, y, z, w=3.6, d=2.4, h=2.2, mat="steel_dark"):
    m.cube(mat, x, y, z, w, d, h)
    if m.level == 0: [(m.tube("rubber", x + s * w * .25, y, z + h, z + h + .25, min(w * .2, d * .4), 10), m.tube("grey", x + s * w * .25, y, z + h + .25, z + h + .28, min(w * .17, d * .34), 8)) for s in (-1, 1)]
def garage(m, plan, levels, storey, name):
    """Open parking building: slabs, white bands, columns, parked cars, and a roof deck."""
    n = len(plan); inner = offset(plan, -.35); core = offset(plan, -9)
    with m.group(name):
        for k in range(levels + 1):
            z = k * storey
            if k: m.slab("deck" if k == levels else "concrete", plan, z=z); m.slab("concrete", plan, z=z - .45, down=True); [m.rings("panel_white", [[(*p, v) for p in plan] for v in (z - .5, z + 1.1)], top=False), m.rings("concrete", [[(*p, v) for p in inner[::-1]] for v in (z, z + 1.1)], top=False)]; [m.face("panel_white", (*plan[j], z + 1.1), (*plan[(j + 1) % n], z + 1.1), (*inner[(j + 1) % n], z + 1.1), (*inner[j], z + 1.1)) for j in range(n)]
            else: m.slab("concrete", plan, z=.06)
            if k < levels: m.level < 2 and [m.cube("concrete", x, y, z, .6, .6, storey - .45) for x in np.arange(min(p[0] for p in plan) + 3, max(p[0] for p in plan), 8.4 if m.level == 0 else 16.8) for y in np.arange(min(p[1] for p in plan) + 3, max(p[1] for p in plan), 16.4) if inside(plan, x, y, 1.2)]; m.rings("shade", [[(*p, v) for p in core] for v in (z, z + storey - .45)], top=False)
def rows(m, plan, z, step, share):
    """Cars and bay lines in double rows across a deck."""
    x0, x1, y0, y1 = min(p[0] for p in plan), max(p[0] for p in plan), min(p[1] for p in plan), max(p[1] for p in plan)
    for x in np.arange(x0 + 4, x1 - 3, 2.6):
        for i, y in enumerate(np.arange(y0 + 5, y1 - 3, step)):
            for s in (-1, 1):
                if not inside(plan, x, y + s * 2.6, 2.6): continue
                m.level == 0 and m.face("line_white", (x - 1.3, y, z + .02), (x - 1.2, y, z + .02), (x - 1.2, y + s * 5, z + .02), (x - 1.3, y + s * 5, z + .02)); m.rng.random() < share and car(m, x, y + s * 2.6, z, 90 * s)
CARS = ["white", "white", "white", "steel", "steel", "black", "black", "grey", "red", "navy", "beige"]
def car(m, x, y, z=0, turn=0):
    """Parked MPV or hatchback, 4.3 m long along X."""
    if m.level > 1: return m.level == 2 and m.rng.random() < .5 and m.cube(m.any(CARS), x, y, z, 1.8 if turn % 180 else 4.2, 4.2 if turn % 180 else 1.8, 1.4)
    c = m.any(CARS); tall = m.rng.uniform(0, .25)
    with m.at(x, y, z, turn):
        m.rects(c, [(-2.12, 2.12, -.84, .84, .28), (-2.15, 2.15, -.87, .87, .62), (-2.08, 2.05, -.82, .82, .92)], bottom=False); m.rects("car_glass", [(-1.95, 1.05, -.78, .78, .92), (-1.7, .4, -.66, .66, 1.42 + tall)], top=False); m.rects(c, [(-1.72, .42, -.68, .68, 1.42 + tall), (-1.6, .3, -.6, .6, 1.49 + tall)])
        if m.level == 0: [m.rings("rubber", [[(u + .32 * math.cos(t), v, .32 + .32 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)][::k] for v, k in ((w - .1, 1), (w + .1, 1))], bottom=True) for u in (-1.35, 1.35) for w in (-.8, .8)]; [m.box(k, *sorted((u, u + s * .03)), v - .16, v + .16, .62, .78) for u, s, k in ((2.12, 1, "sign_white"), (-2.13, -1, "lamp_red")) for v in (-.6, .6)]

def roofs(m):
    r = m.rng
    with m.group("food_hall_roof"):  # Glazed clerestory and long, gently arched roof over the food hall
        x0, x1, y0, y1 = -46, 56, -60, -13; n = m.pick(10, 5, 2); z = lambda y: 26.6 + 1.6 * math.sin(math.pi * (y - y0 + 2) / (y1 - y0 + 4)); m.box("glass_light", x0, x1, y0, y1, LOW - 1.1, 26.6)
        for i in range(n):
            u, v = y0 - 2 + (y1 - y0 + 4) * i / n, y0 - 2 + (y1 - y0 + 4) * (i + 1) / n; m.face("roof_tan", (x0 - 3, u, z(u)), (x1 + 3, u, z(u)), (x1 + 3, v, z(v)), (x0 - 3, v, z(v))); m.face("steel_white", (x0 - 3, v, z(v) - .45), (x1 + 3, v, z(v) - .45), (x1 + 3, u, z(u) - .45), (x0 - 3, u, z(u) - .45)); [m.face("steel_white", (x, u, z(u) - .45), (x, v, z(v) - .45), (x, v, z(v)), (x, u, z(u))) for x in (x0 - 3, x1 + 3)]
        [m.box("steel_white", x0 - 3, x1 + 3, *sorted((y, y + s * .15)), z(y) - .45, z(y) + .02, bottom=True) for y, s in ((y0 - 2, -1), (y1 + 2, 1))]
        if m.level < 2: [m.box("steel_white", x - .09, x + .09, y - .25 if y < -30 else y, y if y < -30 else y + .25, LOW - 1.1, 26.5) for x in np.arange(x0, x1 + 1, m.pick(2.6, 7.8)) for y in (y0, y1)]; [m.box("steel_white", x0 - .1, x1 + .1, y - .15, y + .15, 25, 25.12, bottom=True) for y in (y0, y1)]
    with m.group("roof_gear"):
        top = STORE - 1.1; m.box("panel_white", -100, -52, -86, -64, top, top + 3.4); m.box("panel_white", -140, -118, -84, -52, top, top + 2.6); m.box("panel_white", -112, -104, -40, -28, top, top + 3); [fan_unit(m, -94 + i * 6.4, -75, top + 3.4, 5.6, 7.5, 3.4) for i in range(7)]
        for x, y, z in [(x, y, top) for x, y in spots([(-142, 0), (-142, -50), (-58, -60), (-58, 0)], m.pick(26, 10, 3), 5, 3)] + [(x, y, LOW - 1.1) for x, y in spots([(-46, -74), (50, -74), (50, -64), (-46, -64)], m.pick(16, 6, 0), 2, 5)] + [(x, y, NORTH - 1.1) for x, y in spots([(76, 40), (140, 12), (142, 84), (80, 84)], m.pick(20, 9, 3), 5, 6)] + [(x, y, LOW - 1.1) for x, y in spots([(66, -62), (138, 4), (76, 30), (58, -8)], m.pick(24, 8, 2), 5, 9)]:
            r.random() < .5 and fan_unit(m, x, y, z, r.uniform(2, 4), r.uniform(1.6, 2.6), r.uniform(1.2, 2.2), m.any(["steel", "grey", "steel_dark"])) or m.cube("panel_white", x + 3, y + 1, z, r.uniform(1, 3.4), r.uniform(1, 2.4), r.uniform(.8, 2))
        if m.level < 2:
            for y in (-6, -46): m.box("steel", -138, -64, y, y + 1, top + .5, top + 1.2, bottom=True)
            m.box("steel", 78, 138, 60, 61, NORTH - .5, NORTH + .3, bottom=True); m.rod("steel_white", (-120, -70, top + 2.6), (-120, -70, top + 12), .08, 5)
def build(m):
    m.matrix = Matrix.Rotation(math.radians(TURN), 4, "Z"); dense = m.level == 0
    store = [(-144.6, -88.8), (-50, -88.9), (-49.8, 3.4), (-144.2, 3.5)]; middle_ = [(-49.8, -76.5), (59.5, -77.2), (67.8, -69.5), (96.7, -42.1), (145.8, 4.6), (71.4, 36.6), (24.8, -7.9), (-49.8, -7.2)]; north = [(71.4, 36.6), (145.8, 4.6), (146.3, 88.5), (71.7, 89.1)]
    with m.group("store"): body(m, store, STORE, "panel_white", "roof_grey")
    with m.group("mall"): body(m, middle_, LOW, "panel_white", "roof_grey")
    with m.group("cinema_block"): body(m, north, NORTH, "panel_dark", "roof_tan")
    roofs(m)
    with m.group("facade_north"):
        f = Face(m, (-49.8, 3.4), (-1, 0)); U = lambda x: -49.8 - x  # seen from the north, right is west
        f.p("sign_magenta", U(-122), U(-143.2), 7, 27, .35); f.words("sign_white", "ÆON", U(-132.6), 20.6, 5, .5); f.p("panel_dark", U(-99), U(-118.5), 1, 22.5)
        for x in (-102.5, -112.5): f.p("sign_white", U(x), U(x - 8), 11.5, 17.5, .3); f.p(m.any(["sign_magenta", "pink"]), U(x) + .4, U(x) + 3.4, 11.9, 17.1, .36); f.p("grey", U(x) + 4.2, U(x) + 7.4, 12.4, 16.4, .36)
        f.p("panel_dark", U(-61), U(-99), 19.3, 22.5); f.p("panel_dark", U(-61), U(-99), 12.6, 15.4); f.p("panel_dark", U(-66), U(-99), 6.6, 9.4); f.glass(U(-72), U(-84), 12.9, 18.9, .3, "glass_light"); f.p("panel_dark", U(-50.2), U(-61), 5.8, 22.5); [f.glass(U(-51 - i * 5), U(-55 - i * 5), z, z + 3.2, .3, "glass_blue", 2) for i in range(2) for z in (11, 15, 19)]; dense and [f.p("window_glass", U(x), U(x - 1.2), 23.6, 24.8, .1) for x in np.arange(-66, -120, -9)]
        g = Face(m, (24.8, -7.5), (-1, 0)); V = lambda x: 24.8 - x
        g.p("black", V(19), V(-33), 13.2, 20.2, 1.9); g.glass(V(18.2), V(-32.2), 14, 19.4, 2, "window_glass", 3.1, 2); g.glass(V(-35), V(-46), 8, 20.5, .3, "glass_light", 2.2, 5); dense and [g.p("window_glass", V(x), V(x - 1.6), 9.2, 10.4, .1) for x in np.arange(16, -32, -6)]
        for i in range(8): x = 22 - i * 8.6; g.glass(V(x), V(x - 7.6), .3, 4.3, .25, "window_glass", 1.9, 1); g.p(m.any(["sign_magenta", "slat", "red", "black", "slat"]), V(x) + .8, V(x) + 5.6, 4.6, 5.5, .5)
        g.p("panel_white", V(23), V(-48), 5.7, 6.2, 4.2)
        # Low entrance porch and canopies in front of the store, as mapped
        for q in ([(-109.3, 3.6), (-89.3, 3.6), (-89.3, 7), (-109.3, 7.1)], [(-89.2, 3.6), (-68.3, 3.6), (-68.2, 14.1), (-89.2, 14.4)], [(-68.1, 3.6), (-50, 3.6), (-44.2, 5.6), (-68.1, 5.8)]): m.rings("panel_white", [[(*p, z) for p in q] for z in (5, 5.9)], bottom=True)
        m.level < 2 and [m.tube("steel_white", x, 13.4, 0, 5, .22, 10) for x in np.arange(-88, -68, 6.4)]; f.glass(U(-69), U(-88), .2, 4.8, .3, "window_glass", 2.4, 2); m.text("sign_magenta", "ÆON", (-78.7, 14.55, 5.9), 1.3, 180); f.glass(U(-92), U(-120), .3, 4.4, .2, "window_glass", 2.8, 1)
    with m.group("facade_entrance"):  # Tall wall with the mall sign, a display window, and LED lines
        a, c = Vector((24.8, -7.9)), Vector((71.4, 36.6)); w = Face(m, c, a - c); L = (a - c).length; n = m.pick(12, 6, 3); bow = lambda t: 1.6 - 1.4 * math.sin(math.pi * t)
        for i in range(n):
            s, t = i / n, (i + 1) / n; A, C_, D, E_ = w.at(L * s, bow(s), 6.6), w.at(L * t, bow(t), 6.6), w.at(L * t, bow(t), WALL), w.at(L * s, bow(s), WALL); m.face("panel_grey", A, C_, D, E_); m.face("panel_white", E_, D, w.at(L * t, -1, WALL), w.at(L * s, -1, WALL)); m.face("panel_white", w.at(L * t, -1, WALL), w.at(L * s, -1, WALL), w.at(L * s, -1, LOW - 1.1), w.at(L * t, -1, LOW - 1.1)); m.face("panel_dark", C_, A, w.at(L * s, 0, 6.6), w.at(L * t, 0, 6.6))
        [m.face("panel_grey", w.at(u, 1.6, 6.6), w.at(u, -1, 6.6), w.at(u, -1, WALL), w.at(u, 1.6, WALL)) for u in (0, L)]; w.words("sign_magenta", "ÆON MALL", L * .66, 20.4, 3.5, 1.1); w.glass(L * .55, L * .78, 9.5, 18.4, .5, "glass_light", 2.5, 4); [w.p(m.any(["sign_white", "pink", "sign_white", "teal"]), L * .55 + 1 + i * 4.6, L * .55 + 4.4 + i * 4.6, z, z + 2.6, .62) for i in range(3) for z in (10.2, 14.8)]
        w.glass(L * .12, L * .92, .2, 6.2, .3, "window_glass", 2.6, 2); dense and [w.p(m.any(["led_cyan", "led_white", "magenta"]), u, u + m.rng.uniform(1.2, 3.4), z, z + .07, 1.72, 1) for u, z in [(m.rng.uniform(1, L * .5), m.rng.uniform(8, 23)) for _ in range(26)]]
        m.prism("glass_blue", [(69.6, 37), (76, 37), (76, 47.4), (69.6, 47.4)], 0, 26.6, "roof_grey"); m.level < 2 and ([m.box("steel_white", 69.45, 69.6, y - .07, y + .07, 0, 26.6) for y in np.arange(37, 47.5, m.pick(1.73, 5.2))], [m.box("steel_white", 69.45, 69.6, 37, 47.4, z, z + .14, bottom=True) for z in np.arange(1.6, 26.6, m.pick(1.65, 5))])
    with m.group("facade_cinema"):
        e = Face(m, (71.5, 89), (0, -1)); e.p("panel_white", 0, 41.6, 17.8, NORTH, .2); e.words("gold_letters", "XXI", 7, 19.4, 3, .4); e.p("sign_white", 5, 10, 13.6, 16.4, .4); e.p("red", 5.4, 9.6, 14, 16, .46); e.p("sign_white", 5, 10, 10.6, 13.4, .4); e.p("red", 5.4, 9.6, 11, 13, .46); e.glass(16, 33, 6.6, 14, .3, "glass_light", 2.6, 3); [e.p("red", u, u + 1.6, 9, 10.6, .45) for u in (19, 21.4, 26, 28.4)]; e.glass(2, 38, .3, 4.6, .25, "window_glass", 2.6, 1); e.p("panel_white", 1, 40, 5, 5.5, 3)
        k = Face(m, (146.3, 88.8), (-1, 0)); k.p("panel_white", 2.4, 74.4, 17.8, NORTH, .5); k.p("sign_magenta", 0, 2.4, 8, NORTH, .6); k.words("gold_letters", "XXI", 8, 20, 2, .7); [k.p(c, 16 + i * 7.6, 21 + i * 7.6, 19.8, 22, .6) for i, c in enumerate(("red", "navy", "orange", "teal", "red", "blue"))]; k.words("gold_letters", "XXI", 68, 19.6, 2.8, .7); k.glass(10, 34, 5.4, 14.6, .5, "glass_light", 2.6, 4); k.glass(8, 66, .3, 4.4, .45, "window_glass", 2.6, 1)
        [m.face("steel_white", *[(146.3 - u, y, z) for u, y, z in ((8 + i * 3, 89.2, 5.4), (10.7 + i * 3, 89.2, 5.4), (10.7 + i * 3, 93.4, 4.3), (8 + i * 3, 93.4, 4.3))]) for i in range(m.pick(18, 18, 6))]
    with m.group("facade_back"):
        s = Face(m, (-144.45, 3.5), (0, -1))
        for u0, u1 in ((1, 27), (42, 54)): s.p("panel_dark", u0, u1, 0, STORE - .8)
        s.p("sign_magenta", 86.5, 92, 14, 27, .3); [s.p(c, u, u + 5.5, z, z + 1.7, .4) for u, z, c in ((66, 20, "black"), (73, 20, "red"), (66, 17.6, "red"))]; dense and [s.p("window_glass", 57 + i * 2.6, 58 + i * 2.6, z, z + 1.1, .08) for i in range(9) for z in (9, 12.4)]
        t = Face(m, (-144.6, -88.85), (1, 0)); t.p("sign_magenta", 1, 17, 15, 27, .35); t.words("sign_white", "ÆON", 9, 19.4, 3.4, .5); t.p("panel_dark", 62, 93, 13, 25); t.p("panel_dark", 38, 47, 17.4, 19); dense and [t.p("grey", u, u + 1.5, z, z + 2, .1) for u, z in ((21, 20), (27, 21.5), (34, 20), (52, 21))]
        v = Face(m, (-49.8, -76.9), (1, 0)); [v.p("panel_dark", a, c, 3, LOW - .6, .5) for a, c in ((22, 44), (62, 82), (96, 108))]; m.box("panel_dark", 47.1, 64.2, -88.7, -77, 0, 17)
        d = Face(m, (67.8, -69.5), (.725, .689)); [d.p("panel_dark", a, c, 2, LOW - .6, .25) for a, c in ((8, 24), (40, 58), (76, 94))]
        x = Face(m, (146, 4.6), (0, 1)); [x.p("panel_white", a, c, 2, NORTH - .6, .3) for a, c in ((4, 22), (40, 60))]; x.p("sign_magenta", 78, 84, 8, NORTH, .4)
        # Loading dock along the west side
        m.rings("panel_dark", [[(*p, z) for p in ((-154.5, -86), (-144.6, -86), (-144.6, -14), (-154.5, -14))] for z in (0, 6.6)], top=False); m.slab("roof_grey", [(-154.5, -86), (-144.6, -86), (-144.6, -14), (-154.5, -14)], z=6.6); m.box("roof_tan", -163, -154.5, -62, -26, 5, 5.5, bottom=True); m.box("roof_tan", -159, -154.5, -22, -14, 4.6, 5, bottom=True); [m.box("shade", -154.62, -154.5, y, y + 3.6, .9, 4.4) for y in np.arange(-60, -27, 5)]; m.level < 2 and [fan_unit(m, -149.5, y, 6.6, 2.6, 1.8, 1.4, "steel") for y in np.arange(-80, -18, 9)]
    with m.group("parking_link"):
        m.box("deck", -49.6, 47, -88.9, -77, 14.9, 15.5, bottom=True); [m.box("panel_white", x - 6, x + 6, -90, -76.9, 15.5, 19.8) for x in (-34, 12)]; [m.box("black", x - 4, x + 4, -90.2, -90, 17.8, 19.2) or m.text("sign_white", "ENTRANCE", (x, -90.25, 18.1), .8) for x in (-34, 12)]; [m.box("window_glass", x - 3, x + 3, -90.08, -90, 15.6, 17.7) for x in (-34, 12)]
    south, east = ccw(SITE["south"]), ccw(SITE["east"]); Z = 15.5
    garage(m, south, 5, 3.1, "parking_south"); garage(m, east, 6, 3.1, "parking_east")
    with m.group("parking_cars"):
        rows(m, south, Z, 15.5, .3); rows(m, east, 18.6, 15.5, .45)
        if m.level < 2: [car(m, x, y, k * 3.1, 90) for k in range(5) for x in np.arange(-100, 60, 2.7) for y in (-152.4,) if inside(south, x, y, 2.4) and m.rng.random() < .55]; [car(m, 139, y, k * 3.1, 0) for k in range(6) for y in np.arange(-120, -34, 2.7) if m.rng.random() < .55]; [car(m, -104, y, k * 3.1, 0) for k in range(5) for y in np.arange(-138, -92, 2.7) if m.rng.random() < .55]
    with m.group("solar_roof"):  # Solar canopies over the roof deck: 16 rows, close to the 4,244 m2 that was announced
        for i in range(16):
            x = -98 + i * 10; y0, y1 = -145, -98; q = [(x - 2.8, y0, Z + 2.7), (x + 2.8, y0, Z + 3.5), (x + 2.8, y1, Z + 3.5), (x - 2.8, y1, Z + 2.7)]; m.face("solar", *q); m.face("steel_white", *[(a, b_, c - .12) for a, b_, c in q[::-1]])
            if m.level < 2: [(m.cube("steel_white", x, y, Z, .22, .22, 3.05), m.level == 0 and m.rod("steel_white", (x - 2.7, y, Z + 2.6), (x + 2.7, y, Z + 3.38), .07, 4)) for y in np.arange(y0 + 2, y1, m.pick(7.2, 14.4))]
    with m.group("parking_cores"):  # Stair towers and the curved ramp on the south side
        for x, y, w, d, h, c in ((-55.5, -157, 6, 9, 20, "panel_white"), (-51, -171.6, 7, 4, 17.6, "panel_dark"), (60, -152, 7, 9, 20, "panel_white"), (-104, -146, 6, 8, 18.6, "panel_white"), (76, -92, 6, 6, 18.6, "panel_white"), (138.6, -138, 7, 7, 22, "panel_dark"), (90, -122, 6, 6, 22, "panel_white")): m.cube(c, x, y, 0, w, d, h)
        n = m.pick(40, 18, 8)
        for k in range(4):
            a = np.linspace(math.pi, 2 * math.pi, n); arc = [(-27.5 + 24.6 * math.cos(t), -172 + 9 * math.sin(t), 3.1 * k + 3.1 * i / (n - 1) + .4) for i, t in enumerate(a)]
            for p, q in zip(arc, arc[1:]): m.face("panel_white", (*p[:2], p[2]), (*q[:2], q[2]), (*q[:2], q[2] + 1.6), (*p[:2], p[2] + 1.6)); m.face("deck", (p[0], p[1], p[2] + .5), (q[0], q[1], q[2] + .5), (q[0], -171.6, q[2] + .5), (p[0], -171.6, p[2] + .5))
    with m.group("cafe_rotunda"):  # Round cafe building beside the arrival road
        plan = ccw(SITE["rotunda"]); seg = m.pick(40, 20, 10); c = (56.5, 49.4)
        for z in (5.2, 9.9): m.prism("panel_white", plan, z, z + .7, "deck"); m.slab("panel_white", plan, z=z, down=True); [m.face("glass_clear", (*p, z + .7), (*q, z + .7), (*q, z + 1.8), (*p, z + 1.8)) for p, q in edges(plan)]; m.level == 0 and [m.bar("steel", p, q, .07, z + 1.8, z + 1.86) for p, q in edges(plan)]
        for r0, z0, z1 in ((12.2, 0, 5.2), (11, 5.9, 9.9)): m.lathe("window_glass", [(r0, z0), (r0, z1)], *c, seg, False, top=False); m.level < 2 and [m.cube("steel_white", c[0] + (r0 + .1) * math.cos(t), c[1] + (r0 + .1) * math.sin(t), z0, .16, .16, z1 - z0) for t in np.linspace(0, 2 * math.pi, m.pick(28, 12), endpoint=False)]
        m.lathe("tent_cream", [(9.4, 13.4), (5, 14.4), (.6, 16)], *c, seg, False); m.lathe("tent_cream", [(.6, 13.3), (9.4, 13.3)], *c, seg, False, top=False); m.level < 2 and [m.rod("steel_white", (c[0] + 8.2 * math.cos(t), c[1] + 8.2 * math.sin(t), 10.6), (c[0] + 8.8 * math.cos(t), c[1] + 8.8 * math.sin(t), 13.5), .11, 6) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    with m.group("arrival_canopy"):
        q = ccw(SITE["arrival"]); m.prism("panel_white", q, 6.2, 7, "roof_grey"); m.slab("steel_white", q, z=6.2, down=True); [m.tube("steel_white", x, y, 0, 6.2, .3, 12) for x, y in ((24.5, 5), (26.5, 14), (33.5, 20), (42.5, 21.5))]
if __name__ == "__main__":
    export_landmark(sys.argv[sys.argv.index("--") + 1], "aeon_mall_bsd", build, dict(title="AEON Mall BSD City, Tangerang", style="regional shopping mall opened in 2015, with two parking buildings", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((205, 24, 1.55), (150, 24, 1.55), (330, 28, 1.6), (180, 62, 1.8)), make=Mall, small="keep")
