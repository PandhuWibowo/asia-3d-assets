"""AEON Mall BSD City, Tangerang: stepped pale boxes, long window bands, and a taller entrance volume."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["aeon"]; Q = P["mall"]
def build(b):
    b.part = "mall"; h = 24; b.prism("cladding_light", Q, 0, h, "roof_slab"); b.strip("glass_blue", Q, .4, 5, .15); b.strip("paint_white", Q, 5.2, 6, 1.2); b.strip("cladding_grey", Q, 11.4, 11.9, .12); b.strip("paint_white", Q, h - .2, h + 1.3, .25); b.prism("roof_slab", offset(Q, -.5), h - .1, h + .6)
    long = sorted(edges(Q, 30), key=lambda e: -math.dist(*e))
    for i, (p, q) in enumerate(long):
        L = math.dist(p, q); d = Vector((q[0] - p[0], q[1] - p[1], 0)) / L; n = Vector((d.y, -d.x, 0)); A = Vector((*p, 0)); at = lambda u, w, z: A + d * u + n * w + Vector((0, 0, z))
        def slab(m, u0, u1, z0, z1, w):
            f = [at(u0, w, z0), at(u1, w, z0), at(u1, w, z1), at(u0, w, z1)]; g = [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)]; b.face(m, *f); [b.face("cladding_light", f[k], g[k], g[(k + 1) % 4], f[(k + 1) % 4]) for k in range(4)]
        slab("cladding_grey" if i % 2 else "paint_white", L * .06, L * .44, 9, 21, 1.6); slab("glass_blue", L * .10, L * .40, 11, 15.5, 1.9); slab("paint_white", L * .52, L * .94, 7.5, 18, 2.4); slab("glass_blue", L * .56, L * .90, 13, 16, 2.7)
        if b.level == 0:
            for k in range(int(L * .3 / 2.4)): u = L * .10 + k * 2.4; b.rod("steel_white", at(u, 2, 11), at(u, 2, 15.5), .08, 4)
    b.part = "entrance"; c = middle(Q); (p, q) = max(edges(Q, 25), key=lambda e: (e[0][0] + e[1][0]) / 2 - .4 * (e[0][1] + e[1][1])); m = middle((p, q)); a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); keep = b.matrix; b.place(m[0], m[1], 0, a)
    b.box("paint_white", -22, 22, -6, 14, 7, 30, bottom=True); b.box("glass_blue", -18, 18, -6.2, 0, 0, 7); b.box("glass_blue", -14, 14, -6.25, -5, 9, 19); b.box("paint_white", -26, 26, -14, 0, 6.2, 7, bottom=True); [b.lathe("steel_white", [(.35, 0), (.35, 6.2)], x, -12.5, b.pick(12, 8, 4), top=False) for x in (-22, -11, 0, 11, 22)]
    b.text("sign_magenta", "AEON MALL", (0, -6.3, 22.4), 4.2); b.matrix = keep
    (p, q) = min(edges(Q, 40), key=lambda e: e[0][0] + e[1][0]); m = middle((p, q)); a = math.atan2(q[1] - p[1], q[0] - p[0]); b.text("sign_magenta", "AEON MALL", (m[0] + 3 * math.sin(a), m[1] - 3 * math.cos(a), 19.4), 3.2, math.degrees(a))
    b.part = "roof_gear"; r = np.random.default_rng(4)
    for x, y in spots(Q, 3, 17, 8): b.box("cladding_grey", x - 11, x + 11, y - 7, y + 7, h, h + 5)
    if b.level < 2:
        for x, y in spots(Q, b.pick(70, 18), 5, 5): w = r.uniform(1.5, 4.5); b.box("cladding_grey", x - w / 2, x + w / 2, y - 1.3, y + 1.3, h, h + r.uniform(1.2, 2.6))
export_landmark(sys.argv[sys.argv.index("--") + 1], "aeon_mall_bsd", build, dict(title="AEON Mall BSD City, Tangerang", style="regional shopping mall opened in 2015", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((40, 20), (0, 6), (62, 42), (235, 18)), spacing=2.0)
