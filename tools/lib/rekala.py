"""What the pocket camera Saku of the invented brand REKALA and the things that go with it share: its sizes, its octagon, the woven grip, the sign of the brand, and sockets.
Drawn in millimetres; see millimetres.py for the coordinates, the frames, and the flat outlines."""
from functools import partial
import millimetres, solid
from millimetres import *
solid.ROUND, solid.COUNT, solid.LOOSE, solid.GRID = (1.3, .50, .26, .15), (1., .13, .038, .007), (2e-6, 2.5e-5, 9e-5, 2.5e-4), [.55, 1.1, 1.9, 3.2]  # a small thing that is looked at from near by
MATERIALS.update(
    anodized_graphite=("#474c52", .60, .42, {}), anodized_black=("#1b1d20", .50, .42, {}), steel_bright=("#cfcabd", 1, .20, {}), plastic_black=("#0d0e10", 0, .46, {}), button_dark=("#24272b", .10, .40, {}), grip_rubber=("#1f2123", 0, .74, {}),
    ring_teal=("#12b5a6", 0, .30, dict(glow=.22)), led_teal=("#21dcc8", 0, .3, dict(glow=1.3)), print_white=("#d9dbd8", 0, .45, {}), gold_contact=("#c79a45", 1, .28, {}), cable_black=("#141416", 0, .6, {}), cord_black=("#1d1f22", 0, .82, {}),
    glass_window=("#0a0f14", 0, .02, dict(alpha=.14)), coated_glass=("#07080c", 0, .03, dict(coat=1)), coated_glass_violet=("#3a2378", .85, .05, {}), coated_glass_blue=("#0f4f6e", .85, .05, {}))
WIDE, DEEP = 20., 15.5                                   # half the handle
def octagon(w=WIDE, d=DEEP, front=5.6, rear=9., less=0.):
    """Corners of the handle seen from above: narrow chamfers at the front, wide ones for the palm; (s, x)."""
    w, d = w - less, d - less; f, r = front - less * .586, rear - less * .586; h = [(d, w - f), (d - f, w), (r - d, w), (-d, w - r)]; return mm(h + [(s, -x) for s, x in h[::-1]])
CORNER = .0075
def outline(less=0., n=8):
    """The same with its round corners as a line of points in the frame TOP."""
    G = rounded2(octagon(less=less), CORNER, n); return np.c_[G[:, 1], -G[:, 0]]
def mark(size, mat="print_white", thick=.16):
    """The sign of the brand: four strips that go over and under each other around a square eye, as a mat is begun."""
    k = size / 10; return bag(*(plate(rect(6.9 * k, 2.1 * k, .5 * k, (-1.5 * k, 3.6 * k)), 0, thick * .001, mat, 0).turn(90 * i, (0, 1, 0)) for i in range(4)))
def bamboo(N, R, put, around=False, cell=None, lean=False):
    """The pattern of the grip, N cells along and R cells up: strips of a bamboo mat, over two and under two. Every strip that lies on top is a cushion of its own, and all of them meet at their rims.
    put(u, v, h) = the places for u cells along, v cells up, and the height h of the cushion there, 0 to 1. around = the mat has no ends, it goes around something. cell = metres of a cell along and up: then the texture coordinates come too, the place across a strip (0 to 1) and along it (metres). lean = few triangles for the hero too, for strips as thin as threads."""
    lean = lean or LEVEL[0] > 0; step = np.array((0, .22, .78, 1.) if lean else (0, .10, .32, .68, .90, 1.)); two = np.array((0, .22, 1, 1.78, 2)) if lean else np.r_[step[:-1], step + 1]; rise = lambda t: (1 - np.abs(2 * t - 1) ** 3.2) ** .5; out, U = [], []; size = cell or (1., 1.)
    def patch(i, j, a, b, long):
        """Points of a strip: a cells along, b cells upwards."""
        u, v = np.meshgrid(a, b, indexing="ij"); p, q = u / a[-1], v / b[-1]; h = rise(q) * rise(p) ** .7 if long == 0 else rise(p) * rise(q) ** .7; k = np.stack([q, (i + u) * size[0]] if long == 0 else [p, (j + v) * size[1]], -1); P, K = quads(put(i + u, j + v, h)[:, ::-1], k[:, ::-1]); U.append(K); return P
    for i in range(N):
        for j in range(R):
            k = (i + j) % 4
            if k == 0: out.append(patch(i, j, two if around or i + 1 < N else step, step, 0))
            elif k == 2: out.append(patch(i, j, step, two if j + 1 < R else step, 1))
            elif k == 3 and j == 0: out.append(patch(i, j, step, step, 1))
            elif k == 1 and i == 0 and not around: out.append(patch(i, j, step, step, 0))
    return (np.concatenate(out), np.concatenate(U)) if cell else np.concatenate(out)
