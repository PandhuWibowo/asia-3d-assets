"""Delman, the two-wheeled horse cart of Java, with a pony in festive harness between its shafts."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from horse import *
from foodcart import Canvas, label, board, save_blend
from interior import sheet  # not the unrelated sheet() of shapes.py
clear_scene()
PLAIN.update(delman_red=("#a92c1b", 0, .32, dict(coat=1)), delman_blue=("#1f4f9c", 0, .35, dict(coat=1)), delman_cream=("#ece2cc", 0, .4, {}), delman_canopy=("#1d2c52", 0, .7, {}), delman_lining=("#c9b88f", 0, .85, {}), cushion=("#1b1917", 0, .42, {}), iron=("#26272a", .7, .45, {}), lamp_warm=("#ffe2a6", 0, .2, dict(glow=1.2)), dung_canvas=("#5d5a40", 0, .95, {}))
R, AY, HY, TRACK = .58, 1.095, -.725, .66  # wheel radius, axle, middle of the horse, half the distance between the wheels
FLOOR, FRONT, BACK, A = .72, AY - .68, AY + .64, .50  # floor height, ends of the body, and half its width
def flower(c, x, y, r):
    for k, col in ((1, "#e9b02c"), (.74, "#f3e3bd")): [c.oval(x + r * .58 * k * math.cos(t), y + r * .58 * k * math.sin(t), r * .42 * k, r * .22 * k, col, math.degrees(t)) for t in np.arange(8) * np.pi / 4]
    c.oval(x, y, r * .26, r * .26, "#1f4f9c"); c.oval(x, y, r * .14, r * .14, "#e9b02c")
def scroll(c, x, y, s, l):
    """Leafy tendril that grows sideways from a flower."""
    P_ = [(x + s * l * t, y + 26 * math.sin(t * 7)) for t in np.linspace(0, 1, 24)]; c.line(P_, 7, "#e9b02c")
    for t in (.25, .5, .75, .97): p = (x + s * l * t, y + 26 * math.sin(t * 7)); [c.oval(p[0] + s * 8, p[1] + e * 20, 22, 9, "#e9b02c", s * e * 40) for e in (-1, 1)]
def frame_art(w, h, base="#a92c1b"): c = Canvas(w, h, base); c.rect(16, 16, w - 16, h - 16, "#e9b02c"); c.rect(24, 24, w - 24, h - 24, base); return c
def art_back(): c = frame_art(1024, 440); c.text("DELMAN", 512, 300, 130, "#f6ecd0", .05, "#1f4f9c", .06, fit=760); flower(c, 512, 125, 78); [scroll(c, 512 + s * 96, 125, s, 300) for s in (-1, 1)]; return c
def art_front(): c = frame_art(1024, 440); [flower(c, x, 220, 110) for x in (256, 768)]; c.rect(506, 24, 518, 416, "#e9b02c"); return c
def art_side(): c = Canvas(1024, 256, "#a92c1b"); flower(c, 512, 128, 92); [scroll(c, 512 + s * 115, 128, s, 340) for s in (-1, 1)]; return c
for n, f in dict(back=art_back, front=art_front, side=art_side).items(): label("delman_" + n, f, .3)
def wheel(m):
    """Wooden wheel around the origin, outside facing +x."""
    n = 14; seg = (56, 32, 18)[m.level]
    def hoop_(mat, r0, r1, h, detail=0):
        for l in ([(r1, -h), (r1, h)], [(r1, h), (r0, h)], [(r0, h), (r0, -h)], [(r0, -h), (r1, -h)]): m.lathe(mat, l, seg << m.level, detail)
    with m.at(roll=90):
        hoop_("tyre", R - .018, R, .022); hoop_("delman_blue", R - .070, R - .016, .027); hoop_("delman_cream", R - .056, R - .032, .029, 1)
        for i in range(n):
            a = 2 * math.pi * i / n; d = np.array([math.cos(a), math.sin(a), 0]); off = np.array([0, 0, .012 * (-1) ** i]); m.tube("delman_cream", [d * .06 + off, d * .13 + off, d * .30 + off * .6, d * (R - .064)], [.022, .021, .016, .019], 8); m.tube("delman_blue", [d * .13 + off, d * .165 + off], .0225, 8, 1, False)
        m.lathe("delman_red", [(.045, -.095), (.058, -.09), (.062, -.055), (.080, -.035), (.080, .035), (.062, .055), (.058, .10), (.045, .105)], 28); [m.lathe("strap_yellow", [(.0625 + .018 * (abs(z) < .04), z - .006), (.0655 + .018 * (abs(z) < .04), z), (.0625 + .018 * (abs(z) < .04), z + .006)], 28, 1) for z in (-.030, .030, .075)]
        m.lathe("brass", [(.048, .100), (.048, .135), (.040, .150), (.022, .158), (.020, .170), (0, .174)], 24)
SIDE = [(FRONT, 1.24), (FRONT + .09, 1.21), (FRONT + .20, 1.00), (FRONT + .36, .95), (FRONT + .52, 1.08), (AY + .12, 1.15), (AY + .42, 1.18), (BACK, 1.30)]  # top edge of the side panels, (y, z)
def edge(n): return np.array([catmull([(0, *p) for p in SIDE], min(t, .99999)) for t in np.linspace(0, 1, n)])[:, 1:]
def shaft(y):
    """Middle line of the left shaft as (x, z), given y in the frame of the horse."""
    q = y + HY; return float(np.interp(q, *zip(*[(p[1], p[0]) for p in SHAFT]))), float(np.interp(q, *zip(*[(p[1], p[2]) for p in SHAFT])))
SHAFT = [(.375, HY - .56, 1.03), (.345, HY - .40, 1.00), (.335, HY - .13, .97), (.335, HY + .25, .93), (.350, HY + .65, .87), (.385, FRONT - .22, .78), (.405, FRONT, .705), (.405, FRONT + .40, .685)]
@part("body")
def tub(m):
    n = (26, 13, 7)[m.level]; E = edge(n); m.box("delman_red", (0, AY - .02, FLOOR - .015), (2 * A - .02, 1.32, .03)); [m.box("timber", (0, y, FLOOR - .05), (2 * A - .06, .06, .045), 1) for y in (FRONT + .12, AY, BACK - .10)]
    for s in (-1, 1):
        x = s * A; w = x - s * .022; m.box("delman_red", (x - s * .011, AY - .02, FLOOR - .03), (.026, 1.33, .07))
        for (y0, z0), (y1, z1) in zip(E, E[1:]):
            for X_, flip in ((x, s < 0), (w, s > 0)): q = [(X_, y0, FLOOR), (X_, y1, FLOOR), (X_, y1, z1), (X_, y0, z0)]; m.mesh("delman_red", q[::-1] if flip else q, [(0, 1, 2, 3)], [(p[1], p[2]) for p in q])
        m.tube("strap_yellow", [(x - s * .011, *p) for p in E], .017, 10); m.tube("strap_yellow", [(x + s * .003, FRONT, FLOOR + .01), (x + s * .003, BACK, FLOOR + .01)], .009, 8, 1)
        with m.at(x + s * .002, AY + .02, .885, 90 * s): board(m, "delman_side", 0, 0, .92, .23, -.001, 1)
        for y, h in ((FRONT, 1.24), (BACK, 1.30)): m.box("delman_blue", (x - s * .012, y, (FLOOR - .05 + h) / 2), (.042, .042, h - FLOOR + .05))
    for y, h, t, art in ((FRONT, 1.22, 0, "front"), (BACK, 1.10, 180, "back")): m.box("delman_red", (0, y, (FLOOR + h) / 2), (2 * A - .05, .022, h - FLOOR)); m.tube("strap_yellow", [(-A + .02, y, h), (A - .02, y, h)], .016, 10); e = m.at(0, y, (FLOOR + h) / 2, t); e.__enter__(); board(m, "delman_" + art, 0, 0, 2 * A - .10, h - FLOOR - .05, -.0125); e.__exit__(None, None, None)
    sheet(m, "delman_red", lambda u, v: ((u - .5) * (2 * A - .10), FRONT - .02 - .20 * np.sin(v * 1.45), FLOOR - .02 + .20 * (1 - np.cos(v * 1.45)) - .02), 2, 8, .016); m.tube("strap_yellow", [(-A + .05, FRONT - .02 - .20 * math.sin(1.45), FLOOR - .04 + .20 * (1 - math.cos(1.45))), (A - .05, FRONT - .02 - .20 * math.sin(1.45), FLOOR - .04 + .20 * (1 - math.cos(1.45)))], .010, 8, 1)  # curved splashboard
@part("seats")
def seats(m):
    for y, back in ((AY - .20, True), (AY + .36, True)):
        m.box("delman_red", (0, y, .86), (2 * A - .06, .34, .26)); m.box("timber", (0, y, 1.0), (2 * A - .05, .37, .02), 0, "x"); rbox(m, "cushion", (0, y - .005, 1.045), (2 * A - .08, .37, .08), .032, sub=0)
        for i in range(1, 4): m.box("iron", (-A + .04 + (2 * A - .08) * i / 4, y - .005, 1.0855), (.006, .32, .002), 2)
        z = 1.36; yb = y + .185; rbox(m, "cushion", (0, yb, z - .06), (2 * A - .10, .055, .20), .025); m.tube("chrome_leg", [(-A + .03, yb + .035, 1.0), (-A + .03, yb + .035, z), (-A + .07, yb + .035, z + .045), (A - .07, yb + .035, z + .045), (A - .03, yb + .035, z), (A - .03, yb + .035, 1.0)], .012, 8)
@part("mudguards")
def guards(m):
    r = R + .075; T = np.radians(np.linspace(18, 158, (22, 12, 7)[m.level]))
    for s in (-1, 1):
        x0, x1 = s * (TRACK - .10), s * (TRACK + .085); C = [(AY + r * math.cos(t), R + r * math.sin(t) * .97) for t in T]; P_ = [((x0 + x1) / 2, *c) for c in C]; N = [(0, math.cos(t), math.sin(t)) for t in T]; ribbon(m, "delman_red", P_, np.repeat([[(x1 - x0) / 2, 0, 0]], len(P_), 0), N, .012); [m.tube("strap_yellow", [(x, c[0], c[1] + .004) for c in C], .010, 8, 0) for x in (x0, x1)]
        for i in (.18, .5, .82): y, z = C[int(i * (len(C) - 1))]; m.tube("iron", [(x1 - s * .03, y, z - .004), (s * A, AY + (y - AY) * .8, min(z - .05, 1.08))], .009, 6, 1)
@part("springs_and_axle")
def gear(m):
    m.tube("iron", [(-TRACK - .09, AY, R), (TRACK + .09, AY, R)], .019, 12); m.box("timber", (0, AY, R + .005), (2 * TRACK - .24, .06, .065), 0, "x")
    for s in (-1, 1):
        for k in range(3): l = .46 - .11 * k; m.tube("iron", [(s * .43, AY + l * t, R + .045 + .012 * k * 0 - .013 * k + .055 * (l / .46 * t) ** 2 * (1 if k == 0 else .9)) for t in np.linspace(-1, 1, 9)], .0085, 6, 0 if k == 0 else 1)
        m.box("iron", (s * .43, AY, R + .03), (.06, .08, .07), 1); [m.tube("iron", [(s * .43, AY + e * .46, R + .10), (s * .43, AY + e * .46, FLOOR - .03)], .011, 6, 1) for e in (-1, 1)]
@part("steps")
def steps(m):
    m.box("iron", (0, BACK + .16, .44), (.42, .17, .018)); [m.tube("iron", [(s * .19, BACK - .06, FLOOR - .04), (s * .19, BACK + .06, .62), (s * .19, BACK + .10, .44), (s * .19, BACK + .24, .432)], .011, 7) for s in (-1, 1)]
    for s in (-1, 1): m.box("iron", (s * (A + .085), FRONT + .02, .44), (.15, .13, .016)); m.tube("iron", [(s * (A - .02), FRONT + .02, FLOOR - .03), (s * (A + .02), FRONT + .02, .46), (s * (A + .15), FRONT + .02, .432)], .011, 7)
@part("shafts")
def shafts(m):
    for s in (-1, 1):
        L = smooth([(s * x, y, z) for x, y, z in SHAFT], (30, 16, 9)[m.level]); m.tube("delman_red", L, np.linspace(.024, .032, len(L)), 12); tip = SHAFT[0]; C = smooth([(s * tip[0], tip[1], tip[2]), (s * (tip[0] + .035), tip[1] - .075, tip[2] + .015), (s * (tip[0] + .085), tip[1] - .070, tip[2] + .045), (s * (tip[0] + .095), tip[1] + .010, tip[2] + .050)], 12 >> min(m.level, 1)); m.tube("delman_blue", C, np.linspace(.026, .021, len(C)), 12)  # the end curls outwards
        for y in (HY - .30, HY + .10, HY + .55, FRONT - .14): x, z = shaft(y - HY); m.tube("strap_yellow", [(s * x, y - .012, z), (s * x, y + .012, z)], .0305, 12, 1)
    y = FRONT - .10; x, z = shaft(y - HY); m.tube("delman_red", [(-x, y, z), (x, y, z)], .022, 10)  # cross bar
    a, b = HY + .90, FRONT + .04; za, zb = shaft(a - HY)[1] - .02, FLOOR - .05; sheet(m, "dung_canvas", lambda u, v: (np.cos(np.pi * u) * -.345, a + (b - a) * v, za + (zb - za) * v - (.17 - .03 * v) * np.sin(np.pi * u) - .01 * np.sin(np.pi * v)), 16, 5, .006); m.tube("rein", [(-.345 * math.cos(np.pi * u), a, za - .17 * math.sin(np.pi * u)) for u in np.linspace(0, 1, 15)], .008, 6, 1)
POSTS = [(x, y) for y in (FRONT + .02, BACK - .02) for x in (-A + .01, A - .01)]; ROOF = 2.10; RX, RY0, RY1 = .62, FRONT - .16, BACK + .14
dome = lambda x, y: ROOF + .085 * (1 - (x / RX) ** 2) + .045 * (1 - ((y - (RY0 + RY1) / 2) / ((RY1 - RY0) / 2)) ** 2)
@part("canopy")
def canopy(m):
    f = lambda u, v: ((u - .5) * 2 * RX, RY0 + (RY1 - RY0) * v, dome((u - .5) * 2 * RX, RY0 + (RY1 - RY0) * v)); sheet(m, "delman_canopy", f, 14, 16, .008); sheet(m, "delman_lining", lambda u, v: (lambda p: (p[0] * .985, p[1], p[2] - .010))(f(1 - u, v)), 14, 16, .003)
    C = [(-RX, RY0), (RX, RY0), (RX, RY1), (-RX, RY1), (-RX, RY0)]
    for (x0, y0), (x1, y1) in zip(C, C[1:]):
        k = (14, 8, 4)[m.level]; L = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, k)]; m.tube("strap_yellow", [(x, y, dome(x, y)) for x, y in L], .013, 8); w = math.hypot(x1 - x0, y1 - y0); d = np.array([(x1 - x0) / w, (y1 - y0) / w]); nrm = (d[1], -d[0], 0); q = round(w / .062) if m.level < 2 else 3; e = w / q
        for i in range(q):  # pointed flags in red and yellow
            c = "strap_red" if i % 2 == 0 else "strap_yellow"; p = lambda t: (x0 + d[0] * t, y0 + d[1] * t); a, b, h = p(e * i), p(e * (i + 1)), p(e * (i + .5)); V = [(*a, dome(*a)), (*a, dome(*a) - .055), (*h, dome(*h) - .100), (*b, dome(*b) - .055), (*b, dome(*b))]; V = V if m.level < 2 else [V[0], V[1], V[3], V[4]]; k_ = range(len(V)); O = [(v[0] + nrm[0] * .004, v[1] + nrm[1] * .004, v[2]) for v in V]; m.mesh(c if m.level < 2 else "strap_red", O, [k_], [(0, 0)] * len(V)); m.mesh(c if m.level < 2 else "strap_red", V[::-1], [k_], [(0, 0)] * len(V))
    for x, y in POSTS: z0 = 1.24 if y < AY else 1.30; m.tube("chrome_leg", [(x, y, z0 - .20), (x, y, z0 + .3), (x, y, dome(x, y) - .012)], .0125, 10)
    for y in (FRONT + .02, AY, BACK - .02): m.tube("chrome_leg", [(x, y, dome(x, y) - .022) for x in np.linspace(-RX + .03, RX - .03, 9)], .009, 7, 1)
    for s in (-1, 1): m.tube("chrome_leg", [(s * (A - .01), y, dome(A, y) - .024) for y in np.linspace(RY0 + .04, RY1 - .04, 9)], .009, 7, 1)
@part("pompoms")
def ornaments(m):
    for i, (x, y) in enumerate([(-RX, RY0), (0, RY0), (RX, RY0), (-RX, RY1), (RX, RY1), (-RX, AY), (RX, AY)]): z = dome(x, y); m.tube("strap_yellow", [(x, y, z - .01), (x, y, z - .13)], .004, 5, 1); pompom(m, (x, y, z - .165), .042, seed=20 + i); tassel(m, (x, y, z - .20), .13, .017)
@part("lanterns")
def lanterns(m):
    for s in (-1, 1):
        with m.at(s * (A + .075), FRONT + .01, 1.10):
            m.tube("brass", [(-s * .07, 0, .03), (-s * .03, 0, .015), (0, 0, .0)], .007, 6, 1); m.lathe("brass", [(0, -.03), (.018, -.026), (.012, -.012), (.050, 0), (.050, .014), (.040, .018)], 16); m.lathe("lamp_warm", [(.036, .018), (.036, .125)], 14); m.lathe("glass_clear", [(.043, .018), (.043, .125)], 16, 1); [m.tube("brass", [(.045 * math.cos(t), .045 * math.sin(t), .015), (.045 * math.cos(t), .045 * math.sin(t), .13)], .0035, 5, 1) for t in np.arange(6) * np.pi / 3]; m.lathe("brass", [(.056, .125), (.056, .135), (.030, .165), (.020, .170), (.020, .190), (.026, .194), (0, .204)], 16)
@part("whip")
def whip(m): x, y = A - .06, FRONT + .05; m.tube("timber", [(x, y, 1.02), (x + .01, y - .02, 1.45)], [.010, .007], 7, 1); m.tube("rein", smooth([(x + .01, y - .02, 1.45), (x + .02, y - .08, 1.80), (x + .02, y - .26, 1.96), (x + .01, y - .46, 1.84), (x, y - .50, 1.60)], 16 >> min(m.level, 1)), np.linspace(.006, .0025, 16 >> min(m.level, 1)), 5, 1)
def cart(m): tub(m); seats(m); guards(m); gear(m); steps(m); shafts(m); canopy(m); ornaments(m); lanterns(m); whip(m)
def horse(m):
    with m.at(0, HY, 0): pony(m, shaft, (.13, FRONT + .10 - HY, 1.262))
WHEELS = (("wheel_left", (TRACK, AY, R), 0), ("wheel_right", (-TRACK, AY, R), 180))
def turned(m, turn):
    with m.at(turn=turn): wheel(m)
def export_delman(name, info, views, zoom):
    """Like export_bus() in bus.py, but the horse is a part of its own."""
    P_ = [("cart", cart, (0, 0, 0)), ("horse", horse, (0, 0, 0))] + [(n, lambda m, t=t: turned(m, t), loc) for n, loc, t in WHEELS]; folder = f"{sys_assets()}/vehicles/{name}"; os.makedirs(folder, exist_ok=True); counts = []
    for level in (0,) if FAST else (2, 1, 0):
        root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); obs = []
        for n, make, loc in P_: m = Model(level); make(m); o = m.finish(n); o.name = n; o.location = loc; o.parent = root; obs.append(o)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs + [root]]; bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{'_lod%d' % level if level else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_vertex_color="NONE"); counts.insert(0, sum(map(triangles, obs))); print("PARTS", level, {o.name: triangles(o) for o in obs})
        if level: [bpy.data.objects.remove(o) for o in obs + [root]]
    bpy.context.view_layer.update(); v = np.array([tuple(o.matrix_world @ q.co) for o in obs for q in o.data.vertices]); lo, hi = v.min(0), v.max(0); d = hi - lo; print("BOX", lo, hi)
    info = dict(name=name, **info, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[0], **{f"triangles_lod{i}": c for i, c in enumerate(counts) if i}, parts=[n for n, *_ in P_], material=sorted({x.name for o in obs for x in o.data.materials})); json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False)
    B = float(np.linalg.norm(d)); k = outdoors(B); c = (lo + hi) / 2
    for i, view in enumerate(views): photo(k, f"{folder}/preview{'_%d' % i if i else ''}.png", view, c, B * 1.48 / zoom)
    print("ASSETS", name, counts, info["size_m"])
export_delman("delman", dict(title="Delman with a pony", category="vehicles", style="Javanese horse cart"), ((52, 10), (-140, 13), (90, 4), (18, 8)), 1.12)
[bpy.data.materials.remove(x) for x in list(bpy.data.materials)]  # the photos changed them; the .blend gets fresh ones
def loose(m): cart(m); horse(m)
save_blend("vehicles", "delman", loose, lambda m: turned(m, 0), (("wheel_left", WHEELS[0][1]), ("wheel_right", WHEELS[1][1])))
right = bpy.data.objects["wheel_right"]; right.rotation_euler[2] = math.pi; bpy.ops.wm.save_mainfile(compress=True)
