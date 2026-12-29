"""Things drawn in millimetres: places on the sides of a thing, flat outlines, bodies that shrink on their way up, turned parts, printed letters, seams, and how a model with moving parts is written.
Design coordinates as in solid.py: s = to the front, x = to the right as seen from the front, z = up, in metres; mm() makes metres of millimetres. Small parts are drawn flat: s = to the right, z = up, x = out of the surface, and
one of the frames FRONT, BACK, RIGHT, LEFT, TOP, BOTTOM puts them on their side."""
import json, math, os, sys
from exporter import *
import labels
from solid import *
from mathutils import Matrix
import solid
mm = lambda *a: np.asarray(a[0] if len(a) == 1 else a, float) * .001
FRONT, BACK = ((0, 1, 0), (1, 0, 0), (0, 0, 1)), ((0, -1, 0), (-1, 0, 0), (0, 0, 1)); RIGHT, LEFT = ((-1, 0, 0), (0, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, -1, 0), (0, 0, 1)); TOP, BOTTOM = ((0, 1, 0), (0, 0, 1), (-1, 0, 0)), ((0, 1, 0), (0, 0, -1), (1, 0, 0))
def on(p, side, s, x, z): return p.to(mm(s, x, z), *side)
def rect(w, h, r, c=(0, 0), n=8): w, h, r = w / 2, h / 2, r if r > pick(0, 0, .6, 1.6) else 0; return rounded2(mm([(c[0] - w, c[1] - h), (c[0] + w, c[1] - h), (c[0] + w, c[1] + h), (c[0] - w, c[1] + h)]), r * .001, n)
def pill(w, h, c=(0, 0), n=10): return rect(w, h, min(w, h) / 2 * .999, c, n)
def box_(w, h, r, c=(0, 0)): w, h = w / 2, h / 2; return poly(mm([(c[0] - w, c[1] - h), (c[0] + w, c[1] - h), (c[0] + w, c[1] + h), (c[0] - w, c[1] + h)]), r * .001)  # rect and pill once more, as fields for solid()
def slot(w, h, c=(0, 0)): d = abs(w - h) / 2; e = (d, 0) if w > h else (0, d); return bar(mm([(c[0] - e[0], c[1] - e[1]), (c[0] + e[0], c[1] + e[1])]), min(w, h) * .0005)
def smaller(G, d):
    """Moves an outline inwards. Sides that have no length left disappear, and the sides next to them meet in a point, so a round corner that is smaller than d becomes a sharp one."""
    q = start = shrink(G, d); n = len(G); e = unit(np.roll(G, -1, 0) - G); there = np.ones(n, bool)
    while True:
        new = there & (dot(np.roll(q, -1, 0) - q, e) < -1e-9)
        if not new.any() or (there & ~new).sum() < 3: return q
        there &= ~new; q = start.copy()
        for i in np.flatnonzero(~there & np.roll(there, 1)):
            j = i
            while not there[j % n]: j += 1
            a, u, b, w = start[i - 1], e[i - 1], start[j % n], e[j % n]; turn = u[0] * w[1] - u[1] * w[0]; q[np.arange(i, j + 1) % n] = a + u * (((b - a)[0] * w[1] - (b - a)[1] * w[0]) / turn) if abs(turn) > 1e-6 else (a + b) / 2
def divided(G, step, like=None):
    """Extra points on the long sides of an outline; like = another outline whose sides tell how many, so that both fit together."""
    n = [max(1, math.ceil(k / step)) for k in np.linalg.norm(np.diff(G if like is None else like, axis=0, append=(G if like is None else like)[:1]), axis=1)]; return np.concatenate([a + (b - a) * np.arange(k)[:, None] / k for a, b, k in zip(G, np.roll(G, -1, 0), n)])
def loft(G, line, mat, top=True, low=False, smooth=38, back=None):
    """An outline that shrinks on its way outwards: line = [(how much smaller, height), ...] in millimetres, from the bottom to the top."""
    G = simpler(np.asarray(G, float), solid.LOOSE[LEVEL[0]]); G = G if area(G) > 0 else G[::-1]; line = [*line]
    if LEVEL[0] == 0:  # The hero step bends a surface after its shading, and at the rim of a flat end the shading leans. A narrow ring at the same height and short sides keep the end flat, or it would swallow what is printed on it.
        ring = lambda a, b: [(a[0] + min(.6, (np.ptp(G, 0).min() * 1000 - 2 * a[0]) * .1), a[1])] if a[0] > b[0] and abs(a[1] - b[1]) < (a[0] - b[0]) * math.tan(math.radians(smooth)) else []
        line = [*(ring(*line[:2]) if low else []), *line, *(ring(line[-1], line[-2]) if top else [])]
    rows = [smaller(G, d * .001) if d else G for d, _ in line]; rows = [np.insert(divided(q, .012, G) if LEVEL[0] == 0 else q, 1, x * .001, axis=1) for q, (_, x) in zip(rows, line)][::-1]; out = []
    for a, b in zip(rows, rows[1:]): c, d = np.roll(a, -1, 0), np.roll(b, -1, 0); out += [np.stack([a, c, b], 1), np.stack([c, d, b], 1)]
    for r, yes, turn_ in ((rows[0], top, True), (rows[-1], low, False)):
        if yes: r = r[np.linalg.norm(r - np.roll(r, 1, 0), axis=1) > 1e-9]; A, T = filled([r[:, [0, 2]]]); q = np.insert(A, 1, r[0, 1], axis=1)[T]; out.append(q[:, ::-1] if turn_ else q)
    q = np.concatenate(out); return Piece(q[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-13], mat, smooth=smooth)
