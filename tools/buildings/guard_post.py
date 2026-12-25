"""Village night-watch post (pos ronda) with a wooden slit drum."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D, Z = 2.6, 2.2, .55
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2): m.box("concrete", (x, y, .09), (.3, .3, .18)); m.box("timber", (x, y, 1.35), (.11, .11, 2.5))
    for i in range(13): m.box("planks_warm", (0, -D / 2 + .05 + i * (D - .1) / 12, Z), (W + .1, .165, .035), 0 if m.level == 0 else 0, "x")
    for y in (-D / 2, D / 2): m.box("timber", (0, y, Z - .08), (W, .07, .12), along="x"); m.box("timber", (0, y, 2.52), (W + .2, .09, .12), along="x")
    for x in (-W / 2, W / 2): m.box("timber", (x, 0, Z - .08), (.07, D, .12), along="y"); m.box("timber", (x, 0, 2.52), (.09, D + .2, .12), along="y")
    with m.at(W / 2, D / 2, Z, turn=180): m.wall("bamboo", W, 1.9, thick=.04)
    for x, y, t in ((W / 2, -D / 2, 90), (-W / 2, D / 2, -90)):
        with m.at(x, y, Z, turn=t): m.wall("bamboo", D, .8, thick=.04); m.box("timber", (D / 2, .02, .82), (D, .08, .05), along="x")
    with m.at(0, 0, 2.55): m.hip_roof("thatch", W, D, 0, 1.15, .9, .55, .12, "timber", False); m.tube("thatch", [(-.6, 0, 1.13), (.6, 0, 1.13)], .13, 10)
    for s in (-1, 1): m.box("timber", (0, -D / 2 - .3 * 1, .28), (1.0, .3, .05), along="x") if s > 0 else None; m.box("timber", (s * .42, -D / 2 - .3, .13), (.06, .26, .26))
    with m.at(W / 2 + .25, -D / 2 - .02, 1.5): m.tube("timber", [(0, 0, -.42), (0, 0, -.38), (0, 0, .33), (0, 0, .38), (0, 0, .42)], [.05, .095, .095, .06, .03], 16); m.box("metal_dark", (0, -.09, -.02), (.028, .02, .5)); m.tube("metal_dark", [(0, 0, .42), (0, 0, .95)], .008, 6, 1); m.beam("timber", (-.27, .02, .96), (.05, .02, .96), .06)
    m.box("sign_board", (0, -D / 2 - .58, 2.27), (1.5, .03, .28)); m.text("sign_text", "POS RONDA", .17, -D / 2 - .598, 2.27, depth=.004); m.tube("bulb", [(0, 0, 2.3), (0, 0, 2.22), (0, 0, 2.16)], [.015, .04, .01], 10, 1)
export_scenery("guard_post", make, dict(category="buildings", title="Night-watch post (pos ronda)"))
