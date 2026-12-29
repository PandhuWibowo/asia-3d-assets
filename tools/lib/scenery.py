"""Buildings and nature. Blender coordinates in metres: x = right, y = back, z = up; the front faces -Y.
A Model collects faces per material with UVs in metres. Parts carry a detail level: 0 is kept in every
LOD, 1 is dropped in _lod2, 2 exists only in the full model."""
from exporter import *
import tempfile
from contextlib import contextmanager
from mathutils import noise
TEXTURES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures"); TMP = tempfile.mkdtemp()
NOTES = {}  # how the surfaces of old buildings were painted (heritage.py)
FINE = os.environ.get("DETAIL") == "0"  # built as the source of a hero model: round letters, and whatever else a script adds for a close camera
# name: (texture set, metres per repeat, tint, options). white=True evens out the photo so the tint decides the colour.
SURFACES = {
    "planks": ("brown_planks_03", 2, "#ffffff", {}), "planks_old": ("weathered_planks", 2, "#ffffff", {}), "planks_warm": ("weathered_planks", 2, "#b98a5c", dict(white=True)), "timber": ("brown_planks_03", 2, "#8a5a36", dict(white=True)),
    "roof_tiles": ("clay_roof_tiles_02", 3.4, "#d8b9a6", {}), "roof_metal": ("corrugated_iron_02", 1.8, "#ffffff", {}), "roof_rusty": ("rusty_corrugated_iron", 1.8, "#ffffff", {}), "shutter": ("corrugated_iron_02", 1.6, "#9aa3a5", dict(white=True)),
    "plaster_worn": ("worn_plaster_wall", 3, "#d3ccbc", dict(white=True)), "concrete": ("concrete_floor_worn_001", 2.5, "#a19d95", dict(white=True)), "wall": ("concrete_floor_worn_001", 2.5, "#e6dcc4", dict(white=True)), "wall_b": ("concrete_floor_worn_001", 2.5, "#7fa69a", dict(white=True)), "wall_white": ("concrete_floor_worn_001", 2.5, "#eceae3", dict(white=True)),
    "floor_tiles": ("concrete_pavement_02", 1.8, "#e2d6c6", dict(white=True)), "bamboo": ("bamboo_wall", 2, "#ffffff", {}), "thatch": ("thatch_roof_angled", 1.8, "#c2ab8c", dict(white=True)), "brick": ("red_laterite_soil_stones", 2, "#a65a40", dict(white=True)),
    "bark": ("bark_brown_02", 1.6, "#e8ddd0", {}), "palm_bark": ("palm_tree_bark", 1.2, "#d6ccbf", {}), "rock": ("brown_mud_03", 3, "#8f8b84", dict(white=True)), "mud": ("brown_mud_03", 3, "#ffffff", {}), "grass_ground": ("aerial_grass_rock", 4, "#a9b58c", {}),
}
PLAIN = {
    "window_glass": ("#1d2a30", 0, .06, {}), "frame": ("#6b4528", 0, .5, {}), "frame_white": ("#e4e2da", 0, .45, {}), "metal": ("#8d9094", 1, .4, {}), "metal_dark": ("#34363a", .8, .5, {}), "gold_dome": ("#b68d3a", 1, .3, {}), "dome_green": ("#2c7a55", .2, .35, {}),
    "white_plastic": ("#e3e3df", 0, .5, {}), "tank_orange": ("#d9702a", 0, .5, {}), "tarp_blue": ("#2a62a8", 0, .6, {}), "tarp_orange": ("#d8742c", 0, .6, {}), "cloth_red": ("#a52a26", 0, .85, {}), "sign_text": ("#f3efe2", 0, .5, {}), "sign_board": ("#1f5b45", 0, .45, {}),
    "bulb": ("#ffdf9e", 0, .3, dict(glow=2.5)), "water": ("#40483c", 0, .04, {}), "bamboo_green": ("#7f9140", 0, .45, {}), "coconut": ("#8f9a3e", 0, .5, {}), "banana_stem": ("#77834a", 0, .6, {}), "banana_fruit": ("#a9b03c", 0, .5, {}), "banana_flower": ("#5a1f36", 0, .55, {}),
}
TWO_LAYERS = ("rice_green", "rice_ripe", "leaf_grass")
def pixels(im): w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(h, w, 4)
def picture(name, rgba, alpha=False, data=False):
    h, w = rgba.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=alpha)
    if data: im.colorspace_settings.name = "Non-Color"
    if alpha: im.alpha_mode = "CHANNEL_PACKED"
    q = np.ones((h, w, 4), np.float32); q[..., :rgba.shape[2]] = np.clip(rgba, 0, 1); im.pixels.foreach_set(q.ravel()); im.filepath_raw = f"{TMP}/{name}.{'png' if alpha else 'jpg'}"; im.file_format = "PNG" if alpha else "JPEG"; im.save(); return im
