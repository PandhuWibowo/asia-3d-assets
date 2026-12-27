"""Parts for a Javanese stone temple (candi): masonry with joints, relief panels, Buddha figures, lattice stupas,
niches, gates, and stairs. Metres, x = right, y = back, z = up; every part faces -Y before it is placed.
Shapes are collected as numpy triangles, so thousands of repeated stones stay fast to build."""
from building import *
import openvdb, mathutils

ANDESITE, CARVING, STONE, FAR, ROD, HOLLOW = "andesite", "carving", "stone", "far", "lightning_rod", "andesite_hollow"
TILE = {ANDESITE: 8.0, HOLLOW: 8.0, STONE: 2.0, CARVING: 16.0, FAR: 1.0, ROD: 1.0}  # metres covered by one repeat
PANELS = 8  # relief panels in one strip of the carving picture, each 2 m wide
NOTES.update({ANDESITE: ["andesite", dict(rows=16, seed=3), 4.0], HOLLOW: ["andesite", dict(rows=16, seed=3), 4.0], STONE: ["rock", dict(seed=4), 2.0], CARVING: ["carved", dict(rows=16, seed=6), 16.0]})  # for the hero models: the same stones, painted a millimetre fine

# ---------------------------------------------------------------- pictures
def wave(size, power, seed):
    q = noise(size, power, seed); return q / q.std()
