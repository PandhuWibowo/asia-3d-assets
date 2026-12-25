"""One-storey village house with a hip roof and a porch."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D, Z, H = 8.0, 7.0, .4, 3.0
    m.box("concrete", (0, 0, Z / 2), (W + .5, D + .5, Z)); m.box("floor_tiles", (0, -D / 2 - .9, Z / 2 - .04), (W + .42, 2.3, Z - .08)); m.box("concrete", (0, -D / 2 - 2.25, .1), (1.8, .5, .2))
    front = [(.7, .9, 2.3, 2.2), (3.3, 0, 4.7, 2.2), (5.7, .9, 7.3, 2.2)]; side = [(1.0, .95, 2.2, 2.2), (4.6, .95, 5.8, 2.2)]
    with m.at(-W / 2, -D / 2, Z): m.wall("wall", W, H, front); [m.window(*q, "frame", 2, louvre=True) for q in (front[0], front[2])]; m.door(3.3, 4.7, 2.2); m.box("wall_b", (1.65, -.012, .4), (3.3, .03, .8)); m.box("wall_b", (6.35, -.012, .4), (3.3, .03, .8))
    for x, y, t in ((W / 2, -D / 2, 90), (-W / 2, D / 2, -90)):
        with m.at(x, y, Z, turn=t): m.wall("wall", D, H, side); [m.window(*q, "frame", 2) for q in side]; m.box("wall_b", (D / 2, -.012, .4), (D, .03, .8))
    back = [(1.2, .95, 2.4, 2.2), (5.6, 0, 6.5, 2.1)]
    with m.at(W / 2, D / 2, Z, turn=180): m.wall("wall", W, H, back); m.window(*back[0]); m.door(5.6, 6.5, 2.1, leaves=1)
    for x in (-3.9, -1.3, 1.3, 3.9): m.box("wall_white", (x, -D / 2 - 1.85, Z + .35), (.34, .34, .7)); m.box("timber", (x, -D / 2 - 1.85, Z + 1.55), (.15, .15, 1.75))
    m.box("timber", (0, -D / 2 - 1.85, Z + 2.5), (W + .4, .13, .2), along="x")
    with m.at(0, 0, Z + H): m.hip_roof("roof_tiles", W, D, -.12, 2.3, 2.6, .75)
    z0, z1 = Z + 2.42, Z + 2.98; a = W / 2 + .75; m.quad("roof_tiles", (-a, -D / 2 - 2.5, z0), (a, -D / 2 - 2.5, z0), (a, -D / 2 + .02, z1), (-a, -D / 2 + .02, z1)); m.quad("timber", (a, -D / 2 - 2.5, z0 - .06), (-a, -D / 2 - 2.5, z0 - .06), (-a, -D / 2, z1 - .06), (a, -D / 2, z1 - .06)); m.beam("timber", (-a, -D / 2 - 2.5, z0 - .05), (a, -D / 2 - 2.5, z0 - .05), .04, .16)
    for s in (-1, 1): m.beam("timber", (s * a, -D / 2 - 2.5, z0 - .04), (s * a, -D / 2, z1 - .04), .04, .14)
    for x in (-2.9, 2.9): m.box("timber", (x, -D / 2 - .7, Z + .43), (1.3, .42, .05), 1, "x"); [m.box("timber", (x + i * .55, -D / 2 - .7 + j * .15, Z + .2), (.05, .05, .42), 2) for i in (-1, 1) for j in (-1, 1)]
    m.tube("bulb", [(0, -D / 2 - .9, Z + 2.35), (0, -D / 2 - .9, Z + 2.47)], .045, 10, 1)
export_scenery("kampung_house", make, dict(category="buildings", title="Village house"))
