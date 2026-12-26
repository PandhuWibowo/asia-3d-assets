"""Kuala Lumpur Tower (Menara Kuala Lumpur): ribbed concrete shaft, round head with sloping bands of windows on a pink fluted cone, drums, and a lattice mast.
Published: 421 m to the tip, 336.5 m to the top of the drums, observation deck at 276 m, top floor at 282 m; the climbing formwork stopped at 266 m for the shaft and 313 m for the head.
Plan of the podium from OpenStreetMap (ODbL). All other sizes are read from photographs."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
SURFACES.update({"shaft_white": ("#e3e4e0", 0, .7, "stain", 26), "cone_pink": ("#c08472", 0, .7, "stain", 12), "band_white": ("#eceae4", 0, .55, "stain", 20), "band_rose": ("#a9675a", 0, .7, "paving", 6), "mast_red": ("#b8402e", .1, .5, None, 1)})
STAR = [(-16.2, 26.1), (-18.5, 17.4), (-27.1, 14.6), (-24.7, 6.0), (-30.8, -.7), (-24.3, -7.0), (-26.3, -15.9), (-17.4, -18.1), (-14.7, -26.8), (-5.9, -24.2), (.8, -30.4), (7.1, -23.8), (16.1, -25.9), (18.3, -16.9), (27.0, -14.2), (24.4, -5.5), (30.6, 1.2), (24.0, 7.4), (26.0, 16.2), (17.2, 18.4), (14.5, 26.9), (5.8, 24.6), (-.9, 30.5), (-7.3, 24.3)]
TOP, NECK, RIBS = 7.0, 259.0, 24
SLABS = [(274.4, 15.9), (281.0, 17.7), (287.4, 19.8), (293.8, 21.9), (300.2, 24.0)]  # floor edges: height and radius
girth = lambda z: TOP + 5.0 * (1 - z / NECK) ** 1.35
polar = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
def ribbed(b, z, r):
    """Outline of the shaft: flat panels between narrow ribs of constant width."""
    if b.level == 2: return [polar(r + .2, a, z) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    out = []
    for i in range(RIBS):
        a = 2 * math.pi * i / RIBS; w = .42 / r
        out += [polar(r, a - w, z), polar(r + .42, a - w * .8, z), polar(r + .42, a + w * .8, z), polar(r, a + w, z)] if b.level == 0 else [polar(r + .4, a, z), polar(r - .02, a + math.pi / RIBS, z)]
    return out
def rail(b, r, z, n, h=1.1):
    """Railing round a platform."""
    if b.level: return
    for k in (.55, 1.1): b.lathe("steel_dark", [(r - .04, z + k * h / 1.1 - .04), (r + .04, z + k * h / 1.1 - .04), (r + .04, z + k * h / 1.1 + .04), (r - .04, z + k * h / 1.1 + .04), (r - .04, z + k * h / 1.1 - .04)], seg=n, top=False)
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False): b.rod("steel_dark", polar(r, a, z), polar(r, a, z + h), .04, 4)
def build(b):
    seg = b.pick(96, 48, 20)
    b.part = "podium"; b.prism("concrete", STAR, 0, 1.0); inner = shrink(STAR, .93); b.prism("window_glass", inner, 1.0, 5.2); b.prism("band_white", shrink(STAR, 1.03), 5.2, 6.3, "roof_slab"); b.face("concrete", *[(x, y, 5.2) for x, y in shrink(STAR, 1.03)][::-1])
    if b.level < 2:
        for (x0, y0), (x1, y1) in edges(inner):
            n = b.pick(4, 2)
            for i in range(n): x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; k = 1.012; b.rod("band_white", (x * k, y * k, 1.0), (x * k, y * k, 5.2), .22 if i == 0 else .10, 5)
        for x, y in STAR[::2]: b.rod("concrete", (x * .985, y * .985, 1.0), (x * .985, y * .985, 5.3), .42, 8)
    ring = [polar(21.5, a, 0)[:2] for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; b.prism("window_glass", shrink(ring, .95), 6.3, 9.0); b.prism("band_white", ring, 9.0, 10.0, "roof_slab"); b.face("concrete", *[(x, y, 9.0) for x, y in ring][::-1])
    if b.level < 2: [b.rod("band_white", polar(20.7, a, 6.3), polar(20.7, a, 9.0), .16, 5) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    b.lathe("band_white", [(16.6, 10.0), (16.6, 12.2), (17.4, 12.4), (17.4, 13.2), (15.4, 13.2), (15.4, 12.9)], seg=seg, top=False); b.lathe("roof_slab", [(15.6, 12.9), (11, 13.4)], seg=seg, top=False)
    b.box("concrete", -5.5, 5.5, -37, -26, 0, .5); b.box("band_white", -6.2, 6.2, -37.6, -25, 4.7, 5.4, bottom=True); [b.rod("band_white", (x, -36.4, .5), (x, -36.4, 4.7), .3, 10) for x in (-5, 5)]; b.wall("band_white", (-3.4, -29.6), (3.4, -29.6), .5, 4.7, [(.4, 6.4, 0, 3.4, False)], .4, "window_glass", (5, 1), "steel_dark"); [b.box("band_white", x, x + .4, -29.6, -26, .5, 4.7) for x in (-3.4, 3.0)]
    b.part = "shaft"; zs = np.linspace(8, NECK, b.pick(18, 9, 4)); b.rings("shaft_white", [ribbed(b, z, girth(z)) for z in zs], top=False)
    b.lathe("band_rose", [(girth(17) + .5, 17), (girth(17) + .9, 17.2), (girth(20) + .9, 20.2), (girth(20) + .4, 20.4)], seg=seg, top=False); b.lathe("band_white", [(girth(15) + .3, 15.6), (girth(15) + 1.9, 15.9), (girth(15) + 1.9, 16.4), (girth(15) + .3, 16.4)], seg=seg, top=False); rail(b, girth(15) + 1.8, 16.4, 48)
    b.lathe("band_white", [(TOP + .3, NECK - 1.7), (TOP + 1.0, NECK - 1.4), (TOP + 1.0, NECK - .6), (TOP + .3, NECK - .6)], seg=seg, top=False); rail(b, TOP + .95, NECK - .6, 32)
    if b.level == 0:
        for z, i in ((66, 17), (98, 19), (130, 17), (162, 5), (194, 20), (226, 8), (242, 18)): a = 2 * math.pi * (i + .5) / RIBS; b.place(turn=math.degrees(a) + 90); r = girth(z); b.box("recess", -.35, .35, -r - .06, -r + .3, z, z + .9); b.box("concrete", -.5, .5, -r - .12, -r + .3, z - .18, z)
        b.place()
    # pink cone: petals that open upwards, with a scalloped lower edge
    b.part = "cone"; n = 24; side = b.pick(8, 4, 1); rings = []
    for t in np.linspace(0, 1, b.pick(12, 6, 3)):
        ring = []
        for a in np.linspace(0, 2 * math.pi, n * side if b.level < 2 else 20, endpoint=False):
            fold = abs(math.sin(a * n / 2)) ** .6 if b.level < 2 else .6; leaf = abs(math.sin(a * n / 4 + math.pi / 4)) ** .8 if b.level < 2 else .5; ring.append(polar(TOP + .15 + 8.5 * t ** 1.85 + 1.05 * fold * math.sin(math.pi * min(1, t * 1.15 + .1)) * (1 - .4 * t) + .35 * leaf * t * (1 - t), a, NECK - 1.0 * fold * (1 - t) ** 3 + 15.4 * t))
        rings.append(ring)
    b.rings("cone_pink", rings, top=False, smooth=True)
    # head: floors that step outwards, with windows leaning out between them
    b.part = "head"
    for i, (z, r) in enumerate(SLABS):
        b.lathe("band_white", [(r - 2.4, z - .15), (r, z), (r + .22, z + .3), (r + .22, z + 1.45), (r - .1, z + 1.7), (r - .75, z + 1.7)], seg=seg, top=False)
        if i < 4:
            z1, r1 = SLABS[i + 1]; lo, hi = (r - .6, z + 1.6), (r1 - .75, z1 - .02); b.lathe("window_glass", [lo, hi], seg=seg, top=False)
            if b.level < 2:
                m = b.pick(48, 24)
                for k in range(m):
                    a, c = 2 * math.pi * k / m, 2 * math.pi * (k + .5) / m; p = lambda q, t, out=.06: polar(q[0] + out, t, q[1]); b.rod("cladding_grey", p(lo, a), p(hi, a), .06, 4)
                    if b.level == 0 and k % 2 == 0: e = 2 * math.pi * (k + 1) / m; g = 2 * math.pi * (k + 2) / m; b.rod("steel_dark", p(lo, a), p(hi, e), .11, 4); b.rod("steel_dark", p(hi, e), p(lo, g), .11, 4)
        if b.level == 0: b.lathe("steel_dark", [(r + .24, z + .72), (r + .27, z + .75), (r + .27, z + .85), (r + .24, z + .88)], seg=seg, top=False)
    b.lathe("recess", [(23.3, 301.9), (21.0, 302.0), (21.0, 304.4)], seg=seg, top=False); b.lathe("band_white", [(20.8, 304.3), (22.0, 304.4), (22.2, 305.5), (21.4, 305.7), (18.7, 305.7), (18.6, 311.0), (19.0, 311.3), (19.0, 312.4), (18.5, 312.4), (18.5, 311.8)], seg=seg, top=False); b.lathe("roof_slab", [(18.5, 311.8), (6, 312.6)], seg=seg, top=False); rail(b, 23.6, 301.9, 72); rail(b, 21.6, 305.7, 60); rail(b, 18.8, 312.4, 48)
    if b.level < 2:
        for k in range(b.pick(40, 20)): b.place(turn=360 * k / b.pick(40, 20)); b.box("window_glass", -.55, .55, -18.75, -18.5, 308.1, 309.3)
        for k in range(24): b.place(turn=15 * k); b.box("band_white", -.18, .18, -21.4, -20.9, 302, 304.4)
        b.place()
    # drums above the head
    b.part = "drums"; line = [(6.3, 312.2), (6.2, 317.6), (7.9, 318.6), (8.3, 319.2), (8.3, 320.2), (7.7, 320.4), (6.0, 320.5), (6.0, 323.6), (7.9, 324.4), (8.3, 325.0), (8.3, 325.8), (7.7, 326.0)]; b.lathe("band_white", line, seg=seg, top=False); b.lathe("window_glass", [(7.0, 326.0), (7.2, 329.4)], seg=seg, top=False); b.lathe("band_white", [(7.2, 329.3), (8.4, 329.6), (8.4, 330.7), (7.4, 331.3), (4.6, 333.2), (4.0, 334.4), (4.0, 335.6), (4.6, 336.0), (4.6, 336.5)], seg=seg)
    for z, r in ((320.4, 8.1), (326.0, 8.1), (336.5, 4.4)): rail(b, r, z, 24)
    if b.level < 2:
        for i, (a, z) in enumerate(((20, 322), (75, 322.2), (140, 321.8), (200, 322.1), (255, 322), (310, 322.3), (40, 328), (165, 328), (285, 328))):  # link dishes
            b.place(turn=a); k = b.pick(14, 8); y = -6.9 if i < 6 else -8.0; s = .9 if i % 2 else .65; pts = [[(s * q * math.cos(t), y - d, z + s * q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, k, endpoint=False)] for q, d in ((.25, .1), (.8, .25), (1, .55))]; b.rings("steel_white", pts, smooth=True); b.rod("steel_dark", (0, y + 1.0, z), (0, y - .15, z), .12, 5)
        b.place()
    # mast
    b.part = "mast"; z0, z1 = 336.5, 408.0; half = lambda z: 1.75 - .75 * (z - z0) / (z1 - z0)
    if b.level == 2: b.rects("steel_white", [(-half(z), half(z), -half(z), half(z), z) for z in (z0, z1)])
    else:
        for sx in (-1, 1):
            for sy in (-1, 1): b.rod("steel_white", (sx * half(z0), sy * half(z0), z0), (sx * half(z1), sy * half(z1), z1), .17, 5)
        m = b.pick(24, 10); Z = np.linspace(z0, z1, m + 1)
        for i, (p, q) in enumerate(zip(Z, Z[1:])):
            for k in range(4): b.place(turn=90 * k); u, w = half(p), half(q); b.rod("steel_white", (-u, -u, p), (w, -w, q), .08, 4); b.level == 0 and b.rod("steel_white", (u, -u, p), (-w, -w, q), .08, 4); b.rod("steel_white", (-w, -w, q), (w, -w, q), .08, 4)
        b.place(); b.rod("steel_dark", (0, 0, z0), (0, 0, z1), .3, 6)
    for z, r in ((340.5, 3.1), (346, 2.3), (360, 2.7), (370, 2.0), (385, 2.6)): b.lathe("steel_white", [(half(z) * .9, z), (r, z), (r, z + .22), (half(z) * .9, z + .22)], seg=b.pick(16, 10, 6), top=False); rail(b, r - .06, z + .22, 12)
    for z, h in ((388, 9), (398.4, 9)):  # panel antennas on all four sides
        for k in range(4): b.place(turn=90 * k); [b.box("steel_white", x - .28, x + .28, -2.1, -1.75, z + j * 2.3, z + j * 2.3 + 2.0, bottom=True) for x in ((-.8, 0, .8) if b.level == 0 else (0,)) for j in range(4)] if b.level < 2 else b.box("steel_white", -.9, .9, -2.0, -1.8, z, z + h)
    b.place(); b.lathe("steel_white", [(1.5, z1), (.55, z1 + .8), (.5, 418.6)], seg=b.pick(12, 8, 5)); b.lathe("mast_red", [(.62, 418.6), (.62, 420.2), (.2, 421.0)], seg=b.pick(12, 8, 5), bottom=True)
    # hoist on the roof and the cradle track down the side of the head
    if b.level < 2:
        b.part = "hoist"; x, y = -13.5, 5; z = 312.2; [b.rod("mast_red", (x + i, y + j, z), (x + i * .6, y + j * .6, z + 6.5), .16, 5) for i in (-1.6, 1.6) for j in (-1.6, 1.6)]; b.box("steel_dark", x - 1.3, x + 1.3, y - 1.3, y + 1.3, z + 6.3, z + 7.4, bottom=True)
        for d in (-.5, .5): b.rod("mast_red", (x + 5, y - 1 + d, z + 7.6), (x - 11.5, y + 2 + d, z + 10.4), .14, 5)
        for t in np.linspace(0, 1, b.pick(12, 5)): b.rod("mast_red", (x + 5 - 16.5 * t, y - 1.5 + 3 * t, z + 7.6 + 2.8 * t), (x + 5 - 16.5 * t, y - .5 + 3 * t, z + 7.6 + 2.8 * t), .09, 4)
        b.box("steel_white", x - 13.5, x - 9.5, y + 1.2, y + 3.2, z + 9.7, z + 10.9, bottom=True)
        for d in (-.6, .6): b.rod("steel_white", (-24.8, d - 4, 300), (-16.6, d - 3, 273.4), .13, 5)
        for t in np.linspace(.05, .95, b.pick(14, 5)): b.rod("steel_white", (-24.8 + 8.2 * t, -4.6 + t, 300 - 26.6 * t), (-24.8 + 8.2 * t, -3.4 + t, 300 - 26.6 * t), .08, 4)
export_landmark(sys.argv[sys.argv.index("--") + 1], "kl_tower", build, dict(title="Kuala Lumpur Tower (Menara KL)", style="1996 telecommunication tower, ribbed shaft, round head, and lattice mast", rights="Opened in 1996. Section 13(2)(d) of the Malaysian Copyright Act 1987 lets anyone make copies of an artistic work that stands permanently in public view.", location=dict(lat=3.152855, lon=101.703756, heading_deg=180)), photo_=((30, 3, 3.45), (28, -4, .56, (0, 0, 303)), (24, 13, .42, (0, 0, 14)), (40, -26, .30, (0, 0, 268))), eyes=(((26, -86, 1.7), (0, 0, 205), 15),))
