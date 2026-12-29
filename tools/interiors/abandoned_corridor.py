"""Corridor of an abandoned building: open on the left with ivy climbing in, doors and windows on the right, mint-green paint that peels, and scribbles on the walls."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
W, H, BAY, N = 2.8, 3.3, 4.0, 6; L = BAY * N
def tiles(px=None):
    """Two squares by two, in beige and faded red, under a layer of dust."""
    k, r, fx, fy = courses(2.4, .2, .2, .006, 131, 0); y, x = np.mgrid[0:PX, 0:PX] / PX * 12; i, j = x.astype(int), y.astype(int); red = ((i // 2 + j // 2) % 2 == 0) & ((i + j) % 2 == 0); c = np.where(red[..., None], rgb("#9a6a5c"), rgb("#b9ad98")) * (.9 + .2 * r)[..., None]; c = blend(np.broadcast_to(rgb("#6b6256"), c.shape), c, k); d = field(132, .25) * .6 + field(133, .05) * .5; return blend(c, rgb("#a79f90"), .75 * ramp(d, -.6, 1.2)), .001 * k
def ceiling():
    c, h = plaster("#cfc9ba", 134, 6, damp=0, peel=.72, streaks=0, second="#9d9280", under="#938977", brick="#8f8574"); return c, h
aged("mint_wall", 8, .9, lambda: plaster("#b9ad99", 135, damp=.35, peel=.33, streaks=.45, top=3.3, second="#8f8370", dado=("#8fbdab", 1.48), under="#a89c88", brick="#8a6a58", mould="#6b6353")); aged("outer_wall", 8, .94, lambda: plaster("#a99f8d", 136, damp=.9, peel=.5, streaks=.6, top=3.8, second="#867b69"))
aged("peeling_ceiling", 6, .95, ceiling); aged("tile_floor", 2.4, .8, tiles); aged("border_tiles", 1.2, .8, lambda: bricks(1.2, .2, .2, "#4e5553", "#6b6256", 137, .008, spread=.5)); aged("door_rot", 2, .85, lambda: boards("#5a5a50", "#3f342b", 138, 2, .25, .5)); aged("dust", 3, 1, lambda: plaster("#8f8573", 139, 3, damp=0, peel=0, streaks=0))
def scribble(seed):
    """Spray paint drawn for this asset: loops, a heart, and a crossed circle. No words."""
    n = 512; im = np.zeros((n, n, 4), np.float32); im[..., :3] = rgb("#5a6fae"); Y, X = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(seed)
    def stroke(P_, w, colour):
        P_ = np.array(P_)
        for a, b in zip(P_, P_[1:]): d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1); k = np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) < w; im[k, :3] = rgb(colour); im[k, 3] = 1
    t = np.linspace(0, 1, 60); C = ("#a83a4a", "#4058a0", "#2f2f33", "#4f8f5a", "#c06a8a"); ox, oy = .28, .62
    stroke([(ox + .19 * math.sin(6.283 * q) ** 3, oy + .012 * (13 * math.cos(6.283 * q) - 5 * math.cos(12.566 * q) - 2 * math.cos(18.85 * q) - math.cos(25.13 * q))) for q in t], .013, C[seed % 2 * 4]); stroke([(.52 + .42 * q, .66 + .10 * math.sin(q * 26) + .05 * q) for q in t], .012, C[1]); stroke([(.10 + .5 * q, .22 + .07 * math.sin(q * 33 + 1) * (1 - q * .4)) for q in t], .010, C[2])
    stroke([(.78 + .13 * math.cos(6.283 * q), .28 + .13 * math.sin(6.283 * q)) for q in t], .012, C[3]); stroke([(.66, .16), (.90, .40)], .011, C[3]); [stroke([(p[0], p[1]), (p[0] + .01, p[1] - r.uniform(.03, .10))], .004, C[r.integers(5)]) for p in r.uniform(.15, .85, (7, 2))]; return im
FOLIAGE.update({f"spray_{i}": ((lambda i=i: scribble(140 + i)), "#ffffff", .5, .7) for i in (1, 2)})
def make(m):
    x0, x1 = -W / 2, W / 2; y0, y1 = -L / 2, L / 2; t = .3
    m.box("tile_floor", (0, 0, -.1), (W, L, .2), skip="xX"); [m.quad("border_tiles", (s * (x1 - .28) - .1, y0, .003), (s * (x1 - .28) + .1, y0, .003), (s * (x1 - .28) + .1, y1, .003), (s * (x1 - .28) - .1, y1, .003)) for s in (-1, 1)]
    # ceiling with a beam at every column
    m.quad("peeling_ceiling", (x1, y0, H), (x0, y0, H), (x0, y1, H), (x1, y1, H)); m.box("outer_wall", (0, 0, H + .16), (W + 2 * t + .3, L, .3), skip="z")
    for i in range(N + 1): y = min(max(y0 + BAY * i, y0 + .16), y1 - .16); m.box("mint_wall", (0, y, H - .17), (W, .32, .34)); m.box("mint_wall", (x0 - .06, y, H / 2), (.44, .36, H)); m.box("mint_wall", (x1 - .04, y, (H - .34) / 2), (.12, .3, H - .34))
    # left: a parapet with wide openings
    m.box("mint_wall", (x0 - t / 2, 0, .46), (t, L, .92), skip="x"); m.quad("outer_wall", (x0 - t, y1, 0), (x0 - t, y0, 0), (x0 - t, y0, .92), (x0 - t, y1, .92)); m.box("stone_grey", (x0 - t / 2, 0, .95), (t + .1, L, .07), 0, "y"); m.box("mint_wall", (x0 - t / 2, 0, H - .21), (t, L, .42))
    # right: a door and a window in every bay
    holes = []
    for i in range(N): holes += [(BAY * i + .62, 0, BAY * i + 1.58, 2.72), (BAY * i + 2.12, 1.0, BAY * i + 3.55, 2.62)]
    with m.at(x1, y1, 0, turn=-90):
        facade(m, "mint_wall", L, H, holes, t, back=True)
        for k, h in enumerate(holes):
            a, c, b, d = h; i = k // 2; p, q, lo, hi = a - .2, b + .2, c - .2 if c else 0, d + .2; m.quad("dark_room", (p, 1.0, lo), (q, 1.0, lo), (q, 1.0, hi), (p, 1.0, hi)); m.quad("dark_room", (p, t, lo), (p, 1.0, lo), (p, 1.0, hi), (p, t, hi)); m.quad("dark_room", (q, 1.0, lo), (q, t, lo), (q, t, hi), (q, 1.0, hi)); m.quad("dark_room" if c else "tile_floor", (p, t, lo), (q, t, lo), (q, 1.0, lo), (p, 1.0, lo)); m.quad("dark_room", (p, 1.0, hi), (q, 1.0, hi), (q, t, hi), (p, t, hi)); [m.box("wood_black", p, q, 0) for p, q in (((a + .04, .08, (c + d) / 2), (.08, .2, d - c)), ((b - .04, .08, (c + d) / 2), (.08, .2, d - c)), (((a + b) / 2, .08, d - .04), (b - a - .01, .19, .08)))]
            if c: m.box("stone_grey", ((a + b) / 2, -.04, c - .037), (b - a + .14, .3, .08)); m.box("wood_black", ((a + b) / 2, .09, (c + d) / 2), (.05, .06, d - c), 1); i % 3 == 1 and m.quad("pane_dusty", (a + .08, .1, c), ((a + b) / 2, .1, c), ((a + b) / 2, .1, d - .08), (a + .08, .1, d - .08))
            else:
                m.box("wood_black", ((a + b) / 2, .08, 2.14), (b - a - .1, .12, .07), 1)
                if i % 2: e = m.at(a + .08, .16, 0, turn=62 + 9 * i); e.__enter__(); m.box("door_rot", (.4, 0, 1.06), (.8, .045, 2.06)); e.__exit__(None, None, None)
    for y, z, w, h, n in ((-10.95, .72, .5, .5, 1), (-7.55, .5, 1.3, .92, 2), (-3.55, .5, 1.3, .92, 1), (.45, .5, 1.3, .92, 2), (4.45, .5, 1.3, .92, 1)): q = x1 - .01; m.mesh(f"spray_{n}", [(q, y + w / 2, z - h / 2), (q, y - w / 2, z - h / 2), (q, y - w / 2, z + h / 2), (q, y + w / 2, z + h / 2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
    for y, w, n in ((-8.6, 1.4, 2), (-4.2, 1.2, 1), (3.4, 1.3, 2)): q = x0 + .01; m.mesh(f"spray_{n}", [(q, y - w / 2, .06), (q, y + w / 2, .06), (q, y + w / 2, .88), (q, y - w / 2, .88)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
    # the far end: a doorway into the dark
    with m.at(x0, y1 - .3, 0): facade(m, "mint_wall", W, H, [(.75, 0, 2.05, 2.4)], .28, 6, back=True); m.quad("dark_room", (.6, .29, 0), (2.2, .29, 0), (2.2, .29, 2.6), (.6, .29, 2.6))
    # outside of the right wall and rooms: a plain box
    m.quad("outer_wall", (x1 + 1.32, y0, 0), (x1 + 1.32, y1, 0), (x1 + 1.32, y1, H), (x1 + 1.32, y0, H)); m.quad("outer_wall", (x1 + t, y0, 0), (x1 + 1.32, y0, 0), (x1 + 1.32, y0, H), (x1 + t, y0, H)); m.quad("outer_wall", (x1 + 1.32, y1 + .004, 0), (x0 - t, y1 + .004, 0), (x0 - t, y1 + .004, H), (x1 + 1.32, y1 + .004, H)); m.box("outer_wall", (x1 + .85, 0, H + .15), (1.0, L, .28), skip="z")
    # ivy over the parapet, dust in the corners, bits of plaster on the floor
    r = np.random.default_rng(5)
    for i, (y, s) in enumerate(((-9.6, 1.15), (-6.4, .8), (-1.6, 1.0), (2.6, .7), (7.2, 1.1))):
        n = int(150 * s) >> m.level; P_ = np.c_[x0 - .12 + r.normal(0, .12, n), y + r.normal(0, .42 * s, n), H - .15 - r.uniform(0, 1, n) ** 1.3 * 2.5 * s]; P_[:, 0] += .12 * (P_[:, 2] < 1.1); m.cards("leaf_round", P_, .24 * (1 + .4 * m.level), center=np.array([x0 - 1.0, y, 1.6])); [m.tube("wood_black", [(x0 - .05, y + k, H - .1), (x0 - .1, y + k * 1.6 + .1, 2.1), (x0 - .02, y + k * 1.2, 1.0)], .014, 5, 2) for k in (-.3, 0, .28)]
    for i in range(70):
        s = r.choice((-1, 1)); x = s * (x1 - .12 - abs(r.normal(0, .22))); q = r.uniform(.03, .11)
        with m.at(x, r.uniform(y0 + .3, y1 - .6), q * .2, turn=r.uniform(0, 180), tilt=r.uniform(-14, 14)): m.box("dust" if i % 3 else "stone_grey", (0, 0, 0), (q * 1.4, q, q * .45), 1 if q > .07 else 2)
    m.tube("iron_rust", [(x1 - .07, y0, H - .5), (x1 - .07, y1 - .3, H - .5)], .022, 6, 1); m.tube("iron_black", [(x1 - .05, y0, H - .62), (x1 - .05, -2, H - .66), (x1 - .16, -1, H - 1.0), (x1 - .05, 0, H - .64), (x1 - .05, y1 - .3, H - .62)], .010, 5, 2)
export_scenery("abandoned_corridor", make, dict(category="interiors", title="Abandoned corridor", style="open gallery with peeling paint and ivy"), views=((0, 1), (-62, 16), (-118, 20)), zoom=3.1, exposure=.95, ground=-.2)