def link_color(m, image, tint, cutoff=None):
    N = m.node_tree; b = N.nodes["Principled BSDF"]; t = N.nodes.new("ShaderNodeTexImage"); t.image = image; x = N.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*to_linear(tint), 1); N.links.new(t.outputs[0], x.inputs[6]); N.links.new(x.outputs[2], b.inputs["Base Color"])
    if cutoff: g = N.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = cutoff; N.links.new(t.outputs[1], g.inputs[0]); N.links.new(g.outputs[0], b.inputs["Alpha"])
    return b
def surface(name):
    m = bpy.data.materials.get(name)
    if m: return m
    if name in PLAIN: MATERIALS[name] = PLAIN[name]; m = material(name); m.use_backface_culling = True; return m
    if name in FOLIAGE:
        make, tint, cutoff, rough = FOLIAGE[name]; m = bpy.data.materials.new(name); m.use_nodes = True; b = link_color(m, picture(name, make(), alpha=cutoff is not None), tint, cutoff); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .5 if name.startswith("glass") else .15; m.use_backface_culling = name in TWO_LAYERS; return m
    base, _, tint, opt = SURFACES[name]; m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; im = bpy.data.images.load(f"{TEXTURES}/{base}_color.jpg", check_existing=True)
    if opt.get("white"):
        p = pixels(im)[..., :3]; im = bpy.data.images.get(base + "_even") or picture(base + "_even", .8 + (p / p.mean((0, 1)) - 1).mean(2, keepdims=True) * .34 + (p - p.mean((0, 1))) * .1)
    b = link_color(m, im, tint); N = m.node_tree; a, n = N.nodes.new("ShaderNodeTexImage"), N.nodes.new("ShaderNodeTexImage"); a.image, n.image = (bpy.data.images.load(f"{TEXTURES}/{base}_{k}.jpg", check_existing=True) for k in ("arm", "normal"))
    for i in (a, n): i.image.colorspace_settings.name = "Non-Color"
    s, q = N.nodes.new("ShaderNodeSeparateColor"), N.nodes.new("ShaderNodeNormalMap"); N.links.new(a.outputs[0], s.inputs[0]); N.links.new(s.outputs[1], b.inputs["Roughness"]); N.links.new(s.outputs[2], b.inputs["Metallic"]); N.links.new(n.outputs[0], q.inputs[1]); N.links.new(q.outputs[0], b.inputs["Normal"]); return m

