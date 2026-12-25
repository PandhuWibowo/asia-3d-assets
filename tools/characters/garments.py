# Cloths, belts, hats, crowns, and jewellery as real meshes. Run from character.py after outfit.py.
import fabrics as F, math
from fabrics import rgb, step
MADE = {}; BONE = {b.name: np.array(b.head_local) for b in rig.data.bones}; HB = BONE["head"]; FS = f; FEMALE = "woman" in C.get("face", "woman"); UP = 1 if BONE["thigh_l"][0] > 0 else -1
RX, RY, CY = (.081, .095, -.0235) if FEMALE else (.083, .103, -.0165)  # head ellipse at hat height, in head space
def material(nm, colour="#888888", metal=0., rough=.8, cloth=None):
    if nm in MADE: return MADE[nm]
    m = bpy.data.materials.new(nm); m.use_nodes = True; N_ = m.node_tree; b = N_.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*(rgb(colour) ** 2.2), 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; m.use_backface_culling = False
    if cloth is not None:
        c, g = cloth
        def image(a, k, space):
            h, w = a.shape[:2]; im = bpy.data.images.new(k, w, h); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], -1).astype(np.float32).ravel()); im.filepath_raw = f"{TMP}/{k}.jpg"; im.file_format = "JPEG"; im.save(quality=88); bpy.data.images.remove(im); x = bpy.data.images.load(f"{TMP}/{k}.jpg"); x.colorspace_settings.name = space; t = N_.nodes.new("ShaderNodeTexImage"); t.image = x; return t
        N_.links.new(image(c * DARKEN, nm, "sRGB").outputs[0], b.inputs["Base Color"])
        if g.max() > .05: s_ = N_.nodes.new("ShaderNodeSeparateColor"); N_.links.new(image(np.stack([np.ones_like(g), rough - .42 * g, g * .8], -1)[::2, ::2], nm + "_orm", "Non-Color").outputs[0], s_.inputs[0]); N_.links.new(s_.outputs[1], b.inputs["Roughness"]); N_.links.new(s_.outputs[2], b.inputs["Metallic"])
    MADE[nm] = m; return m
def gold(nm="gold", colour="#d9a03a"): return material(nm, colour, .9, .32)
def piece(nm, points, faces, mat, uv=None, bone=None, weights=None, thick=0., smooth=True, k=10):
    """Add a mesh to the character. bone: rigid; weights(point, body_weights): own rule; otherwise it follows the nearest skin."""
    m = bpy.data.meshes.new(nm); m.from_pydata([tuple(map(float, p)) for p in points], [], [tuple(int(i) for i in q) for q in faces]); x = bpy.data.objects.new(nm, m); bpy.context.scene.collection.objects.link(x); m.materials.append(mat); u = m.uv_layers.new(name="UVMap")
    if uv is not None: vi = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", vi); u.data.foreach_set("uv", np.asarray(uv, np.float32)[vi].ravel())
    m.polygons.foreach_set("use_smooth", [smooth] * len(m.polygons))
    if thick: t = x.modifiers.new("t", "SOLIDIFY"); t.thickness = thick; t.offset = 0; bpy.context.view_layer.objects.active = x; bpy.ops.object.modifier_apply(modifier="t")
    if bone: x.vertex_groups.new(name=bone).add(range(len(m.vertices)), 1, "REPLACE")
    else: tie(x, k, weights)
    a = x.modifiers.new("Armature", "ARMATURE"); a.object = rig; x.parent = rig; objects_made.append(x); return x
def grid_faces(r, c): return [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
def merge(parts):
    v, q, n_ = [], [], 0
    for a, b in parts: v += list(a); q += [tuple(i + n_ for i in t) for t in b]; n_ += len(a)
    return np.array(v), q
def tube(path, r, seg=6, closed=False):
    path = np.asarray(path, float); n_ = len(path); v = []
    for i, p in enumerate(path):
        d = path[(i + 1) % n_ if closed else min(i + 1, n_ - 1)] - path[i - 1 if closed else max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; a = np.cross(d, (.13, .27, .95)); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); rr = r[i] if hasattr(r, "__len__") else r; v += [p + (a * np.cos(t) + b * np.sin(t)) * rr for t in np.linspace(0, 2 * np.pi, seg, endpoint=False)]
    q = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) % n_ * seg + (j + 1) % seg, (i + 1) % n_ * seg + j) for i in range(n_ - (0 if closed else 1)) for j in range(seg)]; return v, q + ([] if closed else [tuple(range(seg))[::-1], tuple(range((n_ - 1) * seg, n_ * seg))])
def ball(c, r, seg=8, rings=5, squash=(1, 1, 1)):
    v = [np.array(c) + np.array((np.sin(a) * np.cos(t), np.sin(a) * np.sin(t), np.cos(a))) * r * np.array(squash) for a in np.linspace(.02, np.pi - .02, rings) for t in np.linspace(0, 2 * np.pi, seg, endpoint=False)]; return v, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings - 1) for j in range(seg)]
def cube(c, size, R=None): s_ = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * size; return [np.array(c) + (R @ p if R is not None else p) for p in s_], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def cloth_of(spec, wide, high):
    """('songket', {...}) -> texture; the seam of a wrapped cloth always closes."""
    kind, k = spec; k = dict(k)
    if kind == "songket": return F.songket(wide, high, k.pop("base"), k.pop("gold", "#d9a941"), **k)
    if kind == "ulos_wrap": c, g = F.ulos(high, wide, **k); return c.transpose(1, 0, 2)[:, ::-1].copy(), g.T[:, ::-1].copy()
    return getattr(F, kind)(wide, high, **k)
