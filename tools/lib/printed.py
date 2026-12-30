"""Print for packs and labels, as sharp as the picture allows. Every shape is drawn by the distance to its outline: so edges are clean at any size, and letters can grow bolder or get a border without breaking at their corners.
Places are metres from the lower left corner of the sheet, sizes of letters are the height of a capital."""
import bpy, math, os, numpy as np
from ground import F32, hexa, mix, ss
FONTS = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/fonts"); _KEPT = {}
def closed(P): """A closed outline from its corners."""; P = np.asarray(P, float); return np.stack([P, np.roll(P, -1, 0)], 1)
def rect(x0, y0, x1, y1, r=0., n=10):
    if r <= 0: return closed([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    a = np.linspace(0, np.pi / 2, n); return closed(np.concatenate([np.c_[cx + r * np.cos(a + q), cy + r * np.sin(a + q)] for cx, cy, q in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, np.pi / 2), (x0 + r, y0 + r, np.pi), (x1 - r, y0 + r, 1.5 * np.pi))]))
def oval(x, y, a, b=None, turn=0., n=96): t, q = np.linspace(0, 2 * np.pi, n, endpoint=False), math.radians(turn); X, Y = a * np.cos(t), (b or a) * np.sin(t); return closed(np.c_[x + X * math.cos(q) - Y * math.sin(q), y + X * math.sin(q) + Y * math.cos(q)])
def star(x, y, r, r2, n, turn=0.): t = np.arange(2 * n) * np.pi / n + math.radians(turn) + np.pi / 2; R = np.where(np.arange(2 * n) % 2, r2, r); return closed(np.c_[x + R * np.cos(t), y + R * np.sin(t)])
def path(points, wide):
    """An open line as an outline, `wide` metres wide."""
    P = np.asarray(points, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12; n = np.c_[-d[:, 1], d[:, 0]] * wide / 2; return closed(np.r_[P - n, (P + n)[::-1]])
def glyphs(text, font=None):
    """Outline of a line of text, capital letters 1 high, from x = 0: (pieces of the outline, width)."""
    if (text, font) not in _KEPT:
        k = bpy.data.curves.new("t", "FONT"); k.body = text; k.resolution_u = 14
        if font: k.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
        o = bpy.data.objects.new("t", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]).reshape(-1, 2); T = np.array([t.vertices for t in me.loop_triangles], int).reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.curves.remove(k); bpy.data.meshes.remove(me)
        c = (V[T[:, 1], 0] - V[T[:, 0], 0]) * (V[T[:, 2], 1] - V[T[:, 0], 1]) - (V[T[:, 1], 1] - V[T[:, 0], 1]) * (V[T[:, 2], 0] - V[T[:, 0], 0]); T = np.where(c[:, None] < 0, T[:, ::-1], T); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = len(V); there = np.isin(E[:, 0] * n + E[:, 1], E[:, 1] * n + E[:, 0]); _KEPT[text, font] = V[E[~there]] / .729, float(V[:, 0].max()) / .729  # only sides that one triangle has for itself lie on the outline
    return _KEPT[text, font]
def text(s, x, y, size, fit=None, font=None, shear=0., turn=0., align="center", wide=1., arc=0.):
    """A line of text around or beside (x, y), y = the middle of its capitals. fit = most metres wide; arc = how much its middle rises."""
    S, w = glyphs(s, font); S = S.copy(); k = size
    if fit and w * wide * k > fit: k = fit / (w * wide)
    S[..., 0] = (S[..., 0] + shear * S[..., 1] - {"center": w / 2, "left": 0, "right": w}[align]) * wide * k; S[..., 1] = (S[..., 1] - .5) * k
    if arc: h = w * wide * k / 2; S[..., 1] += arc * (1 - (S[..., 0] / h) ** 2)
    q = math.radians(turn); R = np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]]); return S @ R + (x, y)
