"""Two-storey cluster house on a 7 by 15 m plot: carport, gable roof, and tall windows. The front faces -Y."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
def build(b):
    b.part = "ground"; b.box("paving_grey", -3.5, 3.5, -7.5, -2.6, 0, .08); b.box("grass_pitch", -3.5, -.9, -7.3, -4.4, .08, .13)
    w = lambda m, p, q, z0, z1, holes=(), **k: b.wall(m, p, q, z0, z1, holes, depth=.14, back="glass_blue", bar_mat="steel_dark", **k)
    b.part = "walls"; w("wall_cream", (-3.5, -2.6), (3.5, -2.6), 0, 3.3, [(.5, 1.5, .1, 2.4, False), (2.0, 3.0, .1, 2.5, False)], bars=(1, 0)); w("paint_white", (-3.5, -3.4), (.6, -3.4), 3.3, 6.7, [(.8, 3.3, .5, 2.6, False)], bars=(2, 0)); w("wall_cream", (.6, -2.6), (3.5, -2.6), 3.3, 6.7, [(.9, 2.1, .1, 2.4, False)], bars=(1, 0))
    b.face("paint_white", (.6, -3.4, 3.3), (.6, -2.6, 3.3), (.6, -2.6, 6.7), (.6, -3.4, 6.7)); b.box("paint_white", -3.49, .6, -3.4, -2.6, 3.15, 3.3, bottom=True)
    w("wall_cream", (3.5, -2.6), (3.5, 6), 0, 6.7); w("wall_cream", (3.5, 6), (-3.5, 6), 0, 6.7, [(1, 2.4, 3.9, 5.6, False), (4.2, 5.6, 3.9, 5.6, False)]); w("wall_cream", (-3.5, 6), (-3.5, -3.4), 0, 6.7)
    b.box("wood_warm", -1.4, -.6, -2.72, -2.6, .1, 2.6); b.box("stone_dark", -3.53, -3.1, -3.5, -2.6, 0, 6.7)
    b.part = "roof"; ridge, eave = 9.1, 6.55
    for k in (-1, 1): q = [(k * 3.9, -3.9, eave), (k * 3.9, 6.4, eave), (0, 6.4, ridge), (0, -3.9, ridge)]; b.face("tiles_grey", *q[::k]); b.face("paint_white", *[(x, y, z - .14) for x, y, z in q][::-k])
    for y, s in ((-3.4, 1), (6, -1)): b.face("paint_white", *[(-3.5, y, 6.7), (3.5, y, 6.7), (0, y, ridge - .1)][::s])
    b.box("paint_white", .6, 3.5, -3.4, -2.6, 6.5, 6.7, bottom=True)
    if b.level < 2:
        for k in (-1, 1): b.rod("paint_white", (k * 3.9, -3.9, eave - .05), (0, -3.9, ridge - .05), .09, 4)
    b.part = "carport"; b.box("steel_dark", .5, 3.5, -7.2, -2.6, 2.75, 2.87, bottom=True); [b.box("steel_dark", x - .05, x + .05, -7.1, -7, 0, 2.75) for x in (.6, 3.4)]; b.box("paint_white", .7, 3.4, -3.0, -2.75, 3.3, 3.38, bottom=True)
    b.rod("steel_dark", (.7, -3.2, 4.3), (3.5, -3.2, 4.3), .03, 4); [b.rod("steel_dark", (.7 + i * .2, -3.2, 3.3), (.7 + i * .2, -3.2, 4.3), .012, 3) for i in range(15)] if b.level == 0 else None; b.box("paint_white", .6, 3.5, -3.3, -2.6, 3.15, 3.3, bottom=True)
    b.part = "garden"; b.box("hedge", -3.4, -3.0, -7.2, -4, .1, .8); b.box("cladding_grey", -2.6, -1.9, 6, 6.35, 4, 4.6, bottom=True)
export_landmark(sys.argv[sys.argv.index("--") + 1], "cluster_house", build, dict(title="Cluster house, two storeys", style="tropical minimalist estate house"), photo_=((30, 14), (0, 5), (60, 26), (205, 14)), spacing=2.2, category="buildings")
