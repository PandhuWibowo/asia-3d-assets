"""Small wooden food stall (warung) with a tin roof."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D = 3.4, 2.6; m.box("concrete", (0, 0, .06), (W + .4, D + .5, .12)); P4 = [(x, y) for x in (-W / 2, W / 2) for y in (-D / 2, D / 2)]
    for x, y in P4: m.box("planks_old", (x, y, .1 + (1.3 if y < 0 else 1.11)), (.11, .11, 2.6 if y < 0 else 2.22))
    with m.at(-W / 2, -D / 2, .12): m.wall("planks_warm", W, .95, thick=.05)
    m.box("timber", (0, -D / 2 - .12, 1.1), (W + .25, .55, .05), along="x"); m.box("timber", (0, -D / 2 - .7, .5), (2.7, .28, .05), along="x"); [m.box("timber", (x, -D / 2 - .7 + y, .3), (.06, .05, .38), 1) for x in (-1.2, 1.2) for y in (-.09, .09)]
    for x, t in ((W / 2, 90), (-W / 2, -90)):
        with m.at(x, -D / 2 if t > 0 else D / 2, .12, turn=t): m.wall("planks_warm", D, 2.25, [(1.5, 0, 2.3, 1.95)] if t < 0 else [(.3, 1.05, 1.3, 1.9)], .05)
    with m.at(W / 2, D / 2, .12, turn=180): m.wall("planks_warm", W, 2.3, thick=.05)
    a, y0, y1, z0, z1 = W / 2 + .45, -D / 2 - 1.15, D / 2 + .4, 2.98, 2.38
    m.quad("roof_rusty", (-a, y0, z0), (a, y0, z0), (a, y1, z1), (-a, y1, z1)); m.quad("roof_metal", (a, y0, z0 - .03), (-a, y0, z0 - .03), (-a, y1, z1 - .03), (a, y1, z1 - .03)); [m.beam("planks_old", (x, y0 + .05, z0 - .08), (x, y1 - .05, z1 - .08), .06, .08) for x in (-a + .15, 0, a - .15)]; [m.beam("planks_old", (s * -a, y0 + k, z0 - .05), (s * a, y0 + k, z0 - .05), .04, .09) for s in (1,) for k in (.02,)]
    m.box("cloth_red", (0, y0 + .5, 2.55), (W + .1, .015, .5)); m.text("sign_text", "WARUNG MAKAN", .3, y0 + .485, 2.55, depth=.004)
    with m.at(-.75, -D / 2 - .05, 1.125):  # glass food case
        for x in (-.55, .55): [m.box("frame", (x, y, .3), (.03, .03, .6)) for y in (-.17, .17)]
        for z in (.015, .3, .6): m.box("frame", (0, 0, z), (1.13, .37, .02), 0 if z != .3 else 1, "x")
        r = m.rng
        for z in (.03, .315):
            for i in range(4): e = m.at(-.4 + i * .265, 0, z); e.__enter__(); m.lathe("white_plastic", [(.06, 0), (.115, .035), (.12, .035)], 16, 1); m.lathe(("cloth_red", "tank_orange", "leaf_grass", "timber")[(i + int(z * 9)) % 4], [(.105, .03), (.08, .07), (.001, .085)], 12, 1); e.__exit__(None, None, None)
    for i, c in enumerate(("cloth_red", "tank_orange", "white_plastic", "tarp_blue")):
        with m.at(.35 + i * .2, -D / 2 - .1, 1.125): m.lathe("window_glass" if i == 2 else c, [(.0, 0), (.07, 0), (.075, .02), (.075, .17), (.05, .2)], 14, 1); m.lathe("cloth_red", [(.055, .195), (.055, .225), (0, .228)], 14, 2)
    for j, x in enumerate((-1.5, 1.05, 1.22, 1.39)):  # sachet strings
        for i in range(9): m.box(("tarp_blue", "tank_orange", "cloth_red", "leaf_grass")[(j + i // 3) % 4], (x, -D / 2 - .32, 2.2 - i * .095), (.075, .008, .088), 2)
    m.tube("metal_dark", [(0, -.5, 2.7), (0, -.5, 2.25)], .006, 6, 1); m.lathe("bulb", [(0, 0)] * 2, 8, 2) if False else m.tube("bulb", [(0, -.5, 2.25), (0, -.5, 2.17), (0, -.5, 2.11)], [.015, .04, .01], 10, 1)
    m.box("planks_old", (0, D / 2 - .3, 1.5), (W - .2, .35, .04), 1, "x"); m.box("timber", (0, .2, .45), (.8, .3, .05), 1, "x"); [m.box("timber", (x, .2, .28), (.05, .26, .32), 1) for x in (-.33, .33)]
export_scenery("warung", make, dict(category="buildings", title="Food stall (warung)"), zoom=1.05)
