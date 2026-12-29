"""Ten-storey city apartment block with balconies, air conditioners, and rooftop tanks."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D, F, N = 21.0, 12.0, 3.1, 10; m.box("concrete", (0, 0, .15), (W + 3, D + 3, .3)); G = 3.8; bays = 6; b = W / bays; r = np.random.default_rng(11)
    with m.at(-W / 2, -D / 2, .3):
        q = [(i * b + .35, 0 if i in (2, 3) else .5, (i + 1) * b - .35, 3.0) for i in range(bays)]; m.wall("concrete", W, G, q, .3); [m.window(*e, "metal_dark", 3, None) for e in q]
    with m.at(W / 2, D / 2, .3, turn=180): m.wall("concrete", W, G, thick=.3)
    for x, t in ((W / 2, 90), (-W / 2, -90)):
        with m.at(x, -D / 2 if t > 0 else D / 2, .3, turn=t): m.wall("concrete", D, G, thick=.3)
    m.box("concrete", (0, -D / 2 - 1.3, 3.75), (8.0, 2.8, .25)); [m.box("metal_dark", (s * 3.7, -D / 2 - 2.5, 1.95), (.18, .18, 3.4)) for s in (-1, 1)]
    for f in range(N):
        z = .3 + G + f * F
        for side in (0, 180):
            with m.at(turn=side), m.at(-W / 2, -D / 2, z):
                q = [e for i in range(bays) for e in ((i * b + .4, .08, i * b + 1.7, 2.35), (i * b + 2.15, .95, i * b + 3.1, 2.35))]; m.wall("wall_white" if f % 2 else "wall", W, F, q, .2); [m.window(*e, "frame_white", 2 if k % 2 == 0 else 1, None) for k, e in enumerate(q)]
                for i in range(bays):
                    c = i * b + 1.35; m.box("concrete", (c, -.55, -.03), (2.3, 1.15, .16)); m.box("wall_b", (c, -1.09, .5), (2.3, .07, .95)); [m.box("wall_b", (c + s * 1.115, -.5275, .5), (.07, 1.055, .95)) for s in (-1, 1)]; m.box("metal_dark", (c, -1.09, 1.02), (2.34, .09, .06), 1)
                    if r.random() < .75: m.box("white_plastic", (i * b + 2.63, -.2, .45), (.75, .28, .52), 1); m.tube("metal_dark", [(i * b + 2.53, -.342, .45), (i * b + 2.53, -.35, .45)], .2, 12, 2)
                    if r.random() < .45: m.box(("cloth_red", "tarp_blue", "tank_orange", "frame_white")[r.integers(4)], (c + r.uniform(-.6, .4), -1.14, .72), (r.uniform(.4, .8), .02, .65), 1)
        for x, t in ((W / 2, 90), (-W / 2, -90)):
            with m.at(x, -D / 2 if t > 0 else D / 2, z, turn=t): q = [(D / 2 - .6, .9, D / 2 + .6, 2.3)]; m.wall("wall_b", D, F, q, .2); m.window(*q[0], "frame_white", 2)
    z = .3 + G + N * F; m.box("concrete", (0, 0, z + .08), (W + .4, D + .4, .2)); [m.box("wall", (0, s * D / 2, z + .6), (W + .3, .2, .95)) for s in (-1, 1)]; [m.box("wall", (s * W / 2, 0, z + .6), (.2, D, .95)) for s in (-1, 1)]; m.box("wall", (-3, 1, z + 1.7), (5, 4.5, 3.2)); m.box("concrete", (-3, 1, z + 3.35), (5.5, 5, .18))
    for i in range(4):
        with m.at(3.2 + (i % 2) * 2.0, .2 + (i // 2) * 2.1, z + .18): m.box("concrete", (0, 0, .25), (1.6, 1.6, .5)); e = m.at(z=.5); e.__enter__(); m.lathe("tank_orange" if i % 3 else "tarp_blue", [(0, 0), (.72, 0), (.75, .1), (.75, 1.5), (.65, 1.7), (.25, 1.9), (0, 1.92)], 20); e.__exit__(None, None, None)
    m.tube("metal", [(-3, 1, z + 3.4), (-3, 1, z + 8.5)], [.07, .02], 8)
export_scenery("apartment_block", make, dict(category="buildings", title="Apartment block"), ((34, 7), (205, 10)))