def image(name, rgb, data=False):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h); im.colorspace_settings.name = "Non-Color" if data else "sRGB"
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(px.ravel()); im.pack(); return im
def normals(height, px):
    """Normal map of a tiling height field; height and px (the size of one pixel) are in metres."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * px); dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * px)
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def blur(a, r):
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2)), a.shape)
def courses(size, rows, seed, wide=(1.1, 2.5), tall=None):
    """Blocks of random length in even courses: the block number and the distance to the nearest joint, in pixels. tall = only that many rows of pixels."""
    r = np.random.default_rng(seed); tall = tall or size; ids = np.zeros((tall, size), np.int32); gap = np.zeros((tall, size), np.float32); n = 0; X = np.arange(size)
    for j in range(rows):
        y0, y1 = j * size // rows, (j + 1) * size // rows; w = r.uniform(*wide, int(rows * 2 / sum(wide))); c = np.concatenate([[0], np.cumsum(w)]) / w.sum() * size
        x = (X + r.uniform(0, size)) % size; k = np.clip(np.searchsorted(c, x, "right") - 1, 0, len(w) - 1); y = np.arange(y0, y1)
        if y0 >= tall: n += len(w); continue
        ids[y0:y1] = n + k; gap[y0:y1] = np.minimum(np.minimum(x - c[k], c[k + 1] - x)[None], np.minimum(y - y0, y1 - 1 - y)[:, None]); n += len(w)
    return ids, gap, n
GREYS = np.array([[.45, .445, .43], [.53, .52, .495], [.385, .385, .38], [.29, .29, .295], [.61, .575, .50], [.64, .585, .48], [.56, .515, .445]]) * (1.05, 1.0, .93); SHARE = [.27, .22, .19, .10, .11, .06, .05]
def masonry(size):
    r = np.random.default_rng(3); ids, gap, n = courses(size, 32, 5); s = size / 2048; k = max(1, round(3 * s)); y, x = np.mgrid[0:size, 0:size]
    a, b = wave(size, 1.1, 1) * 1.6 * s, wave(size, 1.1, 2) * 1.6 * s; at = ((y + np.round(a).astype(int)) % size, (x + np.round(b).astype(int)) % size); ids, gap = ids[at], gap[at] / s
    base = GREYS[r.choice(len(GREYS), n, p=SHARE)] * r.uniform(.86, 1.14, (n, 1)); big, mid, fine = wave(size, 1.5, 11), wave(size, .95, 12), wave(size, .35, 13)
    c = base[ids] * (1 + .07 * big + .05 * mid + .055 * fine)[..., None]
    black = np.clip((big * .8 + mid * .7 - .9) / .9, 0, 1)[..., None] * .5; c = c * (1 - black) + np.array([.17, .17, .175]) * black  # weathered, almost black patches
    pale = np.clip((wave(size, .8, 21) - 1.5) / .5, 0, 1)[..., None] * .35; c = c * (1 - pale) + np.array([.62, .62, .56]) * pale  # lichen
    edge = np.clip(gap / 5, 0, 1); c = c * (.42 + .58 * edge ** .6)[..., None]
    h = .011 * edge ** .5 + r.uniform(-.006, .006, n)[ids] + .0016 * mid + .0011 * fine; return c, h
def plain(size):
    big, mid, fine = wave(size, 1.4, 31), wave(size, .9, 32), wave(size, .3, 33); c = np.array([.465, .45, .415]) * (1 + .10 * big + .07 * mid + .07 * fine)[..., None]
    k = np.clip((mid - 1.1) / .8, 0, 1)[..., None] * .4; return c * (1 - k) + np.array([.22, .22, .225]) * k, .0009 * mid + .0005 * fine
class Relief:
    """A panel drawn as a height field, w x 1, from rounded limbs and flat plates."""
    def __init__(self, w, px, seed): self.y, self.x = np.mgrid[0:px, 0:round(w * px)] / px; self.H = np.zeros_like(self.x); self.r = np.random.default_rng(seed); self.w = w
    def limb(self, a, b, ra, rb=None, up=0.0, k=1.0):
        rb = ra if rb is None else rb; m = max(ra, rb); n = self.x.shape; px = n[0]
        x0, x1 = [int(np.clip(v * px, 0, n[1])) for v in (min(a[0], b[0]) - m, max(a[0], b[0]) + m + .01)]; y0, y1 = [int(np.clip(v * px, 0, n[0])) for v in (min(a[1], b[1]) - m, max(a[1], b[1]) + m + .01)]
        if x1 <= x0 or y1 <= y0: return
        X, Y = self.x[y0:y1, x0:x1], self.y[y0:y1, x0:x1]; ex, ey = b[0] - a[0], b[1] - a[1]; l = ex * ex + ey * ey; t = np.clip(((X - a[0]) * ex + (Y - a[1]) * ey) / l, 0, 1) if l > 1e-9 else 0
        q = 1 - ((X - a[0] - t * ex) ** 2 + (Y - a[1] - t * ey) ** 2) / (ra + (rb - ra) * t) ** 2; h = np.where(q > 0, up + k * m * np.sqrt(np.maximum(q, 0)), 0); self.H[y0:y1, x0:x1] = np.maximum(self.H[y0:y1, x0:x1], h)
    def dot(self, x, y, r, up=0.0, k=1.0): self.limb((x, y), (x, y), r, r, up, k)
    def plate(self, x0, x1, y0, y1, h, cut=False): m = (self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1); self.H[m] = h if cut else np.maximum(self.H[m], h)
    def standing(self, x, s=.62, turn=1, base=.10):
        r = self.r; y = base; P = lambda u, v: (x + u * s * turn, y + v * s); L = self.limb; self.dot(*P(0, .88), .115 * s, 0, .25)
        L(P(.02, .46), P(.07, .02), .062 * s, .036 * s); L(P(-.05, .46), P(-.07, .02), .062 * s, .036 * s); L(P(-.05, .44), P(.05, .44), .075 * s); L(P(-.02, .5), P(.02, .70), .055 * s, .085 * s); L(P(-.07, .71), P(.10, .71), .042 * s)
        L(P(.02, .80), P(.03, .87), .05 * s, .055 * s, .01); L(P(.02, .92), P(.0, 1.02), .045 * s, .012 * s); a = r.integers(3)
        L(P(.12, .70), P(.17, .54), .033 * s); L(P(.17, .54), P(.10, .62) if a == 0 else P(.24, .70) if a == 1 else P(.20, .36), .027 * s, .02 * s); L(P(-.09, .70), P(-.15, .55), .033 * s); L(P(-.15, .55), P(-.05, .52) if a else P(-.17, .36), .027 * s, .02 * s); L(P(-.04, .42), P(.10, .20), .02 * s, .012 * s, .02)
    def seated(self, x, s=.62, base=.10, halo=True, turn=1):
        y = base; P = lambda u, v: (x + u * s * turn, y + v * s); L = self.limb
        if halo: self.dot(*P(0, .66), .16 * s, 0, .22)
        L(P(-.22, .07), P(.22, .07), .062 * s); L(P(-.16, .12), P(.16, .10), .055 * s); L(P(0, .14), P(0, .42), .085 * s, .10 * s); L(P(-.12, .46), P(.12, .46), .045 * s); L(P(0, .55), P(0, .66), .06 * s, .07 * s, .01); L(P(0, .72), P(0, .82), .045 * s, .015 * s)
        L(P(.15, .45), P(.19, .27), .035 * s); L(P(.19, .27), P(.05, .19), .03 * s); L(P(-.15, .45), P(-.19, .27), .035 * s); L(P(-.19, .27), P(-.05, .30 if self.r.random() < .5 else .19), .03 * s)
    def tree(self, x, s=.8, base=.06):
        self.limb((x, base), (x + .02, base + .5 * s), .028, .02)
        for i in range(26): a = self.r.uniform(0, 6.28); d = self.r.uniform(0, 1) ** .5; self.dot(x + .16 * d * math.cos(a), base + s * (.74 + .24 * d * math.sin(a)), self.r.uniform(.025, .042), .015, .7)
    def throne(self, x, w=.34, h=.13, base=.06): self.plate(x - w, x + w, base, base + h * .35, .035); self.plate(x - w * .86, x + w * .86, base + h * .3, base + h, .022); self.plate(x - w, x + w, base + h * .85, base + h, .035)
    def pavilion(self, x, w=.40):
        for s in (-1, 1): self.plate(x + s * w - .025, x + s * w + .025, .08, .74, .035)
        for i in range(5): self.plate(x - w * (1.12 - .2 * i), x + w * (1.12 - .2 * i), .74 + .036 * i, .768 + .036 * i, .04)
        self.dot(x, .93, .02)
    def animal(self, x, turn=1, big=True):
        s = 1 if big else .75; L = self.limb; P = lambda u, v: (x + u * turn * s, .08 + v * s); L(P(-.16, .33), P(.14, .34), .125 * s, .115 * s, 0, .6)
        for u in (-.19, -.09, .08, .17): L(P(u, .26), P(u + .01, .02), .042 * s, .032 * s)
        if big: L(P(.25, .40), P(.29, .38), .085 * s, .07 * s, 0, .8); L(P(.35, .36), P(.38, .10), .032 * s, .018 * s); self.dot(*P(.21, .42), .055 * s, .02)
        else: L(P(.16, .38), P(.29, .56), .062 * s, .045 * s); L(P(.29, .56), P(.40, .49), .042 * s, .026 * s); L(P(-.27, .38), P(-.33, .14), .024 * s)
    def ship(self, x):
        for i in range(5): self.limb((x - .42 + .03 * i, .17 + .02 * i), (x + .42 - .02 * i, .17 + .02 * i), .03)
        self.limb((x + .38, .2), (x + .52, .34), .035, .02); self.limb((x - .38, .2), (x - .52, .32), .035, .02)
        for u in (-.16, .16): self.limb((x + u, .22), (x + u, .86), .014); self.plate(x + u - .15, x + u + .13, .50, .84, .022)
        for i in range(12): self.limb((x - .65 + .11 * i, .09), (x - .59 + .11 * i, .115), .018)
        for u in (-.3, -.02, .3): self.standing(x + u, .24, 1, .24)
def story(px):
    """Four strips of relief, 16 x 1 m each: two of stories, one of seated figures between pillars, one of scrollwork. Gives the height in metres."""
    strips = []
    for k in range(2):
        row = []
        for i in range(PANELS):
            p = Relief(2.0, px, 100 * k + i); r = p.r; kind = (i + 3 * k) % PANELS
            if kind == 0: p.pavilion(1.0, .42); p.throne(1.0); p.seated(1.0, .62, .19); [p.standing(u, .60, t) for u, t in ((.22, 1), (.42, 1), (1.62, -1), (1.82, -1))]
            elif kind == 1: p.ship(.95); p.tree(1.78, .82)
            elif kind == 2: p.tree(.25, .85); [p.standing(u, s, 1) for u, s in ((.58, .66), (.84, .62), (1.10, .64), (1.36, .60))]; p.seated(1.72, .55, .08, False)
            elif kind == 3: p.animal(.62); p.seated(.58, .40, .50, False); p.standing(1.12, .62, -1); p.standing(1.36, .60, -1); p.tree(1.74, .85)
            elif kind == 4: p.throne(1.45, .30); p.seated(1.45, .66, .19); [p.seated(u, .50, .07, False) for u in (.24, .54, .84)]; p.standing(1.84, .62, -1); p.tree(.40, .92, .05)
            elif kind == 5: p.animal(.45, 1, False); p.animal(.98, 1, False); [p.standing(u, .62, 1) for u in (1.40, 1.62, 1.83)]
            elif kind == 6: p.pavilion(.58, .36); p.seated(.58, .62, .10); [p.standing(u, .64, -1) for u in (1.16, 1.38)]; p.tree(1.72, .9); p.seated(1.72, .42, .07, False)
            else: [p.standing(u, .62, t) for u, t in ((.20, 1), (.44, 1), (1.56, -1), (1.80, -1))]; p.throne(1.0, .32); p.seated(1.0, .68, .19)
            p.plate(0, 2, 0, .055, .05); p.plate(0, 2, .955, 1, .05); p.plate(0, .05, 0, 1, .055); p.plate(1.95, 2, 0, 1, .055); row.append(p.H)
        strips.append(np.concatenate(row, 1))
    row = []
    for i in range(2 * PANELS):
        p = Relief(1.0, px, 300 + i)
        if i % 2 == 0: p.seated(.5, .74, .12); [p.standing(u, .52, t, .10) for u, t in ((.17, 1), (.83, -1))]
        else: [p.standing(u, .72, t, .10) for u, t in ((.34, 1), (.66, -1))]; p.dot(.5, .8, .06, .01, .6)
        for a, b in ((0, .045), (.955, 1)): p.plate(a, b, 0, 1, .06)
        for c in (.0, 1.0): p.dot(c, .5, .085, .045, .4); p.dot(c, .12, .06, .045, .4); p.dot(c, .88, .06, .045, .4)
        p.plate(0, 1, 0, .06, .05); p.plate(0, 1, .94, 1, .05); row.append(p.H)
    strips.append(np.concatenate(row, 1)); p = Relief(16.0, px, 400); t = p.x * math.pi * 2
    for i in range(32):  # scrolls and leaves
        x = .25 + i * .5; s = 1 if i % 2 else -1
        curl = [(x + (.19 - .0082 * q) * math.cos(math.pi - .5 * q), .5 + s * 1.25 * (.19 - .0082 * q) * math.sin(math.pi - .5 * q)) for q in range(20)]
        for q, (a, b) in enumerate(zip(curl, curl[1:])): p.limb(a, b, .030 - .0007 * q, .0293 - .0007 * q)
        p.dot(x, .5, .055); wave_ = [(x - .25 + .05 * q, .5 + s * .30 * math.sin(math.pi * q / 10)) for q in range(11)]
        for a, b in zip(wave_, wave_[1:]): p.limb(a, b, .026)
        for u, v, w, h in ((-.20, .30, -.10, .36), (.20, .30, .10, .36), (.13, -.24, .22, -.33), (-.13, -.24, -.22, -.33), (0, -.24, 0, -.35)): p.limb((x + u, .5 + s * v), (x + w, .5 + s * h), .038, .012)
        for q in range(4): p.dot(x - .1875 + .125 * q, .965, .05, 0, .8)
    p.plate(0, 16, 0, .10, .045); p.plate(0, 16, .90, .945, .04); strips.append(p.H); return np.concatenate(strips, 0).astype(np.float32)
def carving(px):
    """The picture of the relief: colour and height."""
    H = story(px)
    size = H.shape[1]; g = lambda power, seed: np.tile(wave(size // 2, power, seed)[:H.shape[0]], (1, 2)).astype(np.float32) if FINE else wave(size, power, seed)[:H.shape[0]].astype(np.float32); ids, gap, n = courses(size, 64, 8, tall=H.shape[0]); gap = gap * 256 / px; r = np.random.default_rng(9)
    base = np.array([[.60, .56, .48], [.67, .59, .46], [.51, .49, .46], [.56, .53, .47], [.44, .43, .42]])[r.choice(5, n, p=[.28, .24, .22, .16, .10])] * r.uniform(.92, 1.08, (n, 1)); base = base.astype(np.float32)
    big, fine = g(1.4, 41), g(.4, 42); hole = np.clip((blur(H, px * .035).astype(np.float32) - H) / .03, 0, 1); joint = np.clip(gap / 3, 0, 1); lift = np.clip(H / .06, 0, 1)
    c = base[ids] * (1 + .09 * big + .05 * fine)[..., None] * (.80 + .28 * lift - .50 * hole)[..., None] * (.70 + .30 * joint)[..., None]; k = np.clip((big - .7) / .9, 0, 1)[..., None] * .5; c = c * (1 - k) + np.array([.20, .20, .205], np.float32) * k
    return c, blur(H, px / 256 * .8).astype(np.float32) * .8 + .004 * joint + .0012 * fine
def distant(px):
    """Two strips for the simpler models: lattice stones, and one Buddha niche, both with their shadows painted in."""
    y, x = np.mgrid[0:px, 0:4 * px] / px; g = 1 + .10 * wave(4 * px, 1.2, 51)[:px] + .06 * wave(4 * px, .4, 52)[:px]; stone_ = np.array([.42, .41, .385]); c = np.ones((px, 4 * px, 1)) * stone_ * g[..., None]
    for j in range(4):
        for i in range(17): d = np.abs(x - (i + .5 * (j % 2)) * .25) / .078 + np.abs(y - (.125 + .25 * j)) / .105; c[d < 1] = (.055, .055, .055)
    p = Relief(1.0, px, 7); p.seated(.5, .78, .12, False); X, Y = p.x, p.y; arch = (np.abs(X - .5) < .30) & (Y > .08) & ((Y < .62) | (np.hypot(X - .5, (Y - .62) * 1.0) < .30)); face = np.ones((px, px, 1)) * stone_ * 1.06; lit = p.H > .004
    face[arch] = (.05, .05, .052); face[arch & lit] = (np.array([.40, .39, .37]) * (.45 + 4.5 * np.clip(p.H, 0, .12))[..., None])[arch & lit]; rim = ~arch & (np.hypot(X - .5, np.maximum(Y - .62, 0)) < .36) & (np.abs(X - .5) < .36); face[rim] *= 1.14
    return np.concatenate([c, np.tile(face, (1, 4, 1)) * g[..., None]], 0)
def surfaces(level):
    """Makes the materials of one level of detail. Pictures shrink with distance, and the last level has no normal maps."""
    for old in [m for m in bpy.data.materials if m.name.split(".")[0] in TILE]: bpy.data.materials.remove(old)  # left over from the level before
    for old in [i for i in bpy.data.images if i.name.split(".")[0].replace("_normal", "") in TILE]: bpy.data.images.remove(old)
    def make(n, colour, height=None, px=1, rough=.92, both=False):
        m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .3; m.use_backface_culling = not both
        t = T.nodes.new("ShaderNodeTexImage"); t.image = colour; v = T.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Color"; x = T.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
        T.links.new(t.outputs[0], x.inputs[6]); T.links.new(v.outputs[0], x.inputs[7]); T.links.new(x.outputs[2], b.inputs["Base Color"])
        if height is not None: q = T.nodes.new("ShaderNodeTexImage"); q.image = height; N = T.nodes.new("ShaderNodeNormalMap"); T.links.new(q.outputs[0], N.inputs["Color"]); T.links.new(N.outputs[0], b.inputs["Normal"])
    size = 1024 if FINE else (2048, 1024, 512)[level]; c, h = masonry(size); a = image("andesite", c); n = image("andesite_normal", normals(h, 8 / size), True) if level < 2 else None; make(ANDESITE, a, n)
    if level < 2: make(HOLLOW, a, n, both=True)
    size = (1024, 512, 256)[level]; c, h = plain(size); make(STONE, image("stone", c), image("stone_normal", normals(h, 2 / size), True) if level < 2 else None)
    size = 512 if FINE and not level else (256, 128, 64)[level]; c, h = carving(size); make(CARVING, image("carving", c), image("carving_normal", normals(h, 1 / size), True) if level < 2 else None)
    if level: make(FAR, image("far", distant(256 if level == 1 else 128)))
    m = bpy.data.materials.new(ROD); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.10, .10, .11, 1); b.inputs["Metallic"].default_value = .8; b.inputs["Roughness"].default_value = .5; m.use_backface_culling = True

# ---------------------------------------------------------------- triangles
def spin(x=0, y=0, z=0, turn=0, s=1.0):
    a = math.radians(turn); m = np.eye(4); m[:3, :3] = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) * s; m[:3, 3] = x, y, z; return m
class Kit:
    """Triangles by material: corner points, texture coordinates, normals, and a brightness for each corner."""
    def __init__(self): self.data = {}
    def tri(self, mat, P, UV=None, N=None, T=1.0, tile=None):
        P = np.asarray(P, float).reshape(-1, 3, 3); T = np.broadcast_to(np.asarray(T, float), (len(P), 3)); F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(F, axis=1); ok = L > 1e-9; P, T, F = P[ok], T[ok], F[ok] / L[ok, None]
        if N is None: N = np.repeat(F[:, None], 3, 1)
        else: N = np.asarray(N, float)[ok]
        if UV is None:
            t = np.stack([-F[:, 1], F[:, 0], np.zeros(len(F))], 1); l = np.linalg.norm(t, axis=1, keepdims=True); t = np.where(l > .05, t / np.maximum(l, 1e-9), [1., 0, 0]); w = np.cross(F, t); UV = np.stack([np.einsum("nci,ni->nc", P, t), np.einsum("nci,ni->nc", P, w)], -1) / (tile or TILE[mat])
        else: UV = np.asarray(UV, float)[ok]
        self.data.setdefault(mat, []).append((P, UV, N, T)); return self
    def quad(self, mat, Q, UV=None, N=None, T=1.0, tile=None):
        Q = np.asarray(Q, float).reshape(-1, 4, 3); i = [0, 1, 2, 0, 2, 3]; n = len(Q); T = np.broadcast_to(np.asarray(T, float), (n, 4)); f = lambda a, k: None if a is None else np.asarray(a, float).reshape(n, 4, k)[:, i].reshape(-1, 3, k); return self.tri(mat, f(Q, 3), f(UV, 2), f(N, 3), T[:, i].reshape(-1, 3), tile)
    def fan(self, mat, pts, T=1.0, tile=None):
        """Any flat outline, counter-clockwise from the side it faces."""
        k = mathutils.geometry.tessellate_polygon([[Vector(p) for p in pts]]); pts = np.array(pts, float); q = pts[np.array(k)]; want = sum(np.cross(pts[i - 1] - pts[0], pts[i] - pts[0]) for i in range(2, len(pts))); F = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); bad = F @ want < 0; q[bad] = q[bad][:, ::-1]; return self.tri(mat, q, T=T, tile=tile)
    def box(self, mat, x0, x1, y0, y1, z0, z1, skip="", T=1.0, foot=None, tile=None):
        """skip: faces left out, any of f(ront) b(ack) l(eft) r(ight) t(op) u(nder). foot: brightness of the lower edge."""
        g = T if foot is None else foot; Q = dict(f=((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), b=((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), l=((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), r=((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), t=((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), u=((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)))
        k = [n for n in Q if n not in skip]; return self.quad(mat, [Q[n] for n in k], T=[(T,) * 4 if n == "t" else (g,) * 4 if n == "u" else (g, g, T, T) for n in k], tile=tile)
    def lathe(self, mat, line, seg, turn=0, flat=False, cap=True, tile=None, x=0, y=0, strips=(), wrap=None):
        """line: (radius, height, brightness), listed upwards. flat: a many-sided block. strips: {band: relief strip}."""
        L = np.array([(*p, 1.0)[:3] for p in line], float); a = np.linspace(0, 2 * math.pi, seg + 1) + math.radians(turn); C = np.stack([np.cos(a), np.sin(a)], 1); r, z, t = L.T; d = np.diff(L[:, :2], axis=0); m = np.stack([d[:, 1], -d[:, 0]], 1); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); s = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))]); tile = tile or TILE[mat]; u = np.linspace(0, 1, seg + 1) * (wrap or 2 * math.pi * r.max() / tile)
        for i in range(len(L) - 1):
            lo = m[i] + m[i - 1] if i and m[i] @ m[i - 1] > .55 else m[i]; hi = m[i] + m[i + 1] if i + 1 < len(m) and m[i] @ m[i + 1] > .55 else m[i]; lo, hi = lo / np.linalg.norm(lo), hi / np.linalg.norm(hi)
            P = lambda k: np.stack([x + r[k] * C[:, 0], y + r[k] * C[:, 1], np.full(seg + 1, z[k])], 1); A, B = P(i), P(i + 1); V = lambda n: np.stack([C[:, 0] * n[0], C[:, 1] * n[0], np.full(seg + 1, n[1])], 1); j = lambda p, q: np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1); q = i in strips
            v0, v1 = (((strips[i] + .015) / 4, (strips[i] + .985) / 4) if q else (s[i] / tile, s[i + 1] / tile)); uu = np.linspace(0, 1, seg + 1) * round(2 * math.pi * r[i] / 2) / PANELS if q else u; W = lambda v: np.stack([uu, np.full(seg + 1, v)], 1)
            self.quad(CARVING if q else mat, j(A, B), j(W(v0), W(v1)), None if flat else j(V(lo), V(hi)), np.array([t[i], t[i], t[i + 1], t[i + 1]]))
        if cap and r[-1] > .001: self.tri(mat, [((x, y, z[-1]), (x + r[-1] * C[k, 0], y + r[-1] * C[k, 1], z[-1]), (x + r[-1] * C[k + 1, 0], y + r[-1] * C[k + 1, 1], z[-1])) for k in range(seg)], T=t[-1], tile=tile)
        return self
    def sweep(self, path, profile, mat=ANDESITE, strips=(), start=0.0):
        """Pulls a wall profile along an outline whose outside is on the right. profile: (outwards, height, brightness) listed so that the face looks out. strips: {band: relief strip}."""
        p = np.array(path, float); e = np.diff(p, axis=0); l = np.linalg.norm(e, axis=1); n = np.stack([e[:, 1], -e[:, 0]], 1) / l[:, None]; k = np.concatenate([n[:1], (n[:-1] + n[1:]) / (1 + (n[:-1] * n[1:]).sum(1))[:, None], n[-1:]]); s = start + np.concatenate([[0], np.cumsum(l)]); pr = np.array([(*q, 1.0)[:3] for q in profile], float); w = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr[:, :2], axis=0).T))]); R = np.random.default_rng(int(abs(p).sum() * 10) % 9999)
        for i in range(len(pr) - 1):
            (d0, z0, t0), (d1, z1, t1) = pr[i], pr[i + 1]; A, B = [np.column_stack([p + k * d, np.full(len(p), z)]) for d, z in ((d0, z0), (d1, z1))]; Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); q = i in strips; g = np.array([t0, t0, t1, t1])
            if q: c = np.maximum(1, np.round(l)) / PANELS / 2 if strips[i] == 2 else np.maximum(1, np.round(l / 2)) / PANELS; u0 = R.integers(0, PANELS, len(l)) / PANELS; v0, v1 = (strips[i] + .015) / 4, (strips[i] + .985) / 4; UV = np.stack([np.stack([u0, np.full(len(l), v0)], 1), np.stack([u0 + c, np.full(len(l), v0)], 1), np.stack([u0 + c, np.full(len(l), v1)], 1), np.stack([u0, np.full(len(l), v1)], 1)], 1)
            else: v0, v1 = w[i] / TILE[mat], w[i + 1] / TILE[mat]; a, b = s[:-1] / TILE[mat], s[1:] / TILE[mat]; f = np.ones(len(l)); UV = np.stack([np.stack([a, f * v0], 1), np.stack([b, f * v0], 1), np.stack([b, f * v1], 1), np.stack([a, f * v1], 1)], 1)
            self.quad(CARVING if q else mat, Q, UV, T=g)
        return self
    def joined(self): return {m: tuple(np.concatenate([p[i] for p in parts]) for i in range(4)) for m, parts in self.data.items()}
    def stamp(self, kit, places, tint=None, shift=True, seed=1):
        """Copies a finished kit to every place (4 x 4 matrices), each with its own brightness and its own piece of the texture."""
        M = np.asarray(places, float).reshape(-1, 4, 4); n = len(M); r = np.random.default_rng(seed); tint = np.broadcast_to(1.0 if tint is None else np.asarray(tint, float), (n,)); R = M[:, :3, :3]; S = np.linalg.norm(R[:, :, 0], axis=1)
        for m, (P, UV, N, T) in kit.joined().items():
            c = len(P); q = np.einsum("kij,ncj->knci", R, P) + M[:, None, None, :3, 3]; o = np.einsum("kij,ncj->knci", R / S[:, None, None], N); u = np.repeat(UV[None], n, 0)
            if shift and m in (ANDESITE, STONE, HOLLOW): u = u + r.random((n, 1, 1, 2)).round(3)
            self.data.setdefault(m, []).append((q.reshape(-1, 3, 3), u.reshape(-1, 3, 2), o.reshape(-1, 3, 3), (T[None] * tint[:, None, None]).reshape(-1, 3)))
        return self
    def count(self): return sum(len(p[0]) for parts in self.data.values() for p in parts)
    def mesh(self, name):
        """Blender mesh; corners that share a point, a normal, and a texture coordinate are joined again by the exporter."""
        J = self.joined(); P, UV, N, T = [np.concatenate([J[m][i] for m in J]) for i in range(4)]; V, inv = np.unique(np.round(P.reshape(-1, 3), 5), axis=0, return_inverse=True); inv = inv.reshape(-1, 3); ok = (inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2]); mat = np.concatenate([np.full(len(J[m][0]), i) for i, m in enumerate(J)])[ok]; inv, UV, N, T = inv[ok], UV[ok], N[ok], T[ok]; n = len(inv)
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", inv.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32))
        for m in J: me.materials.append(bpy.data.materials[m])
        me.polygons.foreach_set("material_index", mat.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.uv_layers.new(name="UVMap").data.foreach_set("uv", UV.astype(np.float32).ravel())
        c = np.ones((3 * n, 4), np.float32); c[:, :3] = np.clip(T.reshape(-1, 1), 0, 1); me.color_attributes.new("Color", "BYTE_COLOR", "CORNER").data.foreach_set("color", c.ravel()); me.update(calc_edges=True); me.normals_split_custom_set(np.array(N.reshape(-1, 3), np.float32)); return me
class Temple:
    """What export_landmark asks for: named parts, each one a Kit. Repeated pieces are remembered, so that the .blend file can keep them as separate objects."""
    def __init__(self, level): self.level, self.parts, self.copies = level, {}, []; surfaces(level)
    def pick(self, *q): return q[min(self.level, len(q) - 1)]
    def part(self, name): return self.parts.setdefault(name, Kit())
    def copy(self, part, name, kit, places, tint=None): self.part(part); self.copies.append((part, name, kit, np.asarray(places, float).reshape(-1, 4, 4), tint))
    def add(self, name, me): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    def objects(self):
        whole = {n: Kit() for n in self.parts}
        for n, k in self.parts.items(): whole[n].data = {m: list(v) for m, v in k.data.items()}
        for i, (part, _, kit, places, tint) in enumerate(self.copies): whole[part].stamp(kit, places, tint, seed=i + 1)
        return [self.add(n, k.mesh(n)) for n, k in whole.items() if k.data]
    def save(self, path, name):
        """Saves the full model as a Blender file: every stupa, niche, and statue is its own object, and repeats share one mesh."""
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        root = self.add(name, None); obs = [self.add(n, k.mesh(n)) for n, k in self.parts.items() if k.data]
        for part, label, kit, places, _ in self.copies:
            me = kit.mesh(label)
            for i, m in enumerate(places): o = self.add(f"{label}_{i + 1:03d}" if len(places) > 1 else label, me); o.matrix_world = Matrix(m.tolist()); obs.append(o)
        for o in obs: o.parent = root
        bpy.data.orphans_purge(do_recursive=True); import shutil, tempfile; tmp = tempfile.mkdtemp(dir="/tmp")
        for im in [i for i in bpy.data.images if i.packed_file]:  # pictures go in as JPEG, a quarter of the size
            n, (w, h), space = im.name, im.size, im.colorspace_settings.name; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); raw = bpy.data.images.new("raw", w, h); raw.colorspace_settings.name = space; raw.pixels.foreach_set(px); raw.filepath_raw = f"{tmp}/{n}.jpg"; raw.file_format = "JPEG"; raw.save(quality=92)
            new = bpy.data.images.load(f"{tmp}/{n}.jpg"); new.colorspace_settings.name = space; new.pack(); new.filepath_raw = f"//{n}.jpg"; im.user_remap(new); bpy.data.images.remove(im); bpy.data.images.remove(raw); new.name = n
        bpy.context.preferences.filepaths.save_version = 0; bpy.context.scene.render.filepath = "//"; bpy.ops.wm.save_as_mainfile(filepath=f"{tmp}/{name}.blend", compress=True); shutil.move(f"{tmp}/{name}.blend", path); shutil.rmtree(tmp); print("BLEND", len(obs), "objects")

# ---------------------------------------------------------------- sculpture
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
class Clay:
    """A figure made of rounded cones that melt together."""
    cut = None  # distance to a hollow, such as an open mouth
    def __init__(self): self.items = []
    def cone(self, a, b, ra, rb=None, k=.04): self.items.append((np.array(a, float), np.array(b, float), ra, ra if rb is None else rb, k)); return self
    def pair(self, a, b, ra, rb=None, k=.04): self.cone(a, b, ra, rb, k); f = lambda p: (-p[0], p[1], p[2]); return self.cone(f(a), f(b), ra, rb, k)
    def path(self, pts, k=.03, pair=False):
        for (*a, ra), (*b, rb) in zip(pts, pts[1:]): (self.pair if pair else self.cone)(a, b, ra, rb, k)
        return self
    def field(self, x, y, z):
        d = None
        for a, b, ra, rb, k in self.items:
            e = b - a; l = e @ e; px, py, pz = x - a[0], y - a[1], z - a[2]; t = np.clip((px * e[0] + py * e[1] + pz * e[2]) / l, 0, 1) if l > 1e-9 else 0; q = np.sqrt((px - t * e[0]) ** 2 + (py - t * e[1]) ** 2 + (pz - t * e[2]) ** 2) - (ra + (rb - ra) * t); d = q if d is None else smin(d, q, k)
        return d
    def kit(self, tris, voxel=.02, floor=None, bump=None, dark=.55, mat=STONE):
        """The finished figure with about this many triangles, darker in its hollows. floor: everything below is cut away."""
        lo = np.min([np.minimum(a - ra, b - rb) for a, b, ra, rb, _ in self.items], 0) - 3 * voxel; hi = np.max([np.maximum(a + ra, b + rb) for a, b, ra, rb, _ in self.items], 0) + 3 * voxel; n = np.ceil((hi - lo) / voxel).astype(int); X, Y, Z = np.meshgrid(*[lo[i] + np.arange(n[i]) * voxel for i in range(3)], indexing="ij", sparse=True); f = self.field(X, Y, Z) + (bump(X, Y, Z) if bump else 0)
        if floor is not None: f = np.maximum(f, floor - Z)
        if self.cut: f = np.maximum(f, -self.cut(X, Y, Z))
        g = openvdb.FloatGrid(9.0); g.copyFromArray(np.asarray(f, np.float32)); V, F = g.convertToQuads(0.0); V = V * voxel + lo; me = bpy.data.meshes.new("clay"); me.from_pydata(V.tolist(), [], np.array(F).tolist()); o = bpy.data.objects.new("clay", me); bpy.context.scene.collection.objects.link(o); me.update(); bpy.context.view_layer.objects.active = o
        c = np.array(me.polygons[0].center); m = np.array(me.polygons[0].normal)
        if self.field(*(c + m * voxel)) < self.field(*(c - m * voxel)): me.flip_normals()
        s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = 2; bpy.ops.object.modifier_apply(modifier="s"); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, tris / (2 * len(me.polygons))); bpy.ops.object.modifier_apply(modifier="d"); me.calc_loop_triangles(); I = np.array([t.vertices for t in me.loop_triangles]); co = np.array([v.co for v in me.vertices]); e = voxel * 1.5
        N = np.stack([self.field(*(co + np.eye(3)[i] * e).T) - self.field(*(co - np.eye(3)[i] * e).T) for i in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); w = .07 * (hi - lo).max(); T = np.clip(self.field(*(co + N * w).T) / w, dark, 1); T = T * np.clip(.8 + .3 * N[:, 2], .7, 1)
        if floor is not None: N[co[:, 2] < floor + voxel * .6] = (0, 0, -1)
        ax = np.abs(N[I].mean(1)).argmax(1); q = co[I]; UV = np.where((ax == 0)[:, None, None], q[..., [1, 2]], np.where((ax == 1)[:, None, None], q[..., [0, 2]], q[..., [0, 1]])) / TILE[mat]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return Kit().tri(mat, q, UV, N[I], T[I])
def buddha(tris, hands="lap", voxel=.02, curls=False):
    """Seated Buddha, 1.05 m tall. hands: lap (meditation), earth (touching the ground), give (open palm), raised, or chest (turning the wheel)."""
    c = Clay(); c.pair((.06, .02, .13), (.38, -.10, .10), .125, .10, .05); c.cone((-.38, -.12, .095), (.12, -.29, .09), .092, .065, .03).cone((.38, -.12, .10), (-.10, -.27, .145), .092, .062, .03); c.cone((0, .05, .16), (0, .04, .46), .175, .165, .06).cone((0, .03, .50), (0, .035, .55), .18, .165, .05); c.pair((.0, .04, .62), (.205, .045, .605), .085, .08, .05)
    c.cone((0, .03, .64), (0, .01, .74), .065, .06, .03).cone((0, -.005, .87), (0, .02, .89), .098, .10, .03).cone((0, -.025, .80), (0, -.02, .84), .072, .085, .03).cone((0, .02, .975), (0, .02, .995), .052, .042, .025); c.pair((.098, .015, .855), (.092, .015, .765), .017, .021, .012); c.cone((0, -.102, .865), (0, -.118, .832), .010, .017, .012).cone((-.02, -.10, .795), (.02, -.10, .795), .013, None, .012); c.pair((.03, -.088, .888), (.062, -.075, .884), .011, .009, .012)
    c.pair((.245, .05, .59), (.30, .07, .35), .072, .056, .03); lap = lambda s: c.path([(s * .30, .07, .35, .055), (s * .20, -.15, .235, .045), (s * .02, -.235, .215, .036)], .02)
    if hands == "lap": lap(1); lap(-1)
    elif hands == "chest":
        for s in (1, -1): c.path([(s * .30, .07, .35, .055), (s * .15, -.14, .42, .042), (s * .035, -.195, .475, .036), (s * .02, -.215, .53, .028)], .02)
    else: lap(1); c.path({"earth": [(-.30, .07, .35, .055), (-.35, -.12, .235, .045), (-.355, -.215, .15, .036), (-.355, -.225, .06, .026)], "give": [(-.30, .07, .35, .055), (-.33, -.13, .235, .045), (-.32, -.25, .195, .038), (-.31, -.335, .16, .028)], "raised": [(-.30, .07, .35, .055), (-.27, -.14, .36, .045), (-.245, -.205, .45, .038), (-.24, -.21, .55, .030)]}[hands], .02)
    def hair(x, y, z): top = np.clip((z - .875 - .25 * np.clip(-y - .02, 0, 1)) / .015, 0, 1); a = np.arctan2(y - .015, x); return -.007 * top * np.clip(np.sin(a * 13) * np.sin(z * 230), 0, 1)
    return c.kit(tris, voxel, .0, hair if curls else None)
def lion(tris):
    """Seated guardian lion with a round mane, 1.25 m tall."""
    c = Clay(); c.cone((0, .22, .34), (0, -.06, .62), .24, .24, .08); c.pair((.17, .24, .20), (.23, .0, .14), .17, .11, .05).pair((.24, -.04, .06), (.24, -.22, .055), .075, .07, .03).pair((.14, -.16, .60), (.15, -.26, .10), .10, .08, .04).pair((.15, -.28, .06), (.15, -.38, .055), .085, .07, .03)
    c.cone((0, -.10, .92), (0, -.02, .90), .33, .27, .05).cone((0, -.20, .70), (0, -.16, .55), .21, .12, .06); c.cone((0, -.28, .96), (0, -.34, .93), .215, .20, .03).pair((.05, -.45, .955), (.10, -.46, .945), .085, .07, .03).cone((0, -.50, 1.0), (0, -.53, .99), .05, .045, .02).pair((.0, -.42, .80), (.09, -.40, .81), .07, .055, .02)
    c.pair((.095, -.47, 1.065), (.095, -.48, 1.065), .048, None, .012).pair((.03, -.45, 1.135), (.15, -.42, 1.15), .035, .03, .015).pair((.23, -.16, 1.17), (.235, -.15, 1.19), .055, .045, .02); c.path([(0, .44, .16, .055), (0, .50, .42, .05), (0, .44, .66, .10), (0, .42, .80, .05)], .04)
    def curls(x, y, z): r = np.sqrt(x * x + (y + .06) ** 2 + (z - .9) ** 2); a = np.arctan2(z - .9, x); on = np.clip((r - .24) / .05, 0, 1) * np.clip((y + .34) / .06, 0, 1) * np.clip((z - .52) / .1, 0, 1); return -.022 * on * np.clip(np.sin(a * 11) * np.sin(y * 42), 0, 1)
    def mouth(x, y, z): q = np.sqrt((x / 1.9) ** 2 + ((y + .53) * .8) ** 2 + ((z - .865) * 1.35) ** 2) - .055; return q
    c.cut = mouth; return c.kit(tris, .02, 0.0, curls)
def makara(tris):
    """Sea monster at the foot of a stair: a compact elephant-like head with its trunk hanging down to a curl. 1.3 m tall."""
    c = Clay(); c.cone((0, .42, .95), (0, .06, .88), .30, .36, .08).cone((0, .30, .30), (0, .10, .30), .34, .34, .12).cone((0, -.12, 1.02), (0, -.06, 1.10), .20, .18, .06); c.pair((.15, -.20, 1.03), (.16, -.22, 1.03), .075, None, .012).pair((.10, -.22, 1.14), (.23, -.14, 1.13), .045, .03, .015)
    c.path([(0, -.24, .95, .17), (0, -.37, .72, .14), (0, -.40, .46, .12), (0, -.46, .24, .10), (0, -.58, .15, .085), (0, -.67, .23, .07), (0, -.62, .32, .055)], .02); c.pair((.31, .06, 1.00), (.40, .16, .62), .10, .13, .025).pair((.36, .10, 1.12), (.40, .22, 1.24), .07, .04, .03); c.pair((.15, -.24, .72), (.20, -.42, .60), .045, .02, .015).pair((.20, -.10, .12), (.21, -.30, .09), .12, .09, .03)
    def rings(x, y, z): on = np.clip((-y - .30) / .04, 0, 1) * np.clip((.14 - np.abs(x)) / .03, 0, 1); return -.010 * on * np.clip(np.sin(z * 75), 0, 1)
    return c.kit(tris, .02, 0.0, rings, dark=.35)
def kala(tris):
    """Guardian face over a gate or a niche, 1 m wide, flat at the back."""
    c = Clay(); c.pair((.0, 0, .30), (.22, 0, .28), .24, .20, .06).pair((.17, -.19, .36), (.17, -.21, .36), .085, None, .02).cone((0, -.20, .30), (0, -.30, .20), .07, .10, .03); c.pair((.0, -.14, .08), (.34, -.08, .12), .075, .06, .03).pair((.34, 0, .34), (.44, .02, .52), .08, .04, .04).cone((0, .0, .50), (0, .02, .78), .16, .03, .06); c.pair((.12, -.18, .02), (.12, -.19, -.05), .03, .018, .02).pair((.05, -.18, .47), (.27, -.16, .50), .035, .03, .02); return c.kit(tris, .025, dark=.4)

# ---------------------------------------------------------------- repeated stones
def pinnacle(level, small=False):
    """Little stupa on a balustrade, 1.1 m tall."""
    if level == 0: return Kit().lathe(STONE, [(.30, 0, .6), (.30, .13, .9), (.245, .19, .8), (.26, .42), (.12, .60, .95), (.065, .66, .9), (.028, 1.1)] if not small else [(.30, 0, .6), (.29, .15, .9), (.255, .42), (.08, .62, .9), (.028, 1.1)], 6, tile=1.6)
    return Kit().lathe(STONE, [(.32, 0, .6), (.27, .42, .95), (.02, 1.1)] if level == 1 and not small else [(.32, 0, .7), (.02, 1.1)], 4, 45, flat=True, cap=False, tile=1.6)
def niche(level, face):
    """Shrine for one Buddha, 1.75 m wide, front at y = 0, with three pinnacles."""
    k = Kit(); A = ANDESITE
    if level: k.box(A, -.85, .85, 0, 1.15, 0, 1.72, "fbu" if level == 1 else "fbu", T=.95, foot=.7); k.quad(FAR, [[(-.85, 0, 0), (.85, 0, 0), (.85, 0, 1.72), (-.85, 0, 1.72)]], [[(0, .5), (.25, .5), (.25, 1), (0, 1)]])
    if level == 2: k.quad(A, [[(.85, 1.15, 0), (-.85, 1.15, 0), (-.85, 1.15, 1.72), (.85, 1.15, 1.72)]], T=.8); k.stamp(pinnacle(2), [spin(0, .57, 1.72, 0, 1.35)]); return k
    if level == 1: k.quad(A, [[(.85, 1.15, 0), (-.85, 1.15, 0), (-.85, 1.15, 1.72), (.85, 1.15, 1.72)]], T=.8); k.box(A, -.6, .6, .1, 1.05, 1.72, 2.1, "bu")
    else:
        n = 7; w, s, top, d, D = .46, 1.05, 1.62, .66, .46; arc = [(w * math.cos(t), s + w * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; k.box(A, -.92, .92, -.08, 1.22, 0, .16, "u", foot=.55); y = 0
        for a in (-1, 1): x0, x1 = sorted((a * w, a * .84)); k.quad(A, [[(x0, y, .16), (x1, y, .16), (x1, y, s), (x0, y, s)]], T=[(.75, .75, 1, 1)]); xs = sorted((a * w, a * .84)); k.quad(A, [[(xs[0], y, s), (xs[1], y, s), (xs[1], y, top), (xs[0], y, top)]]); k.quad(A, [[(a * w, 0, .16), (a * w, d, .16), (a * w, d, s), (a * w, 0, s)][::-a]], T=[(.8, D, D, .8)[::-a]])
        k.quad(A, [[(q[0], 0, q[1]), (p[0], 0, p[1]), (p[0], 0, top), (q[0], 0, top)] for p, q in zip(arc, arc[1:])]); k.quad(A, [[(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], d, q[1]), (p[0], d, p[1])] for p, q in zip(arc, arc[1:])], T=(.7, .7, D, D)); k.quad(A, [[(-w, 0, .162), (w, 0, .162), (w, d, .162), (-w, d, .162)]], T=(.8, .8, D, D)); k.fan(A, [(-w, d, .16), (w, d, .16)] + [(x, d, z) for x, z in arc], T=D + .06)
        o = [((w + .15) * math.cos(t), s + (w + .15) * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; f = -.07; k.quad(STONE, [[(p[0], f, p[1]), (P[0], f, P[1]), (Q[0], f, Q[1]), (q[0], f, q[1])][::-1] for p, q, P, Q in zip(arc, arc[1:], o, o[1:])]); k.quad(STONE, [[(P[0], f, P[1]), (P[0], 0, P[1]), (Q[0], 0, Q[1]), (Q[0], f, Q[1])][::-1] for P, Q in zip(o, o[1:])], T=.85)
        k.box(A, -.84, .84, 0, 1.15, .16, top, "fut", foot=.8); k.box(A, -.95, .95, -.11, 1.25, top, 1.78, "", foot=.6); k.box(A, -.70, .70, .06, 1.08, 1.78, 2.0, "u", foot=.75); k.box(A, -.40, .40, .22, .94, 2.0, 2.18, "u", foot=.75); k.stamp(face, [spin(0, -.02, 1.44, 0, .52)])
    L, S = pinnacle(level), pinnacle(level, True); k.stamp(L, [spin(0, .57, 2.18 if level == 0 else 2.1, 0, 1.12)]); k.stamp(S, [spin(a * .70, .57, 1.78 if level == 0 else 1.72, 0, .80) for a in (-1, 1)]); return k
def lattice(k, mat, radius, z0, z1, rows, n, square=False, thick=.17):
    """Stone net around a bell: diamonds or squares in staggered rows. radius(z) is the bell's outline."""
    dz = (z1 - z0) / rows; da = 2 * math.pi / n; h, v = (.27, .31) if square else (.29, .42); ring = [(-h, -v), (h, -v), (h, v), (-h, v)] if square else [(0, -v), (h, 0), (0, v), (-h, 0)]; P, Q, N, M, U, W, A, B = [], [], [], [], [], [], [], []
    def at(u, w, t=0): a, z = u * da, z0 + w * dz; r = radius(z) - t; return (r * math.cos(a), r * math.sin(a), z)
    def out(u, w): a = u * da; z = z0 + w * dz; s = (radius(z + .02) - radius(z - .02)) / .04; q = math.hypot(1, s); return (math.cos(a) / q, math.sin(a) / q, -s / q)
    tile = 5.0; R = radius(z0); uv = lambda u, w: (u * da * R / tile, (z0 + w * dz) / tile)
    for j in range(rows):
        for i in range(n):
            c, m = i + (.5 if j % 2 else 0), j + .5; e = [(c - .5, m - .5), (c + .5, m - .5), (c + .5, m + .5), (c - .5, m + .5)]; g = [(c + x, m + y) for x, y in ring]
            for a in range(4):
                b = (a + 1) % 4; h_ = (c, e[a][1])  # middle of the upper and lower edge, so that the bell stays round
                T = [(e[a], e[b], g[b]), (e[a], g[b], g[a])] if square and a % 2 else [(e[a], h_, g[a]), (h_, g[b], g[a]), (h_, e[b], g[b])] if square else [(e[a], e[b], g[a]), (e[b], g[b], g[a])] if a % 2 else [(e[a], h_, g[a]), (h_, e[b], g[a]), (e[b], g[b], g[a])]
                for t in T: P.append([at(*q) for q in t]); N.append([out(*q) for q in t]); U.append([uv(*q) for q in t])
                Q.append([at(*g[b]), at(*g[a]), at(*g[a], thick), at(*g[b], thick)][::-1])
    k.tri(mat, P, U, N, .97); k.quad(mat, Q, T=(.32, .32, .62, .62))
