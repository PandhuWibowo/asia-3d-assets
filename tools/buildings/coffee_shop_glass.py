"""Glass-fronted coffee shop with a slatted timber canopy, a brick-red side wall, and yellow stools. The front faces -Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    W, Y, D, H = 5, -3.4, 4, 4.2; b.part = "ground"; b.box("paving_red", -5.6, 5.6, -6.6, 4.4, 0, .12)
    b.part = "walls"; b.box("tiles_red", -W, -W + 2.2, Y - .2, D, .12, H + .5); b.box("wall_cream", W - .25, W, Y, D, .12, H); b.box("wall_cream", -W + 2.2, W - .25, D - .2, D, .12, H); b.box("glass_blue", -W + 2.2, W - .25, Y + .15, Y + .2, .12, 3.2); b.box("roof_slab", -W + 2.2, W - .25, Y + .2, D - .2, H - .3, H - .15)
    b.part = "frame"; [b.box("wood_dark", x - .05, x + .05, Y + .04, Y + .215, .12, 3.2) for x in np.linspace(-W + 2.253, W - .303, 6)]; b.box("wood_dark", -W + 2.21, W - .26, Y + .05, Y + .208, .12, .3)
    b.part = "canopy"; b.box("wood_dark", -W + 2.2, W + .1, Y - 1.2, Y + .3, 3.2, 3.32, bottom=True); b.box("cladding_brown", -W + 2.2, W + .05, Y - .02, Y + .3, 3.32, H + .05)
    if b.level < 2: [b.box("wood_warm", x - .05, x + .05, Y - 1.24, Y + .02, 3.32, 3.5) for x in np.linspace(-W + 2.3, W, b.pick(30, 15))]
    b.part = "sign"; b.text("sign_white", "KOPI & ROTI", (1.1, Y - .06, 3.58), .46, depth=.06)
    b.part = "menu_board"; b.box("wood_dark", -W + .5, -W + 1.7, Y - .26, Y - .2, 1.1, 2.7); b.text("sign_white", "MENU", (-W + 1.1, Y - .27, 2.38), .2, depth=.01) if b.level < 2 else None
    if b.level == 0: [b.box("sign_white", -W + .65, -W + .65 + w, Y - .265, Y - .26, 2.16 - i * .13, 2.19 - i * .13) for i, w in enumerate((.75, .6, .85, .5, .7, .65, .8))]
    b.part = "seating"
    for x in (-.6, 1.5, 3.6):
        n = b.pick(16, 8, 5); b.box("wood_warm", x - .35, x + .35, Y - 2.05, Y - 1.35, .8, .85, bottom=True); b.lathe("steel_dark", [(.22, .12), (.03, .16), (.03, .8)], x, Y - 1.7, b.pick(12, 6, 4), top=False)
        for k in (-1, 1): b.lathe("paint_yellow", [(0, .54), (.19, .54), (.19, .6), (0, .601)], x + k * .66, Y - 1.7, n); [b.rod("steel_dark", (x + k * .66 + i * .16, Y - 1.7 + j * .16, .12), (x + k * .66 + i * .1, Y - 1.7 + j * .1, .54), .014, 3) for i in (-1, 1) for j in (-1, 1)] if b.level < 2 else None
    b.part = "planters"; b.box("cladding_grey", W - .5, W + .3, Y - 2.9, Y - .5, .12, .55); b.box("hedge", W - .44, W + .24, Y - 2.84, Y - .56, .55, .95)
export_landmark(sys.argv[sys.argv.index("--") + 1], "coffee_shop_glass", build, dict(title="Glass-fronted coffee shop", style="timber canopy and a tiled side wall; invented"), photo_=((28, 9), (0, 4), (58, 24), (205, 12)), spacing=2.2, category="buildings")