def lathe(line, mat, n=64, edge=.12, **k): return turned(mm(line), mat, n, edge * .001, **k)
def blunt(g, least=14):
    """The outline without the thin thorns that a bolder letter gets where a curve meets a straight line."""
    while len(g) > 3:
        a, b = np.roll(g, 1, 0) - g, np.roll(g, -1, 0) - g; c = (a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-15); i = int(np.argmax(c))
        if c[i] < math.cos(math.radians(least)): return g
        g = np.delete(g, i, 0)
    return g
def letters(words, high, mat="print_white", track=1.12, bold=.004, thick=.16, around=None):
    """Printed letters, centred; around = radius of the circle on which they stand."""
    k = bpy.data.curves.new("t", "FONT"); k.body = words; k.align_x = "CENTER"; k.align_y = "CENTER"; k.space_character = track; k.resolution_u = pick(5, 2, 1, 1); k.offset = bold; k.font = bpy.data.fonts.load(os.path.join(labels.FONTS, "Inter.woff2"), check_existing=True)
    o = bpy.data.objects.new("t", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.array([v.co[:2] for v in me.vertices]) * high * .001 / .73; E = set(); loops = []
    for f in me.polygons: q = list(f.vertices); E |= set(zip(q, q[1:] + q[:1]))
    nxt = {a: b for a, b in E if (b, a) not in E}; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(k)
    while nxt:
        a = min(nxt); g = [a]
        while a in nxt: a = nxt.pop(a); g.append(a)
        loops.append(blunt(V[g[:-1]]))
    inside = lambda p, g: bool(poly(g)(p[0], p[1]) < 0); big = [g for g in loops if area(g) > 0]; out = []
    for g in big:
        p = plate([g] + [h for h in loops if area(h) < 0 and inside(h[0], g)], 0, thick * .001, mat, 0, 30); p.P = p.P[p.N[:, 0, 1] > -.5]  # nobody sees the side they stick to
        q = Piece(p.P, mat, smooth=30)
        if around: t = g[:, 0].mean() / (around * .001); c, s = math.cos(t), math.sin(t); m = g[:, 0].mean(); q = q.move(-m, 0, around * .001).to((0, 0, 0), (c, 0, -s), (0, 1, 0), (s, 0, c))
        out.append(q)
    return bag(*out)
def stitched(line, out, mat, pitch=2.7, long=1.95, thick=.30, closed=False):
    """A seam: short threads along a line (s, x, z) in metres that lies on a cloth; out = the way the cloth looks there. Every thread is a small cushion that goes into the cloth at both ends."""
    if LEVEL[0] > 1: return bag()
    q, o = np.asarray(line, float), unit(np.asarray(out, float)); q, o = (np.vstack([q, q[:1]]), np.vstack([o, o[:1]])) if closed else (q, o); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(1, int(at[-1] / (pitch * .001))); m = (np.arange(n) + .5) * at[-1] / n
    a, f = np.linspace(-1, 1, pick(7, 4)), np.linspace(0, np.pi, pick(6, 4)); w = m[:, None] + a[None] * long * .0005; near = lambda X, k: np.stack([np.interp(k, at, X[:, i]) for i in range(3)], -1); T = unit(near(q, m + 1e-4) - near(q, m - 1e-4)); N = unit(near(o, m)); B = np.cross(N, T); r = thick * .001 * np.sqrt(1 - np.abs(a) ** 2.6 * .97); c = near(q, w)
    g = c[:, :, None] + B[:, None, None] * (np.cos(f)[None, None] * r[None, :, None])[..., None] + N[:, None, None] * (np.sin(f)[None, None] * r[None, :, None] * .8 - .00004)[..., None]; P = np.concatenate([quads(x)[0] for x in g]); k = P[len(P) // n // 2]; return Piece(P if np.cross(k[1] - k[0], k[2] - k[0]) @ N[0] > 0 else P[:, ::-1], mat, smooth=70)
def near_line(c, q, at):
    """How far along a line the point next to each place is."""
    return at[np.concatenate([((x[:, None] - q[None]) ** 2).sum(-1).argmin(1) for x in np.array_split(c, len(c) // 4000 + 1)])]
def solid_(f, h, mat, count, **k): return solid.solid(f, h, mat, count, smooth=34, exact=True, crisp=True, **k)
def on_flat(p, s, x, z): return p.move(*mm(s, x, z))
# ---------------------------------------------------------------- how a model is written
def seen(points, way, fill, res):
    """Where the camera looks and how far away it stands, so that the points fill this share of the picture."""
    a, e = math.radians(way[0]), math.radians(way[1]); back = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); right = np.array((math.cos(a), math.sin(a), 0)); up = np.cross(back, right); h = 18 / 70 * fill; v = h * res[1] / res[0]; look = (points.min(0) + points.max(0)) / 2
    for _ in range(6): q = points - look; b, x, y = q @ back, q @ right, q @ up; far = max((b + np.abs(x) / h).max(), (b + np.abs(y) / v).max()); px, py = x / (far - b), y / (far - b); look = look + right * (px.min() + px.max()) / 2 * far + up * (py.min() + py.max()) / 2 * far
    return look, far
def places(obs): return np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs])
def pose(parts):
    """Turns and moves parts for one picture: {part: (degrees, axis (s, x, z), how far it moves (s, x, z) in millimetres)}; the name of the model stands for all of it. Gives back a function that undoes it."""
    old = {n: bpy.data.objects[n].matrix_basis.copy() for n in parts}
    for n, (angle, (s, x, z), move) in parts.items(): o = bpy.data.objects[n]; o.matrix_basis = Matrix.Translation(Vector((move[1], -move[0], move[2])) * .001) @ o.matrix_basis @ Matrix.Rotation(math.radians(angle), 4, Vector((x, -s, z)))
    def back():
        for n, m in old.items(): bpy.data.objects[n].matrix_basis = m
    bpy.context.view_layer.update(); return back
def write(folder, name, level, build, before=lambda: None):
    """build() = rows (part, the part it hangs on or None, piece, the point around which it turns in millimetres), parents first.
    A fifth value turns the part that many degrees around the upright axis; its piece is then drawn around its own point, and rows with the same piece share one mesh."""
    LEVEL[0] = level; clear_scene(); before(); made, rows, same = {}, build(), {}
    for part, _, p, at, *way in rows:
        o = same[id(p)].copy() if id(p) in same else to_object(part, p, at=(0, 0, 0) if way else mm(at)); o.name = part; made[part] = o
        if id(p) in same: bpy.context.scene.collection.objects.link(o)
        if way: same[id(p)] = o; o.location = mm(at[1], -at[0], at[2]); o.rotation_euler = (0, 0, math.radians(way[0]))
    top = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(top); bpy.context.view_layer.update()
    for part, parent, *_ in rows: o = made[part]; w = o.matrix_world.copy(); o.parent = made[parent] if parent else top; o.matrix_parent_inverse.identity(); o.location = w.translation - (made[parent].matrix_world.translation if parent else Vector()); bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in (top, *made.values())]
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{f'_lod{level - 1}' if level > 1 else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False); return list(made.values())
def release(name, title, style, build, views, before=lambda: None, brand=None, category="products"):
    """The model with its two lighter copies, info.json, and the preview pictures. views = (degrees around, degrees up), and for a picture with moved parts what pose() takes. NOPHOTO leaves the pictures out."""
    folder = f"{sys.argv[sys.argv.index('--') + 1]}/{category}/{name}"; os.makedirs(folder, exist_ok=True); first = LEVEL[0]; lighter = {} if FAST else {f"triangles_lod{k - 1}": sum(map(triangles, write(folder, name, k, build, before))) for k in (2, 3)}; obs = write(folder, name, first, build, before)
    q = places(obs); lo, hi = q.min(0), q.max(0); d = hi - lo; info = dict(name=name, title=title, category=category, style=style, **(dict(brand=brand) if brand else {}), size_m=dict(length=round(float(d[1]), 4), width=round(float(d[0]), 4), height=round(float(d[2]), 4)), triangles=sum(map(triangles, obs)), parts=[o.name for o in obs], material=sorted({m.name for o in obs for m in o.data.materials if m}), **lighter)
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], info["size_m"], lo.round(5), {o.name: triangles(o) for o in obs}, lighter)
    if os.environ.get("NOPHOTO"): return
    cam = studio(float(np.linalg.norm(d)) * .88)
    for i, (*way, moved) in enumerate([(*v[:2], v[2] if len(v) > 2 else {}) for v in (views[:1] if FAST else views)]): back = pose(moved); look, far = seen(places(obs), way, .86, (1200, 800)); photo(cam, f"{folder}/preview{f'_{i}' if i else ''}.png", way, look, far); back()