def bell(z, r0=1.15, z0=.95, z1=2.02, r1=.86): t = min(1, max(0, (z - z0) / (z1 - z0))); return r0 - (r0 - r1) * t ** 1.9
FOOT = [(1.78, 0, .55), (1.78, .16), (1.68, .17, .7), (1.74, .30), (1.70, .44), (1.56, .52, .9), (1.50, .53, .65), (1.54, .64), (1.46, .78), (1.34, .81, .8), (1.32, .92), (1.10, .95, .5)]
def stupa(level, square=False, fine=False, open_=False):
    """Bell-shaped stupa of pierced stone, 3.5 m tall. square: the kind on the top terrace. open_: taken down to the first row, as one is left on the temple."""
    k = Kit(); seg = 64 if fine else (24, 12, 6)[level]; net = HOLLOW
    if level == 2: return k.lathe(ANDESITE, [(1.76, 0, .6), (1.50, .60, .95), (1.15, .93, .8), (1.10, 1.42, .9)], seg) if open_ else k.lathe(ANDESITE, [(1.76, 0, .6), (1.50, .60, .95), (1.15, .93, .8)], seg, cap=False).tri(FAR, *far_bell(seg)).lathe(ANDESITE, [(.86, 2.02, .9), (.48, 2.3), (.16, 2.45), (.08, 3.45)], seg, cap=False)
    k.lathe(ANDESITE, FOOT if level == 0 else FOOT[::2] + FOOT[-1:], seg, cap=False, tile=5.0)
    if level == 1:
        if open_: k.lathe(ANDESITE, [(1.15, .93, .8), (1.12, 1.40), (.95, 1.40, .9), (.95, 1.0, .3), (0, 1.0, .3)], seg, cap=False); return k
        k.tri(FAR, *far_bell(seg))
    else:
        rows, n = (3, 14) if square else (4, 16); top = 2.02
        if open_: rows, top = 2, .95 + 1.07 * .47
        lattice(k, net, bell, .95, top, rows, n, square)
        if open_: k.lathe(ANDESITE, [(bell(top), top), (bell(top) - .17, top)], 32 if fine else seg, cap=False)
        k.lathe(ANDESITE, [(1.12, .953, .45), (.0, .954, .45)], seg, cap=False)
        if open_: return k
    k.lathe(ANDESITE, [(.86, 2.02, .8), (.90, 2.04, .9), (.84, 2.13), (.70, 2.20), (.50, 2.235, .7)], seg, cap=False, tile=5.0); q = dict(seg=8, turn=22.5, flat=True) if square else dict(seg=4, turn=45, flat=True); w = .52 if square else .66
    k.lathe(ANDESITE, [(w, 2.22, .7), (w, 2.42), (w * .94, 2.46), (w * .94, 2.52)] if level == 0 else [(w, 2.22, .7), (w, 2.52)], **q); k.lathe(STONE, [(.215, 2.50, .7), (.125, 3.40), (.09, 3.46)] if level == 0 else [(.215, 2.50, .7), (.11, 3.46)], 8 if level == 0 else 4, 22.5, flat=True, tile=3.0); return k
