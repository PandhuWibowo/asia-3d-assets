"""Turns materials into textures, in two steps. First the real model gives what needs rays: hollows, edges, and the normals of rounded edges.
Then every triangle is laid out flat where it sits in the texture, and one picture from above holds colour, roughness, metal, relief, and glow at once.
That is about four times faster than a bake for every texture, and the picture can be cut into tiles, so 8192 pixels fit into little memory."""
import bpy, os, tempfile, time, numpy as np, OpenImageIO as oiio
from nodes import G, X
TILE = int(os.environ.get("TILE", 4096)); TMP = tempfile.mkdtemp(); t0 = time.time()
def say(*a): print(f"HERO {time.time() - t0:7.1f}s", *a, flush=True)
def engine(samples):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = c.use_denoising = False; c.max_bounces = 0; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("THREADS", os.cpu_count())); c.pixel_filter_type = "BOX"; s.render.use_persistent_data = True; return s
def corners(o, layers=("UVMap", "Hero")):
    """Triangles of an object: places and normals of the corners in the world, texture coordinates, material numbers. The mesh has only triangles."""
    me = o.data; n = len(me.polygons); g = lambda c, k, w, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(len(c) * w, t)); V = g(me.vertices, "co", 3).reshape(-1, 3); T = g(me.loops, "vertex_index", 1, np.int32); N = g(me.corner_normals, "vector", 3).reshape(-1, 3); W = np.array(o.matrix_world)
    P = V[T] @ W[:3, :3].T + W[:3, 3]; N = N @ np.linalg.inv(W[:3, :3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return dict(P=P.reshape(n, 3, 3).astype(np.float32), N=N.reshape(n, 3, 3).astype(np.float32), M=g(me.polygons, "material_index", 1, np.int32), **{k: g(me.uv_layers[k].uv, "vector", 2).reshape(n, 3, 2) for k in layers if k in me.uv_layers})
def tiles(size): n = max(1, size // TILE); return [(i, j, n) for j in range(n) for i in range(n)]
def double(a):
    """Twice the size, smooth between the texels."""
    for axis in 0, 1: a = np.moveaxis(a, axis, 0).astype(np.float32); p = np.concatenate([a[:1], a, a[-1:]]); b = np.empty((len(a) * 2, *a.shape[1:]), np.float32); b[::2] = a * .75 + p[:-2] * .25; b[1::2] = a * .75 + p[2:] * .25; a = np.moveaxis(b, 0, axis)
    return a
def masks(objects, size, radius=.0035, near=.05, far=.55, samples=12, edges=True):
    """(hollows near, hollows wide, edges) and the normals of the rounded edges, both size x size, with 0 where there is no surface.
    Hollows are soft, so they are looked at in half the size. An edge is where the rounded normal turns away from the plain one. edges=False leaves the normals out."""
    s = engine(samples); m = bpy.data.materials.new("_masks"); g = G(m); ao = []
    for d in (near, far): a = g.node("AmbientOcclusion", samples=6); a.inputs["Distance"].default_value = d; ao.append(X(g, a.outputs["AO"]))
    b = g.node("Bevel", samples=6); b.inputs["Radius"].default_value = radius; e, d, out, t = g.node("Emission"), g.node("BsdfDiffuse"), g.node("OutputMaterial"), g.node("TexImage"); g.put(e.inputs[0], g.vec(*ao)); g.t.links.new(b.outputs[0], d.inputs["Normal"]); g.N.active = t; t.select = True
    kept = []
    for o in objects: kept.append((o, list(o.data.materials), o.data.uv_layers.active)); [o.data.materials.__setitem__(i, m) for i in range(len(o.data.materials))]
    r = s.render.bake; r.use_clear = False; r.normal_space = "TANGENT"; r.use_selected_to_active = False; r.margin_type = "EXTEND"; k = min(TILE, size); a, n = np.zeros((size, size, 3), np.float16), np.zeros((size, size, 3), np.float16); bpy.ops.object.select_all(action="DESELECT"); uvs = {}
    for o in objects: o.select_set(True); u = o.data.uv_layers["Hero"]; o.data.uv_layers.active = u; q = np.empty(len(u.uv) * 2, np.float32); u.uv.foreach_get("vector", q); uvs[o.name] = q
    bpy.context.view_layer.objects.active = objects[0]
    def bake(kind, node, side, spp, margin):
        im = bpy.data.images.new("_bake", side, side, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (0, 0, 0, 0); t.image = im; g.t.links.new(node.outputs[0], out.inputs[0]); s.cycles.samples = spp; r.margin = margin; bpy.ops.object.bake(type=kind)
        p = np.empty(side * side * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return p.reshape(side, side, 4)[..., :3]
    for i, j, c in tiles(size):
        for o in objects: o.data.uv_layers["Hero"].uv.foreach_set("vector", (uvs[o.name].reshape(-1, 2) * c - (i, j)).astype(np.float32).ravel()); o.data.update()
        box = np.s_[j * k:j * k + k, i * k:i * k + k]; 
        if edges: n[box] = bake("NORMAL", d, k, 16, 0); say("edges, tile", i + j * c + 1, "of", c * c)
        a[box] = double(bake("EMIT", e, k // 2, samples, 3)); a[box][..., 2] = n[box][..., 2] * 2 - 1; say("hollows, tile", i + j * c + 1, "of", c * c)
    for o, mats, u in kept: [o.data.materials.__setitem__(i, x) for i, x in enumerate(mats)]; o.data.uv_layers["Hero"].uv.foreach_set("vector", uvs[o.name]); o.data.uv_layers.active = u
    bpy.data.materials.remove(m); return a, n
def as_image(name, a, color=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "sRGB" if color else "Non-Color"; q = np.ones((h, w, 4), np.float32); q[..., :a.shape[2]] = a; im.pixels.foreach_set(q.ravel()); im.update(); return im
def read(path):
    """All passes of a picture as {"name.channel": array}, first row at the top."""
    f, out, i = oiio.ImageInput.open(path), {}, 0
    while f.seek_subimage(i, 0):
        s = f.spec(); a = f.read_image(i, 0, 0, s.nchannels, "float"); out |= {n if "." in n else f"{s.getattribute('name') or 'Combined'}.{n}": a[..., c] for c, n in enumerate(s.channelnames)}; i += 1
    f.close(); return out
def flat(parts, materials, size, samples=12, extra=(), tilt=False):
    """parts = arrays from corners(), materials = the finished graphs. Gives color (linear), orm, height in metres, scale, glow, how much of a texel is covered, and with tilt=True what the normal maps of the asset ask for."""
    keep = bpy.context.window.scene if bpy.context.window else bpy.context.scene; sc = bpy.data.scenes.new("flat"); out = {}
    P, N, U0, H, M = (np.concatenate([p[k] for p in parts]) for k in ("P", "N", "UVMap", "Hero", "M")); n = len(P); e = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(e, axis=1); d1, d2 = H[:, 1] - H[:, 0], H[:, 2] - H[:, 0]; spread = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); scale = np.sqrt(spread / np.maximum(area, 1e-14))
    turned = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) < 0; order = np.where(turned[:, None], (0, 2, 1), (0, 1, 2)); idx = (np.arange(n)[:, None] * 3 + order).astype(np.int32)  # all triangles face the camera
    me = bpy.data.meshes.new("flat"); co = np.zeros((n * 3, 3), np.float32); co[:, :2] = H.reshape(-1, 2); me.vertices.add(n * 3); me.vertices.foreach_set("co", co.ravel()); me.loops.add(n * 3); me.loops.foreach_set("vertex_index", idx.ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
    for m in materials: me.materials.append(m)
    me.polygons.foreach_set("material_index", M); u = me.uv_layers.new(name="UVMap"); u.uv.foreach_set("vector", U0.reshape(-1, 2)[idx.ravel()].astype(np.float32).ravel())
    for name, a in (("pos", P), ("nrm", N), *extra): x = me.attributes.new(name, "FLOAT_VECTOR", "POINT"); x.data.foreach_set("vector", np.asarray(a, np.float32).ravel())
    x = me.attributes.new("scale", "FLOAT", "FACE"); x.data.foreach_set("value", scale.astype(np.float32)); o = bpy.data.objects.new("flat", me); sc.collection.objects.link(o)
    cam = bpy.data.objects.new("flat", bpy.data.cameras.new("flat")); cam.data.type = "ORTHO"; sc.collection.objects.link(cam); sc.camera = cam; bpy.context.window.scene = sc; engine(samples); k = min(TILE, size); sc.render.resolution_x = sc.render.resolution_y = k; sc.render.resolution_percentage = 100; sc.render.film_transparent = True
    v = sc.view_layers[0]; v.use_pass_z = False
    for name, kind in (("orm", "COLOR"), ("height", "VALUE"), ("scale", "VALUE"), ("glow", "VALUE"), ("tilt", "COLOR"))[:5 if tilt else 4]: a = v.aovs.add(); a.name = name; a.type = kind
    f = sc.render.image_settings; f.media_type = "MULTI_LAYER_IMAGE"; f.file_format = "OPEN_EXR_MULTILAYER"; f.color_depth = "32"; f.exr_codec = "ZIPS"
    for name, c, t in (("color", 3, np.float16), ("orm", 3, np.float16), ("height", 1, np.float32), ("scale", 1, np.float16), ("glow", 1, np.float16), ("cover", 1, np.float16), ("tilt", 2, np.float16))[:7 if tilt else 6]: out[name] = np.zeros((size, size, c), t)
    for i, j, c in tiles(size):
        cam.data.ortho_scale = 1 / c; cam.location = ((i + .5) / c, (j + .5) / c, 1); sc.render.filepath = f"{TMP}/tile"; bpy.ops.render.render(write_still=True); R = read(f"{TMP}/tile.exr"); g = lambda end: next(a for n, a in R.items() if n.endswith(end))[::-1]; w = g("Combined.A"); q = 1 / np.maximum(w, 1e-4); box = np.s_[j * k:j * k + k, i * k:i * k + k]
        for p, names in (("color", ("Combined.R", "Combined.G", "Combined.B")), ("orm", ("orm.R", "orm.G", "orm.B")), ("height", ("height.X",)), ("scale", ("scale.X",)), ("glow", ("glow.X",)), ("tilt", ("tilt.R", "tilt.G")))[:6 if tilt else 5]:
            for b, x in enumerate(names): out[p][box][..., b] = g(x) * q
        out["cover"][box][..., 0] = w; say("paint, tile", i + j * c + 1, "of", c * c)
    os.remove(f"{TMP}/tile.exr"); out["height"] /= 1000; bpy.context.window.scene = keep; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.scenes.remove(sc); return out
def fill(a, known):
    """Spreads the values into the empty parts of a texture. Otherwise the background creeps in along the seams once the texture is seen from afar."""
    small = [(a * known, known.astype(np.float32))]
    while small[-1][0].shape[0] > 1: x, w = small[-1]; n = x.shape[0] // 2; x, w = x.reshape(n, 2, n, 2, -1).sum((1, 3)), w.reshape(n, 2, n, 2, 1).sum((1, 3)); k = np.maximum(w, 1e-6); small.append((x / k * (w > 0), (w > 0).astype(np.float32)))
    up = small[-1][0]
    for x, w in small[-2::-1]: up = np.where(w > 0, x, np.repeat(np.repeat(up, 2, 0), 2, 1)).astype(np.float32)
    return up
def normals(rounded, height, scale, cover, tilt=None):
    """Relief in metres on top of the rounded edges, as a tangent space normal map (OpenGL, green up), -1..1."""
    known = cover > .02; h = fill(height.astype(np.float32), known)[..., 0]; size = len(h); k = scale[..., 0].astype(np.float32) * size / 2; inside = known[..., 0]; n = fill(rounded.astype(np.float32), (rounded[..., 2:] > .05) & known) * 2 - 1
    for axis, c in ((1, 0), (0, 1)):
        d = np.roll(h, -1, axis) - np.roll(h, 1, axis); ok = inside & np.roll(inside, 1, axis) & np.roll(inside, -1, axis); n[..., c] -= np.clip(d * k, -3, 3) * ok * np.maximum(n[..., 2], .2)
    if tilt is not None: n[..., :2] += fill(tilt.astype(np.float32), known) * np.maximum(n[..., 2:], .2)
    n[..., 2] = np.maximum(np.abs(n[..., 2]), .05); return n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