def weave(low, high):
    """The grip around a handle between two heights: rubber in the pattern of a mat."""
    if LEVEL[0] > 1: return on(loft(outline(.12, 5), [(0, low), (0, high)], "grip_rubber", top=False), TOP, 0, 0, 0)
    G = outline(.40, 16); G = G if area(G) > 0 else G[::-1]; Q = np.vstack([G, G[:1]]); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; N = int(round(at[-1] / .00206 / 4)) * 4; R = int(round((high - low) / 2.06)); cell = (at[-1] / N, (high - low) * .001 / R)
    T = np.roll(Q[:-1], -1, 0) - np.roll(Q[:-1], 1, 0); T = unit(T); n = np.c_[T[:, 1], -T[:, 0]]; n = np.vstack([n, n[:1]])
    def put(u, v, h): m = (u * cell[0]) % at[-1]; h = h * .00044; return np.stack([np.interp(m, at, Q[:, 0]) + np.interp(m, at, n[:, 0]) * h, low * .001 + v * cell[1], np.interp(m, at, Q[:, 1]) + np.interp(m, at, n[:, 1]) * h], -1)
    return on(Piece(bamboo(N, R, put, True), "grip_rubber", smooth=70), TOP, 0, 0, 0)
def beside(path):
    """An open line (s, x) in millimetres: distances along it, its points, and the directions to its right, in metres."""
    Q = np.asarray(path, float) * .001; T = unit(np.gradient(Q, axis=0)); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))], Q, np.c_[-T[:, 1], T[:, 0]]
def outwards(P, mat, smooth, away):
    """A Piece whose triangles look away from a point (s, x) at their own height."""
    c = P.mean(1) - np.array((*away, 0)) * .001; return Piece(P if (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, :2] * c[:, :2]).sum() > 0 else P[:, ::-1], mat, smooth=smooth)
def woven(path, low, high, away=(0, 0)):
    """The grip as a panel that follows an open line around a corner or two, between two heights."""
    at, Q, n = beside(path); n = n * (1 if ((Q - np.array(away) * .001) * n).sum() > 0 else -1); N, R = int(round(at[-1] / .00206)), int(round((high - low) / 2.06))
    def put(u, v, h): m = u / N * at[-1]; h = h * .00044; return np.stack([*(np.interp(m, at, Q[:, k]) + np.interp(m, at, n[:, k]) * h for k in (0, 1)), (low + v / R * (high - low)) * .001], -1)
    return outwards(bamboo(N, R, put) if LEVEL[0] < 2 else quads(put(*np.meshgrid(np.linspace(0, N, pick(9, 9, 17, 9)), np.array((0., R)), indexing="ij"), .5))[0], "grip_rubber", 70, away)
def strip(path, line, mat, away=(0, 0), smooth=40):
    """A band along an open line: line = [(how far out, height), ...] in millimetres. Its ends run into what is behind it."""
    at, Q, n = beside(path); n = n * (1 if ((Q - np.array(away) * .001) * n).sum() > 0 else -1); o = np.array(line, float) * .001; k = np.minimum(1, np.minimum(np.arange(len(Q)), np.arange(len(Q))[::-1]))[:, None]
    g = np.stack([np.broadcast_to(Q[:, None, i] + n[:, None, i] * (o[None, :, 0] * k - .0004 * (1 - k)), (len(Q), len(o))) for i in (0, 1)] + [np.broadcast_to(o[None, :, 1], (len(Q), len(o)))], -1); return outwards(quads(g)[0], mat, smooth, away)
def bent(p, r):
    """A flat thing wrapped around an upright pillar with the radius r; its middle looks to the front."""
    q = p.copy(); r = r * .001; f = p.P[..., 0] / r; c, t = np.cos(f), np.sin(f); R = r + p.P[..., 1]; q.P = np.stack([R * c, R * t, p.P[..., 2]], -1); n = p.N; q.N = np.stack([n[..., 1] * c - n[..., 0] * t, n[..., 1] * t + n[..., 0] * c, n[..., 2]], -1); return q._flip()
