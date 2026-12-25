"""Traffic light with an overhead arm and a countdown timer, for traffic that keeps left. Drivers see the -Y side."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def head(b, x, z, y=-.22):
    b.box("steel_dark", x - .2, x + .2, y - .12, y + .12, z, z + 1.12, bottom=True); b.box("steel_dark", x - .34, x + .34, y + .1, y + .13, z - .14, z + 1.26, bottom=True)
    for i, m in enumerate(("lamp_green", "lamp_amber", "lamp_red")):
        c = z + .2 + i * .36; n = b.pick(20, 10, 6); b.face(m, *[(x + .13 * math.cos(t), y - .125, c + .13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
        if b.level == 0:  # hoods
            arc = [(x + .15 * math.cos(t), c + .15 * math.sin(t)) for t in np.linspace(-.2, math.pi + .2, 11)]
            for (x0, z0), (x1, z1) in zip(arc, arc[1:]): b.face("steel_dark", (x0, y - .12, z0), (x1, y - .12, z1), (x1, y - .32, z1), (x0, y - .32, z0)); b.face("steel_dark", (x0, y - .32, z0 - .005), (x1, y - .32, z1 - .005), (x1, y - .12, z1 - .005), (x0, y - .12, z0 - .005))
def build(b):
    n = b.pick(16, 8, 5); b.part = "pole"; b.box("concrete", -.3, .3, -.3, .3, 0, .22); b.lathe("steel_white", [(.13, .2), (.10, 6.1), (0, 6.16)], 0, 0, n)
    if b.level < 2:
        for i in range(5): b.lathe("paint_yellow" if i % 2 == 0 else "steel_dark", [(.137, .3 + i * .3), (.135, .6 + i * .3)], 0, 0, n, top=False)
    b.part = "arm"; a = [(0, 0, 5.1), (1.2, 0, 5.75), (2.6, 0, 6), (5.4, 0, 6.05)]
    for p, q in zip(a, a[1:]): b.rod("steel_white", p, q, .065, b.pick(10, 6, 4))
    b.part = "signals"; head(b, 4.9, 5.0); head(b, 0, 2.7, -.3)
    b.box("steel_dark", 3.35, 4.25, -.3, -.12, 5.2, 5.95, bottom=True); b.text("lamp_red", "27", (3.8, -.31, 5.36), .42, depth=.02)
    b.box("cladding_grey", -.2, .2, .12, .36, .9, 1.5, bottom=True)
export_landmark(sys.argv[sys.argv.index("--") + 1], "traffic_light", build, dict(title="Traffic light with countdown timer", style="Indonesian city junction"), photo_=((32, 6), (0, 3), (150, 10), (290, 8)), spacing=3.4, category="street")
