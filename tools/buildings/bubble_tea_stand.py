"""Boboru, an invented bubble tea stand with a giant cup on the roof."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from shops import *
clear_scene()
def cup(m, s=1.0, z=0):
    k = lambda L: [(r * s, z + h * s) for r, h in L]; wrap(m, "cup_print", k([(.034, 0), (.045, .115)]), 30); m.lathe("shop_glass" if s < 2 else "cap_white", k([(.045, .115), (.0475, .117), (.0475, .123), (.044, .135), (.03, .149), (.008, .153)]), 26); m.tube("pink", [(.004 * s, 0, z + .12 * s), (.016 * s, 0, z + .215 * s)], .0055 * s, 10)
def make(m):
    W, D = 2.4, 1.3; m.box("lavender", (0, 0, .5), (W, D - .3, .84)); m.box("pink", (0, -D / 2 + .13, .5), (W - .16, .02, .66)); m.box("cap_white", (0, 0, .95), (W + .12, D, .06)); m.box("metal_dark", (0, 0, .04), (W - .1, D - .4, .08)); [m.box("lavender", (-1.0 + i * .2, -D / 2 + .115, .5), (.07, .02, .66), 1) for i in range(11)]
    P4 = [(x, y) for x in (-W / 2 + .06, W / 2 - .06) for y in (-D / 2 + .08, D / 2 - .08)]; [m.box("cap_white", (x, y, 1.62), (.06, .06, 1.3)) for x, y in P4]
    m.box("lavender", (0, 0, 2.3), (W + .1, D + .1, .1)); sign(m, "boboru_sign", 0, 2.6, 2.4, .46, "lavender", -D / 2 - .02, .1)
    n = 12
    for i in range(n): a, b = -W / 2 - .05 + (W + .1) * i / n, -W / 2 - .05 + (W + .1) * (i + 1) / n; c = "pink" if i % 2 else "cap_white"; y0, y1 = -D / 2 - .04, -D / 2 - .62; m.quad(c, (a, y1, 2.02), (b, y1, 2.02), (b, y0, 2.3), (a, y0, 2.3)); m.quad(c, (b, y1, 2.0), (a, y1, 2.0), (a, y0, 2.28), (b, y0, 2.28)); m.quad(c, (a, y1, 1.9), (b, y1, 1.9), (b, y1, 2.02), (a, y1, 2.02)); m.quad(c, (b, y1 + .004, 1.9), (a, y1 + .004, 1.9), (a, y1 + .004, 2.02), (b, y1 + .004, 2.02))
    with m.at(.55, .1): cup(m, 7, 2.35)
    board(m, "boboru_menu", -W / 2 + .5, 1.45, .62, .78, D / 2 - .1); m.box("lavender", (-W / 2 + .5, D / 2 - .07, 1.45), (.68, .05, .84))
    for i, c in enumerate(("milk_tea", "lavender", "gas_green", "amber")):
        with m.at(.0 + i * .27, .2, .98): m.lathe("metal_dark", [(.0, 0), (.1, 0), (.1, .1)], 20, 1); m.lathe(c, [(.095, .1), (.095, .4), (.0, .4)], 24); m.lathe("cap_white", [(.1, .4), (.1, .44), (0, .455)], 24); m.tube("metal_dark", [(0, -.09, .13), (0, -.15, .12), (0, -.16, .08)], .014, 8, 1)
    for i in range(7):
        with m.at(-.95 + i * .13, -.42 + .03 * (i % 2), .98): cup(m)
    with m.at(-.45, .15, .98): m.box("metal", (0, 0, .17), (.26, .3, .34)); m.box("pink", (0, -.152, .24), (.2, .01, .12), 1)
    with m.at(.2, -.35, .98): m.lathe("metal", [(.09, 0), (.12, .08), (.125, .08)], 24); m.lathe("pearl", [(.115, .065), (.08, .085), (0, .095)], 24)
    [m.tube("rubber_black", [(x - .02, y, .08), (x + .02, y, .08)], .075, 16) for x in (-W / 2 + .2, W / 2 - .2) for y in (-.3, .3)]
    for x in (-.8, 0, .8): m.tube("bulb", [(x, -.2, 2.24), (x, -.2, 2.18), (x, -.2, 2.12)], [.015, .04, .01], 12, 1)
export_scenery("bubble_tea_stand", make, dict(category="buildings", title="Bubble tea stand", brand="Boboru"), ((28, 8), (205, 12)), 1.1)
