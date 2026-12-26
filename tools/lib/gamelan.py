"""Javanese gamelan in slendro. Same coordinates as scenery.py: x = right, y = back, z = up. The player sits on the -Y side
and has the low notes on the left. All ornaments are drawn here."""
from foodcart import *
PLAIN.update(gilt=("#e2ac3c", 1, .30, {}), cord_red=("#8a1c1b", 0, .8, {}), cord_tan=("#c9ab78", 0, .8, {}), drum_skin=("#dcc79c", 0, .65, {}), felt_red=("#7a201b", 0, .95, {}), skin_worn=("#b89a68", 0, .7, {}), felt_cream=("#d8c8a4", 0, .95, {}), trough_dark=("#1c0f0b", 0, .8, {}), pin_iron=("#4d4338", 1, .45, {}), bamboo_dry=("#c2a566", 0, .55, {}))
LACQUER, HARDWOOD, BRONZE, GOLD = "#481913", "#3a1f18", "#d2a05c", "#e5b04a"

# ---------- Materials ----------
def nodes(name, rgb, arm, height, slope):
    """Material from arrays of any shape: colour, (1, roughness, metal), and a relief that becomes a normal map."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; N = m.node_tree; b = N.nodes["Principled BSDF"]
    gx, gy = ((np.roll(height, -1, a) - np.roll(height, 1, a)) * slope / 2 for a in (1, 0)); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    C, R, H = (N.nodes.new("ShaderNodeTexImage") for _ in range(3)); C.image, R.image, H.image = picture(name + "_color", rgb), picture(name + "_arm", arm, data=True), picture(name + "_normal", n * .5 + .5, data=True); s, q = N.nodes.new("ShaderNodeSeparateColor"), N.nodes.new("ShaderNodeNormalMap")
    for a, c in ((C.outputs[0], b.inputs["Base Color"]), (R.outputs[0], s.inputs[0]), (s.outputs[1], b.inputs["Roughness"]), (s.outputs[2], b.inputs["Metallic"]), (H.outputs[0], q.inputs[1]), (q.outputs[0], b.inputs["Normal"])): N.links.new(a, c)
def arm(rough, metal): return np.dstack([np.ones_like(rough), rough, metal])
def grain(name, colour, rough, seed):
    """Lacquered or oiled wood; the grain runs along v."""
    s = 512; g = clouds(s, 1.15, seed, (12, 1)); f = clouds(s, .5, seed + 1, (30, 1)); SURFACES[name] = (None, .7, "#ffffff", {}); nodes(name, hexa(colour) * (1 + .45 * g + .16 * f)[..., None], arm(np.clip(rough + .12 * g, .1, 1), np.zeros((s, s))), f, .25)
def cast(name, colour, rough, seed):
    """Forged and polished bronze: soft hammer marks and a little tarnish."""
    s = 512; h = clouds(s, 1.9, seed); t = clouds(s, 1.5, seed + 1); SURFACES[name] = (None, .45, "#ffffff", {}); nodes(name, hexa(colour) * np.array([1, .97, .92]) ** np.clip(t * 3, 0, 2)[..., None] * (1 + .10 * t)[..., None], arm(np.clip(rough + .10 * t, .06, 1), np.ones((s, s))), h, 1.4)
class Carver:
    """Relief of rounded strokes; x wraps around so that a frieze repeats."""
    def __init__(self, w, h): self.w, self.h, self.H = w, h, np.zeros((h, w), np.float32)
    def stroke(self, P_, r0, r1=None, high=1.0, swell=False):
        P_ = np.array(P_, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; n = max(2, int(s[-1] / 1.5)); t = np.linspace(0, s[-1], n); X, Y = np.interp(t, s, P_[:, 0]), np.interp(t, s, P_[:, 1]); r1 = r0 if r1 is None else r1
        for x, y, u in zip(X, Y, np.linspace(0, 1, n)):
            r = r1 + (r0 - r1) * math.sin(math.pi * u) ** .7 if swell else r0 + (r1 - r0) * u; r = max(r, 1.2); a = int(math.ceil(r)); iy = np.arange(max(0, int(y) - a), min(self.h, int(y) + a + 2)); ix = np.arange(int(x) - a, int(x) + a + 2)
            if not len(iy): continue
            d = np.hypot(ix[None] - x, iy[:, None] - y) / r; v = np.sqrt(np.clip(1 - d * d, 0, 1)) * high * (.55 + .45 * min(1, r / 9)); q = np.ix_(iy, ix % self.w); self.H[q] = np.maximum(self.H[q], v)
        return self
    def curl(self, x, y, r, start, turn, w=7, turns=1.35):
        """Shoot that rolls up around (x, y), with a bead in its eye."""
        a = np.linspace(0, 1, 60); self.stroke([(x + r * (1 - .86 * q) * math.cos(start + turn * q * turns * 6.283), y + r * (1 - .86 * q) * math.sin(start + turn * q * turns * 6.283)) for q in a], w, w * .55); return self.stroke([(x, y), (x + .1, y)], w * 1.25)
    def leaf(self, x, y, angle, length, w, bow=.5):
        t = np.linspace(0, 1, 12); return self.stroke([(x + length * q * math.cos(angle + bow * q), y + length * q * math.sin(angle + bow * q)) for q in t], w, 1.4, 1, True)
    def flower(self, x, y, r, petals=6, start=0):
        [self.leaf(x, y, start + 6.283 * i / petals, r, r * .24, 0) for i in range(petals)]; return self.stroke([(x, y), (x + .1, y)], r * .27)
    def border(self, inset, w):
        i, W, H = inset, self.w, self.h; [self.stroke(p, w) for p in ([(i, i), (W - i, i)], [(i, H - i), (W - i, H - i)], [(i, i), (i, H - i)], [(W - i, i), (W - i, H - i)])]; return self
    def material(self, name, ground=LACQUER):
        """Gilded relief on lacquer."""
        H = self.H; near = np.clip(sum(np.roll(np.roll(H, i, 0), j, 1) for i in (-4, 0, 4) for j in (-4, 0, 4)) / 4, 0, 1); on = np.clip((H - .10) / .12, 0, 1); v = clouds(256, 1.3, 7); v = np.tile(v, (self.h // 256 + 1, self.w // 256 + 1))[:self.h, :self.w]
        rgb = hexa(ground) * (.95 - .45 * near)[..., None] * (1 - on[..., None]) + hexa(GOLD) * (.62 + .42 * H + .06 * v)[..., None] * on[..., None]; nodes(name, rgb, arm(.42 - .10 * on + .06 * v, on), H, 6)
def frieze():
    c = Carver(1024, 160); t = np.linspace(0, 1024, 200); S = lambda x: 80 + 40 * math.sin(x / 512 * 6.283); c.stroke([(x, S(x)) for x in t], 8)
    for i in range(4):
        x, s = 128 + 256 * i, 1 if i % 2 == 0 else -1; y = 80 - s * 20; c.curl(x, y, 43, s * 1.2, -s, 9); c.flower(x, y, 21, 6, .3)
        for e in (-1, 1):
            q = -s * 1.57; c.leaf(x + e * 72, S(x + e * 72), q + s * e * .10, 66, 12, s * e * .75); c.leaf(x + e * 60, S(x + e * 60), q + s * e * .02, 50, 10, -s * e * .45); c.leaf(x + e * 98, S(x + e * 98), q + s * e * .55, 46, 10, s * e * .9)
            c.leaf(x + e * 118, S(x + e * 118), -q - s * e * .75, 40, 9, -s * e * .7); c.leaf(x + e * 38, y - s * 18, -s * .95 if e > 0 else math.pi + s * .95, 30, 9, s * e * .6)
    c.stroke([(0, 7), (1024, 7)], 4); c.stroke([(0, 153), (1024, 153)], 4); return c
def panel():
    """Lotus between two mirrored pairs of scrolls."""
    c = Carver(512, 256); c.border(9, 6); X, Y = 256, 118
    for i, a in enumerate(np.radians((90, 58, 122, 28, 152))): c.leaf(X, Y - 14, a, (92, 82, 82, 66, 66)[i], (17, 14, 14, 11, 11)[i], 0)
    for a in np.radians((-90, -50, -130, -15, -165)): c.leaf(X, Y - 18, a, 62, 10, 0)
    c.stroke([(X, Y - 14), (X + .1, Y - 14)], 15)
    for e in (-1, 1):
        A = lambda a: a if e > 0 else math.pi - a; P_ = lambda pts: [(X + e * x, y) for x, y in pts]
        c.stroke(P_([(40, 70), (80, 52), (120, 58), (150, 84), (168, 120)]), 8, 7); c.stroke(P_([(52, 150), (84, 172), (110, 176)]), 7, 6); c.curl(X + e * 128, 118, 40, A(-.4), e, 8); c.curl(X + e * 128, 196, 26, A(3.0), -e, 6); c.curl(X + e * 202, 176, 27, A(-1.6), e, 6); c.curl(X + e * 200, 66, 27, A(2.2), -e, 6)
        for x, y, a, l, w, b in ((82, 54, -1.0, 44, 8, .5), (120, 58, -.7, 48, 8, .5), (160, 104, .1, 60, 10, .7), (92, 92, 1.9, 44, 8, -.6), (110, 176, .9, 50, 9, -.8), (168, 140, 1.0, 50, 9, .6), (56, 60, -2.4, 34, 7, .4), (72, 196, 2.2, 44, 8, -.5)): c.leaf(X + e * x, y, A(a), l, w, b * e)
    return c
def crest():
    """Upright ornament for the end boards: a flame-shaped tree of leaves."""
    c = Carver(256, 256); c.border(8, 5); X = 128; c.stroke([(X, 24), (X, 205)], 9, 5)
    for e in (-1, 1):
        A = lambda a: a if e > 0 else math.pi - a
        for y, r in ((64, 30), (132, 27), (194, 19)): c.stroke([(X, y - 34), (X + e * 24, y - 30), (X + e * (34 + r * .9), y - 14)], 7, 6); c.curl(X + e * (38 + r * .5), y, r, A(-.9), e, 6); c.leaf(X + e * (52 + r * .9), y - 8, A(.3), 32, 7, .9 * e); c.leaf(X + e * 12, y - 6, A(1.0), 34, 7, .5 * e)
    c.leaf(X, 196, 1.57, 46, 11, 0); return c
def materials():
    if bpy.data.materials.get("bronze"): return
    cast("bronze", BRONZE, .22, 3); grain("lacquer", LACQUER, .32, 5); grain("hardwood", HARDWOOD, .45, 9); frieze().material("gilt_frieze"); panel().material("gilt_panel", "#2a1512"); crest().material("gilt_crest")

# ---------- Shapes ----------
def bend(P_, n):
    """Smooth curve through the points."""
    P_ = np.array(P_, float); Q = np.vstack([2 * P_[0] - P_[1], P_, 2 * P_[-1] - P_[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in out] + [tuple(P_[-1])]
def turned(m, mat, line, seg=32, detail=0, crisp=35):
    """Lathe that breaks the shading where the outline has a corner."""
    L = np.array(line, float); d = np.diff(L, axis=0); a = np.degrees(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))); k = 0
    for i in range(1, len(L)):
        if i == len(L) - 1 or abs(a[i] - a[i - 1]) > crisp: m.lathe(mat, L[k:i + 1], seg, detail); k = i
def extrude(m, mat, P_, t, detail=0, smooth=38):
    """Board with the outline P_ = [(x, z)], counter-clockwise from the front, centred on y = 0 and t thick."""
    P_ = [p for i, p in enumerate(P_) if math.dist(p, P_[i - 1]) > 1e-5]; n = len(P_); h = t / 2; m.mesh(mat, [(x, -h, z) for x, z in P_], [range(n)], P_, detail); m.mesh(mat, [(x, h, z) for x, z in P_[::-1]], [range(n)], P_[::-1], detail); E = [np.array([P_[(i + 1) % n][1] - P_[i][1], P_[i][0] - P_[(i + 1) % n][0]]) for i in range(n)]; E = [e / np.linalg.norm(e) for e in E]; s = 0; V, F, UV, NO = [], [], [], []
    for i in range(n):
        j = (i + 1) % n; e = E[i]; na = e + E[i - 1] if e @ E[i - 1] > math.cos(math.radians(smooth)) else e; nb = e + E[j] if e @ E[j] > math.cos(math.radians(smooth)) else e; na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb); (ax, az), (bx, bz) = P_[i], P_[j]; k = len(V); l = math.dist(P_[i], P_[j]); V += [(ax, -h, az), (ax, h, az), (bx, h, bz), (bx, -h, bz)]; NO += [(na[0], 0, na[1])] * 2 + [(nb[0], 0, nb[1])] * 2; UV += [(s, -h), (s, h), (s + l, h), (s + l, -h)]; F.append((k, k + 1, k + 2, k + 3)); s += l
    m.mesh(mat, V, F, [(v, u) for u, v in UV], detail, NO, True)
def block(m, mat, c, size, r=.006, detail=0, along="z"): m.box(mat, c, size, detail, along) if m.level >= 2 else rbox(m, mat, c, size, r, detail, along, seg=2)
def gilded(m, x0, x1, z0, z1, d, mat="gilt_frieze", ratio=6.4, rim=.006):
    """Carved panel on the side that faces -y at distance d, inside a thin gold moulding. The frieze repeats, the others fit."""
    w, h = x1 - x0, z1 - z0; u = max(.5, round(w / (h * ratio) * 2) / 2) if mat == "gilt_frieze" else 1; board(m, mat, (x0 + x1) / 2, (z0 + z1) / 2, w, h, -d - .001, uv=(0, 0, u, 1))
    if rim:
        for z in (z0, z1): m.box("gilt", ((x0 + x1) / 2, -d - .001, z), (w + rim, .006, rim), 1, "x")
        for x in (x0, x1): m.box("gilt", (x, -d - .001, (z0 + z1) / 2), (rim, .006, h), 1)
def both(m, f):
    """Runs f for the front and again for the back."""
    for t in (0, 180):
        with m.at(turn=t): f()
def volute(m, x, z, r, y, spin=1):
    """Gold spiral on the rolled top of a board, on both faces."""
    for s in (-1, 1): m.tube("gilt", [(x + r * (1 - .8 * q) * math.cos(-.5 + spin * q * 11), s * y, z + r * (1 - .8 * q) * math.sin(-.5 + spin * q * 11)) for q in np.linspace(0, 1, 40 if m.level == 0 else 20)], [.004] * (40 if m.level == 0 else 20), 6, 1); ball(m, "gilt", x, s * y, z, r * .24, 1, 10)
@part("end_boards")
def end_board(m, side, x, W, H, foot=.13, waist=.055, flare=.10, r=.032, carved=True):
    """End of an instrument: a stepped foot, a hollow outer face, and a top that rolls outwards. x = where the trough stops."""
    n = (7, 4, 2)[min(m.level, 2)]; c = (flare, H - r); arc = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.radians(np.linspace(-35, 165, 3 * n + 1))]; outer = bend([(waist + .012, .062), (waist, H * .36), (waist + .004, H * .56), (waist + (flare - waist) * .55, H * .74), arc[0]], n); inner = bend([arc[-1], (flare * .30, H * .80), (0, H * .66)], n); k = foot
    with m.at(x, 0, 0, turn=0 if side > 0 else 180):
        extrude(m, "lacquer", [(0, .055)] + outer + arc[1:] + inner[1:], W); extrude(m, "lacquer", [(-.012, 0), (k, 0), (k, .026), (k - .022, .034), (k - .022, .046), (k - .042, .056), (-.012, .056)], W + .03)
        if carved: Q = outer[n // 2:-n // 2 or None]; s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(Q, Q[1:])])]; s /= s[-1]; w = W / 2 - .025; m.mesh("gilt_crest", [(p[0] + .0015, y, p[1]) for p in Q for y in (-w, w)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], [(u, v) for v in s for u in (0, 1)], smooth=True)
        volute(m, *c, r * .82, W / 2 + .001); m.box("gilt", (k - .021, 0, .040), (.004, W, .006), 1)
def cord(m, P_, r=.004, mat="cord_red", detail=0): m.tube(mat, P_, r, 6, detail, caps=False)
def bar_shape(w, t, n=4): return [(-w / 2, 0), (w / 2, 0), (w / 2, t * .35)] + [(w * .47 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), t * .45 + t * .55 * math.sin(a) ** .8) for a in np.linspace(.22, math.pi - .22, n)] + [(-w / 2, t * .35)]
def kettle(m, R, H, kind="bonang", seg=36):
    """Knobbed gong that stands on its rim. A bonang is low with a sharp shoulder, a kenong tall with a sloping top."""
    if kind == "kenong": wall, top, k, kh = [(.64, 0), (.70, .10), (.84, .27), (.97, .41), (1, .46)], [(1, .46), (.985, .485), (.80, .62), (.58, .78), (.42, .872)], .21, .87
    else: wall, top, k, kh = [(.78, 0), (.80, .06), (.90, .28), (.99, .50), (1, .55)], [(1, .55), (.975, .605), (.80, .68), (.55, .735), (.32, .755)], .235, .75
    n = (3, 2, 1)[min(m.level, 2)]; z = lambda P_: [(max(0, a) * R, b * H) for a, b in P_]; m.lathe("bronze", z(bend(wall, n)), seg); m.lathe("bronze", z(bend(top, n)), seg)
    q = np.linspace(0, math.pi / 2, (7, 4, 3)[min(m.level, 2)]); rise = 1 - kh; m.lathe("bronze", z([(top[-1][0], top[-1][1]), (k * 1.25, kh - .005), (k * 1.02, kh + .012)]), seg, 1 if m.level < 2 else 0); m.lathe("bronze", z([(k * 1.02, kh - .01), (k, kh + rise * .35)] + [(k * math.cos(a), kh + rise * (.38 + .62 * math.sin(a))) for a in q[1:]]), max(16, seg // 2)); m.lathe("trough_dark", z([(0, .012), (.76, .012)][::1]), 12, 2)
def stick(m, a, b, r0=.009, r1=.007, mat="hardwood"):
    a, b = np.array(a, float), np.array(b, float); m.tube(mat, [a, a + (b - a) * .1, a + (b - a) * .9, b], [r0, r0 * 1.15, r1, r1 * .8], 10)
@part("mallets")
def hammer(m, x, y, z, turn, tilt=0, L=.27):
    """Saron mallet: a wooden hammer. The handle points to -y."""
    with m.at(x, y, z, turn, tilt): stick(m, (0, -L, .004), (0, .02, 0)); e = m.at(roll=90); e.__enter__(); turned(m, "hardwood", [(0, -.052), (.020, -.052), (.024, -.045), (.026, 0), (.024, .045), (.020, .052), (0, .052)], 18); m.lathe("gilt", [(.0265, -.006), (.0275, 0), (.0265, .006)], 18, 1); e.__exit__(None, None, None)
@part("mallets")
def wrapped_stick(m, x, y, z, turn, tilt=0, L=.31):
    """Bonang and kenong mallet: a stick with a head wound in red cord."""
    with m.at(x, y, z, turn, tilt):
        e = m.at(tilt=90); e.__enter__(); turned(m, "hardwood", [(0, -.01), (.010, -.01), (.011, .02), (.008, L * .55), (0, L * .55)], 12); P_ = [(.013, -L * .42), (.017, -L * .42)] + [(.0185 + .0012 * (i % 2), -L * .42 + (L * .42 - .01) * i / 16) for i in ((0, 16) if m.level > 1 else range(17))] + [(.012, -.008)]; turned(m, "cord_red", [(0, -L * .42)] + P_, 14, crisp=70); e.__exit__(None, None, None)
@part("mallets")
def disc_mallet(m, x, y, z, turn, tilt=0, L=.34, felt="felt_red", R=.030):
    """Gambang and gender mallet: a thin stick with a padded disc."""
    with m.at(x, y, z, turn, tilt): stick(m, (0, -L, .004), (0, -R * .7, 0), .006, .005); e = m.at(); e.__enter__(); turned(m, felt, [(R * .80, -.010), (R, -.007), (R, .007), (R * .80, .010)], 20); [m.mesh("hardwood", [(R * .82 * math.cos(a), R * .82 * math.sin(a), s * .0095) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)][::s], [range(12)], [(0, 0)] * 12) for s in (-1, 1)]; e.__exit__(None, None, None)

# ---------- Instruments ----------
@part("trough")
def saron_trough(m, L, W):
    for s in (-1, 1): block(m, "lacquer", (0, s * (W / 2 - .012), .135), (L + .02, .024, .170), .004, along="x"); m.box("lacquer", (0, s * W * .33, .2255), (L, .018, .012), along="x"); cord(m, [(-L / 2, s * W * .33, .235), (L / 2, s * W * .33, .235)], .0045)
    m.box("trough_dark", (0, 0, .075), (L, W - .04, .05)); m.box("lacquer", (0, 0, .062), (L + .01, W - .01, .02), along="x"); both(m, lambda: gilded(m, -L / 2 + .02, L / 2 - .02, .082, .192, W / 2))
@part("bars")
def saron_bars(m, L, W, n=7):
    ws = np.linspace(.092, .076, n); gap = (L - ws.sum()) / (n + .4); x = -L / 2 + gap * .7
    for i, w in enumerate(ws):
        l = W * (1.12 - .17 * i / (n - 1)); t = .024 + .004 * i / (n - 1)
        with m.at(x + w / 2, 0, .2395): extrude(m, "bronze", bar_shape(w, t, 7 if m.level == 0 else 4), l, smooth=30)
        for s in (-1, 1): m.tube("pin_iron", [(x + w / 2, s * W * .33, .23), (x + w / 2, s * W * .33, .2395 + t + .016)], .0028, 6, 1)
        x += w + gap
def saron(m, mallet=True):
    """Saron barung with seven bars."""
    L, W = .70, .245; saron_trough(m, L, W); saron_bars(m, L, W); [end_board(m, s, s * L / 2, W + .01, .345) for s in (-1, 1)]
    if mallet: hammer(m, .07, .035, .298, 62, 5)
@part("rack")
def bonang_frame(m, L, W, n, step):
    for s in (-1, 1): block(m, "lacquer", (0, s * (W / 2 - .016), .165), (L + .02, .032, .150), .005, along="x"); m.box("lacquer", (0, s * (W / 2 - .016), .245), (L, .044, .012), 0, "x")
    m.box("lacquer", (0, 0, .195), (L, .022, .05), along="x"); both(m, lambda: gilded(m, -L / 2 + .03, L / 2 - .03, .105, .222, W / 2))
    for i in range(n + 1): m.box("lacquer", ((i - n / 2) * step, 0, .195), (.020, W - .04, .035), along="y")
@part("cords")
def bonang_cords(m, L, W):
    for s in (-1, 1):
        for e in (-1, 1): y = s * W * .235 + e * .055; cord(m, [(-L / 2, y, .222), (L / 2, y, .222)], .006)
@part("kettles")
def bonang_kettles(m, W, n, step):
    for i in range(n):
        for s in (-1, 1):
            with m.at((i - (n - 1) / 2) * step, s * W * .235, .227, 37 * i): kettle(m, .124 - .0022 * i - (.004 if s > 0 else 0), .150 if s > 0 else .132)
def bonang(m, mallets=True):
    """Bonang barung: two rows of five kettles, the high octave in the far row."""
    n, step = 5, .287; L, W = n * step + .03, .62; bonang_frame(m, L, W, n, step); bonang_cords(m, L, W); bonang_kettles(m, W, n, step); [end_board(m, s, s * L / 2, W, .47, .17, .07, .145, .042) for s in (-1, 1)]
    if mallets: wrapped_stick(m, -.12, -W / 2 - .06, .019, 82); wrapped_stick(m, .30, -W / 2 - .10, .019, 97)
def finial(m, x, y, z, r=.020):
    if m.level > 2: m.tube("gilt", [(x, y, z), (x, y, z + r * 1.5), (x, y, z + r * 2.7)], [r * .6, r, r * .3], 8); return
    with m.at(x, y, z): turned(m, "gilt", [(r * .55, 0), (r * .95, r * .1), (r * .95, r * .35), (r * .5, r * .55), (r * .55, r * .8)] + [(r * (.55 + .45 * math.sin(a) ** .8) if a < 1.57 else r * math.sin(a), r * (1.75 - .95 * math.cos(a))) for a in np.linspace(.15, math.pi, 9)], 16, 0, 60)
@part("boxes")
def kenong_box(m, n, s=.47, h=.285):
    """Row of n open boxes on gold feet."""
    L = n * s; t = .030
    for e in (-1, 1): block(m, "lacquer", (0, e * (s / 2 - t / 2), .045 + (h - .045) / 2), (L, t, h - .045), .005, along="x")
    for i in range(n + 1): x = min(max((i - n / 2) * s, -L / 2 + t / 2), L / 2 - t / 2); block(m, "lacquer", (x, 0, .045 + (h - .045) / 2), (t, s - 2 * t, h - .045), .004, along="y")
    m.box("trough_dark", (0, 0, .06), (L - .02, s - .02, .02)); [gilded(m, (i - n / 2) * s + .045, (i + 1 - n / 2) * s - .045, .080, h - .030, s / 2, "gilt_panel") for i in range(n)]
    with m.at(turn=180): [gilded(m, (i - n / 2) * s + .045, (i + 1 - n / 2) * s - .045, .080, h - .030, s / 2, "gilt_panel") for i in range(n)]
    for turn in (90, 270):
        with m.at(turn=turn): gilded(m, -s / 2 + .045, s / 2 - .045, .080, h - .030, L / 2, "gilt_panel")
    for i in range(n + 1):
        for e in (-1, 1): x = min(max((i - n / 2) * s, -L / 2 + .030), L / 2 - .030); y = e * (s / 2 - .030); e2 = m.at(x, y, 0); e2.__enter__(); turned(m, "gilt", [(.012, 0), (.022, .008), (.024, .022), (.016, .034), (.022, .046)], 14, 0, 60); e2.__exit__(None, None, None); block(m, "lacquer", (x, y, h + .012), (.040, .040, .026), .006); finial(m, x, y, h + .025)
@part("cords")
def kenong_cords(m, n, R, s=.47, h=.285):
    """Red cords from the corner knobs to the kettle, which hangs in them."""
    for i in range(n):
        x = (i - (n - 1) / 2) * s; c = s / 2 - .030
        for a in (45, 135, 225, 315):
            p = np.array([x + math.copysign(c, math.cos(math.radians(a))), math.copysign(c, math.sin(math.radians(a))), h + .030])
            for d in (-34, 34): b = math.radians(a + d); q = np.array([x + R * .80 * math.cos(b), R * .80 * math.sin(b), h - .055]); cord(m, [p, q] if m.level > 1 else [p, p * .45 + q * .55 + (0, 0, -.004), q, (x + R * .72 * math.cos(b), R * .72 * math.sin(b), h - .115)], .0055)
            m.tube("cord_red", [(p[0] + .017 * math.cos(t), p[1] + .017 * math.sin(t), h + .031) for t in np.linspace(0, 6.283, 11)], .005, 5, 1, caps=False)
@part("kettles")
def kenong_kettles(m, sizes, s=.47):
    for i, R in enumerate(sizes):
        with m.at((i - (len(sizes) - 1) / 2) * s, 0, .130, 50 * i): kettle(m, R, R * 2.02, "kenong", 44)
def kenong(m, mallet=True):
    """Five kenong in a shallow U around the player."""
    R = [.180, .177, .174, .171, .168]; s = .47
    for x, y, turn, q in ((0, .16, 0, R[1:4]), (-1.5 * s - .245, -.10, 90, R[:1]), (1.5 * s + .245, -.10, -90, R[4:])):
        with m.at(x, y, 0, turn): kenong_box(m, len(q)); kenong_cords(m, len(q), sum(q) / len(q)); kenong_kettles(m, q)
    if mallet: wrapped_stick(m, .12, -.22, .020, 75, L=.36)
def gong_shape(m, R, D, seg=56):
    """Hanging gong, face to -y: knob, raised ring, turned-back rim, and the hollow behind."""
    seg = max(seg, 12 << m.level)
    with m.at(tilt=90):
        f = D / 2; n = (8, 5, 3)[min(m.level, 2)]; q = np.linspace(0, math.pi / 2, n); m.lathe("bronze", [(R * .87, -f), (R * .92, -f * .3), (R * .965, f * .45)] + [(R * (.965 + .035 * math.sin(a * 2) - .03 * (1 - math.cos(a))), f * (.45 + .55 * math.sin(a))) for a in q[1:]], seg)
        m.lathe("bronze", [(R * .935, f), (R * .66, f * 1.02), (R * .60, f * 1.03)], seg); turned(m, "bronze", [(R * .60, f * 1.03), (R * .575, f * 1.03 + R * .022), (R * .30, f * 1.03 + R * .040), (R * .185, f * 1.03 + R * .040)], seg, 0, 25); z = f * 1.03 + R * .035
        m.lathe("bronze", [(R * .185, z)] + [(R * .170 * math.cos(a) ** .8 if a < 1.57 else 0, z + R * (.025 + .115 * math.sin(a))) for a in q], max(20, seg // 2)); w = R * .025
        m.lathe("bronze", [(0, f - w), (R * .90, f - w)], seg); m.lathe("bronze", [(R * .93, f - w), (R * .845, -f)] if m.level > 1 else [(R * .93, f - w), (R * .895, -f * .3), (R * .845, -f)], seg); m.lathe("bronze", [(R * .845, -f), (R * .87, -f)], seg, 1)
@part("gongs")
def hang(m, x, z, R, D, beam):
    """Gong on a doubled red cord over the beam."""
    with m.at(x, 0, z, roll=0): gong_shape(m, R, D, 64 if R > .3 else 44)
    for s in (-1, 1): a = math.radians(90 - s * 24); p = (x + R * .90 * math.cos(a), D * .10, z + R * .90 * math.sin(a)); t = x + s * R * .30; r = .007 if R > .3 else .0045; cord(m, [(p[0], D * .10 + .02, p[2] - .02), p, (t, .046, beam - .02), (t, .040, beam + .045), (t, 0, beam + .060), (t, -.040, beam + .045), (t, -.046, beam - .02), (p[0], -D * .02, p[2] + .012), (p[0], D * .02, p[2] - .012)], r)
@part("naga")
def naga(m, side, x0, x1, z):
    """Crowned serpent along the top of the beam, its tail at the middle and its head at the end."""
    n = (90, 44, 22)[min(m.level, 2)]; u = np.linspace(0, 1, n); X = x0 + (x1 - x0) * u; wave = .052 * np.sin(u * 6.283 * 2.5 - .4) * np.clip(u * 5, .25, 1); Z = z + .072 + wave; neck = np.clip((u - .86) / .14, 0, 1); Z = Z * (1 - neck) + (z + .10 + .17 * neck) * neck; X = X - side * .05 * np.sin(neck * math.pi); r = .011 + .029 * np.sin(np.clip(u * 1.25, 0, 1) * math.pi / 2); r = r * (1 - .25 * neck); m.tube("gilt", np.c_[X, np.zeros(n), Z], r, 12)
    d = np.gradient(np.c_[X, Z], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.c_[-d[:, 1], d[:, 0]] * side
    for i in range(n // 12, n - 2, max(1, n // 30)): p = np.array([X[i], Z[i]]) + up[i] * r[i] * .8; h = .028; a, b, c = p - d[i] * .013, p + d[i] * .013, p + up[i] * h - d[i] * side * side * .012; [m.mesh("gilt", [(q[0], y, q[1]) for q in (T if (s_ > 0) else T[::-1])], [(0, 1, 2)], [(0, 0)] * 3, 1) for T, y, s_ in (((a, b, c), -.003, side), ((a, b, c), .003, -side))]
    with m.at(X[-1], 0, Z[-1], turn=0 if side > 0 else 180):
        m.M = m.M @ Matrix.Scale(1.35, 4)
        m.tube("gilt", [(-.02, 0, -.015), (.02, 0, .012), (.065, 0, .012), (.105, 0, .004), (.125, 0, .012)], [.026, .036, .030, .020, .009], 12); m.tube("gilt", [(.01, 0, -.012), (.055, 0, -.028), (.095, 0, -.026)], [.022, .015, .006], 10); m.tube("cord_red", [(.03, 0, -.010), (.09, 0, -.012), (.125, 0, -.022)], [.008, .006, .002], 6, 1); ball(m, "gilt", .118, 0, .020, .011, 1, 8)
        for s in (-1, 1): ball(m, "trough_dark", .052, s * .027, .024, .008, 1, 8); m.tube("gilt", [(.0, s * .025, .012), (-.035, s * .048, .030), (-.060, s * .050, .060)], [.012, .009, .001], 6, 1); m.tube("gilt", [(.085, s * .012, -.006), (.092, s * .013, -.020)], [.004, .001], 5, 1)
        for i, (a, h) in enumerate(((-.035, .05), (-.012, .07), (.014, .058), (.036, .038))): m.tube("gilt", [(a, 0, .034), (a - .010, 0, .034 + h * .6), (a - .004, 0, .034 + h)], [.013, .009, .001], 8, 1 if i % 2 else 0)
@part("stand")
def gayor(m, W, beam):
    """Gong rack: turned posts on long feet, a lacquered beam with gold knobs, and a lotus in the middle."""
    for s in (-1, 1):
        x = s * W / 2; e = m.at(x, 0, 0, 90); e.__enter__(); n = (6, 4, 2)[min(m.level, 2)]; half = bend([(.40, .035), (.37, .085), (.28, .095), (.16, .12), (.075, .20)], n); extrude(m, "lacquer", [(-.40, 0), (.40, 0)] + half + [(-a, b) for a, b in half[::-1]], .10)
        [volute(m, q * .345, .052, .026, .051, q) for q in (-1, 1)]; both(m, lambda: board(m, "gilt_crest", 0, .118, .13, .13, -.0515)); e.__exit__(None, None, None)
        with m.at(x, 0, 0):
            k = beam - .046; block(m, "lacquer", (0, 0, .27), (.10, .10, .17), .008); turned(m, "lacquer", [(.046, .35), (.030, .40), (.040, .50), (.047, .66), (.040, .84), (.028, .96), (.040, 1.02), (.040, 1.08), (.028, 1.14), (.044, 1.30), (.046, k - .30)], 24, 0, 50)
            for z in (.395, .955, 1.145): e = m.at(0, 0, z); e.__enter__(); m.lathe("gilt", [(.030, -.014), (.042, -.009), (.045, 0), (.042, .009), (.030, .014)], 22); e.__exit__(None, None, None)
            block(m, "lacquer", (0, 0, k - .15), (.10, .10, .32), .008)
            for t in (0, 90, 180, 270):
                with m.at(turn=t): board(m, "gilt_crest", 0, k - .15, .084, .27, -.0515)
    e = m.at(0, 0, beam); e.__enter__(); block(m, "lacquer", (0, 0, 0), (W + .42, .082, .092), .014, along="x")
    for s in (-1, 1): q = m.at(s * (W / 2 + .21), 0, 0, roll=90 * s); q.__enter__(); turned(m, "gilt", [(.045, -.02), (.052, -.01), (.052, .012), (.030, .024), (.034, .034), (.058, .062), (.062, .085), (.050, .112), (.022, .132), (.010, .150), (0, .158)], 24, 0, 60); q.__exit__(None, None, None)
    q = m.at(0, 0, .046); q.__enter__(); P_ = bend([(-.13, 0), (.13, 0)], 1) + bend([(.15, .05), (.11, .09), (.09, .16), (.045, .19), (0, .25)], 5 if m.level == 0 else 2); P_ = P_ + [(-a, b) for a, b in P_[2:-1][::-1]]; extrude(m, "gilt", P_, .034); both(m, lambda: board(m, "gilt_crest", 0, .10, .16, .17, -.0185)); q.__exit__(None, None, None); e.__exit__(None, None, None)
@part("mallets")
def gong_mallet(m, x, y, turn):
    with m.at(x, y, .078, turn): stick(m, (0, -.36, -.055), (0, -.02, 0), .015, .013); ball(m, "felt_red", 0, 0, 0, .076, 0, 22); e = m.at(0, 0, 0, tilt=98); e.__enter__(); m.lathe("cord_tan", [(.030, .060), (.040, .062), (.040, .074), (.028, .080)], 16, 1); e.__exit__(None, None, None); cord(m, [(0, -.35, -.053), (.03, -.40, -.068), (0, -.43, -.071), (-.03, -.40, -.068), (0, -.35, -.053)], .004, detail=1)
def gong(m, mallet=True):
    """Gong ageng, gong suwukan, and five kempul on one rack."""
    W, beam = 2.96, 1.80; gayor(m, W, beam); [naga(m, s, s * .17, s * (W / 2 + .10), beam + .046) for s in (-1, 1)]
    for x, z, R, D in ((-.965, .74, .44, .255), (1.045, .80, .35, .205), (-.58, 1.375, .235, .150), (.08, 1.385, .230, .148), (.70, 1.395, .225, .145), (-.248, .74, .250, .160), (.392, .75, .240, .155)): hang(m, x, z, R, D, beam)
    if mallet: gong_mallet(m, -.62, -.46, 65)
@part("trough")
def gambang_trough(m, L, w0, w1):
    """Boat-shaped box: the ends sweep up and it narrows towards the high notes."""
    n = (6, 4, 2)[min(m.level, 2)]; a = L / 2; arc = lambda s: bend([(s * (a - .13), .050), (s * (a - .085), .10), (s * (a - .055), .20), (s * (a + .010), .315), (s * (a + .045), .345)], n); right, left = arc(1), arc(-1); top = bend([(a + .030, .365), (a - .02, .345), (a - .075, .262), (a - .12, .245)], n); turn = math.degrees(math.atan2(w0 - w1, L))
    for s in (-1, 1):
        with m.at(0, s * (w0 + w1) / 2, 0, -s * turn): extrude(m, "lacquer", right + top + [(-x, z) for x, z in top[::-1]] + left[::-1][:-1] + left[:1], .024)
        with m.at(0, s * (w0 + w1) / 2, 0, -s * turn + (0 if s < 0 else 180)): gilded(m, -a + .13, a - .13, .085, .205, .012)
        cord(m, [(-a + .10, s * (w0 - .035), .258), (a - .10, s * (w1 - .030), .258)], .012, "felt_red"); m.beam("lacquer", (-a + .10, s * (w0 - .035), .238), (a - .10, s * (w1 - .030), .238), .020, .026)
    loft(m, "trough_dark", [[(-a + .10, -w0, z), (a - .10, -w1, z), (a - .10, w1, z), (-a + .10, w0, z)] for z in (.06, .10)])
    for s, w in ((-1, w0), (1, w1)):  # curved end boards between the sides
        Q = arc(s) + [(s * (a + .030), .365)]; V = [(x, y, z) for x, z in Q for y in (-w * s, w * s)]; m.mesh("lacquer", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], [(p[1], p[2]) for p in V], smooth=False); V = [(x - s * .022, y, z) for x, z in Q for y in (w * s, -w * s)]; m.mesh("lacquer", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], [(p[1], p[2]) for p in V]); m.tube("gilt", [(s * (a + .038), -w - .014, .357), (s * (a + .038), w + .014, .357)], .014, 12)
    for z, e, h in ((.012, .0, .024), (.036, .022, .024)): q = a - .09 - e; f, g = w0 + .045 - e, w1 + .045 - e; loft(m, "lacquer", [[(-q, -f, k), (q, -g, k), (q, g, k), (-q, f, k)] for k in (z - h / 2, z + h / 2)])
@part("bars")
def gambang_bars(m, L, w0, w1, n):
    step = (L - .25) / n
    for i in range(n):
        u = (i + .5) / n; x = -L / 2 + .125 + step * (i + .5); l = .56 - .25 * u; w = step - .008
        with m.at(x, 0, .270): extrude(m, "hardwood", bar_shape(w, .024 - .004 * u, 5 if m.level == 0 else 3), l, smooth=30)
        q = w0 - .035 + (w1 + .005 - w0) * u; [m.tube("pin_iron", [(x + step / 2, s * q, .25), (x + step / 2, s * q, .305)], .0022, 5, 1) for s in (-1, 1)] if i < n - 1 else None
def gambang(m, mallets=True):
    """Gambang with twenty wooden bars."""
    L, w0, w1 = 1.42, .215, .135; gambang_trough(m, L, w0, w1); gambang_bars(m, L, w0, w1, 20)
    if mallets: disc_mallet(m, -.18, .10, .309, 24); disc_mallet(m, .16, .09, .308, -18)
@part("rack")
def gender_frame(m, L, W):
    for s in (-1, 1): block(m, "lacquer", (0, s * (W / 2 - .011), .140), (L + .02, .022, .150), .004, along="x"); block(m, "lacquer", (0, s * (W / 2 - .011), .318), (L + .02, .020, .020), .004, along="x"); [m.box("lacquer", (x, s * (W / 2 - .011), .262), (.016, .014, .10)) for x in np.linspace(-L / 2 + .01, L / 2 - .01, 6)]
    m.box("lacquer", (0, 0, .065), (L + .01, W - .01, .018), along="x"); both(m, lambda: gilded(m, -L / 2 + .02, L / 2 - .02, .085, .198, W / 2))
@part("resonators")
def gender_tubes(m, L, n, step):
    for i in range(n):
        r = .027 - .006 * i / (n - 1); h = .245 - .05 * i / (n - 1)
        with m.at((i - (n - 1) / 2) * step, 0, .320 - h): turned(m, "bamboo_dry", [(r * .9, 0), (r, .004), (r, h), (r - .003, h)], 18); m.lathe("trough_dark", [(r - .003, h), (r - .004, h - .03), (0, h - .031)][::-1], 14)
@part("bars")
def gender_bars(m, L, W, n, step):
    """Thin faceted bars on two cords, with a small bridge between each pair."""
    z = .372; pts = {-1: [], 1: []}
    for i in range(n):
        x = (i - (n - 1) / 2) * step; w = .053 - .011 * i / (n - 1); l = .215 - .040 * i / (n - 1); t = .0065
        with m.at(x, 0, z): extrude(m, "bronze", [(-w / 2, 0), (w / 2, 0), (w / 2, t * .5), (w * .24, t), (w * .15, t * .72), (-w * .15, t * .72), (-w * .24, t), (-w / 2, t * .5)], l, smooth=5)
        for s in (-1, 1): pts[s] += [(x - step / 2, s * .070, z + .009), (x, s * .070, z - .002)]
    for s in (-1, 1): cord(m, [(-L / 2, s * .070, z + .02)] + pts[s] + [(L / 2, s * .070, z + .02)], .0024)
    for i in range(n + 1):
        x = (i - n / 2) * step
        for s in (-1, 1): m.box("hardwood", (x, s * .070, .345), (.007, .014, .068), 0); m.box("lacquer", (x, s * (.070 + W / 2) / 2, .318), (.007, W / 2 - .070, .012), 1)
def gender(m, mallets=True):
    """Gender barung with fourteen bars."""
    n, step = 14, .066; L, W = n * step + .03, .27; gender_frame(m, L, W); gender_tubes(m, L, n, step); gender_bars(m, L, W, n, step); [end_board(m, s, s * L / 2, W + .01, .475, .14, .055, .095, .034) for s in (-1, 1)]
    if mallets: disc_mallet(m, -.26, .04, .391, 48, 0, .25, "felt_cream", .034); disc_mallet(m, .26, .045, .391, -44, 0, .25, "felt_cream", .034)
def drum(m, L, r0, r1, belly, laces, cords="cord_red"):
    """Barrel drum along x; r1 is the larger head, on the player's right."""
    S = [(-L / 2, r0), (-L * .28, r0 + (belly - r0) * .62), (.02 * L, belly * .985), (L * .14, belly), (L * .34, r1 + (belly - r1) * .52), (L / 2, r1)]; n = (6, 3, 2)[min(m.level, 2)]; C = np.array(bend(S, n)); at = lambda x: float(np.interp(x, C[:, 0], C[:, 1])); part("shell")(lambda m_: rolled(m_, C))(m)
    @part("heads")
    def heads(m):
        for s, r in ((-1, r0), (1, r1)):
            with m.at(s * L / 2, 0, 0, roll=90 * s): m.lathe("drum_skin", [(r + .004, -.030), (r + .005, .002), (r - .004, .008)], 36); m.lathe("drum_skin", [(r - .004, .008), (r * .5, .009), (0, .0095)], 36); m.lathe("skin_worn", [(r * .42, .0098), (0, .0102)], 24, 1); m.tube(cords.replace("red", "tan"), [((r + .009) * math.cos(a), (r + .009) * math.sin(a), -.012) for a in np.linspace(0, 6.2832, max(8, 36 >> m.level) + 1)], .0085, 8, caps=False)
    @part("lacing")
    def lacing(m):
        k = laces if m.level < 2 else laces // 2; X = np.linspace(-L / 2 + .012, L / 2 - .012, (9, 6, 5, 4)[m.level])
        for i in range(k):
            for s in (0, 1): a0, a1 = 6.2832 * (i + s) / k, 6.2832 * (i + .5) / k; cord(m, [(x, (at(x) + .0045) * math.cos(a0 + (a1 - a0) * u), (at(x) + .0045) * math.sin(a0 + (a1 - a0) * u)) for x, u in zip(X, np.linspace(0, 1, len(X)))], .0032)
        for x in (-L * .30, L * .33): m.tube("cord_red", [(x, (at(x) + .006) * math.cos(a), (at(x) + .006) * math.sin(a)) for a in np.linspace(0, 6.2832, 37 if m.level == 0 else 19)], .0045, 6, 1, caps=False)
    heads(m); lacing(m); return at
