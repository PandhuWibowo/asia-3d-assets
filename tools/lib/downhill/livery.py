"""Paint, letters, and stickers of the downhill bike, drawn from shapes in real metres.
All brands are invented. For a private copy with other names, change BRANDS and build the bike again."""
from solid import *
from downhill.frame import BB, HEAD, DOWN, AHEAD, fr, rear
BRANDS = dict(frame="TEBING", model="DH8", rim="JERUJI", tyre="CAKAR", tread="LUMPUR", fork="PEGAS", stanchion="GEMPUR", gears="GIGI", brakes="PAKEM", shock="PEGAS")
RED, BLACK, WHITE, SILVER, GOLD, PALE = "#c5080b", "#131417", "#e8e8e5", "#8b949c", "#b3965a", "#c4ced4"
fine = lambda: (1., 2.5, 5., 10.)[LEVEL[0]]  # the hero gets the finest pictures
rgb8 = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
# ---------------------------------------------------------------- letters: square, with cut corners, one unit high
def _alphabet():
    t, w, c, d, e = .23, .78, .15, .09, .10; B = lambda a, b, x, y: [(a, b), (x, b), (x, y), (a, y)]; ring = [(c, 0), (w - c, 0), (w, c), (w, 1 - c), (w - c, 1), (c, 1), (0, 1 - c), (0, c)]; hole = B(t, t, w - t, 1 - t); up, low = B(t, .5 + e, w - t, 1 - t), B(t, t, w - t, .5 - e); M, W = .98, 1.10
    cup = [(0, 0), (0, 1), (w - c, 1), (w, 1 - c), (w, .36 + c), (w - c, .36), (t, .36), (t, 0)]; eye = B(t, .36 + t * .85, w - t, 1 - t); right = lambda a, b: B(w - t - .08, a, w + .1, b); s5 = [("+", ring), ("-", B(t, .5 + e, w + .1, 1 - t)), ("-", B(-.1, t, w - t, .5 - e))]
    return {"A": (w, [("+", [(0, 0), (0, 1 - c), (c, 1), (w - c, 1), (w, 1 - c), (w, 0)]), ("-", B(t, -.1, w - t, .25)), ("-", B(t, .25 + t * .85, w - t, 1 - t))]), "B": (w, [("+", [(0, 0), (w - c, 0), (w, c), (w, .5 - d), (w - d, .5), (w, .5 + d), (w, 1 - c), (w - c, 1), (0, 1)]), ("-", up), ("-", low)]),
        "C": (w, [("+", ring), ("-", hole), ("-", right(.36, .64))]), "D": (w, [("+", [(0, 0), (w - .2, 0), (w, .2), (w, .8), (w - .2, 1), (0, 1)]), ("-", hole)]), "E": (w * .92, [("+", B(0, 0, w * .92, 1)), ("-", B(t, t, w, .5 - e)), ("-", B(t, .5 + e, w, 1 - t)), ("-", B(w * .83, .3, w, .7))]), "F": (w * .9, [("+", B(0, 0, w * .9, 1)), ("-", B(t, -.1, w, .5 - e)), ("-", B(t, .5 + e, w, 1 - t)), ("-", B(w * .8, .3, w, .7))]),
        "G": (w, [("+", ring), ("-", hole), ("-", right(.5, 1 - t)), ("+", B(w * .48, .5 - e, w, .5 + e))]), "H": (w, [("+", B(0, 0, t, 1)), ("+", B(w - t, 0, w, 1)), ("+", B(0, .5 - e, w, .5 + e))]), "I": (t * 1.1, [("+", B(0, 0, t * 1.1, 1))]), "J": (w * .95, [("+", [(0, c), (c, 0), (w * .95 - c, 0), (w * .95, c), (w * .95, 1), (w * .95 - t, 1), (w * .95 - t, t), (t, t), (t, .36), (0, .36)])]),
        "K": (w * 1.02, [("+", B(0, 0, t, 1)), ("+", B(t - .08, .37, t + .13, .61)), ("+", [(t - .06, .37), (w - .30, 1), (w * 1.02, 1), (t + .15, .37)]), ("+", [(t - .02, .61), (t + .25, .61), (w * 1.02, 0), (w - .28, 0)])]), "L": (w * .84, [("+", B(0, 0, t, 1)), ("+", B(0, 0, w * .84, t))]), "M": (M, [("+", B(0, 0, t, 1)), ("+", B(M - t, 0, M, 1)), ("+", [(0, 1), (t * 1.2, 1), (M / 2 + .12, .32), (M / 2 - .12, .32)]), ("+", [(M, 1), (M - t * 1.2, 1), (M / 2 - .12, .32), (M / 2 + .12, .32)])]),
        "N": (w, [("+", B(0, 0, t, 1)), ("+", B(w - t, 0, w, 1)), ("+", [(0, 1), (t * 1.25, 1), (w, 0), (w - t * 1.25, 0)])]), "O": (w, [("+", ring), ("-", hole)]), "P": (w, [("+", cup), ("-", eye)]), "Q": (w, [("+", ring), ("-", hole), ("+", [(w * .5, .28), (w * .5 + .24, .28), (w + .06, -.06), (w - .18, -.06)])]), "R": (w, [("+", cup), ("-", eye), ("+", [(w * .32, .42), (w * .32 + .30, .42), (w, 0), (w - .28, 0)])]), "S": (w, s5),
        "T": (w, [("+", B(0, 1 - t, w, 1)), ("+", B(w / 2 - t / 2, 0, w / 2 + t / 2, 1))]), "U": (w, [("+", [(0, 1), (0, c), (c, 0), (w - c, 0), (w, c), (w, 1)]), ("-", B(t, t, w - t, 1.1))]), "V": (w, [("+", [(0, 1), (t * 1.2, 1), (w / 2, .30), (w - t * 1.2, 1), (w, 1), (w / 2 + .14, 0), (w / 2 - .14, 0)])]), "W": (W, [("+", [(0, 1), (.24, 1), (.335, .36), (.45, .80), (.65, .80), (.765, .36), (.86, 1), (W, 1), (.90, 0), (.66, 0), (.55, .46), (.44, 0), (.20, 0)])]),
        "X": (w, [("+", [(0, 1), (.28, 1), (w, 0), (w - .28, 0)]), ("+", [(w, 1), (w - .28, 1), (0, 0), (.28, 0)])]), "Y": (w, [("+", [(0, 1), (.27, 1), (w / 2, .62), (w - .27, 1), (w, 1), (w / 2 + t / 2, .40), (w / 2 + t / 2, 0), (w / 2 - t / 2, 0), (w / 2 - t / 2, .40)])]), "Z": (w, [("+", B(0, 1 - t, w, 1)), ("+", B(0, 0, w, t)), ("+", [(w - .30, 1 - t), (w, 1 - t), (.30, t), (0, t)])]),
        "0": (w, [("+", ring), ("-", hole)]), "1": (.40, [("+", B(.17, 0, .40, 1)), ("+", [(0, .74), (.17, 1), (.30, 1), (.30, .74)])]), "2": (w, [("+", ring), ("-", B(-.1, .5 + e, w - t, 1 - t)), ("-", B(t, t, w + .1, .5 - e))]), "3": (w, [("+", ring), ("-", B(-.1, .5 + e, w - t, 1 - t)), ("-", B(-.1, t, w - t, .5 - e))]), "4": (w, [("+", B(w - t, 0, w, 1)), ("+", B(0, .34, w, .34 + t)), ("+", B(0, .34, t, 1))]), "5": (w, s5),
        "6": (w, [("+", ring), ("-", B(t, .5 + e, w + .1, 1 - t)), ("-", low)]), "7": (w, [("+", B(0, 1 - t, w, 1)), ("+", [(w - .28, 1 - t), (w, 1 - t), (w * .55, 0), (w * .55 - .28, 0)])]), "8": (w, [("+", ring), ("-", up), ("-", low)]), "9": (w, [("+", ring), ("-", up), ("-", B(-.1, t, w - t, .5 - e))]), "-": (.40, [("+", B(0, .4, .4, .6))]), ".": (t, [("+", B(0, 0, t, t))]), "/": (.5, [("+", [(0, 0), (.2, 0), (.5, 1), (.3, 1)])]), "x": (.56, [("+", [(0, .06), (.12, 0), (.56, .50), (.44, .56)]), ("+", [(.44, 0), (.56, .06), (.12, .56), (0, .50)])])}
