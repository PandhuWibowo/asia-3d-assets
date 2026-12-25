"""Shopping mall interiors: floors with openings, balconies, escalators, shops with their stock, food stalls, and services.
A floor sits at z = 0. Shops are laid out in rows between a front line and a back line, both traced from a floor plan."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from building import *; from contextlib import contextmanager; from mathutils.geometry import tessellate_polygon
SURFACES.update({
    "floor_cream": ("#ddd3c0", 0, .22, "paving", 9.6), "floor_grey": ("#a9abab", 0, .25, "paving", 9.6), "floor_dark": ("#4b4a49", 0, .35, "paving", 6), "floor_wood": ("#b98a5a", 0, .45, "blocks", 5), "floor_white": ("#e6e5e0", 0, .3, "paving", 7), "carpet_red": ("#7c2326", 0, .95, "stain", 6),
    "white": ("#f0eee9", 0, .5, None, 1), "wall_white": ("#e9e6df", 0, .7, "stain", 10), "ceiling_white": ("#f3f2ee", 0, .8, None, 1), "ceiling_dark": ("#2b2725", 0, .8, None, 1), "panel_brown": ("#5b3f30", 0, .5, "blocks", 5), "slat": ("#b17d4b", 0, .6, None, 1), "slat_dark": ("#2f2622", 0, .6, None, 1), "stone_slate": ("#5a5d60", 0, .8, "blocks", 3),
    "black": ("#1d1d1f", 0, .5, None, 1), "grey": ("#8d9092", 0, .6, None, 1), "steel": ("#b4b8ba", .8, .35, None, 1), "rubber": ("#27282a", 0, .8, None, 1), "glass_clear": ("#cfe4e4", 0, .06, None, 1), "mirror": ("#c3ced2", .9, .08, None, 1), "screen": ("#23344d", 0, .2, None, 1), "stage_white": ("#f7f7f4", 0, .4, None, 1),
    "red": ("#b9272b", 0, .6, None, 1), "orange": ("#dd7324", 0, .6, None, 1), "yellow": ("#e6bd3a", 0, .6, None, 1), "green": ("#4b8f4d", 0, .6, None, 1), "teal": ("#2b8b8d", 0, .6, None, 1), "blue": ("#2f62a3", 0, .6, None, 1), "navy": ("#25324f", 0, .7, None, 1), "purple": ("#6b4a92", 0, .6, None, 1), "pink": ("#dd8fa4", 0, .6, None, 1), "beige": ("#cdb591", 0, .7, None, 1), "brown": ("#6d4a33", 0, .7, None, 1), "denim": ("#4a617f", 0, .8, None, 1), "magenta": ("#b5177b", 0, .5, None, 1),
    "leaf": ("#4c7d3a", 0, .9, None, 1), "blossom": ("#ecb6c4", 0, .9, None, 1), "soil": ("#4a3a2c", 0, 1, None, 1), "paper": ("#f3e6c6", 0, .7, None, 1), "skin_dummy": ("#d9d2c6", 0, .5, None, 1), "led_white": ("#fffaf0", 0, .4, None, 1), "led_warm": ("#ffd9a0", 0, .4, None, 1), "led_cyan": ("#8fe3f2", 0, .4, None, 1),
}); GLOW.update(led_white=4, led_warm=3, led_cyan=3, paper=.8, stage_white=.5, screen=.6); CLEAR.update(glass_clear=.2)
CLOTH = ["navy", "white", "denim", "red", "beige", "black", "pink", "teal", "grey", "yellow", "brown", "green"]; GOODS = ["red", "yellow", "green", "blue", "white", "orange", "teal", "pink", "purple", "beige", "brown", "magenta"]
BALCONY = 1.4  # glass balustrades of this mall are 1.4 m high

class Mall(Build):
    def __init__(self, level): super().__init__(level); self.high = 4.5; self.rng = np.random.default_rng(7)
    @contextmanager
    def at(self, x=0, y=0, z=0, turn=0):
        keep = self.matrix; self.matrix = keep @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z"); yield; self.matrix = keep
    @contextmanager
    def group(self, name): keep, self.part = self.part, name; yield; self.part = keep
    def any(self, names): return names[int(self.rng.integers(len(names)))]
    def cube(self, mat, x, y, z, w, d, h): self.box(mat, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h)
    def tube(self, mat, x, y, z0, z1, r, seg=8, r1=None): self.lathe(mat, [(r, z0), (r if r1 is None else r1, z1)], x, y, self.pick(seg, max(4, seg // 2), 4))
    def slab(self, mat, plan, holes=(), z=0, down=False):
        """Flat surface with openings."""
        loops = [[Vector((*p, z)) for p in q] for q in (plan, *holes)]; v = [p for q in loops for p in q]
        for t in tessellate_polygon(loops):
            n = (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]).z; t = t if (n > 0) != down else t[::-1]; self.face(mat, *[v[i] for i in t])
    def bar(self, mat, p, q, thick, z0, z1):
        """Straight wall between two points of the plan."""
        a, c = Vector(p), Vector(q); L = (c - a).length
        if L < .05: return
        d = (c - a) / L * 1; n = Vector((d.y, -d.x)) * thick / 2; o = [a + n, c + n, c - n, a - n]; self.rings(mat, [[(*k, z) for k in o] for z in (z0, z1)])
    def path(self, mat, line, thick, z0, z1, closed=False):
        for p, q in zip(line, line[1:] + (line[:1] if closed else [])): self.bar(mat, p, q, thick, z0, z1)
    def words(self, mat, words, at, size, turn=0, depth=.08): self.text(mat, words, at, size, turn, depth)

    # Building parts
    def balcony(self, hole, wood=True, gaps=()):
        """Edge of an opening: grooved white fascia, wooden border, glass, steel posts, and a black handrail."""
        plan = hole if sum(p[0] * q[1] - q[0] * p[1] for p, q in edges(hole)) > 0 else hole[::-1]; out = offset(plan, .12)
        with self.group("balconies"):
            for p, q in edges(plan):
                self.face("white", (*q, -1.1), (*p, -1.1), (*p, .12), (*q, .12))
            i, o = offset(plan, 0), offset(plan, .24)
            for k in range(len(i)): j = (k + 1) % len(i); self.face("white", (*i[k], .12), (*o[k], .12), (*o[j], .12), (*i[j], .12)); self.face("white", (*o[k], 0), (*o[j], 0), (*o[j], .12), (*o[k], .12))
            if self.level == 0:
                g = offset(plan, -.015)
                for z in (-.85, -.6, -.35): [self.face("grey", (*g[(k + 1) % len(g)], z), (*g[k], z), (*g[k], z + .035), (*g[(k + 1) % len(g)], z + .035)) for k in range(len(g))]
            for p, q in edges(out):
                if any(math.dist(Vector(p).lerp(Vector(q), .5), g) < 1.9 for g in gaps): continue  # people step off an escalator here
                self.face("glass_clear", (*p, .14), (*q, .14), (*q, BALCONY - .05), (*p, BALCONY - .05)); self.bar("rubber", p, q, .07, BALCONY - .05, BALCONY)
                if self.level == 0:
                    n = max(1, round(math.dist(p, q) / 1.5))
                    for k in range(n): c = Vector(p).lerp(Vector(q), k / n); self.cube("steel", c.x, c.y, .12, .05, .05, BALCONY - .17)
            if wood:
                a, c = offset(plan, .25), offset(plan, 1.35)
                for k in range(len(a)): j = (k + 1) % len(a); self.face("floor_wood", (*a[k], .03), (*c[k], .03), (*c[j], .03), (*a[j], .03))
    def escalator(self, x, y, turn, rise, run=9.8, wide=1.0):
        """Moving stairs that climb towards +X, centred on their run, with white sides, glass, and black handrails."""
        with self.group("escalators"), self.at(x, y, 0, turn):
            h = run / 2; e = 1.6; z = lambda u: rise * max(0, min(1, (u + h) / run)); side = [(-h - e, 0), (-h, 0), (h, rise), (h + e, rise)]
            for s in (-1, 1):
                a, c = s * (wide / 2 + .02), s * (wide / 2 + .26)
                for (u, p), (v, q) in zip(side, side[1:]):
                    top = lambda k: k + .28; low = lambda k: max(0 if k == 0 else k - .75, k - .75) if k else 0.01
                    self.face("white", (u, c, low(p)), (v, c, low(q)), (v, c, top(q)), (u, c, top(p))); self.face("steel", (u, a, top(p)), (v, a, top(q)), (v, c, top(q)), (u, c, top(p))); self.face("white", (u, a, p - .2 if p else 0), (v, a, q - .2 if q else 0), (v, a, top(q)), (u, a, top(p)))
                    m = (a + c) / 2; self.face("glass_clear", (u, m, top(p)), (v, m, top(q)), (v, m, q + .95), (u, m, p + .95))
                    if self.level < 2: self.rings("rubber", [[(u, m - .05, p + .93), (v, m - .05, q + .93), (v, m + .05, q + .93), (u, m + .05, p + .93)], [(u, m - .05, p + 1.01), (v, m - .05, q + 1.01), (v, m + .05, q + 1.01), (u, m + .05, p + 1.01)]])
            w = wide / 2; n = self.pick(round(rise / .2), 8, 1); self.face("white", (-h, -w - .26, 0.01), (h, -w - .26, rise - .75), (h, w + .26, rise - .75), (-h, w + .26, 0.01))
            self.face("steel", (-h - e, -w, .02), (-h, -w, .02), (-h, w, .02), (-h - e, w, .02)); self.face("steel", (h, -w, rise + .015), (h + e, -w, rise + .015), (h + e, w, rise + .015), (h, w, rise + .015))
            for k in range(n):
                u, v, p, q = -h + run * k / n, -h + run * (k + 1) / n, rise * k / n, rise * (k + 1) / n; self.face("grey", (u, -w, p), (u, w, p), (u, w, q), (u, -w, q)); self.face("rubber", (u, -w, q), (v, -w, q), (v, w, q), (u, w, q))
                if self.level == 0: self.face("yellow", (u + .005, -w, q + .004), (u + .04, -w, q + .004), (u + .04, w, q + .004), (u + .005, w, q + .004))
    def pillar(self, x, y, high, size=.8, mat="panel_brown", led=True):
        self.cube(mat, x, y, 0, size, size, high); self.cube("black", x, y, 0, size + .05, size + .05, .15)
        if led and self.level < 2: [self.cube("led_white", x + sx * (size / 2), y + sy * (size / 2), .5, .05 if sx else .08, .05 if sy else .08, high - .8) for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    def lift(self, x, y, turn=0, high=4.5, glass=False):
        with self.at(x, y, 0, turn):
            self.box("glass_clear" if glass else "stone_slate", -1.3, 1.3, 0, 2.4, 0, high); self.box("steel", -.75, .75, -.06, .02, 0, 2.3)
            if self.level < 2: self.box("black", -.012, .012, -.08, -.05, 0, 2.3); self.box("black", 1.0, 1.15, -.05, .01, 1, 1.35); self.box("led_warm", -.25, .25, -.07, .01, 2.42, 2.55)
    def stair(self, x, y, turn=0, rise=5.3):
        """Fire stair in its own shaft, with an exit sign."""
        with self.group("services"), self.at(x, y, 0, turn):
            H = self.high; [self.bar("wall_white", p, q, .15, 0, H) for p, q in (((-1.6, 0), (-1.6, 6)), ((1.6, 0), (1.6, 6)), ((-1.6, 6), (1.6, 6)), ((-.4, 0), (1.6, 0)))]; self.box("grey", -1.5, -.45, -.05, .05, 0, 2.2); self.box("green", -1.4, -.5, -.12, -.06, 2.35, 2.65); self.level < 2 and self.words("sign_white", "EXIT", (-.95, -.14, 2.42), .16, depth=.02); n = self.pick(13, 5, 2)
            for i in range(n): self.box("concrete", -1.5, -.05, 1.2 + i * 3.4 / n, 1.2 + (i + 1) * 3.4 / n, max(0, i * rise / 2 / n - .25), (i + 1) * rise / 2 / n); self.box("concrete", .05, 1.5, 1.2 + i * 3.4 / n, 1.2 + (i + 1) * 3.4 / n, rise - (i + 1) * rise / 2 / n - .25, rise - i * rise / 2 / n, bottom=True)
            self.box("concrete", -1.5, 1.5, 4.6, 5.9, rise / 2 - .25, rise / 2, bottom=True); self.level < 2 and [self.rod("steel", (u, 1.2, a), (u, 4.6, c), .03, 4) for u, a, c in ((-.05, 1.0, rise / 2 + 1), (.05, rise + 1, rise / 2 + 1))]
    # Furniture
    def table(self, x, y, w=.8, d=.8, h=.74, top="white", leg="black"):
        self.cube(top, x, y, h - .04, w, d, .04)
        if self.level < 2: self.cube(leg, x, y, 0, .08, .08, h - .04)
        if self.level == 0: self.cube(leg, x, y, 0, min(w, .5), min(d, .5), .03)
    def chair(self, x, y, turn, mat="white", leg="black"):
        if self.level > 1: return
        with self.at(x, y, 0, turn):
            self.box(mat, -.21, .21, -.21, .21, .42, .46); self.box(mat, -.2, .2, .18, .22, .46, .86)
            if self.level == 0: [self.box(leg, sx * .18 - .015, sx * .18 + .015, sy * .18 - .015, sy * .18 + .015, 0, .42) for sx in (-1, 1) for sy in (-1, 1)]
    def dining(self, x, y, turn=0, seats=4, top="white", chair="black", w=None):
        with self.at(x, y, 0, turn):
            w = w or (1.2 if seats > 2 else .7); self.table(0, 0, w, .75, top=top); n = max(1, seats // 2)
            for i in range(n): u = (i + .5) * w / n - w / 2; self.chair(u, -.62, 180, chair); self.chair(u, .62, 0, chair)
            if self.level == 0 and self.rng.random() < .55: self.tube(self.any(["white", "red", "teal"]), w * .2, .1, .74, .78, .11, 6, .14); self.tube(self.any(["orange", "white", "brown"]), -w * .2, -.12, .74, .87, .035, 6)
    def booth(self, x, y, turn=0, mat="red"):
        with self.at(x, y, 0, turn): self.table(0, 0, .75, 1.3, top="slat"); [(self.cube(mat, s * .75, 0, .12, .5, 1.3, .33), self.cube(mat, s * 1.02, 0, .12, .1, 1.3, .95)) for s in (-1, 1)]
    def bench(self, x, y, turn=0, long=2.4):
        with self.at(x, y, 0, turn):
            self.cube("slat", 0, 0, .38, long, .55, .07)
            if self.level < 2: [self.cube("steel", s * long * .38, 0, 0, .08, .5, .38) for s in (-1, 1)]
    def planter(self, x, y, r=.45, high=1.8, pot="white"):
        self.tube(pot, x, y, 0, .55, r * .75, 10, r); g = self.rng
        if self.level > 1: return self.lathe("leaf", [(r * .5, .55), (r * 1.3, high * .7), (.05, high)], x, y, 5)
        self.tube("soil", x, y, .5, .56, r * .9, 10)
        for k in range(self.pick(14, 6)):
            t = g.uniform(0, 6.3); s = r * g.uniform(.5, 1.5); h = .55 + (high - .55) * g.uniform(.45, 1); u = Vector((math.cos(t), math.sin(t), 0)); w = Vector((-u.y, u.x, 0)) * .13; o = Vector((x, y, .55)); m = o + u * s * .55 + Vector((0, 0, (h - .55) * .7)); self.face("leaf", o - w * .3, o + w * .3, m + w, m - w); self.face("leaf", m - w, m + w, o + u * s + Vector((0, 0, h - .55)))
    def tree(self, x, y, high=4, leaf="leaf", pot=True):
        if pot: self.tube("stone_slate", x, y, 0, .5, .9, 12, 1.0)
        self.tube("brown", x, y, .3, high * .62, .11, 7, .07); g = self.rng
        for k in range(self.pick(9, 4, 1)):
            t = g.uniform(0, 6.3); r = high * g.uniform(.05, .3); s = high * g.uniform(.14, .22); z = high * g.uniform(.6, .95); p = (x + r * math.cos(t), y + r * math.sin(t))
            if self.level == 0: self.rod("brown", (x, y, high * .45), (*p, z), .035, 4)
            self.lathe(leaf, [(s * .5, z - s * .6), (s, z), (s * .75, z + s * .5), (.05, z + s * .8)], *p, self.pick(7, 5, 5), False)
    def bin(self, x, y): self.tube("steel", x, y, 0, .85, .24, 10); self.tube("black", x, y, .85, .9, .25, 10, .18)
    def totem(self, x, y, turn=0, words="i"):
        with self.at(x, y, 0, turn):
            self.box("black", -.5, .5, -.1, .1, 0, 2.2)
            if self.level < 2: self.box("screen", -.42, .42, -.12, -.09, .75, 1.95); self.box("screen", -.42, .42, .09, .12, .75, 1.95); self.words("sign_white", words, (0, -.13, 1.98), .13, depth=.02)
            if self.level == 0: [self.box(self.any(GOODS), u, u + .16, -.13, -.115, v, v + .1) for u in (-.36, -.16, .04, .22) for v in (.85, 1.05, 1.3, 1.5, 1.7)]
    def lantern(self, x, y, z, r=.35, h=.55, mat="red", rope=0):
        self.lathe(mat, [(r * .5, z), (r, z + h * .3), (r, z + h * .7), (r * .5, z + h)], x, y, self.pick(9, 6, 4))
        if self.level == 0: self.tube("black", x, y, z - .05, z, r * .45, 6); self.tube("black", x, y, z + h, z + h + .05, r * .45, 6)
        if rope and self.level < 2: self.cube("black", x, y, z + h, .025, .025, rope)
    def pendant(self, x, y, z, top, mat="black"):
        if self.level > 1: return
        self.lathe(mat, [(.24, z), (.06, z + .24)], x, y, self.pick(8, 5)); self.tube("led_warm", x, y, z - .02, z + .02, .16, 6); self.level == 0 and self.cube("black", x, y, z + .24, .015, .015, top - z - .24)
    def person_dummy(self, x, y, turn=0):
        """Shop-window mannequin with clothes."""
        if self.level > 1: return
        c, t = self.any(CLOTH), self.any(CLOTH)
        with self.at(x, y, 0, turn):
            self.tube("steel", 0, 0, 0, .03, .2, 8); n = self.pick(7, 4)
            for s in (-1, 1): self.lathe(t, [(.055, .04), (.085, .85)], s * .1, 0, n, top=False); self.rod(c, (s * .2, 0, 1.4), (s * .27, -.03, .95), .045, n)
            self.lathe(c, [(.17, .82), (.13, 1.08), (.2, 1.38), (.07, 1.5)], 0, 0, n); self.lathe("skin_dummy", [(.045, 1.48), (.06, 1.56), (.095, 1.66), (.08, 1.76), (.02, 1.81)], 0, 0, n)
    # Stock
    def shelf(self, x, y, turn, long, high=2.1, deep=.4, frame="white", goods=GOODS, tiers=5, step=.38, both=False, fill=.92):
        """Shelving with the goods facing -Y (and +Y when both). Goods are blocks of colour with a front and a top."""
        with self.at(x, y, 0, turn):
            a, c = -long / 2, long / 2; D = deep if both else 0
            if self.level > 1: return self.box(self.any(goods), a, c, -deep, D or .02, 0, high)
            self.box(frame, a, c, -.02, .02, 0, high); self.box(frame, a, c, -deep, D, 0, .12); [self.box(frame, u - .02, u + .02, -deep, D, 0, high) for u in (a, c)]; n = self.pick(tiers, min(3, tiers)); step = self.pick(max(step, .2), max(step * 3, 1.1))
            for s in (-1, 1) if both else (-1,):
                for k in range(n):
                    z = .12 + (high - .15) * k / n; H = (high - .15) / n; k and self.box(frame, *((a, c, -deep, -.02) if s < 0 else (a, c, .02, deep)), z - .025, z); u = a + .04
                    while u < c - .08:
                        w = min(c - .04 - u, step * self.rng.uniform(.6, 1.4)); h = H * self.rng.uniform(.55, .86); m = self.any(goods); y0 = s * (deep - .04)
                        if self.rng.random() < fill: self.face(m, *[(p, y0, q) for p, q in ((u, z), (u + w - .02, z), (u + w - .02, z + h), (u, z + h))][::-s]); self.face(m, (u, y0, z + h), (u + w - .02, y0, z + h), (u + w - .02, s * .03, z + h), (u, s * .03, z + h))
                        u += w
    def rack(self, x, y, turn=0, long=1.5, cloth=CLOTH, high=1.35):
        """Rail of hanging clothes."""
        with self.at(x, y, 0, turn):
            if self.level > 1: return self.cube(self.any(cloth), 0, 0, .3, long, .45, high - .4)
            self.cube("steel", 0, 0, high, long, .04, .04); [self.cube("steel", s * long / 2, 0, 0, .04, .45 if self.level == 0 else .04, high if self.level else .04) for s in (-1, 1)]; self.level == 0 and [self.cube("steel", s * long / 2, 0, 0, .04, .04, high) for s in (-1, 1)]
            n = int(long / self.pick(.15, .45)); m = self.any(cloth)
            for i in range(n):
                if self.rng.random() < .3: m = self.any(cloth)
                h = self.rng.uniform(.6, .95); self.cube(m, -long / 2 + (i + .5) * long / n, 0, high - .05 - h, long / n * .55, .42, h)
    def piles(self, x, y, turn=0, w=1.6, d=.9, goods=CLOTH, top="slat", h=.8):
        """Low display table with folded or stacked goods."""
        with self.at(x, y, 0, turn):
            if self.level > 1: return self.cube(top, 0, 0, 0, w, d, h)
            self.cube(top, 0, 0, h - .05, w, d, .05); self.cube(top, 0, 0, 0, w * .8, d * .7, h - .05); nx, ny = self.pick((int(w / .34), int(d / .4)), (2, 1))
            for i in range(nx):
                for j in range(ny): self.cube(self.any(goods), (i + .5) * w / nx - w / 2, (j + .5) * d / ny - d / 2, h, w / nx * .78, d / ny * .8, self.rng.uniform(.08, .24))
    def counter(self, x, y, turn=0, long=2, mat="white", top="black", till=True, high=1.0):
        with self.at(x, y, 0, turn):
            self.cube(mat, 0, 0, 0, long, .6, high); self.cube(top, 0, 0, high, long + .06, .68, .04)
            if till and self.level < 2: self.cube("black", -long * .25, 0, high + .04, .1, .1, .12); self.cube("screen", -long * .25, -.05, high + .16, .36, .04, .26); self.cube("grey", long * .2, .05, high + .04, .28, .26, .14)
    def case(self, x, y, turn=0, long=1.6, goods=("yellow", "steel", "red"), base="white", deep=.6):
        """Glass display case."""
        with self.at(x, y, 0, turn):
            self.cube(base, 0, 0, 0, long, deep, .62)
            if self.level < 2:
                self.cube("glass_clear", 0, 0, .62, long, deep, .5); self.cube("led_white", 0, -deep / 2 + .05, 1.12, long, .05, .03)
                for i in range(self.pick(int(long / .18), 3)): self.cube(self.any(goods), (i + .5) * .18 - long / 2 if self.level == 0 else (i - 1) * long / 3, self.rng.uniform(-.12, .12), .63, .1, .14, self.rng.uniform(.05, .2))
    def tv(self, x, y, z, turn=0, w=1.3):
        with self.at(x, y, z, turn): self.box("black", -w / 2, w / 2, -.04, .02, 0, w * .58); self.level < 2 and self.box(self.any(["screen", "teal", "blue", "led_cyan", "screen"]), -w / 2 + .03, w / 2 - .03, -.055, -.035, .03, w * .58 - .03)
    def hob(self, x, y, turn=0, long=3):
        """Kitchen line: steel cabinets, hobs, pots, and a hood."""
        with self.at(x, y, 0, turn):
            self.cube("steel", 0, 0, 0, long, .7, .9)
            if self.level < 2:
                self.rects("steel", [(-long / 2, long / 2, -.45, .35, 2.1), (-long / 2 + .3, long / 2 - .3, -.1, .3, 2.6)])
                for i in range(int(long / .7)): u = -long / 2 + .4 + i * .7; self.cube("black", u, 0, .9, .5, .5, .04); self.rng.random() < .7 and self.tube(self.any(["steel", "black", "grey"]), u, 0, .94, .94 + self.rng.uniform(.1, .35), .18, 8)

    # Shops
    def unit(self, plan, front, kind, name, tint, colour="sign_white", open_front=False, floor=None, high=None):
        """One shop. plan: outline; front: its open edge as a line; kind: a method called stock_<kind>."""
        H = high or self.high; k = math.dist(front[0], front[-1]); a, c = Vector(front[0]), Vector(front[-1]); d = (c - a).normalized(); n = Vector((-d.y, d.x)); m = middle(plan)
        if (Vector(m) - a).dot(n) < 0: a, c, d, n = c, a, -d, -n; front = front[::-1]
        turn = math.degrees(math.atan2(d.y, d.x)); o = (a + c) / 2; deep = max((Vector(p) - o).dot(n) for p in plan)
        self.slab(floor or {"cafe": "floor_wood", "food": "floor_dark", "fashion": "floor_white", "book": "floor_wood", "kids": "floor_wood"}.get(kind, "floor_white"), plan, z=.015); base = self.part
        with self.group("shopfronts"):
            gate = max(zip(front, front[1:]), key=lambda e: math.dist(*e)); dense = self.level == 0
            for p, q in zip(front, front[1:]):
                L = math.dist(p, q); P, Q = Vector(p), Vector(q)
                self.bar(tint, p, q, .3, 3, 3.95); self.bar("white", p, q, .22, 3.95, H); self.level < 2 and self.bar("led_white", p, q, .34, 2.96, 3.0)
                if open_front: continue
                g = min(3.4, L * .5) / 2 / L if (p, q) == gate else 0; parts = [(0, .5 - g), (.5 + g, 1)] if g else [(0, 1)]
                for s, t in parts:
                    u, v = P.lerp(Q, s), P.lerp(Q, t); self.face("glass_clear", (*u, .1), (*v, .1), (*v, 2.96), (*u, 2.96)); self.bar("black", u, v, .1, 0, .1)
                    if self.level < 2:
                        w = max(1, round((v - u).length / 1.8))
                        for i in range(w + 1): r = u.lerp(v, i / w); self.cube("black", r.x, r.y, .1, .06, .06, 2.86)
            P, Q = map(Vector, gate); s = min(.5, math.dist(*gate) * .8 / max(1, len(name)) / .72); at = (P + Q) / 2 - n * .19; self.words(colour, name, (at.x, at.y, 3.47 - s * .36), s, math.degrees(math.atan2((Q - P).y, (Q - P).x)))
        self.free = lambda x, y, gap=.5: inside(plan, *(o + d * x + n * y), gap); self.outline = [((Vector(p) - o).dot(d), (Vector(p) - o).dot(n)) for p in plan]; self.front = [tuple(((Vector(p) - o).dot(d), (Vector(p) - o).dot(n)) for p in e) for e in zip(front, front[1:])]; self.reach = (min(p[0] for p in self.outline), max(p[0] for p in self.outline))
        with self.group("stock"), self.at(o.x, o.y, .015, turn): getattr(self, "stock_" + kind)(k, deep, tint)
    def row(self, front, back, shops, wall="wall_white", close=(True, True), back_wall=True, **more):
        """Shops side by side between a front line and a back line. shops: (share of the width, kind, name, colour, lettering, options)."""
        front, back = ([Vector(p) for p in q] for q in (front, back)); length = lambda q: [0] + list(np.cumsum([(b - a).length for a, b in zip(q, q[1:])])); F, G = length(front), length(back)
        def cut(q, s, t0, t1):
            t0, t1 = t0 * s[-1], t1 * s[-1]; pt = lambda t: next(a.lerp(b, (t - u) / (v - u)) for a, b, u, v in zip(q, q[1:], s, s[1:]) if t <= v + 1e-6); return [tuple(pt(t0))] + [tuple(p) for p, t in zip(q, s) if t0 + .3 < t < t1 - .3] + [tuple(pt(t1))]
        total = sum(s[0] for s in shops); t = 0
        for i, (share, kind, name, tint, *rest) in enumerate(shops):
            u = t + share / total; f, g = cut(front, F, t, u), cut(back, G, t, u); plan = f + g[::-1]
            if sum(p[0] * q[1] - q[0] * p[1] for p, q in edges(plan)) < 0: plan = plan[::-1]
            with self.group("walls"):
                if i or close[0]: self.bar(wall, f[0], g[0], .15, 0, self.high)
                if i == len(shops) - 1 and close[1]: self.bar(wall, f[-1], g[-1], .15, 0, self.high)
                for q in ([(f[0], g[0])] if i == 0 and close[0] else []) + ([(f[-1], g[-1])] if i == len(shops) - 1 and close[1] else []):  # posters on the end walls
                    a, c = map(Vector, q); L = (c - a).length
                    if self.level < 2:
                        for v in np.arange(1.4, L - 1.6, 3.2): e, h = a.lerp(c, v / L), a.lerp(c, (v + 1.5) / L); self.bar("black", e, h, .2, .7, 2.9); w = (h - e) * .04; self.bar(self.any(GOODS), e + w, h - w, .23, .77, 2.1); self.bar(self.any(["white", "beige", "yellow"]), e + w, h - w, .23, 2.1, 2.83)
                if back_wall: self.path(wall, g, .15, 0, self.high)
                for p in ([f[0]] + ([f[-1]] if i == len(shops) - 1 else [])): self.cube("panel_brown", *p, 0, .55, .55, self.high)
            keep = dict(more); rest and keep.update(colour=rest[0]); len(rest) > 1 and keep.update(rest[1]); self.unit(plan, f, kind, name, tint, **keep); t = u
    def spread(self, w, d, dx, dy, y0=1.8, y1=1.0, gap=.8):
        """Grid of free places inside the current shop."""
        a, c = self.reach; nx, ny = int((c - a - 1.2) / dx), int((d - y0 - y1) / dy); return [(x, y) for j in range(max(0, ny)) for i in range(max(0, nx)) for x, y in [((a + c) / 2 + (i - (nx - 1) / 2) * dx, y0 + (j + .5) * dy)] if self.free(x, y, gap)]
    def lining(self, w, d, make, step=1.8):
        """Calls make(x, y, turn, length) along every wall of the current shop."""
        for p, q in edges(self.outline, 1.6):
            P, Q = Vector(p), Vector(q); L = (Q - P).length; e = (Q - P) / L; n = Vector((-e.y, e.x)); n = n if self.free(*((P + Q) / 2 + n * .3), .05) else -n
            if any(max(abs((Vector(k) - Vector(f)).cross((Vector(g) - Vector(f)).normalized())) for k in (p, q)) < .4 for f, g in self.front): continue
            m = max(1, int((L - .9) / step))
            for i in range(m):
                c = P + e * (.45 + (i + .5) * (L - .9) / m) + n * .17
                if all(self.free(*(c + n * .6 + e * s * step * .45), .05) for s in (-1, 1)): make(c.x, c.y, math.degrees(math.atan2(n.x, -n.y)), min(step, (L - .9) / m) - .05)
    def window(self, w):
        for s in (-1, 1):
            for x in np.arange(2.3, w / 2 - .6, 1.0): self.free(s * x, .8, .3) and self.person_dummy(s * x, .8, self.rng.uniform(-20, 20))
    def stock_fashion(self, w, d, tint):
        pal = [self.any(CLOTH) for _ in range(6)]; self.window(w); self.lining(w, d, lambda x, y, t, L: self.rng.random() < .6 and self.rack_wall(x, y, t, L, pal) or self.shelf(x, y, t, L, 2.2, .38, "white", pal, 5, .32))
        for i, (x, y) in enumerate(self.spread(w, d, 2.5, 1.9, 2.0, 2.6)): self.piles(x, y, 0, goods=pal) if i % 3 == 0 else self.rack(x, y, 0, 1.6, pal)
        self.till(w, d, tint)
    def rack_wall(self, x, y, t, L, pal):
        with self.at(x, y, 0, t): self.box("slat", -L / 2, L / 2, -.03, 0, 0, 2.3); self.rack(0, -.3, 0, L - .1, pal, 1.9); self.rack(0, -.3, 0, L - .1, pal, .95) if self.level == 0 else None
        return True
    def till(self, w, d, tint):
        y = d - 1.7
        if self.free(0, y, .8): self.counter(0, y, 0, min(3, w * .4), tint)
    def stock_shoes(self, w, d, tint):
        self.window(w * .7); self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .3, "slat", ["black", "brown", "white", "red", "beige", "navy"], 7, .28, fill=.95))
        for i, (x, y) in enumerate(self.spread(w, d, 2.4, 2.2, 2, 2.4)): self.bench(x, y, 0, 1.4) if i % 2 else self.piles(x, y, 0, 1.4, .8, ["black", "brown", "beige", "red", "white"], "white", .6)
        self.till(w, d, tint)
    def stock_bags(self, w, d, tint):
        pal = ["brown", "black", "beige", "red", "navy", "pink"]; self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.3, .35, "white", pal, 4, .42, fill=.85)); [self.piles(x, y, 0, 1.5, .7, pal, "white", .75) for x, y in self.spread(w, d, 2.5, 2, 1.6, 2.4)]; self.till(w, d, tint)
    def stock_gems(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .3, "slat", ["steel", "yellow", "black", "white"], 5, .3, fill=.7)); [self.case(x, y, 0, 1.8) for x, y in self.spread(w, d, 2.4, 1.7, 1.0, 1.6)]; self.till(w, d, tint)
    def stock_beauty(self, w, d, tint):
        pal = ["pink", "white", "magenta", "beige", "teal", "yellow", "purple"]; self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .32, "white", pal, 7, .2)); [self.shelf(x, y, 0, 1.7, 1.4, .4, "white", pal, 4, .2, both=True) for x, y in self.spread(w, d, 2.6, 2, 1.6, 2.4)]; self.till(w, d, tint)
    def stock_market(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .4, "white", GOODS, 5, .3)); [self.shelf(x, y, 90, 2.2, 1.6, .42, "white", GOODS, 4, .3, both=True) for x, y in self.spread(w, d, 2.0, 2.5, 1.8, 2.4)]; self.till(w, d, tint)
    def stock_book(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.3, .3, "slat", GOODS, 6, .12)); [self.shelf(x, y, 0, 2, 1.5, .32, "slat", GOODS, 4, .12, both=True) if i % 3 else self.piles(x, y, 0, 1.8, .9, GOODS) for i, (x, y) in enumerate(self.spread(w, d, 3, 1.9, 2, 2.4))]; self.till(w, d, tint)
    def stock_toys(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .45, self.any(["yellow", "blue", "white"]), GOODS, 4, .4)); [self.shelf(x, y, 0, 1.8, 1.3, .45, "white", GOODS, 3, .35, both=True) for x, y in self.spread(w, d, 2.9, 2.2, 1.8, 2.4)]; self.till(w, d, tint)
    def stock_kids(self, w, d, tint):
        """Children's clothes with a play corner."""
        self.stock_fashion(w, d, tint)
        if self.free(-w * .25, 1.8, 1): [self.cube(self.any(GOODS), -w * .25 + i * .5, 1.5 + (i % 2) * .4, 0, .4, .4, .4) for i in range(-1, 2)]
    def stock_tech(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.wall_tv(x, y, t, L))
        for x, y in self.spread(w, d, 2.6, 1.9, 1.6, 2.4):
            self.table(x, y, 1.8, .8, .85, "slat", "white")
            if self.level < 2:
                for i in range(self.pick(5, 2)): self.cube("black", x - .7 + i * .35, y, .85, .2, .14, .03); self.cube("screen", x - .7 + i * .35, y + .08, .88, .2, .02, .13)
        self.till(w, d, tint)
    def wall_tv(self, x, y, t, L):
        with self.at(x, y, 0, t): self.box("black", -L / 2, L / 2, -.03, 0, 0, 2.6); self.tv(0, -.06, 1.35, 0, min(1.5, L * .85)); self.cube("white", 0, -.25, 0, L * .9, .4, .5); self.level < 2 and self.cube("grey", 0, -.25, .5, L * .5, .25, .3)
    def stock_optic(self, w, d, tint): self.stock_gems(w, d, tint)
    def stock_sport(self, w, d, tint):
        self.stock_shoes(w, d, tint) if self.rng.random() < .4 else self.stock_fashion(w, d, tint)
        if self.level < 2: [self.lathe(self.any(["orange", "white", "yellow"]), [(.04, .9), (.12, 1.0), (.04, 1.14)], x, 1.2, 7) for x in np.arange(-w / 2 + 1, -1.9, .3)[:8]]
    def bicycle(self, x, y, turn=0, mat="red"):
        with self.at(x, y, 0, turn):
            for u in (-.52, .52):
                n = self.pick(14, 8, 5); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
                for p, q in zip(a, np.roll(a, -1)): self.rod("rubber", (u + .33 * math.cos(p), 0, .35 + .33 * math.sin(p)), (u + .33 * math.cos(q), 0, .35 + .33 * math.sin(q)), .02, 3)
                self.level == 0 and [self.rod("steel", (u, 0, .35), (u + .32 * math.cos(t), 0, .35 + .32 * math.sin(t)), .004, 3) for t in a[::2]]
            for p, q in (((-.52, .35), (-.12, .85)), ((-.52, .35), (-.02, .33)), ((-.02, .33), (-.16, .95)), ((-.02, .33), (.38, .85)), ((-.12, .82), (.38, .85)), ((.52, .35), (.36, .98))): self.rod(mat, (p[0], 0, p[1]), (q[0], 0, q[1]), .022, 4)
            self.cube("black", -.17, 0, .95, .26, .13, .05); self.rod("black", (.36, -.25, 1), (.36, .25, 1), .016, 4)
    def stock_bikes(self, w, d, tint): self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .35, "black", ["black", "red", "yellow", "grey"], 4, .4, fill=.8)); [self.bicycle(x, y, 25, self.any(["red", "teal", "yellow", "white", "black"])) for x, y in self.spread(w, d, 1.9, 1.4, 1.4, 2.4)]; self.till(w, d, tint)
    def sofa(self, x, y, turn=0, w=2, mat="grey"):
        with self.at(x, y, 0, turn): self.cube(mat, 0, 0, .1, w, .85, .32); self.cube(mat, 0, .36, .42, w, .16, .42); [self.cube(mat, s * (w / 2 - .09), 0, .42, .18, .85, .2) for s in (-1, 1)]; self.level < 2 and [self.cube(self.any(["orange", "teal", "white", "yellow"]), s * w * .25, .18, .42, .4, .14, .34) for s in (-1, 1)]
    def bed(self, x, y, turn=0):
        with self.at(x, y, 0, turn): self.cube("slat", 0, 0, .1, 1.7, 2.1, .25); self.cube("white", 0, 0, .35, 1.6, 2, .22); self.cube(self.any(["navy", "teal", "beige", "grey"]), 0, -.4, .57, 1.64, 1.2, .05); self.cube("slat", 0, 1.05, .1, 1.7, .08, 1.0); self.level < 2 and [self.cube("white", s * .4, .72, .57, .6, .36, .12) for s in (-1, 1)]
    def stock_home(self, w, d, tint):
        self.lining(w, d, lambda x, y, t, L: self.shelf(x, y, t, L, 2.2, .42, "slat", ["white", "beige", "teal", "brown", "grey", "yellow"], 4, .4, fill=.8))
        for i, (x, y) in enumerate(self.spread(w, d, 3.2, 3.0, 1.6, 2.4)): (self.sofa, self.bed)[i % 2](x, y, 0) if i % 3 < 2 else self.dining(x, y, 0, 4, "slat", "beige")
        self.till(w, d, tint)
    def stock_salon(self, w, d, tint):
        def seat(x, y, t, L):
            with self.at(x, y, 0, t): self.box("mirror", -.5, .5, -.05, 0, .8, 2.1); self.cube("slat", 0, -.18, .72, 1.1, .32, .05); self.cube("black", 0, -1, .3, .55, .5, .18); self.cube("black", 0, -1.25, .48, .55, .08, .55); self.level < 2 and self.tube("steel", 0, -1, 0, .3, .06, 6)
        self.lining(w, d, seat, 1.7); self.counter(0, 1.8, 0, min(2.2, w * .4), tint)
    def stock_bank(self, w, d, tint):
        for i in range(int((w - 1) / 1.7)): x = (i + .5) * 1.7 - (w - 1) / 2; self.free(x, d * .62, .3) and (self.counter(x, d * .62, 0, 1.6, tint), self.level < 2 and self.box("glass_clear", x - .75, x + .75, d * .62 - .03, d * .62, 1.05, 1.9), self.chair(x, d * .62 + .9, 180, "black"))
        [self.chair(x, y, 180, tint) for x, y in self.spread(w, d * .62, .75, 1.2, 1.4, 1.2)]
    def espresso(self, x, y, z):
        if self.level < 2: self.cube("steel", x, y, z, .8, .5, .45); self.cube("black", x, y - .05, z + .08, .6, .42, .14); [self.tube("white", x - .3 + i * .15, y, z + .45, z + .53, .045, 5) for i in range(self.pick(5, 0))]; self.tube("black", x + .65, y, z, z + .5, .11, 6, .14)
    def stock_cafe(self, w, d, tint):
        y = d - 2.1; L = min(w - 1.4, 5.5); self.counter(0, y, 0, L, "slat", "white"); self.espresso(L * .3, y, 1.04); self.case(-L * .28, y - .62, 0, 1.6, ["orange", "brown", "yellow", "pink", "beige"], "slat", .5)
        self.box("stone_slate", -L / 2, L / 2, d - .28, d - .18, 0, 3); self.shelf(0, d - .3, 0, L, 1.0, .4, "slat", ["white", "beige", "brown"], 2, .3)
        for i in range(3): self.tv(-L / 3 + i * L / 3, d - .32, 1.9, 0, L / 3.4) if self.level < 2 else 0
        [self.pendant(x, y - .2, 2.2, 3.4, self.any(["black", "yellow", "white"])) for x in np.arange(-L / 2 + .5, L / 2, 1.1)]
        for x, q in self.spread(w, d - 2.5, 1.7, 1.9, 1.0, .6): self.dining(x, q, 90 if self.rng.random() < .3 else 0, 2, "slat", self.any(["black", "beige", tint]), .7)
        [self.planter(s * (w / 2 - .7), .8, .3, 1.5) for s in (-1, 1) if self.free(s * (w / 2 - .7), .8, .4)]
    def stock_food(self, w, d, tint):
        """Restaurant: open kitchen at the back, a pass, booths, tables, and hanging lamps."""
        k = min(3.2, d * .3); y = d - k; L = w - 1.2; self.box("stone_slate", -L / 2 + 1, L / 2, y - .2, y, 0, 1.1); self.box("slat", -L / 2 + 1, L / 2, y - .32, y + .1, 1.1, 1.16); self.hob(.5, d - .65, 0, max(1.5, L - 2))
        if self.level < 2: [self.lantern(x, y - .1, 2.2, .2, .34, "red" if tint in ("red", "black") else "paper", .8) for x in np.arange(-L / 2 + 1.6, L / 2, 1.2)]
        for i, (x, q) in enumerate(self.spread(w, d - k, 2.3, 2.1, 1.2, .5)):
            self.booth(x, q, 0, tint) if abs(x) > w / 2 - 2.6 else self.dining(x, q, 0, 4, "slat", self.any(["black", "brown"]), 1.2)
            i % 2 == 0 and self.pendant(x, q, 1.95, 3.4, "slat_dark")
        for s in (-1, 1): self.free(s * (w / 2 - .5), 1, .2) and self.slats(s * (w / 2 - .4), .25, 0, .7, 0, 2.9)
    def slats(self, x, y, turn, long, z0, z1, mat="slat", gap=.16):
        """Upright timber battens."""
        with self.at(x, y, 0, turn):
            if self.level > 1: return self.cube(mat, 0, 0, z0, long, .05, z1 - z0)
            n = max(2, int(long / self.pick(gap, gap * 2.5))); [self.cube(mat, (i + .5) * long / n - long / 2, 0, z0, .05, .07, z1 - z0) for i in range(n)]
    def stock_play(self, w, d, tint):
        """Indoor playground."""
        for x, y in self.spread(w, d, 3.6, 3.6, 1.5, 1.2, 1.7):
            q = self.rng.random()
            if q < .4:
                [self.tube(self.any(GOODS), x + sx, y + sy, 0, 2.4, .06, 6) for sx in (-1, 1) for sy in (-1, 1)]; self.cube(self.any(GOODS), x, y, 1.1, 2, 2, .08); self.cube(self.any(GOODS), x, y, 2.4, 2.2, 2.2, .1); c = self.any(GOODS); self.face(c, (x - .35, y - 1, 1.15), (x - .35, y - 2.2, .1), (x + .35, y - 2.2, .1), (x + .35, y - 1, 1.15))
            elif q < .7:
                self.path("blue", [(x - 1.4, y - 1.4), (x + 1.4, y - 1.4), (x + 1.4, y + 1.4), (x - 1.4, y + 1.4)], .2, 0, .5, True)
                for _ in range(self.pick(45, 10, 0)): self.lathe(self.any(GOODS), [(.05, .1), (.1, .2), (.03, .3)], x + self.rng.uniform(-1.2, 1.2), y + self.rng.uniform(-1.2, 1.2), 5)
            else: self.lathe(self.any(GOODS), [(1.2, 0), (1.2, .25)], x, y, self.pick(16, 8, 5)); [self.tube(self.any(GOODS), x + .8 * math.cos(t), y + .8 * math.sin(t), .25, .9, .18, 7) for t in np.linspace(0, 6.28, 6)[:5]]
        self.counter(-w * .3, 1.4, 0, 1.6, tint)
    def stock_room(self, w, d, tint): pass
    def stall(self, x, y, turn, w, name, tint, colour="sign_white", d=3, wood=True, top=2.9):
        """Food-court stall: counter with a warmer, menu screens, a kitchen, a canopy, and a sign."""
        with self.group("stalls"), self.at(x, y, 0, turn):
            self.box("slat" if wood else tint, -w / 2, w / 2, 0, .5, 0, 1.0); self.box("steel", -w / 2, w / 2, -.12, .55, 1.0, 1.04); self.box(tint, -w / 2, w / 2, -.35, .12, top - .55, top + .25, bottom=True); self.box("wall_white" if not wood else "slat_dark", -w / 2, w / 2, d - .1, d, 0, top + .25)
            [self.box("slat_dark" if wood else "white", s * w / 2 - .06, s * w / 2 + .06, -.05, d, 0, top - .56) for s in (-1, 1)]; self.hob(0, d - .5, 0, w - .6); s = min(.42, w * .85 / max(1, len(name)) / .72)
            self.words(colour, name, (0, -.39, top - .15 - s * .36), s)
            if self.level < 2:
                for i in range(int(w / 1.2)): self.tv((i + .5) * 1.2 - int(w / 1.2) * .6, .2, 1.75, 0, 1.05)
                self.cube("glass_clear", -w * .2, .25, 1.04, w * .4, .4, .35); self.cube("screen", w * .3, .2, 1.04, .3, .05, .28)
                for i in range(self.pick(int(w * .4 / .25), 2)): self.tube(self.any(["orange", "brown", "green", "red", "yellow"]), -w * .4 + .15 + i * .25, .25, 1.04, 1.12, .1, 6)
                self.box("led_warm", -w / 2 + .1, w / 2 - .1, -.3, -.24, top - .59, top - .56, bottom=True)
    def toilets(self, x, y, turn, w=11, d=8, stalls=5):
        """Women's and men's toilets with cubicles, basins, and mirrors."""
        with self.group("services"), self.at(x, y, 0, turn):
            self.slab("tiles_grey", [(-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d)], z=.02); H = self.high; [self.bar("wall_white", p, q, .15, 0, H) for p, q in (((-w / 2, 0), (-w / 2, d)), ((w / 2, 0), (w / 2, d)), ((-w / 2, d), (w / 2, d)), ((0, 1.4), (0, d)), ((-w / 2 + 1.6, 0), (w / 2 - 1.6, 0)))]; self.slats(0, -.12, 0, w - 3.4, 0, 3, "slat", .2)
            for s, words, c in ((-1, "W", "red"), (1, "M", "blue")):
                self.words(c, words, (s * (w / 2 - .8), -.1, 2.4), .5); half = w / 2 - .4; n = max(2, int(half / 1.05))
                for i in range(n + 1): u = s * (.2 + half * i / n); self.level < 2 and self.box("teal" if s > 0 else "pink", u - .02, u + .02, d - 1.6, d - .1, .1, 2.1)
                for i in range(n):
                    u = s * (.2 + half * (i + .5) / n)
                    if self.level < 2: self.box("white", u - .38, u + .3, d - 1.62, d - 1.58, .1, 2.1); self.tube("white", u, d - .62, 0, .42, .15, 8, .2); self.cube("white", u, d - .28, .4, .38, .18, .4)
                self.box("stone_slate", *(sorted((s * .1, s * (.1 + half * .8)))), 1.5, 2.05, .7, .85); self.box("mirror", *(sorted((s * .2, s * half * .8))), 1.44, 1.48, 1.05, 2)
                for i in range(int(half * .8 / .9)): self.tube("white", s * (.6 + i * .9), 1.8, .85, .9, .17, 8, .2); self.level == 0 and self.cube("steel", s * (.6 + i * .9), 1.6, .85, .04, .04, .22)
    def atm(self, x, y, turn=0, mat="blue"):
        with self.at(x, y, 0, turn): self.box(mat, -.45, .45, 0, .7, 0, 2.2); self.level < 2 and (self.box("grey", -.32, .32, -.05, .02, .7, 1.7), self.box("screen", -.2, .2, -.07, -.04, 1.2, 1.5), self.box("black", -.2, .2, -.16, -.04, .95, 1.0))
    def ribbon(self, x, y, z, long, mat):
        n = self.pick(14, 6, 2); p = [(x + long * i / n, y + .5 * math.sin(i * 1.3), z + .5 * math.sin(i * .9)) for i in range(n + 1)]; [self.face(mat, a, c, (c[0], c[1] + .3, c[2] + .1), (a[0], a[1] + .3, a[2] + .1)) for a, c in zip(p, p[1:])]
