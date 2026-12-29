"""Modelling tools. Design coordinates: s = forward, x = left/right, z = up (metres).
In Blender forward = -Y, so in glTF/Godot/Unity the assets face +Z."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

# name: (sRGB colour, metallic, roughness, extras)
MATERIALS = {
    "paint": ("#8d1a1c", .25, .28, dict(coat=1)), "paint2": ("#1c1d20", .3, .35, dict(coat=.6)),
    "plastic": ("#1b1c1e", 0, .62, {}), "plastic_smooth": ("#141518", 0, .32, {}), "grey": ("#55585c", .1, .5, {}),
    "rubber": ("#17171a", 0, .86, {}), "seat": ("#1d1c1d", 0, .7, {}), "chrome": ("#d5d7da", 1, .12, {}),
    "steel": ("#8d9094", 1, .38, {}), "steel_dark": ("#3a3b3e", .9, .45, {}), "engine": ("#77797c", .8, .5, {}),
    "rim": ("#2a2b2e", .7, .35, {}), "gold": ("#a8823e", .9, .32, {}), "brake_disc": ("#b4b6b9", 1, .28, {}),
    "glass_clear": ("#dfe8ee", 0, .03, dict(alpha=.14)), "glass_lamp": ("#e9eef2", 0, .04, dict(alpha=.28)), "glass": ("#10151a", 0, .04, dict(alpha=.62)), "glass_dark": ("#0a0c0f", 0, .05, dict(alpha=.86)),
    "led": ("#ffffff", 0, .3, dict(glow=1.6)), "red": ("#a5100e", 0, .12, dict(glow=.25)), "orange": ("#e07712", 0, .15, dict(glow=.15)),
    "brake_light_on": ("#ff2a1c", 0, .3, dict(glow=1.5)), "pearl_white": ("#e8e6e0", .05, .22, dict(coat=1)), "seat_leather": ("#b9a78c", 0, .55, {}),
    "fabric_colored": ("#0a8f3c", 0, .82, {}), "reflective": ("#c9ccd0", .55, .34, {}),
    "screen": ("#0b1016", 0, .08, dict(coat=1)), "plate": ("#ece9e0", 0, .5, {}), "plate_text": ("#141414", 0, .5, {}), "mirror": ("#dfe4e8", 1, .03, {}),
    "fabric": ("#8b857a", 0, .9, {}), "wood": ("#7c5634", 0, .7, {}),
}
def to_linear(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))
def material(n):
    m = bpy.data.materials.get(n)
    if m: return m
    w, me, ro, t = MATERIALS[n]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; q = (*to_linear(w), 1); m.diffuse_color = q
    b.inputs["Base Color"].default_value = q; b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
    if "coat" in t: b.inputs["Coat Weight"].default_value = t["coat"]; b.inputs["Coat Roughness"].default_value = .05
    if "alpha" in t: b.inputs["Alpha"].default_value = t["alpha"]; m.surface_render_method = "BLENDED"
    if "glow" in t: b.inputs["Emission Color"].default_value = q; b.inputs["Emission Strength"].default_value = t["glow"]
    return m
P = lambda s, x, z: Vector((x, -s, z))

def clear_scene(): bpy.ops.wm.read_factory_settings(use_empty=True)
def obj_part(name, bm, mat, angle_deg=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(material(mat)); smooth_all(o, angle_deg); return o
def smooth_all(o, angle_deg=35):
    me = o.data; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle_deg))

def curve_part(t, cover_lid=True, n=8, sharp=()):
    """Centripetal Catmull-Rom through the points t; indices listed in `sharp` stay sharp."""
    t = [np.array(p, float) for p in t]; N = len(t); out = []
    for i in range(N if cover_lid else N - 1):
        b, c = t[i], t[(i + 1) % N]; a = t[(i - 1) % N] if (cover_lid or i) else 2 * b - c; d = t[(i + 2) % N] if (cover_lid or i + 2 < N) else 2 * c - b
        if i in sharp: a = 2 * b - c
        if (i + 1) % N in sharp: d = 2 * c - b
        k = [0]
        for u, v in ((a, b), (b, c), (c, d)): k.append(k[-1] + max(np.linalg.norm((v - u)[:3]) ** .5, 1e-4))
        for j in range(n):
            x = k[1] + (k[2] - k[1]) * j / n; L = lambda p, q, i0, i1: (p * (k[i1] - x) + q * (x - k[i0])) / (k[i1] - k[i0])
            A1, A2, A3 = L(a, b, 0, 1), L(b, c, 1, 2), L(c, d, 2, 3); B1, B2 = L(A1, A2, 0, 2), L(A2, A3, 1, 3); out.append(L(B1, B2, 1, 2))
    if not cover_lid: out.append(t[-1])
    return np.array(out)
def tighten(g, spacing):
    """Resample a closed line at a fixed spacing."""
    q = np.vstack([g, g[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; n = max(int(d[-1] / spacing), 8); u = np.linspace(0, d[-1], n, endpoint=False)
    return np.stack([np.interp(u, d, q[:, i]) for i in range(q.shape[1])], 1)
def line_distance(p, g):
    a, b = g[:, :2], np.roll(g[:, :2], -1, 0); ab = b - a; out = np.empty(len(p))
    for i in range(0, len(p), 2000):
        q = p[i:i + 2000, None] - a[None]; t = np.clip((q * ab).sum(-1) / np.maximum((ab ** 2).sum(-1), 1e-12), 0, 1); out[i:i + 2000] = np.linalg.norm(q - t[..., None] * ab, axis=-1).min(1)
    return out
def is_inside(p, g):
    x, y = p[:, 0], p[:, 1]; k = np.zeros(len(p), bool); j = len(g) - 1
    for i in range(len(g)):
        a, b = g[i], g[j]; c = (a[1] > y) != (b[1] > y); k ^= c & (x < (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0]); j = i
    return k
def rbf(point, value_of, fine=1e-4):
    T = np.array(point, float); F = lambda r: np.where(r > 0, r * r * np.log(np.maximum(r, 1e-9)), 0); n = len(T); K = F(np.linalg.norm(T[:, None] - T[None], axis=-1)) + np.eye(n) * fine; Q = np.c_[np.ones(n), T]
    s = np.linalg.solve(np.block([[K, Q], [Q.T, np.zeros((3, 3))]]) + np.eye(n + 3) * 1e-10, np.r_[np.array(value_of, float), 0, 0, 0]); return lambda p: F(np.linalg.norm(p[:, None] - T[None], axis=-1)) @ s[:n] + s[n] + p @ s[n + 1:]

def panel(name, line, mat="paint", contents=(), border=.3, r=.04, res=.013, sharp=(), cx=None, mirror=False, relief=None, rough=False):
    """Body panel from a side silhouette: line = [(s, z, half_width)], contents = extra width points in the middle.
    r: edge rounding radius, border: width left at the edge, cx: centre x position (number or function)."""
    g = tighten(np.array(line, float) if rough else curve_part(line, True, 8, sharp), res); W = rbf([p[:2] for p in line] + [p[:2] for p in contents], [p[2] for p in line] + [p[2] for p in contents])
    lo, hi = g[:, :2].min(0), g[:, :2].max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res * .87)); X = X + (np.arange(len(X))[:, None] % 2) * res / 2; q = np.c_[X.ravel(), Y.ravel()]
    q = q[is_inside(q, g)]; q = q[line_distance(q, g) > max(res * .75, min(r * .55, res * 1.5))]
    tg = np.roll(g[:, :2], -1, 0) - np.roll(g[:, :2], 1, 0); nn = np.c_[-tg[:, 1], tg[:, 0]] / np.maximum(np.linalg.norm(tg, axis=1), 1e-9)[:, None]
    if not is_inside(g[:, :2] + nn * 1e-3, g).mean() > .5: nn = -nn
    for f in (.12, .42):
        if r * f < res * 1.4: k = g[:, :2] + nn * r * f; k = k[is_inside(k, g)]; k = k[line_distance(k, g) > r * f * .85]; q = np.vstack([k, q])
    B = len(g); everything = np.vstack([g[:, :2], q]); v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in everything], [(i, (i + 1) % B) for i in range(B)], [], 1, 1e-6); v = np.array([tuple(p) for p in v]); d = line_distance(v, g)
    u = np.clip(d / r, 0, 1); w = np.maximum(W(v), .002) * (border + (1 - border) * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)))
    if relief: w = w + relief(v[:, 0], v[:, 1]) * np.clip(d / r, 0, 1)
    c = np.zeros(len(v)) if cx is None else (cx(v[:, 0], v[:, 1]) if callable(cx) else np.full(len(v), float(cx)))
    bm = bmesh.new()
    for m in ((1, -1) if mirror else (1,)):
        A = [bm.verts.new(P(p[0], m * (a + b), p[1])) for p, a, b in zip(v, c, w)]; Z = [bm.verts.new(P(p[0], m * (a - b), p[1])) for p, a, b in zip(v, c, w)]; hit = {}
        for t in f:
            bm.faces.new([A[i] for i in t]); bm.faces.new([Z[i] for i in reversed(t)])
            for i in range(len(t)): e = (t[i], t[(i + 1) % len(t)]); hit[tuple(sorted(e))] = None if tuple(sorted(e)) in hit else e
        for e in hit.values():
            if e: bm.faces.new((A[e[1]], A[e[0]], Z[e[0]], Z[e[1]]))
    return obj_part(name, bm, mat)

def tube(name, track, r, mat="steel", seg=12, n=6, fine=True, cover_lid=False, mirror=False, flatten_z=1.0):
    """Pipe along a track [(s, x, z)]; r is a number or a list along the track points."""
    rr = np.full(len(track), float(r)) if np.isscalar(r) else np.array(r, float); q = np.c_[np.array(track, float), rr]; q = curve_part(q, cover_lid, n) if fine and len(q) > 2 else q; bm = bmesh.new()
    for m in ((1, -1) if mirror else (1,)):
        p = [P(a[0], a[1] * m, a[2]) for a in q]; N = len(p); up = None; R = []
        for i in range(N):
            d = (p[(i + 1) % N if cover_lid else min(i + 1, N - 1)] - p[i - 1 if (cover_lid or i) else 0]).normalized()
            if up is None: up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
            a = d.cross(up).normalized(); up = a.cross(d).normalized(); R.append([bm.verts.new(p[i] + (a * math.cos(t) + up * math.sin(t) * flatten_z) * q[i, 3]) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
        for i in range(N if cover_lid else N - 1):
            for j in range(seg): bm.faces.new((R[i][j], R[i][(j + 1) % seg], R[(i + 1) % N][(j + 1) % seg], R[(i + 1) % N][j]))
        if not cover_lid: bm.faces.new(R[0]); bm.faces.new(R[-1])
    return obj_part(name, bm, mat, 50)
def revolve(name, line, center_pt, axis_dir=(0, 1, 0), mat="steel", seg=48, angle_deg=35, cover_lid=False, mirror=False):
    """Solid of revolution: line = [(radius, shift along the axis)], centre and axis in (s, x, z)."""
    bm = bmesh.new()
    for m in ((1, -1) if mirror else (1,)):
        a = P(axis_dir[0], axis_dir[1] * m, axis_dir[2]).normalized(); u = a.orthogonal().normalized(); w = a.cross(u); c = P(center_pt[0], center_pt[1] * m, center_pt[2]); R = []
        for r, t in line: R.append([bm.verts.new(c + a * t)] if r < 1e-6 else [bm.verts.new(c + a * t + (u * math.cos(k) + w * math.sin(k)) * r) for k in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
        for i in range(len(R) if cover_lid else len(R) - 1):
            A, B = R[i], R[(i + 1) % len(R)]
            for j in range(seg):
                k = (j + 1) % seg; q = [A[j % len(A)], A[k % len(A)], B[k % len(B)], B[j % len(B)]]; q = list(dict.fromkeys(q))
                if len(q) > 2: bm.faces.new(q)
        if not cover_lid:
            for e in (R[0], R[-1]):
                if len(e) > 1: bm.faces.new(e)
    return obj_part(name, bm, mat, angle_deg)
def box(name, center_pt, dims, mat="plastic", bevel=.004, rotation_deg=(0, 0, 0), mirror=False, seg=2):
    """Centre and size in (s, x, z); rotation_deg = degrees around the axes (s, x, z)."""
    bm = bmesh.new()
    for m in ((1, -1) if mirror else (1,)):
        q = bmesh.ops.create_cube(bm, size=1)["verts"]; bmesh.ops.scale(bm, verts=q, vec=(dims[1], dims[0], dims[2])); e = list({e for v in q for e in v.link_edges})
        if bevel: q = list({v for f in bmesh.ops.bevel(bm, geom=e, offset=min(bevel, min(dims) * .48), segments=seg, affect="EDGES")["faces"] for v in f.verts} | {v for v in q if v.is_valid})
        M = Matrix.Rotation(math.radians(rotation_deg[0]) * m, 4, "Y") @ Matrix.Rotation(math.radians(-rotation_deg[1]), 4, "X") @ Matrix.Rotation(math.radians(rotation_deg[2]) * m, 4, "Z"); bmesh.ops.transform(bm, matrix=Matrix.Translation(P(center_pt[0], center_pt[1] * m, center_pt[2])) @ M, verts=q)
    return obj_part(name, bm, mat, 40)
def sheet(name, row, mat="glass", thickness=.003, mirror=False):
    """Surface from a grid of points (s, x, z), given thickness."""
    bm = bmesh.new()
    for m in ((1, -1) if mirror else (1,)):
        V = [[bm.verts.new(P(a[0], a[1] * m, a[2])) for a in b] for b in row]
        for i in range(len(V) - 1):
            for j in range(len(V[0]) - 1): bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    o = obj_part(name, bm, mat); t = o.modifiers.new("t", "SOLIDIFY"); t.thickness = thickness; t.offset = 0; apply_all(o); smooth_all(o, 40); return o

# ---------- Cutting ----------
def apply_all(o):
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old); return o
def prism(line, axis_dir, lo, hi):
    """Rod from a 2D line. axis x: (s, z); s: (x, z); z: (s, x)."""
    f = {"x": lambda a, b, t: P(a, t, b), "s": lambda a, b, t: P(t, a, b), "z": lambda a, b, t: P(a, b, t)}[axis_dir]; bm = bmesh.new(); A = [bm.verts.new(f(p[0], p[1], lo)) for p in line]; B = [bm.verts.new(f(p[0], p[1], hi)) for p in line]; n = len(A)
    bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    return obj_part("prism", bm, "plastic")
def origin(o):
    """Keep the smooth surface before cutting; used to restore the shading normals afterwards."""
    if "origin" not in o: s = o.copy(); s.data = o.data.copy(); s.name = o.name + "_origin"; o["origin"] = s.name; s.use_fake_user = True
    return o["origin"]
SOLVER_ORDER = ["EXACT", "MANIFOLD"]
def boolean(o, tools, op):
    """EXACT sometimes empties hollow shells, or throws a whole piece away, like a door between its seams; MANIFOLD is the fallback. A cut leaves everything alone that lies outside the box around its tool."""
    old = o.data.copy(); box_ = np.array([tools.matrix_world @ Vector(c) for c in tools.bound_box]); lo, hi = box_.min(0) - 1e-5, box_.max(0) + 1e-5; best = None
    def outside(): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); W = np.array(o.matrix_world); q = q.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; return int(((q < lo) | (q > hi)).any(1).sum())
    all_ = outside() if op == "DIFFERENCE" else 0
    for solver in SOLVER_ORDER:
        m = o.modifiers.new("b", "BOOLEAN"); m.object = tools; m.operation = op; m.solver = solver; apply_all(o)
        if len(o.data.polygons):
            lost = all_ - outside() if op == "DIFFERENCE" else 0
            if lost <= all_ * .015 + 24: return o  # MANIFOLD leaves out a few points that lie on a straight line
            print(f"boolean: {solver} loses {lost} of {all_} points of {o.name} that the cut does not touch")
            if best is None or lost < best[0]: best = lost, o.data.copy()
        if solver != SOLVER_ORDER[-1]: o.data = old.copy()
    if best: o.data = best[1]
    return o
def punch(o, *tools):
    origin(o)
    for a in tools: boolean(o, a, "DIFFERENCE"); bpy.data.objects.remove(a)
    return o
def enlarge(g, d):
    g = np.array(g, float); t = np.roll(g, -1, 0) - np.roll(g, 1, 0); n = np.c_[t[:, 1], -t[:, 0]] / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; k = g + n * d; return k if is_inside(g + n * 1e-4, g).mean() < .5 else g - n * d
def extract(o, name, line, axis_dir, lo, hi, mat, gap=.0015, mirror=False, sharp=(), n=6, push=0.0, rough=False):
    """Split the part of the bodywork inside the line into its own object with another material and a thin gap."""
    nm = origin(o); result = []
    for m in ((1, -1) if mirror else (1,)):
        g = np.array(line, float)[:, :2] if rough else curve_part([p[:2] for p in line], True, n, sharp); a, b = lo, hi
        if m < 0:
            if axis_dir == "x": a, b = -hi, -lo
            elif axis_dir == "s": g = g * (-1, 1)
            else: g = g * (1, -1)
        k = o.copy(); k.data = o.data.copy(); k.name = name; bpy.context.scene.collection.objects.link(k); tools = prism(g, axis_dir, a, b); boolean(k, tools, "INTERSECT"); bpy.data.objects.remove(tools); k["origin"] = nm
        tools = prism(enlarge(g, gap), axis_dir, a, b); boolean(o, tools, "DIFFERENCE"); bpy.data.objects.remove(tools); k.data.materials.clear(); k.data.materials.append(material(mat)); k.data.polygons.foreach_set("material_index", [0] * len(k.data.polygons))
        if push: k["push"] = push
        result.append(k)
    return result[0] if len(result) == 1 else merge_parts(name, result)
def groove(o, track, axis_dir, width=.003, inside=.004, lo=None, hi=None, mirror=False, fine=True):
    """Bodywork seam: a thin groove along a 2D track."""
    origin(o); g = curve_part([(*p, 0) for p in track], False, 8)[:, :2] if fine and len(track) > 2 else np.array(track, float); t = np.gradient(g, axis=0); n = np.c_[-t[:, 1], t[:, 0]] / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; k = np.vstack([g + n * width / 2, (g - n * width / 2)[::-1]])
    for m in ((1, -1) if mirror else (1,)): punch(o, prism(k, axis_dir, *((lo, hi) if m > 0 else (-hi, -lo))))
    return o
def restore(o):
    """Smooth normals after cutting: taken from the original surface where the face really belongs to it."""
    if "origin" not in o: return
    s = bpy.data.objects.get(o["origin"]); me = o.data
    if not s: return
    sm = s.data; V = [v.co.copy() for v in sm.vertices]; T = [tuple(p.vertices) for p in sm.polygons]; bv = BVHTree.FromPolygons(V, T); cn = [c.vector.copy() for c in sm.corner_normals]; ls = [p.loop_start for p in sm.polygons]; out = [None] * len(me.loops)
    from mathutils.interpolate import poly_3d_calc
    deep = o.get("thickness", 0)  # the inner side of a hollow body is smooth too: it mirrors behind every pane
    for p in me.polygons:
        _, nr, i, d = bv.find_nearest(p.center); smooth_fn = i is not None and min(d, abs(d - deep)) < .0025 and abs(nr.dot(p.normal)) > .9; sign_of = 1 if smooth_fn and nr.dot(p.normal) > 0 else -1
        for l in p.loop_indices:
            n = p.normal
            if smooth_fn:
                co = me.vertices[me.loops[l].vertex_index].co; q, turn, j, far = bv.find_nearest(co)
                if turn.dot(nr) < .95: q, _, j, _ = max(bv.find_nearest_range(co, far + 1e-4), key=lambda x: x[1].dot(nr), default=(q, turn, j, far))  # on the rim of an earlier cut the side of the cut is just as near, and its normal would tear the reflections
                w = poly_3d_calc([V[k] for k in T[j]], q); m = Vector((0, 0, 0))
                for k, a in enumerate(w): m += cn[ls[j] + k] * a
                if m.length > .1 and m.normalized().dot(p.normal * sign_of) > .7: n = m.normalized() * sign_of
            out[l] = n
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(out); del o["origin"]; o.pop("thickness", None)
def merge_parts(name, obs):
    obs = [o for o in obs if o]
    for o in obs: restore(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
def extract_many(o, name, items_list, axis_dir, lo, hi, mat, gap=0.0):
    """Like extract, for many straight lines at once (vents, rows of slats)."""
    nm = origin(o); k = o.copy(); k.data = o.data.copy(); k.name = name; bpy.context.scene.collection.objects.link(k)
    a = merge_parts("p", [prism(g, axis_dir, lo, hi) for g in items_list]); b = merge_parts("p", [prism(enlarge(g, gap) if gap else g, axis_dir, lo, hi) for g in items_list]); boolean(k, a, "INTERSECT"); boolean(o, b, "DIFFERENCE"); bpy.data.objects.remove(a); bpy.data.objects.remove(b); k["origin"] = nm; k.data.materials.clear(); k.data.materials.append(material(mat)); k.data.polygons.foreach_set("material_index", [0] * len(k.data.polygons)); return k