class Model:
    def __init__(self, level=0): self.level, self.M, self.parts, self.rng = level, Matrix(), {}, np.random.default_rng(7)
    @contextmanager
    def at(self, x=0, y=0, z=0, turn=0, tilt=0, roll=0):
        """Work in a moved frame; turn is around z, tilt around x, roll around y (degrees)."""
        old = self.M; r = math.radians; self.M = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(r(turn), 4, "Z") @ Matrix.Rotation(r(tilt), 4, "X") @ Matrix.Rotation(r(roll), 4, "Y"); yield self; self.M = old
    def mesh(self, mat, V, F, UV, detail=0, normals=None, smooth=False):
        """UV: one per vertex, in metres (or 0..1 for foliage)."""
        if detail > max(0, 2 - self.level): return
        p = self.parts.setdefault(mat, dict(v=[], f=[], uv=[], n=[], s=[], count=0)); V = np.array(V, float); R = np.array(self.M)
        p["v"].append(V @ R[:3, :3].T + R[:3, 3]); p["f"] += [tuple(int(i) + p["count"] for i in f) for f in F]; p["uv"].append(np.array(UV, float)); p["s"] += [smooth] * len(F); p["count"] += len(V)
        p["n"].append(np.zeros((len(V), 3)) if normals is None else np.array(normals, float) @ R[:3, :3].T)
    def quad(self, mat, a, b, c, d, detail=0):
        """a-b is the lower edge, d-c the upper one (counter-clockwise from outside); v follows the slope."""
        P_ = np.array([a, b, c, d], float); u = P_[1] - P_[0]; u /= np.linalg.norm(u) or 1; n = np.cross(u, P_[3] - P_[0]); n /= np.linalg.norm(n) or 1; w = np.cross(n, u); o = P_[0]; self.mesh(mat, P_, [(0, 1, 2, 3)] if np.linalg.norm(P_[2] - P_[3]) > 1e-6 else [(0, 1, 2)], [((p - o) @ u + o @ u, (p - o) @ w + o @ w) for p in P_], detail)
    def box(self, mat, c, size, detail=0, along="z", skip=""):
        """c = centre; along = grain direction; skip = faces left out, from 'x X y Y z Z' (lower/upper side)."""
        x, y, z = c; a, b, h = (s / 2 for s in size); C = [(x + i * a, y + j * b, z + k * h) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; g = "xyz".index(along)
        for key, idx, ax in (("x", (2, 0, 1, 3), 0), ("X", (4, 6, 7, 5), 0), ("y", (0, 4, 5, 1), 1), ("Y", (6, 2, 3, 7), 1), ("z", (2, 6, 4, 0), 2), ("Z", (1, 5, 7, 3), 2)):
            if key in skip: continue
            V = [C[i] for i in idx]; o = [i for i in range(3) if i != ax]; v = g if g in o else o[1]; u = [i for i in o if i != v][0]; self.mesh(mat, V, [(0, 1, 2, 3)], [(p[u], p[v]) for p in V], detail)
    def beam(self, mat, a, b, w, h=None, detail=0):
        """Rectangular bar from a to b."""
        a, b = Vector(a), Vector(b); d = b - a; old = self.M; self.M = old @ Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); self.box(mat, (0, 0, 0), (w, h or w, d.length), detail); self.M = old
    def tube(self, mat, pts, r, seg=10, detail=0, caps=True, uv=1.0):
        pts = [Vector(p) for p in pts]; r = np.full(len(pts), float(r)) if np.isscalar(r) else np.array(r, float); up = None; V, UV, F, NO = [], [], [], []; l = 0; seg = max(4, seg >> self.level)
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); up = d.orthogonal().normalized() if up is None else (up - d * up.dot(d)).normalized(); s = d.cross(up); l += (p - pts[i - 1]).length if i else 0
            for j in range(seg + 1): t = 2 * math.pi * j / seg; n = up * math.cos(t) + s * math.sin(t); V.append(p + n * r[i]); NO.append(n); UV.append((j / seg * max(1, round(2 * math.pi * r.max() / uv)) * uv, l))
        k = seg + 1; F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(pts) - 1) for j in range(seg)]; self.mesh(mat, V, F, UV, detail, NO, True)
        if caps:
            for i, o in ((0, -1), (len(pts) - 1, 1)):
                if r[i] > 1e-4: q = V[i * k:i * k + seg]; q = q if o > 0 else q[::-1]; self.mesh(mat, q, [range(seg)], [(v.x, v.y) for v in q], detail)
    def lathe(self, mat, line, seg=32, detail=0):
        """line = [(radius, z)] from bottom to top around the local z axis."""
        seg = max(8 if self.level < 3 else 5, seg >> self.level); L = np.array(line, float); T = np.gradient(L, axis=0); V, UV, NO = [], [], []; k = seg + 1
        for (r, z), (dr, dz) in zip(L, T):
            q = math.hypot(dr, dz) or 1
            for j in range(k): t = 2 * math.pi * j / seg; V.append((r * math.cos(t), r * math.sin(t), z)); NO.append((dz / q * math.cos(t), dz / q * math.sin(t), -dr / q)); UV.append((j / seg * 6.28 * L[:, 0].max(), z))
        self.mesh(mat, V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(L) - 1) for j in range(seg)], UV, detail, NO, True)
    def wall(self, mat, width, height, holes=(), thick=.15, z=0, detail=0, ends=False):
        """Wall along local x from 0 to width, outside facing -y; holes = [(x0, z0, x1, z1)] sorted by x."""
        x = 0; b = lambda x0, x1, z0, z1: x1 - x0 > 1e-4 and z1 - z0 > 1e-4 and self.box(mat, ((x0 + x1) / 2, thick / 2, z + (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), detail, skip="" if ends else ("x" if x0 < 1e-4 else "") + ("X" if x1 > width - 1e-4 else ""))  # the neighbouring wall covers the ends
        for x0, z0, x1, z1 in holes: b(x, x0, 0, height); b(x0, x1, 0, z0); b(x0, x1, z1, height); x = x1
        b(x, width, 0, height)
    def window(self, x0, z0, x1, z1, frame="frame", bars=2, sill="concrete", louvre=False):
        w, h = x1 - x0, z1 - z0; t = .06; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for q in ((x0 + t / 2, cz, t, h), (x1 - t / 2, cz, t, h)): self.box(frame, (q[0], .06, q[1]), (q[2], .1, q[3]), 1)
        for q in (z0 + t / 2, z1 - t / 2): self.box(frame, (cx, .06, q), (w, .096, t), 1, "x")  # a little thinner than the uprights: two surfaces on one spot flicker
        for i in range(1, bars): self.box(frame, (x0 + w * i / bars, .06, cz), (t, .07, h), 1)
        self.quad("window_glass", (x0, .09, z0), (x1, .09, z0), (x1, .09, z1), (x0, .09, z1))
        if louvre: [self.box(frame, (cx, .05, z), (w - t, .05, .018), 2) for z in np.arange(z0 + .12, z1 - .08, .075)]
        if sill: self.box(sill, (cx, -.03, z0 - .027), (w + .16, .22, .06), 1)
    def door(self, x0, x1, h, frame="frame", leaf="timber", leaves=2, z=0):
        w = x1 - x0; self.box(frame, (x0 + .04, .06, z + h / 2), (.08, .14, h)); self.box(frame, (x1 - .04, .06, z + h / 2), (.08, .14, h)); self.box(frame, ((x0 + x1) / 2, .06, z + h - .04), (w, .14, .08), along="x")
        for i in range(leaves):
            l = (w - .16) / leaves; c = x0 + .08 + l * (i + .5); self.box(leaf, (c, .09, z + h / 2 - .04), (l - .012, .045, h - .09)); s = 1 if i == 0 else -1
            for q in (.28, .72): self.box(leaf, (c, .062, z + h * q - .03), (l - .22, .03, h * .34), 2)
            self.box("metal", (c + s * (l / 2 - .07), .05, z + 1.02), (.025, .05, .14), 1)
    def hip_roof(self, mat, w, d, z, rise, ridge, over=0, thick=.07, trim="timber", caps=True):
        """Hip roof around the local origin; ridge = ridge length along x (0 makes a pyramid)."""
        a, b, r = w / 2 + over, d / 2 + over, ridge / 2; k = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; L, R = (-r, 0, z + rise), (r, 0, z + rise); S = [(k[0], k[1], R, L), (k[1], k[2], R, R), (k[2], k[3], L, R), (k[3], k[0], L, L)]
        for q in S: self.quad(mat, *q); self.quad("timber", *[(p[0], p[1], p[2] - thick) for p in (q[1], q[0], q[3], q[2])]) if q[2] != q[3] else self.mesh("timber", [(p[0], p[1], p[2] - thick) for p in (q[1], q[0], q[2])], [(0, 1, 2)], [(0, 0), (d, 0), (d / 2, 3)])
        for i in range(4): p, q = k[i], k[(i + 1) % 4]; self.beam(trim, (*p[:2], z - thick / 2 - .02), (*q[:2], z - thick / 2 - .02), .05, .15)
        if caps:
            for p, q in ((k[0], L), (k[1], R), (k[2], R), (k[3], L), (L, R)):
                if (Vector(p) - Vector(q)).length > .05: self.tube(mat, [p, q], .085, 8, 1)
    def text(self, mat, words, size, y=0, z=0, x=0, depth=.012, detail=1):
        if detail > 2 - self.level: return
        c = bpy.data.curves.new("t", "FONT"); c.body = words; c.size = size; c.extrude = depth; c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 14 if FINE else 2; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = [(x + v.co.x, y - v.co.z, z + v.co.y) for v in me.vertices]; self.mesh(mat, V, [tuple(p.vertices) for p in me.polygons], [(v[0], v[2]) for v in V], detail); bpy.data.objects.remove(o)
    def cards(self, mat, centres, size, out=None, up=None, cross=1, center=None, jitter=.35):
        """Leaf cards; the shading normals point away from `center`, which keeps the crown soft."""
        V, F, UV, NO = [], [], [], []; rng = self.rng; center = np.zeros(3) if center is None else np.array(center, float)
        for i, c in enumerate(np.array(centres, float)):
            s = size * rng.uniform(.75, 1.2); away = c - center; away = away / (np.linalg.norm(away) or 1)
            for k in range(cross):
                n = away + rng.normal(0, jitter, 3) if out is None else np.array(out[i]) + rng.normal(0, jitter, 3); n /= np.linalg.norm(n); n = n if n @ away > 0 else -n; a = np.cross((0, 0, 1), n); a = a / np.linalg.norm(a) if np.linalg.norm(a) > .05 else np.array([1., 0, 0]); t = rng.uniform(-.7, .7) if up is None else 0; b = np.cross(n, a); a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t); j = len(V)
                V += [c - a * s / 2 - b * s / 2, c + a * s / 2 - b * s / 2, c + a * s / 2 + b * s / 2, c - a * s / 2 + b * s / 2]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; F.append((j, j + 1, j + 2, j + 3)); q = away + n * .5 + np.array([0, 0, .35]); NO += [q / np.linalg.norm(q)] * 4
        self.mesh(mat, V, F, UV, 0, NO, True)
    def blades(self, mat, V, F, UV, NO):
        """Upright plants with skyward normals: each face is stored twice, because engines flip the normal on back faces."""
        V = np.array(V, float); n = len(V); q = np.zeros_like(V)
        for f in F: f = list(f); w = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); q[f] = w / (np.linalg.norm(w) or 1)
        self.mesh(mat, np.r_[V, V - q * .0015], [tuple(f) for f in F] + [tuple(n + i for i in reversed(f)) for f in F], np.r_[np.array(UV), np.array(UV)], 0, np.r_[np.array(NO, float), np.array(NO, float)], True)
    def finish(self, name):
        V, F, UV, NO, S, MI = [], [], [], [], [], []; me = bpy.data.meshes.new(name); n = 0
        for i, (mat, p) in enumerate(self.parts.items()):
            me.materials.append(surface(mat)); k = SURFACES[mat][1] if mat in SURFACES else 1; V.append(np.concatenate(p["v"])); UV.append(np.concatenate(p["uv"]) / k); NO.append(np.concatenate(p["n"])); F += [tuple(a + n for a in f) for f in p["f"]]; S += p["s"]; MI += [i] * len(p["f"]); n += p["count"]
        V, UV, NO = map(np.concatenate, (V, UV, NO)); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", S); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", UV[vi].astype(np.float32).ravel()); me.update()
        flat = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", flat); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); f = np.repeat(flat.reshape(-1, 3), lt, 0); q = NO[vi]; me.normals_split_custom_set(np.where(np.linalg.norm(q, axis=1, keepdims=True) > .1, q, f).tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# ---------- Leaf pictures, painted here ----------
