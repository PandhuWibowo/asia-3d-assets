"""Old trading house of the Jakarta harbour quarter: a plastered ground floor with arched doors, and a timber storey that juts out over the pavement on iron posts."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
BAY, N, DEEP, F1, F2, JUT = 4.2, 6, 9.0, 4.5, 3.5, 2.7  # width of a bay, bays, depth of the ground floor, storeys, overhang
L = BAY * N
aged("harbour_wall", 8, .93, lambda: plaster("#c4c0b2", 41, damp=1.1, peel=.4, streaks=.6, top=4.5, second="#a7a08c", mould="#40453e")); aged("harbour_back", 8, .93, lambda: plaster("#cbc5b4", 42, damp=.9, peel=.45, streaks=.5, top=7.6, second="#ab9f86"))
aged("flaked_white", 4, .85, lambda: boards("#c9c7bb", "#6f5d4c", 43, 4, .17, .46, "#5f5b4e")); aged("flaked_panel", 4, .85, lambda: boards("#cfccc0", "#6a5a4b", 44, 4, .5, .36, "#57544a")); aged("floor_boards", 4, .85, lambda: boards("#6e6250", "#54483b", 45, 4, .2, .5))
aged("door_maroon", 2, .75, lambda: boards("#4a2420", "#4a382c", 46, 2, .2, .3)); aged("door_green", 2, .7, lambda: boards("#3c6b45", "#54463a", 47, 2, .2, .18)); aged("pavement", 3, .92, lambda: bricks(3, .21, .105, "#7b6458", "#5b5148", 48, .01, spread=.3))
def make(m):
    a = L / 2; y0 = -DEEP / 2; yj = y0 - JUT  # wall of the ground floor, wall of the upper floor
    m.box("stone_grey", (0, y0 - JUT / 2 - .1, .06), (L + .3, JUT + .9, .12)); m.quad("pavement", (-a - .02, y0 - JUT - .4, .125), (a + .02, y0 - JUT - .4, .125), (a + .02, y0, .125), (-a - .02, y0, .125))
    holes = [(BAY * i + BAY / 2 - .95, 0 if i != 2 else 1.1, BAY * i + BAY / 2 + .95, 2.55, .95) for i in range(N)]
    with m.at(-a, y0, .1):
        facade(m, "harbour_wall", L, F1, holes, .42)
        for i, h in enumerate(holes):
            x0, z0, x1, z1, r = h; surround(m, "harbour_wall", h, .2, .06); fan(m, x0, x1, z1, r, .2); m.box("wood_grey", ((x0 + x1) / 2, .2, z1 - .04), (x1 - x0, .14, .1), 1)
            if i == 2: sash(m, x0, z0, x1, z1 - .08, 4, 2, "wood_grey", "old_glass", .2, .07, missing=((1, 0), (3, 1))); m.box("stone_grey", ((x0 + x1) / 2, -.05, z0 - .057), (2.3, .2, .12), 1)
            else: plank_door(m, x0, 0, x1, z1 - .08, "door_green" if i in (1, 4) else "door_maroon", 2, .24)
        for i in range(N + 1): m.box("harbour_wall", (min(max(BAY * i, .22), L - .22), -.05, F1 / 2), (.44, .1, F1), 0)
    for s in (-1, 1):
        with m.at(s * a, -DEEP / 2 if s > 0 else DEEP / 2, .1, turn=90 * s): facade(m, "harbour_back", DEEP, F1 + F2 + .2, [(2.0, 4.9, 3.2, 6.4), (5.6, 4.9, 6.8, 6.4)], .35, 3); [sash(m, x, 4.9, x + 1.2, 6.4, 2, 3, y=.14) for x in (2.0, 5.6)]
    with m.at(a, DEEP / 2, .1, turn=180):
        q = [(BAY * i + 1.5, 1.2, BAY * i + 2.7, 2.7) for i in range(N)]; q[3] = (BAY * 3 + 1.4, 0, BAY * 3 + 2.8, 2.6); facade(m, "harbour_back", L, F1, q, .35); [louvres(m, *h, "paint_green", .1) if i != 3 else plank_door(m, *h, "door_maroon", 2, .14) for i, h in enumerate(q)]
        q = [(BAY * i + 1.4, .7, BAY * i + 2.8, 2.3) for i in range(N)]
        with m.at(0, 0, F1): facade(m, "harbour_back", L, F2 + .2, q, .35, 2.7, floor=F1); [sash(m, *h, 3, 3, y=.14, missing=((i % 3, i % 2),) if i % 2 else ()) for i, h in enumerate(q)]
    # floor of the overhang: joists, boards, and the long beam on the posts
    z = F1 + .1; m.quad("floor_boards", (a, yj, z + .16), (-a, yj, z + .16), (-a, y0 + .1, z + .16), (a, y0 + .1, z + .16)); m.box("wood_black", (0, yj + .28, z - .02), (L, .16, .2), along="x")
    for x in np.arange(-a + .2, a, .7): m.box("wood_black", (x, (yj + y0) / 2, z + .09), (.09, JUT, .15), 1, "y")
    for i in range(N + 1):
        x = min(max(-a + BAY * i, -a + .14), a - .14); m.tube("iron_green", [(x, yj + .28, .12), (x, yj + .28, .5), (x, yj + .28, .52), (x, yj + .28, z - .12)], [.075, .075, .05, .045], 10);
        for t in (0, 180, 90): (t == 0 and i == N) or (t == 180 and i == 0) or scroll(m, "iron_green", x, yj + .28, z - 1.05, .92, t)
    for i in range(N): cable(m, "iron_rust", (-a + BAY * i, yj + .28, 3.35), (-a + BAY * (i + 1), y0, 3.7), .06, .009)
    # the timber storey
    with m.at(-a, yj, z + .16):
        wins = []
        for i in range(N): c = BAY * i + BAY / 2; w = 1.0 if i != 4 else 1.35; wins.append((c - w, .95, c + w, 2.65 if i != 4 else 2.85))
        facade(m, "flaked_white", L, F2, wins, .16, back=True); m.box("flaked_panel", (L / 2, -.03, .42), (L, .06, .84)); m.box("wood_grey", (L / 2, -.05, .06), (L + .1, .12, .14), along="x"); m.box("flaked_panel", (L / 2, -.045, .87), (L, .11, .07), 1, "x")
        for i, (x0, zb, x1, zt) in enumerate(wins):
            surround(m, "flaked_panel", (x0, zb, x1, zt), .1, .05); c = (x0 + x1) / 2
            if i == 4:  # casements that stand open
                m.quad("dark_room", (x0, 1.2, zb - .4), (x1, 1.2, zb - .4), (x1, 1.2, zt + .3), (x0, 1.2, zt + .3)); m.box("wood_grey", (c, .1, zt - .3), (x1 - x0, .04, .55), 1)
                for s, t in ((-1, -112), (1, 74)):
                    with m.at(x0 if s < 0 else x1, 0, 0, turn=t if s < 0 else t): sash(m, *((0, zb + .02, 1.1, zt - .02) if s < 0 else (-1.1, zb + .02, 0, zt - .02)), 1, 4, "paint_white_old", "old_glass", 0, .08)
            else: [sash(m, p, zb, p + w, zt, 1 if i != 1 else 2, 4, "paint_white_old", "old_glass", .06, .08, missing=miss) for p, w, miss in ((x0, (x1 - x0) / 2, ((0, 0),) if i in (0, 5) else ()), (c, (x1 - x0) / 2, ((0, 2),) if i == 3 else ()))]
            if m.level < 2 and i in (1, 3, 5): m.box("wood_black", (c + .1, -.026, .5), (.62, .08, .42), 1); m.box("wood_grey", (c + .1, -.05, .5), (.5, .06, .05), 2)
        for i in range(2 * N + 1): x = min(max(BAY / 2 * i, .08), L - .08); (m.box("flaked_panel", (x, -.05, F2 / 2), (.13, .1, F2), 1) if i % 2 == 0 else m.box("flaked_panel", (x, -.055, .42), (.09, .07, .7), 1))
        for i in range(4 * N): m.box("flaked_panel", (BAY / 4 * (i + .5), -.07, .46), (.72, .025, .5), 2)
    for s in (-1, 1):
        with m.at(s * a, yj if s > 0 else y0, z + .16, turn=90 * s): facade(m, "flaked_white", JUT, F2, [(.8, .95, 1.9, 2.6)], .16, 1.3); sash(m, .8, .95, 1.9, 2.6, 2, 4, "paint_white_old", y=.06, t=.08); m.box("flaked_panel", (JUT / 2, -.03, .42), (JUT, .06, .84)); surround(m, "flaked_panel", (.8, .95, 1.9, 2.6), .1, .05)
    # roof: one gable along the street, with deep eaves on struts
    zt = z + .16 + F2; ridge = 0; f, b = yj - 1.25, DEEP / 2 + .8; top = zt + 2.9; yr = (yj + DEEP / 2) / 2; e = a + .55; zf, zb = zt - .12, zt - .12
    slope(m, "old_tiles", (-e, f, zf), (e, f, zf), (e, yr, top), (-e, yr, top), .08); slope(m, "old_tiles", (e, b, zb), (-e, b, zb), (-e, yr, top), (e, yr, top), .08); eaves(m, "old_tiles", (-e, f, zf), (e, f, zf), (0, yr - f, top - zf)); eaves(m, "old_tiles", (e, b, zb), (-e, b, zb), (0, yr - b, top - zb)); m.tube("old_tiles", [(-e, yr, top), (e, yr, top)], .11, 8, 1, uv=.6)
    m.tube("iron_green", [(-e, f - .07, zf - .06), (e, f - .07, zf - .14)], .075, 8, 1); m.box("wood_black", (0, f + .03, zf - .12), (2 * e, .05, .16), along="x")
    for i in range(2 * N + 1): x = -a + .1 + (L - .2) * i / (2 * N); m.beam("wood_black", (x, yj, zt - .75), (x, f + .2, zf - .14), .07, detail=1); m.box("wood_black", (x, (f + yj) / 2, zf - .06), (.07, yj - f, .1), 2, "y")
    for s in (-1, 1):
        k = [(s * a, yj, zt - .02), (s * a, DEEP / 2, zt - .02), (s * a, yr, top - .1)]; k = k if s > 0 else [k[1], k[0], k[2]]; m.mesh("flaked_white", k, [(0, 1, 2)], [(q[1], q[2]) for q in k]); [m.beam("wood_black", (s * e, p[0], p[1] - .1), (s * e, yr, top - .1), .05, .2) for p in ((f, zf), (b, zb))]
    m.tube("iron_rust", [(-a - .06, f + .1, zf - .2), (-a - .06, yj + .1, zf - .9), (-a - .06, yj + .15, z), (-a - .1, y0 - .1, z - .6), (-a - .1, y0 - .1, .2)], .05, 8, 1)
    clump(m, (a - 1.2, y0 - .12, .12), .22, 12, "leaf_fine", .24, seed=2); clump(m, (-3.2, f + .1, zf + .1), .16, 8, "leaf_fine", .2, seed=3)
export_scenery("old_trading_house", make, dict(category="buildings", title="Old trading house, harbour quarter", style="Jakarta, timber storey on iron posts"), views=((-34, 3), (160, 11), (0, 3), (38, 5)), zoom=1.18)