def far_bell(seg, z0=.95, z1=2.02):
    a = np.linspace(0, 2 * math.pi, seg + 1); P, U, N = [], [], []; mid = (z0 + z1) / 2; zs = [z0, mid + .15, z1]
    for p, q in zip(zs, zs[1:]):
        for i in range(seg):
            c = [(a[i], p), (a[i + 1], p), (a[i + 1], q), (a[i], q)]; V = [(bell(z) * math.cos(t), bell(z) * math.sin(t), z) for t, z in c]; W = [(t / (2 * math.pi), .5 * (.004 + .992 * (z - z0) / (z1 - z0))) for t, z in c]; M = [(math.cos(t), math.sin(t), .3) for t, z in c]
            for f in ((0, 1, 2), (0, 2, 3)): P.append([V[j] for j in f]); U.append([W[j] for j in f]); N.append([M[j] for j in f])
    N = np.array(N); return P, U, N / np.linalg.norm(N, axis=-1, keepdims=True)
def flight(k, r0, z0, r1, z1, width, level, rise=.27):
    """Steps climbing away from the viewer, from (y = r0, z0) to (y = r1, z1)."""
    n = max(2, round((z1 - z0) / rise)) if level == 0 else max(2, round((z1 - z0) / .55)) if level == 1 else 0; w = width / 2
    if not n: k.quad(ANDESITE, [[(-w, r0, z0), (w, r0, z0), (w, r1, z1), (-w, r1, z1)]], T=.75, tile=6); return
    y = np.linspace(r0, r1, n + 1); z = np.linspace(z0, z1, n + 1); k.quad(ANDESITE, [[(-w, y[i], z[i]), (w, y[i], z[i]), (w, y[i], z[i + 1]), (-w, y[i], z[i + 1])] for i in range(n)], T=(.55, .55, .75, .75)); k.quad(ANDESITE, [[(-w, y[i], z[i + 1]), (w, y[i], z[i + 1]), (w, y[i + 1], z[i + 1]), (-w, y[i + 1], z[i + 1])] for i in range(n)], T=(1, 1, .75, .75))
