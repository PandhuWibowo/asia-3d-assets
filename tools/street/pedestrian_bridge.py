"""Pedestrian bridge (JPO): red steel truss, roofed deck, and stairs along both kerbs. Spans 30 m along X."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
L, W, Z, T = 15, 1.5, 5.6, 2.9
def build(b):
    m = "paint_red"; r = b.pick(.09, .1, .12); s = b.pick(8, 5, 4); b.part = "deck"; b.box("concrete", -L - 2.4, L + 2.4, -W, W, Z - .25, Z, bottom=True)
    b.part = "truss"; n = 12; x = [-L + 2 * L * i / n for i in range(n + 1)]
    for y in (-W, W):
        for z in (Z - .1, Z + 1.15, Z + T): b.rod(m, (-L - 2.42, y, z), (L + 2.42, y, z), r * 1.3 if z != Z + 1.15 else r * .6, s)
        for i in range(n + 1):
            b.rod(m, (x[i], y, Z), (x[i], y, Z + T), r, s)
            if i < n and b.level < 2: up = i % 2; b.rod(m, (x[i], y, Z + T * up), (x[i + 1], y, Z + T * (1 - up)), r * .8, s)
        if b.level == 0:
            for i in range(int(2 * L / .3)): u = -L + i * .3; b.rod("steel_white", (u, y, Z), (u, y, Z + 1.1), .018, 4)
    b.part = "roof"; e = b.pick(8, 4, 2); arc = [(-(W + .5) * math.cos(t), Z + T + .1 + .55 * math.sin(t)) for t in np.linspace(0, math.pi, e + 1)]
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]): b.face("roof_sheet", (-L - 2.8, y0, z0), (L + 2.8, y0, z0), (L + 2.8, y1, z1), (-L - 2.8, y1, z1)); b.face("cladding_grey", (-L - 2.8, y1, z1 - .06), (L + 2.8, y1, z1 - .06), (L + 2.8, y0, z0 - .06), (-L - 2.8, y0, z0 - .06))
    b.part = "piers"
    for k in (-1, 1):
        for y in (-1, 1): b.lathe("concrete", [(.32, 0), (.32, Z - .2)], k * (L + 1.2), y, b.pick(16, 8, 5), top=False)
    b.part = "stairs"; count = b.pick(32, 16, 1); run = 9.6
    for k in (-1, 1):  # both flights come down along the kerb, towards +Y on one side and -Y on the other
        x0, x1 = sorted((k * (L + .5), k * (L + 2.4)))
        for i in range(count):
            z0, z1 = Z * i / count, Z * (i + 1) / count; ya, yb = W + run * (1 - i / count), W + run * (1 - (i + 1) / count); f = [(x0, k * ya), (x1, k * ya), (x1, k * yb), (x0, k * yb)]
            if b.level < 2: b.box("concrete", x0, x1, min(k * ya, k * yb), max(k * ya, k * yb), max(0, z1 - .45), z1, bottom=True)
            else: b.face("concrete", (x0, k * ya, 0), (x1, k * ya, 0), (x1, k * yb, Z), (x0, k * yb, Z)); b.face("concrete", (x0, k * yb, Z), (x1, k * yb, Z), (x1, k * ya, 0), (x0, k * ya, 0))
        for x_ in (x0, x1):
            for h in (.1, 1.1): b.rod(m, (x_, k * (W + run), h), (x_, k * W, Z + h), r * .8, s)
            for i in range(b.pick(9, 5, 2)): t = i / (b.pick(9, 5, 2) - 1); y = k * (W + run * (1 - t)); b.rod(m, (x_, y, Z * t), (x_, y, Z * t + 1.1), r * .6, s)
    b.part = "sign"; b.box("paint_green", -4.5, 4.5, -W - .16, -W - .08, Z + 1.3, Z + 2.6, bottom=True); b.text("sign_white", "JPO", (0, -W - .18, Z + 1.65), .7, depth=.03)
export_landmark(sys.argv[sys.argv.index("--") + 1], "pedestrian_bridge", build, dict(title="Pedestrian bridge (JPO)", style="red steel truss over a city road"), photo_=((28, 14), (0, 4), (75, 22), (205, 12)), spacing=2.1, category="street")
