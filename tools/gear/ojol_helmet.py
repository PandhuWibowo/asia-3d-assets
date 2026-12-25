"""Open-face ojol rider helmet with a visor."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from car import *; from exporter import *
clear_scene(); SOLVER_ORDER[:] = ["MANIFOLD"]; OUT = sys.argv[sys.argv.index("--") + 1]
def dome(n, k, mat, thickness):
    """Helmet shell: k = shrink factor relative to the outer size."""
    I = []
    for z, sf, sr, w in ((-.03, .100, -.125, .108), (.02, .122, -.138, .120), (.08, .138, -.147, .129), (.14, .142, -.148, .131), (.19, .134, -.138, .123), (.232, .108, -.112, .099), (.256, .070, -.075, .064), (.267, .025, -.030, .026)):
        a, b = sf * k, -sr * k; z = .14 + (z - .14) * k; I.append((z, a, -b, w * k, a, 2.1, b, 2.1))
    return skin(body_main(n, I, None, mat, 18, 2, 18, 5), thickness)
def bare(o, d): return punch(o, prism(curve_part([(.030 - d, -.2), (.030 - d, .035), (.050 - d, .085), (.075 - d, .150 + d), (.105, .163 + d), (.4, .163 + d), (.4, -.2)], True, 6, (0, 3, 5, 6)), "x", -.3, .3), prism([(-.4, -.2), (-.4, .030 - d), (-.10, .012 - d), (.4, -.006 - d), (.4, -.2)], "x", -.3, .3))
h = bare(dome("shell", 1, "paint", .004), 0); foam = bare(dome("foam", .966, "seat", .020), .004)
strip = [extract(h, "strip", [(x - w, .30), (x + w, .30), (x + w, -.1), (x - w, -.1)], "s", -.3, .3, "reflective", .0004, rough=True) for x, w in ((0, .012), (-.026, .004), (.026, .004))]
grid_rows = []
for i in range(11):
    b = []
    for j in range(33): t = math.radians(-86 + 172 * j / 32); z = .186 - .135 * i / 10; q = 1.045 - .5 * max(0, (z - .15)) ** 1.0 * .6 - .25 * max(0, .09 - z); b.append((math.cos(t) * .142 * q, math.sin(t) * .131 * q, z - .012 * (1 - math.cos(t))))
    grid_rows.append(b)
glass = sheet("glass", grid_rows, "glass_clear", .002); rim_edge = tube("rim_edge", [(*p[:2], p[2]) for p in grid_rows[0]], .0035, "plastic", 8, fine=False)
hinge = revolve("hinge", [(0, .010), (.016, .009), (.019, .004), (.019, -.012)], (.004, .135, .150), (0, 1, 0), "plastic", 24, mirror=True)
strap = [tube("strap", [(.0, .112, .05), (.010, .098, -.02), (.018, .060, -.070), (.020, 0, -.085)], .009, "plastic", 8, mirror=True, flatten_z=.22), box("buckle", (.018, .045, -.077), (.022, .035, .008), "plastic_smooth", .003, (30, 0, 0))]
obs = [merge_parts("ojol_helmet", [h, *strip, hinge, foam, *strap]), merge_parts("helmet_visor", [glass, rim_edge])]
export_asset(f"{OUT}/gear/ojol_helmet", "ojol_helmet", obs, dict(title="Ojol helmet", category="gear", style="open-face helmet, unbranded"), color={"paint": "#0a8f3c"})
