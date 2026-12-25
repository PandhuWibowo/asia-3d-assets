"""Javanese joglo pavilion: open sides, four main posts, stepped tile roof."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    m.box("concrete", (0, 0, .15), (11.4, 11.4, .3)); m.box("floor_tiles", (0, 0, .42), (10.4, 10.4, .24)); [m.box("concrete", (0, s * 5.95, .1), (2.6, .5, .2)) for s in (-1, 1)]
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6): m.box("concrete", (x, y, .66), (.46, .46, .26)); m.box("timber", (x, y, 2.75), (.26, .26, 4.0)); [m.box("gold_dome", (x, y, z), (.275, .275, .05), 1) for z in (1.0, 4.1)]
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3): x, y = -4.6 + i * 3.0667, -4.6 + j * 3.0667; m.box("concrete", (x, y, .62), (.34, .34, .18)); m.box("timber", (x, y, 1.85), (.17, .17, 2.4)); [m.beam("timber", (x + s * .06, y, 2.55), (x + s * .5, y, 3.0), .08, detail=1) for s in (-1, 1) if abs(x + s * .5) < 4.7]
    for s in (-1, 1): m.box("timber", (0, s * 4.6, 3.07), (9.6, .16, .2), along="x"); m.box("timber", (s * 4.6, 0, 3.07), (.16, 9.6, .2), along="y"); m.box("timber", (0, s * 1.6, 4.35), (3.7, .2, .26), along="x"); m.box("timber", (s * 1.6, 0, 4.35), (.2, 3.7, .26), along="y")
    for k in range(4): e = 1.75 + k * .14; [(m.box("timber", (0, s * e, 4.6 + k * .13), (2 * e + .12, .12, .12), 1, "x"), m.box("timber", (s * e, 0, 4.6 + k * .13), (.12, 2 * e + .12, .12), 1, "y")) for s in (-1, 1)]
    m.box("timber", (0, 0, 5.06), (3.9, 3.9, .05), along="x")
    def ring(a, z0, b, z1):
        for t in range(4):
            with m.at(turn=90 * t): m.quad("roof_tiles", (-a, -a, z0), (a, -a, z0), (b, -b, z1), (-b, -b, z1)); m.quad("timber", (a, -a, z0 - .07), (-a, -a, z0 - .07), (-b, -b, z1 - .07), (b, -b, z1 - .07)); m.beam("timber", (-a, -a, z0 - .05), (a, -a, z0 - .05), .05, .15); m.tube("roof_tiles", [(-a, -a, z0 + .02), (-b, -b, z1 + .02)], .09, 8, 1)
    ring(5.7, 2.95, 3.6, 3.85); ring(3.65, 3.95, 2.0, 5.05)
    with m.at(0, 0, 5.05): m.hip_roof("roof_tiles", 4.0, 4.0, 0, 2.6, 1.7, .05)
    for s in (-1, 1): m.beam("roof_tiles", (s * .75, 0, 7.72), (s * 1.0, 0, 7.98), .12, .16, 1)
    with m.at(0, 0, 3.7): m.lathe("bulb", [(.02, 0), (.13, .08), (.15, .2), (.09, .32)], 16, 1); m.tube("metal_dark", [(0, 0, .3), (0, 0, 1.35)], .012, 6, 1); m.lathe("gold_dome", [(.1, .3), (.17, .33), (.05, .42)], 16, 1)
export_scenery("joglo", make, dict(category="buildings", title="Joglo pavilion"))
