"""Gedung Sate, Bandung: arcaded wings, shingled hip roofs, and the tower with its skewer-like pinnacle."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
W, D = 55.4, 19.4  # half length and half depth of the main block
def bays(length, n, w, v0, v1, arched): g = length / n; return [((i + .5) * g - w / 2, (i + .5) * g + w / 2, v0, v1, arched) for i in range(n)]
def crest(b, a, c, z):
    """Row of small loops along a roof ridge."""
    if b.level: b.box("wood_dark", *sorted((a[0], c[0] + (.2 if a[0] == c[0] else 0))), *sorted((a[1], c[1] + (.2 if a[1] == c[1] else 0))), z - .1, z + .25); return
    A, C = Vector((*a, z)), Vector((*c, z)); L = (C - A).length; d = (C - A) / L; n = int(L / .85)
    for i in range(n):
        o = A + d * (i + .5) * L / n; p = [o + d * (.36 * math.cos(t)) + Vector((0, 0, .1 + .62 * math.sin(t))) for t in np.linspace(0, math.pi, 6)]
        for q, r in zip(p, p[1:]): b.rod("wood_dark", q, r, .07, 4)
def two_floors(b, p, q, n):
    """Ground-floor arcade, string course, and first-floor windows with small columns between them."""
    L = math.dist(p, q); d = (Vector((*q, 0)) - Vector((*p, 0))) / L; o = Vector((d.y, -d.x, 0)); at = lambda u, w: Vector((*p, 0)) + d * u + o * w
    b.wall("stone_dark", p, q, 0, .7); b.wall("plaster_white", p, q, .7, 5.9, bays(L, n, 2.5, .15, 4.0, True), 1.0, "window_glass", (3, 3)); b.wall("plaster_white", p, q, 5.9, 10.7, bays(L, n, 1.9, 1.25, 3.9, False), .45, "window_glass", (3, 1), sill="stone_dark")
    if b.level < 2:
        s = at(0, .22); e = at(L, .22); b.face("plaster_white", (*at(0, .22)[:2], 5.75), (*at(L, .22)[:2], 5.75), (*at(L, .22)[:2], 6.1), (*at(0, .22)[:2], 6.1)); b.face("plaster_white", (*s[:2], 6.1), (*e[:2], 6.1), (*at(L, 0)[:2], 6.1), (*at(0, 0)[:2], 6.1)); b.face("recess", (*at(0, 0)[:2], 5.75), (*at(L, 0)[:2], 5.75), (*e[:2], 5.75), (*s[:2], 5.75))
    if b.level == 0:
        for i in range(n):
            for k in (-1.38, 1.38):
                c = at((i + .5) * L / n + k, .13); b.lathe("plaster_white", [(.17, 6.1), (.13, 6.4), (.12, 9.3), (.2, 9.55), (.2, 9.75)], c.x, c.y, 8)
                c = at((i + .5) * L / n + k * 1.13, .1); b.lathe("stone_dark", [(.2, .7), (.17, 1), (.16, 3), (.24, 3.25)], c.x, c.y, 8)
def build(b):
    b.part = "main_block"; n = 10; f = 11.0
    for s in (0, 1):
        a, c = ((-W, -f) if s == 0 else (f, W)); two_floors(b, (a, -D), (c, -D), n)
        a, c = ((-19.5, -W) if s == 0 else (W, 19.5)); two_floors(b, (a, D), (c, D), 8)
    two_floors(b, (W, -D), (W, D), 8); two_floors(b, (-W, D), (-W, -D), 8); b.wall("plaster_white", (-f, -D), (f, -D), 0, 10.7); b.face("recess", (-W, -D, 10.7), (W, -D, 10.7), (W, D, 10.7), (-W, D, 10.7))
    b.part = "upper_floor"; u, v = 49.0, 12.6
    for p, q, n in (((-u, -v), (-10.2, -v), 7), ((10.2, -v), (u, -v), 7), ((u, -v), (u, v), 4), ((u, v), (-u, v), 17), ((-u, v), (-u, -v), 4)):
        L = math.dist(p, q); g = L / n; b.wall("plaster_white", p, q, 13.2, 18.4, [((i + .5) * g + k * .95 - .36, (i + .5) * g + k * .95 + .36, 1.7, 4.2, False) for i in range(n) for k in (-1, 0, 1)] if b.level < 2 else [(g, L - g, 1.7, 4.2, False)], .35, "window_glass", (0, 1))
    b.part = "roofs"
    b.rects("wood_dark", [(-W - 2.4, W + 2.4, -D - 2.4, D + 2.4, 10.55), (-W - 2.4, W + 2.4, -D - 2.4, D + 2.4, 10.85)], top=False, bottom=True); b.rects("shingles", [(-W - 2.4, W + 2.4, -D - 2.4, D + 2.4, 10.85), (-W + .5, W - .5, -D + .6, D - .6, 12.2), (-u, u, -v, v, 14.5)], top=False)
    r = b.hip_roof("shingles", -u, u, -v, v, 18.4, 23.2, 2.1); crest(b, (r[0], 0), (-9, 0), 23.2); crest(b, (9, 0), (r[1], 0), 23.2)
    if b.level == 0:
        for x0, x1 in ((-W, -f), (f, W)):
            for x in np.arange(x0 - 2, x1 + 2, .9): b.box("wood_dark", x - .06, x + .06, -D - 2.3, -D, 10.35, 10.55, bottom=True)
        for x in np.arange(-W - 2, W + 2, .9):
            if abs(x) > 19.6: b.box("wood_dark", x - .06, x + .06, D, D + 2.3, 10.35, 10.55, bottom=True)
        for y in np.arange(-D, D, .9):
            for s in (-1, 1): b.box("wood_dark", *sorted((s * W, s * (W + 2.3))), y - .06, y + .06, 10.35, 10.55, bottom=True)
    b.part = "rear_hall"; x, y0, y1 = 19.4, D, 53.4
    b.box("stone_dark", -x - .3, x + .3, y0, y1 + .3, 0, 1.6); b.wall("plaster_white", (x, y1), (-x, y1), 1.6, 11.6, [((2 * x - 5 * 6.2) / 2 + i * 6.2 + .55, (2 * x - 5 * 6.2) / 2 + (i + 1) * 6.2 - .55, .3, 7.4, True) for i in range(5)], 1.8, "window_glass", (3, 4))
    for p, q in (((x, y0), (x, y1)), ((-x, y1), (-x, y0))): b.wall("plaster_white", p, q, 1.6, 11.6, bays(y1 - y0, 6, 2.2, 2.2, 6.4, False), .5, "window_glass", (2, 3), sill="stone_dark")
    if b.level < 2:
        for i in range(6): c = -x + (2 * x - 31) / 2 + i * 6.2; b.lathe("plaster_white", [(.62, 1.6), (.62, 2.1), (.42, 2.3), (.38, 5.9), (.66, 6.3), (.66, 6.7)], c, y1 + .1, b.pick(16, 8))
        for s in (-1, 1): b.rects("plaster_white", [(s * x - 1.5, s * x + 1.5, y1 - 1.6, y1 + .5, z) for z in (1.6, 8.2)]); b.rects("plaster_white", [(s * x - k, s * x + k, y1 - 1.3 - (k - 1.5), y1 + .4 + (k - 1.5), z) for k, z in ((1.8, 8.2), (1.8, 8.6), (1.4, 8.7), (1.4, 10.6), (1.9, 10.9), (1.9, 11.3))])
    r = b.hip_roof("shingles", -x, x, y0 - 4, y1, 11.6, 19.6, 2.6); crest(b, (r[0], (r[2] + r[3]) / 2), (r[1] + .01, (r[2] + r[3]) / 2), 19.6)
    b.part = "porch"
    b.box("stone_dark", -12, 12, -29.6, -D, 0, .9)
    if b.level < 2:
        for i in range(5): b.box("stone_dark", -6, 6, -30 - .4 * (4 - i), -29.6, 0, .18 * (i + 1))
    b.wall("plaster_white", (-10.6, -28), (10.6, -28), .9, 5.8, [(1.6, 3.2, 1.2, 3.4, False), (5.2, 8.0, 0, 4.1, True), (9.2, 12.0, 0, 4.1, True), (13.2, 16.0, 0, 4.1, True), (18.0, 19.6, 1.2, 3.4, False)], .9, "window_glass", (3, 3))
    for p, q in (((10.6, -28), (10.6, -D)), ((-10.6, -D), (-10.6, -28))): b.wall("plaster_white", p, q, .9, 5.8, bays(28 - D, 2, 2.2, 0, 3.9, True), .7, "window_glass", (2, 3))
    b.hip_roof("shingles", -10.6, 10.6, -28, -14, 5.8, 10.4, 2.8)
    b.part = "tower"; t = 10.2; y0, y1 = -D - .9, .5; c = (y0 + y1) / 2
    b.box("plaster_white", -t, t, y0, y1, 5, 24.2); b.rects("plaster_white", [(-t - k, t + k, y0 - k, y1 + k, z) for k, z in ((0, 23.4), (.45, 23.8), (.45, 24.3))]); at = [(-t, y0), (t, y0), (t, y1), (-t, y1)]
    for p, q in zip(at, at[1:] + at[:1]):
        A, d = Vector((*p, 0)), Vector((*q, 0)) - Vector((*p, 0)); L = d.length; d /= L; o = Vector((d.y, -d.x, 0)) * -.2
        lo, hi = A + o, A + o + d * L; b.box("plaster_white", *sorted((lo.x - .15, hi.x + .15)), *sorted((lo.y - .15, hi.y + .15)), 25.15, 25.4, bottom=True)
        for i in range(b.pick(26, 13, 0)): e = lo + d * (i + .5) * L / b.pick(26, 13); b.lathe("plaster_white", [(.16, 24.3), (.24, 24.6), (.13, 25), (.16, 25.15)], e.x, e.y, b.pick(8, 4))
        b.box("plaster_white", p[0] - .7, p[0] + .7, p[1] - .7, p[1] + .7, 24.2, 25.8); b.lathe("plaster_white", [(.35, 25.8), (.5, 26.2), (.3, 26.6), (0.02, 26.9)], *p, b.pick(12, 8, 4))
    # Dark temple-like bay window on the tower front.
    w = 3.0; f = y0 - .9
    b.wall("stone_dark", (-w, f), (w, f), 11, 18.2, [(.55 + i * 1.75, 1.95 + i * 1.75, 1.6, 6.2, False) for i in range(3)], .4, "window_glass", (1, 4))
    for s in (-1, 1): b.face("stone_dark", *[(s * w, y, z) for y, z in ((f, 11), (y0, 11), (y0, 18.2), (f, 18.2))][::s])
    b.rects("stone_dark", [(-w - .35, w + .35, f - .35, y0, 10.4), (-w - .35, w + .35, f - .35, y0, 11)], bottom=True); k = b.pick(8, 5, 1)
    if k > 1: b.rects("stone_dark", [q for i in range(k) for q in ((-(w + .4) * (1 - i / k), (w + .4) * (1 - i / k), f - .4 * (1 - i / k), y0, 18.2 + 4.2 * i / k), (-(w + .4) * (1 - i / k), (w + .4) * (1 - i / k), f - .4 * (1 - i / k), y0, 18.2 + 4.2 * (i + .8) / k))], bottom=True)
    else: b.rects("stone_dark", [(-w, w, f, y0, 18.2), (-.1, .1, y0 - .1, y0, 22.4)])
    for i in (-1, 1):
        for s in (-1, 1): b.box("window_glass", i * 6.6 - .5, i * 6.6 + .5, y0 - .03 if s < 0 else y1, y0 if s < 0 else y1 + .03, 19.5, 21.6)
    b.part = "pavilion"; g = 5.9; q = [(-g, c - g), (g, c - g), (g, c + g), (-g, c + g)]
    for p, r in zip(q, q[1:] + q[:1]): b.wall("plaster_white", p, r, 24.2, 29, bays(2 * g, 5, 1.55, 1.7, 4.0, False), .5, "window_glass", (1, 1), sill="plaster_white")
    sq = lambda k, z: (-k, k, c - k, c + k, z)
    for k0, k1, k2, z0, z1 in ((8.7, 6.9, 5.2, 28.7, 31.4), (6.1, 4.9, 3.6, 32.1, 34.0), (4.1, 2.2, .35, 34.7, 38.2)):
        b.rects("wood_dark", [sq(k0, z0 - .3), sq(k0, z0)], top=False, bottom=True); b.rects("shingles", [sq(k0, z0), sq(k1, z0 + (z1 - z0) * .32), sq(k2, z1)]); b.rects("wood_dark", [sq(k2 * .98, z1 - .1), sq(k2 * .98, z1 + .5)], top=False) if k2 > 1 else None
        if b.level == 0:
            for s in (-1, 1):
                for e in (-1, 1): b.rod("wood_dark", (s * k0, c + e * k0, z0), (s * (k0 + .35), c + e * (k0 + .35), z0 + .45), .1, 5)
    b.part = "pinnacle"; b.lathe("stone_dark", [(.3, 37.9), (.14, 38.8), (.1, 44.2), (.02, 46.4)], 0, c, b.pick(12, 8, 4))
    for i in range(6): r = .52 - .045 * i; z = 39.2 + .82 * i; b.lathe("bronze", [(r * math.sin(a) + .01, z - r * .8 * math.cos(a)) for a in np.linspace(0, math.pi, b.pick(8, 5, 3))], 0, c, b.pick(16, 8, 4))
export_landmark(sys.argv[sys.argv.index("--") + 1], "gedung_sate", build, dict(title="Gedung Sate, Bandung", style="1920s Indies architecture, seat of the West Java government", rights="Finished in 1924 for the colonial government by a team around J. Gerber. Rights held by an institution ended after 50 years. We did not find the year in which Gerber died.", location=dict(lat=-6.902491, lon=107.618775, heading_deg=358.8)), photo_=((28, 13), (0, 4, 2.1), (150, 14), (20, 12, .75, (0, -8, 27))))
