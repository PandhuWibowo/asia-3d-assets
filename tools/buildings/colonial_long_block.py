"""Long single-storey block of the Dutch era, like the wards of an old hospital or the classrooms of a school: a raised floor, a gallery on posts, green doors, and louvred windows."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
L, D, Z, H, OUT, N = 36.0, 7.6, .62, 3.7, 2.4, 9  # length, depth, floor, wall, gallery, bays
BAY = L / N
aged("ward_wall", 8, .93, lambda: plaster("#dcd9ce", 101, damp=.85, peel=.36, streaks=.45, top=3.7, second="#bfb8a4", dado=("#3b3a36", .22), brick="#87503c")); aged("ward_slab", 6, .92, lambda: plaster("#857f73", 102, 6, damp=.5, peel=.4, streaks=.2, under="#6d675b", brick="#7d5444"))
aged("door_teal", 2, .72, lambda: boards("#3f8f7c", "#57493a", 103, 2, .2, .2)); aged("post_grey", 2, .85, lambda: boards("#8c9088", "#5b4e40", 104, 2, .5, .4)); aged("tiles_ward", 6.8, .85, lambda: old_tiles(105, "#94796d", .5, .3))
def make(m):
    a, b = L / 2, D / 2; f = -b - OUT; m.box("ward_slab", (0, -OUT / 2, Z / 2), (L + .5, D + OUT + .5, Z))
    for x in (-10, 2, 14): m.box("ward_slab", (x, f - .55, Z * .33), (2.4, .7, Z * .66)); m.box("ward_slab", (x, f - .85, Z * .16), (2.4, .7, Z * .32))
    kinds = "ldlwldlwl"; front = []
    for i, k in enumerate(kinds): c = BAY * (i + .5); front += {"l": [(c - 1.3, .95, c + 1.3, 2.6)], "w": [(c - 1.2, .95, c + 1.2, 2.6)], "d": [(c - 1.75, .95, c - .75, 2.6), (c - .5, 0, c + .6, 2.6), (c + .85, .95, c + 1.75, 2.6)]}[k]
    with m.at(-a, -b, Z):
        facade(m, "ward_wall", L, H, front, .3)
        for j, h in enumerate(front):
            x0, z0, x1, z1 = h; w = x1 - x0
            if z0 == 0: plank_door(m, x0 + .04, 0, x1 - .04, 2.05, "door_teal", 2, .1, "door_teal"); louvres(m, x0, 2.1, x1, z1, "door_teal", .1, .1); continue
            m.box("ward_wall", ((x0 + x1) / 2, -.05, z0 - .05), (w + .2, .16, .1), 1)
            if w > 2: [louvres(m, x0 + w * q / 2, z0, x0 + w * (q + 1) / 2, z1, "wood_brown", .08, .11) if (j + q) % 3 else sash(m, x0 + w * q / 2, z0, x0 + w * (q + 1) / 2, z1, 2, 2, "wood_black", "old_glass", .08, .07, missing=((j % 2, 1),)) for q in (0, 1)]
            else: louvres(m, x0, z0, x1, z1, "wood_brown", .08, .11)
        for i in range(N + 1): m.box("ward_wall", (min(max(BAY * i, .16), L - .16), -.05, H / 2), (.32, .1, H), 1)
    for x, y, t, w in ((a, -b, 90, D), (-a, b, -90, D)):
        with m.at(x, y, Z, turn=t): h = [(1.4, .95, 2.8, 2.6), (4.8, .95, 6.2, 2.6)]; facade(m, "ward_wall", w, H, h, .3, 2.5); [louvres(m, *q, "wood_brown", .08, .11) for q in h]
    with m.at(a, b, Z, turn=180): h = [(BAY * i + 1.1, 1.2, BAY * i + 2.9, 2.6) for i in range(N)]; h[4] = (BAY * 4 + 1.4, 0, BAY * 4 + 2.6, 2.5); facade(m, "ward_wall", L, H, h, .3, 4); [louvres(m, *q, "wood_brown", .08, .11) if q[1] else plank_door(m, *q, "door_teal", 2, .1, "door_teal") for q in h]
    # one roof over the rooms and a flatter one over the gallery
    ze = Z + H - .1; rise = 2.9; e = b + .35; r = (L - D) / 2 + .6; A = a + .8; T = "tiles_ward"; kf, kb = [(-A, -e, ze), (A, -e, ze)], [(A, e + .45, ze - .22), (-A, e + .45, ze - .22)]; P0, P1 = (-r, 0, ze + rise), (r, 0, ze + rise)
    slope(m, T, *kf, P1, P0); slope(m, T, *kb, P0, P1); slope(m, T, kf[1], kb[0], P1, P1); slope(m, T, kb[1], kf[0], P0, P0); zf = Z + 2.62; g = f - .35
    slope(m, T, (-A, g, zf), (A, g, zf), (A, -e + .02, ze + .02), (-A, -e + .02, ze + .02)); eaves(m, T, (-A, g, zf), (A, g, zf), (0, -e - g, ze - zf)); eaves(m, T, *kb, (0, -1, .8)); [m.tube(T, [p, q], .1, 8, 1, uv=.6) for p, q in ((kf[0], P0), (kf[1], P1), (kb[0], P1), (kb[1], P0), (P0, P1))]
    for s in (-1, 1): m.beam("wood_grey", (s * A, g, zf - .1), (s * A, -e, ze - .1), .045, .18); m.beam("wood_grey", (s * A, -e, ze - .1), (s * A, e + .45, ze - .32), .045, .18); k = [(s * (a - .02), f + .2, zf - .02), (s * (a - .02), -b, zf - .02), (s * (a - .02), -b, ze - .05)]; k = k if s > 0 else [k[1], k[0], k[2]]; m.mesh("post_grey", k, [(0, 1, 2)], [(q[1], q[2]) for q in k])
    m.box("post_grey", (0, g + .02, zf - .1), (2 * A, .05, .18), along="x"); m.box("wood_grey", (0, e + .43, ze - .33), (2 * A, .05, .18), along="x")
    for i in range(N + 1):
        x = min(max(-a + BAY * i, -a + .15), a - .15); m.box("post_grey", (x, f + .2, Z + 1.28), (.12, .12, 2.56)); m.box("ward_slab", (x, f + .2, Z + .12), (.26, .26, .24), 1); [m.beam("post_grey", (x, f + .2, Z + 2.0), (x + s * .5, f + .2, Z + 2.52), .07, detail=1) for s in (-1, 1) if abs(x + s * .5) < a]
        m.beam("post_grey", (x, f + .2, zf - .03), (x, -b, zf - .03 + .06), .08, .12, 1)
    m.box("post_grey", (0, f + .2, Z + 2.58), (L, .11, .15), along="x")
    if m.level == 0: [m.beam("wood_grey", (x, g + .05, zf - .12), (x, -b, ze - .22), .05, .08, 2) for x in np.arange(-a + .3, a, .9)]
    # the canopy that was put up later: thin pipes and corrugated iron
    x0, x1, y0 = 7.6, 14.8, f - 4.4; slope(m, "roof_rusty", (x0, y0, 2.55), (x1, y0, 2.55), (x1, g + .25, 3.02), (x0, g + .25, 3.02), .02, "roof_rusty"); [m.tube("iron_rust", [(x, y, 0), (x, y, 2.53 + (y - y0) * .1)], .035, 8) for x in (x0 + .15, (x0 + x1) / 2, x1 - .15) for y in (y0 + .15, f - .5)]; [m.tube("iron_rust", [(x0, y, 2.5 + (y - y0) * .1), (x1, y, 2.5 + (y - y0) * .1)], .025, 6, 1) for y in (y0 + .15, (y0 + f) / 2, f - .5)]
    m.box("timber", (-4, -b - .45, Z + .42), (1.9, .38, .05), 1, "x"); [m.box("timber", (-4 + i * .8, -b - .45, Z + .2), (.05, .3, .4), 1) for i in (-1, 1)]
    for i, x in enumerate((-16.5, -13, -7.2, -5.6, -1, 5.3, 10.2, 16.8)): clump(m, (x, f - .3, .03), .14 + .05 * (i % 3), 10, "leaf_fine", .24, seed=i + 110)
    clump(m, (-9.4, g + .1, zf + .06), .2, 9, "leaf_fine", .22, hang=.2, seed=120); clump(m, (6.1, -.2, ze + rise + .02), .3, 12, "leaf_fine", .3, seed=121)
export_scenery("colonial_long_block", make, dict(category="buildings", title="Long Dutch-era block with a gallery", style="Java, former ward or classrooms"), views=((-36, 4), (155, 12), (0, 3), (28, 9)), zoom=1.27)