body_tree = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(q.vertices) for q in me.polygons if q.material_index == MI["body"]])  # without the original head and hair
# ---------- Wrapped around the body ----------
_tri = [tuple(q.vertices[i] for i in (0, a, a + 1)) for q in me.polygons for a in range(1, len(q.vertices) - 1) if q.material_index == MI["body"]]; _tri = np.array(_tri); _w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6
DENSE = np.concatenate([P[_tri[:, 0]][:, None] * _w[:, 0][None, :, None] + P[_tri[:, 1]][:, None] * _w[:, 1][None, :, None] + P[_tri[:, 2]][:, None] * _w[:, 2][None, :, None]]).reshape(-1, 3); DENSE_PART = np.repeat(main_part[_tri[:, 0]], len(_w))
def hull_radius(z, az, parts, thick=.02):
    """Radius of the convex outline of the body at height z, for angles az from the front."""
    q = DENSE[np.isin(DENSE_PART, parts) & (np.abs(DENSE[:, 2] - z) < thick)][:, :2]; arms = DENSE[np.isin(DENSE_PART, (0, 1)) & (np.abs(DENSE[:, 2] - z) < thick)]
    if len(arms): q = q[np.abs(q[:, 0]) < np.abs(arms[:, 0]).min()]
    if len(q) < 6: return None
    d = np.stack([np.sin(az), -np.cos(az)], 1); fine_ = np.linspace(0, 2 * np.pi, 180, endpoint=False); n_ = np.stack([np.sin(fine_), -np.cos(fine_)], 1); o_ = np.array((0, AXIS(z))); s_ = ((q - o_) @ n_.T).max(0); k = d @ n_.T; return np.where(k > .05, s_ / np.maximum(k, .05), 9).min(1)
_legs = [(z, P[np.isin(main_part, (2, 4)) & (np.abs(P[:, 2] - z) < .03)]) for z in np.linspace(.05, .72, 20) * H]; _legs = [(z, (q[:, 1].min() + q[:, 1].max()) / 2) for z, q in _legs if len(q) > 5]
_axis = np.polyfit(*zip(*_legs), 1)
def AXIS(z): return np.polyval(_axis, z)  # a straight line, so wrapped cloths have no waves
def skirt_weights(c, w):
    """The cloth hangs from the hips and is pulled by both legs, softly shared across the middle."""
    z = c.z / H; hip = float(step(z, .38, .57)); knee = float(step(z, .20, .35)); s_ = float(np.clip(c.x * UP / .06 + .5, 0, 1)); r = {"pelvis": hip}
    for a, k in (("l", s_), ("r", 1 - s_)): r["thigh_" + a] = (1 - hip) * k * knee; r["calf_" + a] = (1 - hip) * k * (1 - knee)
    return r