def paint_leaves(leaves, size=512, back=(.26, .38, .11)):
    """leaves = [(x, y, angle, length, width, colour)] in 0..1; later leaves lie on top."""
    im = np.zeros((size, size, 4), np.float32); im[..., :3] = back; Y, X = np.mgrid[0:size, 0:size] / size
    for x, y, a, l, w, c in leaves:
        r = l * 1.05; x0, x1, y0, y1 = (int(np.clip(v * size, 0, size)) for v in (x - r, x + r, y - r, y + r)); q = np.s_[y0:y1, x0:x1]; dx, dy = X[q] - x, Y[q] - y; t = (dx * math.cos(a) + dy * math.sin(a)) / l; s = (-dx * math.sin(a) + dy * math.cos(a)) / w; edge = np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .8; k = (np.abs(s) < edge) & (t > 0) & (t < 1)
        shade = .8 + .22 * np.sign(s) * np.minimum(np.abs(s) * 3, 1) * .6 + .18 * t - .1 * np.cos((t * 9 - np.abs(s) * 1.4) * 2 * np.pi) * .4; rib = np.abs(s) < .07; col = np.array(c)[None, None] * shade[..., None]; col = np.where(rib[..., None], col * 1.3 + .04, col); under = (np.abs(s) < edge + .25) & (t > -.03) & (t < 1.03) & ~k; im[q][under, :3] *= .72; im[q][k, :3] = col[k]; im[q][k, 3] = 1
    return im