LETTERS = {}
def letter(ch):
    if not LETTERS:
        for k, (w, parts) in _alphabet().items(): LETTERS[k] = (w, [(sign, poly(q)) for sign, q in parts])
    return LETTERS[ch]
def _glyph(parts):
    def fn(x, y):
        d = None
        for sign, f in parts: v = f(x, y); d = v if d is None else np.minimum(d, v) if sign == "+" else np.maximum(d, -v)
        return d
    return fn
class Sheet:
    """A picture measured in metres: per = millimetres that one pixel covers."""
    def __init__(s, x0, y0, x1, y1, base, per=.16): s.per = per * fine() / 1000; s.o = np.array((x0, y0), float); s.size = np.array((x1 - x0, y1 - y0)); s.w, s.h = (int(math.ceil(v / s.per / 4)) * 4 for v in s.size); s.step = s.size / (s.w, s.h); s.a = np.empty((s.h, s.w, 3), np.uint8); s.a[:] = rgb8(base)
    def fill(s, shape, colour, alpha=1.):
        """Draws a flat shape with smooth edges. Only the blocks that its outline crosses are looked at closely."""
        c, B = rgb8(colour), 48; x0, y0 = np.maximum(np.floor((shape.lo - s.o) / s.step).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil((shape.hi - s.o) / s.step).astype(int) + 1, (s.w, s.h))
        if x1 <= x0 or y1 <= y0: return s
        gx, gy = np.arange(x0, x1, B), np.arange(y0, y1, B); X, Y = np.meshgrid(gx + B / 2, gy + B / 2); d = shape(s.o[0] + X * s.step[0], s.o[1] + Y * s.step[1]) / s.per; reach = B * .71 + 2
        for j, i in zip(*np.nonzero(d < reach)):
            a, b, u, v = gx[i], gy[j], min(gx[i] + B, x1), min(gy[j] + B, y1); part = s.a[b:v, a:u]
            if d[j, i] < -reach and alpha == 1: part[:] = c; continue
            X_, Y_ = np.meshgrid(np.arange(a, u) + .5, np.arange(b, v) + .5); k = np.clip(.5 - shape(s.o[0] + X_ * s.step[0], s.o[1] + Y_ * s.step[1]) / s.per, 0, 1)[..., None] * alpha; part[:] = np.rint(part * (1 - k) + c * k)
        return s
    def path(s, points, colour, r=0., alpha=1.): return s.fill(poly(points, r), colour, alpha)
    def text(s, words, at, along, high, colour, wide=1., track=.13, shear=0., fit=None, alpha=1., edge=None):
        """Letters centred at `at`, running in the direction `along`; high = height in metres, fit = greatest length, edge = width of an outline without filling."""
        d = unit(np.asarray(along, float)); up = np.array((-d[1], d[0])); gaps = [letter(ch)[0] if ch != " " else .42 for ch in words]; full = (sum(gaps) + track * (len(words) - 1)) * wide; high = min(high, fit / full) if fit else high; x = -full / 2; mid = np.asarray(at, float) - up * high / 2
        for ch, w in zip(words, gaps):
            if ch != " ":
                f = _glyph(letter(ch)[1]); o = mid + d * x * high; k = high * min(1, wide)
                def fn(a, b, f=f, o=o): p, q = a - o[0], b - o[1]; v = (p * up[0] + q * up[1]) / high; u = ((p * d[0] + q * d[1]) / high - shear * (v - .5)) / wide; g = f(u, v) * k; return g if edge is None else np.abs(g + edge / 2) - edge / 2
                box = np.array([o + d * (a * wide + shear * (b - .5)) * high + up * b * high for a in (-.05, w + .1) for b in (-.1, 1.05)]); s.fill(Flat(fn, box.min(0), box.max(0)), colour, alpha)
            x += (w + track) * wide
        return s