SKIRTS = []
def skirt(top, hem, cloth, out=.007, fold=0, pleats=0, flare=None):
    """Sarong, samping, or long wrapped cloth. top and hem are fractions of body height."""
    flare = (.016 if hem > .2 else 0) if flare is None else flare; z0, z1 = top * H, hem * H; n_, r_ = 73, max(int((z0 - z1) / .022), 8); az = np.linspace(0, 2 * np.pi, n_); zs = np.linspace(z0, z1, r_); R = []
    for z in zs: q = hull_radius(z, az, (2, 4) if z > .12 * H else (2, 4, 3)); R.append(q if q is not None else R[-1])
    R = np.array(R)
    # The cloth falls straight: the outline is bridged over every hollow, from the waist to the hem.
    for j in range(n_):
        keep = [0]
        for i in range(1, r_):
            while len(keep) > 1 and (R[keep[-1], j] - R[keep[-2], j]) * (i - keep[-2]) <= (R[i, j] - R[keep[-2], j]) * (keep[-1] - keep[-2]): keep.pop()
            keep.append(i)
        R[:, j] = np.interp(np.arange(r_), keep, R[keep, j])
    for _ in range(4): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4; q = R[:, :-1]; R[:, :-1] = (np.roll(q, 1, 1) + 2 * q + np.roll(q, -1, 1)) / 4; R[:, -1] = R[:, 0]
    t = np.linspace(0, 1, r_)[:, None]; R = R + out + flare * t + .004 * np.sin(az * 7 + 1)[None] * t * (1 if hem < .3 else .5) + .003 * np.sin(az * 12)[None] * t
    if fold:
        # Overlapping edge at the front, stepping down over a short distance.
        e = .42 * UP; R = R + .007 * np.where(az > np.pi, step(az - 2 * np.pi, -1.1, -.9), 1 - step(az, e, e + .06) if UP > 0 else 0)[None] * (.4 + .6 * t)
    if pleats: d = np.minimum(az, 2 * np.pi - az); R = R + (.006 * np.cos(az * 42) * step(-d, -.34, -.24))[None] * (.3 + .7 * t)
    for a, b, zq, q in SKIRTS: R = np.maximum(R, np.stack([np.interp(-zs, -zq, q[:, j]) for j in range(n_)], 1) + .012 + .010 * t)  # outside the cloth below it
    R[:, -1] = R[:, 0]; V_ = np.stack([np.sin(az)[None] * R, AXIS(zs)[:, None] - np.cos(az)[None] * R, np.repeat(zs[:, None], n_, 1)], -1); wide = float(np.linalg.norm(np.diff(V_[r_ // 3], axis=0), axis=1).sum()); nm = f"cloth_{len(SKIRTS) + 1}"; high = z0 - z1
    # The seam of the pattern sits at the back.
    j = (n_ - 1) // 2; V_ = np.concatenate([V_[:, j:-1], V_[:, :j + 1]], 1); u = np.linspace(0, 1, n_); uv = np.stack([np.repeat(u[None], r_, 0), np.repeat(1 - t, n_, 1)], -1); x = piece(nm, V_.reshape(-1, 3), grid_faces(r_, n_), material(nm, cloth=cloth_of(cloth, wide, high), rough=.8), uv.reshape(-1, 2), weights=skirt_weights, thick=.003); SKIRTS.append((z0, z1, zs, R)); return x
def belt(at, high, cloth=("gold_bands", dict(base="#8a5a1c")), plain=None, buckle="#d9a941", out=.013):
    if any(k == "skirt" for k, _ in C["wear"]) and out < .02: out = .021 + .010 * (sum(k == "skirt" for k, _ in C["wear"]) - 1)
    n_ = 65; az = np.linspace(0, 2 * np.pi, n_); z = at * H; rows = np.array((-1, -.8, .8, 1)) * high / 2; R = np.max([hull_radius(z + d, az, (2, 4)) for d in (-high / 2, 0, high / 2)], 0) + out
    for _ in range(3): q = R[:-1]; q = (np.roll(q, 1) + 2 * q + np.roll(q, -1)) / 4; R = np.append(q, q[0])
    V_ = np.array([[(np.sin(a) * (r + b), AXIS(z) - np.cos(a) * (r + b), z + d) for a, r in zip(az, R)] for d, b in zip(rows, (-.006, 0, 0, -.006))]); wide = float(np.linalg.norm(np.diff(V_[1], axis=0), axis=1).sum()); uv = [(j / (n_ - 1), i) for i in (0, .1, .9, 1) for j in range(n_)]
    mat = material("belt", cloth=F.gold_bands(wide, high, cloth[1]["base"], n=high * .8, px=2048)) if not plain else material("belt", plain, 0, .5); w_ = lambda c, w: {"pelvis": .6, "spine_01": .4}
    piece("belt", V_.reshape(-1, 3), grid_faces(4, n_), mat, uv, weights=w_); y = AXIS(z) - R[0]; o_ = (0, y - .003, z)
    parts = [ball(o_, high * .72, 20, 7, (1.25, .16, .85)), ball((0, y - .010, z), high * .3, 12, 6, (1.2, .3, .9))] if not plain else [cube(o_, (high * 1.25, .006, high * 1.02))]; v, q = merge(parts); piece("buckle", v, q, gold("buckle", buckle) if buckle else mat, weights=w_, smooth=not plain); globals()["BELT_Y"] = y
# ---------- Over the shoulder ----------
def surface(x, z, back=False, tree=None): p = (tree or body_tree).ray_cast(Vector((float(x), 1 if back else -1, float(z))), Vector((0, -1 if back else 1, 0)))[0]; return p.y if p else np.nan
_front = {}
def over_skirt(x, z, back):
    """Outer face of the wrapped cloth at (x, z), so a shoulder cloth lies on top of it."""
    if not any(k == "skirt" and z < v["top"] * H + .02 for k, v in C["wear"]): return np.nan
    if z not in _front: a = np.linspace(0, 2 * np.pi, 73); r = hull_radius(z, a, (2, 4)); _front[z] = None if r is None else (np.sin(a) * r, AXIS(z) - np.cos(a) * r, np.cos(a))
    q = _front[z]
    if q is None: return np.nan
    k = (q[2] < -.05) if back else (q[2] > .05); i = np.argsort(q[0][k]); return np.interp(x, q[0][k][i], q[1][k][i]) + (.032 if back else -.032)
def drape(side, cloth, front=.44, back=.50, wide=.20, fringe=1, out=.016):
    """Folded cloth hanging over one shoulder, front and back."""
    s_ = side * UP; cx = s_ * abs(BONE["upperarm_l"][0]) * .80; cols = 9; us = np.linspace(-1, 1, cols); topz = BONE["upperarm_l"][2]; lines = []
    for u in us:
        xs = lambda z: cx * (1 - .22 * step(topz - z, .15, .45)) + u * wide / 2 * (.62 + .38 * step(topz - z, 0, .25)); x0 = xs(topz); hit = body_tree.ray_cast(Vector((float(x0), float(BONE["upperarm_l"][1]), 3)), Vector((0, 0, -1)))[0]; zt = max(hit.z if hit else 0, topz - .02) + out; yt = BONE["upperarm_l"][1]; sides = []
        for bk, end in ((False, front * H), (True, back * H)):
            zs = np.linspace(zt - .012, end, 40); y = np.array([surface(xs(z), z, bk) for z in zs]); sg = 1 if bk else -1
            for i in range(len(y)):
                o_ = over_skirt(xs(zs[i]), zs[i], bk)
                if not np.isnan(o_): y[i] = o_ - sg * out if np.isnan(y[i]) else (max if bk else min)(y[i], o_ - sg * out)
                if np.isnan(y[i]) or (i and zs[i] < .66 * H and sg * (y[i - 1] - y[i]) > .05): y[i] = y[i - 1] if i else yt
            y = y + sg * out
            for i in range(1, len(y)): y[i] = max(y[i], y[i - 1] - .10 * (zs[0] - zs[1])) if bk else min(y[i], y[i - 1] + .10 * (zs[0] - zs[1]))
            y[0] = yt + (y[0] - yt) * .75; y += sg * .003 * np.sin(u * 5 + 1) * np.linspace(0, 1, 40); sides.append(np.stack([[xs(z) for z in zs], y, zs], 1))
        lines.append(np.concatenate([sides[0][::-1], [[x0, yt, zt + .003]], sides[1]]))
    V_ = np.array(lines).transpose(1, 0, 2)
    for _ in range(4): V_[1:-1] = (V_[:-2] + 2 * V_[1:-1] + V_[2:]) / 4; V_[:, 1:-1] = (V_[:, :-2] + 2 * V_[:, 1:-1] + V_[:, 2:]) / 4
    for i, row in enumerate(V_):
        for p in row:
            bk = i > 40; lim = [q for q in (surface(p[0], p[2], bk), over_skirt(p[0], round(float(p[2]), 2), bk)) if not np.isnan(q)]
            if lim and p[2] < topz - .02 and i not in (39, 40, 41): p[1] = max(p[1], lim[0] + .008, *lim[1:]) if bk else min(p[1], lim[0] - .008, *lim[1:])
    r_ = len(V_); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V_[:, cols // 2], axis=0), axis=1))]); L_ = d[-1]; uv = [(j / (cols - 1), d[i] / L_) for i in range(r_) for j in range(cols)]; nm = "shoulder_cloth"; mat = material(nm, cloth=cloth_of(cloth, wide, L_), rough=.85)
    def hang(c, w):
        """Below the chest the cloth swings with the torso, not with the arm or thigh."""
        k = float(step(c.z / H, .60, .74)); r = {n_: v * k for n_, v in w.items() if n_.startswith(("spine", "clavicle", "neck"))}; t = sum(w.values()); r["spine_02"] = r.get("spine_02", 0) + t * (1 - k) * .6 + 1e-3; r["spine_01"] = r.get("spine_01", 0) + t * (1 - k) * .4; return r
    piece(nm, V_.reshape(-1, 3), grid_faces(r_, cols), mat, uv, weights=hang, thick=.004)
    if fringe:
        parts, U_ = [], []
        for e, row in ((0, V_[0]), (1, V_[-1])):
            for q in np.linspace(0, 1, 34): i = min(int(q * (cols - 1)), cols - 2); a = q * (cols - 1) - i; p = row[i] * (1 - a) + row[i + 1] * a; parts.append(tube([p + (0, 0, .004), p + (.003 * np.sin(q * 90), .002 * np.cos(q * 70), -.03), p + (.005 * np.sin(q * 50), 0, -.065)], (.0024, .0022, .0012), 4))
        v, q = merge(parts); base = dict(cloth[1]).get("stripes", ("#1a1216", "#e9e1d0", "#a31d22")); piece("fringe", v, q, material("fringe", base[0] if e else base[1]), weights=hang)
# ---------- Head space ----------
def to_body(v): return np.asarray(v, float) * FS + HB
def on_head(nm, v, q, mat, uv=None, thick=0., smooth=True): return piece(nm, to_body(v), q, mat, uv, "head", None, thick, smooth)
def rim(az): return .101 + .026 * np.cos(az)  # hat edge: above the brows, just over the ears, lower at the back
def shell(nm, rings, mat, n_=61, wide=.58, thick=0., closed=True, uv_top=1.):
    """Hat from rings: each ring is a function az -> (scale of the head ellipse, height)."""
    az = np.linspace(-np.pi, np.pi, n_); V_, D = [], 0; h = []
    for r in rings: s_, z = r(az); s_, z = np.broadcast_to(s_, az.shape), np.broadcast_to(z, az.shape); V_.append(np.stack([np.sin(az) * RX * s_, CY - np.cos(az) * RY * s_, z], 1))
    V_ = np.array(V_); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V_, axis=0), axis=2).mean(1))]); d = d / d[-1] * uv_top; uv = [(j / (n_ - 1), d[i]) for i in range(len(V_)) for j in range(n_)]; return on_head(nm, V_.reshape(-1, 3), grid_faces(len(V_), n_), mat, uv, thick)
