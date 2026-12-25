"""Kopi Tuku style neighbourhood coffee shop: plain white front, black sign, order window, and benches. The front faces -Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    b.part = "ground"; b.box("paving_grey", -4.6, 4.6, -6.2, 3.8, 0, .12); W = 4; Y = -3; H = 4.1
    b.part = "walls"; b.wall("paint_white", (-W, Y), (W, Y), .12, H, [(.6, 3.9, .95, 2.6, False), (4.7, 7.3, .0, 2.7, False)], depth=.2, back="glass_blue", bars=(2, 0), bar_mat="wood_dark"); b.wall("paint_white", (W, Y), (W, 3.4), .12, H); b.wall("paint_white", (W, 3.4), (-W, 3.4), .12, H); b.wall("paint_white", (-W, 3.4), (-W, Y), .12, H)
    b.part = "roof"; b.face("roof_slab", (-W, Y, H - .3), (W, Y, H - .3), (W, 3.4, H - .3), (-W, 3.4, H - .3)); q = [(-W, Y), (W, Y), (W, 3.4), (-W, 3.4)]; b.strip("paint_white", q, H - .25, H + .06, .08)
    for x in (-2, 1.6): b.box("cladding_grey", x - .5, x + .5, 1, 1.6, H - .3, H + .5)
    b.part = "awning"; b.box("steel_dark", -W + .3, W - .3, Y - 1.5, Y, 2.85, 2.95, bottom=True); [b.rod("steel_dark", (x, Y - 1.45, 2.95), (x, Y, 3.7), .02, 4) for x in (-3.5, 0, 3.5)]
    b.part = "sign"; b.text("steel_dark", "Tuku", (0, Y - .14, 3.08), .62, depth=.08); b.box("steel_dark", W, W + .9, Y + .1, Y + .2, 2.9, 3.7, bottom=True); b.text("sign_white", "Tuku", (W + .45, Y + .09, 3.18), .28, depth=.02)
    b.part = "counter"; b.box("wood_warm", -3.5, .05, Y - .38, Y + .02, .98, 1.06, bottom=True)
    for x in (-3, -1.4): b.box("wood_warm", x - .6, x + .6, Y - 2.3, Y - 1.9, .5, .57, bottom=True); [b.box("steel_dark", x + s * .5 - .03, x + s * .5 + .03, Y - 2.25, Y - 1.95, .12, .5) for s in (-1, 1)]
    if b.level < 2:
        for x in (2.9, 3.6): b.lathe("tiles_red", [(.16, .12), (.24, .6), (.2, .62)], x, Y - 1.9, b.pick(14, 7)); b.lathe("hedge", [(.05, .6), (.34, .9), (.38, 1.2), (.2, 1.55), (0, 1.6)], x, Y - 1.9, b.pick(10, 6), smooth=False)
        for x in (-2.8, -.9, 1.9): b.rod("steel_dark", (x, Y - 1, 2.85), (x, Y - 1, 2.62), .012, 4); b.lathe("lamp_amber", [(0, 2.44), (.07, 2.5), (.05, 2.62)], x, Y - 1, b.pick(10, 6))
export_landmark(sys.argv[sys.argv.index("--") + 1], "kopi_tuku", build, dict(title="Neighbourhood coffee shop, Kopi Tuku", style="white shopfront; plain lettering, not the brand's logo", trademark="Tuku is a trademark of its owner; this is an unofficial model"), photo_=((28, 9), (0, 4), (58, 24), (205, 12)), spacing=2.2, category="buildings")
