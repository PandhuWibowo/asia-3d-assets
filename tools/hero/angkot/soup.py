"""Triangles of a Model as arrays, with everything that nobody can see taken out."""
from scenery import *
def triangulate(m):
    """dict(V, T, N per corner, UV per corner, mat names, mat index)."""
    V, T, N, UV, MI, C, names = [], [], [], [], [], [], list(m.parts); n = 0
    for i, mat in enumerate(names):
        p = m.parts[mat]; v = np.concatenate(p["v"]); no = np.concatenate(p["n"]); uv = np.concatenate(p["uv"]) / (SURFACES[mat][1] if mat in SURFACES else 1); t, ch = [], []
        for f, s in zip(p["f"], p.get("c") or [False] * len(p["f"])): t += [(f[0], f[j], f[j + 1]) for j in range(1, len(f) - 1)]; ch += [s] * (len(f) - 2)
        t = np.array(t); a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); size = np.linalg.norm(a, axis=1); ok = size > 1e-9; t, a = t[ok], a[ok] / size[ok][:, None]; flat = np.repeat(a[:, None], 3, 1); c = no[t]; l = np.linalg.norm(c, axis=2, keepdims=True); c = np.where(l > .1, c / np.maximum(l, 1e-9), flat)
        c = np.where((c * flat).sum(2, keepdims=True) < .05, flat, c)  # a normal that points into the surface comes from a pinched face
        V.append(v); T.append(t + n); N.append(c); UV.append(uv[t]); MI.append(np.full(len(t), i)); C.append(np.array(ch)[ok]); n += len(v)
    return dict(V=np.concatenate(V), T=np.concatenate(T), N=np.concatenate(N), UV=np.concatenate(UV), MI=np.concatenate(MI), C=np.concatenate(C), names=names)
def keep(q, k):
    """Keeps the triangles k and the vertices they use."""
    T = q["T"][k]; use, back = np.unique(T, return_inverse=True); return dict(V=q["V"][use], T=back.reshape(-1, 3), N=q["N"][k], UV=q["UV"][k], MI=q["MI"][k], C=q["C"][k], names=q["names"])
def hidden(q, block, reach=.10, rays=42, seed=3):
    """True for triangles that cannot see further than `reach`: the backs of plates and all that is buried in other parts. block = (V, T) of everything opaque."""
    tree = BVHTree.FromPolygons(block[0].tolist(), block[1].tolist()); V, T = q["V"], q["T"]; P_ = V[T]; n = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); r = np.random.default_rng(seed); d = r.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); out = np.ones(len(T), bool); W = np.array([(1/3, 1/3, 1/3), (.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (.49, .49, .02), (.02, .49, .49), (.49, .02, .49)])  # corners too: a triangle that peeps out from under a post must stay, or the edge gets teeth
    for i in range(len(T)):
        for j, x in enumerate(d):
            k = float(x @ n[i]); x = x if k > 0 else -x
            if abs(k) < .08: continue
            o = W[j % 7] @ P_[i] + n[i] * 2e-4
            if tree.ray_cast(Vector(o), Vector(x), reach)[0] is None: out[i] = False; break
    return out
def build(name, q):
    me = bpy.data.meshes.new(name); me.vertices.add(len(q["V"])); me.vertices.foreach_set("co", q["V"].astype(np.float32).ravel()); T = q["T"]; me.loops.add(T.size); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype=np.int32))
    for n in q["names"]: me.materials.append(surface(n))
    me.polygons.foreach_set("material_index", q["MI"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(T), bool)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", q["UV"].astype(np.float32).ravel()); bad = me.validate(verbose=False); me.update()
    if bad: print("NOTE", name, "was repaired:", len(T), "->", len(me.polygons))
    else: me.normals_split_custom_set(q["N"].reshape(-1, 3).astype(np.float32).tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