def crown_of(z, scales=(.97, .85, .65, .35, .02), top=.212, base=1.):
    """Closes a hat; it always stays above the skull."""
    return [(lambda az, k=k: (k * base, np.maximum(z(az) * k ** 3 + top * (1 - k ** 3), .124 + .085 * np.sqrt(max(1 - k * k, 0))))) for k in scales]
def songkok(colour="#141317"): z = lambda az: rim(az) * .30 + .169 + .006 * np.cos(az) ** 2; shell("songkok", [lambda az: (1.055, rim(az)), lambda az: (1.045, z(az) - .003)] + crown_of(z, base=1.035), material("velvet", colour, 0, .95))
def toba_cap():
    """Red cap with a black and white woven rim that rises to a point."""
    z = lambda az: rim(az) + .062 + .055 * np.exp(-(az / .55) ** 2) + .018 * np.cos(2 * az); c = F.Cloth(.58, .16, "#8a1420", 1024); n_ = .58 / 20; c.ink(np.abs(c.v - .024) - .022, "#141114"); [c.ink(np.abs(c.v - q) - .0016, "#e9e1d0") for q in (.004, .044)]; c.ink(np.abs(F.tile(c.u, n_)) + np.abs(c.v - .024) - .011, "#e9e1d0"); c.ink(np.abs(F.tile(c.u, n_)) + np.abs(c.v - .024) - .005, "#a31d22"); c.ink(np.abs(c.v - .058) - .002, "#d9a941", .8)
    shell("toba_cap", [lambda az: (1.05, rim(az)), lambda az: (1.075, rim(az) + .03), lambda az: (1.07, z(az))] + crown_of(lambda az: z(az) - .008), material("toba_cap", cloth=c.done()))
def gotong():
    """Tall folded cloth cap with a gold band and a front peak."""
    z = lambda az: rim(az) + .075 + .045 * np.exp(-(az / .7) ** 2); c = F.Cloth(.58, .2, "#5a2f16", 1024); k = c.u + .35 * c.v; c.ink(np.abs(F.tile(k, .029)) - .0022, "#3a1c0c"); F.lattice(c, .029, "#c9923a", .0007, .6); c.ink(np.abs(c.v - .014) - .013, "#d9a941", .85); c.ink(np.abs(np.hypot(F.tile(c.u, .0193), c.v - .014) - .005) - .0012, "#6a3a14"); shell("gotong", [lambda az: (1.05, rim(az)), lambda az: (1.09, rim(az) + .03), lambda az: (1.12 + .05 * np.cos(az), z(az))] + crown_of(lambda az: z(az) - .006, (1.02, .85, .65, .35, .02)), material("gotong", cloth=c.done())); v, q = merge([ball((0, CY - RY * 1.09, .165), .017, 12, 6, (1, .4, 1.3))]); on_head("gotong_pin", v, q, gold())
def saluak():
    """Songket headcloth folded into upright points."""
    z = lambda az: rim(az) + .066 + .032 * np.abs(((az / (2 * np.pi) * 13) % 1) * 2 - 1) + .012 * np.cos(az); c, g = F.songket(.58, .16, "#8a1420", border=.045, n=.036); shell("saluak", [lambda az: (1.05, rim(az)), lambda az: (1.09, rim(az) + .035), lambda az: (1.13, z(az)), lambda az: (1.08, z(az) - .004), lambda az: (1.0, rim(az) + .055)] + crown_of(lambda az: rim(az) * .3 + .13), material("saluak", cloth=(c, g)), n_=105)
def blangkon():
    """Close batik cap with pleats and the knob of the Yogyakarta style."""
    z = lambda az: rim(az) * .45 + .115; c, g = F.batik_parang(.58, .2, "#4a2c1a", "#140d0a", "#c9a06a", n=.034); shell("blangkon", [lambda az: (1.04, rim(az) - .004), lambda az: (1.07 + .012 * np.cos(az * 18) * (np.abs(az) > 1), rim(az) + .028), lambda az: (1.03, z(az) - .006)] + crown_of(z), material("blangkon", cloth=(c, g)), n_=121)
    y = CY + RY * 1.07; v, q = merge([ball((0, y + .012, .082), .026, 14, 9, (1.05, .85, 1.05))]); on_head("blangkon_knob", v, q, MADE["blangkon"], np.stack([v[:, 0] * 3 + .5, v[:, 2] * 5], 1)); parts = [([(k * .004, y - .004, .078), (k * .052, y - .030, .098), (k * .060, y - .028, .062), (k * .012, y + .004, .052)], [(0, 1, 2, 3)]) for k in (-1, 1)]; v, q = merge(parts); on_head("blangkon_wings", v, q, MADE["blangkon"], v[:, [0, 2]] * 5, .003)
