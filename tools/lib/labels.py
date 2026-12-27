"""Packaging and sign pictures, drawn from shapes and Blender's bundled fonts.
Coordinates are pixels with y pointing up. LABEL=/path/image.png swaps the main picture of an asset for your own."""
from scenery import *
SHARP = int(os.environ.get("SHARP", 1))  # draws every picture this many times larger, for tools/hero
FONTS = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/fonts"); rgb = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
class Canvas:
    def __init__(self, w, h, top, bottom=None):
        self.w, self.h = w, h; t = np.linspace(0, 1, h * 2 * SHARP, dtype=np.float32)[:, None, None]; self.a = np.repeat(rgb(bottom or top) * (1 - t) + rgb(top) * t, w * 2 * SHARP, 1)
    def triangles(self, T, c):
        c = rgb(c); H, W = self.a.shape[:2]
        for t in np.asarray(T, float) * 2 * SHARP:
            x0, y0 = np.maximum(np.floor(t.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 1, (W, H))
            if x1 <= x0 or y1 <= y0: continue
            (ax, ay), (bx, by), (cx, cy) = t; d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            Y, X = np.mgrid[y0:y1, x0:x1] + .5; u = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; v = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d; self.a[y0:y1, x0:x1][(u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)] = c
        return self
    def fan(self, P_, c): m = np.mean(P_, 0); return self.triangles([(m, P_[i], P_[(i + 1) % len(P_)]) for i in range(len(P_))], c)
    def rect(self, x0, y0, x1, y1, c): return self.fan([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
    def oval(self, x, y, a, b, c, turn=0): t = np.linspace(0, 2 * np.pi, 48 * SHARP, endpoint=False); q = math.radians(turn); X, Y = a * np.cos(t), b * np.sin(t); return self.fan(np.c_[x + X * math.cos(q) - Y * math.sin(q), y + X * math.sin(q) + Y * math.cos(q)], c)
    def star(self, x, y, r, r2, n, c, turn=0): t = np.arange(2 * n) * np.pi / n + math.radians(turn) + np.pi / 2; R = np.where(np.arange(2 * n) % 2, r2, r); return self.fan(np.c_[x + R * np.cos(t), y + R * np.sin(t)], c)
    def rays(self, x, y, r, n, c): return self.triangles([((x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + math.pi / n), y + r * math.sin(a + math.pi / n))) for a in np.arange(n) * 2 * math.pi / n], c)
    def line(self, P_, w, c):
        for p, q in zip(P_[:-1], P_[1:]): p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) or 1) * w / 2; self.fan([p - n, q - n, q + n, p + n], c)
        for p in P_: self.oval(*p, w / 2, w / 2, c)
        return self
    def wave(self, y, amp, length, c, shift=0):
        x = np.linspace(0, self.w, 60); v = y + amp * np.sin(x / length * 6.283 + shift); return self.triangles([t for i in range(59) for t in (((x[i], -1), (x[i + 1], -1), (x[i + 1], v[i + 1])), ((x[i], -1), (x[i + 1], v[i + 1]), (x[i], v[i])))], c)
    def text(self, s, x, y, size, c, bold=.02, outline=None, edge=.05, shear=0, fit=None, font=None, turn=0):
        """size = height of the letters in pixels; fit = maximum width."""
        def shapes(offset):
            k = bpy.data.curves.new("t", "FONT"); k.body = s; k.align_x = "CENTER"; k.align_y = "CENTER"; k.shear = shear; k.offset = offset; k.resolution_u = 4 * SHARP
            if font: k.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
            o = bpy.data.objects.new("t", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]).reshape(-1, 2); T = np.array([t.vertices for t in me.loop_triangles]).reshape(-1, 3); bpy.data.objects.remove(o); return V, T
        V, T = shapes(bold); lo, hi = V.min(0), V.max(0); k = size / .73; k = min(k, fit / (hi[0] - lo[0])) if fit else k; m = (lo + hi) / 2; q = math.radians(turn); R = np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]])
        if outline: W, U = shapes(bold + edge); self.triangles(((W - m) * k @ R + (x, y))[U], outline)
        return self.triangles(((V - m) * k @ R + (x, y))[T], c)
    def bars(self, x, y, w, h, seed=1):
        """A made-up barcode; it does not encode a number."""
        self.rect(x - 6, y - 6, x + w + 6, y + h + 6, "#ffffff"); r = np.random.default_rng(seed); p = x
        while p < x + w - 4: a = r.integers(1, 4); self.rect(p, y, p + a, y + h, "#111111"); p += a + r.integers(1, 4)
        return self
    def small_print(self, x, y, w, rows, c, seed=2):
        r = np.random.default_rng(seed)
        for i in range(rows): self.rect(x, y - i * 11, x + w * r.uniform(.7, 1), y - i * 11 + 4, c)
        return self
    def done(self): a = self.a; return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
