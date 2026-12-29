"""Electric SUV of an invented make, BENTALA: upright, five seats, with doors, a tailgate, and a steering wheel that move. Original shape."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from car import *; from exporter import *
import openvdb, shapes
clear_scene(); OUT = sys.argv[sys.argv.index("--") + 1]; SF, SR, R, TRACK, ARCH = 1.35, -1.27, .358, .782, .418; H = np.array((.042, .026, .026))
MATERIALS.update({"lining": ("#c4c1ba", 0, .85, {}), "trim_dark": ("#202225", 0, .62, {}), "carpet": ("#191a1c", 0, .95, {}), "piping": ("#2c78cf", 0, .5, {}), "ambient": ("#3a8dff", 0, .4, dict(glow=1.2)), "silver": ("#b4b8bd", .85, .3, {}), "fins": ("#1a1b1e", .3, .45, {}), "seat_belt": ("#141517", 0, .8, {}), "buckle": ("#b3201c", 0, .4, {}), "picture": ("#6fa8d8", 0, .3, dict(glow=.8)), "picture_light": ("#e6eef5", 0, .3, dict(glow=.9)), "picture_hill": ("#39618c", 0, .3, dict(glow=.6)), "picture_field": ("#4fa56f", 0, .3, dict(glow=.7))})
# --- The surface: one formula, negative inside, so that the sky mirrors in it without steps ---
step = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, None)
def outer(a, b, r): return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))  # both, with a rounded edge
def either(a, b, r): return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))  # one or the other, with a hollow corner
def roof(s, x): return 1.612 - .040 * step(s, -.35, .45) ** 2 - .050 * step(-s, .35, 1.85) ** 2 - .035 * (x / .6) ** 2
def body(s, x, z):
    x = np.abs(x); W = .912 - .030 * np.minimum(step(-z, -.45, -.20), 1.2) ** 2 - .024 * np.minimum(step(z, .78, 1.03), 1.3) ** 2
    W = W - .011 * np.exp(-((z - .50) / .10) ** 2) * np.exp(-(((s - .04) / .80) ** 4)) - .035 * np.minimum(step(s, 1.35, 2.15), 1.3) ** 2 - .045 * np.minimum(step(-s, 1.2, 2.1), 1.3) ** 2
    for c in (SF, SR): W = W + .013 * np.exp(-((np.hypot(s - c, z - R) - .435) / .055) ** 2)
    front = s - (2.185 - .085 * (x / .9) ** 2 - .045 * np.minimum(step(z, .62, .97), 1.3) ** 2 - .10 * np.minimum(step(-z, -.36, -.16), 1) ** 2)
    rear = -s - (2.195 - .075 * (x / .9) ** 2 - .045 * np.minimum(step(z, .88, 1.07), 1.4) ** 2 - .10 * np.minimum(step(-z, -.42, -.20), 1) ** 2)
    t = np.clip((s - .95) / 1.15, 0, 1); k = np.clip((s - .70) / .25, 0, 1); k = k * k * (3 - 2 * k)
    top = z - ((1.064 - .068 * t ** 1.6 - .012 * t ** 6) * k + (1.025 + .035 * np.clip((.9 - s) / 3, 0, 1)) * (1 - k) - .026 * (x / .85) ** 2 + .009 * np.exp(-((x - .72) / .07) ** 2) * k)
    low = outer(outer(outer(outer(x - W, front, .20), rear, .17), top, .045), .20 - z, .04)
    Wg = .862 - .30 * (z - 1.02) - .10 * np.clip(z - 1.02, 0, 1) ** 2 - .035 * np.minimum(step(-s, .6, 2.0), 1.2) ** 2 - .030 * np.minimum(step(s, .2, 1.0), 1.2) ** 2
    glass = .576 * s + .817 * z - 1.428 + .070 * (x / .7) ** 2; back = -.837 * s + .547 * z - 2.344 + .045 * (x / .7) ** 2
    high = np.maximum(outer(outer(outer(x - Wg, glass, .055), back, .05), z - roof(s, x), .07), .95 - z); return either(low, high, .018)
def settled(q, rounds=5):
    """Points moved onto the surface."""
    for _ in range(rounds):
        f = body(*q.T); g = np.stack([(body(*(q + e).T) - body(*(q - e).T)) / 2e-4 for e in np.eye(3) * 1e-4], 1); q = q - g * (f / np.maximum((g * g).sum(1), .05))[:, None]
    return q
def surface(name):
    """The formula as a mesh in even rows, a little longer than high. In rows the horizon mirrors as one straight line; in loose triangles it would look torn."""
    lo = np.array((-2.35, -1.02, .12)); n = np.ceil((np.array((2.33, 1.02, 1.72)) - lo) / H).astype(int); a = [lo[i] + np.arange(n[i]) * H[i] for i in range(3)]; g = openvdb.FloatGrid(9.); g.copyFromArray(body(*np.meshgrid(*a, indexing="ij")).astype(np.float32))
    V, F = g.convertToQuads(0.); q = settled(np.asarray(V, float) * H + lo); bm = bmesh.new(); v = [bm.verts.new(P(*p)) for p in q]; [bm.faces.new([v[i] for i in f]) for f in np.asarray(F)]; return obj_part(name, bm, "paint", 50)
def upright(q, h=1e-4):
    """The direction in which the surface looks at these points."""
    g = np.stack([body(*(q + e).T) - body(*(q - e).T) for e in np.eye(3) * h], 1); return g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
def points(o): q = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); return np.c_[-q[:, 1], q[:, 0], q[:, 2]]
def place(o, q): o.data.vertices.foreach_set("co", np.c_[q[:, 1], -q[:, 0], q[:, 2]].ravel()); o.data.update()
def exact(o):
    """Normals from the formula, outside and inside: however few triangles there are, the sky mirrors in them without steps."""
    if "origin" not in o: return
    me = o.data; q = points(o); f, g = body(*q.T), upright(q); g = np.c_[g[:, 1], -g[:, 0], g[:, 2]]; skin_ = (np.abs(f) < .004) | (np.abs(f + SHEET) < .017); n = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", n); n = n.reshape(-1, 3); c = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", c); v = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", v)
    n = np.repeat(n, c, 0); d = (n * g[v]).sum(1); on = skin_[v] & (np.abs(d) > .85); all_on = np.repeat(np.minimum.reduceat(on, np.r_[0, np.cumsum(c)[:-1]]), c); n[all_on] = g[v][all_on] * np.sign(d[all_on])[:, None]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(n.tolist()); del o["origin"]
shapes.restore = exact; shapes.SOLVER_ORDER[:] = ["MANIFOLD", "EXACT"]; SHEET = .026  # the first one keeps a closed body closed, however often it is cut
def closed(o):
    """A cut can leave a tiny hole, and then the next one no longer knows inside from outside."""
    bm = bmesh.new(); bm.from_mesh(o.data); e = [e for e in bm.edges if len(e.link_faces) != 2]
    if e: bmesh.ops.remove_doubles(bm, verts=list({v for x in e for v in x.verts}), dist=2e-5); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=12); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data)
    left = sum(len(e.link_faces) != 2 for e in bm.edges); bm.free()
    if left: print("STILL OPEN", o.name, left)
def refined(o, most=5., least=.004, rounds=3):
    """More points where the paint bends. Without them, reflections ripple along the rounded edges. Below it there is only rough black plastic."""
    for _ in range(rounds):
        bm = bmesh.new(); bm.from_mesh(o.data); g = upright(points(o)); e = [e for e in bm.edges if e.calc_length() > least and min(v.co.z for v in e.verts) > .31 and g[e.verts[0].index] @ g[e.verts[1].index] < math.cos(math.radians(most))]
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); place(o, settled(points(o)))
def shell():
    """The body as a hollow sheet. The inside is hardly seen, so it gets a third of the triangles."""
    a = surface("bodywork"); c = a.copy(); c.data = a.data.copy(); bpy.context.scene.collection.objects.link(c)
    belly = a.vertex_groups.new(name="belly"); z = points(a)[:, 2]; belly.add(np.flatnonzero(z < .212).tolist(), 1., "REPLACE"); share = float((np.array([z[list(f.vertices)].max() for f in a.data.polygons]) < .212).mean())
    for o, r in ((a, 1 - share * .93), (c, .20)): m = o.modifiers.new("d", "DECIMATE"); m.ratio = r; m.vertex_group = "belly" if o == a else ""; apply_all(o); o.vertex_groups.clear(); place(o, settled(points(o)))
    refined(a)
    q = points(c); place(c, q - upright(q) * SHEET); c.data.flip_normals(); c.data.materials[0] = material("lining"); a = merge_parts("bodywork", [a, c]); closed(a); origin(a); return a
def cut(name, line, axis, lo, hi, mat, gap=.0015, **k):
    """Take a part out of the body, and check that it really is a part of the body."""
    o = extract(b, name, line, axis, lo, hi, mat, gap, **k); closed(b); closed(o); assert len(o.data.polygons), f"{name} is empty"; far = float(np.abs(body(*points(o).T)).max()); assert far < .07, f"{name} reaches {far:.2f} m away from the body"; return o
def seam(*a, **k): groove(b, *a, **k); closed(b)
b = shell(); O, K, C = [], [], []
both = lambda q: [*q, *[(-x, z) for x, z in reversed(q) if abs(x) > 1e-6]]  # an outline seen from the front, drawn on one side only
side = lambda m, lo=.3, hi=1.2: (lo, hi) if m > 0 else (-hi, -lo)
# --- Wheel arches ---
for c in (SF, SR):
    for m in (1, -1): punch(b, prism([(c + math.cos(t) * ARCH, max(R + math.sin(t) * ARCH, -.1)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], "x", *side(m, .52)))
    bm = bmesh.new()
    for m in (1, -1):
        q = [[bm.verts.new(P(c + math.cos(t) * (ARCH + .002), m * x, R + math.sin(t) * (ARCH + .002))) for t in np.linspace(-.42, math.pi + .42, 40)] for x in (.55, .895)]
        for j in range(39): bm.faces.new((q[0][j], q[0][j + 1], q[1][j + 1], q[1][j]))
        bm.faces.new(q[0])
    O.append(obj_part("wheel_well", bm, "plastic"))
# --- Glass ---
O.append(cut("glass_front", both([(0, 1.548), (.38, 1.543), (.545, 1.522), (.602, 1.470), (.768, 1.135), (.752, 1.098), (.40, 1.091), (0, 1.090)]), "s", .1, 1.2, "glass", .003, sharp=()))
GLASS = dict(front=[(.650, 1.066), (.243, 1.394), (.118, 1.488), (.020, 1.522), (-.128, 1.532), (-.142, 1.066)], rear=[(-.238, 1.066), (-.232, 1.533), (-.80, 1.530), (-.955, 1.505), (-1.050, 1.300), (-1.075, 1.069)], back=[(-1.150, 1.071), (-1.120, 1.300), (-1.035, 1.517), (-1.49, 1.500), (-1.575, 1.466), (-1.900, 1.100), (-1.875, 1.078)])
glass = {(w, m): cut(f"glass_{w}", GLASS[w], "x", *side(m), "glass" if w == "front" else "glass_dark", .003, sharp=tuple(range(len(GLASS[w])))) for w in GLASS for m in (1, -1)}
O += [glass["back", 1], glass["back", -1], cut("glass_roof", [(.09, .46), (.05, .50), (-1.16, .50), (-1.20, .46), (-1.20, -.46), (-1.16, -.50), (.05, -.50), (.09, -.46)], "z", 1.45, 1.75, "glass_dark", .003, rough=True)]
rear_glass = cut("glass_rear", both([(0, 1.492), (.50, 1.482), (.585, 1.455), (.668, 1.180), (.640, 1.128), (0, 1.120)]), "s", -2.5, -1.6, "glass_dark", .003, sharp=())
PILLAR = [(-1.02, 1.045), (-1.02, 1.30), (-.93, 1.532), (-1.08, 1.530), (-1.20, 1.045)]
# --- Doors ---
DOORS = dict(front=([(.752, 1.040), (.268, 1.425), (.150, 1.516), (.030, 1.546), (-.182, 1.556), (-.196, 1.03), (-.196, .335), (.775, .335), (.800, .420), (.806, .85), (.792, .97)], (.80, .858)), rear=([(-.204, 1.03), (-.190, 1.556), (-.82, 1.553), (-1.010, 1.533), (-1.095, 1.300), (-1.112, 1.03), (-1.105, .955), (-1.005, .840), (-.865, .690), (-.795, .520), (-.770, .335), (-.204, .335)], (-.215, .858)))
moving = []
def hinged(name, parts, at):
    """One object whose origin lies on its hinge."""
    o = merge_parts(name, parts); q = P(*at); o.data.transform(Matrix.Translation(-q)); o.location = q; moving.append(o); return o
def handle(s, m):
    x = m * .902; dish = revolve("dish", [(.001, -.014), (.030, -.012), (.043, -.002), (.047, .0035)], (s, x, .905), (0, m, .06), "trim_dark", 32); dish.data.transform(Matrix.Translation(P(s, 0, .905)) @ Matrix.Diagonal((1, 1.75, .92, 1)) @ Matrix.Translation(-P(s, 0, .905)))
    return [dish, tube("handle", [(s + .082, x - m * .004, .909), (s + .045, x + m * .012, .912), (s - .02, x + m * .015, .911), (s - .082, x - m * .004, .907)], [.006, .0105, .0105, .006], "paint", 12, flatten_z=1.25)]
def door_trim(w, m):
    """The inner side of a door: a padded panel, a dark strip with a line of light, the pull handle, the armrest, and the pocket."""
    a = .70 if w == "front" else -.30; e = -.135 if w == "front" else -.985; c = lambda s, z: m * (.838 - .035 * np.clip((.55 - z) / .2, 0, 1)); mid = (a + e) / 2
    line = [(a, 1.035, .020), *([(e, 1.035, .020), (e, .70, .026), (e, .56, .026), (e, .37, .022)] if w == "front" else [(-1.055, 1.035, .020), (-1.045, .965, .022), (-.950, .845, .026), (-.822, .690, .026), (-.752, .520, .024), (-.732, .37, .022)]), (a, .37, .022), (a + .02, .70, .026)]
    o = [panel("door_trim", line, "trim_dark", cx=c, border=.75, r=.03, res=.032, sharp=(0, 1, len(line) - 3, len(line) - 2)), panel("door_strip", [(a - .02, .975, .004), (mid, .955, .004), (e + .03, .925, .004), (e + .03, .895, .004), (mid, .905, .004), (a - .02, .915, .004)], "plastic_smooth", cx=m * .812, border=.8, r=.006, res=.02), tube("door_light", [(a - .02, m * .806, .908), (mid, m * .806, .898), (e + .03, m * .806, .888)], .0035, "ambient", 6)]
    o += [panel("armrest", [(a - .10, .775, .030), (mid, .765, .038), (e + .05, .770, .036), (e + .05, .715, .034), (mid, .700, .036), (a - .06, .735, .026)], "seat_leather", cx=m * .800, border=.6, r=.024, res=.016), tube("pull", [(a - .13, m * .803, .955), (a - .17, m * .782, .925), (a - .24, m * .782, .895), (a - .27, m * .803, .885)], .0085, "silver", 10, flatten_z=.8), panel("pocket", [(a - .12, .55, .022), (e + .22, .55, .022), (e + .25, .42, .020), (a - .10, .42, .020)], "plastic", cx=m * .800, border=.7, r=.02, res=.02), box("window_switch", (a - .20, m * .797, .806), (.13 if w == "front" and m < 0 else .06, .036, .008), "plastic_smooth", .002)]
    return o
for w, (line, (hs, hx)) in DOORS.items():
    for m in (1, -1):
        d = cut("door", line, "x", *side(m, .45), "paint", .0032, sharp=tuple(range(len(line)))); fr = extract(d, "door_frame", [(1.2, 1.043), (1.2, 1.8), (-1.4, 1.8), (-1.4, 1.043)], "x", *side(m), "plastic_smooth", .0008, rough=True); parts = [d, fr, glass[w, m], *handle(-.07 if w == "front" else -.90, m), *door_trim(w, m)]
        if w == "rear": parts.append(extract(glass[w, m], "window_bar", [(-.842, 1.0), (-.834, 1.6), (-.854, 1.6), (-.862, 1.0)], "x", *side(m), "plastic_smooth", .0004, rough=True))
        else:
            for k, name, mat in ((0, "side_mirror", "paint"), (-.047, "mirror", "mirror")):
                sp = panel(name, [(-.105, .005, .050), (-.118, .060, .055), (-.095, .122, .050), (.02, .138, .050), (.100, .115, .045), (.112, .050, .045), (.085, .002, .045), (0, -.012, .050)], mat, border=.35, r=.05, res=.014) if name == "side_mirror" else panel(name, [(-.088, .014, .001), (-.098, .060, .001), (-.078, .108, .001), (.02, .121, .001), (.085, .098, .001), (.092, .050, .001), (.070, .014, .001)], mat, border=.8, r=.004, res=.02)
                sp.data.transform(Matrix.Translation(P(.665 + k, .985 * m, 1.075)) @ Matrix.Rotation(math.radians(-90 + 8 * m), 4, "Z")); parts.append(sp)
            parts.append(tube("mirror_foot", [(.665, m * .855, 1.052), (.665, m * .915, 1.062), (.665, m * .955, 1.092)], [.030, .022, .020], "plastic_smooth", 12, flatten_z=.55))
        hinged(f"door_{'left' if m > 0 else 'right'}_{w}", parts, (hs, m * hx, .70))
for m in (1, -1): O += [cut("pillar", PILLAR, "x", *side(m), "plastic_smooth", .0008, rough=True), cut("window_seal", enlarge(curve_part(GLASS["back"], True, 6, tuple(range(7))), .014), "x", *side(m), "plastic_smooth", .0008, rough=True)]
def reach(x, z, front=True):
    """How far forward (or back) the body goes at these places, seen from the front (or the back)."""
    m = 1 if front else -1; lo, hi = np.zeros(len(x)), np.full(len(x), 2.6)
    for _ in range(30): t = (lo + hi) / 2; inside = body(m * t, x, z) < 0; lo, hi = np.where(inside, t, lo), np.where(inside, hi, t)
    return m * lo
def typed(text, size, mat, spread=1., depth=0., fine=3):
    """Words as a mesh, around the middle of their line."""
    c = bpy.data.curves.new("words", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude, c.space_character, c.resolution_u = text, size, "CENTER", "CENTER", depth / 2, spread, fine; k = bpy.data.objects.new("words", c); bpy.context.scene.collection.objects.link(k); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(k)
    o = bpy.data.objects.new("words", me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(material(mat)); return o, np.array([tuple(a.co) for a in me.vertices])
def letters(text, size, z, front, mat="silver", spread=1.35, depth=.0016):
    """The invented name, lying on the curved body."""
    o, v = typed(text, size, mat, spread, depth); m = 1 if front else -1; x, up = v[:, 0] * m, v[:, 1] + z; place(o, np.c_[reach(x, up, front) + m * (v[:, 2] + depth / 2), x, up]); return o
def relief(name, shapes_, mat, depth, below=.002):
    """Flat pieces, drawn from the front as outlines, that stand out of the body by their depth."""
    bm = bmesh.new()
    for g in shapes_:
        x, z = np.array(g).T; t = reach(x, z); a, c = ([bm.verts.new(P(*q)) for q in zip(t + d, x, z)] for d in (depth, -below)); bm.faces.new(a); [bm.faces.new((a[i], c[i], c[(i + 1) % len(a)], a[(i + 1) % len(a)])) for i in range(len(a))]
    return obj_part(name, bm, mat, 30)
# --- Tailgate ---
TG = both([(0, 1.553), (.52, 1.543), (.610, 1.505), (.715, 1.150), (.735, 1.050), (.735, .720), (.690, .655), (0, .650)]); lights = cut("taillight", both([(0, 1.030), (.96, 1.030), (.96, .945), (.74, .945), (.70, .978), (0, .978)]), "s", -2.5, -1.80, "red", .002, rough=True)
glow = extract(lights, "brake_line", both([(0, 1.012), (.95, 1.012), (.95, 1.002), (0, 1.002)]), "s", -2.5, -1.82, "brake_light_on", .0004, rough=True); mids = [extract(o, "middle", [(-.735, 1.2), (.735, 1.2), (.735, .9), (-.735, .9)], "s", -2.5, -1.7, mt, .002, rough=True) for o, mt in ((lights, "red"), (glow, "brake_light_on"))]
gate = cut("tailgate", TG, "s", -2.5, -1.60, "paint", .0036, sharp=tuple(range(len(TG)))); O += [lights, glow]
spoiler = panel("spoiler", [(-1.62, 1.585, .56), (-1.86, 1.560, .57), (-1.905, 1.545, .565), (-1.86, 1.530, .56), (-1.70, 1.528, .56)], "paint", border=.94, r=.03, res=.02)
hinged("tailgate", [gate, rear_glass, *mids, spoiler, panel("gate_trim", [(-1.70, 1.50, .55), (-2.02, 1.06, .64), (-2.115, .98, .68), (-2.125, .70, .66), (-2.105, .70, .66), (-2.095, .97, .68), (-2.00, 1.055, .64), (-1.685, 1.49, .55)], "plastic", border=.98, r=.01, res=.02), tube("rear_wiper", [(-2.085, .02, 1.095), (-2.040, .16, 1.165), (-1.985, .36, 1.205)], .007, "plastic", 6), box("wiper_hub", (-2.075, .02, 1.095), (.03, .045, .035), "plastic", .008), plate("plate_rear", -2.202, .790, 3, .40, .125), letters("BENTALA", .046, .905, False, "steel_dark")], (-1.64, 0, 1.545))
O += [cut("bumper_lower", [(-1, .425), (1, .425), (1, .1), (-1, .1)], "s", -2.5, -1.60, "plastic", .002, rough=True), cut("reflector", [(.52, .505), (.74, .530), (.74, .500), (.52, .482)], "s", -2.5, -1.8, "red", .001, mirror=True, rough=True), plate("plate_front", 2.205, .440, 0, .40, .125, front=True)]
# --- Front: one dark band with the lamps, and the large opening ---
band = cut("band", [(-.96, .950), (.96, .950), (.96, .866), (-.96, .866)], "s", 1.70, 2.5, "screen", .002, rough=True)
O += [band, extract(band, "grille", both([(0, .942), (.485, .942), (.505, .874), (0, .874)]), "s", 1.6, 2.5, "plastic_smooth", .001, rough=True)]
for up, lo in ((.944, .937), (.879, .872)): O.append(extract(band, "light_line", [(.53, up), (.955, up), (.955, lo), (.53, lo)], "s", 1.735, 2.5, "led", .0004, mirror=True, rough=True))
O.append(extract(band, "light_end", [(.53, .9365), (.538, .9365), (.538, .8795), (.53, .8795)], "s", 1.6, 2.5, "led", .0004, mirror=True, rough=True))
for x in (.600, .655, .710): O.append(extract(band, "lamp_eye", [(x + .018 * math.cos(t) * k, .908 + .015 * math.sin(t) * k) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False) for k in [(abs(math.cos(t)) ** 4 + abs(math.sin(t)) ** 4) ** -.25]], "s", 1.6, 2.5, "led", .0008, mirror=True, rough=True))
O.append(letters("BENTALA", .040, .908, True)); mouth = cut("mouth", both([(0, .592), (.74, .592), (.795, .570), (.800, .345), (.775, .318), (0, .318)]), "s", 1.7, 2.5, "plastic", .002, sharp=tuple(range(12)))
O += [mouth, extract(mouth, "corner_block", [(.545, .584), (.735, .584), (.787, .564), (.792, .350), (.770, .326), (.545, .326)], "s", 1.7, 2.5, "paint", .0025, mirror=True, rough=True)]
O.append(extract(mouth, "strip", both([(0, .574), (.530, .574), (.530, .496), (0, .496)]), "s", 1.7, 2.5, "silver", .001, rough=True)); leaves = []
for i in range(-14, 15):  # the four leaves of kawung, a batik motif
    for j in (0, 1):
        for t in (45, 135, 225, 315): a = math.radians(t); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); leaves.append([(i * .036 + u[0] * (.0095 + .0075 * math.cos(k)) + v[0] * .0042 * math.sin(k), .517 + j * .036 + u[1] * (.0095 + .0075 * math.cos(k)) + v[1] * .0042 * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 8, endpoint=False)])
O += [relief("kawung", leaves, "plastic", .0007, .0005), relief("slat", [[(x - .028, z), (x + .028, z), (x + .028, z + .010), (x - .028, z + .010)] for j, z in enumerate(np.arange(.335, .485, .022)) for x in np.arange(-.48 + (j % 2) * .034, .52, .068)], "plastic_smooth", .006)]
O += [cut("chin", [(-1, .300), (1, .300), (1, .1), (-1, .1)], "s", 1.66, 2.5, "plastic", .002, rough=True), cut("sill", [(1.02, .318), (-.95, .318), (-.95, .1), (1.02, .1)], "x", .3, 1.2, "plastic", .002, mirror=True, rough=True), box("camera", (2.181, 0, .700), (.012, .020, .040), "plastic_smooth", .004)]
O.append(cut("charge_flap", [(1.075, .925), (.935, .925), (.935, .800), (1.075, .800)], "x", .5, 1.2, "paint", .002, sharp=()))
seam([(1.70, .957), (1.62, .976), (1.50, .988), (1.30, 1.000), (.93, 1.012)], "x", .004, .03, .5, 1.2, mirror=True); seam([(-.96, .957), (.96, .957)], "s", .004, .03, 1.70, 2.5, fine=False); seam([(1.70, .890), (1.62, .830), (1.585, .760)], "x", .003, .03, .5, 1.2, mirror=True)
O += [tube("rail", [(.17, .580, 1.588), (.05, .588, 1.622), (-.50, .594, 1.634), (-1.20, .580, 1.618), (-1.52, .568, 1.590), (-1.60, .565, 1.568)], [.008, .012, .012, .012, .012, .008], "silver", 12, mirror=True), panel("fin", [(-1.36, 1.565, .020), (-1.48, 1.612, .011), (-1.55, 1.620, .006), (-1.56, 1.552, .022)], "paint", border=.5, r=.02, res=.01)]
O += [tube("wiper", [(.985, .60, 1.078), (1.000, .28, 1.086), (.985, -.06, 1.095)], .007, "plastic", 6), tube("wiper2", [(1.005, -.10, 1.082), (.990, -.42, 1.084), (.950, -.66, 1.085)], .007, "plastic", 6), box("underbody", (0, 0, .225), (3.6, 1.36, .07), "plastic", .02)]
# --- Cabin ---
def lay(at, tilt, u, v, w):
    """From a plane that faces the seats (right and up as the driver sees it, and how far out of it) to the car."""
    c, k = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); return np.c_[at[0] + v * k - w * c, at[1] - u, at[2] + v * c + w * k]
def rounded(w, h, r, x=0., y=0., n=4): return [(x + a * (w / 2 - r) + r * math.cos(t), y + b_ * (h / 2 - r) + r * math.sin(t)) for q, (a, b_) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for t in np.radians(np.linspace(90 * q, 90 * q + 90, n + 1))]
def slab(name, rings, at, tilt, mat):
    """Outlines on such a plane, each with its distance: a single one is a flat picture, several make a closed body."""
    bm = bmesh.new(); r = [[bm.verts.new(P(*q)) for q in lay(at, tilt, *np.array(g).T, w)] for g, w in rings]; bm.faces.new(r[-1])
    if len(r) > 1: bm.faces.new(r[0][::-1]); [bm.faces.new((a[i], c[i], c[(i + 1) % len(a)], a[(i + 1) % len(a)])) for c, a in zip(r, r[1:]) for i in range(len(a))]
    o = obj_part(name, bm, mat, 40); f = o.data.polygons[0].normal
    if len(rings) == 1 and f.dot(P(-math.cos(math.radians(tilt)), 0, math.sin(math.radians(tilt)))) < 0: o.data.flip_normals()
    return o
def words(text, size, at, tilt, u, v, w, mat): o, q = typed(text, size, mat, fine=2); place(o, lay(at, tilt, q[:, 0] + u, q[:, 1] + v, w)); return o
def seat(s, x, w=.245):
    o = [panel("cushion", [(s + .30, .47, w), (s + .335, .555, w), (s + .27, .590, w), (s, .565, w), (s - .17, .560, w), (s - .19, .43, w), (s + .26, .41, w)], "seat_leather", cx=x, border=.72, r=.05, res=.025), panel("backrest", [(s - .10, .56, w), (s - .185, .85, w), (s - .275, 1.13, w * .84), (s - .33, 1.165, w * .74), (s - .365, 1.12, w * .82), (s - .30, .82, w * .96), (s - .235, .53, w)], "seat_leather", cx=x, border=.70, r=.05, res=.025), panel("headrest", [(s - .275, 1.195, .125), (s - .262, 1.300, .135), (s - .290, 1.350, .120), (s - .345, 1.345, .118), (s - .362, 1.200, .118)], "seat_leather", cx=x, border=.6, r=.04, res=.02)]
    for k in (1, -1):
        c = x + k * (w - .035); o += [panel("bolster", [(s + .27, .53, .036), (s + .25, .632, .032), (s, .612, .034), (s - .12, .610, .036), (s - .13, .52, .038)], "seat_leather", cx=c, border=.4, r=.03, res=.018), panel("back_bolster", [(s - .06, .66, .036), (s - .125, .90, .036), (s - .215, 1.06, .028), (s - .27, 1.06, .028), (s - .20, .66, .036)], "seat_leather", cx=c, border=.4, r=.03, res=.018), tube("piping", [(s + .255, c, .634), (s, c, .614), (s - .10, c, .614)], .0028, "piping", 6), tube("piping_back", [(s - .058, c, .66), (s - .123, c, .90), (s - .213, c, 1.063)], .0028, "piping", 6), tube("post", [(s - .315, x + k * .055, 1.13), (s - .313, x + k * .055, 1.22)], .006, "chrome", 8), box("runner", (s, x + k * .19, .335), (.52, .035, .05), "plastic", .006)]
    return o + [box("seat_base", (s + .02, x, .385), (.40, .38, .07), "plastic", .02), box("buckle", (s - .15, x - math.copysign(w + .012, x), .600), (.045, .022, .07), "seat_belt", .005), box("buckle_button", (s - .15, x - math.copysign(w + .012, x), .637), (.030, .016, .010), "buckle", .002)]
for x in (.365, -.365): C += seat(-.12, x)
s = -.98; C += [panel("bench", [(s + .30, .46, .64), (s + .33, .550, .64), (s + .26, .582, .64), (s, .562, .63), (s - .18, .555, .62), (s - .20, .42, .60), (s + .26, .40, .62)], "seat_leather", border=.93, r=.05, res=.03)]
for x, w in ((.42, .215), (0, .185), (-.42, .215)): C += [panel("bench_back", [(s - .10, .55, w), (s - .185, .84, w), (s - .265, 1.10, w * .94), (s - .32, 1.13, w * .90), (s - .36, 1.09, w * .92), (s - .30, .82, w), (s - .235, .53, w)], "seat_leather", cx=x, border=.86, r=.035, res=.025), panel("bench_headrest", [(s - .275, 1.160, .115), (s - .265, 1.262, .125), (s - .295, 1.300, .110), (s - .345, 1.292, .108), (s - .360, 1.165, .110)], "seat_leather", cx=x, border=.6, r=.035, res=.02), box("rear_buckle", (s - .10, x + .17, .575), (.045, .020, .05), "seat_belt", .004)]
C += [box("floor", (-.32, 0, .300), (2.35, 1.56, .035), "carpet", .01), box("rear_step", (-1.24, 0, .42), (.14, 1.30, .24), "carpet", .02), box("boot_floor", (-1.72, 0, .632), (.80, 1.14, .030), "carpet", .008), box("boot_sill", (-2.095, 0, .643), (.060, 1.24, .030), "plastic", .008), box("boot_side", (-1.72, .625, .83), (.78, .10, .42), "plastic", .03, mirror=True), box("parcel_shelf", (-1.66, 0, 1.045), (.60, 1.18, .018), "carpet", .006), box("bulkhead", (.90, 0, .62), (.05, 1.50, .66), "plastic", .02)]
C += [panel("dash_top", [(.985, 1.055, .70), (.66, 1.052, .765), (.505, 1.030, .770), (.482, 1.000, .770), (.505, .975, .770), (.70, .960, .765), (.97, .980, .70)], "trim_dark", border=.97, r=.022, res=.022), box("dash_strip", (.512, 0, .950), (.030, 1.52, .052), "plastic_smooth", .008), box("dash_line", (.497, 0, .919), (.008, 1.52, .005), "silver", .001), box("dash_light", (.498, 0, .912), (.007, 1.52, .005), "ambient", .001), panel("dash_low", [(.95, .93, .74), (.54, .905, .765), (.505, .890, .765), (.520, .760, .765), (.600, .660, .75), (.95, .640, .74)], "trim_dark", border=.97, r=.03, res=.025), box("glovebox", (.523, .43, .800), (.012, .50, .16), "plastic", .02, (0, 8, 0)), box("glovebox_grip", (.514, .43, .825), (.012, .11, .020), "plastic_smooth", .005)]
for x in (.62, .16, -.16, -.62):
    C += [box("vent", (.497, x, .952), (.008, .20 if abs(x) > .3 else .10, .034), "plastic", .003), box("vent_grip", (.489, x, .952), (.008, .034, .008), "silver", .002)] + [box("vent_slat", (.493, x, z), (.006, .19 if abs(x) > .3 else .09, .0025), "plastic_smooth", 0) for z in (.944, .952, .960)]
SCREEN, GAUGE = ((.452, 0, .905), 10), ((.520, -.365, 1.000), 8); C += [box("screen", SCREEN[0], (.016, .192, .290), "screen", .006, (0, -10, 0)), box("driver_screen", GAUGE[0], (.012, .270, .072), "screen", .005, (0, -8, 0))]
# a volcano over green fields, two cards, and a row of buttons, all of them flat shapes
view = [(0, "picture", rounded(.178, .270, .006)), (1, "picture_light", [(.046 + .015 * math.cos(t), .082 + .015 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]), (1, "picture_hill", [(-.089, -.030), (.089, -.030), (.089, .018), (.060, .034), (.034, .030), (-.002, .078), (-.010, .074), (-.018, .079), (-.050, .036), (-.070, .026), (-.089, .034)]), (2, "picture_field", [(-.089, -.110), (.089, -.110), (.089, -.008), (.050, -.002), (.010, -.014), (-.040, -.004), (-.089, -.016)]), (3, "screen", rounded(.178, .034, .006, 0, -.118)), (3, "picture_light", rounded(.080, .050, .006, -.044, -.070)), (3, "picture_light", rounded(.080, .050, .006, .044, -.070)), (4, "picture_field", rounded(.062, .009, .003, -.044, -.084))]
view += [(4, m, rounded(.017, .017, .005, x, -.118)) for x, m in zip((-.066, -.033, 0, .033, .066), ("picture_light", "picture_field", "picture", "picture_light", "picture"))]
C += [slab("picture", [(g, .0084 + k * .0003)], *SCREEN, m) for k, m, g in view] + [words(t, h, *SCREEN, u, v, .0100, m) for t, h, u, v, m in (("10:24", .015, -.062, .114, "picture_light"), ("82%", .020, -.044, -.066, "screen"), ("24°", .026, .044, -.070, "screen"))]
C += [slab("charge", [(rounded(.056, .007, .003, .088, -.014), .0064)], *GAUGE, "picture_field")] + [words(t, h, *GAUGE, u, v, .0064, "picture_light") for t, h, u, v in (("0", .040, 0, .006), ("km/h", .010, 0, -.022), ("P", .024, -.088, 0), ("412 km", .012, .088, .004))]
C += [panel("console", [(.56, .775, .110), (.36, .735, .112), (.06, .655, .112), (-.10, .650, .112), (-.42, .650, .112), (-.45, .33, .112), (.56, .33, .110)], "trim_dark", border=.90, r=.02, res=.022, sharp=(0, 4, 5, 6)), box("console_plate", (.215, 0, .702), (.33, .170, .010), "plastic_smooth", .004, (0, 15, 0)), box("charge_pad", (.270, 0, .7205), (.155, .150, .006), "rubber", .003, (0, 15, 0)), panel("armrest_lid", [(-.09, .735, .098), (-.40, .742, .100), (-.425, .720, .100), (-.42, .655, .100), (-.10, .655, .098), (-.07, .700, .098)], "seat_leather", border=.85, r=.03, res=.02)]
for x in (.046, -.046): C += [revolve("cup_ring", [(.036, .004), (.041, .004), (.041, -.002), (.036, -.050), (.001, -.050)], (.030, x, .674), (.24, 0, .97), "silver", 28), revolve("cup_hole", [(.001, .0055), (.0355, .0055)], (.030, x, .674), (.24, 0, .97), "rubber", 28)]
C += [box("pedal", (.70, -.33, .46), (.012, .075, .055), "steel_dark", .004, (0, 35, 0)), box("pedal_go", (.70, -.47, .44), (.012, .045, .13), "steel_dark", .004, (0, 35, 0)), slab("inner_mirror", [(rounded(.212, .044, .018), -.015), (rounded(.238, .068, .026), -.003), (rounded(.238, .068, .026), .006), (rounded(.234, .064, .024), .008)], (.36, 0, 1.425), -8, "plastic_smooth"), slab("inner_mirror_glass", [(rounded(.226, .056, .021), .0084)], (.36, 0, 1.425), -8, "mirror"), tube("mirror_arm", [(.365, 0, 1.45), (.40, 0, 1.485)], .010, "plastic", 8), box("roof_console", (.185, 0, 1.512), (.16, .20, .030), "lining", .012, (0, -4, 0)), box("sun_visor", (.235, .37, 1.490), (.14, .36, .014), "lining", .006, (0, -14, 0), mirror=True)]
bm = bmesh.new(); gs, gx = np.linspace(.16, -1.62, 41), np.linspace(-.60, .60, 27); q = [[bm.verts.new(P(a, x, float(roof(a, x)) - .040)) for x in gx] for a in gs]
for i in range(40):
    for j in range(26):
        if not (-.60 < (gs[i] + gs[i + 1]) / 2 < .06 and abs(gx[j] + gx[j + 1]) / 2 < .47): bm.faces.new((q[i][j], q[i][j + 1], q[i + 1][j + 1], q[i + 1][j]))
C += [obj_part("headliner", bm, "lining"), tube("shade_bar", [(-.590, x, float(roof(-.590, x)) - .047) for x in np.linspace(-.47, .47, 9)], .009, "lining", 8)]
for a in (-.46, -1.16): z = float(roof(a, .585)) - .044; C.append(tube("grab_handle", [(a + .100, .585, z), (a + .080, .572, z - .036), (a - .080, .572, z - .036), (a - .100, .585, z)], .009, "lining", 8, mirror=True))
for s, z in ((-.16, 1.28), (-1.08, 1.24)): C += [tube("belt", [(s - .03, .742, z), (s - .02, .775, z - .30), (s - .02, .800, .42)], .010, "seat_belt", 8, mirror=True, flatten_z=1), box("belt_guide", (s - .03, .738, z), (.045, .020, .060), "seat_belt", .006, mirror=True)]
# --- Steering wheel: flat at the bottom, its origin on the axis, so that it turns ---
ring = [(.186 * math.sin(t), max(.180 * math.cos(t), -.142)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; W3 = lambda a, u, k=0.: (k, a, u)
sw = [tube("rim_ring", [W3(a, u) for a, u in ring], .0150, "seat_leather", 12, 2, cover_lid=True), panel("hub", [(-.026, .050, .072), (-.030, -.030, .078), (-.020, -.066, .060), (.022, -.060, .062), (.024, .045, .070)], "trim_dark", border=.6, r=.025, res=.012), box("badge", (-.0325, 0, .012), (.003, .052, .007), "silver", .001), tube("spoke", [(0, .070, .012), (-.006, .120, .012), (0, .176, .010)], [.019, .016, .014], "trim_dark", 10, mirror=True), tube("spoke_low", [(0, .035, -.055), (-.004, .080, -.090), (0, .110, -.136)], [.013, .010, .009], "silver", 10, mirror=True), box("buttons", (-.018, .118, .014), (.006, .056, .024), "plastic_smooth", .003, mirror=True)]
sw = merge_parts("steering_wheel", sw); sw.rotation_euler = (math.radians(-22), 0, 0); sw.location = P(.330, -.365, .955); C += [tube("column", [(.60, -.365, .846), (.365, -.365, .941)], .032, "plastic", 14), tube("stalk", [(.405, -.30, .925), (.390, -.20, .940)], .007, "plastic_smooth", 8), tube("stalk2", [(.405, -.43, .925), (.390, -.53, .940)], .007, "plastic_smooth", 8)]
# --- Wheels: five bright blades, dark fins between them ---
def alloy(name):
    o = [wheel(name, R, .235, .2286, n=5, mat="fins", brake_disc=.165, seg=96)]
    for i in range(5):
        a = 2 * math.pi * i / 5; T = Matrix.Rotation(a, 4, "X"); own = [prism([(-.020, .050), (-.030, .120), (-.066, .196), (-.045, .213), (-.012, .216), (-.006, .120), (-.004, .055)], "x", .068, .080), prism([(.020, .050), (.030, .120), (.066, .196), (.045, .213), (.012, .216), (.006, .120), (.004, .055)], "x", .068, .080)]
        for q in own: q.data.materials.clear(); q.data.materials.append(material("silver"))
        fins = []
        for k, r in enumerate(np.linspace(.085, .200, 8)): w = .030 + .55 * (r - .085); fins.append(box("fin_bar", (0, .066, r), (w * 2 * .62, .010, .0065), "fins", 0)); fins[-1].data.transform(Matrix.Rotation(math.pi / 5, 4, "X"))
        for q in own + fins: q.data.transform(T); o.append(q)
        o.append(revolve("nut", [(.001, .010), (.0085, .010), (.0095, 0)], (-math.sin(a + .63) * .056, .062, math.cos(a + .63) * .056), (0, 1, 0), "chrome", 10))
    o.append(revolve("cap", [(.001, .012), (.026, .010), (.031, .0)], (0, .068, 0), (0, 1, 0), "fins", 32)); return merge_parts(name, o)
wheels = []
for n, s in (("front", SF), ("rear", SR)):
    left = put(alloy(f"wheel_left_{n}"), s, TRACK, R); right = left.copy(); right.data = left.data.copy(); right.name = right.data.name = f"wheel_right_{n}"; bpy.context.scene.collection.objects.link(right); right.data.transform(Matrix.Rotation(math.pi, 4, "Z")); right.location.x = -TRACK; wheels += [left, right]
export_asset(f"{OUT}/vehicles/electric_suv", "electric_suv", [merge_parts("bodywork", [b] + O), merge_parts("cabin", C), sw, *moving, *wheels], dict(title="Electric SUV", category="vehicles", style="five-seat electric SUV of an invented make, with doors that open"), color={"paint": "#e9e9e6", "seat_leather": "#232427"}, photo_=((36, 10), (212, 12), (90, 5)))
