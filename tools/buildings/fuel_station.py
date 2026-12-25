"""Baranaga, an invented fuel station: canopy, four pumps, price totem, and office."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from shops import *
clear_scene()
def make(m):
    W, D, H = 15.0, 9.0, 5.0; m.box("concrete", (0, 0, .04), (22, 15, .08)); m.box("frame_white", (0, 0, H + .4), (W, D, .72)); m.box("shop_wall", (0, 0, H + .02), (W - .3, D - .3, .06))
    for t, a, b in ((0, W, D), (90, D, W), (180, W, D), (270, D, W)):
        with m.at(turn=t): board(m, "baranaga_sign", 0, H + .4, a + .04, .8 if a == W else .8, -b / 2 - .02, uv=(0, 0, 1, 1) if a == W else (.2, 0, .8, 1))
    [m.box("light_panel", (x, y, H - .02), (.9, .9, .04)) for x in (-5, 0, 5) for y in (-2.4, 2.4)]
    for x in (-4.2, 4.2):
        m.box("frame_white", (x, 0, H / 2), (.5, .5, H)); m.box("violet", (x, 0, .75), (.54, .54, 1.2)); m.box("amber", (x, 0, 1.39), (.55, .55, .08)); m.box("concrete", (x, 0, .18), (1.3, 5.6, .2)); [m.box("amber", (x, s * 2.8, .19), (1.3, .06, .2), 1) for s in (-1, 1)]
        for y in (-1.75, 1.75):
            with m.at(x, y, .28):
                m.box("violet", (0, 0, .1), (.62, .94, .2)); m.box("frame_white", (0, 0, 1.0), (.56, .88, 1.64)); m.box("violet", (0, 0, 1.86), (.62, .94, .1))
                for t in (90, -90):
                    with m.at(turn=t): board(m, "pump_face", 0, 1.0, .84, 1.5, -.284)
                for s in (-1, 1):
                    for i, c in enumerate(("tarp_blue", "cap_green", "cap_red")): u, q = s * .33, -.28 + i * .28; m.box(c, (u, q, .82), (.05, .06, .2), 1); m.tube("rubber_black", [(u, q, .74), (s * .42, q, .45), (s * .44, q + .03, .22), (s * .38, q + .06, .3), (s * .3, q + .1, 1.5)], .014, 8, 1); m.tube("metal", [(u, q, .9), (s * .38, q, .98), (s * .43, q, .92)], .012, 6, 2)
        for y in (-3.05, 3.05): m.tube("amber", [(x, y, .05), (x, y, .85)], .06, 12, 1)
    with m.at(-9.4, -6.3): m.box("concrete", (0, 0, .15), (2.0, .8, .3)); sign(m, "baranaga_totem", 0, 2.85, 1.9, 5.05, "violet", -.18, .36, True)
    with m.at(7.0, 5.4, .08, turn=0):
        m.box("concrete", (0, 0, .06), (4.6, 3.4, .12)); e = m.at(-2.1, -1.5, .12); e.__enter__(); m.wall("wall_white", 4.2, 2.8, [(.3, .9, 2.2, 2.2), (2.8, 0, 3.7, 2.1)]); m.window(.3, .9, 2.2, 2.2, "metal", 2, None); m.door(2.8, 3.7, 2.1, "metal", "violet", 1); e.__exit__(None, None, None)
        for x, t, w in ((2.1, 90, 3.0), (-2.1, -90, 3.0)): e = m.at(x, -1.5 if t > 0 else 1.5, .12, turn=t); e.__enter__(); m.wall("wall_white", w, 2.8); e.__exit__(None, None, None)
        e = m.at(2.1, 1.5, .12, turn=180); e.__enter__(); m.wall("wall_white", 4.2, 2.8); e.__exit__(None, None, None); m.box("violet", (0, 0, 3.05), (4.7, 3.5, .3)); m.box("amber", (0, 0, 2.88), (4.72, 3.52, .06))
    [m.box("frame_white", (x, 0, .085), (.12, 11, .012), 1) for x in (-7.2, 0, 7.2)]
    for x in (-3.4, 3.4): m.lathe("cap_red", [(0, 0)] * 2, 8, 2) if False else m.tube("cap_red", [(x, .45, .3), (x, .45, .72), (x, .45, .8)], [.075, .075, .03], 14, 1)
export_scenery("fuel_station", make, dict(category="buildings", title="Fuel station", brand="Baranaga"), ((-24, 6), (160, 14)), 1.2)