def cheek(k, x0, x1, y0, z0, y1, z1, level, roll=.34, thick=.55):
    """Side wall of a stair that ends in a roll, as at the foot of each flight."""
    if level == 2: k.quad(ANDESITE, [[(x0, y0, z0), (x1, y0, z0), (x1, y1, z1 + thick), (x0, y1, z1 + thick)]], T=.9); line = [(y0, z0), (y1, z1), (y1, z1 + thick)]
    else:
        n = 8 if level == 0 else 4; c = (y0 + roll, z0 + roll); d = math.atan2(z1 - z0, y1 - y0); a = np.linspace(1.5 * math.pi, .5 * math.pi + d * .9, n + 1); arc = [(c[0] + roll * math.cos(t), c[1] + roll * math.sin(t)) for t in a]; end = (y1, z1 + thick); line = [(y1, z0)] + arc + [end]; top = arc + [end]
        k.quad(ANDESITE, [[(x0, *p), (x1, *p), (x1, *q), (x0, *q)] for p, q in zip(top, top[1:])], T=[(.6 if i < 2 else 1,) * 4 for i in range(len(top) - 1)])
    k.fan(ANDESITE, [(x1, *p) for p in line], T=.85) if level < 2 else k.tri(ANDESITE, [[(x1, *p) for p in line]], T=.85)
    k.fan(ANDESITE, [(x0, *p) for p in line[::-1]], T=.85) if level < 2 else k.tri(ANDESITE, [[(x0, *p) for p in line[::-1]]], T=.85)