def braid(points, r, mat, sides=8, pitch=1.0, high=.26):
    """A cord with a braided sleeve along points (s, x, z) in metres: threads that wind to the left and to the right and go over two and under two. r = radius in millimetres, sides = threads that wind one way, pitch = millimetres along the cord from one crossing to the next.
    The hero has twice as many threads, half as wide, and its texture coordinates tell the place across a thread (0 to 1) and along it (metres), for the filaments."""
    q = np.asarray(points, float); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L = at[-1]; sides, pitch, high = (2 * sides, pitch * .52, high * .70) if LEVEL[0] == 0 else (sides, pitch, high)
    if LEVEL[0] > 1: return hose(q[:: pick(1, 1, 4, 8)], (r + high * .5) * .001, mat, 14, exact=True)
    A, B = frames(q); a = np.array(pick((0, .13, .5, .87, 1.), (0, .5, 1.))); two = np.array(pick((0, .16, .55, 1.45, 1.84, 2.), (0, .35, 1.65, 2.))); M = int(L / (pitch * .001)); step = L / M; rise = lambda t: (1 - np.abs(2 * t - 1) ** pick(2.1, 2.6)) ** .5; out, U = [], []; far = math.hypot(np.pi / sides * r * .001, step); q_ = np.random.default_rng(3)
    def put(u, v, h): f = (u + v) * np.pi / sides; w = np.clip((u - v) * step, 0, L); R = (r + h * high) * .001; near = lambda X: np.stack([np.interp(w, at, X[:, k]) for k in range(3)], -1); return near(q) + (near(A) * np.cos(f)[..., None] + near(B) * np.sin(f)[..., None]) * R[..., None]
    for w in range(0, 2 * sides, 2):
        for d in range(-2, M + 2, 2):
            i, j = (w + d) // 2, (w - d) // 2; u, v = np.meshgrid(*((two, a) if w % 4 == 0 else (a, two)), indexing="ij"); s, c = (u, v) if w % 4 == 0 else (v, u); P, K = quads(put(i + u, j + v, rise(u / u.max()) ** pick(.8, 1) * rise(v / v.max()) ** pick(.8, 1) * (.84 + q_.random() * .32 if LEVEL[0] == 0 else 1)), np.stack([c, s * far + q_.random() * .9], -1)); out.append(P); U.append(K)
    P, U = np.concatenate(out), np.concatenate(U) if LEVEL[0] == 0 else None; c = P.mean(1); k = np.stack([np.interp(near_line(c, q, at), at, q[:, n]) for n in range(3)], 1); inward = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * (c - k)).sum() < 0; return Piece(P[:, ::-1], mat, None, U[:, ::-1] if U is not None else None, smooth=60) if inward else Piece(P, mat, None, U, smooth=60)
def strays(points, r, mat, many, seed=5):
    """Filaments that came loose from a braided sleeve, for the hero: fine hairs that leave the cord, bend, and end a little further on. points and r as for braid(), many = how many hairs."""
    if LEVEL[0]: return []
    q = np.asarray(points, float); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; A, B = frames(q); T = unit(np.gradient(q, axis=0)); k = np.linspace(0, 1, 7)[:, None]; g = np.random.default_rng(seed); out = []
    while len(out) < many:
        i = int(np.searchsorted(at, g.uniform(.02, .98) * at[-1])); f = g.uniform(0, 2 * np.pi); n = A[i] * np.cos(f) + B[i] * np.sin(f); a = g.uniform(-1.2, 1.2); t = T[i] * np.cos(a) * g.choice((-1, 1)) + np.cross(T[i], n) * np.sin(a)
        if n[2] < -.1: continue
        out.append(hose(q[i] + n * r * .001 * .97 + (t * k * g.uniform(.6, 1) + n * np.sin(k * np.pi * g.uniform(.45, 1.05)) * g.uniform(.25, .6)) * g.uniform(.8, 2.6) * .001, .000017, mat, section=[(0, 1), (-.87, -.5), (.87, -.5)], exact=True, smooth=80, threads=1))
    return out
def grille(w, holes, d=.8):
    """Holes of a microphone in a small plate, with the dark behind them."""
    if LEVEL[0] > 1: return plate(pill(w, 2.4), -.0001, .00012, "plastic_black", 0)
    x = np.linspace(-1, 1, holes) * (w / 2 - 1.3); return bag(plate([pill(w, 2.4)] + [ring2(d * .0005, pick(20, 24), (a * .001, 0)) for a in x], -.0006, .00012, "anodized_black", .00008), plate(pill(w - .3, 2.1), -.0009, -.00062, "plastic_black", 0))
def port(z=5.3):
    """USB-C on the back of the foot, so that a thing can stand while it is charged."""
    shell = plate([pill(9.1, 3.3), pill(8.5, 2.7)], -.0062, -.0002, "steel_bright", .0001); return on(bag(shell, plate(pill(9., 3.2), -.0064, -.0060, "plastic_black", 0), plate(rect(6.6, .8, .2), -.0061, -.0012, "plastic_black", .0001), *(plate(rect(.32, .86, .02, (x, 0)), -.0050, -.0014, "gold_contact", 0) for x in np.arange(-5, 6) * .55)), BACK, -DEEP, 0, z)