class Sheet:
    def __init__(s, wide, high, px, color="#ffffff"): s.px, s.W, s.H = px, round(wide * px), round(high * px); s.a = np.empty((s.H, s.W, 3), F32); s.a[:] = hexa(color); s.rough = np.zeros((s.H, s.W), F32)
    def window(s, x0, y0, x1, y1): return max(0, math.floor(x0 * s.px)), max(0, math.floor(y0 * s.px)), min(s.W, math.ceil(x1 * s.px) + 1), min(s.H, math.ceil(y1 * s.px) + 1)
    def distance(s, S, reach):
        """Signed distance in pixels to the outline S, below zero inside, and its window. Exact up to `reach` pixels."""
        P = np.asarray(S, float) * s.px - .5; lo, hi = P.reshape(-1, 2).min(0) - reach - 1, P.reshape(-1, 2).max(0) + reach + 1; x0, y0 = max(0, math.floor(lo[0])), max(0, math.floor(lo[1])); x1, y1 = min(s.W, math.ceil(hi[0]) + 1), min(s.H, math.ceil(hi[1]) + 1)
        if x1 <= x0 or y1 <= y0: return None, None
        P = P - (x0, y0); w, h = x1 - x0, y1 - y0; d = np.full((h, w), float(reach + 1) ** 2, F32)
        for (ax, ay), (bx, by) in P:
            i0, i1, j0, j1 = max(0, math.floor(min(ax, bx) - reach)), min(w, math.ceil(max(ax, bx) + reach) + 1), max(0, math.floor(min(ay, by) - reach)), min(h, math.ceil(max(ay, by) + reach) + 1)
            if i1 <= i0 or j1 <= j0: continue
            u, v = np.arange(i0, i1, dtype=F32)[None] - ax, np.arange(j0, j1, dtype=F32)[:, None] - ay; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy; t = np.clip((u * dx + v * dy) / L, 0, 1) if L > 1e-12 else 0.; q = d[j0:j1, i0:i1]; np.minimum(q, (u - t * dx) ** 2 + (v - t * dy) ** 2, out=q)
        turns = np.zeros((h, w + 1), F32); a, b = P[:, 0], P[:, 1]; up = b[:, 1] > a[:, 1]; lo_, hi_ = np.where(up[:, None], a, b), np.where(up[:, None], b, a); r0, r1 = np.clip(np.ceil(lo_[:, 1]), 0, h).astype(int), np.clip(np.ceil(hi_[:, 1]), 0, h).astype(int); n = r1 - r0; k = np.repeat(np.arange(len(P)), n)
        if len(k): row = np.arange(len(k)) - np.repeat(np.cumsum(n) - n, n) + r0[k]; x = lo_[k, 0] + (row - lo_[k, 1]) * (hi_[k, 0] - lo_[k, 0]) / (hi_[k, 1] - lo_[k, 1]); np.add.at(turns, (row, np.clip(np.ceil(x), 0, w).astype(int)), np.where(up[k], 1, -1))
        inside = np.abs(np.cumsum(turns, 1)[:, :w]) > .5; d = np.sqrt(d); return np.where(inside, -d, d), (x0, y0, x1, y1)
    def fill(s, S, color, grow=0., alpha=1., soft=1., rough=None):
        """Fills an outline that has grown by `grow` metres. color = "#rrggbb" or a function of the places (x, y); soft = width of the edge in pixels; rough = how much the ink takes from the gloss."""
        d, b = s.distance(S, abs(grow) * s.px + soft + 1.5)
        if d is None: return s
        x0, y0, x1, y1 = b; c = np.clip(.5 - (d - grow * s.px) / soft, 0, 1) * alpha
        if callable(color): Y, X = np.meshgrid((np.arange(y0, y1) + .5) / s.px, (np.arange(x0, x1) + .5) / s.px, indexing="ij"); color = np.asarray(color(X, Y), F32)
        else: color = hexa(color)
        s.a[y0:y1, x0:x1] = mix(s.a[y0:y1, x0:x1], color, c)
        if rough is not None: s.rough[y0:y1, x0:x1] = mix(s.rough[y0:y1, x0:x1], F32(rough), c)
        return s
    def write(s, words, x, y, size, color, grow=0., **how): paint = {k: how.pop(k) for k in ("alpha", "soft", "rough") if k in how}; return s if not words.strip() else s.fill(text(words, x, y, size, **how), color, grow, **paint)
    def lines(s, words, x, y, size, color, step=1.75, grow=0., **how):
        """Several lines below each other; y = the first one."""
        for i, w in enumerate(words):
            if w: s.write(w, x, y - i * size * step, size, color, grow, align=how.get("align", "left"), **{k: v for k, v in how.items() if k != "align"})
        return s
    def wrapped(s, words, x, y, wide, size, color, step=1.7, grow=0., font=None):
        """A paragraph in a column `wide` metres wide; gives back the height below it."""
        row, n = "", 0
        for w in [*words.split(), None]:
            more = f"{row} {w}".strip() if w else None
            if w and glyphs(more, font)[1] * size <= wide: row = more; continue
            s.write(row, x, y - n * size * step, size, color, grow, align="left", font=font); n += 1; row = w or ""
        return y - n * size * step
    def bars(s, x, y, w, h, seed=1):
        """A made-up bar code: it does not stand for a number."""
        s.fill(rect(x - .0012, y - .0012, x + w + .0012, y + h + .0012), "#ffffff"); r = np.random.default_rng(seed); u = w / 95; p = 0
        while p < 94: a = int(r.integers(1, 4)); a = min(a, 95 - p); s.fill(rect(x + p * u, y, x + (p + a) * u, y + h), "#141414"); p += a + int(r.integers(1, 4))
        return s
    def picture(s, im, x, y, wide, alpha=1.):
        """Lays a picture (rows from the bottom, colour times cover and cover) with its lower left corner on (x, y)."""
        h, w = im.shape[:2]; tall = wide * h / w; x0, y0, x1, y1 = s.window(x, y, x + wide, y + tall); u, v = ((np.arange(x0, x1) + .5) / s.px - x) / wide * w - .5, ((np.arange(y0, y1) + .5) / s.px - y) / tall * h - .5; i, j = np.clip(np.floor(u), 0, w - 2).astype(int), np.clip(np.floor(v), 0, h - 2).astype(int); f, g = np.clip(u - i, 0, 1).astype(F32)[None, :, None], np.clip(v - j, 0, 1).astype(F32)[:, None, None]; at = lambda a, b: im[np.ix_(b, a)]; q = (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g; s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - q[..., 3:] * alpha) + q[..., :3] * alpha; return s