def udeng():
    """Balinese headcloth: folded band with a knot and a raised front corner."""
    c, g = F.flowers(.58, .16, "#f0ede4", "#d9a941", "#d9a941", 11, 34, .012, 1024, True); m = material("udeng", cloth=(c, g)); z = lambda az: rim(az) + .045 + .034 * np.exp(-((az - .35) / .5) ** 2) + .006 * np.cos(az * 2)
    shell("udeng", [lambda az: (1.045, rim(az)), lambda az: (1.10, rim(az) + .02), lambda az: (1.09, z(az)), lambda az: (1.03, z(az) - .006)] + crown_of(lambda az: rim(az) * .3 + .13), m, n_=81)
    y = CY - RY * 1.10; parts = [ball((0, y - .004, .150), .013, 10, 6, (1.1, .8, 1))]; [parts.append(([(0, y - .008, .152), (k * .024, y - .010, .196 - .004 * k), (k * .005, y - .004, .207), (-k * .004, y - .003, .160)], [(0, 1, 2, 3)])) for k in (-1, 1)]; v, q = merge(parts); on_head("udeng_knot", v, q, m, v[:, [0, 2]] * 4, .002)
def beret(colour):
    m = material("beret", colour, 0, .95); lean = lambda az: .5 + .5 * np.cos(az - UP * -1.9); r1 = lambda az: rim(az) + .012; shell("beret", [lambda az: (1.045, rim(az)), lambda az: (1.05, r1(az) + .010), lambda az: (1.14 + .22 * lean(az), r1(az) + .042 - .038 * lean(az)), lambda az: (1.10 + .20 * lean(az), r1(az) + .066 - .030 * lean(az)), lambda az: (.75 + .1 * lean(az), .197 - .022 * lean(az)), lambda az: (.35, .205 - .006 * lean(az)), lambda az: (.02, .206)], m)
    shell("beret_band", [lambda az: (1.056, rim(az) - .001), lambda az: (1.062, rim(az) + .012)], material("beret_band", "#15140f", 0, .5)); badge((np.sin(-UP * .42) * RX * 1.10, CY - np.cos(.42) * RY * 1.09, .155), .013)
def badge(p, r, wings=0):
    """Invented metal badge: a disc with a star, optionally with plain wings."""
    p = np.array(p); parts = [ball(p, r, 16, 6, (.9, .28, 1.1)), ball(p + (0, -r * .28, 0), r * .5, 5, 4, (1, .3, 1))]
    if wings: parts += [ball(p + (k * r * (1.5 + i * .55), r * .15 * i, r * (.12 * i)), r * .62, 8, 5, (1.5 - i * .15, .22, .42)) for k in (-1, 1) for i in range(3)]
    v, q = merge(parts); on_head("cap_badge", v, q, gold())
def peaked_cap(crown, band, wings=0):
    r0 = lambda az: rim(az) + .002; shell("cap_band", [lambda az: (1.05, r0(az)), lambda az: (1.065, r0(az) + .002), lambda az: (1.07, r0(az) + .036)], material("cap_band", band, 0, .7)); top = lambda az: r0(az) + .062 + .022 * np.cos(az)
    shell("cap_crown", [lambda az: (1.066, r0(az) + .035), lambda az: (1.16 + .05 * np.cos(az), r0(az) + .050 + .008 * np.cos(az)), lambda az: (1.30, top(az)), lambda az: (1.27, top(az) + .006), lambda az: (1.0, np.maximum(top(az) + .006, .200)), lambda az: (.6, np.maximum(top(az) * .5 + .108, .208)), lambda az: (.02, .212)], material("cap_crown", crown, 0, .8)); a = np.linspace(-1.15, 1.15, 25); V_ = []
    for t in np.linspace(0, 1, 6): e = np.cos(a / 1.15 * np.pi / 2) ** .6; V_ += [(np.sin(q) * RX * (1.07 + .30 * t * w), CY - np.cos(q) * RY * (1.07 + .40 * t * w), rim(q) + .008 - .012 * t * w - .008 * t * t * w) for q, w in zip(a, e)]
    on_head("cap_visor", V_, grid_faces(6, 25), material("cap_visor", "#0d0d10", 0, .22), None, .003); z = lambda q: rim(q) + .010; v, q = merge([tube([(np.sin(k) * RX * 1.085, CY - np.cos(k) * RY * 1.085, z(k)) for k in np.linspace(-1.2, 1.2, 24)], .0022)]); on_head("cap_cord", v, q, gold()); badge((0, CY - RY * 1.17, .168), .015, wings)
def scalp_point(az, z):
    p = HEAD_TREE.ray_cast(Vector((0, CY, float(z))), Vector((float(np.sin(az)), float(-np.cos(az)), 0)))[0]; return p
def bun(size=1., grey=0, pin=0):
    """Hair combed back smoothly into a low bun."""
    A_ = np.array((0, 35, 60, 78, 95, 110, 130, 155, 180)); Zh = np.array((.150, .143, .124, .108, .100, .052, .014, -.012, -.018)); n_, r_ = 73, 16; az = np.linspace(-np.pi, np.pi, n_); o_ = np.array((0, CY, .085)); V_ = []
    for i in range(r_):
        t = i / (r_ - 1)
        for a in az:
            zh = np.interp(abs(np.degrees(a)), A_, Zh) + .0006 * np.sin(a * 70); e0 = np.arctan2(zh - o_[2], .092); e = e0 + (np.pi / 2 - 1e-3 - e0) * t ** 1.15; d = Vector((float(np.sin(a) * np.cos(e)), float(-np.cos(a) * np.cos(e)), float(np.sin(e)))); p = HEAD_TREE.ray_cast(Vector(o_), d); dist = np.linalg.norm(np.array(p[0]) - o_) if p[0] else .1; lift = .0008 + .0115 * step(t, 0, .22) * (.8 + .2 * np.cos(a * 2)); V_.append(o_ + np.array(d) * (dist + lift))
    V_ = np.array(V_); c = np.array((0, CY + RY + .030 * size, .070)); d = V_ - c; ang = np.arctan2(d[:, 0], d[:, 2] + 1e-6) / (2 * np.pi); uv = np.stack([ang * 6, np.linalg.norm(d, axis=1) * 5], 1); hx = "#6f6b68" if grey else "#17120f"
    rng = np.random.default_rng(4); streak = rng.random((1, 512)); streak = (streak + np.roll(streak, 1, 1) + .5 * np.roll(streak, 2, 1)) / 2.5; g = streak + .25 * np.repeat(np.repeat(rng.random((32, 128)), 4, 1), 16, 0); g = (g - g.mean()) * 2.2; col = np.clip(rgb(hx) * (1 + g[..., None] * (1.0 if not grey else .7)) + .012, 0, 1); m = material("hair_combed", cloth=(col, np.zeros(col.shape[:2])), rough=.62); on_head("hair", V_, grid_faces(r_, n_), m, uv)
    v, q = ball(c, .046 * size, 28, 16, (1.12, .72, 1.0)); v = np.array(v); a = np.arctan2(v[:, 0], v[:, 2] - c[2]); r = np.linalg.norm((v - c)[:, [0, 2]], axis=1); v += (v - c) * (.05 * np.sin(a * 2 + r * 160))[:, None]; on_head("hair_bun", v, q, m, np.stack([r * 40, a / (2 * np.pi) * 2], 1))
    if pin: v, q = merge([tube([c + (-.075, .012, .022), c + (.075, .012, .034)], .0022), ball(c + (.079, .012, .035), .008, 10, 7), ball(c + (-.077, .012, .022), .005, 8, 6)]); on_head("hair_pin", v, q, gold())