def gate(level, H, face):
    """Corbelled gate over a stair; z = 0 is the floor behind it, H the climb in front of it."""
    k = Kit(); A = ANDESITE; y0, y1 = -.55, 1.5; steps = [(.95, -H, 1.45), (.70, 1.45, 1.75), (.45, 1.75, 2.05), (.20, 2.05, 2.32)] if level == 0 else [(.95, -H, 1.45), (.45, 1.45, 2.2)] if level == 1 else [(.95, -H, 2.0)]
    for i, (w, a, b) in enumerate(steps):
        for s in (-1, 1): x0, x1 = sorted((s * w, s * 1.85)); k.box(A, x0, x1, y0, y1, a, b, "t" + ("" if i else "u"), T=.95 if i else 1, foot=.6 if i else .75)
    t = steps[-1][2]
    if level == 0:
        for s in (-1, 1): k.box(A, *sorted((s * 1.05, s * 1.75)), y0 - .10, y0, -.2, 1.2, "bu", foot=.75); k.box(A, *sorted((s * .98, s * 1.98)), y0 - .16, y1 + .1, 1.2, 1.36, "", foot=.6)
    k.box(A, -1.85, 1.85, y0, y1, t, 2.7, "", foot=.45); k.box(A, -2.05, 2.05, y0 - .16, y1 + .16, 2.7, 2.9, "", foot=.6); k.box(A, -1.45, 1.45, y0 + .15, y1 - .15, 2.9, 3.25, "u", foot=.75); k.box(A, -.75, .75, y0 + .4, y1 - .4, 3.25, 3.6, "u", foot=.75); P = pinnacle(level); k.stamp(P, [spin(0, .47, 3.6, 0, 1.5)] + [spin(s * 1.12, .47, 3.25, 0, 1.2) for s in (-1, 1)])
    if level < 2: k.stamp(face, [spin(0, y0 - .02, 2.36, 0, 1.2)])
    return k
def posts(level, H):
    """The two piers of a gate that lost its roof."""
    k = Kit()
    for s in (-1, 1):
        a = lambda p, q: sorted((s * p, s * q)); k.box(ANDESITE, *a(.95, 1.85), -.5, 1.5, -H, 1.55, "u", foot=.7)
        if level < 2: k.box(ANDESITE, *a(.88, 1.95), -.6, 1.6, 1.55, 1.75, "", foot=.6)
        if level == 0: k.box(ANDESITE, *a(1.02, 1.78), -.35, 1.35, 1.75, 1.95, "u", foot=.75)
    return k
