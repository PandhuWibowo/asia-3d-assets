"""Kilato 24, an invented convenience store. You can see the shelves through the glass."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from shops import *
clear_scene()
def make(m):
    W, D, H = 11.0, 8.0, 3.4; m.box("concrete", (0, -.8, .09), (W + .6, D + 2.2, .18)); m.box("shop_floor", (0, 0, .19), (W - .1, D - .1, .02)); z = .2
    for x, t, w in ((W / 2, 90, D), (-W / 2, -90, D)):
        with m.at(x, -D / 2 if t > 0 else D / 2, z, turn=t): m.wall("wall_white", w, H, ends=False); m.box("kilato_teal", (w / 2, -.015, .3), (w, .03, .6)); m.box("kilato_coral", (w / 2, -.015, .64), (w, .03, .08))
    with m.at(W / 2, D / 2, z, turn=180): m.wall("wall_white", W, H, [(8.6, 0, 9.6, 2.1)]); m.door(8.6, 9.6, 2.1, "metal", "metal", 1)
    for x, t, w in ((W / 2 - .16, -90, D), (-W / 2 + .16, 90, D)):
        with m.at(x, 0, z, turn=t): m.quad("shop_wall", (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, H), (-w / 2, 0, H))
    m.quad("shop_wall", (-W / 2, D / 2 - .16, z), (W / 2, D / 2 - .16, z), (W / 2, D / 2 - .16, z + H), (-W / 2, D / 2 - .16, z + H)); m.quad("shop_wall", (-W / 2, D / 2, z + 2.95), (W / 2, D / 2, z + 2.95), (W / 2, -D / 2, z + 2.95), (-W / 2, -D / 2, z + 2.95))
    for x in (-3.4, 0, 3.4): [m.box("light_panel", (x, y, z + 2.93), (1.6, .3, .03)) for y in (-2.2, .2, 2.4)]
    y = -D / 2; posts = (-W / 2 + .1, -3.3, -1.1, 1.1, 3.3, W / 2 - .1)
    for x in posts: m.box("kilato_teal", (x, y + .05, z + 1.4), (.2 if abs(x) > 5 else .08, .14, 2.8))
    for a, b in zip(posts[:-1], posts[1:]): m.quad("shop_glass", (a, y + .05, z + .05), (b, y + .05, z + .05), (b, y + .05, z + 2.75), (a, y + .05, z + 2.75))
    m.box("metal", (0, y + .05, z + .03), (W, .1, .06), along="x"); m.box("metal", (0, y + .05, z + 2.3), (2.2, .08, .06), 1, "x"); m.box("metal", (0, y + .04, z + 1.2), (.05, .07, 2.3)); [m.tube("metal", [(s * .14, y - .04, z + .85), (s * .14, y - .04, z + 1.45)], .016, 8, 1) for s in (-1, 1)]
    for x, k in ((-4.7, "a"), (-3.85, "b"), (3.95, "c"), (4.8, "a")): board(m, "poster_" + k, x, z + 1.75, .66, .98, y + .035, 1)
    sign(m, "kilato_sign", 0, z + 3.2, W + .1, .95 * 1.35, "kilato_teal", y - .45, .5); m.box("concrete", (0, 0, z + H + .05), (W + .1, D + .1, .12)); [m.box("wall_white", (0, s * D / 2 * .985, z + H + .3), (W, .15, .5)) for s in (1,)]; [m.box("wall_white", (s * W / 2 * .99, 0, z + H + .3), (.12, D, .5)) for s in (-1, 1)]
    for x in (-2.6, 2.2): m.box("white_plastic", (x, 1.5, z + H + .5), (1.1, .5, .75), 1)
    for x in (-3.7, -2.3): e = m.at(x, .2, z, turn=90); e.__enter__(); shelf(m, 1.8, 3); e.__exit__(None, None, None)
    for x in (-3.2, 0, 2.6): e = m.at(x, D / 2 - .45, z); e.__enter__(); shelf(m, 1.8, 3); e.__exit__(None, None, None)
    m.box("kilato_teal", (3.4, .2, z + .5), (2.6, .7, 1.0)); m.box("shelf_white", (3.4, .2, z + 1.02), (2.7, .8, .05)); m.box("metal_dark", (3.0, .15, z + 1.25), (.36, .05, .28), 1); m.box("metal_dark", (3.0, .2, z + 1.1), (.2, .2, .1), 1)
    with m.at(W / 2 + .9, y - 1.4): m.tube("metal", [(0, 0, 0), (0, 0, 5.0)], .09, 14); sign(m, "kilato_pole", 0, 4.6, 1.35, 1.8, "kilato_teal", -.12, .24, True); m.box("concrete", (0, 0, .1), (.6, .6, .2))
    for x in (-4.6, -3.9): e = m.at(x, y - .75, .18); e.__enter__(); m.lathe("kilato_coral", [(.0, .44), (.2, .44), (.2, .47), (0, .48)], 20, 1); [m.tube("metal_dark", [(.13 * math.cos(a), .13 * math.sin(a), .44), (.18 * math.cos(a), .18 * math.sin(a), 0)], .012, 6, 1) for a in (.8, 2.4, 3.9, 5.5)]; e.__exit__(None, None, None)
    [light(m, gas_cylinder, 1, x=-1.75 - i * .32, y=y - .3, z=.18) for i in range(4)]; [light(m, water_gallon, 1, x=1.7 + i * .33, y=y - .3, z=.18) for i in range(4)]
export_scenery("minimarket", make, dict(category="buildings", title="Convenience store", brand="Kilato 24"), ((26, 6), (205, 12)), 1.1)
