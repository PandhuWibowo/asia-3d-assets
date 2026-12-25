# Helmet, apron, and towel. Run from character.py (uses P, me, rig, objects_made, make, and others).
from mathutils.kdtree import KDTree
kd = KDTree(len(P)); [kd.insert(Vector(p), i) for i, p in enumerate(P)]; kd.balance()
from mathutils.bvhtree import BVHTree
tree_ = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(p.vertices) for p in me.polygons])
def front_fascia(x, z):
    """Front surface y of the body at (x, z), from ray casting; nan where empty."""
    p = tree_.ray_cast(Vector((float(x), -1, float(z))), Vector((0, 1, 0)))[0]; return p.y if p else np.nan
def tie(x, k=10, extra=None):
    """Bone weights taken from the nearest body point so the item moves along."""
    for v in x.data.vertices:
        w = {}
        for _, i, d in kd.find_n(v.co, k):
            for g in me.vertices[i].groups: w[o.vertex_groups[g.group].name] = w.get(o.vertex_groups[g.group].name, 0) + g.weight / (d + .01)
        if extra: w = extra(v.co, w)
        t = sorted(w.items(), key=lambda a: -a[1])[:4]; s_ = sum(b for _, b in t)
        for n_, b in t: (x.vertex_groups.get(n_) or x.vertex_groups.new(name=n_)).add([v.index], b / s_, "REPLACE")
def attach_objects(nm, point, front_side_, w, thickness=0, extra=None, k=10):
    m = bpy.data.meshes.new(nm); m.from_pydata([tuple(map(float, p)) for p in point], [], front_side_); x = bpy.data.objects.new(nm, m); bpy.context.scene.collection.objects.link(x); m.materials.append(plain_color(nm, w)); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free(); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); u = m.uv_layers.new(name="UVMap")
    for l in m.loops: c = m.vertices[l.vertex_index].co; u.data[l.index].uv = (c.x, c.z)
    tie(x, k, extra)
    if thickness:
        t = x.modifiers.new("t", "SOLIDIFY"); t.thickness = thickness; t.offset = 0; bpy.context.view_layer.objects.active = x; bpy.ops.object.modifier_apply(modifier="t")
    a = x.modifiers.new("Armature", "ARMATURE"); a.object = rig; x.parent = rig; objects_made.append(x); return x
body_v = P[np.isin(main_part, (1, 2, 4))]; H = C["height"]
def ribbon(ti, width_, direction=None):
    """Flat ribbon along points; direction = direction of its width."""
    v, f = [], []
    for i, p in enumerate(ti): d = np.array(direction(i) if callable(direction) else direction, float); d /= np.linalg.norm(d); v += [np.array(p) - d * width_ / 2, np.array(p) + d * width_ / 2]
    return v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ti) - 1)]
if "helmet" in C:
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/gear/ojol_helmet/ojol_helmet.glb"); fresh = [x for x in bpy.data.objects if x not in old]; mesh_ = [x for x in fresh if x.type == "MESH"]; bpy.context.view_layer.update()
    front_z = rig.data.bones["Bip01 LEye"].head_local.z; scale_by = .94; M_ = Matrix.Translation((0, cy + .004, front_z - .118 * scale_by)) @ Matrix.Scale(scale_by, 4)
    for x in mesh_:
        q = x.data.copy(); q.transform(M_ @ x.matrix_world); y = bpy.data.objects.new(x.name.split(".")[0] + "_worn", q); bpy.context.scene.collection.objects.link(y); g = y.vertex_groups.new(name="head"); g.add(range(len(q.vertices)), 1, "REPLACE"); a = y.modifiers.new("Armature", "ARMATURE"); a.object = rig; y.parent = rig; objects_made.append(y)
    for x in fresh: bpy.data.objects.remove(x)
    # Hair that pokes through the helmet is pressed against the head.
    center_pt = np.array((0, cy + .004, front_z + .02)); v = np.array([tuple(x.co) for x in me.vertices]); d = (v - center_pt) / np.array((.098, .108, .118)); r = np.linalg.norm(d, axis=1); k = (main_part == 5) & (r > 1) & (v[:, 2] > front_z + .035); shift = (d / np.maximum(r, 1e-6)[:, None]) * np.array((.098, .108, .118)) + center_pt - v; shift[~k] = 0
    for sk_ in o.data.shape_keys.key_blocks: q = ko(sk_) + shift; sk_.data.foreach_set("co", q.astype(np.float32).ravel())
    me.vertices.foreach_set("co", ko(o.data.shape_keys.key_blocks[0]).ravel())