def photographed(build, wide, high, px, look, at, far, samples=96, lens=85, exposure=0., rich=1., name="_dish"):
    """Builds a small scene of its own and photographs it without a background: build(scene) sets up objects and lights; rich = how strong its colours are. Gives rows from the bottom, sRGB times cover and cover."""
    from mathutils import Vector
    sc = bpy.data.scenes.new(name); build(sc); sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .01; c.use_denoising = True; c.max_bounces = 10; c.sample_clamp_indirect = 6; r = sc.render; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("THREADS", os.cpu_count())); r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = round(wide * px), round(high * px), 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = exposure
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(cam); sc.camera = cam; a, e = (math.radians(v) for v in look); out = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = Vector(at) + out * far; cam.rotation_euler = (-out).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.clip_start, cam.data.clip_end = far / 100, far * 10
    path_ = os.path.join(bpy.app.tempdir, f"{name}.png"); r.filepath = path_; bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(path_); w, h = im.size; p = np.empty(w * h * 4, F32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4); im.colorspace_settings.name = "Non-Color"; q = np.empty(w * h * 4, F32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4); bpy.data.images.remove(im); os.remove(path_)
    for o in list(sc.objects): bpy.data.objects.remove(o)
    bpy.data.scenes.remove(sc); grey = q[..., :3] @ np.array((.30, .59, .11), F32); c = np.clip(grey[..., None] + (q[..., :3] - grey[..., None]) * rich, 0, 1); return np.dstack([c * q[..., 3:], q[..., 3:]]).astype(F32)
