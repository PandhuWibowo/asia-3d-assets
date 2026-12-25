"""Balinese split gate (candi bentar) in red brick and stone."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    # (half width towards the outside, depth, height) of each step
    steps = [(2.3, 1.9, .5), (2.05, 1.65, .28), (1.85, 1.4, 1.5), (2.0, 1.55, .16), (2.1, 1.65, .14), (1.55, 1.2, .95), (1.72, 1.36, .13), (1.8, 1.44, .12), (1.2, .98, .75), (1.36, 1.12, .11), (1.42, 1.18, .1), (.88, .76, .6), (1.02, .88, .1), (.6, .54, .5), (.72, .64, .09), (.36, .34, .45), (.46, .42, .07), (.18, .18, .42)]
    for s in (-1, 1):
        z = 0
        for i, (w, d, h) in enumerate(steps):
            stone = i in (0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 16); m.box("concrete" if stone else "brick", (s * (.95 + w / 2), 0, z + h / 2), (w, d, h))
            if i in (4, 7, 10, 12, 14):
                for t in (-1, 1): m.beam("concrete", (s * (.95 + w - .1), t * (d / 2 - .1), z + h), (s * (.95 + w + .06), t * (d / 2 + .06), z + h + .34 * (w / 2 + .25)), .13, detail=0)
            if i in (2, 5, 8):
                for t in (-1, 1): m.box("concrete", (s * (.95 + w / 2), t * (d / 2 + .015), z + h / 2), (w * .5, .05, h * .62), 1); m.box("brick", (s * (.95 + w / 2), t * (d / 2 + .035), z + h / 2), (w * .34, .05, h * .42), 1); e = m.at(s * (.95 + w / 2), t * (d / 2 + .055), z + h / 2, roll=45); e.__enter__(); m.box("concrete", (0, 0, 0), (w * .15, .05, w * .15), 2); e.__exit__(None, None, None)
            z += h
        m.box("brick", (s * 4.5, 0, .75), (2.5, .45, 1.5)); m.box("concrete", (s * 4.5, 0, 1.56), (2.6, .56, .14)); m.box("concrete", (s * 4.5, 0, .12), (2.5, .56, .24)); m.box("concrete", (s * 5.75, 0, .95), (.6, .6, 1.9)); m.box("concrete", (s * 5.75, 0, 1.95), (.74, .74, .12)); e = m.at(s * 5.75, 0, 2.0); e.__enter__(); m.lathe("concrete", [(.2, 0), (.26, .1), (.2, .28), (.07, .42), (.09, .48), (0, .6)], 16); e.__exit__(None, None, None)
    for i in range(3): m.box("concrete", (0, 0, .08 + i * .12), (1.9, 1.9 - i * .5 + .3, .16 if i == 0 else .12))
export_scenery("split_gate", make, dict(category="buildings", title="Split gate (candi bentar)"))
