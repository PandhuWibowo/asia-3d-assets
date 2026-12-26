"""Two-storey gatehouse of an old Kerala homestead (padippura): stone columns, a passage right through, three shuttered windows, and a hipped roof of flat tiles."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
W, D, BASE, F1, F2 = 8.2, 5.4, 1.0, 3.0, 3.1  # plinth, height of the open floor, height of the room above
aged("ochre_wall", 8, .92, lambda: plaster("#ddc489", 21, damp=.25, peel=.2, streaks=.62, top=3.0, second="#c99f58", brick="#8a4a33"))
aged("ochre_low", 8, .92, lambda: plaster("#cfae74", 23, damp=.9, peel=.3, streaks=.3, top=3.0, second="#b98f55", brick="#8a4a33"))
aged("laterite", 3, .95, lambda: bricks(3, .38, .2, "#6b4a3c", "#4a443b", 24, .018, spread=.5)); aged("granite", 3, .85, lambda: plaster("#a39c8e", 25, 3, damp=.4, peel=.1, streaks=.35, under="#8a8478", brick="#7f796d"))
aged("shutter_red", 2, .7, lambda: boards("#7a3531", "#5b4334", 26, 2, .25, .22)); aged("beam_red", 2, .75, lambda: boards("#8c4a42", "#6a5140", 27, 2, .5, .25)); aged("flat_tiles", 6.8, .85, lambda: old_tiles(28, "#8d7a72", .35, .25))
def column(m, x, y, h):
    m.box("granite", (x, y, .32), (.56, .56, .64)); m.box("granite", (x, y, .69), (.48, .48, .1), 1); s = .19
    for a, b, q in ((.74, 1.25, .4), (1.25, h - .75, .34), (h - .75, h - .34, .38)): m.box("granite", (x, y, (a + b) / 2), (q, q, b - a))
    for z in (1.25, h - .75): m.box("granite", (x, y, z), (.44, .44, .07), 1)
    m.box("granite", (x, y, h - .27), (.62, .46, .14)); m.box("granite", (x, y, h - .1), (.86, .5, .2))
def make(m):
    a, b = W / 2, D / 2; pw = 1.7
    for s in (-1, 1): m.box("laterite", (s * (a / 2 + pw / 4), 0, BASE / 2 - .06), (a - pw / 2, D, BASE - .12)); m.box("granite", (s * (a / 2 + pw / 4), 0, BASE - .06), (a - pw / 2 + .06, D + .12, .12))
    m.box("granite", (0, 0, BASE / 2 - .1), (pw, D, BASE - .2))
    for y in (-1, 1):
        for i in range(4): m.box("granite", (0, y * (b + .16 + .3 * i), (BASE - .2) * (1 - i / 4) / 2), (pw + .5, .32, (BASE - .2) * (1 - i / 4)))
    with m.at(0, 0, BASE):
        # ground floor: rooms left and right of the passage, set back behind the columns
        back = 1.25
        for s in (-1, 1):
            with m.at(-a if s < 0 else pw / 2 + .28, -b + back, 0): w = a - pw / 2 - .28; facade(m, "ochre_low", w, F1, [], .25, 0 if s < 0 else 4)
            with m.at(a if s < 0 else -pw / 2 - .28, b, 0, turn=180): w = a - pw / 2 - .28; facade(m, "ochre_low", w, F1, [(1.0, 1.0, 1.9, 2.1)], .25, 2 if s < 0 else 5); louvres(m, 1.0, 1.0, 1.9, 2.1, "shutter_red", .1)
            with m.at(s * a, -b + back if s > 0 else b, 0, turn=90 * s): facade(m, "ochre_low", D - back, F1, [], .25, 1.5)
            m.quad("ochre_low", *[(s * (pw / 2 + .28), y, z) for y, z in (((b, 0), (-b + back, 0), (-b + back, F1), (b, F1)) if s > 0 else ((-b + back, 0), (b, 0), (b, F1), (-b + back, F1)))])
            for y in (-b + back + .02, b - .12): m.box("beam_red", (s * (pw / 2 + .16), y, 1.32), (.24, .24, 2.64))
            column(m, s * (pw / 2 + .3), -b + .3, F1); m.box("ochre_low", (s * (a - .16), -b + .3 + (back - .3) / 2 - .15, F1 / 2), (.32, back, F1)); m.box("granite", (s * (a + pw / 2 + .6) / 2, -b + .32, .22), (a - pw / 2 - .62, .3, .44), 0)
        for y in (-b + back + .02, b - .12): m.box("beam_red", (0, y, 2.78), (pw + .56, .26, .3), along="x"); m.box("beam_red", (0, y, 2.97), (pw + .9, .3, .1), 1, "x")
        m.quad("wood_grey", (a, -b, F1 - .02), (-a, -b, F1 - .02), (-a, b, F1 - .02), (a, b, F1 - .02))
        if m.level < 2: [m.box("beam_red", (x, 0, F1 - .1), (.12, D - .3, .16), 1, "y") for x in np.linspace(-a + .4, a - .4, 12)]
        for z in (.35, .75, 1.1): m.tube("wood_black", [(-pw / 2, b - .35, z), (pw / 2, b - .35, z)], .035, 6, 1)  # the low gate at the far end
        for x in (-pw / 2 + .06, 0, pw / 2 - .06): m.box("wood_black", (x, b - .35, .6), (.07, .07, 1.2), 1)
        # beam and cornice between the storeys
        m.box("beam_red", (0, 0, F1 + .1), (W + .16, D + .16, .2), along="x"); m.box("granite", (0, 0, F1 + .25), (W + .36, D + .36, .1)); m.box("ochre_wall", (0, 0, F1 + .36), (W + .14, D + .14, .12))
        z = F1 + .4; wins = lambda w: [(c - .52, .92, c + .52, 1.98) for c in (w * .205, w * .5, w * .795)]
        for t, w, x, y, u in ((0, W, -a, -b, 0), (90, D, a, -b, 2.6), (180, W, a, b, 4.1), (-90, D, -a, b, 1.2)):
            holes = wins(w) if w == W else [wins(w)[1]]
            with m.at(x, y, z, turn=t):
                facade(m, "ochre_wall", w, F2, holes, .3, u)
                for k, (x0, z0, x1, z1) in enumerate(holes):
                    c = (x0 + x1) / 2; m.quad("dark_room", (x0, .22, z0), (x1, .22, z0), (x1, .22, z1), (x0, .22, z1)); [m.box("beam_red", p, q, 1) for p, q in (((x0 + .03, .06, (z0 + z1) / 2), (.07, .14, z1 - z0)), ((x1 - .03, .06, (z0 + z1) / 2), (.07, .14, z1 - z0)), ((c, .065, z0 + .03), (x1 - x0 - .02, .125, .07)), ((c, .065, z1 - .03), (x1 - x0 - .02, .125, .07)))]
                    ajar = t == 0 and k == 2
                    if ajar: [m.tube("wood_black", [(q, .1, z0), (q, .1, z1)], .016, 6, 1) for q in np.linspace(x0 + .15, x1 - .15, 6)]
                    for s in (-1, 1):
                        with m.at(c + s * .49, .015, (z0 + z1) / 2, turn=s * (-62 if ajar and s > 0 else 0)):
                            for q in (-1, 1): m.box("shutter_red", (-s * .245, 0, q * .245), (.47, .045, .47)); m.box("shutter_red", (-s * .245, -.03, q * .245), (.33, .02, .33), 2)
                for x_ in (.17, w - .17): m.box("ochre_wall", (x_, -.035, F2 / 2), (.34, .07, F2), 1)
                m.box("ochre_wall", (w / 2, -.055, F2 - .3), (w + .08, .11, .09), 1); m.box("ochre_wall", (w / 2, -.04, .55), (w - .72, .08, .07), 1)
        z += F2
        if m.level < 2: [m.box("wood_grey", (x, s * (b + .35), z - .02), (.08, .8, .1), 1, "y") for s in (-1, 1) for x in np.linspace(-a + .2, a - .2, 14)]; [m.box("wood_grey", (s * (a + .35), y, z - .02), (.8, .08, .1), 1, "x") for s in (-1, 1) for y in np.linspace(-b + .2, b - .2, 9)]
        hipped(m, "flat_tiles", W + 1.7, D + 1.7, z - .1, 2.15, 4.6, "wood_black", .14)
    for x, y, s in ((-3.6, -b - .15, .3), (3.0, -b - .12, .24), (a + .1, .6, .28)): clump(m, (x, y, .05), s, 18, "leaf_round", .26, seed=x * 5 + 40)
    clump(m, (-2.4, -b - .12, BASE + F1 + .36), .15, 9, "leaf_fine", .18, hang=.2, seed=8)
export_scenery("kerala_gatehouse", make, dict(category="buildings", title="Kerala gatehouse (padippura)", style="South India, two storeys over a passage"), views=((22, 4), (200, 10), (0, 2), (-55, 8)), zoom=1.1)
