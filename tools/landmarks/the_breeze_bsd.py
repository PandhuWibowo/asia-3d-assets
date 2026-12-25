"""The Breeze, BSD City: an open-air mall of low pavilions with broad floating roofs. Only the ground plans are measured."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["breeze"]
area = lambda q: sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2
def build(b):
    for i, (q, tagged) in enumerate(zip(P["blocks"], P["levels"])):
        a = area(q); b.part = f"pavilion_{i + 1}"; warm = i % 3 != 1
        if a < 260:  # single-floor kiosks
            b.prism("glass_blue", q, 0, 4.2, "roof_slab"); b.strip("wood_warm" if warm else "paint_white", q, 4, 4.7, 1.3); continue
        office = tagged > 2; floors = tagged or 2; f = 4.2 if office else 4.8; h = floors * f + (0 if office else i % 5 * .3); b.prism("glass_blue", q, 0, h, "roof_slab")
        for k in range(1, floors): b.strip("paint_white", q, k * f - .5, k * f + (.7 if office else .3), .5 if office else 1.8)
        b.strip("paint_white", q, h - .3, h + .5, 1 if office else 3.4)
        if not office: b.strip("wood_warm", q, h - .55, h - .3, 3.1)
        if b.level < 2:
            for p, r in edges(q, 5):
                L = math.dist(p, r); n = int(L / (6 if office else 5)); d = ((r[0] - p[0]) / L, (r[1] - p[1]) / L); o = .35 if office else 2.6
                for k in range(n):
                    u = (k + .5) * L / n; x, y = p[0] + d[0] * u + d[1] * o, p[1] + d[1] * u - d[0] * o
                    if office: b.box("steel_white", x - .1, x + .1, y - .1, y + .1, 0, h)
                    else: b.lathe("wood_warm" if warm else "steel_white", [(.14, 0), (.14, h - .4)], x, y, b.pick(8, 4), top=False)
                if not office and b.level == 0:  # wooden screens on the upper floor
                    for k in range(int(L / .7)):
                        if (k // 9) % 2: continue
                        u = (k + .5) * .7; x, y = p[0] + d[0] * u + d[1] * .25, p[1] + d[1] * u - d[0] * .25; b.box("wood_warm", x - .06, x + .06, y - .06, y + .06, f + .4, h - .6)
        c = middle(q); w = min(9, math.sqrt(a) * .16); b.box("cladding_grey", c[0] - w, c[0] + w, c[1] - w * .6, c[1] + w * .6, h, h + 2.6)
export_landmark(sys.argv[sys.argv.index("--") + 1], "the_breeze_bsd", build, dict(title="The Breeze, BSD City, Tangerang", style="open-air lakeside mall; facades are an approximation", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((35, 28), (0, 8), (75, 50), (215, 22)), spacing=1.9)
