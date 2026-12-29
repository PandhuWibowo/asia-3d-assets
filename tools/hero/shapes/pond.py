"""A small village pond, 10 x 10 m with its banks: green-brown water with duckweed, water lilies with veined pads, flowers, and buds, sedge at the edge, and grass blade by blade."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from paddy import *
from plants import garden, smooth_unit
R, W = 3.6, 10.2
def out_of(x, y):
    """Distance from the middle, measured so that the water ends at R everywhere."""
    a = np.arctan2(y, x); return np.hypot(x, y * 1.22) / (1 + .13 * np.sin(2 * a + .6) + .07 * np.sin(3 * a))
def shape(w):
    n = w.noise; q = out_of(w.X, w.Y); q = q + .10 * n(1.3, 1, 4, .6) + .030 * n(.25, 2, 3); s = ss(q, R - .9, R + .4); far = np.clip((q - R - .1) / 1.2, 0, 1); own = np.clip((W / 2 - np.maximum(np.abs(w.X), np.abs(w.Y))) / .5, 0, 1); flat_ = -.75 + 1.0 * s - .115 * far * far; step = .055 * ss(q, R - .10, R + .10) * ss(q, R + .75, R + .2) * ss(n(.8, 3, 3), -.7, .5); return flat_ + (step + .040 * n(1.1, 4, 4, .55) * (.3 + s) + .010 * n(.13, 5, 3) + .004 * n(.035, 6, 3)) * own, np.where(q < R + .42, 0., -9.)
G = Wet(W, W, shape, low=-.9, mud=("#43372a", "#8a7353"), water="#4d4c30", green=1., seed=7, weed=.62, scum=.10, shine=.30, px=150 if HERO else 90, tol=2.6, open_=(.05, .22, .8))
_w = Window(G.plan, G.px, pad=0); G.q = out_of(_w.X, _w.Y).astype(F32); G.turf = (ss(G.h, .07, .17) * (.80 + .20 * _w.noise(.7, 9, 3))).astype(F32)
#        middle (x, y), radius, kind of picture, turned by
_r = np.random.default_rng(16)
def _pads():
    first = [(R * (.25 + .055 * i) * math.cos(i * 2.4), R * (.25 + .055 * i) * math.sin(i * 2.4) / 1.3) for i in range(9)]; out = []
    for x, y in [*first, *[(x + _r.normal(0, .42), y + _r.normal(0, .34)) for x, y in first for _ in range(4)]]:
        r = _r.uniform(.12, .235)
        if out_of(x, y) < R - .55 - r and all(math.hypot(x - a, y - b) > (r + c) * .80 for a, b, c, *_ in out): out.append((x, y, r, int(_r.integers(0, 4)), _r.uniform(0, 6.283)))
    return out
PADS = _pads(); BLOOMS = [(PADS[k][0] + PADS[k][2] * 1.05 * math.cos(a), PADS[k][1] + PADS[k][2] * 1.05 * math.sin(a), size, kind, open_) for k, a, size, kind, open_ in ((0, 1.2, .115, 0, 1.), (3, 4.0, .125, 0, .85), (5, 2.2, .110, 1, 1.), (7, .3, .120, 0, .95), (8, 5.2, .105, 1, .75), (2, 3.1, .085, 0, .12), (6, 5.6, .080, 1, .08))]
NOTCH = .13
def pad_skin(name="lily_pad"):
    """Four pads from above: a fan of veins that fork towards the rim, a pale heart, yellow and brown where they are old, and holes that snails have eaten."""
    p = Plan(1., 1.); p.tile = True
    def f(w):
        n = w.noise; i, j = np.floor((w.X + .5) * 2).clip(0, 1), np.floor((w.Y + .5) * 2).clip(0, 1); k = (i + 2 * j).astype(int); x, y = ((w.X + .5) * 2 - i) * 2 - 1, ((w.Y + .5) * 2 - j) * 2 - 1; r, a = np.hypot(x, y) / .97, np.arctan2(y, x); old = np.array((.15, .45, .75, .30))[k]; spot, mid, fine = n(.22, 1, 4, .6), n(.045, 2, 4, .62), n(.006, 3, 3, .6)
        m = 15; t = a / 6.2832 * m + .10 * np.sin(r * 5 + k); f1 = np.abs(t % 1 - .5) * 2; one = np.exp(-(((1 - f1) * r) / (.055 * (1.25 - r) + .012)) ** 2) * ss(r, 1.02, .75); t2 = t * 2 + .5 + .9 * (1 - ss(r, .42, .95)) * np.sign((t % 1) - .5); f2 = np.abs(t2 % 1 - .5) * 2; two = np.exp(-(((1 - f2) * r) / .045) ** 2) * ss(r, .45, .62) * ss(r, 1.0, .85); net = ss(np.abs(n(.020, 4, 3, .55)), .10, .02) * .35; vein = np.maximum(one, np.maximum(two * .7, net * .5))
        c = mix(hexa("#2f5522"), hexa("#6d9440"), np.clip(.46 + .16 * spot + .14 * mid + .08 * fine + .14 * (r - .5) - .14 * one, 0, 1)); c = mix(c, hexa("#a3ba6a"), vein * .42); c = mix(c, hexa("#c2cc8a"), np.exp(-(r / .09) ** 2) * .8); c = mix(c, hexa("#b09a45"), ss(spot + .6 * mid + 1.1 * (r - .62) + old, .75, 1.6) * .75); c = mix(c, hexa("#6d4527"), ss(r + .035 * mid + .05 * old, .965, 1.0) * .75); rot = ss(mid + .5 * spot + old * .9, 1.25, 1.6); c = mix(c, hexa("#5a3b22"), rot * .8)
        d, b, e, _ = w.stones(.040, 5, old * .13, .3, True); c = mix(c, hexa("#2a2417"), b * .9); film = ss(n(.12, 6, 4, .62), .35, 1.2); c = mix(c, hexa("#8d9266"), film * .22); h = .0009 * np.sqrt(np.clip(np.minimum(f1, 1), 0, 1)) * r - .0008 * one - .0004 * two + .00035 * mid + .00008 * fine - .0010 * b; q = ring; return c[q], lit(h * 2.4, w.px)[...], np.dstack([1 - .25 * one - .4 * b, .34 + .14 * film + .30 * rot + .05 * fine, 0 * r])[q]
    c, n, o = p.paint(256 * SHARP if HERO else 768, f); skin(name, c.astype(F32), n.astype(F32), o.astype(F32))
def petal_skin(name="lily_flower"):
    """Four columns, from the root to the tip: a pink petal, a white one, a green sepal, and a yellow stamen."""
    p = Plan(1., 1.); p.tile = True; low = [hexa(c) for c in ("#f0dfa8", "#efe9b8", "#8fa650", "#d99a22")]; high = [hexa(c) for c in ("#d4568c", "#f7f3ee", "#4c6b2c", "#f0c445")]
    def f(w):
        n = w.noise; k = np.floor((w.X + .5) * 4).clip(0, 3).astype(int); u, v = ((w.X + .5) * 4 - k) * 2 - 1, w.Y + .5; line = n(.0065, 1, 3, .55, 34.); mid = n(.05, 2, 3); t = ss(v, .02, .30 + .35 * (k == 2)); c = np.stack(low)[k] * (1 - t)[..., None] + np.stack(high)[k] * t[..., None]; c = mix(c, c * np.array((.90, .74, .84), F32), np.clip(.35 * ss(line, -.2, 1.3) + .25 * v ** 3 + .15 * mid, 0, 1) * (k == 0)); c = mix(c, c * .88, np.clip(.45 * ss(line, 0, 1.4), 0, 1) * (k > 0)); c = c * (1 - .16 * np.abs(u) ** 5)[..., None]; q = ring; return np.clip(c, 0, 1)[q], lit(.00035 * line * 1. + .0004 * mid, w.px), np.dstack([.55 + .45 * ss(v, .0, .35), .52 + .04 * line, 0 * v])[q]
    c, n, o = p.paint(128 * SHARP if HERO else 384, f); skin(name, c.astype(F32), n.astype(F32), o.astype(F32), both=True)
def pads():
    m, rings = pick((72, 7), (30, 3), (12, 1), (7, 1)); out = []
    for i, (x, y, r, k, turn) in enumerate(PADS):
        a = np.linspace(NOTCH, 2 * np.pi - NOTCH, m + 1); t = np.linspace(0, 1, rings + 1)[1:] ** .8; A, T = np.meshgrid(a, t); lip = np.minimum(A - NOTCH, 2 * np.pi - NOTCH - A); T_ = T * (1 - .05 * np.exp(-(lip / .10) ** 2) * T); wave = 1 + .018 * np.sin(5 * A + i) + .010 * np.sin(11 * A + 2 * i); z = .0045 + .0035 * np.sin(3 * A + i * 1.7) * T ** 3 + .010 * ss(T, .82, 1.) * (.3 + .7 * np.clip(np.sin(2 * A + i), 0, 1)); u, v = T_ * wave * np.cos(A), T_ * wave * np.sin(A); P = np.r_[[(0, 0, .0052)], np.stack([u * r, v * r, z], -1).reshape(-1, 3)]; c, s = math.cos(turn), math.sin(turn); P = np.c_[P[:, 0] * c - P[:, 1] * s + x, P[:, 0] * s + P[:, 1] * c + y, P[:, 2]]; U = np.r_[[(0, 0)], np.stack([u, v], -1).reshape(-1, 2)] * .97 * .5 + .5; U = (U + (k % 2, k // 2)) / 2; j = np.arange(m); F = [np.c_[0 * j, j + 1, j + 2]]
        for g in range(rings - 1): b = 1 + g * (m + 1) + j; F += [np.c_[b, b + m + 1, b + m + 2], np.c_[b, b + m + 2, b + 1]]
        out.append(piece(P, np.concatenate(F), "lily_pad", None, U, 60))
    return out
def petals(at, yaw, lean, curl, long, wide, kind, cup=.30, seg=None):
    """Petals that rise from `at`: widest above the middle, hollow like a spoon, pointed at the end."""
    n, c = seg or pick(9, 5, 3, 2), np.linspace(-1, 1, pick(5, 3, 3, 2)); P, D = bow(at, yaw, lean, curl, long, n, 1.); v = np.linspace(0, 1, n); S = np.broadcast_to(flat(yaw - np.pi / 2)[:, None], P.shape); F = np.cross(D, S); half = (wide[:, None] / 2) * np.maximum(np.sin(np.pi * np.clip(v, 0, 1) ** .72) ** .75, .16 * (v < .5))[None]; V = P[:, :, None] + S[:, :, None] * (half[:, :, None] * c)[..., None] + F[:, :, None] * (half[:, :, None] * cup * c ** 2)[..., None]; N = smooth_unit(F[:, :, None] - S[:, :, None] * (2 * cup * c)[None, None, :, None] * .8 + UP * .35); U = np.stack(np.broadcast_arrays((np.asarray(kind)[:, None, None] + .5 + c[None, None] * .46) / 4, np.clip(v, .01, .99)[None, :, None]), -1); return piece(V.reshape(-1, 3), grid(len(at), n, len(c)), "lily_flower", N.reshape(-1, 3), U.reshape(-1, 2))
def blooms():
    q = np.random.default_rng(8); out = []
    for x, y, size, kind, open_ in BLOOMS:
        at = np.array((x, y, .012 + .035 * (1 - open_))); turn = q.uniform(0, 6.283)
        for i, (n, long, lean, wide) in enumerate(((4, 1.0, 1.32, .42), (8, 1.02, 1.16, .38), (8, .94, .88, .36), (7, .82, .60, .33), (6, .66, .36, .30))): a = turn + i * .39 + np.arange(n) * 2 * np.pi / n + q.normal(0, .05, n); e = np.full(n, .10 + lean * open_) + q.normal(0, .05, n) * open_; out.append(petals(np.repeat(at[None], n, 0) + flat(a) * size * .06, a, e, np.full(n, -.42 - .3 * (1 - open_)), size * long * q.uniform(.93, 1.05, n), np.full(n, size * wide * (1.15 - .25 * open_)), np.full(n, 2 if i == 0 else kind)))
        if open_ > .5: n = pick(46, 16, 6, 0); a = q.uniform(0, 6.283, n); out += [petals(np.repeat(at[None], n, 0) + UP * size * .10 + flat(a) * size * .03, a, .10 + .75 * np.sqrt(q.random(n)), np.full(n, -.5), size * q.uniform(.26, .40, n), np.full(n, size * .035), np.full(n, 3), .1, pick(4, 3, 2, 2))] if n else []
        if open_ < .5: s = np.linspace(0, 1, 5)[None, :, None]; out.append(rods(at[None, None] + (UP * -.06) * (1 - s) + 0 * s, np.full((1, 5), .0045), np.array([0.])))
    return out
def paint(): G.paint(); pad_skin(); petal_skin(); blade_skin(WILD); stem_skin(root=("#5d6b33", "#93a04e"), middle=("#5f7a2f", "#94ab4a"), top=("#6d8234", "#a5b155"), dry=.15); grain_skin(tones=("#7a5536", "#b98d5a"), green=.1)
def build():
    q = np.random.default_rng(5); out = [*G.ground(), *G.pool(), *pads(), *blooms()]; thick = lambda P: look(Window(G.plan, 14, pad=0).noise(.75, 31, 4, .6), 14, G.plan, P); n = pick(120000, 16000, 2600, 500); E = q.uniform(-W / 2 + .03, W / 2 - .03, (n, 2)); z = G.at(E); t = thick(E); on = (z > .045) & (q.random(n) < (.42 + .42 * t) * ss(z, .04, .15)); E, z, t = E[on], z[on], t[on]; m = len(E)  # grass on the banks
    out.append(ribbons(np.c_[E, z - .006], q.uniform(0, 6.283, m), q.uniform(.05, .75, m), q.uniform(.3, 1.2, m), q.uniform(.07, .19, m) * (1 + .45 * np.clip(t, -.6, 1.4)) * pick(1, 1.2, 1.6, 2.4), q.uniform(.0042, .0072, m) * pick(1, 2.2, 4.4, 8.), q.choice(8, m, p=[.26, .23, .22, .08, .08, .05, .05, .03]), 8, seed=9, twist=.8, seg=pick(3, 2, 1, 1), cross=2))
    k = pick(52, 40, 22, 12); a = np.concatenate([q.normal(c, .30, k // 4) for c in (.7, 2.3, 3.9, 5.35)]); s = q.uniform(.955, 1.055, len(a)); x, y = R * s * np.cos(a) * (1 + .13 * np.sin(2 * a + .6) + .07 * np.sin(3 * a)), R * s * np.sin(a) * (1 + .13 * np.sin(2 * a + .6) + .07 * np.sin(3 * a)) / 1.22; C = np.stack([x, y], 1); C = C[(np.abs(C) < W / 2 - .3).all(1)]; b = pick(26, 14, 8, 5); at = np.repeat(np.c_[C, G.at(C) - .02], b, 0); m = len(at); a = q.uniform(0, 6.283, m); at[:, :2] += flat(a)[:, :2] * (q.uniform(0, .07, m))[:, None]  # sedge in clumps at the edge
    out.append(ribbons(at, a, q.uniform(.02, .38, m), q.uniform(.15, .95, m), q.uniform(.30, .58, m), q.uniform(.006, .0105, m) * pick(1, 1.4, 2.2, 3.4), q.choice(8, m, p=[.28, .25, .22, .08, .07, .05, .03, .02]), 8, seed=10, twist=.7, seg=pick(7, 4, 2, 1), cross=pick(3, 2, 2, 2)))
    j = q.choice(m, min(m, pick(90, 40, 10, 0)), replace=False)
    if len(j): e = q.uniform(.02, .22, len(j)); P, D = bow(at[j], a[j], e, q.uniform(.05, .3, len(j)), q.uniform(.34, .56, len(j)), pick(7, 4, 3, 2)); out.append(rods(P, np.linspace(.0021, .0011, P.shape[1])[None] + np.zeros((len(j), 1)), a[j])); h = pick(16, 8, 4, 2); g = np.repeat(P[:, -1], h, 0) + q.normal(0, .0042, (len(j) * h, 3)); out.append(grains(g, np.repeat(D[:, -1], h, 0) + q.normal(0, .55, (len(j) * h, 3)), .0085, 11))
    return bag(*out)
VIEWS, STAGE = ((32, 20), (200, 40)), garden
CLOSE = (26, 25, .55, -.70, .03, 1.9)
if __name__ == "__main__": release("pond", "nature", "Pond", paint, build, VIEWS, 1.1)