# ---------------------------------------------------------------- side views of the frame: right and left are painted apart, so the letters read well on both
SIDES = (1, -1)  # 1 = right side, seen with the front on the right
def both_sides(paint, box, base, per=.16):
    """The two side views in one picture. Returns the picture and a function that gives a piece its texture coordinates."""
    x0, y0, x1, y1 = box; place = lambda x, y, left: np.stack([(x - left) / (x1 - x0) * .5, (y - y0) / (y1 - y0)], -1)
    def draw():
        S = [Sheet(*((x0, y0, x1, y1) if k > 0 else (-x1, y0, -x0, y1)), base, per) for k in SIDES]
        for k, sh in zip(SIDES, S): paint(sh, k)
        return np.concatenate([sh.a for sh in S], 1)
    def uv(q, x):
        """q = places in the side view, x = sideways, one value for each triangle."""
        return np.where((x < 0)[:, None, None], place(q[..., 0], q[..., 1], x0), place(-q[..., 0], q[..., 1], -x1) + (.5, 0))
    return draw, uv
def star(c, r, n=5, deep=.42, turn=90): t = np.radians(turn + np.arange(2 * n) * 180 / n); q = np.where(np.arange(2 * n) % 2, r * deep, r); return poly(np.c_[c[0] + q * np.cos(t), c[1] + q * np.sin(t)])
def peak(c, w):
    """The mountain mark of the frame maker."""
    return poly([(c[0] - w * .5, c[1] - w * .30), (c[0] - w * .12, c[1] + w * .34), (c[0] + w * .02, c[1] + w * .12), (c[0] + w * .14, c[1] + w * .28), (c[0] + w * .5, c[1] - w * .30), (c[0] + w * .24, c[1] - w * .30), (c[0] + w * .10, c[1] - w * .02), (c[0] - w * .04, c[1] - w * .16), (c[0] - w * .14, c[1] - w * .02), (c[0] - w * .27, c[1] - w * .30)])
