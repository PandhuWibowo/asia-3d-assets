"""Three-storey shophouse (ruko), 4.5 m wide; place copies side by side to make a row."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D, F = 4.5, 11.0, 3.4; m.box("floor_tiles", (0, -D / 2 - .75, .08), (W, 1.5, .16)); m.box("concrete", (0, 0, .08), (W, D, .16))
    for s in (-1, 1): m.box("wall_b", (s * (W / 2 - .1), -.075, .16 + 1.5 * F), (.2, D - .15, 3 * F))
    with m.at(-W / 2 + .2, -D / 2 + .25, .16): w = W - .4; m.wall("wall_white", w, F, [(.12, 0, w - .12, 2.75)]); m.box("shutter", (w / 2, .1, 1.38), (w - .24, .05, 2.75), along="x"); m.box("metal", (w / 2, .06, .05), (w - .24, .08, .1), 1, "x"); [m.box("metal_dark", (x, .05, 1.38), (.06, .1, 2.75), 1) for x in (.15, w / 2, w - .15)]
    for f in (1, 2):
        z = .16 + f * F
        with m.at(-W / 2 + .2, -D / 2 + .25, z):
            q = [(.45, .75, 1.75, 2.45), (2.35, .05, 3.65, 2.45)]; m.wall("wall_white", W - .4, F, q); m.window(*q[0], "frame_white", 2); m.window(*q[1], "frame_white", 2, None)
        m.box("concrete", (0, -D / 2 - .35, z - .06), (W, 1.35, .14)); [m.tube("metal_dark", [(-W / 2 + .05, -D / 2 - .97, z + h), (W / 2 - .05, -D / 2 - .97, z + h)], .022, 8, 0 if h > .9 else 1) for h in (.12, .95)]
        for x in np.linspace(-W / 2 + .06, W / 2 - .06, 27): m.box("metal_dark", (x, -D / 2 - .97, z + .53), (.018, .018, .84), 1)
        with m.at(1.75 if f == 1 else -1.6, -D / 2 - .55, z + .02): m.box("white_plastic", (0, 0, .33), (.78, .3, .56)); m.tube("metal_dark", [(-.1, -.155, .33), (-.1, -.165, .33)], .22, 20, 1); m.box("concrete", (0, 0, .03), (.7, .3, .06), 1)
    m.box("sign_board", (0, -D / 2 - 1.08, .16 + F - .32), (W - .3, .1, .8)); m.text("sign_text", "TOKO KELONTONG", .36, -D / 2 - 1.135, .16 + F - .32)
    z = .16 + 3 * F; m.box("concrete", (0, 0, z + .06), (W, D + .2, .14)); [m.box("wall_b", (0, s * (D / 2 - .05), z + .5), (W, .16, .8)) for s in (-1, 1)]; [m.box("wall_b", (s * (W / 2 - .08), 0, z + .5), (.16, D, .8)) for s in (-1, 1)]; m.box("wall_b", (0, -D / 2 - .02, z + 1.05), (2.0, .22, .5))
    with m.at(0, D / 2, .16, turn=180):
        for f in range(3): q = [(.8, 1.0, 1.8, 2.2), (2.6, 1.0, 3.6, 2.2)]; e = m.at(-W / 2, 0, f * F); e.__enter__(); m.wall("plaster_worn", W, F, q, ends=True); [m.window(*r, "frame_white", 2) for r in q]; e.__exit__(None, None, None)
    m.box("concrete", (-.9, 2.6, z + .75), (1.9, 1.9, 1.3)); m.tube("metal", [(1.1, 3.0, z + .1), (1.1, 3.0, z + 1.1)], .5, 8, 1)
    with m.at(-.9, 2.6, z + 1.4): m.lathe("tank_orange", [(0, 0), (.62, 0), (.66, .06), *[(r, h) for i in range(5) for r, h in ((.66, .2 + i * .24), (.63, .26 + i * .24), (.66, .32 + i * .24))], (.6, 1.45), (.25, 1.62), (.25, 1.7), (0, 1.72)], 28)
    m.tube("white_plastic", [(W / 2 - .3, D / 2 + .06, .1), (W / 2 - .3, D / 2 + .06, z)], .05, 8, 1)
export_scenery("shophouse", make, dict(category="buildings", title="Shophouse (ruko)"))
