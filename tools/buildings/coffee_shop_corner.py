"""Neighbourhood coffee shop: cream walls on a teal base, a striped awning, an order window, and benches. The front faces -Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    b.part = "ground"; b.box("paving_grey", -4.6, 4.6, -6.2, 3.8, 0, .12); W = 4; Y = -3; H = 3.9; q = [(-W, Y), (W, Y), (W, 3.4), (-W, 3.4)]
    b.part = "walls"; b.wall("wall_cream", (-W, Y), (W, Y), .12, H, [(.7, 2.0, .0, 2.4, False), (3.2, 7.3, .95, 2.4, False)], depth=.2, back="glass_blue", bars=(3, 1), bar_mat="wood_warm"); [b.wall("wall_cream", q[i], q[(i + 1) % 4], .12, H) for i in (1, 2, 3)]
    for x in (-W, W): b.box("paint_teal", x - .03, x + .03, Y, 3.43, .12, .85)
    for x0, x1 in ((-W - .03, -W + .68), (-W + 2.02, W + .03)): b.box("paint_teal", x0, x1, Y - .05, Y + .02, .12, .85)
    b.part = "roof"; b.face("roof_slab", (-W, Y, H - .3), (W, Y, H - .3), (W, 3.4, H - .3), (-W, 3.4, H - .3)); b.strip("paint_teal", q, H - .2, H + .08, .1)
    b.part = "awning"; n = b.pick(16, 16, 1); T, B = (Y - .02, 3.05), (Y - 1.35, 2.5)  # canvas in stripes on two arms
    for i in range(n): x0, x1 = [-W + .25 + (2 * W - .5) * k / n for k in (i, i + 1)]; m = "paint_red" if i % 2 == 0 else "sign_white"; b.face(m, (x0, B[0], B[1]), (x1, B[0], B[1]), (x1, T[0], T[1]), (x0, T[0], T[1])); b.face(m, (x0, T[0], T[1] - .02), (x1, T[0], T[1] - .02), (x1, B[0], B[1] - .02), (x0, B[0], B[1] - .02)); b.box(m, x0, x1, B[0] - .015, B[0], B[1] - .22, B[1])
    [b.rod("steel_dark", (x, B[0] + .05, B[1] - .03), (x, Y, B[1] - .03), .018, 4) for x in (-W + .3, W - .3)] if b.level < 2 else None
    b.part = "sign"; b.box("wood_dark", -2.1, 2.1, Y - .12, Y, 3.14, 3.74, bottom=True); b.text("sign_white", "KEDAI KOPI", (0, Y - .14, 3.27), .42, depth=.04)
    b.part = "counter"; b.box("wood_warm", -.85, 3.35, Y - .42, Y + .02, .98, 1.06, bottom=True)
    for x in (.3, 2.3): b.box("wood_warm", x - .7, x + .7, Y - 2.3, Y - 1.9, .5, .57, bottom=True); [b.box("wood_dark", x + s * .55 - .05, x + s * .55 + .05, Y - 2.27, Y - 1.93, .12, .5) for s in (-1, 1)]
    if FINE:  # round pots with a rim, and a clipped ball on a stem
        for x in (-3.75, -1.55): b.lathe("pot_clay", [(0, .121), (.165, .121), (.178, .13), (.226, .45), (.256, .455), (.264, .47), (.264, .525), (.254, .538), (.236, .538), (.228, .528), (.224, .49)], x, Y - .55, 56); b.lathe("soil", [(.226, .50), (.12, .512), (0, .516)], x, Y - .55, 24); b.rod("wood_dark", (x, Y - .55, .5), (x, Y - .55, .86), .019, 12); b.lathe("hedge", [(0, .67)] + [(.33 * math.sin(a), 1.0 - .33 * math.cos(a)) for a in np.linspace(.2, 2.94, 11)] + [(0, 1.33)], x, Y - .55, 20)
    elif b.level < 2:
        for x in (-3.75, -1.55): b.lathe("tiles_red", [(.2, .12), (.26, .5), (.22, .52)], x, Y - .55, b.pick(14, 7)); b.lathe("hedge", [(.05, .5), (.3, .75), (.34, 1.0), (.18, 1.25), (0, 1.3)], x, Y - .55, b.pick(10, 6), smooth=False)
export_landmark(sys.argv[sys.argv.index("--") + 1], "coffee_shop_corner", build, dict(title="Neighbourhood coffee shop", style="cream walls, striped awning, and an order window; invented"), photo_=((28, 9), (0, 4), (58, 24), (205, 12)), spacing=2.2, category="buildings")