def headband():
    c, g = F.gold_bands(.58, .034, "#8a1420", n=.022, px=1024); shell("headband", [lambda az: (1.10, rim(az) * .55 + .068), lambda az: (1.125, rim(az) * .55 + .085), lambda az: (1.10, rim(az) * .55 + .102)], material("headband", cloth=(c, g)), thick=.002); v, q = merge([ball((k * .006 * i * 2.2, CY - RY * 1.13 + .0012 * i * i, .160 + .012 * (2.6 - abs(i))), .0062, 8, 6, (1, .5, 1.6)) for k in (-1, 1) for i in range(4)]); on_head("headband_gems", v, q, gold())
def bulang():
    """Simalungun folded cloth: flat crown with wide side folds and tassels."""
    c, g = F.Cloth(.6, .3, "#8a1218", 1024), None; [c.ink(np.abs(F.tile(c.u, .05)) - .0035, "#d9b04a", .7), c.ink(np.abs(F.tile(c.u + .02, .05)) - .0018, "#2a0c10"), c.ink(np.abs(c.v - .02) - .012, "#d9a941", .8), c.ink(np.abs(F.tile(c.u, .02)) + np.abs(c.v - .02) - .006, "#5a0c12")]; m = material("bulang", cloth=c.done()); side = lambda az: np.abs(np.sin(az)) ** 2.5
    shell("bulang", [lambda az: (1.10, rim(az) + .010), lambda az: (1.15, rim(az) + .032), lambda az: (1.18 + .62 * side(az), rim(az) + .078 + .024 * side(az)), lambda az: (1.16 + .66 * side(az), rim(az) + .090 + .030 * side(az)), lambda az: (.9 + .3 * side(az), .222 + .004 * side(az)), lambda az: (.45, .224), lambda az: (.02, .222)], m); parts, tas = [], []
    for k in (-1, 1):
        w = [np.array((k * (RX * 1.62 + .006 * np.sin(i * .9)), CY + d, .195 - i * .024)) for i in range(7) for d in (-.030, .030)]; parts.append((w, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)])); tas += [tube([w[-2] * (1 - q) + w[-1] * q, w[-2] * (1 - q) + w[-1] * q + (0, 0, -.045)], (.0022, .0014), 4) for q in np.linspace(0, 1, 9)]
    v, q = merge(parts); on_head("bulang_ends", v, q, m, np.stack([(v[:, 1] - CY) * 8 + .5, v[:, 2] * 3], 1), .004); v, q = merge(tas); on_head("bulang_tassels", v, q, gold())
