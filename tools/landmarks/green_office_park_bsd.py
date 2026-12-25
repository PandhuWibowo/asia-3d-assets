"""BSD Green Office Park: Sinarmas Land Plaza with its two grass-roofed wings, Green Office Park 1, and Grha Unilever."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["green_office_park"]
def egg(cx, cy, rx, ry, n, k=2.5): return [(cx + rx * math.copysign(abs(math.cos(t)) ** (2 / k), math.cos(t)), cy + ry * math.copysign(abs(math.sin(t)) ** (2 / k), math.sin(t))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def band(b, mat, plan, z, h, out): b.strip(mat, plan, z, z + h, out)
def ribbon(b, plan, floors, f=4.2):
    h = floors * f; b.prism("glass_blue", plan, 0, h, "roof_slab")
    for i in range(1, floors + 1): b.strip("cladding_light", plan, i * f - 1, i * f + .5, .9)
    c = middle(plan); b.box("cladding_grey", c[0] - 9, c[0] + 9, c[1] - 6, c[1] + 6, h, h + 3.4)
    if b.level == 0:
        for p, q in edges(plan, 4):
            L = math.dist(p, q)
            for i in range(int(L / 3)): t = (i + .5) / int(L / 3); x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; b.box("steel_white", x - .08, x + .08, y - .08, y + .08, 0, h)
def build(b):
    n = b.pick(72, 40, 20); F, f = 5, 4.2; r = np.random.default_rng(3)
    for name, s in (("north_wing", 1), ("south_wing", -1)):
        b.part = name; cy = s * 27
        for i in range(F):  # every floor steps back from the court on the west side
            x0, x1 = -36.6 + i * 2.6, 36.6 - i * .3; q = egg((x0 + x1) / 2, cy, (x1 - x0) / 2, 13.2 - i * .25, n); z = i * f; b.prism("glass_green", offset(q, -2.2), z, z + f, "concrete"); b.strip("cladding_light", q, z + f - .75, z + f + .45, .35); b.strip("steel_white", q, z + f - 1.15, z + f - 1.0, .1)
            if b.level == 0:
                for k in range(0, n, 3): x, y = shrink(q, .97)[k]; b.rod("steel_white", (x, y, z), (x, y, z + f - .8), .14, 5)
            if b.level < 2 and i:
                for k in range(0, n, b.pick(2, 4)):
                    x, y = shrink(q, .985)[k]
                    if x < 8: w = r.uniform(.5, 1); b.lathe("hedge", [(.1, z + .3), (w, z + .7), (w * .7, z + 1.3), (0, z + 1.5)], x, y, 6, smooth=False)
        top = F * f; b.prism("concrete", offset(q, -.3), top - .1, top + .15); g = egg(3 + 3, cy, 25, 9.4, n, 2); b.prism("cladding_light", g, top, top + 3.2, "grass_pitch"); b.strip("cladding_light", g, top + 2.5, top + 3.35, .5); b.prism("grass_pitch", offset(g, -.5), top + 3, top + 3.45)
        for i in range(b.pick(34, 14, 6)):  # planting on the roof terrace
            t = r.uniform(.4 * math.pi, 1.6 * math.pi); x, y = 3 + 29.5 * math.cos(t), cy + 11.4 * math.sin(t); w = r.uniform(.9, 1.9); b.lathe("hedge", [(.2, top), (w, top + w * .8), (w * .8, top + w * 1.7), (0, top + w * 2.1)], x, y, 7, smooth=False)
    b.part = "link"
    for i in range(F):
        x0 = -14 + i * 4.2; q = [(x0, -15), (22.5, -15), (22.5, 15), (x0, 15)]; z = i * f; b.prism("glass_green", q, z, z + f, "concrete"); b.box("cladding_light", x0 - 1.5, x0 + .5, -15, 15, z + f - .7, z + f + .3, bottom=True); b.box("cladding_light", 22.4, 23.4, -15, 15, z + f - .7, z + f + .3, bottom=True)
        if b.level < 2: [b.rod("steel_white", (x0 - 1, y, z), (x0 - 1, y, z + f - .7), .2, b.pick(8, 5)) for y in np.linspace(-12, 12, 5)]; b.rod("steel_white", (x0 - 1.4, -15, z + f + 1.1), (x0 - 1.4, 15, z + f + 1.1), .05, 4)
    b.box("steel_dark", 6, 21, -14, 14, F * f, F * f + 4)
    if b.level == 0: [b.box("cladding_grey", 5.8, 6, -14 + i * .8, -13.6 + i * .8, F * f, F * f + 4.3) for i in range(35)]
    b.part = "canopy"; m = b.pick(12, 6, 3); arc = [(-14 - 17 * math.sin(math.pi * i / m), -14 + 28 * i / m) for i in range(m + 1)]
    for (x0, y0), (x1, y1) in zip(arc, arc[1:]): b.face("roof_sheet", (-14, y0, 6.2), (x0, y0, 5.4), (x1, y1, 5.4), (-14, y1, 6.2)); b.face("cladding_grey", (-14, y1, 6), (x1, y1, 5.2), (x0, y0, 5.2), (-14, y0, 6)); b.rod("steel_white", (x0, y0, 5.35), (x1, y1, 5.35), .18, b.pick(6, 4, 3)); b.rod("steel_white", (-14, y0, 6.3), (x0, y0, 5.5), .08, 4) if b.level < 2 else None
    for y in (-8, 0, 8): b.rod("steel_white", (-26, y, 0), (-26, y, 5.4), .2, b.pick(10, 6, 4))
    b.part = "pool"; q = egg(-38, 0, 8, 17, b.pick(40, 20, 12), 2); b.prism("concrete", offset(q, .5), 0, .3); b.prism("glass_green", q, .2, .34)
    b.part = "green_office_park_1"; ribbon(b, P["gop1"], 6); b.part = "grha_unilever"; ribbon(b, P["unilever"], 6)
export_landmark(sys.argv[sys.argv.index("--") + 1], "green_office_park_bsd", build, dict(title="BSD Green Office Park with Sinarmas Land Plaza", style="terraced offices with grass roofs", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((-62, 30, .72, (0, 0, 9)), (-90, 9, .62, (-10, 0, 10)), (150, 34, 1.6), (30, 30, .8, (0, 0, 9))))