def paint_frame(S, k):
    pt = lambda *q: [(k * a, b) for a, b in (fr(X, Y) for X, Y in q)]; one = lambda X, Y: np.array(pt((X, Y))[0]); smooth = lambda q: curve_part(np.asarray(q, float), False, 5)[:, :2]
    top = smooth(pt((476, 470), (498, 491), (528, 496), (580, 488), (628, 474), (668, 452))); low = smooth(pt((286, 734), (302, 820), (313, 900), (324, 985), (338, 1058), (372, 1084), (420, 1093), (452, 1080), (560, 1000), (640, 930), (672, 885), (706, 830), (780, 688), (872, 505), (892, 474))); edge = smooth(pt((892, 474), (930, 452), (962, 428), (985, 392)))
    S.path(np.vstack([top, pt((760, 470), (690, 640), (600, 800), (470, 900), (395, 965), (366, 860), (338, 726)), low, edge[1:], pt((1260, 330), (1260, 40), (980, 40), (640, 300))]), RED)
    S.path(np.vstack([smooth(pt((986, 384), (962, 414), (928, 438), (884, 460), (840, 482))), pt((838, 494), (863, 511)), smooth(pt((886, 480), (930, 458), (966, 430), (986, 402)))]), WHITE)
    a, b = one(656, 832), one(836, 512); a, b = (a, b) if k > 0 else (b, a); mid = (a + b) / 2; S.text(BRANDS["frame"], mid, b - a, .0252, WHITE, wide=1.22, track=.15, fit=float(np.linalg.norm(b - a)))
    c, d = one(440, 1062), one(560, 985); c, d = (c, d) if k > 0 else (d, c); S.text("6061 T6 - " + BRANDS["model"], (c + d) / 2 + (0, .0055), d - c, .0052, WHITE, alpha=.9)
    e, f = one(330, 648), one(424, 584); e, f = (e, f) if k > 0 else (f, e); m, v = (e + f) / 2, unit(f - e); n = np.array((-v[1], v[0])); S.fill(Flat(lambda x, y: np.maximum(np.abs((x - m[0]) * v[0] + (y - m[1]) * v[1]) - .0215, np.abs((x - m[0]) * n[0] + (y - m[1]) * n[1]) - .0072), m - .024, m + .024), WHITE); S.text(BRANDS["model"], m - v * .0072, v, .0098, BLACK, wide=1.05); S.fill(peak(m + v * .0130, .0125), RED)
    g = one(200, 590); r = one(236, 664); r, g = (r, g) if k < 0 else (r, g); S.text("BUATAN INDONESIA", (g + r) / 2, (g - r) if k > 0 else (r - g), .0036, SILVER); S.fill(peak(one(318, 1108), .0165), WHITE)