def sprig(n, length, width, spread, colour, droop=0, seed=1):
    rng = np.random.default_rng(seed); L = []
    for i in range(n):
        a = rng.uniform(0, 2 * np.pi); r = spread * rng.uniform(0, 1) ** .6 * .5; x, y = .5 + r * math.cos(a), .5 + r * math.sin(a); d = a + rng.normal(0, .7); d = d if not droop else -np.pi / 2 + rng.normal(0, .75); L.append((x, y, d, length * rng.uniform(.7, 1.1), width * rng.uniform(.8, 1.1), np.array(colour) * rng.uniform(.65, 1.25) * (.7 + .3 * i / n) * np.array([rng.uniform(.85, 1.2), 1, 1])))
    return paint_leaves(L)
def strip(base, tip, ribs=0, dry=0.):
    """Blade texture: u across, v from base to tip."""
    v, u = np.mgrid[0:256, 0:64] / np.array([256, 64])[:, None, None]; g = np.random.default_rng(3).normal(0, .05, (1, 64, 1)); c = np.array(base) * (1 - v[..., None]) + np.array(tip) * v[..., None]; c = c * (1 + g) * (1 - .25 * np.abs(u - .5)[..., None]) * (1 + .1 * np.sin(u * ribs * 6.28)[..., None]); c[np.abs(u - .5) < .05] *= 1.25; k = np.clip((v - .85) / .15, 0, 1)[..., None] * dry; return c * (1 - k) + np.array([.55, .42, .2]) * k
