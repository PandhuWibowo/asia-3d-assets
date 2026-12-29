"""Old Ottoman town house: the upper floor juts out over the street on curved brackets, the red plaster is coming off, and a brick room was added at the back."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
W, D, BACK, F1, F2, JUT = 7.6, 6.2, 4.4, 2.95, 2.95, .75  # main house, room at the back, storeys, overhang to the street
aged("red_plaster", 8, .93, lambda: plaster("#a5493a", 81, damp=.5, peel=.62, streaks=.35, top=2.95, second="#c98f78", under="#b3a792", brick="#8d6a55", mould="#6d6152"))
aged("grey_plaster", 8, .94, lambda: plaster("#b9ac96", 82, damp=.9, peel=.42, streaks=.55, top=5.9, second="#9d8f78", under="#8f887b", brick="#7e6654", mould="#5a5145")); aged("street_plaster", 8, .94, lambda: plaster("#c3b7a2", 83, damp=1.0, peel=.42, streaks=.35, top=2.9, second="#a5493a", under="#99907f", brick="#7e6654", mould="#5a5145"))
aged("hollow_brick", 2.85, .9, lambda: bricks(2.85, .285, .19, "#b2452b", "#9d8f7f", 84, .016, grooves=6, spread=.4)); aged("block_wall", 3.2, .95, lambda: bricks(3.2, .4, .2, "#8b8171", "#776d5f", 85, .012, spread=.22)); aged("door_red", 2, .8, lambda: boards("#8f3b2c", "#5b4334", 86, 2, .14, .3)); aged("old_planks", 2, .88, lambda: boards("#8a7a66", "#5c4c3e", 87, 2, .18, .55)); aged("tiles_ottoman", 6.8, .85, lambda: old_tiles(88, "#8f8078", .5, .3))
def bracket(m, x, w=.16):
    """Curved timber under the overhang."""
    n = 6 if m.level == 0 else 3; P_ = [(0, 0), (-JUT + .05, 0), (-JUT + .05, -.14)] + [(-JUT + .05 + (JUT - .05) * math.sin(t), -.14 - .62 * (1 - math.cos(t))) for t in np.linspace(.3, math.pi / 2, n)]; k = len(P_)
    for s in (-1, 1): q = P_ if s < 0 else P_[::-1]; m.mesh("old_planks", [(x + s * w / 2, y, z) for y, z in q], [range(k)], q)
    V = [(x + s * w / 2, y, z) for y, z in P_ for s in (-1, 1)]; m.mesh("old_planks", V, [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k)], [(v[0], v[1] + v[2]) for v in V])
def make(m):
    a = W / 2; f = -D / 2; b = D / 2; paper = {(0, 0): "paper_orange", (0, 1): "paper_cream", (1, 1): "paper_cream", (0, 2): "pane_dusty", (1, 2): "pane_dusty", (1, 3): "pane_dusty"}
    m.box("stone_grey", (0, f - .1, .04), (W + .1, .3, .08))
    # street side, ground floor
    with m.at(-a, f, 0):
        h = [(.75, .95, 1.65, 2.35), (2.75, 0, 3.95, 2.75)]; facade(m, "street_plaster", W, F1, h, .3); sash(m, *h[0], 1, 2, "paint_white_old", "old_glass", .12, .08); m.box("street_plaster", (1.2, -.05, .9), (1.1, .16, .09), 1)
        plank_door(m, 2.83, .08, 3.87, 2.1, "door_red", 2, .12, "door_red", (.12, .5, .88)); sash(m, 2.8, 2.16, 3.9, 2.72, 3, 1, "wood_black", "dark_room", .12, .05); m.box("stone_grey", (3.35, -.12, .05), (1.4, .3, .1))
        for x, z, w, t in ((4.35, 1.75, .42, .55), (4.85, 1.72, .5, .62)): m.box("box_grey", (x, -.11, z), (w, .22, t)); m.box("iron_black", (x + w * .3, -.23, z), (.03, .02, .08), 2)
        m.box("paint_white_old", (4.45, -.13, .32), (.36, .26, .62)); m.tube("iron_rust", [(4.85, -.06, 1.42), (4.85, -.06, .1)], .035, 8, 1); m.tube("iron_rust", [(4.35, -.06, 2.02), (4.35, -.06, 2.12), (5.0, -.06, 2.12), (5.0, -.06, 2.4)], .025, 6, 2); m.box("paper_cream", (2.3, -.012, 1.75), (.5, .02, .34), 1)
    for x in (-a + .1, -a + 2.45, -a + 4.35, a - .12): e = m.at(0, f, F1); e.__enter__(); bracket(m, x); e.__exit__(None, None, None)
    # upper floor: a box that stands out over the street
    y = f - JUT; m.quad("old_planks", (a, y, F1 - .02), (-a, y, F1 - .02), (-a, f + .1, F1 - .02), (a, f + .1, F1 - .02)); m.box("wood_grey", (0, y + .02, F1 + .04), (W + .06, .14, .16), along="x")
    with m.at(-a, y, F1):
        q = [(.55, .75, 1.35, 2.35), (2.05, .12, 3.75, 2.62), (4.45, .62, 5.25, 2.45), (6.05, .62, 6.85, 2.45)]; facade(m, "red_plaster", W, F2, q, .25)
        sash(m, *q[0], 2, 3, "paint_white_old", "old_glass", .1, .07); [(sash(m, *h, 2, 4, "wood_black", "old_glass", .1, .07, panes={(0, 1): "paper_orange", (1, 0): "paper_orange", (1, 2): "pane_dusty", (0, 3): "pane_dusty"}), surround(m, "red_plaster", h, .13, .06), m.box("paint_cream", ((h[0] + h[2]) / 2, -.07, h[1] - .05), (1.12, .2, .08), 1)) for h in q[2:]]
        x0, z0, x1, z1 = q[1]; deep = 1.1  # the balcony stands back in the wall
        with m.at(x0, deep, 0): facade(m, "red_plaster", x1 - x0, z1 + .1, [(.35, .12, 1.3, 2.3)], .15, 5); plank_door(m, .35, .12, 1.3, 2.3, "old_planks", 1, .08); m.quad("dark_room", (.35, .2, .12), (1.3, .2, .12), (1.3, .2, 2.3), (.35, .2, 2.3))
        m.quad("grey_plaster", (x0, .25, z0), (x0, deep, z0), (x0, deep, z1), (x0, .25, z1)); m.quad("grey_plaster", (x1, deep, z0), (x1, .25, z0), (x1, .25, z1), (x1, deep, z1)); m.quad("old_planks", *[(p, q, z0 + .004) for p, q in ((x0, 0), (x1, 0), (x1, deep), (x0, deep))]); m.quad("old_planks", (x0, deep, z1), (x1, deep, z1), (x1, .25, z1), (x0, .25, z1))
        m.box("stone_grey", ((x0 + x1) / 2, -.17, z0 - .06), (x1 - x0 + .2, .5, .1))
        for z in (.12, .5, 1.02): m.tube("iron_black", [(x0 - .04, .05, z + z0), (x0 - .04, -.36, z + z0), (x1 + .04, -.36, z + z0), (x1 + .04, .05, z + z0)], .018, 6, 0 if z > 1 else 1)
        for x in np.linspace(x0 - .02, x1 + .02, 15): m.tube("iron_black", [(x, -.36, z0 + .1), (x, -.36, z0 + 1.02)], .009, 4, 1)
        for i in range(7): c = x0 + .13 + i * .24; m.tube("iron_black", [(c + (.03 + .075 * (1 - t)) * math.cos(9 * t), -.375, z0 + .76 + (.03 + .10 * (1 - t)) * math.sin(9 * t)) for t in np.linspace(0, 1, 11)], .008, 4, 2)
        with m.at(x0 + .15, -.62, z0 + 1.45, turn=-28, tilt=62):  # satellite dish
            m.lathe("dish", [(.02, 0), (.2, .015), (.42, .06), (.6, .13), (.61, .15), (.58, .135), (.40, .075), (.19, .03), (.02, .015)], 24); m.tube("iron_black", [(0, -.58, .13), (0, -.05, .62)], .014, 5, 1); m.box("iron_black", (0, -.03, .64), (.08, .08, .1), 1)
        m.tube("iron_black", [(x0 + .15, -.36, z0 + .9), (x0 + .15, -.55, z0 + 1.4)], .025, 6, 1)
        for x in (.09, 1.85, 3.95, W - .09): m.box("red_plaster", (x, -.03, F2 / 2), (.18, .07, F2), 1)
        m.box("red_plaster", (W / 2, -.035, .22), (W, .08, .12), 1)
    # sides of the house
    with m.at(a, f, 0, turn=90): facade(m, "grey_plaster", D, F1, [], .3, 1.0)
    with m.at(a, y, F1, turn=90):
        h = (.55, .75, 1.75, 2.45); facade(m, "grey_plaster", D + JUT, F2, [h], .25, .25, floor=F1); sash(m, *h, 2, 4, "wood_black", "old_glass", .06, .09, .04, panes=paper); m.box("stone_grey", (1.15, -.07, .69), (1.5, .2, .09), 1); m.box("wood_grey", ((D + JUT) / 2, .0, .03), (D + JUT, .1, .12), 1, "x"); m.box("grey_plaster", (2.15, -.04, F2 / 2), (.22, .09, F2), 1)
    m.tube("iron_rust", [(a + .04, f + 2.3, 2.6), (a + .04, f + 2.3, 4.0), (a + .04, b, 4.05)], .022, 6, 1)
    with m.at(-a, b, 0, turn=-90): facade(m, "grey_plaster", D, F1, [(1.5, 1.0, 2.4, 2.2)], .3, 4.2); sash(m, 1.5, 1.0, 2.4, 2.2, 2, 2, "wood_black", y=.1); e = m.at(0, 0, F1); e.__enter__(); facade(m, "grey_plaster", D + JUT, F2, [(2.6, .8, 3.7, 2.4)], .25, 5, floor=F1); sash(m, 2.6, .8, 3.7, 2.4, 2, 4, "wood_black", y=.1, panes=paper); e.__exit__(None, None, None)
    with m.at(a, b, 0, turn=180): facade(m, "grey_plaster", W, F1 + F2, [], .3, 2.4)
    # the room that was added later: concrete blocks below, hollow brick above
    X0, X1, Y0, Y1 = -.4, a + .75, b - .02, b + BACK; w, d = X1 - X0, Y1 - Y0; zb = F1 - .05; ht = 2.0
    for x, yy, t, n in ((X0, Y0, 0, w), (X1, Y0, 90, d), (X1, Y1, 180, w), (X0, Y1, -90, d)):
        with m.at(x, yy, 0, turn=t):
            h = [(2.3, 1.35, 3.0, 2.1)] if t == 90 else []; facade(m, "block_wall", n, zb, h, .2)
            if h: m.quad("dark_room", (2.3, .2, 1.35), (3.0, .2, 1.35), (3.0, .2, 2.1), (2.3, .2, 2.1)); m.mesh("cloth_grey", [(2.42, .02, 2.08), (2.72, .03, 2.1), (2.9, -.03, 1.45), (2.66, -.05, 1.28), (2.38, -.02, 1.5)], [(4, 3, 2, 1, 0)], [(0, 1), (.4, 1), (.6, 0), (.3, 0), (0, .2)], 1)
        with m.at(x, yy, zb + .12, turn=t):
            h = [(.55, 1.05, .95, 1.7), (3.1, 1.05, 3.6, 1.65)] if t == 90 else []; facade(m, "hollow_brick", n, ht, h, .2); [sash(m, *q, 1, 1, "paint_white_old", "pane_dusty", .08, .06) for q in h]
    m.box("stone_grey", ((X0 + X1) / 2, (Y0 + Y1) / 2, zb + .05), (w + .16, d + .12, .15))
    with m.at(X1 + .02, Y0 + .75, zb + 1.95, tilt=0, roll=90): m.lathe("terracotta", [(.09, -.1), (.09, .16), (.12, .17), (.12, .24), (.085, .24), (.085, .1)], 14, 1)
    zt = zb + .12 + ht; O = [(X0 - .1, Y0 - .1), (X1 + .45, Y0 - .1), (X1 + .45, Y1 + .4), (X0 - .1, Y1 + .4)]; hi = zt + .62; lo = zt - .06; slope(m, "tiles_ottoman", (O[1][0], O[1][1], lo), (O[2][0], O[2][1], lo), (O[3][0], O[3][1], hi), (O[0][0], O[0][1], hi), .09, "old_planks"); eaves(m, "tiles_ottoman", (O[1][0], O[1][1], lo), (O[2][0], O[2][1], lo), (-1, 0, .15)); m.box("wood_black", (O[1][0] - .06, (O[1][1] + O[2][1]) / 2, lo - .12), (.09, O[2][1] - O[1][1], .13), along="y")
    for yy, s in ((Y0 + .02, 1), (Y1 - .02, -1)): k = [(X0, yy, zt - .02), (X1, yy, zt - .02), (X0, yy, hi - .12)]; k = k if s > 0 else [k[1], k[0], k[2]]; m.mesh("hollow_brick", k, [(0, 1, 2)], [(p[0], p[2]) for p in k])
    with m.at(X0, Y1, zt - .02, turn=-90): facade(m, "hollow_brick", d, .52, [], .2)
    # corrugated lean-to in the corner between the house and the added room
    y0, y1 = b - 2.2, b - .02; slope(m, "roof_rusty", (a + .95, y0 - .15, 2.35), (a + .95, y1, 2.28), (a, y1, 2.68), (a, y0 - .15, 2.72), .03, "roof_rusty"); [m.box("grey_plaster", p, q) for p, q in (((a + .71, (y0 + .16 + y1) / 2, 1.15), (.16, y1 - y0 - .16, 2.3)), ((a + .4, y0 + .08, 1.18), (.8, .16, 2.36)))]; plank = [(a + .82, y0 + .75 + .16 * i, y0 + .8 + .3 * i) for i in range(4)]; [m.beam("door_red", (x, p, .05), (x + .03, q, 2.0), .13, .02, 1) for x, p, q in plank]
    for i, (x, yy, r) in enumerate(((a + .35, y0 + .3, 20), (a + .6, y0 + 1.1, -15), (a + .3, y0 + 1.7, 40))):
        with m.at(x, yy, 2.68 - .4 * (x - a) + .03, turn=r): m.box("block_wall", (0, 0, .05), (.38, .19, .12), 1)
    # roof of the house, with wide boarded eaves
    zt = F1 + F2; cy = (y + b) / 2; m.quad("old_planks", (a + .75, y - .8, zt - .1), (-a - .75, y - .8, zt - .1), (-a - .75, b + .5, zt - .1), (a + .75, b + .5, zt - .1))
    with m.at(0, (y - .8 + b + .5) / 2): hipped(m, "tiles_ottoman", W + 1.6, D + JUT + 1.4, zt + .06, 1.55, 2.4, "wood_black", .18)
    for x, yy, z, s in ((-2.7, 1.2, zt + .75, 1), (1.6, 2.0, zt + .75, 1.25)):
        with m.at(x, yy, z):
            m.lathe("terracotta", [(r * .16, h * s) for r, h in ((1, -.4), (1, .35), (1.2, .37), (1.2, .43), (1, .45), (.95, .8), (1.15, .82), (1.15, .88), (.95, .9))], 16); m.lathe("dark_room", [(.10, .88 * s), (.10, 1.2 * s)], 8, 1); m.lathe("terracotta", [(.19, 1.18 * s), (.2, 1.22 * s), (.12, 1.32 * s), (.05, 1.4 * s), (.06, 1.45 * s), (.01, 1.5 * s)], 16); [m.box("terracotta", (.13 * math.cos(t), .13 * math.sin(t), 1.04 * s), (.05, .05, .32 * s), 1) for t in np.arange(0, 6.2, math.pi / 3)]
    m.beam("wood_grey", (a + .62, b - .8, zt + .0), (a + .66, b - .72, zt - 1.3), .13, .02, 1)
    for x, yy, r in ((-2.3, f - .3, .16), (1.9, f - .2, .13), (a + .25, f + 1.2, .18), (a + 1.15, b + 2.4, .16)): clump(m, (x, yy, .03), r, 9, "leaf_fine", .2, seed=x * 9 + 60)
PLAIN.update({"paper_orange": ("#a8713c", 0, .8, {}), "paper_cream": ("#b7a888", 0, .8, {}), "cloth_grey": ("#9b978c", 0, .9, {})})
export_scenery("ottoman_house", make, dict(category="buildings", title="Old Ottoman town house", style="Turkey, timber-framed, upper floor over the street"), views=((38, 3), (205, 12), (0, 2), (72, 8)), zoom=1.12)