FRAME = both_sides(paint_frame, (-.292, .312, .352, .962), BLACK)
def paint_arm(S, k):
    side = lambda q, table: [(k * a, b) for a, b in (rear(X, Y, -np.interp(X, *table)) for X, Y in q)]; UP = ((237, 430, 560, 712, 914, 1113, 1240, 1391), (.081, .079, .0755, .0705, .065, .062, .0615, .0625)); LO = ((237, 440, 600, 800, 1000, 1130, 1263), (.081, .076, .069, .0615, .053, .0465, .0368)); smooth = lambda q: curve_part(np.asarray(q, float), False, 5)[:, :2]
    a = side(((420, 457), (500, 425), (700, 345), (900, 262), (1100, 165), (1196, 116), (1216, 109)), UP); b = smooth(side(((1276, 134), (1262, 182), (1232, 300)), UP) + side(((1176, 440), (1130, 500), (1082, 530), (1030, 541)), LO)); c = smooth(side(((1030, 478), (1078, 468), (1120, 432), (1152, 382), (1176, 300)), LO) + side(((1190, 222),), UP)); d = side(((1100, 246), (900, 332), (700, 416), (566, 462)), UP) + side(((497, 470), (520, 517), (444, 517)), LO)
    S.path(np.vstack([a, b, c, d]), RED); S.path(side(((398, 468), (416, 460), (447, 528), (513, 528), (501, 567), (440, 563)), LO), PALE); u, v = (np.array(q) for q in side(((610, 405), (905, 284)), UP)); u, v = (u, v) if k > 0 else (v, u); n = unit(v - u); S.text(BRANDS["model"], (u + v) / 2 + np.array((-n[1], n[0])) * -.0008, v - u, .0092, WHITE, wide=1.2, track=.2)
ARM = both_sides(paint_arm, (-.655, .318, -.105, .592), BLACK)
def on_leg_plane(P): q = P[..., [0, 2]] - HEAD; return np.stack([q @ DOWN, q @ AHEAD], -1)
def paint_lowers(S, k):
    """Along the leg, front of the leg at the top on the right side; the left side is turned so that its letters read down the leg too."""
    f = 1 if k > 0 else -1; at = lambda t, p=0.: (k * t, p); S.path([at(.412, -.030), at(.466, -.030), at(.452, .030), at(.398, .030)], WHITE); S.path([at(.470, -.030), at(.478, -.030), at(.464, .030), at(.456, .030)], RED); S.text(BRANDS["fork"], at(.4325), (1, 0), .0100, BLACK, wide=.95, fit=.040)
    S.text(BRANDS["stanchion"], at(.5480), (1, 0), .0150, WHITE, wide=1.1, shear=.18 * f); S.path([at(.606, -.03), at(.632, .03), at(.638, .03), at(.612, -.03)], RED); S.path([at(.618, -.03), at(.644, .03), at(.664, .03), at(.638, -.03)], WHITE); S.text("200 MM", at(.6900, .001), (1, 0), .0052, SILVER)