def banana_leaf():
    h, w = 1024, 512; v, u = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; s = np.abs(u - .5) * 2; rng = np.random.default_rng(5); vein = np.sin((v * 46 - s * 1.6) * 6.28); c = np.array([.25, .4, .1]) * (1 + .07 * vein + .1 * np.sin(v * 9 + s * 2))[..., None]; c = c * (1 - .16 * s[..., None]); rib = np.clip(1 - s / .045, 0, 1)[..., None]; c = c * (1 - rib) + np.array([.55, .62, .3]) * rib; dry = np.clip((s - .9) / .1, 0, 1)[..., None] * .7; c = c * (1 - dry) + np.array([.42, .3, .13]) * dry; a = np.ones((h, w))
    for side in (0, 1):
        for q in rng.uniform(.08, .97, 13): depth = rng.uniform(.25, .92); gap = rng.uniform(.002, .009); a[((u > .5) == side) & (s > 1 - depth) & (np.abs(v - q - s * .035) < gap * (s - 1 + depth) / depth)] = 0
    a[s > np.minimum(1, np.sin(np.pi * np.clip(v * .96 + .035, 0, 1)) ** .42)] = 0; return np.dstack([c, a])
def rice_card(ripe):
    rng = np.random.default_rng(9); L = []
    for i in range(80): x = .5 + rng.normal(0, .06); a = np.pi / 2 + (x - .5) * 3 + rng.normal(0, .2); L.append((x, 0, a, rng.uniform(.55, .98), .013, np.array([.3, .42, .1] if not ripe else [.5, .48, .2]) * rng.uniform(.7, 1.25)))
    if ripe:
        for i in range(16):
            x, y, a = .5 + rng.normal(0, .06), 0, np.pi / 2 + rng.normal(0, .22); l = rng.uniform(.6, .85); X, Y = x + l * math.cos(a), l * math.sin(a); s = 1 if a < np.pi / 2 else -1
            for k in range(17): t = k / 16; L.append((X + s * t * .13 + rng.normal(0, .004), Y + .05 * math.sin(t * 2) - .17 * t * t, -np.pi / 2 + s * .6 + rng.normal(0, .4), .034, .009, np.array([.64, .51, .25]) * rng.uniform(.8, 1.2)))
    return paint_leaves(L, 512, (.35, .4, .13))
# name: (picture, tint, alpha cutoff, roughness)
FOLIAGE = {
    "leaf_palm": (lambda: strip((.2, .3, .08), (.33, .43, .13), 2, .5), "#ffffff", None, .5), "leaf_banana": (banana_leaf, "#ffffff", .5, .42), "leaf_grass": (lambda: strip((.2, .27, .08), (.42, .5, .17), 2, .6), "#ffffff", None, .7),
    "leaf_round": (lambda: sprig(95, .17, .04, .82, (.31, .46, .13)), "#ffffff", .45, .55), "leaf_fine": (lambda: sprig(330, .075, .02, .92, (.35, .5, .16), seed=2), "#ffffff", .45, .6), "leaf_bamboo": (lambda: sprig(85, .27, .02, .8, (.42, .52, .18), 1, 3), "#ffffff", .45, .5),
    "rice_green": (lambda: rice_card(False), "#ffffff", .4, .7), "rice_ripe": (lambda: rice_card(True), "#ffffff", .4, .7),
}