def own_picture(): im = bpy.data.images.load(os.environ["LABEL"]); return pixels(im)[..., :3]
def label(name, draw, rough=.35, main=False): FOLIAGE[name] = (own_picture if main and os.environ.get("LABEL") else lambda: draw().done(), "#ffffff", None, rough)
def wrap(m, mat, line, seg=40, detail=0):
    """Solid of revolution with one picture around it; the middle of the picture faces -y."""
    seg = max(10 if m.level < 3 else 6, seg >> m.level); L = np.array(line, float); T = np.gradient(L, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; s /= s[-1]; V, UV, NO = [], [], []; k = seg + 1
    for (r, z), (dr, dz), v in zip(L, T, s):
        q = math.hypot(dr, dz) or 1
        for j in range(k): t = 2 * math.pi * j / seg + math.pi / 2; V.append((r * math.cos(t), r * math.sin(t), z)); NO.append((dz / q * math.cos(t), dz / q * math.sin(t), -dr / q)); UV.append((j / seg, v))
    m.mesh(mat, V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(L) - 1) for j in range(seg)], UV, detail, NO, True)
def disc(m, mat, r, z, seg=40, up=1, detail=0): seg = max(10, seg >> m.level); t = np.linspace(0, 2 * np.pi, seg, endpoint=False) * up; m.mesh(mat, np.c_[r * np.cos(t), r * np.sin(t), np.full(seg, z)], [range(seg)], np.c_[.5 + .5 * np.cos(t), .5 + .5 * np.sin(t)], detail)
def pillow(m, mat, w, h, t, uv=((0, 0, .5, 1), (.5, 0, 1, 1)), crimp=.08, n=14):
    """Sealed bag standing in the xz plane, centred; front picture and back picture side by side."""
    n = max(3, n >> m.level); a = np.linspace(0, 1, n + 1); U, V_ = np.meshgrid(a, a); flat = np.clip(np.minimum(V_, 1 - V_) / crimp - .6, 0, 1); T = t / 2 * np.sin(np.pi * np.clip((V_ - crimp / 2) / (1 - crimp), 0, 1)) ** .45 * np.sin(np.pi * U) ** .4 * flat; T *= 1 + .1 * np.sin(U * 19 + 2) * np.sin(V_ * 13); squeeze = 1 - .05 * np.sin(np.pi * V_)
    for side, (u0, v0, u1, v1) in zip((-1, 1), uv):
        P_ = np.stack([(U - .5) * w * squeeze, side * (T + .0004), (V_ - .5) * h], -1).reshape(-1, 3); q = U if side < 0 else 1 - U; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; F = F if side < 0 else [f[::-1] for f in F]; G = np.gradient(T, 1 / n); N = np.stack([-G[1] / w, np.full_like(T, side), -G[0] / h], -1); N /= np.linalg.norm(N, axis=-1)[..., None]; m.mesh(mat, P_, F, np.stack([u0 + (u1 - u0) * q, v0 + (v1 - v0) * V_], -1).reshape(-1, 2), 0, N.reshape(-1, 3), True)
def board(m, mat, x, z, w, h, y=0, detail=0, uv=(0, 0, 1, 1)): u0, v0, u1, v1 = uv; m.mesh(mat, [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], detail)