def flower(c, r, up, petals=6, cup=.35):
    """Small stamped-metal flower facing the direction up."""
    up = np.array(up, float); up /= np.linalg.norm(up); a = np.cross(up, (0, 0, 1) if abs(up[2]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(up, a); c = np.array(c, float); n_ = petals * 2; ring = [c + (a * np.cos(t) + b * np.sin(t)) * r * (1 if i % 2 else .55) + up * r * (cup if i % 2 else cup * .3) for i, t in enumerate(np.linspace(0, 2 * np.pi, n_, endpoint=False))]; return ring + [c, c + up * r * .45] + [c + (a * np.cos(t) + b * np.sin(t)) * r * .3 + up * r * .3 for t in np.linspace(0, 2 * np.pi, 5, endpoint=False)], [(i, (i + 1) % n_, n_) for i in range(n_)] + [(n_ + 2 + i, n_ + 2 + (i + 1) % 5, n_ + 1) for i in range(5)]
def fan(rows, y0=CY + .01, z0=.115, tall=1.0, spread=1.45):
    """Rows of flowers on thin stems, arranged as an upright fan. rows: (radius, count, size, lean back)."""
    fl, st = [], []
    for R, n_, r, lean in rows:
        for a in np.linspace(-spread, spread, n_): p = np.array((np.sin(a) * R, y0 + lean, z0 + np.cos(a) * R * tall)); root = np.array((np.sin(a) * RX * 1.03, y0 + .012, z0 + np.cos(a) * .088)); fl.append(flower(p, r, (np.sin(a) * .35, -1, .25 * np.cos(a)))); st.append(tube([root, p], .0011, 4))
    return fl, st
def suntiang():
    """Minangkabau bridal crown: tiers of gold flowers with long side pendants."""
    fl, st = fan([(.100, 17, .0135, -.062), (.115, 19, .0135, -.054), (.131, 21, .014, -.045), (.148, 23, .0145, -.036), (.166, 25, .015, -.026), (.186, 27, .0155, -.016)]); fl += [flower((np.sin(a) * .212, CY, .115 + np.cos(a) * .212), .018, (np.sin(a) * .3, -1, .2), 8) for a in np.linspace(-1.3, 1.3, 15)]; st += [tube([(np.sin(a) * .18, CY - .008, .115 + np.cos(a) * .18), (np.sin(a) * .209, CY, .115 + np.cos(a) * .209)], .0011, 4) for a in np.linspace(-1.3, 1.3, 15)]
    v, q = merge(fl + st); on_head("suntiang", v, q, gold(), smooth=False); shell("suntiang_base", [lambda az: (1.12, rim(az) * .6 + .062), lambda az: (1.17, rim(az) * .6 + .074), lambda az: (1.12, rim(az) * .6 + .088)], gold(), thick=.002); parts = []
    for k in (-1, 1):
        for j in range(3): p = np.array((k * (.112 + .018 * j), CY - .006, .105 + .02 * j)); parts += [tube([p, p + (0, 0, -.115 - .012 * j)], .0009, 4)] + [ball(p + (0, 0, -.015 * i - .012), .0036, 6, 4) for i in range(7 + j)] + [flower(p + (0, -.002, -.122 - .012 * j), .009, (0, -1, 0))]
    v, q = merge(parts); on_head("suntiang_pendants", v, q, gold())
    v, q = merge([ball((np.sin(a) * .108, CY - .062, .115 + np.cos(a) * .108), .0048, 7, 5) for a in np.linspace(-1.35, 1.35, 18)]); on_head("suntiang_beads", v, q, material("beads_red", "#b01c26", 0, .3))
def payas():
    """Balinese crown of gold flowers with frangipani at the sides."""
    fl, st = fan([(.098, 13, .0145, -.060), (.115, 15, .0145, -.050), (.134, 15, .015, -.040), (.154, 15, .0155, -.030), (.176, 13, .016, -.018)], spread=1.12, tall=1.12); v, q = merge(fl + st); on_head("payas", v, q, gold(), smooth=False); shell("payas_base", [lambda az: (1.10, rim(az) * .7 + .046), lambda az: (1.15, rim(az) * .7 + .060 + .012 * np.exp(-(az / .3) ** 2)), lambda az: (1.10, rim(az) * .7 + .076 + .02 * np.exp(-(az / .3) ** 2))], gold(), thick=.002)
    v, q = merge([flower((k * (.098 + .006 * (i % 2)), CY - .022 + .017 * i, .128 - .014 * i), .017, (k, -.7, .2), 5, .25) for k in (-1, 1) for i in range(4)]); on_head("frangipani", v, q, material("petal_white", "#f3efe0", 0, .6), smooth=False); v, q = merge([ball((0, CY - RY * 1.17, .160), .0075, 10, 6, (1, .5, 1.3))] + [ball((np.sin(a) * RX * 1.17, CY - np.cos(a) * RY * 1.17, rim(a) * .7 + .061), .0042, 7, 5) for a in np.linspace(-1.2, 1.2, 11) if abs(a) > .1]); on_head("payas_gems", v, q, material("beads_red", "#b01c26", 0, .3))
# ---------- Jewellery and work gear ----------
def chest_line(half, z_side, z_mid, n_=25, out=.007, power=2.):
    """Curve lying on the chest: from one side of the neck down and up again."""
    xs = np.linspace(-half, half, n_); zs = z_mid + (z_side - z_mid) * np.abs(xs / half) ** power; ys = np.array([surface(x, z, tree=tree_) for x, z in zip(xs, zs)]); ok = ~np.isnan(ys); ys = np.interp(xs, xs[ok], ys[ok]); ys = np.minimum(ys, np.convolve(np.pad(ys, 2, "edge"), np.ones(5) / 5, "valid") + .002) - out; return np.stack([xs, ys, zs], 1)
def necklace(rows=2):
    parts = []; z = BONE["neck_01"][2]
    for j in range(rows): L_ = chest_line(.056 + .009 * j, z - .004 - .006 * j, z - .062 - .034 * j, 29, .006, 2.2); parts += [tube(L_, .0014, 5)] + [ball(p, .0036 if i % 4 else .0058, 7, 5) for i, p in enumerate(L_[1:-1])]
    c = L_[14]; parts += [ball(c + (0, -.001, -.012), .014, 14, 7, (1, .25, 1.15)), ball(c + (0, -.004, -.012), .006, 8, 5, (1, .4, 1))]; v, q = merge(parts); piece("necklace", v, q, gold())
def bracelets(rows=2):
    parts = []
    for z in "lr":
        a, b = BONE["lowerarm_" + z], BONE["hand_" + z]; d = (b - a) / np.linalg.norm(b - a); e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
        for i in range(rows):
            c = b - d * (.030 + .012 * i); ring = []
            for t in np.linspace(0, 2 * np.pi, 20, endpoint=False): n_ = e1 * np.cos(t) + e2 * np.sin(t); p = tree_.ray_cast(Vector(c + n_ * .09), Vector(-n_))[0]; ring.append((np.linalg.norm(np.array(p) - c) if p else .028, n_))
            r = min(max(np.median([q for q, _ in ring]), .02), .036) + .003; parts.append(tube([c + n_ * max(min(q, r + .004), r - .004) + n_ * .003 for q, n_ in ring], .0038, 6, True))
    v, q = merge(parts); piece("bracelets", v, q, gold(), k=6)
def keris(back=0):
    """Dagger in its sheath, tucked into the belt."""
    z = .60 * H; y = (hull_radius(z, np.array([np.pi]), (2, 4))[0] + AXIS(z) + .040) if back else BELT_Y - .014; s_ = -UP if back else UP; d = np.array((s_ * .50, 0, .87)); d /= np.linalg.norm(d); o_ = np.array((s_ * .02, y, z)); wood, w_ = material("keris_wood", "#4a2a16", 0, .45), lambda c, w: {"pelvis": .5, "spine_01": .5}; sheath = [o_ + d * t for t in np.linspace(-.20 if back else -.06, .07, 8)]
    v, q = merge([tube(sheath, np.linspace(.008, .013, 8), 8), ball(o_ + d * .080, .034, 14, 8, (1.25, .35, .38)), tube([o_ + d * .085, o_ + d * .115, o_ + d * .145 + (s_ * .010, 0, 0), o_ + d * .165 + (s_ * .026, 0, -.004)], (.008, .009, .011, .007), 8)]); piece("keris", v, q, wood, weights=w_); v, q = merge([tube([o_ + d * .092, o_ + d * .100], .012, 10), tube([sheath[0], sheath[1]], .0105, 8)]); piece("keris_gold", v, q, gold(), weights=w_)
def epaulettes(colour, bars=0):
    parts, bar = [], []; a = BONE["upperarm_l"]
    for k in (-1, 1):
        g = []
        for i, x in enumerate(np.linspace(.068, abs(a[0]) + .004, 7)):
            for y in np.linspace(-.021, .021, 4): h = body_tree.ray_cast(Vector((k * float(x), float(a[1] + y), 3)), Vector((0, 0, -1)))[0]; g.append((k * x, a[1] + y, (h.z if h else a[2]) + .006))
        g = np.array(g); m_ = g.reshape(7, 4, 3); m_[:, :, 2] = m_[:, :, 2].mean(1, keepdims=True) * .6 + m_[:, :, 2] * .4; parts.append((m_.reshape(-1, 3), grid_faces(7, 4))); bar += [tube(m_[i, [0, 1, 2, 3]] * (1, .8, 1) + (0, a[1] * .2, .003), .0028, 6) for i in range(4, 4 + bars)]; bar.append(ball(m_[1, 1:3].mean(0) + (0, 0, .003), .005, 8, 5))
    v, q = merge(parts); piece("epaulettes", v, q, material("epaulettes", colour), thick=.003); v, q = merge(bar); piece("epaulette_metal", v, q, gold())
def pin(side, wings=0):
    """Small invented badge on the chest."""
    x, z = side * UP * .082, .745 * H + .012; y = surface(x, z) - .004; p = np.array((x, y, z)); parts = [ball(p, .012, 14, 6, (1, .25, 1.15)), ball(p + (0, -.003, 0), .006, 5, 4, (1, .3, 1))]
    if wings: parts += [ball(p + (k * (.018 + .008 * i), .001 * i, .001 * i), .0085, 8, 5, (1.5, .2, .42)) for k in (-1, 1) for i in range(3)]
    v, q = merge(parts); piece("pin", v, q, gold())
def neck_loop(z_end, half, out=.010, x_end=0.):
    """Strap around the neck, over the collar, hanging to z_end in front."""
    lz = BONE["neck_01"]; back = [(np.sin(np.radians(a)) * .073, lz[1] + .012 + np.cos(np.radians(a)) * .070, lz[2] + .008 + .020 * np.cos(np.radians(a))) for a in np.linspace(-115, 115, 17)]; sides = []
    for k in (-1, 1): zs = np.linspace(lz[2] - .035, z_end, 14); xs = k * (half + (.066 - half) * np.linspace(1, 0, 14) ** .8); xs = xs + (k * x_end) * np.linspace(0, 1, 14); ys = np.array([surface(x, z) for x, z in zip(xs, zs)]); ys = np.where(np.isnan(ys), np.nanmin(ys), ys) - out; ys = np.minimum(ys, np.minimum.accumulate(ys) + .004 * np.arange(14)); sides.append(np.stack([xs, ys, zs], 1))
    L_ = np.concatenate([sides[0][::-1], back, sides[1]])
    for _ in range(4): L_[1:-1] = (L_[:-2] + 2 * L_[1:-1] + L_[2:]) / 4
    return L_
def id_card(strap="#22406a"):
    z = .70 * H; L_ = neck_loop(z, .006); v, q = ribbon(L_, .011, lambda i: np.cross(L_[min(i + 1, len(L_) - 1)] - L_[max(i - 1, 0)], (L_[i] - (0, .02, L_[i][2]))) + 1e-6); piece("lanyard", v, q, material("lanyard", strap), thick=.0015); y = min(surface(x, z - .05) for x in (-.02, 0, .02)) - .014; c = F.Cloth(.058, .088, "#f2f2ee", 256); c.ink(-(c.v - .070), "#22406a"); r = lambda x, y_, w, h: np.maximum(np.abs(c.u - x) - w / 2, np.abs(c.v - y_) - h / 2); c.ink(r(.029, .046, .024, .030), "#9fb0bd"); c.ink(np.hypot(c.u - .029, c.v - .050) - .006, "#5a4a42"); c.ink(np.maximum(np.hypot(c.u - .029, c.v - .030) - .011, .031 - c.v), "#5a4a42"); [c.ink(r(.029, q_, w, .003), "#4a4a4e") for q_, w in ((.022, .036), (.014, .026))]
    V_ = [(-.029, y, z - .095), (.029, y, z - .095), (.029, y, z - .007), (-.029, y, z - .007)]; piece("id_card", V_, [(0, 1, 2, 3)], material("id_card", cloth=c.done(0), rough=.35), [(0, 0), (1, 0), (1, 1), (0, 1)], thick=.0025, smooth=False)
def stethoscope():
    z = .70 * H; L_ = neck_loop(z, .058, .012); v, q = merge([tube(L_, .0042, 8)]); piece("stethoscope", v, q, material("stethoscope_tube", "#1c2230", 0, .4)); e, s_ = L_[0], L_[-1]; v, q = merge([ball(e + (0, -.004, -.018), .021, 20, 8, (1, .38, 1)), tube([s_, s_ + (-.012, -.002, -.05)], .0028, 6), tube([s_, s_ + (.014, -.002, -.05)], .0028, 6), ball(s_ + (-.012, -.002, -.053), .0055, 8, 6), ball(s_ + (.014, -.002, -.053), .0055, 8, 6)]); piece("stethoscope_metal", v, q, material("steel", "#c4c8cc", .9, .25))
def tuck():
    """Pull the part of the shirt below the belt close to the hips, as if tucked in."""
    hit = {i for q in me.polygons if q.material_index == MI["body"] and votes[root_dir(lid[q.loop_start])] == 4 for i in q.vertices}
    for i in hit:
        v = me.vertices[i].co; k = 1 - .085 * float(1 - step(v.z / H, .50, .595))
        if main_part[i] in (2, 4) and v.z < .60 * H: v.x *= k; y = AXIS(v.z); v.y = y + (v.y - y) * k
# ---------- Put it on ----------
for fn, k_ in C.get("wear", ()): globals()[fn](**k_); print("WEAR", fn)
if C.get("paint") in ("shirt", "camouflage"): tuck()
# Thighs under long cloths are removed, so they cannot poke through while walking.
if SKIRTS:
    z0, z1 = max(q[0] for q in SKIRTS), min(q[1] for q in SKIRTS); z0 = min(z0, .59 * H); low = max(z1 + .075 * H, .27 * H); bm = bmesh.new(); bm.from_mesh(me); gone = [q for q in bm.faces if all(v.co.z < z0 - .03 and v.co.z > low and main_part[v.index] in (2, 4) for v in q.verts)]; bmesh.ops.delete(bm, geom=gone, context="FACES"); bm.to_mesh(me); bm.free(); print("hidden faces removed", len(gone))