if "apron" in C:
    row, col = 34, 19; zt, zb = .765 * H, .375 * H; Y = np.zeros((row, col)); XX = np.zeros((row, col)); ZZ = np.zeros((row, col))
    for i in range(row):
        z = zt + (zb - zt) * i / (row - 1); pg = .615 * H; w = .092 + .070 * np.clip((zt - z) / (zt - pg), 0, 1) ** 1.6 if z > pg else .162
        for j in range(col):
            x = (-1 + 2 * j / (col - 1)) * w; XX[i, j], ZZ[i, j] = x, z; Y[i, j] = front_fascia(x, z)
    for i in range(row):  # gap between the thighs and at the edges: fill it, then make it convex
        k = ~np.isnan(Y[i]); Y[i] = np.interp(XX[i], XX[i][k], Y[i][k]); m_ = Y[i].min(); Y[i] = np.minimum(Y[i], m_ + .9 * (np.abs(XX[i]) ** 2) / .162)
    for i in range(1, row): Y[i] = np.minimum(Y[i], Y[i - 1] + .004) if ZZ[i, 0] < .60 * H else Y[i]
    for _ in range(3): Y[1:-1] = (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4; Y[:, 1:-1] = (Y[:, :-2] + 2 * Y[:, 1:-1] + Y[:, 2:]) / 4
    Y -= .026 + .035 * np.clip((.56 * H - ZZ) / (.2 * H), 0, 1); Y += .006 * np.sin(XX * 62) * np.clip((.55 * H - ZZ) / .3, 0, 1); T_ = np.stack([XX, Y, ZZ], -1).reshape(-1, 3); F_ = [(i * col + j, i * col + j + 1, (i + 1) * col + j + 1, (i + 1) * col + j) for i in range(row - 1) for j in range(col - 1)]
    def skirt(c, w):
        t = float(np.clip((.60 * H - c.z) / (.10 * H), 0, 1)); s_ = float(np.clip(c.x / .24 + .5, 0, 1)); r_ = {k: v * (1 - t) for k, v in w.items()}; n_ = sum(w.values()); r_["pelvis"] = r_.get("pelvis", 0) + n_ * t * .45; r_["thigh_l"] = r_.get("thigh_l", 0) + n_ * t * .55 * s_; r_["thigh_r"] = r_.get("thigh_r", 0) + n_ * t * .55 * (1 - s_); return r_
    cel = attach_objects("apron", T_, F_, C["apron"], .003, skirt, 14); dark_red = "#4a1216"
    ks = [(i, j) for i in range(18, 25) for j in range(5, 14)]; idx = {q: n_ for n_, q in enumerate(ks)}; G3 = T_.reshape(row, col, 3); attach_objects("pocket", [G3[a, b] - (0, .005, 0) for a, b in ks], [(idx[a, b], idx[a, b + 1], idx[a + 1, b + 1], idx[a + 1, b]) for a, b in ks if (a + 1, b + 1) in idx], dark_red, .002, skirt, 14)
    # Waist strap around the body and the neck strap.
    zp = .617 * H; ti = []; pt = (front_fascia(0, zp) + tree_.ray_cast(Vector((0, 1, zp)), Vector((0, -1, 0)))[0].y) / 2
    for a in np.linspace(0, 2 * np.pi, 48, endpoint=False):
        d = np.array((np.sin(a), -np.cos(a))); p = tree_.ray_cast(Vector((*(d * .30), zp)) + Vector((0, pt, 0)), Vector((*-d, 0)))[0]; ti.append((p.x + d[0] * .009, p.y + d[1] * .009, zp))
    c_ = np.mean(ti, 0); ti = [np.array(t) for t in ti]; ti += [ti[0]]; v, f = ribbon(ti, .022, (0, 0, 1)); attach_objects("waist_strap", v, f, dark_red, .002)
    lz = rig.data.bones["neck_01"].head_local; v, f = [], []
    for s_ in (1, -1):
        A3 = G3[0, col - 1 if s_ > 0 else 0] - (0, .002, 0); ti = []
        for q in np.linspace(0, 1, 14):
            x = A3[0] + (s_ * .062 - A3[0]) * q; z = A3[2] + (lz.z + .035 - A3[2]) * q; y = front_fascia(x, z) - .009; y = ti[-1][1] if np.isnan(y) else y; ti.append(np.array((x, min(y, ti[-1][1] + .02) if ti else A3[1], z)))
        for q in range(2, 13): ti[q][1] = (ti[q - 1][1] + ti[q][1] + ti[q + 1][1]) / 3
        ti.append(np.array((s_ * .055, lz.y + .035, lz.z + .055))); ti.append(np.array((s_ * .02, lz.y + .065, lz.z + .05))); a, b = ribbon(ti, .018, (1, 0, 0)); f += [tuple(i + len(v) for i in t) for t in b]; v += a
    attach_objects("neck_strap", v, f, dark_red, .002)
if "towel" in C:
    # Small towel around the neck, its ends hanging on the chest.
    lz = rig.data.bones["neck_01"].head_local; ti = []
    for a in np.linspace(-150, 150, 25): t = np.radians(a); ti.append((np.sin(t) * .098, lz.y + .012 + np.cos(t) * .098, lz.z + .030 + .022 * np.cos(t)))
    def front_(x, z): return front_fascia(x, z) - .018
    left = [(-.075 - .010 * i / 7, front_(-.08, lz.z - .02 - i * .034), lz.z - .02 - i * .034) for i in range(8)][::-1]; right = [(.075 + .010 * i / 7, front_(.08, lz.z - .02 - i * .026), lz.z - .02 - i * .026) for i in range(8)]; ti = np.array(left + ti + right)
    for _ in range(3): ti[1:-1] = (ti[:-2] + 2 * ti[1:-1] + ti[2:]) / 4
    v, f = [], []; n_ = 10
    for i, p in enumerate(ti):
        d = ti[min(i + 1, len(ti) - 1)] - ti[max(i - 1, 0)]; d /= np.linalg.norm(d); outside = np.array((p[0], p[1] - lz.y - .01, .02)); outside -= d * (outside @ d); outside /= np.linalg.norm(outside); sm = np.cross(d, outside); u_ = min(i, len(ti) - 1 - i); lb = .026 + .010 * max(0, 1 - u_ / 7)
        for a in np.linspace(0, 2 * np.pi, n_, endpoint=False): v.append(p + sm * np.cos(a) * lb + outside * np.sin(a) * (.008 + .002 * np.sin(i * 1.7 + a * 2)))
    f = [(i * n_ + a, i * n_ + (a + 1) % n_, (i + 1) * n_ + (a + 1) % n_, (i + 1) * n_ + a) for i in range(len(ti) - 1) for a in range(n_)] + [tuple(range(n_)), tuple(range(len(v) - n_, len(v)))]; attach_objects("towel", v, f, "#c4b796", 0, None, 16)