def thread(contacts=True):
    """A quarter-inch thread for a tripod, and the contacts for the battery handle."""
    turns = [(3.65, 0), (3.2, .0)] + [(r, -.2 - .55 * i - .27 * k) for i in range(8) for k, r in enumerate((2.75, 3.15))] + [(2.75, -5.), (0, -5.)]; ring_ = lathe([(3.65, -.4), (3.65, -.05)] + turns[1:], "steel_bright", 40, .05); pins = [on(lathe([(.75, -.2), (.75, .02), (.55, .10), (0, .10)], "gold_contact", 20, .04), BOTTOM, 9.3, x, .15) for x in (-4.5, -1.5, 1.5, 4.5) if contacts]
    return bag(on(ring_, BOTTOM, 0, 0, .25), *pins)
def stud(low, high, r=3.17, pitch=1.27):
    """The screw that goes into such a thread, standing upright in the frame TOP: quarter-inch, 20 turns to the inch. It has a real helix."""
    n, m = seg(40, 10), max(4, int(round((high - low) / pitch * pick(9, 5, 3, 2)))); t = np.linspace(0, 2 * np.pi, n + 1); z = np.linspace(low, high - .02, m + 1); w = (z[:, None] / pitch - t[None] / (2 * np.pi)) % 1; cut_ = np.clip(np.abs(w - .5) * 2 * 1.25 - .125, 0, 1)
    R = r - .62 * (1 - cut_); R = np.minimum(R, r - 1.1 + (high - z)[:, None]); g = np.stack([R * np.cos(t), np.broadcast_to(z[:, None], R.shape), R * np.sin(t)], -1) * .001; g[:, -1] = g[:, 0]; top = np.stack([g[-1][1:], g[-1][:-1], np.repeat(g[-1].mean(0)[None], n, 0)], 1); p = quads(g)[0]
    e = np.cross(p[0, 1] - p[0, 0], p[0, 2] - p[0, 0]) @ (p[0].mean(0) * (1, 0, 1)); p = p if e > 0 else p[:, ::-1]; top = top if np.cross(top[0, 1] - top[0, 0], top[0, 2] - top[0, 0])[1] > 0 else top[:, ::-1]; return Piece(np.concatenate([p, top]), "steel_bright", smooth=35)
def column(): return slab(poly(octagon(), CORNER), 0, .2, 0, "z")
def band(low, high):
    """The bright steel ring between the grip and what is above it."""
    line = [(1.6, low - .3), (-.10, low - .1), (-.22, low + .1), (-.22, high - .25), (-.08, high - .05), (.6, high)] if LEVEL[0] < 2 else [(.25, low - .1), (-.2, low + .3), (-.2, high - .3), (.25, high)]; return on(loft(outline(), line, "steel_bright", top=False), TOP, 0, 0, 0)
FOOT = 10.                                               # its top
def foot(contacts=True):
    """The lower end of a handle, and what is built into it: the socket behind, the thread below, the eye for a strap at the left."""
    fine = LEVEL[0] < 2; body = within(.0026, within(pick(.0003, 0), column(), half(mm(0, 0, FOOT), (0, 0, 1))), half((0, 0, 0), (0, 0, -1)))
    if fine: body = cut(.0003, body, slab(slot(9.5, 3.7), -.0065, .01).to(mm(-DEEP, 0, 5.3), *BACK), rod(mm(0, 0, -1), mm(0, 0, 6), .0037), slab(box_(7.4, 4.4, 1.6), -.0034, .01).to(mm(1.7, -WIDE, 5.4), *LEFT), *([slab(slot(12.4, 2.6), -.0006, .01).to(mm(9.3, 0, 0), *BOTTOM)] if contacts else []), *(rod(mm(-1, x, -1), mm(-1, x, 1.3), .0018) for x in (-13.8, 13.8)))
    parts = [port(), thread(contacts), hose(mm([(1.7, -WIDE + 1.1, 2.6), (1.7, -WIDE + 1.1, 8.2)]), .0006, "steel_bright", 14), *(screw(mm(s, x, .35), (0, 0, -1), .0030, .0003, "steel_bright", .5, .8, "sunk") for s, x in ((-1, 13.8), (-1, -13.8)))] if fine else []
    return solid_(body, .00042, "anodized_graphite", 16000), parts
release = partial(millimetres.release, brand="Rekala")
