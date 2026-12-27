"""Modelling tools for buildings and bridges. Plain Blender coordinates in metres: x = right, y = back, z = up,
so the front (-Y) becomes +Z in glTF like every other asset. Each asset is a function build(b) that is run once
per level of detail; b.pick(high, medium, low) chooses how much to model."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *; from exporter import *
FINE = os.environ.get("DETAIL") == "0"  # built as the source of a hero model

# name: (sRGB colour, metallic, roughness, texture kind, metres covered by one texture repeat)
SURFACES = {
    "marble_blocks": ("#d9d3c7", 0, .55, "blocks", 6), "marble_white": ("#dedad0", 0, .5, "blocks", 9), "plaster_white": ("#efede7", 0, .75, "stain", 12),
    "concrete": ("#a8a294", 0, .85, "stain", 10), "roof_slab": ("#cbc4b4", 0, .85, "stain", 24), "shingles": ("#332c29", 0, .8, "shingles", 4),
    "stone_dark": ("#55524d", 0, .8, "blocks", 5), "paving_red": ("#a4563f", 0, .8, "paving", 4), "paving_grey": ("#9b968b", 0, .85, "paving", 6),
    "paint_red": ("#a82c1b", 0, .6, "stain", 14), "paint_teal": ("#25857f", 0, .6, "stain", 14), "asphalt": ("#3c3d3f", 0, .92, "stain", 9),
    "window_glass": ("#1a232a", .1, .16, None, 1), "recess": ("#25221f", 0, .9, None, 1), "wood_dark": ("#3a2a21", 0, .7, None, 1), "line_white": ("#e6e4dc", 0, .7, None, 1),
    "gold_leaf": ("#d9a02c", .85, .32, None, 1), "steel_bright": ("#b9bdc0", .9, .35, None, 1), "dome_white": ("#e6e3da", .05, .42, "stain", 30), "bronze": ("#6a5230", .7, .45, None, 1),
    "paint_white": ("#e9e8e3", 0, .6, "stain", 18), "roof_sheet": ("#d8d8d2", .1, .55, "blocks", 12), "steel_white": ("#dcdedd", .2, .5, None, 1), "steel_dark": ("#3a3e42", .5, .5, None, 1), "cladding_light": ("#dfe0df", .1, .5, "blocks", 14), "cladding_grey": ("#9a9ea1", .15, .5, "blocks", 14),
    "cladding_brown": ("#8b5f45", .1, .6, "blocks", 10), "seat_red": ("#b3242a", 0, .6, "paving", 6), "seat_white": ("#d5d6d4", 0, .6, "paving", 6), "grass_pitch": ("#4f8a3a", 0, .95, "stain", 20), "track_red": ("#9b4d3a", 0, .9, "stain", 16), "glass_blue": ("#22323f", .1, .12, None, 1),
    "wood_warm": ("#a9713f", 0, .65, "stain", 5), "wall_cream": ("#e4d8c0", 0, .8, "stain", 9), "tiles_grey": ("#5d5f63", 0, .8, "shingles", 4), "tiles_red": ("#a5523a", 0, .8, "shingles", 4), "sign_magenta": ("#c4167f", 0, .5, None, 1), "sign_blue": ("#1d5fae", 0, .5, None, 1), "sign_white": ("#f2f2ee", 0, .5, None, 1),
    "castle_white": ("#e6e6e2", 0, .7, "stain", 16), "glass_green": ("#2f5a52", .1, .12, None, 1), "led_blue": ("#c9e2ff", 0, .3, None, 1), "tent_cream": ("#d9cbb0", 0, .8, "stain", 8), "stone_grey": ("#8b8f93", .05, .6, "blocks", 5), "stone_tan": ("#cbb096", 0, .7, "blocks", 5), "stone_brown": ("#8a6a4f", 0, .7, "blocks", 5), "gold_trim": ("#b08a4e", .5, .4, None, 1),
    "paint_yellow": ("#e2b21c", 0, .6, None, 1), "paint_green": ("#2f7d4a", 0, .6, "stain", 10), "lamp_red": ("#e5261c", 0, .4, None, 1), "lamp_amber": ("#f0a11a", 0, .4, None, 1), "lamp_green": ("#19b765", 0, .4, None, 1), "hedge": ("#3e6b2c", 0, 1, "stain", 3), "pot_clay": ("#b2603c", 0, .85, None, 1), "soil": ("#3a2a1e", 0, 1, None, 1),
}
# Interiors: how brightly a material shines by itself, and how much of the light a clear material blocks.
GLOW, CLEAR = {}, {}
def noise(size, power, seed):
    """Smooth noise that tiles, scaled to -1..1."""
    r = np.random.default_rng(seed); f = np.hypot(*np.meshgrid(np.fft.fftfreq(size), np.fft.fftfreq(size))); f[0, 0] = 1; q = np.fft.ifft2(np.fft.fft2(r.standard_normal((size, size))) / f ** power).real; q -= q.mean(); return q / np.abs(q).max()
def texture(kind, colour, seed, size=512):
    c = np.array([int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]); g = 1 + .10 * noise(size, 1.3, seed) + .03 * noise(size, .3, seed + 1); y, x = np.mgrid[0:size, 0:size]; r = np.random.default_rng(seed)
    if kind != "stain":
        rows, cols, joint, vary, dark = dict(blocks=(8, 4, 2, .045, .86), shingles=(16, 20, 2, .16, .55), paving=(8, 8, 3, .09, .78))[kind]
        h = size // rows; w = size / cols; row = y // h; shift = (row % 2) * (w / 2 if kind != "paving" else 0); col = ((x + shift) // w).astype(int) % cols; g = g * (1 + vary * (r.random((rows, cols)) * 2 - 1))[row, col]; seam = (y % h < joint) | ((x + shift) % w < joint * (.5 if kind == "shingles" else 1)); g = np.where(seam, g * dark, g)
        if kind == "shingles": g *= .82 + .3 * (y % h) / h
    img = bpy.data.images.new(kind + "_" + colour[1:], size, size); px = np.ones((size, size, 4), np.float32); px[..., :3] = np.clip(c * g[..., None], 0, 1); img.pixels.foreach_set(px.ravel()); img.pack(); return img
def surface(n):
    m = bpy.data.materials.get(n)
    if m: return m
    colour, metal, rough, kind, _ = SURFACES[n]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*to_linear(colour), 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if n in GLOW: b.inputs["Emission Color"].default_value = (*to_linear(colour), 1); b.inputs["Emission Strength"].default_value = GLOW[n]
    if n in CLEAR: b.inputs["Alpha"].default_value = CLEAR[n]; m.surface_render_method = "BLENDED"
    if kind: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = texture(kind, colour, sum(map(ord, n))); m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m

class Build:
    def __init__(self, level): self.level = level; self.data = {}; self.part = "main"; self.matrix = Matrix.Identity(4)
    def pick(self, *q): return q[min(self.level, len(q) - 1)]
    def place(self, x=0, y=0, z=0, turn=0): self.matrix = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    def _add(self, mat, points, faces, smooth):
        V, F, U, S = self.data.setdefault(self.part, {}).setdefault(mat, ([], [], [], [])); k = len(V); p = [self.matrix @ Vector(q) for q in points]; V += p; tile = SURFACES[mat][4]
        for f in faces:
            f = [i for j, i in enumerate(f) if (p[i] - p[f[j - 1]]).length > 1e-5]
            if len(f) < 3: continue
            n = Vector((0, 0, 0))
            for i, a in enumerate(f): n += p[a].cross(p[f[(i + 1) % len(f)]])
            if n.length < 1e-9: continue
            n.normalize(); t = Vector((0, 0, 1)).cross(n); t = t.normalized() if t.length > .05 else Vector((1, 0, 0)); w = n.cross(t); F.append([k + i for i in f]); U += [(p[i].dot(t) / tile, p[i].dot(w) / tile) for i in f]; S.append(smooth)
    def face(self, mat, *points): self._add(mat, points, [range(len(points))], False)
    def box(self, mat, x0, x1, y0, y1, z0, z1, bottom=False):
        self.rings(mat, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)], bottom=bottom)
    def rings(self, mat, rings, top=True, bottom=False, smooth=False):
        """Skin between closed outlines with equal point counts, listed upwards, each counter-clockwise from above."""
        n = len(rings[0]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]; self._add(mat, [p for r in rings for p in r], f, smooth)
        if top: self.face(mat, *rings[-1])
        if bottom: self.face(mat, *rings[0][::-1])
    def rects(self, mat, levels, **k):
        """Skin through rectangles (x0, x1, y0, y1, z)."""
        self.rings(mat, [[(a, c, z), (b, c, z), (b, d, z), (a, d, z)] for a, b, c, d, z in levels], **k)
    def lathe(self, mat, line, x=0, y=0, seg=32, smooth=True, turn=0, **k):
        """Round or many-sided shape from [(radius, z)], listed upwards."""
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + math.radians(turn); self.rings(mat, [[(x + r * math.cos(t), y + r * math.sin(t), z) for t in a] for r, z in line], smooth=smooth, **k)
    def rod(self, mat, a, b, r, seg=6):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); self.rings(mat, [[c + (u * math.cos(t) + w * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)] for c in (a, b)], smooth=True)
    def hip_roof(self, mat, x0, x1, y0, y1, z0, z1, over, flare=.12, under="wood_dark"):
        """Hipped roof with a slightly lifted eave, a fascia, and a soffit."""
        half = min(x1 - x0, y1 - y0) / 2 + over; a, b, c, d = x0 - over, x1 + over, y0 - over, y1 + over; at = lambda t, z: (a + half * t, b - half * t, c + half * t, d - half * t, z); h = z1 - z0
        self.rects(under, [at(0, z0 - .3), at(0, z0)], top=False); self.rects(mat, [at(0, z0), at(.35, z0 + h * (.35 - flare)), at(1, z1)], top=False); q = at(0, z0 - .3); self.face(under, (q[0], q[2], q[4]), (q[0], q[3], q[4]), (q[1], q[3], q[4]), (q[1], q[2], q[4]))
        return at(1, z1)
    def wall(self, mat, a, b, z0, z1, holes=(), depth=.5, back="window_glass", bars=(0, 0), bar_mat="wood_dark", sill=None):
        """Wall from a to b with the outside on the right-hand side. holes: (u0, u1, v0, v1, arched), one row, left to right, in metres from a and from z0."""
        A = Vector((*a, 0)); d = Vector((*b, 0)) - A; length = d.length; d.normalize(); n = Vector((d.y, -d.x, 0)); P3 = lambda u, v, w=0: A + d * u + n * w + Vector((0, 0, z0 + v)); h = z1 - z0; u = 0; quad = lambda m, u0, u1, v0, v1, w=0: self.face(m, P3(u0, v0, w), P3(u1, v0, w), P3(u1, v1, w), P3(u0, v1, w))
        for u0, u1, v0, v1, arched in holes:
            if u0 - u > 1e-4: quad(mat, u, u0, 0, h)
            r = (u1 - u0) / 2; seg = self.pick(12, 6, 2) if arched else 1; top = [(u0 + r - r * math.cos(t), v1 - r + r * math.sin(t)) for t in np.linspace(0, math.pi, seg + 1)] if arched else [(u0, v1), (u1, v1)]
            if v0 > 1e-4: quad(mat, u0, u1, 0, v0)
            for p, q in zip(top, top[1:]): self.face(mat, P3(*p), P3(*q), P3(q[0], h), P3(p[0], h))
            edge = [(u0, v0), (u1, v0)] + top[::-1]
            for p, q in zip(edge, edge[1:] + edge[:1]): self.face(mat, P3(*p), P3(*p, -depth), P3(*q, -depth), P3(*q))
            self.face(back, *[P3(*p, -depth) for p in edge])
            if self.level == 0:
                t = .06
                for i in range(1, bars[0] + 1): x = u0 + (u1 - u0) * i / (bars[0] + 1); quad(bar_mat, x - t, x + t, v0, v1 - (0 if not arched else r * (1 - math.sin(math.acos(max(-1, min(1, (x - u0 - r) / r)))))), .04 - depth)
                for i in range(1, bars[1] + 1): y = v0 + (v1 - (r if arched else 0) - v0) * i / (bars[1] + (0 if arched else 1)); quad(bar_mat, u0, u1, y - t, y + t, .05 - depth)
                if sill: quad(sill, u0 - .15, u1 + .15, v0 - .22, v0, .12); self.face(sill, P3(u0 - .15, v0, .12), P3(u1 + .15, v0, .12), P3(u1 + .15, v0), P3(u0 - .15, v0))
            u = u1
        if length - u > 1e-4: quad(mat, u, length, 0, h)
    def prism(self, mat, plan, z0, z1, roof=None):
        """Upright block over any outline, listed counter-clockwise."""
        self.rings(mat, [[(x, y, z) for x, y in plan] for z in (z0, z1)], top=False); self.face(roof or mat, *[(x, y, z1) for x, y in plan])
    def strip(self, mat, plan, z0, z1, out=.12):
        """Band that stands a little proud of a block, such as a row of windows."""
        q = offset(plan, out); self.rings(mat, [[(x, y, z) for x, y in q] for z in (z0, z1)]); self.face(mat, *[(x, y, z0) for x, y in q][::-1])
    def text(self, mat, words, at, size, turn=0, depth=.25):
        """Raised lettering, centred on a point and facing -Y before the turn. Blocks stand in for the letters when far away."""
        x, y, z = at; keep, part, self.part = self.matrix, self.part, "sign"; self.matrix = keep @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        if self.level < 2:
            c = bpy.data.curves.new("t", "FONT"); c.body = words; c.size = size * 1.35; c.align_x = "CENTER"; c.extrude = depth / 2; c.resolution_u = 14 if FINE else self.pick(3, 1); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            self._add(mat, [(v.co.x, -v.co.z, v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], False); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(c)
        else: w = len(words) * size * .42; self.box(mat, -w, w, -depth / 2, depth / 2, size * .3, size * .7, bottom=True)
        self.matrix, self.part = keep, part
    def objects(self):
        out = []
        for part, mats in self.data.items():
            V, F, U, S, M = [], [], [], [], []
            for i, (v, f, u, s) in enumerate(mats.values()): k = len(V); V += v; F += [[k + j for j in q] for q in f]; U += u; S += s; M += [i] * len(f)
            me = bpy.data.meshes.new(part); me.from_pydata(V, [], F)
            if len(me.loops) != len(U): raise ValueError("uv count")
            for n in mats: me.materials.append(surface(n))
            me.polygons.foreach_set("material_index", M); me.polygons.foreach_set("use_smooth", S); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(U, np.float32).ravel()); o = bpy.data.objects.new(part, me); bpy.context.scene.collection.objects.link(o); out.append(o)
        return out

def offset(plan, d):
    """Outline moved outwards by d metres."""
    out = []
    for i, p in enumerate(plan):
        a, c = Vector(plan[i - 1]), Vector(plan[(i + 1) % len(plan)]); p = Vector(p); u, v = (p - a).normalized(), (c - p).normalized(); n = Vector((u.y, -u.x)) + Vector((v.y, -v.x)); k = max(.35, n.length_squared / 2); out.append(tuple(p + n * d / k))
    return out
def edges(plan, least=0): return [(p, q) for p, q in zip(plan, plan[1:] + plan[:1]) if math.dist(p, q) > least]
def crown(b, mat, x, y, r, z, n, h=1.1, thick=.5):
    """Battlements around a round tower."""
    keep = b.matrix
    for i in range(n): b.matrix = keep @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(2 * math.pi * i / n, 4, "Z"); w = math.pi * r / n * .58; b.box(mat, -w, w, r - thick, r, z, z + h)
    b.matrix = keep
def middle(plan): return sum(p[0] for p in plan) / len(plan), sum(p[1] for p in plan) / len(plan)
def inside(plan, x, y, margin=0):
    """True when the point lies within the outline, at least margin metres from its edge."""
    odd = False
    for (ax, ay), (bx, by) in edges(plan):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay): odd = not odd
        t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        if math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < margin: return False
    return odd
def spots(plan, count, margin, seed):
    """Random points that keep their distance from the edge of an outline."""
    r = np.random.default_rng(seed); xs, ys = zip(*plan); out = []
    for _ in range(count * 40):
        x, y = float(r.uniform(min(xs), max(xs))), float(r.uniform(min(ys), max(ys)))
        if len(out) < count and inside(plan, x, y, margin): out.append((x, y))
    return out
def shrink(plan, k): c = middle(plan); return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in plan]
def daylight(large):
    """Outdoor light for the preview photos: a low sun, a soft sky, and plain ground."""
    sc = bpy.context.scene; cam = studio(large)
    for o in [o for o in sc.objects if o.name.startswith("_l")]: bpy.data.objects.remove(o)
    sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = .4
    N = sc.world.node_tree; N.nodes.clear(); out = N.nodes.new("ShaderNodeOutputWorld"); bg = N.nodes.new("ShaderNodeBackground"); ramp = N.nodes.new("ShaderNodeValToRGB"); sep = N.nodes.new("ShaderNodeSeparateXYZ"); geo = N.nodes.new("ShaderNodeTexCoord")
    ramp.color_ramp.elements[0].color = (.62, .68, .72, 1); ramp.color_ramp.elements[1].color = (.16, .30, .52, 1); ramp.color_ramp.elements[1].position = .7; N.links.new(geo.outputs["Generated"], sep.inputs[0]); N.links.new(sep.outputs["Z"], ramp.inputs[0]); N.links.new(ramp.outputs[0], bg.inputs[0]); N.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = .9
    L = bpy.data.lights.new("_sun", "SUN"); L.energy = 3.4; L.angle = .012; L.color = (1, .93, .82); x = bpy.data.objects.new("_sun", L); x.rotation_euler = (math.radians(50), 0, math.radians(-42)); sc.collection.objects.link(x)
    floor = bpy.data.objects["_floor"]; m = bpy.data.materials.new("_ground"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.33, .34, .28, 1); b.inputs["Roughness"].default_value = 1; floor.data.materials.clear(); floor.data.materials.append(m)
    cam.data.clip_end = large * 60; return cam
NOTES = {}  # material: note, filled by assets that paint surfaces of their own
def cut_stone(names):
    """Notes for tools/hero/aged.py: the size of the blocks and panels, so that a hero model gets the same joints."""
    return {n: ["blocks", dict(wide=SURFACES[n][4] / 4, high=SURFACES[n][4] / 8, colour=SURFACES[n][0], seed=i, look="marble" if n.startswith("marble") else "stone" if n.startswith("stone") else "panel", rough=SURFACES[n][2]), SURFACES[n][4]] for i, n in enumerate(names) if n in SURFACES and SURFACES[n][3] == "blocks"}
def export_landmark(out, name, build, info, photo_=((32, 14), (0, 5), (62, 24), (205, 18)), spacing=2.3, aim=None, category="landmarks", make=Build, hide=(), eyes=(), small=False):
    """hide: parts left out of the outside photos, such as a ceiling. eyes: (camera, target, lens) for photos from within, which keep every part. small: drop from the GLB what the model does not use."""
    clear_scene(); folder = f"{out}/{category}/{name}"; os.makedirs(folder, exist_ok=True); info = dict(name=name, **info, category=category)
    if os.environ.get("NOPHOTO"): photo_, eyes = (), ()
    for level in (2, 1, 0):
        if FAST and level: continue
        b = make(level); build(b); obs = b.objects(); root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
        for o in obs: o.parent = root
        bpy.ops.object.select_all(action="DESELECT"); root.select_set(True)
        for o in obs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{'_lod%d' % level if level else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="JPEG", export_image_quality=82)
        if small: from squeeze import squeeze; squeeze(f"{folder}/{name}{'_lod%d' % level if level else ''}.glb")
        info[f"triangles_lod{level}" if level else "triangles"] = sum(map(triangles, obs))
        if level:
            for o in obs: bpy.data.meshes.remove(o.data)
            bpy.data.objects.remove(root)
    q = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in obs]); lo, hi = q.min(0), q.max(0); dims = hi - lo; info["size_m"] = dict(length=round(float(dims[1]), 2), width=round(float(dims[0]), 2), height=round(float(hi[2]), 2)); info["parts"] = [o.name for o in obs]; info["material"] = sorted({m.name for o in obs for m in o.data.materials}); info.update(dict(aged={**cut_stone(info["material"]), **NOTES}) if FINE else {}); large = float(np.linalg.norm(dims)) * .88; cam = daylight(large); bpy.data.objects["_floor"].location.z = min(0, float(lo[2]) - .02); c = Vector(aim) if aim else Vector((lo + hi) / 2)
    cover = [o for o in obs if o.name.split(".")[0] in hide]
    for o in cover: o.hide_render = True
    for i, p in enumerate(photo_[:2] if FAST else photo_): photo(cam, f"{folder}/preview{'_%d' % i if i else ''}.png", p[:2], p[3] if len(p) > 3 else c, large * (p[2] if len(p) > 2 else spacing))
    for o in cover: o.hide_render = False; o.visible_shadow = o.visible_diffuse = False
    for i, (spot, target, lens) in enumerate(eyes, len(photo_)): cam.location = spot; cam.data.lens = lens; cam.rotation_euler = (Vector(target) - Vector(spot)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.render.filepath = f"{folder}/preview_{i}.png"; bpy.ops.render.render(write_still=True)
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], info["size_m"])