LOWERS = both_sides(paint_lowers, (.360, -.062, .760, .058), BLACK)
# ---------------------------------------------------------------- rings and small labels
ROUND = 2 * np.pi
def ring_sheet(r0, r1, base, per): return Sheet(0, 0, ROUND * (r0 + r1) / 2, r1 - r0, base, per)
def rim_label():
    S = ring_sheet(.2770, .2978, "#121214", .22); L = S.size[0]
    for i in (.25, .75):
        c = np.array((L * i, .0104)); S.text(BRANDS["rim"], c, (1, 0), .0172, RED, wide=2.9, shear=.42, track=.15); [S.path([c + (k * .170 - .0085, -.0086), c + (k * .170 + .0015, -.0086), c + (k * .170 + .0085, .0086), c + (k * .170 - .0015, .0086)], RED) for k in (1, -1)]
    for i in (.5, .001, .999): c = np.array((L * i, .0104)); S.text("584x30 DH", c + (.052 if i < .9 else -9, 0), (1, 0), .0056, SILVER); S.fill(star(c, .0062, 3, .35), RED)
    return S.a
def tyre_print():
    S = ring_sheet(.3040, .3262, "#1b1b1c", .22); L = S.size[0]; c = lambda i, d=0.: np.array((L * i + d, .0111)); S.text(BRANDS["tread"], c(.5, -.024), (1, 0), .0125, GOLD, wide=1.45, shear=.22, track=.17); S.text("2.35", c(.5, .108), (1, 0), .0088, GOLD, wide=1.1)
    for d in (0, L): S.text(BRANDS["tyre"], c(0, d), (1, 0), .0150, GOLD, wide=1.7, shear=.22, track=.17)
    for i in (.22, .72): S.text("27.5x2.35 - 60-584", c(i), (1, 0), .0058, "#6d6a62"); S.text("TUBELESS READY - 1.6-3.0 BAR", c(i, .13), (1, 0), .0040, "#55534d")
    for i in (.30, .80): S.fill(poly([c(i, .10) + (-.007, -.0055), c(i, .10) + (.005, -.0055), c(i, .10) + (.010, 0), c(i, .10) + (.005, .0055), c(i, .10) + (-.007, .0055), c(i, .10) + (-.002, 0)]), "#6d6a62")
    return S.a
def stanchion_label(): S = Sheet(0, 0, .186, ROUND * .0175, "#0c0c0e"); S.text(BRANDS["stanchion"], (.0800, .0550), (1, 0), .0262, GOLD, wide=.92, track=.16); S.path([(.1560, .0420), (.1590, .0420), (.1590, .0680), (.1560, .0680)], GOLD); S.text("DH", (.1700, .0550), (1, 0), .0085, GOLD); return S.a
def crank_label(): S = Sheet(-.035, -.0305, .190, .0305, "#1b1c1e"); S.text(BRANDS["gears"], (.0850, 0), (1, 0), .0205, "#77828c", wide=1.7, shear=.35, track=.26); S.text("165", (.1500, -.0002), (1, 0), .0050, "#77828c"); return S.a
def derailleur_label(): S = Sheet(0, 0, .062, .046, "#1a1b1e", .10); S.text(BRANDS["gears"], (.0330, .0260), (.86, -.5), .0060, "#a7afb5", wide=1.3, shear=.2, track=.2); return S.a
def shock_label():
    S = Sheet(0, 0, ROUND * .0205, .0805, "#d9d9d6"); w = S.size[0]; S.path([(0, 0), (w, 0), (w, .017), (0, .017)], "#b30d10"); S.path([(0, .0600), (w, .0600), (w, .0635), (0, .0635)], "#17181a")
    for i in (.25, .75): S.text(BRANDS["shock"], (w * i, .0395), (0, 1), .0150, "#17181a", wide=.9, fit=.036); S.text("240x76", (w * i, .0085), (1, 0), .0062, WHITE)
    for i in range(5): S.path([(w * .43, .024 + i * .0030), (w * (.565 - .02 * (i % 3)), .024 + i * .0030), (w * (.565 - .02 * (i % 3)), .0250 + i * .0030), (w * .43, .0250 + i * .0030)], "#5a5a5a")
    return S.a
