"""Entrance of a gated housing cluster: portal, guard post, barriers, and planted walls. Cars drive along Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    b.part = "portal"
    for x0, x1 in ((-9.2, -7.6), (7.6, 9.2)): b.box("stone_dark", x0, x1, -1, 1, 0, 6.2)
    b.box("wall_cream", -10, 10, -1.4, 1.4, 6.2, 7.3, bottom=True); b.box("wood_warm", -7.6, 7.6, -1.2, 1.2, 5.9, 6.2, bottom=True); b.box("wall_cream", -10.6, -9.2, -.6, .6, 0, 8.4)
    if b.level == 0:
        for i in range(48): x = -7.4 + i * 14.8 / 47; b.box("wood_warm", x - .06, x + .06, -1.5, -1.4, 6.3, 7.2, bottom=True)
    b.part = "guard_post"; b.box("concrete", -1.6, 1.6, -2.6, 2.6, 0, .2); b.box("wall_cream", -1.2, 1.2, -1.7, 1.7, .2, 1.2); b.box("glass_blue", -1.15, 1.15, -1.65, 1.65, 1.2, 2.5); b.box("steel_dark", -1.6, 1.6, -2.2, 2.2, 2.5, 2.7, bottom=True)
    for x in (-1.2, 1.2):
        for y in (-1.7, 1.7): b.box("steel_dark", x - .06, x + .06, y - .06, y + .06, 1.2, 2.5)
    b.part = "barriers"
    for k in (-1, 1):
        b.box("paint_yellow", k * 1.95 - .18, k * 1.95 + .18, -2.3, -1.9, 0, 1.1); n = b.pick(8, 8, 2)
        for i in range(n): x0, x1 = sorted((k * (2.1 + i * 5 / n), k * (2.1 + (i + 1) * 5 / n))); b.box("seat_red" if i % 2 else "sign_white", x0, x1, -2.14, -2.06, .92, 1.02, bottom=True)
    b.part = "walls"
    for k in (-1, 1):
        x0, x1 = sorted((k * 10.6, k * 22)); b.box("wall_cream", x0, x1, -.12, .12, 0, 2.4); b.box("stone_dark", x0, x1, -.2, .2, 2.4, 2.55, bottom=True); b.box("hedge", x0, x1, -1.3, -.3, 0, .9)
        if b.level < 2:
            for i in range(5): x = k * (11.5 + i * 2.4); b.box("stone_dark", x - .2, x + .2, -.2, .2, 0, 2.7)
    b.part = "sign"; b.box("stone_dark", 10.8, 18.2, -2, -1.6, 0, 2.2); b.text("sign_white", "CLUSTER", (14.5, -2.02, .75), .95, depth=.06)
export_landmark(sys.argv[sys.argv.index("--") + 1], "cluster_gate", build, dict(title="Housing cluster gate", style="gated estate in Greater Jakarta; invented name-free design"), photo_=((28, 10), (0, 4), (60, 22), (205, 12)), spacing=2.0, category="buildings")
