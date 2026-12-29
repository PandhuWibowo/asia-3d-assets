"""Old single-storey house of the Dutch era on Java: two tiers of tiled roof, a strip of vents between them, and a verandah on thin posts all around."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
W, D, Z, H, OUT = 11.0, 9.4, .38, 4.55, 2.5  # house, floor, wall up to the upper roof, verandah
aged("cream_wall", 8, .92, lambda: plaster("#e6dab4", 4, damp=.7, peel=.42, streaks=.28, top=3.4, second="#d2bd8a", dado=("#2c2b28", .32)))
aged("slab_old", 6, .9, lambda: plaster("#8f8a7e", 9, 6, damp=.5, peel=.3, streaks=.2, under="#7a7468", brick="#7d5444"))
aged("door_white", 2, .75, lambda: boards("#cfccbf", "#6d5b48", 5, 2, .2, .2)); aged("beam_green", 2, .7, lambda: boards("#3d5f4c", "#5a4c3c", 8, 2, .5, .32))
def make(m):
    a, b = W / 2, D / 2; m.box("slab_old", (0, 0, Z / 2), (W + 2 * OUT, D + 2 * OUT, Z)); m.box("slab_old", (0, -b - OUT - .25, Z / 4), (2.6, .5, Z / 2))
    front = [(.75, .95, 3.55, 2.72), (4.55, 0, 6.35, 1.68, .82), (8.1, 0, 9.2, 2.75)]; side = [(1.2, .95, 2.9, 2.6), (6.3, .95, 8.0, 2.6)]
    with m.at(-a, -b, Z):
        facade(m, "cream_wall", W, H, front, .32); x0, z0, x1, z1 = front[0]
        sash(m, x0, z0, x1, z0 + 1.15, 1, 1, "paint_cream", y=.1, t=.09); sash(m, x0, z0 + 1.15, x1, z1, 1, 1, "paint_cream", y=.1, t=.09); [m.box("paint_cream", (x, .1, (z0 + z1) / 2), (.09, .1, z1 - z0), 1) for x in (x0 + .72, x1 - .72)]; m.box("cream_wall", ((x0 + x1) / 2, -.04, z0 - .047), (x1 - x0 + .2, .16, .1), 1)
        # the porch behind the arch
        x0, _, x1, _, _ = front[1]; X0, X1, deep = x0 - .25, x1 + .25, 1.7
        with m.at(X0, deep, 0): facade(m, "cream_wall", X1 - X0, 3.1, [(.2, 0, 1.2, 2.1), (1.45, 0, 2.1, 2.35)], .2, 2); plank_door(m, .2, 0, 1.2, 2.1, "door_white", 1, .08, "paint_cream"); m.quad("dark_room", (1.45, .15, 0), (2.1, .15, 0), (2.1, .15, 2.35), (1.45, .15, 2.35))
        m.quad("cream_wall", (X0, .32, 0), (X0, deep, 0), (X0, deep, 3.1), (X0, .32, 3.1)); m.quad("cream_wall", (X1, deep, 0), (X1, .32, 0), (X1, .32, 3.1), (X1, deep, 3.1)); m.quad("cream_wall", (X0, deep, 3.1), (X1, deep, 3.1), (X1, .32, 3.1), (X0, .32, 3.1));
        for x in (x0 - .13, x1 + .13): m.box("cream_wall", (x, -.03, .84), (.2, .07, 1.68), 1)
        x0, _, x1, z1 = front[2]; plank_door(m, x0, 0, x1, 2.2, "door_white", 1, .1, "paint_cream"); louvres(m, x0, 2.24, x1, z1, "wood_black", .1, .1); m.box("box_grey", (7.0, -.07, 1.95), (.2, .14, .3), 1); m.tube("iron_black", [(7.0, -.03, 2.1), (7.0, -.03, 3.0)], .012, 6, 2)
        for x in (.12, 7.5, W - .12): m.box("cream_wall", (x, -.04, 1.55), (.24, .09, 3.1), 1)
    for x, y, t in ((a, -b, 90), (-a, b, -90)):
        with m.at(x, y, Z, turn=t): facade(m, "cream_wall", D, H, side, .32, 3.1); [sash(m, *q, 3, 2, "paint_cream", y=.1, t=.08, missing=((1, 1),) if q is side[1] else ()) for q in side]; [m.box("cream_wall", ((q[0] + q[2]) / 2, -.04, q[1] - .047), (1.9, .16, .1), 1) for q in side]
    back = [(1.6, .95, 3.2, 2.6), (5.0, 0, 6.0, 2.2), (7.6, .95, 9.2, 2.6)]
    with m.at(a, b, Z, turn=180): facade(m, "cream_wall", W, H, back, .32, 5.3); [sash(m, *back[i], 3, 2, "paint_cream", y=.1, t=.08) for i in (0, 2)]; plank_door(m, 5.0, 0, 6.0, 2.2, "door_white", 1, .1, "paint_cream")
    # vents between the two roofs: groups of narrow slots
    for t, w, x, y in ((0, W, -a, -b), (90, D, a, -b), (180, W, a, b), (-90, D, -a, b)):
        with m.at(x, y, Z, turn=t):
            for c in np.arange(1.15, w - .6, 1.62): m.quad("dark_room", (c - .56, -.006, 3.72), (c + .56, -.006, 3.72), (c + .56, -.006, 4.12), (c - .56, -.006, 4.12), 0); [m.box("cream_wall", (c - .56 + .16 * i, -.03, 3.92), (.075, .06, .4), 1) for i in range(8)]
            m.box("cream_wall", (w / 2, -.03, 3.66), (w, .07, .1), 1)
    ex, ey = a + OUT - .05, b + OUT - .05; skirt(m, "old_tiles", ex, ey, Z + 2.62, a, b, Z + 3.62, "beam_green", fascia=.2)
    px, py = ex - .32, ey - .32; spots = [(x, s * py) for s in (-1, 1) for x in (-px, -px / 2 - .3, 0 - 1.25 if s < 0 else 0, px / 2 - .4, px)] + [(s * px, y) for s in (-1, 1) for y in (-py / 3, py / 3)]
    for x, y in spots: m.box("beam_green", (x, y, Z + 1.32), (.11, .11, 2.64)); m.box("slab_old", (x, y, Z + .05), (.24, .24, .1), 1)
    for s in (-1, 1): m.box("beam_green", (0, s * py, Z + 2.62), (2 * px, .09, .13), along="x"); m.box("beam_green", (s * px, 0, Z + 2.62), (.09, 2 * py, .13), along="y")
    if m.level == 0: [m.beam("wood_grey", (x, s * b, Z + 3.5), (x, s * (ey - .05), Z + 2.60), .06, .09, 2) for s in (-1, 1) for x in np.arange(-a + .5, a, 1.0)]
    hipped(m, "old_tiles", W + 1.9, D + 1.9, Z + H - .12, 3.0, 3.1, "beam_green", .2, .34)
    for s in (-1, 1): m.box("beam_green", (s * 2.9, -b - .72, Z + 4.1), (.09, .09, .85), 1)
    for x, y, s in ((-6.6, -b - OUT - .02, .16), (-2.9, -b - OUT - .03, .2), (3.4, -b - OUT - .02, .15), (6.9, -b - OUT - .03, .2)): clump(m, (x, y, .03), s, 10, "leaf_fine", .24, seed=x * 7)
    clump(m, (-1.55, .1, Z + H + 3.05), .3, 12, "leaf_fine", .3, seed=4)
export_scenery("colonial_house", make, dict(category="buildings", title="Old Dutch-era house", style="Java, two-tier tiled roof with a verandah"), views=((24, 5), (205, 12), (0, 1.5), (-52, 9)), zoom=1.22)