def lever_label(): S = Sheet(0, 0, .042, .019, "#17181a", .08); S.text(BRANDS["brakes"], (.0210, .0100), (1, 0), .0056, "#d8d8d6", wide=1.15, track=.2); return S.a
def caliper_label(): S = Sheet(0, 0, .055, .0137, "#17181a", .08); S.text(BRANDS["brakes"], (.0275, .0068), (1, 0), .0064, "#d8d8d6", wide=1.15, track=.2); return S.a
def shifter_label(): S = Sheet(0, 0, .0254, .0254, "#151618", .08); c = np.array((.0127, .0127)); S.fill(Flat(lambda x, y: np.abs(np.hypot(x - c[0], y - c[1]) - .0108) - .0003, c - .012, c + .012), "#9aa1a6"); S.text(BRANDS["gears"], c + (0, .0008), (1, 0), .0052, "#d8d8d6", wide=1.1, shear=.2, track=.2); S.text("10", c - (0, .0060), (1, 0), .0032, "#9aa1a6"); return S.a
# material: (picture, metallic, roughness)
PICTURES = dict(livery_frame=(FRAME[0], 0, .24), livery_arm=(ARM[0], 0, .26), livery_fork=(LOWERS[0], 0, .28), rim_label=(rim_label, 0, .30), tyre_print=(tyre_print, 0, .80), stanchion_label=(stanchion_label, .4, .16), crank_label=(crank_label, .3, .34), derailleur_label=(derailleur_label, .2, .36), shock_label=(shock_label, 0, .30), lever_label=(lever_label, .2, .35), caliper_label=(caliper_label, .3, .40), shifter_label=(shifter_label, .1, .35))
def picture_material(name):
    """A material that shows one of the pictures."""
    make, metal, rough = PICTURES[name]; a = make(); h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); buffer = np.ones((h, w, 4), np.float32); buffer[..., :3] = a; buffer[..., :3] /= 255; im.pixels.foreach_set(buffer.ravel()); im.pack(); m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; t = N.nodes.new("ShaderNodeTexImage"); t.image = im; N.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; return m
# ---------------------------------------------------------------- which triangles get the paint
def paint_on(piece, was, name, uv, place=lambda P: P[..., [0, 2]], base=None, least=-.30):
    """Triangles of the material `was` get the picture; faces that look at the wheel stay plain when base = (place of plain paint)."""
    on = np.flatnonzero(piece.M == number(was))
    if not len(on): return piece
    P, x = piece.P[on], piece.P[on][..., 1].mean(1); U = uv(place(P), x)
    if base is not None: inner = piece.N[on][..., 1].mean(1) * np.sign(x) < least; U[inner] = uv(np.broadcast_to(np.asarray(base, float), P[inner].shape[:2] + (2,)), x[inner])
    piece.M[on] = number(name); piece.U[on] = U; return piece
def frame_paint(p): return paint_on(p, "frame", "livery_frame", FRAME[1])
def arm_paint(p): return paint_on(p, "swingarm", "livery_arm", ARM[1], base=(-.45, .335))
def fork_paint(p): return paint_on(p, "fork_lower", "livery_fork", LOWERS[1], on_leg_plane, base=(.752, .052), least=-.02)