def rolled(m, C):
    with m.at(roll=90): m.lathe("lacquer", [(r, x) for x, r in C], 40)
@part("stand")
def cradle(m, at, L, z, h):
    """Plangkan: two carved cross boards with a hollow for the drum, joined by rails. z = height of the drum's axis."""
    for x in (-L * .27, L * .27):
        r = at(x) + .004; w = r * 1.02; n = (8, 5, 3)[min(m.level, 2)]; dip = [(r * math.sin(a), z - r * math.cos(a)) for a in np.linspace(1.02, -1.02, 2 * n + 1)]; e = dip[0]; side = bend([(w + .035, .030), (w - .020, .055), (w - .035, z * .45), (w + .010, e[1] + .015)], n); roll = [(e[0] + .034 + .022 * math.cos(a), e[1] + .016 + .022 * math.sin(a)) for a in np.linspace(-.3, 2.7, n)]
        with m.at(x, 0, 0, 90): extrude(m, "lacquer", [(-w - .035, 0), (w + .035, 0)] + side[:-1] + roll + dip + [(-a, b) for a, b in roll[::-1]] + [(-a, b) for a, b in side[:-1][::-1]], .030); [volute(m, s * (e[0] + .034), e[1] + .016, .015, .0155, s) for s in (-1, 1)]; b = min(.085, (z - r) * .8); both(m, lambda: board(m, "gilt_crest", 0, .030 + b / 2, b, b, -.0155))
    for s in (-1, 1): block(m, "lacquer", (0, s * at(0) * .55, .035), (L * .54, .026, .034), .005, along="x")
