"""A road cut open to show what lies below it: rolled asphalt, black gravel, pale river stones, a dark band of packed soil, orange laterite, and blue-black rubble. Every larger stone in the front face is a stone of its own."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
W, L, LOW, ROAD, HIGH = 2.6, 2.0, -1.50, 1.80, 1.60  # half the width, half the length, the bottom, half the road, height of the painted wall
road = lambda P: -.015 * np.abs(P[:, 0]); lawn = lambda P: 0 * P[:, 0] - .050
top = lambda x: np.where(np.abs(x) <= ROAD, -.015 * np.abs(x), -.050)
K = dict(wear=.24, show=.34, dust=.05, tar=("#252525", "#454443"), film="#363636", sizes=((.0120, .22), (.0086, .50), (.0060, .74), (.0042, .88)), light=.95, seed=31)
def bumps(x, seed, scale):
    """A wavy line, about -1..1."""
    q = np.random.default_rng(seed); k = q.normal(0, .55, 400); t = np.asarray(x) / scale + 200; i = np.floor(t).astype(int); f = t - i; g = 1 - f; return (g ** 3 * k[i - 1] + (3 * f ** 3 - 6 * f * f + 4) * k[i] + (3 * g ** 3 - 6 * g * g + 4) * k[i + 1] + f ** 3 * k[i + 2]) / 6 * 1.6
def levels(x, front=True):
    """The borders between the layers at the places x, from the top down: grass or asphalt, black gravel, pale stones, dark band, laterite, brown band, rubble, and the bottom."""
    half = W if front else L; fade = ss(half - np.abs(x), .0, .30); n = lambda k, a, b: fade * (a * bumps(x, k, .42) + b * bumps(x, k + 50, .085)); u = np.abs(x + .10 * bumps(x, 3, .34) + .035 * bumps(x, 4, .09)); a, b = ss(u, 1.50, 1.12) * front, ss(u, 2.05, 1.45) * front; t1 = -.150 + n(11, .006, .004); t2 = t1 - (.125 + n(12, .014, .010)) * a; t3 = t2 - (.180 + n(13, .016, .010)) * a; t4 = t3 - .075 + n(14, .014, .008); t5 = t4 - .20 - .09 * b + n(15, .022, .010); t6 = t5 - .080 + n(16, .016, .010); return [top(x) if front else 0 * x - .050, t1, t2, t3, t4, t5, t6, 0 * x + LOW]
OUT = (.050, -.004, -.016, .016, -.010, .020, -.022)  # how far each layer stands out of the wall
CHIP, PALE, ORANGE, BLUE = ("#2f3640", "#3a424e", "#262c34", "#454e5b", "#1f242b", "#38404a"), ("#cdc1a9", "#d8ccb6", "#beb199", "#e2d7c3", "#b2a48c", "#c9b99c"), ("#c87a24", "#b4661b", "#d88d30", "#a35719", "#8b4d20", "#de9a48", "#bd6f22"), ("#343c48", "#3f4856", "#2a313b", "#4a5463", "#232930", "#38414d", "#465060", "#2f3742", "#a69a80", "#3c4552", "#2c333d", "#414b59", "#515b6a", "#b7aa90", "#262c35", "#394350")
def gravel(w, seed, sizes, stones, mortar, gap, rim=2.2, bend=.15):
    """Stones in their mortar, seen from the front."""
    n = w.noise; mid, fine, grit = n(.07, seed + 1, 4, .62), n(.011, seed + 2, 3, .6), n(.0025, seed + 3, 2, .7); c = mix(hexa(mortar[0]), hexa(mortar[1]), np.clip(.45 + .26 * mid + .22 * fine + .20 * grit, 0, 1)); h = -gap * (1 + .3 * mid + .2 * fine)
    for i, (size, share) in enumerate(sizes):
        if size * w.px < 1.6: continue
        t, on, (a, b, e, f) = chips(w, size, seed + 10 + i, share, bend, rim); rough_ = n(size * .22, seed + 30 + i, 3, .65); c = mix(c, table(b, stones) * ((.62 + .38 * np.clip(t, 0, 1)) * (.95 + .10 * grit + .12 * rough_))[..., None], on); h = h * (1 - on) + (-gap * (1 - np.clip(t, 0, 1.1)) + size * .10 * np.clip(t, 0, 1) + size * .012 * rough_) * on
    return c, h
def strata(w, front=True):
    """The whole wall: X = along it, Y = height."""
    n = w.noise; z = w.Y + LOW + HIGH / 2; T = [t[None] + .0035 * n(.028, 5 + i, 3) for i, t in enumerate(levels(w.x.astype(float), front))]; spot, mid, fine, grit = n(.5, 1, 3), n(.07, 2, 4, .62), n(.011, 3, 3, .6), n(.0025, 4, 2, .7)
    def packed_soil(a, b, seed, bits, cracks):
        q = mix(hexa(a), hexa(b), np.clip(.5 + .22 * spot + .26 * mid + .16 * fine + .10 * grit, 0, 1)); h = .005 * mid + .0026 * n(.022, seed + 5, 4, .68) + .0010 * fine + .0005 * grit
        for j, (size, share) in enumerate(((.0062, .55), (.0115, .38), (.021, .20), (.036, .10))):
            if size * w.px < 1.6: continue
            t, on, (r1, r2, r3, r4) = chips(w, size, seed + 10 + j, share, rim=2.4); q = mix(q, table(r2, bits) * ((.66 + .34 * np.clip(t, 0, 1)) * (.92 + .16 * grit + .10 * fine))[..., None], on * .92); h = h + on * t * size * .22
        far = np.abs(n(.055, seed + 1, 4, .6)); k = ss(far, .045, .010); return mix(q, hexa(cracks) * (1 + .2 * fine)[..., None], k * .42), h - .0018 * k
    def course(): d = np.where(np.abs(w.X) < ROAD, 1, 0) if front else 0 * z; a, ha = gravel(w, 300, ((.0060, .8), (.0105, .70), (.0165, .45)), ("#3a3a3b", "#4a4a4a", "#5a5958", "#2f3031", "#6d6b67"), ("#0f0f10", "#1d1d1e"), .0040); s, hs = packed_soil("#33241a", "#5e4530", 340, ("#75624c", "#8d7a62", "#5c4a38"), "#7f6a50"); return mix(s, a, d), np.where(d > 0, ha, hs)
    make = [course, lambda: gravel(w, 400, ((.010, .8), (.017, .75), (.026, .5)), CHIP, ("#0f1216", "#1d2229"), .006), lambda: gravel(w, 440, ((.014, .8), (.024, .78), (.038, .6)), PALE, ("#5b5140", "#7d705b"), .009, 1.5, .5), lambda: packed_soil("#231a14", "#4a382a", 480, ("#5e4c3b", "#3a2c22", "#6f5a45"), "#8c7253"), lambda: gravel(w, 520, ((.012, .85), (.022, .80), (.040, .62)), ORANGE, ("#3a1f0c", "#6b3a14"), .009), lambda: packed_soil("#4a3f34", "#75675a", 560, ("#8d8273", "#5b5045", "#a09584"), "#2f2821"), lambda: gravel(w, 600, ((.016, .85), (.034, .80), (.070, .62)) + (() if front else ((.13, .45),)), BLUE, ("#0c0e11", "#1b1f25"), .014)]
    c, h = np.zeros((*z.shape, 3), F32), np.zeros(z.shape, F32); dark = np.ones(z.shape, F32)
    for i in range(6, -1, -1):
        on = ss(z - T[i + 1], -.0016, .0016) * (z < T[i] + .02) if i < 6 else np.ones_like(z)
        if on.max() < .01 or (z > T[i] + .03).all(): continue
        q, k = make[i](); c = mix(c, q, on); h = h * (1 - on) + k * on
        if i < 6: dark = dark * (1 - .55 * np.exp(-np.maximum(T[i + 1] - z, 0) / .016) * (z < T[i + 1]))
    return c * dark[..., None], h.astype(F32), (.90 + .04 * fine).astype(F32), dark
def wall_skin(name, wide, front): p = Plan(wide, HIGH); g = lambda w: (lambda c, h, ro, o: (np.clip(c, 0, 1)[ring].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([o, ro, 0 * ro])[ring].astype(np.float16)))(*strata(w, front)); c, n, o = p.paint(1024 * SHARP / wide / (1 if front else 2), g, 96); return skin(name, c.astype(F32), n.astype(F32), o.astype(F32))
def paint():
    lay("asphalt", **K); wall_skin("layers", 2 * W, True); wall_skin("layers_side", 2 * L, False); stone_tiles("black_chip", CHIP, seed=3); stone_tiles("river_stone", PALE, seed=4, rough=.72); stone_tiles("laterite", ORANGE, seed=5, rough=.9); stone_tiles("rubble", BLUE, seed=6, rough=.78); turf("verge", green=1.35, dry=.10, stones=0., seed=12); cut_skin(); grass(); shades()
PLAN = Plan(2 * W, HIGH)
def standing():
    """How far the wall stands out at a place (x, z) of the front."""
    px = 160; w = Window(PLAN, px, pad=0); a, b = w.noise(.10, 71, 4, .6), w.noise(.025, 72, 3, .6)
    def f(x, z, i): t = levels(x); edge = np.minimum(np.abs(z - t[i]), np.abs(z - t[i + 1])); P = np.stack([x, z - LOW - HIGH / 2], 1); rough_ = (.004, .004, .006, .011, .007, .011, .010)[i]; return (np.where(np.abs(x) > ROAD, .0, OUT[0]) if i == 0 else OUT[i]) * ss(W - np.abs(x), 0, .06) + (rough_ * look(a, px, PLAN, P) + rough_ * .45 * look(b, px, PLAN, P) - .010 * np.exp(-edge / .010) * (OUT[i] > 0)) * ss(W - np.abs(x), 0, .10)
    return f
def packed(i, classes, seed, margin=.0):
    """Places for the stones of a layer, the large ones first, so close that they nearly touch: (places x, z, and their sizes)."""
    px = 250; nx, nz = int(2 * W * px), int(HIGH * px); x = (np.arange(nx) + .5) / px - W; z = (np.arange(nz) + .5) / px + LOW; t = levels(x); free = (z[:, None] < t[i][None] - margin) & (z[:, None] > t[i + 1][None] + margin); q = np.random.default_rng(seed); out = []; J, I = np.mgrid[-40:41, -40:41]; R = np.hypot(I, J)
    for lo, hi, tries in classes:
        for _ in range(int(tries)):
            s = q.uniform(lo, hi); a, b = q.uniform(-W + s * .6, W - s * .6), q.uniform(LOW + s * .5, .1); ii, jj = int((a + W) * px), int((b - LOW) * px); r = s * .36 * px; k = int(math.ceil(r)); 
            if not (k <= jj < nz - k and k <= ii < nx - k) or not free[jj, ii]: continue
            m = R[40 - k:41 + k, 40 - k:41 + k] <= r; part_ = free[jj - k:jj + k + 1, ii - k:ii + k + 1]
            if part_[m].mean() < .93: continue
            part_[m] = False; out.append((a, b, s))
    return np.array(out).reshape(-1, 3)
def stand(p): """Turns a piece that was made lying on the ground into the plane of the front wall."""; return p.to((L, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
def build():
    out_ = standing(); step = pick(.012, .05, .20, .65); x = np.linspace(-W, W, int(2 * W / step) + 1); x = np.unique(np.r_[x, -ROAD - .001, -ROAD, ROAD, ROAD + .001]); t = levels(x); parts, first = [], None
    for i in range(7):
        m = max(1, int(math.ceil((t[i] - t[i + 1]).max() / step))); k = np.linspace(0, 1, m + 1)[:, None]; Z = t[i][None] * (1 - k) + t[i + 1][None] * k; X = np.broadcast_to(x, Z.shape); O = out_(X.ravel(), Z.ravel(), i).reshape(Z.shape)
        if i == 0: first = np.c_[x, -L - O[0]]
        if i < 6: below = out_(x, t[i + 1], i + 1); Z = np.r_[Z, t[i + 1][None]]; X = np.broadcast_to(x, Z.shape); O = np.r_[O, below[None]]
        P = np.stack([X, -L - O, Z], -1).reshape(-1, 3); I = np.arange(Z.size).reshape(Z.shape); f = np.stack([I[1:, :-1], I[1:, 1:], I[:-1, 1:], I[:-1, :-1]], -1).reshape(-1, 4); T = np.r_[f[:, :3], f[:, [0, 2, 3]]]; a = P[T]; T = T[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9]; parts.append(piece(P, T, "layers", None, np.stack([X.ravel() / (2 * W) + .5, (Z.ravel() - LOW) / HIGH], 1), 50))
    if LEVEL[0] < 2:
        angular = [rock(40 + i, .16, 16, .78, pick(1, 0)) for i in range(8)]; blocks = [rock(60 + i, .13, 18, .80, pick(2, 0)) for i in range(8)]; smooth_ = [rock(80 + i, .42, 14, .74, pick(2, 1)) for i in range(8)]; few = pick(1, .30)
        for i, mat, shapes, classes, sink, metres, sm in ((1, "black_chip", angular, ((.026, .038, 5000 * few), (.015, .024, 14000 * few)), .40, .05, 28), (2, "river_stone", smooth_, ((.044, .062, 2400 * few), (.026, .040, 6000 * few), (.016, .024, 6000 * few * .3)), .40, .08, 60), (4, "laterite", angular, ((.055, .085, 2600 * few), (.032, .050, 9000 * few), (.018, .028, 16000 * few * .3)), .42, .09, 28), (6, "rubble", blocks, ((.13, .19, 700), (.080, .125, 2600 * few), (.045, .075, 9000 * few), (.024, .040, 15000 * few * .4)), .42, .19, 28), (3, "laterite", angular, ((.014, .026, 160 * few),), .55, .05, 28), (5, "rubble", angular, ((.014, .030, 220 * few),), .55, .05, 28)):
            Q = packed(i, classes, 90 + i, .002); o = out_(Q[:, 0], Q[:, 1], i); parts.append(stand(strew(np.c_[Q[:, :2], o], Q[:, 2], shapes, mat, 7 + i, 4, sink, .45, sm, metres)))
    on = np.abs(first[:, 0]) <= ROAD + 1e-9; edge = first[on]; edge = edge[::pick(1, 1, 2, 3)] if LEVEL[0] else edge; edge[0, 0], edge[-1, 0] = -ROAD, ROAD; parts.append(Deck(np.r_[edge, [(ROAD, L), (-ROAD, L)]], "asphalt", road, (M, M), pick(.10, .4, 1., 3.), (ROAD, L)).build())
    parts += [cut([(ROAD, -L - .05), (ROAD, L)], lambda P: road(P) - .0005, "road_cut", -.10), cut([(-ROAD, L), (-ROAD, -L - .05)], lambda P: road(P) - .0005, "road_cut", -.10)]
    parts += [verge(a, b, -L, L, lawn, 3 + i, tall=(.035, .075), dense=1500, lump=.012, bend=2, step=.06) for i, (a, b) in enumerate(((-W, -ROAD), (ROAD, W)))]
    for (a, b), wide, mat in ((((W, -L), (W, L)), L, "layers_side"), (((W, L), (-W, L)), W, "layers"), (((-W, L), (-W, -L)), L, "layers_side")):
        a, b = np.array(a, float), np.array(b, float); u = np.unique(np.r_[np.linspace(-wide, wide, pick(60, 14, 4, 2)), *([-ROAD - .001, -ROAD, ROAD, ROAD + .001] if wide == W else [])]); P = a + (b - a) * ((u + wide) / (2 * wide))[:, None]; h = top(u) if wide == W else 0 * u - .050; m = len(u); V = np.r_[np.c_[P, np.full(m, LOW)], np.c_[P, h]]; k = np.arange(m - 1); parts.append(piece(V, np.r_[np.c_[k, k + 1, k + m + 1], np.c_[k, k + m + 1, k + m]], mat, None, np.r_[np.c_[u / (2 * wide) + .5, 0 * u], np.c_[u / (2 * wide) + .5, (h - LOW) / HIGH]], 20))
    return bag(*parts)
def shades(): a, b = patches(4., 4., .9, 5, 4), patches(5.2, 4., .14, 6, 3); SHADE.update(asphalt=lambda P: np.clip(.93 - .07 * a(P) - .05 * b(P), .3, 1)[:, None] * np.ones(3))
def STAGE_(size, wh):
    """The road goes on behind the cut, and the cut goes on to both sides: only for the photos."""
    import large; k = horizon(size, wh, crossing=True, clouds=.58, light=.36, lens=36); shades(); LEVEL[0] = 1; long = 12.; o = to_object("_road", Deck(box2(-ROAD, L, ROAD, L + long), "asphalt", road, (M, M), .4, (ROAD, 99.)).build(), *(verge(a, b, L, L + long, lawn, 3 + i, tall=(.035, .075), dense=900, lump=.012, bend=1) for i, (a, b) in enumerate(((-W, -ROAD), (ROAD, W))))); large.coloured([o]); again(o, 60, 0, long); g = country("_lawn", ("#58802a", "#7da043"))
    for s in (-1, 1): a, b = sorted((s * (W - .01), s * 60.)); ground("_lawn", (a, -L, b, 3000.), -.052, g); V = np.array([(a, -L + .004, LOW), (b, -L + .004, LOW), (b, -L + .004, -.052), (a, -L + .004, -.052)]); to_object(f"_wall{s}", piece(V, np.array([(0, 1, 2), (0, 2, 3)]), "layers_side", None, np.stack([V[:, 0] / (2 * L), (V[:, 2] - LOW) / HIGH], 1), 20))
    ground("_pit", (-60., -60., 60., -L + .10), LOW + .012, country("_pit", ("#4d443b", "#6b6054"))); return k
VIEWS, STAGE = ((7, 13, 0, -1.7, -.22, 4.9), (-30, 22)), STAGE_
CLOSE = (10, 6, .35, -2., -.62, 2.1)
if __name__ == "__main__":
    from release import release
    release("road_layers", "street", "Road layers in a cut (lapisan jalan raya)", paint, build, ((24, 22, 0, -.6, -.5, 11), (0, 12, 0, -.6, -.5, 10), (0, 45, 0, -.3, -.4, 11), (12, 8, .3, -2, -.6, 3.2)), style="rolled asphalt, black gravel, river stones, laterite, and rubble, stone by stone")
