"""Ampera Bridge, Palembang: a former vertical-lift bridge over the Musi with two red towers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
HALF, TOWER = 384.0, 37.5
SUPPORTS = [TOWER, 96.0, 141.0] + [141.0 + 30 * i for i in range(1, 8)]
def deck(y):
    t = min(max((abs(y) - 95) / (HALF - 95), 0), 1); return 14.0 - 12.6 * (t * t * (3 - 2 * t) * .45 + t * .55) + .5 * max(0, 1 - (y / 95) ** 2)
def depth(y):
    """Girder depth: arched between the river piers, straight on the approaches."""
    q = [-TOWER] + SUPPORTS; a = abs(y); i = next((k for k in range(1, len(q)) if a <= q[k] + 1e-6), None)
    if i is None or q[i] > 141: return min(1.5, max(.5, deck(y) - .3))
    u = abs(2 * (a - q[i - 1]) / (q[i] - q[i - 1]) - 1); return 1.7 + 3.1 * u ** 2.4
def build(b):
    b.part = "deck"; step = b.pick(4, 8, 24); ys = sorted({round(float(y), 3) for y in np.arange(-HALF, HALF + .1, step)} | {s * k for s in (1, -1) for k in SUPPORTS if k <= 141}); sec = []
    for y in ys: z, d = deck(y), depth(y); sec.append([(-11, y, z), (-11, y, z - .55), (-9.2, y, z - .75), (-9.2, y, z - d), (9.2, y, z - d), (9.2, y, z - .75), (11, y, z - .55), (11, y, z)])
    for p, q in zip(sec, sec[1:]):
        for i, m in enumerate(("paint_red", "concrete", "paint_red", "concrete", "paint_red", "concrete", "paint_red")): b.face(m, p[i], p[i + 1], q[i + 1], q[i])
        z0, z1, y0, y1 = p[0][2], q[0][2], p[0][1], q[0][1]
        b.face("asphalt", (-7, y0, z0), (7, y0, z0), (7, y1, z1), (-7, y1, z1))
        for s in (-1, 1):
            a, c = sorted((s * 7, s * 11)); b.face("paving_red", (a, y0, z0 + .22), (c, y0, z0 + .22), (c, y1, z1 + .22), (a, y1, z1 + .22)); e = s * 7; k = [(e, y0, z0), (e, y1, z1), (e, y1, z1 + .22), (e, y0, z0 + .22)]; b.face("concrete", *(k if s < 0 else k[::-1])); o = s * 11; k = [(o, y0, z0), (o, y1, z1), (o, y1, z1 + .22), (o, y0, z0 + .22)]; b.face("concrete", *(k if s > 0 else k[::-1]))
            for h in b.pick((.5, .85, 1.25), (.85, 1.25), ()):
                w = .05; k0, k1 = z0 + h, z1 + h; q4 = [(o - w, y0, k0), (o + w, y0, k0), (o + w, y0, k0 + .09), (o - w, y0, k0 + .09)]; r4 = [(x, y1, z - k0 + k1) for x, _, z in q4]
                for i in range(4): j = (i + 1) % 4; b.face("paint_red", q4[j], q4[i], r4[i], r4[j])
        if b.level < 2:
            for x in (-.12, .12): b.face("line_white", (x - .06, y0, z0 + .02), (x + .06, y0, z0 + .02), (x + .06, y1, z1 + .02), (x - .06, y1, z1 + .02))
    for s in (-1, 1): p = sec[0] if s < 0 else sec[-1]; b.face("concrete", *(p[::-1] if s < 0 else p))
    if b.level < 2:
        for y in np.arange(-HALF + 1, HALF, b.pick(2, 6)):
            z = deck(y)
            for x in (-11, 11): b.box("paint_red", x - .07, x + .07, y - .07, y + .07, z + .2, z + 1.34)
    if b.level == 0:
        for y in np.arange(-140, 140.1, 4):
            z, d = deck(y), depth(y)
            for s in (-1, 1): x = s * 9.2; b.box("paint_red", *sorted((x, x + s * .28)), y - .07, y + .07, z - d, z - .72, bottom=True)
        for y in np.arange(-HALF + 4, HALF, 8):
            z = deck(y)
            for x in (-3.5, 3.5): b.face("line_white", (x - .07, y, z + .02), (x + .07, y, z + .02), (x + .07, y + 3, deck(y + 3) + .02), (x - .07, y + 3, deck(y + 3) + .02))
    b.part = "piers"
    for s in (-1, 1):
        for i, y in enumerate(SUPPORTS):
            y *= s; top = deck(y) - depth(y)
            if i < 3: g = 1.0 if i == 0 else .62; b.rects("concrete", [(-13.5, 13.5, y - 6 * g, y + 6 * g, -4), (-13.2, 13.2, y - 5.6 * g, y + 5.6 * g, 1.2), (-10.8, 10.8, y - 4.1 * g, y + 4.1 * g, top)])
            elif top > .4:
                for x in (-7, 0, 7): b.box("concrete", x - .8, x + .8, y - .8, y + .8, -3, top - .8)
                b.box("concrete", -9, 9, y - 1, y + 1, top - .8, top, bottom=True)
    if b.level < 2:
        b.part = "street_lights"
        for y in np.arange(-368, 369, 32):
            for s in (-1, 1):
                x, z = s * 7.6, deck(y); pts = [(x, y, z), (x, y, z + 7.5), (x - s * .5, y, z + 8.7), (x - s * 2.4, y, z + 9.3)]
                for p, q in zip(pts, pts[1:]): b.rod("steel_bright", p, q, .09, b.pick(6, 4))
                b.box("steel_bright", *sorted((x - s * 2.3, x - s * 3.2)), y - .16, y + .16, z + 9.22, z + 9.36, bottom=True)
    b.part = "towers"
    for s in (-1, 1):
        y = s * TOWER; z = deck(y); b.place(0, y, 0, 0 if s < 0 else 180)
        for x in (-8.3, 8.3):
            b.rects("paint_red", [(x - 1.25, x + 1.25, -2.7, 2.7, z - 1), (x - 1.1, x + 1.1, -2.2, 2.2, 61.4)])
            if b.level == 0:
                for h in np.arange(z + 3, 60, 3.1): t = (h - z) / 48; k = 2.72 - .5 * t; w = 1.28 - .15 * t; b.box("paint_red", x - w, x + w, -k, k, h, h + .12, bottom=True)
        b.box("paint_red", -7.3, 7.3, -1.7, 1.7, 44.4, 50.6, bottom=True)
        for e in (-1.72, 1.72):
            if b.level == 0:
                for x in np.arange(-6.6, 6.7, 1.2): b.box("paint_red", x - .06, x + .06, *sorted((e, e * 1.07)), 44.4, 50.6, bottom=True)
        b.box("paint_teal", -7.3, 7.3, -.9, .9, 34.6, 36.8, bottom=True); b.box("paint_teal", -7.3, 7.3, -1.3, 1.3, z + 5.4, z + 7.9, bottom=True); b.box("bronze", -2.3, 2.3, -.6, .6, 36.8, 38.4)
        for x in (-1, 1):
            for e in (-1.3, 1.3): b.face("paint_teal", *[(x * u, e, h) for u, h in (((7.3, z + 5.4), (5.2, z + 5.4), (6.3, z + 4.2), (6.5, z), (7.3, z))[::1 if x * e > 0 else -1])])
            b.face("paint_teal", *[(x * u, w, h) for u, w, h in ((6.3, -1.3, z + 4.2), (6.3, 1.3, z + 4.2), (6.5, 1.3, z), (6.5, -1.3, z))][::x]); b.face("paint_teal", *[(x * u, w, h) for u, w, h in ((5.2, -1.3, z + 5.4), (5.2, 1.3, z + 5.4), (6.3, 1.3, z + 4.2), (6.3, -1.3, z + 4.2))][::x])
        if b.level < 2:
            b.box("paint_teal", -7.2, 7.2, -.5, .5, 51.4, 52.2, bottom=True)
            for x in (-4.6, 4.6):
                for e in (-.8, .8): b.rod("paint_teal", (x - .25, e, 52.6), (x + .25, e, 52.6), 1.15, b.pick(16, 8)); b.face("paint_teal", *[(x + .25, e + 1.15 * math.cos(t), 52.6 + 1.15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]); b.face("paint_teal", *[(x - .25, e - 1.15 * math.cos(t), 52.6 + 1.15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
                for k in b.pick((-1.2, -.7, -.2, .3), (-.8, .2)):
                    for e in (-1, 1): b.rod("steel", (x + k, e, z + 7.9), (x + k, e, 44.4), .06, 4)
        # Machine room with a window band on every side and a wide flat roof.
        for p, q in (((-9.4, -3.4), (9.4, -3.4)), ((9.4, -3.4), (9.4, 3.4)), ((9.4, 3.4), (-9.4, 3.4)), ((-9.4, 3.4), (-9.4, -3.4))):
            L = math.dist(p, q); n = max(2, round(L / 1.55)); g = L / n
            for z0, z1 in ((53.9, 57.4), (57.4, 60.9)): b.wall("paint_red", p, q, z0, z1, [(i * g + .16, (i + 1) * g - .16, .35, 3.2, False) for i in range(n)] if b.level < 2 else [(.3, L - .3, .35, 3.2, False)], .22, "window_glass", (1, 2), "concrete")
        b.face("paint_red", (-9.4, 3.4, 53.9), (9.4, 3.4, 53.9), (9.4, -3.4, 53.9), (-9.4, -3.4, 53.9))
        b.rects("paint_red", [(-9.6, 9.6, -3.6, 3.6, 60.9), (-11.6, 11.6, -5.7, 5.7, 62.1), (-11.6, 11.6, -5.7, 5.7, 62.9)], bottom=True)
        if b.level < 2:
            seg = b.pick(32, 12); ring = lambda r, w: [(r * math.cos(t), -w, 47.5 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
            b.face("recess", *ring(2.55, 1.9)); b.face("line_white", *ring(2.3, 1.95))
            for ang, r, w in ((60, 1.35, .13), (-55, 1.9, .09)): t = math.radians(ang); u = Vector((math.cos(t), 0, math.sin(t))); n = Vector((-u.z, 0, u.x)) * w; o = Vector((0, -1.98, 47.5)); b.face("recess", o - n, o + u * r - n, o + u * r + n, o + n)
        if b.level == 0:
            c = bpy.data.curves.new("t", "FONT"); c.body = "AMPERA"; c.size = 2.1; c.extrude = .08; c.align_x = "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            b._add("paint_red", [(v.co.x * 1.5, -1.42 - v.co.z, z + 6.65 + v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], False); bpy.data.objects.remove(o)
    b.place()
SURFACES["steel"] = ("#5c6063", .8, .5, None, 1)
export_landmark(sys.argv[sys.argv.index("--") + 1], "ampera_bridge", build, dict(title="Ampera Bridge, Palembang", style="1965 vertical-lift bridge, now fixed", rights="Built by the state and open since 1965. If the state holds the rights, they ended in 2015.", location=dict(lat=-2.992024, lon=104.763715, heading_deg=146.1)), photo_=((52, 9, .4, (0, 0, 30)), (90, 5, .5, (0, 0, 18)), (8, 9, .2, (0, -37, 34)), (60, 28, 1.05)))