def kendang(m):
    """Kendang gending with the small ketipung on its left."""
    with m.at(.32, .02, .345): at = drum(m, .75, .146, .169, .210, 12)
    with m.at(.32, .02, 0): cradle(m, at, .75, .345, 0)
    with m.at(-.44, -.10, 0, 20):
        with m.at(0, 0, .215): at = drum(m, .49, .080, .102, .131, 10)
        cradle(m, at, .49, .215, 0)

# ---------- The whole set ----------
def lighter(m, make, *a, scale=1, **k):
    """Runs a part one level simpler, for things that appear many times."""
    keep, old = m.level, m.M; m.level += 1; m.M = m.M @ Matrix.Scale(scale, 4)
    try: make(m, *a, **k)
    finally: m.level, m.M = keep, old
LAYOUT = (  # name, instrument, x, y, turn, scale; the players sit behind their instruments and look towards -Y
    ("gong", gong, 1.05, 2.45, 0, 1), ("kenong", kenong, -1.95, 1.95, 180, 1), ("kendang", kendang, 0, -.05, 180, 1),
    ("saron_demung", saron, -1.65, 1.02, 180, 1.28), ("saron_barung_1", saron, -.35, 1.05, 180, 1), ("saron_barung_2", saron, .80, 1.05, 180, 1), ("saron_peking", saron, 1.85, 1.05, 180, .82),
    ("bonang_barung", bonang, -1.85, -.35, 180, 1), ("bonang_penerus", bonang, 1.80, -.35, 180, .84), ("gender", gender, -.80, -1.40, 180, 1), ("gambang", gambang, .90, -1.40, 180, 1))
def gamelan_set(m):
    for name, make, x, y, turn, scale in LAYOUT:
        with m.at(x + .12, y - .587, 0, turn): part(name)(lambda m_: lighter(m_, make, scale=scale))(m)
def export_instrument(name, make, title, style, views=((30, 20), (205, 22), (1, 14)), zoom=1.06, exposure=None):
    """NOPHOTO=1 keeps the preview photos that are already there."""
    def body(m): materials(); make(m)
    if os.environ.get("NOPHOTO"): views = ()
    export_scenery(name, body, dict(category="instruments", title=title, style=style, tuning="slendro"), views, zoom, True, exposure); save_blend("instruments", name, body)
