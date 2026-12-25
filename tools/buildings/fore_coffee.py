"""Fore Coffee style shop: full-height glass, green fascia, and a timber pick-up counter. The front faces -Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    W, Y, D, H = 5, -3.4, 4, 4.6; q = [(-W, Y), (W, Y), (W, D), (-W, D)]; b.part = "ground"; b.box("paving_grey", -5.6, 5.6, -6.6, 4.4, 0, .12)
    b.part = "walls"; b.box("paint_white", W - .25, W, Y, D, .12, H); b.box("paint_white", -W, -W + .25, Y, D, .12, H); b.box("paint_white", -W + .25, W - .25, D - .2, D, .12, H); b.box("glass_blue", -W + .25, W - .25, Y + .15, Y + .2, .12, 3.3)
    b.part = "frame"; [b.box("steel_dark", x - .04, x + .04, Y + .06, Y + .2, .12, 3.3) for x in np.linspace(-W + .3, W - .3, 8)]; b.box("steel_dark", -W + .25, W - .25, Y + .06, Y + .2, 2.5, 2.58, bottom=True)
    b.part = "fascia"; b.box("paint_green", -W - .15, W + .15, Y - .7, Y + .3, 3.3, 4.5, bottom=True); b.text("sign_white", "Fore Coffee", (0, Y - .74, 3.62), .62, depth=.07); b.box("roof_slab", -W + .25, W - .25, Y + .3, D - .2, H - .3, H - .15)
    b.part = "counter"; b.box("wood_warm", -4.4, -1.4, Y - .35, Y + .1, 1, 1.08, bottom=True); b.box("wood_warm", -4.4, -1.4, Y - .02, Y + .1, .12, 1)
    if b.level == 0: [b.box("wood_warm", -4.4 + i * .15, -4.32 + i * .15, Y - .06, Y - .02, .15, .98) for i in range(20)]
    b.part = "seating"
    for x in (.6, 3.2):
        n = b.pick(20, 10, 6); b.lathe("wood_warm", [(0, .82), (.38, .82), (.38, .86), (0, .861)], x, Y - 1.6, n); b.lathe("steel_dark", [(.2, .12), (.03, .16), (.03, .82)], x, Y - 1.6, b.pick(12, 6, 4), top=False)
        for k in (-1, 1): b.box("paint_green", x + k * .75 - .2, x + k * .75 + .2, Y - 1.8, Y - 1.4, .54, .6, bottom=True); [b.rod("steel_dark", (x + k * .75 + i * .16, Y - 1.6 + j * .16, .12), (x + k * .75 + i * .14, Y - 1.6 + j * .14, .54), .014, 3) for i in (-1, 1) for j in (-1, 1)] if b.level < 2 else None
    b.part = "planters"; [(b.box("wood_warm", x - .6, x + .6, Y - 2.9, Y - 2.5, .12, .6), b.box("hedge", x - .55, x + .55, Y - 2.85, Y - 2.55, .6, 1.05)) for x in (-4.3, 4.6)]
export_landmark(sys.argv[sys.argv.index("--") + 1], "fore_coffee", build, dict(title="Coffee shop, Fore Coffee", style="glass shopfront with a green fascia; plain lettering, not the brand's logo", trademark="Fore Coffee is a trademark of its owner; this is an unofficial model"), photo_=((28, 9), (0, 4), (58, 24), (205, 12)), spacing=2.2, category="buildings")
