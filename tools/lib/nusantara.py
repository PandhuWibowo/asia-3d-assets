"""Traditional dress: the patterns of batik, the folded head cloths, woven belts with their buckles, and the dagger in the belt. Patterns are drawn after the traditional ones, not after any one cloth.
Head pieces are made around the skull of the person who wears them, like the caps in trims.py; what sits in the belt is laid on the clothes, like the parts in kit.py."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import unit
from cloths import dye, even_colour
from complexion import by_rows, noise3, srgb
from ground import F32, mix, ss
from hats import Hat, bolt
from kit import flow, rest, turned_
from shoes import outwards, tube
from solid import LEVEL
from trims import bell, corners, grid, lin
fine = lambda a, b: a if LEVEL[0] == 0 else b; UP = np.array((0, 0, 1.)); tile = lambda q, n: (q + n / 2) % n - n / 2
# ---------------------------------------------------------------- batik: f(x, y, piece) in millimetres, like the patterns in cloths.py
def _wax(C, d, colour, soft=.22):
    """Dyes the places where d (millimetres from the edge of a shape) is below zero; wax never gives a knife-sharp edge."""
    a = np.clip(.5 - d / soft, 0, 1)[..., None].astype(F32); C += (dye(colour) - C) * a
def _hand(x, y, much=.45, seed=31):
    """Lines drawn by hand tremble a little."""
    P = (x, y, 0 * x); return x + F32(much) * noise3(P, 7., seed, 2), y + F32(much) * noise3(P, 7., seed + 1, 2)
def _aged(C, x, y, seed=41):
    """Dye goes through cotton unevenly, and the wax lets fine cracks through."""
    P = (x, y, 0 * x); return np.clip(C * (1 + F32(.08) * noise3(P, 34., seed, 3) + F32(.05) * noise3(P, 2.2, seed + 1, 2))[..., None], 0, 1)
def parang(base="#e3cfa4", dark="#33200f", mid="#8a5228", k=62.):
    """Oblique rows of linked curved blades with a row of small diamonds between them; k = millimetres from row to row."""
    def f(x, y, piece):
        x, y = _hand(x, y); p, q = (x + y) * F32(.7071), (x - y) * F32(.7071); r = tile(q, k); w = k / 2; ph = p + F32(.55) * r + F32(k * .115) * np.sin(r / w * np.pi); a = tile(ph, k * .62); row = np.abs(r) - w * .78; body = np.abs(a) - k * .215 * (1 - .35 * (r / w) ** 2); C = np.broadcast_to(dye(base), (*x.shape, 3)).copy()
        _wax(C, np.maximum(body, row), dark); _wax(C, np.maximum(np.abs(body + k * .050) - k * .011, row + k * .03), base); _wax(C, np.maximum(np.abs(a) - k * .085 * (1 - .6 * (r / w) ** 2), row + k * .07), mid); _wax(C, np.maximum(np.abs(body - k * .036) - k * .008, row), mid); _wax(C, np.abs(np.abs(r) - w * .845) - k * .012, dark); d = tile(p, k * .31); m = np.abs(np.abs(r) - w); _wax(C, np.abs(d) + m - k * .068, mid); _wax(C, np.abs(d) + m - k * .030, base); _wax(C, np.hypot(d, m) - k * .012, dark); C = _aged(C, x, y); return C, C, None
    return f
def kawung(base="#23150e", light="#d8b27a", dot="#7a4a26", n=44.):
    """Four palm fruits around a point, again and again."""
    def f(x, y, piece):
        x, y = _hand(x, y, .35); a, b = tile(x, n) / n, tile(y, n) / n; p, q = np.abs(a + b) * F32(.7071), np.abs(a - b) * F32(.7071); e = np.minimum(np.hypot((p - .25) / .195, q / .112), np.hypot(p / .112, (q - .25) / .195)); C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); u = n * .12
        _wax(C, (e - 1) * u, light); _wax(C, (np.abs(e - .74) - .05) * u, dot); _wax(C, (e - .22) * u, dot); _wax(C, np.hypot(a, b) * n - n * .040, light); _wax(C, np.hypot(np.abs(a) - .5, np.abs(b) - .5) * n - n * .034, light); _wax(C, np.hypot(np.abs(a) - .5, np.abs(b) - .5) * n - n * .014, dot); C = _aged(C, x, y); return C, C, None
    return f
def songket(base="#7a1420", gold="#d2a64c", second=None, n=54., hem=118., top=None, thread=.8):
    """Silk with gold thread woven in: scattered eight-petalled flowers in a net of small diamonds, and along the hem the bamboo shoots, a row of tall triangles between bands. The gold follows the threads, so every slanting line is a small staircase. hem = height of the border, top = the height (millimetres) of a narrow border at the upper edge. It gives a fourth picture: where the threads are metal."""
    def f(x, y, piece):
        q = F32(thread); X, Y = (np.floor(x / q) + F32(.5)) * q, (np.floor(y / q) + F32(.5)) * q; C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); on = np.zeros(x.shape, F32); body = Y > hem
        def ink(d, c, metal, where=True):
            k = np.where(where, np.clip(F32(.5) - d / F32(.25), 0, 1), 0).astype(F32); C[:] = mix(C, dye(c), k); on[:] = on + (F32(metal) - on) * k
        row = np.floor((Y - hem) / F32(n * .5) + F32(.5)); a, b = tile(X + F32(n * .5) * (row % 2), n), Y - hem - row * F32(n * .5); r = np.hypot(a, b); t = np.arctan2(b, a); petal = np.abs(np.cos(t * 4)); flower = r - n * .200 * (F32(.60) + F32(.40) * petal)
        net = np.abs(tile(X + Y, n)) + np.abs(tile(X - Y, n)) * 0; net2 = np.abs(tile(X - Y, n)); dash = np.minimum(np.abs(tile(X, q * 6)), 9) - q * F32(1.6); ink(np.maximum(np.minimum(np.abs(net - n * .5), np.abs(net2 - n * .5)) - F32(.9), dash), gold, 1., body & (r > n * .23))
        ink(flower, gold, 1., body); ink(np.abs(r - n * .118) - F32(.55), base, 0., body); ink(r - n * .060, second or base, 0., body); ink(r - n * .030, gold, 1., body); m, k = tile(X + F32(n * .25), n * .5), tile(Y - hem, n * .5); ink(np.abs(np.abs(tile(X, n)) - n * .5 * 0 - n * .5) + np.abs(tile(b, n * .5)) - n * .052, gold, 1., body & (r > n * .26))
        # the border: bands, the bamboo shoots, a row of diamonds
        w = F32(hem * .33); lo, hi = F32(hem * .15), F32(hem * .80); u = np.abs(tile(X, w)); up = np.clip((Y - lo) / (hi - lo), 0, 1); shoot = u - w * F32(.46) * (1 - up) ** F32(.86); inside = (Y > lo) & (Y < hi); ink(shoot, gold, 1., inside); ink(np.abs(shoot + F32(2.6)) - F32(.75), base, 0., inside); ink(np.abs(shoot + F32(6.0)) - F32(.6), base, 0., inside & (up < .62)); ink(np.abs(u + np.abs(tile(Y - lo - hem * .10, hem * .125)) - hem * .030) - F32(.5), base, 0., inside & (up < .50)); between = np.abs(tile(X + w / 2, w)) + np.abs(Y - hem * .66) * F32(.6) - hem * .026; ink(between, gold, 1., inside & (shoot > 1.6))
        for y0, h in ((.015, .012), (.050, .008), (.115, .010), (.835, .008), (.945, .010), (.985, .006)): ink(np.abs(Y - hem * y0) - hem * h, gold, 1., Y < hem)
        for y0 in (.082, .890): ink(np.abs(tile(X, hem * .072)) + np.abs(Y - hem * y0) - hem * .024, gold, 1., Y < hem)
        if top:
            ink(np.abs(Y - top + F32(16.)) - F32(17.), base, 0.)
            for y0, h in ((3., 1.), (8., .8), (24., .8), (29., 1.)): ink(np.abs(Y - top + F32(y0)) - F32(h), gold, 1.)
            z = np.abs(Y - top + F32(16.)); ink(np.abs(np.abs(tile(X, 14.)) + z - F32(6.0)) - F32(.9), gold, 1., z < 7); ink(np.abs(tile(X, 14.)) + z - F32(2.4), gold, 1., z < 7)
        lay = np.sin(y * F32(2 * math.pi) / q); C *= (1 + F32(.10) * lay * on)[..., None]; C = _aged(C, x, y, 47); return C, C, on * (F32(.13) + F32(.04) * lay), on
    return f
# ---------------------------------------------------------------- pictures
def _pack(C, h, rough, sx, sy, metal=None, cut=slice(None)):
    gx, gy = np.gradient(h, axis=1) / F32(sx), np.gradient(h, axis=0) / F32(sy); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32)[cut], np.stack([-gx * k, -gy * k, k], -1).astype(F32)[cut], np.stack([np.ones_like(rough), np.clip(rough, .08, 1), 0 * rough if metal is None else metal], -1).astype(F32)[cut]
def brocade(base, gold="#c99b45", second="#7a1c1c", long=1., high=.07):
    """A belt woven with gold thread: diamonds in a row between two borders. The lower half of the picture is the belt around the waist, the upper half its end."""
    def f(size):
        sx, sy = long * 1000 / size, high * 2000 / size; H = F32(high * 1000)
        def rows(r0, r1):
            pad = 2; r = np.arange(r0 - pad, r1 + pad); y = ((r + .5) / size).astype(F32)[:, None]; X = np.broadcast_to(((np.arange(size) + .5) / size).astype(F32)[None] * F32(long * 1000), (len(r), size)); Y = np.broadcast_to((y % F32(.5)) * F32(high * 2000), X.shape); a = tile(X, H * F32(.60)); b = np.abs(Y - H / 2); d = np.minimum(Y, H - Y); C = np.broadcast_to(lin(base), (*X.shape, 3)).copy(); on = np.zeros_like(X)
            def ink(e, c, metal): k = np.clip(.5 - e / F32(.35), 0, 1); C[:] = mix(C, lin(c), k); on[:] = on + (metal - on) * k
            ink(np.abs(d - H * F32(.10)) - H * F32(.020), gold, 1.); ink(np.abs(d - H * F32(.045)) - H * F32(.012), gold, 1.); e = np.abs(a) + b; ink(np.abs(e - H * F32(.27)) - H * F32(.022), gold, 1.); ink(e - H * F32(.19), second, 0.); ink(np.abs(e - H * F32(.13)) - H * F32(.018), gold, 1.); ink(np.hypot(a, b) - H * F32(.045), gold, 1.); o = np.abs(tile(X + H * F32(.30), H * F32(.60))); ink(o + np.abs(b - H * F32(.24)) - H * F32(.060), gold, 1.); ink(np.maximum(np.abs(tile(X, H * F32(.10))) + np.abs(d - H * F32(.155)) - H * F32(.024), -9), gold, 1.)
            thread = np.sin(X * F32(2 * math.pi / .7)) * np.sin(Y * F32(2 * math.pi / .7)); lay = np.sin((X * F32(.96) + Y * F32(.28)) * F32(2 * math.pi / .55)); P = (X, Y, 0 * X); h = F32(.05) * thread * (1 - on) + on * (F32(.16) + F32(.07) * lay); C *= (1 + F32(.12) * thread * (1 - on) + F32(.12) * lay * on + F32(.09) * noise3(P, 11., 5, 3))[..., None]; return _pack(C, h, F32(.90) - on * F32(.46) + F32(.05) * lay * on, sx, sy, on * F32(.82), slice(pad, -pad))
        return (*by_rows(size, rows), {})
    return f
def shorn(c, z):
    """Nothing of the cloth c shows above the height z: there a belt lies on it, and folds that slipped out above the belt are left out."""
    k = c["S"][c["T"]][..., 2].max(1) < z; c["T"], c["uv"] = c["T"][k], c["uv"][k]; return c
def clasp(c):
    """An invented buckle: a flower in a frame of beads."""
    w, h = c.w, c.h; x, y = w / 2, h / 2; c.rect(0, 0, w, h, "#b08038"); c.rect(3, 3, w - 3, h - 3, "#e6bd66"); c.rect(6, 6, w - 6, h - 6, "#b88a40")
    for q in range(8): a = q * math.pi / 4; c.oval(x + 13 * math.cos(a), y + 13 * math.sin(a), 7.5, 4.6, "#e2b65a", math.degrees(a))
    c.oval(x, y, 9, 9, "#b88a40"); c.oval(x, y, 6.5, 6.5, "#f0cc78"); [c.oval(q, r, 2.6, 2.6, "#e2b65a") for q in (11, w - 11) for r in (11, h - 11)]
def timber(colour, long=160., wide=90., shine=.6, seed=3):
    """Polished wood with dark figure, as it is chosen for the sheath of a dagger."""
    def f(size):
        w = h = max(512, size // 2); y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij"); X, Y = x.astype(F32) * F32(long), y.astype(F32) * F32(wide); bend = noise3((X * F32(.5), Y, 0 * X), 26., seed, 3); ring = np.sin((Y * F32(.9) + F32(11.) * bend) * F32(2 * math.pi / 7.)); pore = np.maximum(noise3((X * F32(.10), Y, 0 * X), .45, seed + 1, 2), 0); dark = ss(noise3((X * F32(.35), Y, 0 * X + 9), 17., seed + 2, 3), .10, .32); C = np.broadcast_to(lin(colour), (h, w, 3)) * (1 + F32(.22) * ring - F32(.35) * pore)[..., None]; C = C * (1 - F32(.72) * dark)[..., None]; return (*_pack(C, -F32(.02) * pore, F32(.42 - .2 * shine) + F32(.2) * pore, long / w, wide / h), {"Coat Weight": .5 * shine, "Coat Roughness": .12})
    return f
# ---------------------------------------------------------------- head cloths
class Blangkon:
    """The Javanese head cloth in the way of Yogyakarta, folded over a form and sewn: a plain cloth over the crown that ends in a round knob at the back, two sheets of batik from the temples to the crown with a border along their edge, and seventeen narrow pleats that come from both temples, cross in the middle of the forehead, and run out on the other side. Under the knob the ends are tied, and two small tails stand out. V, T = the skull, seen from between the eyes."""
    LONG, HIGH, RA, FOLD, PLEATS, SPAN = 600., 350., .105, .00055, (9, 8), (14, 272)
    def __init__(s, V, T, pattern, plain="#21150e", line="#d8b67c", front=.044, back=.008, knob=.0205, thick=.0046):
        s.pattern, s.plain, s.line, s.knob, s.thick = pattern, plain, line, knob, thick; s.rim = lambda y: front + (back - front) * np.clip((y + .03) / .19, 0, 1); tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); n = 224; a = np.arange(n) / n * 2 * math.pi; d = np.stack([np.sin(a), -np.cos(a), np.zeros(n)], 1); C = s.C = np.array((0, .068, .024)); e = s.e = np.linspace(-.18, math.pi / 2, 61); R = np.empty((len(e), n))
        for j, t in enumerate(e):
            for i in range(n): o = d[i] * math.cos(t) + UP * math.sin(t); hit = tree.ray_cast(Vector(C + o * .30), Vector(-o), .30)[0]; R[j, i] = np.linalg.norm(np.array(hit) - C) if hit is not None else R[j - 1, i]
        F = np.fft.rfft(R, axis=1); F[:, 8:] = 0; R = np.fft.irfft(F, n, axis=1)
        for _ in range(10): R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
        R[-6:] += (R[-1].mean() - R[-6:]) * np.linspace(.2, 1, 6)[:, None]; s.R = R; low = np.zeros(n)
        for _ in range(12): r = np.array([np.interp(low[i], e, R[:, i]) for i in range(n)]) + thick; low = np.arcsin(np.clip((s.rim(C[1] + d[:, 1] * r * np.cos(low)) - C[2]) / r, -.5, .5))
        t = (a + math.pi) % (2 * math.pi) - math.pi; low = low + .0030 / s.RA * np.exp(-(t / .33) ** 2); s.low = lambda x: np.interp(np.asarray(x) % (2 * math.pi), np.r_[a, 2 * math.pi], np.r_[low, low[0]])
        s.steep = s.low(0.), math.pi - s.low(math.pi)  # the line over the middle of the head, as an angle from the forehead over the crown to the back
    def under(s, P):
        """Which places lie inside it."""
        return P[:, 2] > s.rim(P[:, 1]) + .003
    # places on the head: a direction from its middle and how far out
    def at(s, D, out):
        n = s.R.shape[1]; x = np.arctan2(D[..., 0], -D[..., 1]) / (2 * math.pi) % 1 * n; y = np.clip((np.arcsin(np.clip(D[..., 2], -1, 1)) - s.e[0]) / (s.e[1] - s.e[0]), 0, len(s.e) - 1.0001); i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; i %= n; k = (i + 1) % n; r = (s.R[j, i] * (1 - f) + s.R[j, k] * f) * (1 - g) + (s.R[j + 1, i] * (1 - f) + s.R[j + 1, k] * f) * g; return s.C + D * (r + s.thick + .0035 * np.clip(D[..., 2], 0, 1) + out)[..., None]
    def way(s, x, h):
        """The direction x metres round from the middle of the forehead and h metres above the edge."""
        a, e = np.asarray(x) / s.RA, s.low(np.asarray(x) / s.RA) + np.asarray(h) / s.RA; return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)
    def gap(s, f):
        """Half of the width that the two sheets leave free over the crown, as an angle; f = 0 at the forehead, 1 at the back."""
        x = np.linspace(0, 1, 201); y = np.interp(x, (0, .035, .10, .20, .33, .48, .62, .74, .84, .92, 1), (.004, .010, .058, .128, .192, .226, .226, .218, .236, .258, .262))
        for _ in range(60): y[1:-1] = .5 * y[1:-1] + .25 * (y[:-2] + y[2:])
        return np.interp(f, x, y)
    def middle(s, t, side): D = np.stack([np.tan(side), -np.cos(t), np.sin(t)], -1); return D / np.linalg.norm(D, axis=-1, keepdims=True)
    def net(s, P, U, k=1):
        """A net of points as a part: its faces look away from the head where most of them do (k = -1: towards it)."""
        r, c = P.shape[:2]; T = grid(r, c, closed=False); X = P.reshape(-1, 3); N = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = T if k * (N * (X[T].mean(1) - s.C)).sum() > 0 else T[:, ::-1]; return X, T, (np.asarray(U, float) / (s.LONG, s.HIGH)).reshape(-1, 2)[T]
    def crown(s):
        """The plain cloth over the crown, with the knob at the back: its neck is narrower than the ball, and the cloth is gathered there."""
        a, b = s.steep; t = np.r_[np.linspace(a, b - .62, fine(92, 24)), np.linspace(b - .62, b, fine(70, 18))[1:]]; c = np.linspace(-1, 1, fine(53, 17)); t, c = np.meshgrid(t, c, indexing="ij"); w = s.gap((t - a) / (b - a)) + .10; side = c * w; m = b - .0275 / s.RA; u, v = side * s.RA, (m - t) * s.RA; K = s.knob; d = np.hypot(u / 1.20, v / .96) + 1e-9; d1, d2 = 1.42 * K, 1.95 * K; top = 2.02; q = np.clip(d / d1, 0, 1); be = q * top; r = np.where(d < d1, K * np.sin(be), np.interp(d, (d1, d2, 9), (K * math.sin(top), d2, 9))); high = np.where(d < d1, .86 * K * (np.cos(be) - math.cos(top)), 0); ph = np.arctan2(v, u); fold = np.sin(ph * 17 + 1.4 * np.sin(ph * 3 + 1)) + .6 * np.sin(ph * 29 + 2); near = np.exp(-((d - d1 * .97) / (K * .20)) ** 2); r = r + .00045 * fold * near; long = sum(np.exp(-((ph - math.pi / 2 - o) / w) ** 2) * g for o, w, g in ((-.95, .10, .8), (-.55, .13, 1.), (-.12, .09, .7), (.30, .14, 1.), (.78, .11, .8), (1.2, .1, .6))); high = high + .00075 * long * ss(d, .30 * d1, .85 * d1) * ss(d, d2 * 1.05, d1 * .95) + .00032 * noise3((u * 1e3, v * 1e3, 0 * u), (7., 15., 9.), 21, 2) * ss(d, d2, d1); high = high + .0012 * np.clip((d2 - d) / (d2 - d1), 0, 1) ** 2 * (d >= d1) + .00025 * fold * np.exp(-((d - d1 * 1.12) / (K * .30)) ** 2)
        k = np.where(d < d2, r / d, 1); N = s.middle(np.array(m), np.array(0.)); P = s.at(s.middle(m - v * k / s.RA, u * k / s.RA), .0003 * noise3((u * 1e3, v * 1e3, 0 * u), (30., 12., 9.), 7, 2)) + (N - UP * .16) * high[..., None]; along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, c.shape[1] // 2], axis=0), axis=1))] * 1000; U = np.stack([4 + np.broadcast_to(along[:, None], u.shape), 289 + u * 1000], -1); return s.net(P, U)
    def sheet(s, k):
        """One sheet of batik, k = 1 on the right of the picture, -1 on the left: from the edge over the ear to its border beside the crown, where it is turned over."""
        a, b = s.steep; q = np.linspace(0, 1, fine(150, 40)); t = a + .0095 / s.RA + (b - .008 / s.RA - a - .0095 / s.RA) * q; E = s.middle(t, k * s.gap((t - a) / (b - a))); end = np.arctan2(abs(E[-1, 0]), -E[-1, 1]); x = k * end * q * s.RA; F = s.FOLD; O = 2 * F + .0001; D = s.way(x, 0 * x); ang = np.arccos(np.clip((D * E).sum(1), -1, 1)); v = np.linspace(0, 1, fine(58, 14)) ** .92
        def go(v): v = np.asarray(v, float)[..., None]; return (D * np.sin((1 - v) * ang[:, None]) + E * np.sin(v * ang[:, None])) / np.sin(ang)[:, None]
        rows = [s.at(s.way(x, 0 * x + h), o) for h, o in ((.0030, -.0036), (-.0008, -.0024), (-.0014, -.0008), (-.0009, .0005))]; main = np.stack([s.at(go(0 * q + g), 0.) for g in v]); far = np.linalg.norm(np.diff(main, axis=0), axis=2); far = np.vstack([np.cumsum(far[::-1], 0)[::-1], np.zeros((1, len(q)))]) * 1000; hub = s.at(s.way(np.array(0.), np.array(.009)), 0.); Y = main - hub; dist = np.linalg.norm(Y, axis=2) * 1000; turn = np.arctan2(Y[..., 2], k * Y[..., 0] + .55 * Y[..., 1])
        soft = .42 * np.sin(turn * 23 + 2.2 * noise3((turn * 40, dist * .10, 0 * dist), 9., 3 + k, 1)) * np.exp(-((dist - 26) / 34) ** 2) + .55 * noise3((turn * 60, dist * .16, 0 * dist), 9., 11 + k, 2) * ss(dist, 20, 60); soft = soft * ss(far, 0, 9); rows += [s.at(go(0 * q + g), O + 1e-3 * z) for g, z in zip(v, soft)]
        step = F / (ang * s.RA); rows += [s.at(go(1 + step * math.sin(p)), O - F * (1 - math.cos(p))) for p in np.linspace(0, math.pi, fine(7, 4))[1:]] + [s.at(go(1 - .004 / (ang * s.RA)), .0001)]; n = len(rows) - 4 - len(v); along = np.gradient(main[-1], axis=0); across = main[-3] - main[-1]; lean = (along * across).sum(1) / (np.linalg.norm(along, axis=1) * np.linalg.norm(across, axis=1)); up = np.sqrt(1 - lean * lean); y = [far[0] + g for g in (9, 5, 3, 1.4)] + list(far) + [0 * q - 1.7 * i / (n - 1) for i in range(1, n)] + [0 * q - 3.6]; y = np.stack(y); return s.net(np.stack(rows), np.stack([(0 if k > 0 else 300) + np.clip(s.SPAN[0] + s.SPAN[1] * q + y * lean, 1, 299), 4 + y * np.where(y > 0, up, 1)], -1))
    def pleats(s, k):
        """The narrow pleats of one side: each lies over the one above it with a round fold; from the knot at the back they run around the head, draw together towards the middle of the forehead, cross the pleats of the other side, and fan out until they are lost in the sheet."""
        n = s.PLEATS[0 if k > 0 else 1]; seed = 40 + k; F = s.FOLD; z = np.linspace(math.pi - .035, 0, fine(100, 34)); d = np.linspace(0, .078, fine(38, 12))[1:]; r = np.random.default_rng(seed); j = np.arange(n + 1)[:, None]; x = z * s.RA; gap = (1.35 + 1.95 * ss(z, 0., .80) - 2.25 * ss(z, 1.25, 2.75)) * 1e-3 * 9 / n; L = np.stack([np.broadcast_to(x, (n + 1, len(z))), -.0004 + j * gap], -1); psi = np.radians(29 + 38 * j / n) * ss(d, 0., .015); w = np.diff(np.r_[0, d]); fan = np.stack([-np.cumsum(np.cos(psi) * w, 1), np.cumsum(np.sin(psi) * w, 1)], -1) + L[:, -1:]; L = np.concatenate([L, fan], 1); long = np.r_[np.cumsum(np.r_[0, -np.diff(x)]), x[0] + d] * 1000; far = np.r_[-x, d]  # far = metres after the crossing
        wave = np.stack([noise3((long, 0 * long + 37. * i, 0 * long), 34., seed, 2) for i in range(n + 1)]) * .16 * np.r_[gap, np.full(len(d), gap[-1] * 1.6)]; wave[0] = 0; L[..., 1] += wave; over = ss(far, -.030, -.012) * ss(far, .040, .020) * (.0021 if k > 0 else 0.); out = []
        for i in range(n):
            a, b = L[i], L[i + 1]; G = b - a; g = np.linalg.norm(G, axis=1); u1 = r.uniform(-12, 8); keep = ss(far, .072 + u1 * 1e-3, .040 + u1 * 1e-3) * .96 + .04; T = 3 * F * keep * (1 + .10 * noise3((long, 0 * long, 0 * long), 22., seed + i, 2)); f = F * keep; base = 2 * F + .0002 + over - .0016 * (1 - keep); e = f / np.maximum(g, 1e-6)
            low = [(-.45, 0.)] if i else [(.10, -.0010), *((-.30 + e * (1 - math.cos(p)), f * (1 - math.cos(p))) for p in np.linspace(0, 1.2, fine(4, 2)))]
            m = fine(5, 3); q = np.linspace(-.45 if i else -.25, 1, m + 1)[1:]; rows = [(np.broadcast_to(c, g.shape), base + o) for c, o in low]; rows += [(np.minimum(c, 1 - e), base + T * (np.minimum(c, 1 - e) + .5) / 1.5 + .10 * T * math.sin(math.pi * min(max(c, 0), 1))) for c in q]; crest = base + T * (1.5 - e) / 1.5; rows += [(1 - e + e * math.sin(p), crest - f * (1 - math.cos(p))) for p in np.linspace(0, math.pi, fine(6, 4))[1:]] + [(1 - e - .9 * e - .15, crest - 2 * f)]
            P = np.stack([s.at(s.way(k * (a[:, 0] + G[:, 0] * c), a[:, 1] + G[:, 1] * c), o) for c, o in rows]); fold = np.cumsum([0.] + [math.pi / (fine(6, 4) - 1)] * (fine(6, 4) - 1)) * F * 1000; y = [8.2 + (np.minimum(c, 1 - e) - 1 + e) * g * 1000 for c, _ in rows[: len(low) + m]] + [0 * g + 8.2 + q_ for q_ in fold[1:]] + [0 * g + 9.95]; slot = 152 + 10 * i; U = np.stack([np.broadcast_to(1 + long * 297 / long[-1] + (0 if k > 0 else 300), P.shape[:2]), slot + np.clip(np.stack(y), .1, 9.95)], -1); out.append(s.net(P, U))
        return out
    def tails(s):
        """The knot under the knob, and the two small ends that stand out beside it."""
        out = []; b = s.RA * math.pi; o = s.at(s.way(np.array(b), np.array(.0060)), .0042); N = np.array((0, 1., 0)); t, p = np.meshgrid(np.linspace(0, 2 * math.pi, fine(41, 17)), np.linspace(-1, 1, fine(23, 9)), indexing="ij"); r = np.sqrt(np.clip(1 - np.abs(p) ** 2.6, .001, 1)) * (1 + .07 * np.sin(p * 9 + 1.2 * np.sin(t))); P = o + np.stack([p * .0098, r * .0060 * np.cos(t), r * .0056 * np.sin(t)], -1); out.append(s.net(P, np.stack([392 + t / (2 * math.pi) * 38, 262 + p * 9], -1)))
        for k in (1, -1):
            t = np.linspace(0, 1, fine(34, 12)); x = b - k * (.004 + .040 * t); h = .0050 + .0045 * t + .0030 * np.sin(math.pi * t) + k * .0006; lift = .0046 + .0115 * t ** 1.7; w = np.interp(t, (0, .10, .30, .60, .82, .95, 1), (.0030, .0038, .0056, .0060, .0042, .0016, .0004)); c = np.linspace(-1, 1, fine(15, 7)); side = []
            for face in (1, -1): f = np.minimum(.0008, w[:, None] * .5) * np.sqrt(np.clip(1 - np.abs(c) ** 6, 0, 1)); side.append(s.at(s.way(x[:, None] + 0 * c, h[:, None] + w[:, None] * c), lift[:, None] + face * f + .0016 * (1 - np.abs(c)) * np.sin(math.pi * np.clip(t * 1.1, 0, 1))[:, None] + .0009 * np.sin(c * 3 + t[:, None] * 7 + k)))
            for face, P in zip((1, -1), side): out.append(s.net(P, np.stack([np.broadcast_to(440 + (0 if k > 0 else 75) + 62 * t[:, None], P.shape[:2]), 262 + face * 12.5 + 1000 * w[:, None] * c], -1), face))
        return out
    def inside(s):
        """What is seen from below: a dark band that leans to the skin."""
        x = np.linspace(-math.pi, math.pi, fine(161, 49)) * s.RA; P = np.stack([s.at(s.way(x, 0 * x + h), o) for h, o in ((.0004, -.0024), (.0012, -.0037), (.0060, -.0043), (.0140, -.0046), (.0240, -.0046))]); return s.net(P, np.stack([np.broadcast_to((x / s.RA / (2 * math.pi) + .5) * 596 + 2, P.shape[:2]), np.broadcast_to(np.linspace(338, 348, 5)[:, None], P.shape[:2])], -1), -1)
    def parts(s, origin, bone): return [("blangkon", V + origin, T, U, bone) for V, T, U in [s.crown(), s.sheet(1), s.sheet(-1), *s.pleats(1), *s.pleats(-1), *s.tails(), s.inside()]]
    def picture(s, size):
        """All pieces of the cloth side by side, in millimetres: the two sheets, the pleats with a pale line along each fold, then the plain crown, the tails, and the band inside."""
        sx, sy = s.LONG / size, s.HIGH / size
        def rows(r0, r1):
            pad = 2; r = np.arange(r0 - pad, r1 + pad); Y = np.broadcast_to(((r + .5) * sy).astype(F32)[:, None], (len(r), size)); X = np.broadcast_to(((np.arange(size) + .5) * sx).astype(F32)[None], Y.shape); left = X > 300; p = np.where(left, X - F32(300), X); sheet, strip = Y < 151, (Y >= 151) & (Y < 243); tail = (Y >= 243) & (Y < 336) & (X > 388); slot = np.clip(np.floor((Y - F32(152)) / 10), 0, 8); q = np.where(sheet, Y - F32(4), np.where(strip, Y - F32(152) - 10 * slot, np.abs(np.abs(Y - F32(262)) - F32(12.5))))
            cx = np.where(sheet, p + left * F32(40), np.where(strip, p + slot * F32(57.3) + left * F32(211), X)); cy = np.where(sheet, q, np.where(strip, q + slot * F32(17.3) + left * F32(9), Y)); C, _, _ = s.pattern(cx, cy, None); C = np.array(C); a, b = _hand(cx, q, .20, 61); dark = _aged(np.broadcast_to(dye(s.plain), (*X.shape, 3)), cx, cy, 53); pale, brown = "#ecd9ae", "#9a6a3a"
            t = np.abs(tile(a + F32(1.6) * np.sin(b * F32(.42)), 15.)) / F32(7.5); wave = F32(12.6) + F32(46) * ss(p, 26, 135).astype(F32) * (F32(1) - F32(.25) * ss(p, 190, 290).astype(F32)); flame = F32(13) * (1 - t) ** F32(1.7) * ss(wave, 14, 30).astype(F32); slope = F32(13 * 1.7 / 7.5) * (1 - t) ** F32(.7); d = (b - wave - flame) / np.sqrt(1 + slope * slope)
            def ink(d, colour, where): k = (np.clip(F32(.5) - d / F32(.20), 0, 1) * where)[..., None].astype(F32); C[:] = C + (dye(colour) - C) * k
            k = np.where(sheet, np.where((b < 15.4) | (wave < 21), 0, np.clip(F32(.5) - d / F32(.20), 0, 1)), 0).astype(F32)[..., None]; C[:] = dark + (C - dark) * k; out = sheet & (b > 15.2) & (wave > 21); ink(np.abs(d) - F32(.32), pale, out); ink(np.abs(d - F32(1.35)) - F32(.18), brown, out)
            g, h = tile(cx + F32(12) * (np.floor(cy / F32(12) + F32(.5)) % 2), 24.), tile(cy, 12.); ring = np.minimum(np.hypot(g, h), np.abs(np.hypot(g, h) - F32(1.35)) + F32(.34) * (np.cos(6 * np.arctan2(h, g)) < .2)); ink(ring - F32(.26), brown, (sheet & (d > 3.4) & (b > 13)) | (~sheet & ~strip & ~tail & (Y < 336)))
            e = tile(a, 7.); u, v = (e * F32(.80) + (b - F32(6.2)) * F32(.60)), ((b - F32(6.2)) * F32(.80) - e * F32(.60)); leaf = (np.hypot(u / F32(3.5), v / F32(1.45)) - 1) * F32(1.5); o = tile(a + F32(3.5), 7.)
            for at_, wide, c in ((1.4, .34, s.line), (10.9, .34, s.line), (12.3, .22, brown)): ink(np.abs(b - F32(at_)) - F32(wide), c, sheet & ((b < 8.6) | (p > 46)))
            ink(leaf, pale, sheet); ink(np.maximum(np.abs(v) - F32(.16), leaf + F32(.5)), s.plain, sheet); [ink(np.hypot(o, b - F32(z)) - F32(.42), s.line, sheet) for z in (3.4, 8.4)]; ink(np.maximum(np.abs(tile(a, 1.7)) - F32(.26), np.abs(b - F32(13.9)) - F32(1.2)), s.line, sheet & (wave > 16))
            shown = strip * ss(p, 276, 251).astype(F32); ink(np.abs(b - F32(7.42)) - F32(.43), pale, shown * (slot % 2 == 0)); ink(np.abs(b - F32(7.42)) - F32(.43), s.line, shown * (slot % 2 == 1)); ink(np.abs(b - F32(5.9)) - F32(.17), brown, shown); half = np.interp(np.where(X > 512, X - F32(515), X - F32(440)) / F32(62), (0, .10, .30, .60, .82, .95, 1), (3.0, 3.8, 5.6, 6.0, 4.2, 1.6, .4)).astype(F32); ink(np.abs(q - half + F32(1.2)) - F32(.30), s.line, tail & (X > 440)); ink(np.abs(q - half + F32(2.2)) - F32(.14), brown, tail & (X > 440))
            th = np.sin(cx * F32(2 * math.pi / .5)) * np.sin(cy * F32(2 * math.pi / .5)); crease = noise3((cx, cy, 0 * cx), 5.5, 71, 3); h = F32(.012) * th + F32(.050) * crease + F32(.035) * noise3((cx * F32(.22), cy, 0 * cx), 3.2, 72, 2) * strip; C = C * (1 + F32(.05) * th + F32(.05) * crease)[..., None]; C = np.where((Y > 336)[..., None], C * F32(.55), C); return _pack(C, h, F32(.84) + F32(.05) * crease, sx, sy, None, slice(pad, -pad))
        return (*by_rows(size, rows), {"Sheen Weight": .08, "Sheen Roughness": .4})
# ---------------------------------------------------------------- the blouse
class Saluak(Hat):
    """The head cloth of a Minangkabau man of rank: songket folded so that its pleats climb over the forehead like steps, wider at the top than at the bottom, and closed above. V, T = the skull."""
    LONG, HIGH = .60, .150
    def __init__(s, V, T, pattern, front=.036, back=.010, steps=6):
        super().__init__(V, T, front, back, room=.0048); s.pattern = pattern; r, z, a = s.r, s.z, s.a; side = (a + math.pi) % (2 * math.pi) - math.pi; face = ss(-np.abs(side), -1.75, -.75); high = .076 + .014 * face * (.75 + .25 * np.cos(side * 2.2)) + .004 * bell((np.abs(side) - math.pi) / .5); rows, v = [s.ring(r - .0010, z + .0010), s.ring(r + .0010, z - .0004)], [.0, .004]
        for q in np.linspace(0, 1, fine(97, 33)):
            u = q * steps - .55 * (side / 1.2) ** 2 * face; k = u % 1.; fold = .0044 * (1 - k) ** .7 * ss(k, .0, .10) * ss(q, .0, .04) * ss(q, 1., .97) * face; soft = .0007 * np.sin(a * 17 + q * 5) * math.sin(math.pi * q) * (1 - face); rows.append(s.ring(r + .0022 + .0105 * q ** 1.3 + .0035 * face * q + fold + soft, z + high * q)); v.append(.01 + .60 * q)
        wide = r + .0127 + .0035 * face; inn = [s.ring(wide + .0002, z + high + .0014), s.ring(wide - .0018, z + high + .0020), s.ring(wide - .0040, z + high + .0008), s.ring(wide - .0052, z + high - .0060)]; s.loft("saluak", rows + inn[:2], tuple(np.r_[v, .618, .630])); s.loft("saluak", inn[1:], (.630, .645, .69)); s.sheet("saluak_top", inn[-1], bulge=max(.005, float(V[:, 2].max()) + .0085 - float(inn[-1][:, 2].mean())), rows=(1., .97, .90, .80, .66, .50, .32, .14), scale=.26); s.lining("saluak_inside", .024)
    def pictures(s):
        from person import plain
        return dict(saluak=spread_out(s.pattern, s.LONG, s.HIGH, .5, .80, 24), saluak_top=spread_out(s.pattern, .26, .26, .5, .80, 25), saluak_inside=lambda n: plain("saluak_inside", (.05, .012, .014), .9))
class PeakCap(Hat):
    """A stiff cloth cap whose wall rises to a point over the forehead, as the Batak of Lake Toba and of Simalungun wear it: a woven band below, a golden braid along the edge, and a soft crown inside. peak = how much higher the point is, pin = the radius of a golden brooch. V, T = the skull."""
    LONG, HIGH, BAND = .60, .150, .048
    def __init__(s, V, T, pattern, crown, braid="#d2a64c", peak=.050, wide=.62, high=.062, pin=0., front=.040, back=.012):
        super().__init__(V, T, front, back, room=.0048); s.pattern, s.colours = pattern, (crown, braid); r, z, a = s.r, s.z, s.a; side = (a + math.pi) % (2 * math.pi) - math.pi; tall = high + peak * np.exp(-(np.abs(side) / wide) ** 1.7) + .010 * np.cos(2 * side) - .004; n = s.n; m = fine(16, 6); k = fine(34, 14); H = [np.full(n, q * s.BAND) for q in np.linspace(0, 1, m)] + [s.BAND + (tall - s.BAND) * q for q in np.linspace(0, 1, k)[1:]]; v = np.r_[np.linspace(0, 1, m) * s.BAND, s.BAND + (tall.max() - s.BAND) * np.linspace(0, 1, k)[1:]] / s.HIGH
        out = lambda h: r + .0018 + .0075 * (h / .10) + .0013 * np.exp(-((h - s.BAND) / .0016) ** 2) * (h <= s.BAND + .003) - .010 * np.clip((h - .070) / .05, 0, 1) ** 1.6 * np.exp(-(side / .5) ** 2); rows = [s.ring(r - .0010, z + .0010), s.ring(r + .0010, z - .0004)] + [s.ring(out(h), z + h) for h in H]; e = out(H[-1]); s.loft("cap_cloth", rows, tuple(np.r_[.0, .003, .005 + v * .985])); inn = [s.ring(e, z + tall), s.ring(e - .0016, z + tall + .0006), s.ring(e - .0030, z + tall - .0008), s.ring(e - .0038, z + np.maximum(tall - .012, high * .80))]; s.loft("cap_inside", inn, (.0, .1, .2, 1.))
        s.sheet("cap_crown", inn[-1], bulge=max(.006, float(V[:, 2].max()) + .010 - float(inn[-1][:, 2].mean())), rows=(1., .97, .90, .80, .66, .50, .32, .14), scale=.26); s.lining("cap_inside", .024); s.cord("cap_braid", s.ring(e - .0006, z + tall + .0006), .0019, 10 if LEVEL[0] == 0 else 6, closed=True); g = out(np.full(n, s.BAND)); s.cord("cap_braid", s.ring(g + .0006, z + s.BAND), .0011, 8 if LEVEL[0] == 0 else 5, closed=True)
        if pin:
            h = s.BAND + .022; o = s.mid + s.d[0] * (float(out(np.full(n, h))[0]) - .0004) + (0, 0, float(z[0]) + h); up = unit(np.array((0, -.075, 1.))); f = unit(np.array((0, -1., -.075)))
            for prof in ([(1.0, 0), (1.05, .10), (1.0, .20), (.90, .22), (.84, .15), (.66, .16), (.60, .30), (.40, .46), (.18, .54), (0, .56)],): X, G = turned_([(a_ * pin, b_ * pin) for a_, b_ in prof], o, f, fine(56, 24)); s.out.append(("cap_pin", X, G, np.full((len(G), 3, 2), .5)))
            for i in range(12): t = i / 12 * 2 * math.pi; c = o + (np.cross(up, f) * math.cos(t) + up * math.sin(t)) * pin * .75 + f * pin * .19; X, G = turned_([(pin * .085 * math.sin(q), -pin * .085 * math.cos(q)) for q in np.linspace(0, math.pi, fine(9, 6))], c, f, fine(12, 7)); s.out.append(("cap_pin", X, G, np.full((len(G), 3, 2), .5)))
    def pictures(s):
        from person import plain
        from shoes import metal
        c, g = s.colours; dark = lin(c) * .55; return dict(cap_cloth=spread_out(s.pattern, s.LONG, s.HIGH, .5, .86, 26), cap_crown=bolt(c, 300, 300, False, .5, 27, .25, soft=.40), cap_inside=lambda n: plain("cap_inside", tuple(map(float, dark)), .9), cap_braid=lambda n: metal("cap_braid", g, .42), cap_pin=lambda n: metal("cap_pin", g, .24))
def cap_band(base="#8a1420", dark="#15100f", light="#e9e1d0", red="#a31d22", gold="#d9a941", n=600 / 21):
    """The cloth of a cap: below a dark woven band with diamonds between light lines, above it plain cloth."""
    def f(x, y, k):
        q = F32(.7); X, Y = (np.floor(x / q) + F32(.5)) * q, (np.floor(y / q) + F32(.5)) * q; C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); on = np.zeros(x.shape, F32)
        def ink(e, c, metal=0., where=True): a = np.where(where, np.clip(F32(.5) - e / F32(.4), 0, 1), 0).astype(F32); C[:] = mix(C, dye(c), a); on[:] = on + (F32(metal) - on) * a
        ink(y - F32(48.), dark); a, b = np.abs(tile(X, n)), np.abs(Y - F32(24.)); e = a + b * F32(n / 30.); o = np.abs(tile(X + F32(n / 2), n)) + b * F32(n / 30.)
        for at in (4., 44.): ink(np.abs(Y - F32(at)) - F32(1.0), light)
        ink(np.abs(Y - F32(7.6)) - F32(.7), red); ink(np.abs(Y - F32(40.4)) - F32(.7), red); ink(np.abs(e - F32(11.2)) - F32(1.2), light); ink(e - F32(7.4), red); ink(e - F32(3.4), light); ink(e - F32(1.5), dark); ink(o - F32(3.6), light); ink(np.abs(tile(Y - F32(52.), 9.)) - F32(.35), gold, 1., (y > 50) & (np.abs(tile(X, n)) < 1.2)); rib = np.sin(x * F32(2 * math.pi / 1.4)); C = _aged(C * (1 + F32(.07) * rib)[..., None], x, y, 57); return C, C, on * F32(.12), on
    return f
def cap_lattice(base="#54301a", dark="#2c160b", gold="#d2a64c", n=600 / 21):
    """Brown cloth with a net of golden lines, a small flower where they cross, and a golden band below."""
    def f(x, y, k):
        q = F32(.7); X, Y = (np.floor(x / q) + F32(.5)) * q, (np.floor(y / q) + F32(.5)) * q; C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); on = np.zeros(x.shape, F32)
        def ink(e, c, metal=0., where=True): a = np.where(where, np.clip(F32(.5) - e / F32(.4), 0, 1), 0).astype(F32); C[:] = mix(C, dye(c), a); on[:] = on + (F32(metal) - on) * a
        a, b = np.abs(tile(X + Y, n)), np.abs(tile(X - Y, n)); u, v = tile(X, n), tile(Y - F32(26.), n); up = y > 26; ink(np.minimum(a, b) - F32(1.7), dark, 0., up); ink(np.minimum(a, b) - F32(.7), gold, 1., up); r = np.hypot(tile(X + F32(n / 2), n), v); t = np.arctan2(v, tile(X + F32(n / 2), n)); ink(r - F32(4.4) * (F32(.6) + F32(.4) * np.abs(np.cos(2 * t))), gold, 1., up); ink(r - F32(1.0), dark, 0., up); ink(np.abs(Y - F32(13.)) - F32(13.), gold, 1.); ink(np.abs(np.abs(Y - F32(13.)) - F32(9.8)) - F32(.6), dark, 0.); e = np.abs(tile(X, n / 2)) + np.abs(Y - F32(13.)); ink(np.abs(e - F32(5.4)) - F32(.8), dark, 0.); ink(e - F32(1.8), dark, 0.); lay = np.sin((X + Y) * F32(2 * math.pi / 2.1)); C = _aged(C, x, y, 58); return C, C, on * (F32(.12) + F32(.03) * lay), on
    return f
class Udeng(Hat):
    """The head cloth of Balinese men: a square cloth folded to a band around the head, higher on the right side, tied to a small knot in front whose two tips stand up. V, T = the skull."""
    def __init__(s, V, T, colour="#ece8de", gold=None, front=.043, back=.014):
        super().__init__(V, T, front, back, room=.0048); s.colours = colour, gold; r, z, a = s.r, s.z, s.a; w = lambda at, wide: np.exp(-(((a - at + math.pi) % (2 * math.pi) - math.pi) / wide) ** 2); high = .044 + .034 * w(-.85, .62) + .016 * w(.95, .60) + .006 * w(math.pi, .8) - .012 * w(0., .22); lean = .004 + .010 * w(-.85, .7) + .005 * w(.95, .7); t = np.linspace(0, 1, 27); rows = []
        for q in t:  # three layers of the folded cloth: each begins with a small step over the one below it and climbs towards the knot
            climb = .20 * (1 - np.abs((a + math.pi) % (2 * math.pi) - math.pi) / math.pi) ** 2; u = (q + climb) * 2.6; step = .0024 * (1 - (u % 1)) * ss(q, .02, .10) * ss(q, 1., .90); ply = .0009 * np.sin(a * 23 + q * 9) * np.sin(math.pi * q); rows.append(s.ring(r + .0016 + .0016 * math.sin(math.pi * min(q * 2.2, 1.) / 1.) + lean * q ** 1.5 + step + ply, z + high * q))
        top = rows[-1]; inn = [s.ring(r + .0012 + lean, z + high + .0012), s.ring(r - .0008 + lean, z + high + .0004), s.ring(r - .0016 + lean * .8, z + high * .90), s.ring(r - .0010, z + np.minimum(high * .62, .036))]; rows = [s.ring(r - .0010, z + .0010), s.ring(r + .0008, z - .0003)] + rows; v = np.r_[.0, .01, .02 + .90 * t]; s.loft("udeng", rows + inn[:2], tuple(np.r_[v, .94, .95])); s.loft("udeng", inn[1:] + [s.ring(r - .0160, z + np.minimum(high * .55, .031))], (.95, .96, .97, .985, 1.)); s.lining("udeng_inside", .020)
        # the knot, and the two tips that come out of it
        o = s.mid + s.d[0] * (r[0] + .0075) + (0, 0, z[0] + .021); n = unit(np.array((0, -1, .10))); up = unit(np.array((0, .10, 1.))); side = np.cross(up, n); q = np.linspace(-1, 1, fine(40, 16)); P = o + side * (q * .0150)[:, None] + up * (.0035 * np.sin(q * 2.2))[:, None] + n * (.0020 * (1 - q * q))[:, None]; X, G = tube(P, .0078 * np.sqrt(np.clip(1.06 - q ** 2, .02, 1)) * (1 + .10 * np.cos(q * 9)), fine(28, 12), .62, n); s.out.append(("udeng_knot", X, G, s._flat(X, o, side, up)[G]))
        P = o + up * (q * .0120)[:, None] + n * (.0036 + .0040 * (1 - q * q))[:, None] + side * (.0022 * q)[:, None]; X, G = tube(P, .0070 * np.sqrt(np.clip(1.10 - q ** 2, .02, 1)) * (1 + .22 * q ** 2), fine(24, 10), .55, n); s.out.append(("udeng_knot", X, G, s._flat(X, o, side, up)[G]))
        for k, long, tilt in ((1, .046, 24.), (-1, .056, 15.)):
            m, h = fine(44, 16), fine(15, 7); q = np.linspace(0, 1, m); c = np.linspace(-1, 1, h); b = math.radians(tilt) * k; way = up * math.cos(b) + side * math.sin(b); across = side * math.cos(b) - up * math.sin(b); wide = .0030 + .0120 * np.sin(math.pi * np.clip(q * .92 + .06, 0, 1)) ** .8 * (1 - q ** 4); H = o + n * .0025 + (way * (long * q)[:, None])[:, None] + across * (wide[:, None] * c)[..., None] + n * (.0050 * np.sin(q * 2.6)[:, None] + .0075 * (np.abs(c) - .5) * wide[:, None] / .015 - .0060 * q[:, None] ** 2)[..., None]
            N = unit(np.cross(np.gradient(H, axis=1), np.gradient(H, axis=0))); N = N if (N @ n).mean() > 0 else -N; A, B = H.reshape(-1, 3), (H - N * .0011).reshape(-1, 3); G = grid(m, h, closed=False); g = np.cross(A[G[:, 1]] - A[G[:, 0]], A[G[:, 2]] - A[G[:, 0]]); G = G if (g * N.reshape(-1, 3)[G[:, 0]]).sum() > 0 else G[:, ::-1]; e = np.r_[np.arange(m) * h, (m - 1) * h + np.arange(1, h), (np.arange(m)[::-1] * h + h - 1)[1:], np.arange(h - 1)[::-1][:-1]]; j = np.roll(e, -1); K = len(A); rim = np.vstack([np.stack([e, j, j + K], 1), np.stack([e, j + K, e + K], 1)]); X = np.vstack([A, B]); G = np.vstack([G, G[:, ::-1] + K, rim, rim[:, ::-1]]); s.out.append(("udeng_knot", X, G, s._flat(X, o, side, up)[G]))
    def under(s, P): z = P[:, 2] - s.rim(P[:, 1]); return (z > .003) & (z < .034)  # it is open above, where the hair looks out
    def _flat(s, X, o, side, up): return np.column_stack([(X - o) @ side / .12 + .5, (X - o) @ up / .12 + .3]).clip(.002, .998)
    def pictures(s):
        from person import plain
        c, gold = s.colours
        def leaves(wide):
            if not gold: return None
            f = sprigs(c, gold, c, 34.); return lambda x, y: f(x * F32(1.), y, 0)[0]
        return dict(udeng=bolt(c, 620, 90, False, .42, 21, .10, paint=leaves(620), soft=.12), udeng_knot=bolt(c, 120, 120, False, .42, 23, .10, soft=.25), udeng_inside=lambda n: plain("udeng_inside", lin(c) * .8, .9))
def kebaya(p, inner, colour, long=.60, ease=.055, sleeve=1.04, neck=.016, vee=.85, open_=.040, pattern=None, rows=(.46, .39, .32), pin="#b98a3c", band=.012):
    """A kebaya: a blouse to the hips that is closed with small pins. band = half the width of the strip down the front, 5 cm for the kutubaru with its panel. The pattern gets the piece: 0 front, 1 back, 2 and 3 the sleeves."""
    from tailor import even_edge, ironed, off_skin
    from wardrobe import drape_shirt, shirt
    f = p.f; P, S = shirt(f, ease=ease, long=long, sleeve=sleeve, drop=.008, stand=0, neck=neck, vee=vee, open_=open_, fit=.80); h = drape_shirt(f, P, S, inner=[inner, (*p.throat(), "neck")]); ironed(h, f); even_edge(h, [(q, e) for q in ("front", "back") for e in ("neck_a", "neck_b")], hold=(1,)); off_skin(h, f, p.throat(), f.top - .16); c = p.wear(h, "kebaya", arms=("sleeve",), turned=[("front", "hem"), ("back", "hem"), ("sleeve_l", "hem"), ("sleeve_r", "hem"), ("front", "neck_a"), ("front", "neck_b"), ("back", "neck_a"), ("back", "neck_b")], strips=[("front", -band, band, .0010)], buttons=[("front", 0., y) for y in rows], hem=.014); c["paint"] = dict(pattern=pattern or even_colour(colour), thread=.36, slub=.35, crumple=.14, rough=.86, seed=9); c["button"], c["button_lift"] = pin, .0020; return c
def sprigs(base, light, dark=None, n=52.):
    """Small twigs with leaves and a flower, every other column half a step higher."""
    def f(x, y, piece):
        x, y = _hand(x, y, .25, 37); col = np.floor(x / F32(n)); a = x / F32(n) - col - F32(.5); b = tile(y / F32(n * 1.24) + F32(.5) * (col % 2), 1.) * F32(1.24); way = np.where(col % 2 > 0, F32(-1), F32(1)); a = a * way; C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); stem = F32(.075) * np.sin(b * F32(5.2)); _wax(C, np.maximum(np.abs(a - stem) * F32(.93) - F32(.010), np.abs(b) - F32(.40)) * F32(n), light)
        for k in range(6):
            t = -.32 + .115 * k; sg = 1 if k % 2 else -1; o = .075 * math.sin(t * 5.2); u, v = a - F32(o + sg * .085), b - F32(t + .045); w = math.radians(38) * sg; p, q = u * F32(math.sin(w)) + v * F32(math.cos(w)), u * F32(math.cos(w)) - v * F32(math.sin(w)); e = np.hypot(p / F32(.088), q / (F32(.036) * (1 - F32(.45) * np.clip(p / F32(.088), -1, 1)))); _wax(C, (e - 1) * F32(n * .036), light); _wax(C, np.maximum(np.abs(q) - F32(.0035), np.abs(p) - F32(.06)) * F32(n), base)
        u, v = a - F32(.075 * math.sin(.40 * 5.2)), b - F32(.44); r = np.hypot(u, v); t = np.arctan2(v, u); _wax(C, (r - F32(.085) * (F32(.72) + F32(.28) * np.abs(np.cos(t * F32(2.5))))) * F32(n), light); _wax(C, (np.abs(r - F32(.040)) - F32(.005)) * F32(n), base); _wax(C, (r - F32(.018)) * F32(n), dark or base); C = _aged(C, x, y); lift = F32(.05) * np.clip(np.abs(C - dye(base)).sum(-1) * 3, 0, 1); return C, C, lift
    return f
def embroidered(base, gold="#d0a24a", n=74., hem=56.):
    """Black cloth stitched with gold thread: twigs with a flower all over it, and a border along the hem and the sleeves."""
    twig, border = sprigs(base, gold, gold, n), songket(base, gold, None, 30., hem)
    def f(x, y, piece):
        A, _, _ = twig(x, y, piece); on = ss(np.abs(A - dye(base)).sum(-1), .05, .22).astype(F32); B, _, _, m = border(x, y, piece); low = y < F32(hem); C = np.where(low[..., None], B, A); on = np.where(low, m, on); lay = np.sin((x * F32(.8) + y * F32(.6)) * F32(2 * math.pi / .7)); C = C * (1 + F32(.12) * lay * on)[..., None]; return C, C, on * (F32(.16) + F32(.05) * lay), on
    return f
def ulos(wide, long, base="#6a141c", dark="#17110f", light="#e8dfcb", red="#a01f26", gold=None, end=.215):
    """The cloth of the Batak, spread out: in the middle fine stripes with small knotted dashes (ikat), a dark strip with thin lines along both sides, and at the ends light fields with rows of diamonds and triangles. wide, long, end = its size and the length of a field, in metres."""
    W, L, F = wide * 1000, long * 1000, end * 1000
    def f(x, y, k):
        q = F32(.9); X, Y = (np.floor(x / q) + F32(.5)) * q, (np.floor(y / q) + F32(.5)) * q; C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); off = np.abs(X - F32(W / 2)); d = np.minimum(Y, F32(L) - Y); up = np.where(Y < L / 2, F32(1), F32(-1))
        def ink(e, c, where=True): a = np.where(where, np.clip(F32(.5) - e / F32(.4), 0, 1), 0).astype(F32); C[:] = mix(C, dye(c), a)
        body = (d > F) & (off < W * .315); a = tile(X, 21.); row = np.floor(X / F32(21.) + F32(.5)); saw = tile(Y * up + np.abs(a) * F32(2.2) + row * F32(5.), 17.); ink(np.maximum(np.abs(a) - F32(3.0), np.abs(saw) - F32(4.2) - F32(1.1) * noise3((X * F32(.5), Y, 0 * X), 5., 71, 2)), light, body); ink(np.abs(np.abs(a) - F32(7.2)) - F32(.7), dark, body); ink(np.abs(np.abs(a) - 10.5) - F32(.9), red, body)
        # the strips along the sides
        rim = off > W * .315; ink(F32(W * .315) - off, dark); z = off - F32(W * .315); w = F32(W * .185)
        for at, h, c in ((.05, .8, light), (.12, 1.8, red), (.19, .8, light), (.50, 3.2, red), (.44, .7, light), (.56, .7, light), (.80, 1.8, base), (.93, 1.0, light)): ink(np.abs(z - w * F32(at)) - F32(h), c, rim)
        ink(np.abs(tile(Y, 12.)) + np.abs(z - w * F32(.32)) - F32(3.2), light, rim); ink(np.abs(tile(Y, 12.)) + np.abs(z - w * F32(.68)) - F32(3.2), light, rim)
        # the fields at the ends, from the edge inwards: (from, to, ground, pattern, its colour, its length)
        for lo, hi, ground, kind, ink_, n in ((0., .05, dark, 0, light, 0), (.05, .17, light, 1, dark, 24.), (.17, .21, red, 0, light, 0), (.21, .40, light, 2, dark, 40.), (.40, .44, dark, 0, light, 0), (.44, .66, base, 3, gold or light, 46.), (.66, .70, dark, 0, light, 0), (.70, .89, light, 2, red, 40.), (.89, 1., dark, 1, light, 24.)):
            on = (d >= F * lo) & (d < F * hi); mid, h = F32(F * (lo + hi) / 2), F32(F * (hi - lo) / 2); v = d - mid; ink(np.full_like(x, -9.), ground, on)
            if kind == 1: u = np.abs(tile(X, n)); ink((u / F32(n / 2) - (F32(1) - (v + h) / (2 * h))) * F32(n * .3), ink_, on)
            if kind == 2: e = np.abs(tile(X, n)) * h / F32(n / 2) + np.abs(v); ink(np.abs(e - h * F32(.78)) - h * F32(.10), ink_, on); ink(e - h * F32(.40), base if ink_ == dark else dark, on); ink(e - h * F32(.16), light, on); o = np.abs(tile(X + F32(n / 2), n)) * h / F32(n / 2) + np.abs(v); ink(o - h * F32(.24), ink_, on)
            if kind == 3: e = np.abs(tile(X, n)); g = np.minimum(np.abs(e - np.abs(v) * F32(.9)), np.abs(e - F32(n / 2) + np.abs(v) * F32(.9))); ink(g - F32(1.1), ink_, on); ink(e + np.abs(np.abs(v) - h * F32(.62)) - F32(3.4), ink_, on); ink(np.abs(tile(X + F32(n / 2), n)) + np.abs(v) - F32(4.6), light, on)
            ink(np.minimum(np.abs(d - F32(F * lo)), np.abs(d - F32(F * hi))) - F32(.8), dark if ground == light else light, (d < F + 1))
        rib = np.sin(y * F32(2 * math.pi / 1.8)); C = _aged(C * (1 + F32(.10) * rib)[..., None], x, y, 53); return C, C, F32(.03) * rib
    return f
def edged(pattern, gold, panel=None, half=50., low=13., over=()):
    """A pattern with a woven golden border along the hem and the sleeves, and down both sides of a plain panel in front."""
    def f(x, y, piece):
        A, B, h = pattern(x, y, piece); C = A.copy(); mid = np.broadcast_to(np.asarray(piece) == 0, x.shape) if panel else np.zeros(x.shape, bool); d = np.where(mid, np.minimum(y, np.abs(np.abs(x) - F32(half)) * F32(low / 5.)), y)
        if panel: _wax(C, np.where(mid, np.abs(x) - F32(half), F32(9)), panel); _wax(C, np.where(mid, np.maximum(np.abs(tile(x, 14.)) - F32(.35), np.abs(x) - F32(half)), F32(9)), over[0] if over else panel)
        _wax(C, d - F32(low), gold); wave = np.abs(tile(x, 7.)); _wax(C, np.where((d < low) & (y < low), np.hypot(wave - F32(1.7), y - F32(low * .5)) - F32(1.5), F32(9)), panel or "#3a2a18"); return C, C, h
    return f
def necklace(p, worn, long=.115, link=.0021, wire=.00042, pendant=.0105, name="necklace"):
    """A fine chain of golden links around the neck with a small round pendant that lies on the skin or on the cloth. long = how far below the root of the neck it hangs."""
    from body import Room
    from kit import Cloth
    from shoes import _hoop
    s = Cloth(*worn); V, T = p.throat(); b = p.b; J = b.j; neck = J[p.at["neck_01"]]; q = b.Q[(b.S[b.Q][..., 2].min(1) > neck[2] - .22) & (np.abs(b.S[b.Q][..., 0]).max(1) < .16)]
    skin = BVHTree.FromPolygons(V.tolist(), T[:, :3].tolist()); far = [skin.find_nearest(Vector(c)) for c in b.S[q].mean(1)]; q = q[[(c - np.array(x)) @ np.array(m) > -.0004 or d > .040 for c, (x, m, _, d) in zip(b.S[q].mean(1), far)]]  # the neck of the body ends where that of the head begins
    A = np.vstack([b.S, V, s.V]); n0, n1 = len(b.S), len(b.S) + len(V); F = np.vstack([q[:, :3], q[:, [0, 2, 3]], T[:, :3] + n0, s.T[:, :3] + n1]); tree = BVHTree.FromPolygons(A.tolist(), F.tolist()); R = Room(A, np.column_stack([F, F[:, 2]]), .005, .03, box=(neck - (.20, .20, long + .09), neck + (.20, .13, .13))); axis = np.array((0, neck[1], 0))
    side = unit(((J[p.at["upperarm_l"]] - J[p.at["upperarm_r"]]) * (1, 1, 0))[None])[0]; down = J[p.at["spine_03"]] - neck
    def way(P): return unit(unit((P - axis) * (1, 1, 0)) + np.array((0, 0, 1.)) * (.12 + .45 * (1 - ss(-(P[:, 1] - neck[1]), .02, .07)))[:, None])
    def spread(P, n):
        """The same loop with n places at equal distances, beginning at its lowest one."""
        P = np.roll(P, -int(P[:, 2].argmin()), 0); W = np.vstack([P, P[:1]]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; at = np.linspace(0, far[-1], n + 1)[:-1]; return np.stack([np.interp(at, far, W[:, i]) for i in range(3)], 1), far[-1] / n
    def off(P): e, g = R(P); return P + g * np.clip(wire * 3 - e, 0, .004)[:, None]
    def close(P):
        """The same against the cloth itself, not only its field: for the last tenths of a millimetre."""
        P = P.copy()
        for i, c in enumerate(P): x, m, _, d = tree.find_nearest(Vector(c)); m = np.array(m); e = float((c - np.array(x)) @ m); P[i] += m * max(0., wire * 3 - e) * (d < .008)
        return P
    t = np.linspace(0, 2 * math.pi, 56, endpoint=False); r = .074 + .012 * np.cos(t) ** 2; front = .5 + .5 * np.cos(t); P = np.column_stack([np.sin(t) * r + neck[0], neck[1] - .012 - np.cos(t) * (r + .004) - .05 * front ** 3, neck[2] + .060 - (long + .060) * front ** 2.6])
    # it is pulled tight and sinks: first with few places, since a pull only travels from one place to the next, then finer
    for n, rounds in ((56, 1400), (150, 900), (fine(420, 160), 300)):
        P, step = spread(P, n); away = np.minimum(np.arange(n), n - np.arange(n)) / (.16 * n)
        for k in range(rounds):
            P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0)); P[:, 2] -= .25 * step * step / .11; P = off(P)
            if k % 10 == 9: P, step = spread(P, n); P[:, 2] += np.clip(neck[2] - long - P[0, 2], -.002, .002) * np.exp(-away ** 2); mid = neck + down * (P[0, 2] - neck[2]) / down[2]; P -= side * np.clip((P[0] - mid) @ side, -.002, .002) * np.exp(-away ** 2)[:, None]
    for _ in range(12): P = close(P); P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
    P = close(P); far = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; m = int(far[-1] / (link * 1.52)); m -= m % 2; W = np.vstack([P, P[:1]]); C = np.stack([np.interp(np.arange(m) / m * far[-1], far, W[:, i]) for i in range(3)], 1); D = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)); N = way(C); N = unit(N - D * (N * D).sum(1, keepdims=True)); S = np.cross(D, N); a = np.linspace(0, 2 * math.pi, fine(14, 6), endpoint=False); VV, TT, w, k = [], [], [], 0; share = s_of(p, C, s, V)
    for i in range(m): e = unit((N[i] + S[i] * (1 if i % 2 else -1))[None])[0]; ring = C[i] + D[i] * (np.cos(a) * link)[:, None] + e * (np.sin(a) * link * .62)[:, None]; v, t_ = _hoop(ring, np.cross(D[i], e), wire); VV.append(v); TT.append(t_ + k); w.append(np.repeat(share[i: i + 1], len(v), 0)); k += len(v)
    out = [rest(p, name, np.vstack(VV), np.vstack(TT), np.full((sum(map(len, TT)), 3, 2), .5), np.vstack(w))]; c = P[0] - (0, 0, pendant + link); n_ = np.mean([(lambda m, w: m * np.sign(m @ w))(np.array(tree.ray_cast(Vector(o + w * .07), Vector(-w), .11)[1] or w), w) for o, w in zip(np.array([c, c - (0, 0, pendant)]), way(np.array([c, c - (0, 0, pendant)])))], 0); n_ = unit((n_ * (0, 1, .4))[None])[0]; ex = np.cross(n_, (0, 0, 1.)); ex /= np.linalg.norm(ex); ey = np.cross(ex, n_); need = 0.
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 10: o = c + (ex * i + ey * j) / 3 * pendant; h = tree.ray_cast(Vector(o + n_ * .045), Vector(-n_), .075)[0]; need = max(need, .0005 - float((o - np.array(h)) @ n_)) if h is not None else need
    c = c + n_ * need; z = pendant; v, t_ = turned_([(0, 0), (z, 0), (z * 1.03, z * .06), (z, z * .13), (z * .86, z * .15), (z * .80, z * .09), (z * .52, z * .11), (z * .44, z * .20), (z * .26, z * .28), (0, z * .30)], c, n_, fine(56, 20)); out.append(rest(p, name, v, t_, np.full((len(t_), 3, 2), .5), np.repeat(share[:1], len(v), 0)))
    for k in range(8): a_ = k * math.pi / 4; e1 = np.cross(n_, (0, 0, 1.)); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, n_); v, t_ = turned_([(0, 0), (z * .115, z * .02), (z * .13, z * .10), (z * .08, z * .17), (0, z * .19)], c + (e1 * math.cos(a_) + e2 * math.sin(a_)) * z * .66 + n_ * z * .08, n_, fine(12, 6)); out.append(rest(p, name, v, t_, np.full((len(t_), 3, 2), .5), np.repeat(share[:1], len(v), 0)))
    return out
def s_of(p, P, s, V):
    """The shares of the bones for places on the neck and the chest: those of the skin next to them."""
    from folk import shares
    b = p.b; W = shares(b.bone, b.share, len(p.at)); keep = p.f.arm < .3; S = b.S[keep]; W = W[keep]; return np.stack([(lambda i, d: (W[i] / (d[i] + 1e-3)[:, None]).sum(0) / (1 / (d[i] + 1e-3)).sum())(np.argsort(d)[:6], d) for d in (np.linalg.norm(S - q, axis=1) for q in P)])
def hair_pin(p, at=(0, .022, .002), turn=28., long=.150, name="hair_pin"):
    """A golden pin through the bun (at = where: sideways, from the back of the head outwards, up), with a turned head and a small flower at its end."""
    a = math.radians(turn); d = unit(np.array([(math.cos(a), .10, math.sin(a))]))[0]; W, T = p.skin_of_head; h = BVHTree.FromPolygons(W.tolist(), T[:, :3].tolist()).ray_cast(Vector((0, .4, at[2] - .004)), Vector((0, -1, 0)))[0]; c = np.array((at[0], h[1] + at[1], at[2] - .004)); out = []; q = c + d * np.linspace(-.42, .50, fine(30, 10))[:, None] * long; v, t = tube(q, np.linspace(.0009, .0019, len(q)), fine(12, 6)); out.append((v, t)); e = q[-1]; z = .0085; out.append(turned_([(0, -z * .9), (z * .3, -z * .8), (z * .34, -z * .3), (z * .75, -z * .1), (z, z * .35), (z * .92, z * .8), (z * .55, z * 1.15), (z * .22, z * 1.25), (z * .26, z * 1.6), (0, z * 1.85)], e, d, fine(40, 14)))
    x = unit(np.cross(d, UP)[None])[0]; y = np.cross(d, x)
    for k in range(7): b = k * 2 * math.pi / 7; o = x * math.cos(b) + y * math.sin(b); out.append(turned_([(0, -z * .3), (z * .30, -z * .1), (z * .36, z * .18), (z * .2, z * .40), (0, z * .46)], e + o * z * 1.0 + d * z * .3, unit((o + d * .3)[None])[0], fine(14, 7)))
    return [(name, v + p.eyes, t, np.full((len(t), 3, 2), .5), p.at["head"]) for v, t in out]
# ---------------------------------------------------------------- a cloth over the shoulder
def shoulder_cloth(p, worn, parts=(), side=1, front=.62, back=.70, wide=(.070, .044, .074), at=(.110, .104, .102), pleats=5, deep=.0062, cloth=.52, name="shoulder_cloth", fringe=0.):
    """A long narrow cloth that lies in pleats over one shoulder and hangs down in front and behind: a selendang, an ulos. front, back = share of the height where it ends; at, wide = middle and half width in front, on the shoulder, and behind; cloth = width when it is spread out. side = 1 for the left shoulder, fringe = length of the twisted threads at both ends. Gives the parts and how long it is."""
    from body import Room
    from kit import Cloth, heaped
    from trims import flowing
    s = heaped(Cloth(*worn), p, parts); V = s.V; tall = float(p.b.eyes[:, 2].mean()) + .11 if np.ndim(p.b.eyes) > 1 else 1.6; zf, zb = front * tall, back * tall; J = p.b.j; sh = J[p.at["upperarm_l" if side > 0 else "upperarm_r"]]; n = fine(150, 52); m = pleats * fine(16, 8) + 1; c = np.linspace(-1, 1, m); body = s.T[(V[s.T][..., 0].mean(1) * side < abs(sh[0]) + .055)]; Vn, Tn = p.throat(); body = np.vstack([body, Tn[:, :3] + len(V)]); R = Room(np.vstack([V, Vn]), np.column_stack([body, body[:, 2]]), .006, .04, box=((min(side * .0, side * .26), V[:, 1].min() - .06, min(zf, zb) - .05), (max(side * .0, side * .26), V[:, 1].max() + .06, float(V[:, 2].max()) + .05))); lines = []
    for q in c[:: fine(8, 8)]:
        xf, xs, xb = (side * (a + q * w) for a, w in zip(at, wide)); hit = lambda x, z, d: s.tree.ray_cast(Vector((x, d * .6, z)), Vector((0, -d, 0)))[0]; top = s.tree.ray_cast(Vector((xs, sh[1], 2.5)), Vector((0, 0, -1)))[0]; zt = float(top[2]) if top else float(sh[2]) + .05
        a = hit(xf, zf + .10, -1); b = hit(xb, zb + .10, 1); ya = (a[1] if a else sh[1] - .10) - .010; yb = (b[1] if b else sh[1] + .10) + .010; P = np.array([(xf, ya, zf), (xf, ya - .01, (zf + zt) / 2), ((xf + xs) / 2, ya + .01, zt - .06), (xs, sh[1], zt + .012), ((xb + xs) / 2, yb - .01, zt - .06), (xb, yb + .01, (zb + zt) / 2), (xb, yb, zb)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, i]) for i in range(3)], 1)
        for _ in range(420): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:]); e, g = R(P); P += g * np.maximum(.0040 - e, 0)[:, None] * (1, 1, 1)
        lines.append(flowing(P, 4, n))
    return _laid(p, s, np.stack(lines, 1), c, pleats, deep, name, room=R, fringe=fringe), cloth, _long(np.stack(lines, 1))
def _long(L): return float(np.linalg.norm(np.diff(L.mean(1), axis=0), axis=1).sum())
def _laid(p, s, L, c, pleats, deep, name, thick=.0008, room=None, fringe=0.):
    """The mesh of a loose cloth in pleats: L = its lines from end to end, c = the places across it (-1..1), deep = height of the pleats."""
    u = np.linspace(-1, 1, L.shape[1]); n, m = len(L), len(c); V = s.V; G = np.stack([np.stack([np.interp(c, u, L[i, :, k]) for k in range(3)], 1) for i in range(n)])
    for _ in range(3): G[1:-1, 1:-1] = .5 * G[1:-1, 1:-1] + .125 * (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:])
    N = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); mid = V[np.abs(V[:, 2] - .5 * (G[..., 2].min() + G[..., 2].max())) < .1].mean(0); N = N if (N * (G - mid)).sum() > 0 else -N; E = unit(np.gradient(G, axis=1)); t = np.linspace(0, 1, n)[:, None]; fold = c[None] * math.pi * pleats + .5 * np.sin(t * 5.1 + 1.) + .35 * np.sin(t * 11.3); swell = deep * (1 + .35 * np.sin(t * 7 + 2.)) * (1 - .35 * bell((t - .5) / .10)); edge = np.clip((1 - np.abs(c)) / .06, 0, 1)[None] ** .5; H = G + N * (swell * (1 + np.cos(fold)) * (.35 + .65 * edge))[..., None] + E * (swell * .85 * np.sin(2 * fold) * edge)[..., None]; H[..., 2] += (.0028 * np.sin(c * 2.6 + 1))[None] * (ss(t, .05, 0) + ss(t, .95, 1.))
    if room: e, g = room(H.reshape(-1, 3)); need = thick + .0010 - e; H = H + (g * (need * (need > 0) * (need < .0035))[:, None]).reshape(H.shape)  # only small steps: deeper than that the nearest cloth may be the other side of a fold
    return [thin(p, s, H, N, c, name, thick)] + ([_fringe(p, s, H, N, end, fringe, name + "_fringe") for end in (0, -1)] if fringe else [])
def _fringe(p, s, H, N, end, long, name, every=.0046):
    """Twisted threads that hang from an end of a cloth: every one a cord with a knot, a little askew."""
    E, M = H[end], N[end]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; n = max(6, int(far[-1] / (every if LEVEL[0] == 0 else every * 1.8))); at = (np.arange(n) + .5) / n * far[-1]; P = np.stack([np.interp(at, far, E[:, i]) for i in range(3)], 1); D = unit(np.stack([np.interp(at, far, M[:, i]) for i in range(3)], 1)); W = s.near(P)[2]; g = np.random.default_rng(12 + end); q = np.linspace(0, 1, fine(12, 6)); V, T, w, k = [], [], [], 0; m = fine(6, 4)
    for i in range(n):
        side = np.cross(D[i], UP); lean, sway = g.normal(0, .045), g.uniform(0, 6.28); L = long * g.uniform(.90, 1.06); C = P[i] + UP * .0012 + np.outer(-q * L, UP) + np.outer(lean * L * q ** 1.5 + .0010 * np.sin(q * 7 + sway), side) + np.outer(.0007 * np.sin(q * 9 + sway) - .0006, D[i]); r = .00095 * (1 + .55 * bell((q - .10) / .06) + .16 * np.sin(q * 40 + sway)) * (1 - .45 * ss(q, .82, 1.)); v, t = tube(C, r, m); V.append(v); T.append(t + k); w.append(np.repeat(W[i: i + 1], len(v), 0)); k += len(v)
    T = np.concatenate(T); return rest(p, name, np.concatenate(V), T, np.full((len(T), 3, 2), .5), np.concatenate(w))
def thin(p, s, H, N, c, name, thick=.0008, box=(0., 1., 0., 1.)):
    """A thin cloth from its places H (rows along it, columns across it): front, back, and edges. N = which way is out, c = the places across it (-1..1), box = the part of its picture that it shows."""
    n, m = H.shape[:2]
    X, _, W = s.near(H.reshape(-1, 3)); W = W.reshape(n, m, -1)
    for _ in range(6): W[1:-1, 1:-1] = .5 * W[1:-1, 1:-1] + .125 * (W[:-2, 1:-1] + W[2:, 1:-1] + W[1:-1, :-2] + W[1:-1, 2:])
    W = W.reshape(n * m, -1); M = unit(np.cross(np.gradient(H, axis=1), np.gradient(H, axis=0))); M = M if (M * N).sum() > 0 else -M; A, B = H.reshape(-1, 3), (H - M * thick).reshape(-1, 3); T = grid(n, m, closed=False); q = A[T]; T = T if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * M.reshape(-1, 3)[T[:, 0]]).sum() > 0 else T[:, ::-1]; k = n * m; rim = np.concatenate([np.stack([a, b, b + k, a + k], 1) for a, b in ((np.arange(m - 1), np.arange(1, m)), ((n - 1) * m + np.arange(m - 1), (n - 1) * m + np.arange(1, m)), (np.arange(n - 1) * m, np.arange(1, n) * m), (np.arange(n - 1) * m + m - 1, np.arange(1, n) * m + m - 1))]); VV = np.vstack([A, B]); r1, r2 = rim[:, [0, 1, 2]], rim[:, [0, 2, 3]]; T = np.vstack([T, T[:, ::-1] + k, r1, r2, r1[:, ::-1], r2[:, ::-1]]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H.mean(1), axis=0), axis=1))]; U = np.column_stack([np.tile((c + 1) / 2 * .996 + .002, n), np.repeat(far / far[-1] * .996 + .002, m)]); U = np.vstack([U, U]); U = np.array(box)[[0, 2]] + U * (np.array(box)[[1, 3]] - np.array(box)[[0, 2]]); return rest(p, name, VV, T, U[T], np.vstack([W, W]))
def neck_towel(p, worn, parts=(), left=.36, right=.31, wide=.052, pleats=2, deep=.0055, cloth=.30, name="towel"):
    """A towel around the neck: folded lengthwise, both ends hang down in front. left, right = how far below the root of the neck they end, wide = half the width in front."""
    from body import Room
    from kit import Cloth, Outside, heaped
    from trims import flowing
    s = heaped(Cloth(*worn), p, parts); outside = Outside(s, worn, p.b.j[p.at["neck_01"]]); V = s.V; neck = p.b.j[p.at["neck_01"]]; z1 = float(neck[2]); q = p.b.Q; q = q[(p.b.S[q][..., 2].min(1) > z1 - .10) & (np.abs(p.b.S[q][..., 0]).max(1) < .12)]; A = np.vstack([V, p.b.S]); R = Room(A, np.vstack([np.column_stack([s.T, s.T[:, 2]]), q + len(V)]), .006, .04, box=((-.24, V[:, 1].min() - .06, z1 - max(left, right) - .06), (.24, V[:, 1].max() + .06, z1 + .12))); n = fine(170, 60); m = pleats * fine(20, 10) + 1; c = np.linspace(-1, 1, m); lines = []; hit = lambda x, z, d: s.tree.ray_cast(Vector((x, neck[1] + d * .6, z)), Vector((0, -d, 0)))[0]
    for t in np.linspace(-1, 1, 9):
        o = (t + 1) / 2; way = []
        for sg, low in ((1, left), (-1, right)):
            zl = z1 - low + .012 * t * sg; x0 = .050 + o * wide * 1.75; a = hit(sg * x0, zl, -1); b = hit(sg * x0, z1 - .16, -1); half = [(sg * x0, (a[1] if a else neck[1] - .12) - .008, zl), (sg * (x0 + .004), (b[1] if b else neck[1] - .11) - .010, z1 - .16), (sg * (.062 + .062 * o), neck[1] - .046 + .010 * o, z1 - .006 - .012 * o), (sg * (.066 + .070 * o), neck[1] + .012 + .014 * o, z1 + .036 - .030 * o), (sg * (.046 + .046 * o), neck[1] + .062 + .040 * o, z1 + .050 - .062 * o)]; way += half if sg > 0 else [(0., neck[1] + .076 + .046 * o, z1 + .056 - .078 * o)] + half[::-1]
        P = np.array(way, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, i]) for i in range(3)], 1)
        for k in range(360):
            P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:]); P[1:-1, 2] -= .00005; e, g = R(P); P += g * np.maximum(.0060 - e, 0)[:, None]
            if k % 12 == 11 or k > 354: P = outside(P, .0050)
            if k % 30 == 29: d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, i]) for i in range(3)], 1)
        lines.append(flowing(P, 4, n))
    L = np.stack(lines, 1); return _laid(p, s, L, c, pleats, deep, name, .0022), cloth, _long(L)
def towelling(base="#e9e6dc", stripe="#3f6f9a", wide=.30, long=.95):
    """Terry cloth: loops of thread, a flat border with two stripes at both ends."""
    def f(x, y, k): d = np.minimum(y, F32(long * 1000) - y); flat = ss(np.abs(d - 46), 17., 15.); C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); [_wax(C, np.abs(d - q) - w, stripe) for q, w in ((38., 4.5), (54., 4.5), (46., 1.2))]; loops = noise3((x, y, 0 * x), 1.5, 12, 2) * (1 - flat).astype(F32); return C * (1 + F32(.16) * loops)[..., None], C * (1 + F32(.10) * loops)[..., None], None
    return spread_out(f, wide, long, .9, .95, 13)
# ---------------------------------------------------------------- a hat of bamboo
class Caping(Hat):
    """The hat of the rice fields: a cone plaited from strips of bamboo on ribs and hoops, a ring inside that sits on the head, and a cord under the chin. V, T = the skull, skin = the whole head."""
    def __init__(s, V, T, skin, R=.215, high=.128, lean=6., front=.060, back=.048):
        super().__init__(V, T, front, back, room=.0085); s.R = R; n = s.n; a = s.a; t = math.radians(lean); c = np.array((0, .066, 0.)); turn = lambda P: c + np.stack([P[:, 0], P[:, 1] * math.cos(t) + P[:, 2] * math.sin(t), P[:, 2] * math.cos(t) - P[:, 1] * math.sin(t)], 1); crown = float(V[T][..., 2].max()); base = crown + .010 - high * .80
        def height(r): q = np.asarray(r) / R; return base + high * (1 - np.sqrt(q * q + .0018) + .0424) - .010 * bell((q - 1) / .16)
        def at(r, up=0., phi=None): f = a if phi is None else np.asarray(phi, float); r = np.broadcast_to(r, f.shape); wave = .0016 * np.sin(3 * f + .7) * (r / R) + .0009 * np.sin(8 * f + 2.) * (r / R) ** 2; return turn(np.stack([np.sin(f) * r, -np.cos(f) * r, height(r) + wave + up], 1))
        s.at = at; rows = np.r_[R, R * np.linspace(.992, .03, fine(30, 12))]
        for name, up, flip in (("caping", 0., False), ("caping_inside", -.0022, True)):
            P = [at(r, up) for r in rows]; W = np.vstack([*P, P[-1].mean(0)[None] + (0, 0, .0012)]); G = grid(len(rows), n); m = (len(rows) - 1) * n; G = np.vstack([G, np.stack([m + np.arange(n), m + (np.arange(n) + 1) % n, np.full(n, len(W) - 1)], 1)]); flat = np.vstack([np.stack([np.sin(a) * r, -np.cos(a) * r], 1) for r in rows] + [np.zeros((1, 2))]) / (2.02 * R) + .5; q = W[G]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum(); G = G if (g > 0) != flip else G[:, ::-1]; s.out.append((name, W, G, flat[G]))
        s.cord("caping_rim", at(R - .0004, -.0012), .0034, closed=True); s.cord("caping_rim", at(R - .0085, -.0040), .0019, closed=True)
        for k in range(12): f = k * math.pi / 6 + .13; r = np.linspace(R - .006, .012, fine(16, 7)); s.cord("caping_rib", at(r, -.0040, np.full(len(r), f)), .0017, 6)
        for r in (.060, .115, .168): s.cord("caping_rib", at(r, -.0068), .0015, 6, closed=True)
        z = s.z; band = [(0., 0.), (.0009, .0008), (.0010, .010), (.0010, .020), (.0009, .0292), (0., .030)]; s.loft("caping_band", [s.ring(s.r + d, z + h) for d, h in band], (.02, .04, .2, .4, .56, .58)); s.loft("caping_band", [s.ring(s.r - .0014 - d * .2, z + h) for d, h in band], (.98, .96, .8, .7, .62, .60), flip=True)
        for k in range(8): f = k * math.pi / 4 + .39; i = int(round(f / (2 * math.pi) * n)) % n; b = s.ring(s.r, z + .006)[i]; g = math.hypot(b[0] - c[0], b[1] - c[1]) * 1.10; e = at(np.array([g]), -.0050, np.array([f]))[0]; q = np.linspace(0, 1, 6)[:, None]; s.cord("caping_rib", b + (e - b) * q + (e - b) * 0 + np.array((0, 0, 1.)) * 0 * q, .0015, 6)
        W, G = skin; m = W[G].mean(1); G = G[(m[:, 2] > -.128) & ~((m[:, 2] < -.072) & (m[:, 1] > .052 + .35 * (m[:, 2] + .072)))]; tree = BVHTree.FromPolygons(W.tolist(), G.tolist()); y = lambda v: .050 - .028 * ss(np.array(v), 0, math.pi / 2); o = np.array((0, 0, -.030)); pts = []
        for f in np.linspace(math.radians(-28), math.radians(208), 90):
            d = np.array((math.cos(f), 0, -math.sin(f))); k = o + (0, float(y(abs(math.sin(max(f, 0))) * math.pi / 2)), 0); h = tree.ray_cast(Vector(k + d * .22), Vector(-d), .22)[0]
            if h is not None: pts.append(np.array(h) + d * .0016)
        P = np.array(pts); hull = [0]  # drawn tight: the cord goes straight where the face is hollow
        while hull[-1] < len(P) - 1:
            i = hull[-1]; v = P[i + 1:, [0, 2]] - P[i, [0, 2]]; ang = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); hull.append(i + 1 + int(np.argmax(ang)))
        P = P[hull]; top = [s.ring(s.r - .002, z + .008)[int(round(f / (2 * math.pi) * n)) % n] for f in (math.radians(96), math.radians(264))]; P = np.vstack([top[0][None], P[P[:, 2] < .020], top[1][None]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = flow(np.stack([np.interp(np.linspace(0, d[-1], fine(90, 34)), d, P[:, i]) for i in range(3)], 1), 3)
        for _ in range(3):  # it lies on the skin, never in it
            for i in range(1, len(P) - 1): x, m, _, _ = tree.find_nearest(Vector(P[i])); far = (np.array(P[i]) - np.array(x)) @ np.array(m); P[i] += np.array(m) * max(0., .0016 - far) * (far > -.02)
            P = flow(P, 1)
        s.cord("caping_cord", P, .0015, 6)
    def under(s, P): return P[:, 2] > s.rim(P[:, 1]) + .030
    def pictures(s):
        from person import plain
        m = lambda k, c, q: (lambda n: plain(k, lin(c), q)); return dict(caping=plaited("#c4a067", s.R * 2020), caping_inside=plaited("#a98350", s.R * 2020, seed=9, clean=True), caping_band=plaited("#b98f58", 560., 60., 3.2, seed=4, clean=True), caping_rim=wound("#a87f48"), caping_rib=m("caping_rib", "#b48f5a", .62), caping_cord=m("caping_cord", "#3a3f3c", .85))
def plaited(colour, wide, high=None, strip=4.6, seed=2, clean=False):
    """Strips of bamboo over and under each other, each with its own colour, sun and rain on them. Millimetres."""
    high = high or wide
    def f(size):
        w = size; h = size if high == wide else max(256, size // 8); sx, sy = wide / w, high / h
        def rows(r0, r1):
            pad = 2; r = np.arange(r0 - pad, r1 + pad); Y = np.broadcast_to(((r + .5) * sy).astype(F32)[:, None], (len(r), w)); X = np.broadcast_to(((np.arange(w) + .5) * sx).astype(F32)[None], Y.shape); p, q = (X + Y) * F32(.7071 / strip), (X - Y) * F32(.7071 / strip); i, j = np.floor(p), np.floor(q); u, v = p - i, q - j; over = (i + j) % 2 < 1; e = np.where(over, u, v); o = np.where(over, v, u); num = np.where(over, i, j + 1000); tint = noise3((num * F32(.713), np.where(over, j, i) * F32(.013), 0 * X), 1., seed, 1); fibre = noise3((np.where(over, p, q) * F32(strip / .22), np.where(over, q, p) * F32(strip / 9.), num), 1., seed + 1, 2); edge = np.minimum(e, 1 - e); arch = np.sqrt(np.clip(1 - (2 * o - 1) ** 2, 0, 1)); hgt = F32(.42) * arch + F32(.12) * ss(edge, 0, .10).astype(F32) + F32(.035) * fibre; gap = (1 - ss(edge, .015, .06)).astype(F32); P = (X, Y, 0 * X); C = np.broadcast_to(lin(colour), (*X.shape, 3)) * (1 + F32(.42) * tint + F32(.13) * fibre)[..., None] * (1 - F32(.72) * gap)[..., None] * (F32(.62) + F32(.38) * arch)[..., None]
            if not clean: far = np.hypot(X - F32(wide / 2), Y - F32(high / 2)) / F32(wide / 2); C = mix(C, lin("#6f5a3c"), (F32(.45) * ss(noise3(P, 38., seed + 5, 3) + F32(.35) * far, .22, .62)).astype(F32)); C = mix(C, lin("#d8c49a"), (F32(.30) * ss(noise3(P, 55., seed + 6, 2), .05, .4)).astype(F32))
            return _pack(C, hgt, F32(.58) - F32(.10) * arch + F32(.10) * gap, sx, sy, None, slice(pad, -pad))
        return (*by_rows(h, rows), {})
    return f
def wound(colour):
    """A split rattan wound around the rim, turn beside turn."""
    def f(size):
        w, h = max(64, size // 32), max(1024, size); y, x = np.meshgrid((np.arange(h) + .5) / h * 600, (np.arange(w) + .5) / w, indexing="ij"); x, y = x.astype(F32), y.astype(F32); q = (y / F32(3.4) + x) % 1; k = np.floor(y / F32(3.4) + x); arch = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); tint = noise3((k * F32(.61), 0 * x, 0 * x), 1., 3, 1); fibre = noise3((q * F32(14), x * F32(3) + k, 0 * x), 1., 4, 2); C = np.broadcast_to(lin(colour), (h, w, 3)) * ((1 + F32(.35) * tint + F32(.12) * fibre) * (F32(.35) + F32(.65) * arch))[..., None]; return (*_pack(C, F32(.5) * arch + F32(.03) * fibre, F32(.55) - F32(.08) * arch, 21 / w, 600 / h), {})
    return f
def spread_out(pattern, wide, long, thread=.6, rough=.88, seed=6):
    """The picture of a cloth that lies flat in it: wide across, long upwards, metres."""
    def f(size):
        sx, sy = wide * 1000 / size, long * 1000 / size
        def rows(r0, r1):
            pad = 2; r = np.arange(r0 - pad, r1 + pad); Y = np.broadcast_to(((r + .5) * sy).astype(F32)[:, None], (len(r), size)); X = np.broadcast_to(((np.arange(size) + .5) * sx).astype(F32)[None], Y.shape); A, B, lay, *gold = pattern(X, Y, 0 * X); on = gold[0] if gold else 0 * X; a, b = np.sin(X * F32(2 * math.pi / thread)), np.sin(Y * F32(2 * math.pi / thread)); up = (F32(.5) + F32(.5) * a * b)[..., None]; P = (X, Y, 0 * X); C = (A * up + B * (1 - up)) * (1 + F32(.10) * a * b + F32(.09) * noise3(P, 15., seed, 3) + F32(.06) * noise3((X * F32(.12), Y, 0 * X), 1.1, seed + 1, 2))[..., None]; d = np.minimum(X, F32(wide * 1000) - X); hem = bell((d - 6) / .5).astype(F32); return _pack(C * (1 - F32(.3) * hem)[..., None], F32(.06) * a * b * (1 - on) - F32(.12) * hem + (lay * on if gold else 0), F32(rough) - on * F32(rough - .42), sx, sy, on * F32(.82) if gold else None, slice(pad, -pad))
        return (*by_rows(size, rows), {})
    return f
# ---------------------------------------------------------------- the dagger in the belt
def keris(p, s, z, x=.012, lean=.55, at=None):
    """The keris at the back: what stands out of the belt are the wooden mouth of the sheath, shaped like a boat, and the bent handle. p.way must be there (kit.belt); s = the clothes it lies on, z = the upper edge of the belt, at = where along the belt, metres from the middle of the front towards the left (else at the back)."""
    w = p.way; at = w["C"] / 2 if at is None else at; o = np.r_[w["on"](np.array([at]))[0], z]; n = np.r_[w["no"](np.array([at]))[0], 0.]; o = o + n * (w["thick"] + .010) + (x, 0, 0); d = unit(np.array([[-lean, 0, 1.]]))[0]; Q, N, W = s.near((o + d * .09)[None]); d = unit((Q[0] + N[0] * .030 - o)[None])[0]; n = unit((n - d * (n @ d))[None])[0]; e = np.cross(n, d); e = e if e[0] < 0 else -e; W = s.near(o[None])[2]; out = []; m = fine(28, 10); a = np.arange(m) / m * 2 * math.pi
    def say(name, V, T, U): out.append(rest(p, name, V, T, U, np.repeat(W, len(V), 0)))
    def wrapped(V, T, long, wide): q = V - o; U = np.column_stack([(q @ e) / long + .5, (q @ d) / wide + .3 + .12 * (q @ n) / .02]); return U[T].clip(.002, .998)
    # the sheath as far as it looks out of the belt
    q = np.linspace(-.035, .034, 8); V, T = tube(o + d * q[:, None], np.interp(q, (-.035, .034), (.0125, .0150)), m, .60, n); say("keris_wood", V, T, wrapped(V, T, .20, .16))
    # the boat: a flat body across the sheath, one end rising to a tip, the other round
    k = fine(64, 22); t = np.linspace(0, 1, k); X = -.070 + .158 * t; high = .034 + .030 * ss(t, .52, 1.) ** 1.5 + .006 * ss(t, .25, 0.); deep = .034 - .021 * np.sqrt(np.clip(1 - ((t - .47) / .56) ** 2, 0, 1)) + .043 * ss(t, .60, 1.) ** 1.7 + .008 * ss(t, .22, 0); half = np.maximum((high - deep) / 2, .0006) * np.sqrt(np.clip(t / .035, 0, 1)) ** .8 * np.sqrt(np.clip((1 - t) / .05, 0, 1)) ** .6 + .0004; mid = (high + deep) / 2; body = .0128 * np.minimum(1, (half / .0085)) ** .55 * (1 - .25 * ss(t, .7, 1.)); sup = lambda c: np.sign(c) * np.abs(c) ** .82
    V = (o + e * X[:, None, None] + d * (.012 + mid[:, None] + half[:, None] * sup(np.sin(a))[None])[..., None] + n * (body[:, None] * sup(np.cos(a))[None])[..., None]).reshape(-1, 3); V = np.vstack([V, V[:m].mean(0)[None], V[-m:].mean(0)[None]]); T = grid(k, m); c = (k - 1) * m; i = np.arange(m); j = (i + 1) % m; T = np.vstack([T, np.stack([j, i, np.full(m, k * m)], 1), np.stack([c + i, c + j, np.full(m, k * m + 1)], 1)]); T = outwards(V, T, np.vstack([np.repeat((o + e * X[:, None] + d * (.012 + mid)[:, None]), m, 0), o + e * X[1] + d * (.012 + mid[1]), o + e * X[-2] + d * (.012 + mid[-2])])); say("keris_wood", V, T, wrapped(V, T, .20, .16))
    # the ring and the handle
    c = o + d * .044; V, T = turned_([(0, 0), (.0078, 0), (.0092, .0012), (.0080, .0026), (.0068, .0034), (.0100, .0048), (.0104, .0062), (.0088, .0076), (.0070, .0084), (0, .0085)], c, d, m); say("keris_gold", V, T, np.full((len(T), 3, 2), .5)); q = np.linspace(0, 1, fine(46, 16)); bow = np.array([(0, 0), (.001, .016), (.002, .032), (.000, .048), (-.006, .064), (-.017, .077), (-.029, .083)]); L = np.linspace(0, 1, len(bow)); H = flow(c + d * .0082 + e * np.interp(q, L, bow[:, 0])[:, None] * -1 + d * np.interp(q, L, bow[:, 1])[:, None], 6); r = np.interp(q, (0, .10, .30, .50, .72, .88, .96, 1.), (.0066, .0072, .0064, .0086, .0118, .0112, .0078, .0020)); V, T = tube(H, r, m, .86, n); say("keris_wood", V, T, wrapped(V, T, .20, .16)); return out