def hide_backs(names):
    """Cycles ignores backface culling, so make back faces transparent for the photos."""
    for m in filter(None, map(bpy.data.materials.get, names)):
        N = m.node_tree; a = N.nodes["Principled BSDF"].inputs["Alpha"]; g, s = N.nodes.new("ShaderNodeNewGeometry"), N.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.use_clamp = True; s.inputs[0].default_value = 1
        if a.links: N.links.new(a.links[0].from_socket, s.inputs[0])
        N.links.new(g.outputs["Backfacing"], s.inputs[1]); N.links.new(s.outputs[0], a)
def outdoors(large, res=(1200, 800)):
    """Sun and sky, for things that stand outside."""
    if FAST: res = (640, 440)
    hide_backs(TWO_LAYERS)
    c = studio(large, res, 40); sc = bpy.context.scene; sc.cycles.samples = 24 if FAST else 48; sc.cycles.transparent_max_bounces = 64; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.exposure = .1
    for o in [o for o in sc.objects if o.name.startswith("_l")]: bpy.data.objects.remove(o)
    N = sc.world.node_tree; N.nodes.clear(); out, bg, sky, ramp, co, sep = (N.nodes.new(x) for x in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeValToRGB", "ShaderNodeMapRange", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ")); N.links.new(co.outputs["Generated"], sep.inputs[0]); N.links.new(sep.outputs[2], ramp.inputs[0]); ramp.inputs[1].default_value = -.1; ramp.inputs[2].default_value = .8; N.links.new(ramp.outputs[0], sky.inputs[0]); sky.color_ramp.elements[0].color = (.72, .76, .78, 1); sky.color_ramp.elements[1].color = (.2, .38, .66, 1); N.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85; N.links.new(bg.outputs[0], out.inputs[0])
    L = bpy.data.lights.new("_sun", "SUN"); L.energy = 4; L.angle = .02; L.color = (1, .94, .84); o = bpy.data.objects.new("_sun", L); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o); c.data.lens = 50; c.data.clip_end = large * 60; c.data.clip_start = large * .01; f = bpy.data.objects["_floor"].data.materials[0].node_tree.nodes["Principled BSDF"]; f.inputs["Base Color"].default_value = (.3, .28, .25, 1); f.inputs["Roughness"].default_value = 1; return c
def export_scenery(name, make, info, views=((32, 9), (205, 12)), zoom=1.0, indoor=False, exposure=None, one_sided=(), ground=None):
    """make(model) adds the parts; it runs again for every LOD. NOPHOTO=1 keeps the pictures that are already there."""
    folder = f"{sys_assets()}/{info['category']}/{name}"; os.makedirs(folder, exist_ok=True); counts = []; first = None
    for level in range(1 if FAST else 3):
        m = Model(level); make(m); o = m.finish(name); counts.append(triangles(o)); suffix = f"_lod{level}" if level else ""; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{suffix}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_vertex_color="NONE")
        if level: bpy.data.objects.remove(o)
        else: first = o
        if not level: o.name = o.data.name = "_full"
    first.name = name; v = np.empty(len(first.data.vertices) * 3); first.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); d = hi - lo; info = dict(name=name, **info, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[0], **{f"triangles_lod{i}": c for i, c in enumerate(counts) if i}, parts=[name], material=[m.name for m in first.data.materials], **(dict(aged=NOTES) if FINE and NOTES else {}))
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); B = float(np.linalg.norm(d)); k = studio(B * .88, resample=40) if indoor else outdoors(B)
    hide_backs(one_sided)
    if ground is not None: bpy.data.objects["_floor"].location.z = ground
    if exposure is not None: bpy.context.scene.view_settings.exposure = exposure
    for i, f in enumerate(() if os.environ.get("NOPHOTO") else views): photo(k, f"{folder}/preview{'_%d' % i if i else ''}.png", f, (lo + hi) / 2 * np.array([1, 1, .96]), max(B * 2.3 / zoom, float(d[2]) * 3.6) if indoor else max(B * 1.62, float(d[2]) * 2.4) / zoom)
    print("ASSETS", name, counts, info["size_m"])
def sys_assets():
    import sys; return sys.argv[sys.argv.index("--") + 1]
