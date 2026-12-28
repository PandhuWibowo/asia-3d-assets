"""A flooded rice plot, 6 x 6 m: soft mud inside its banks, still water with duckweed, and rows of young green rice. Plots tile when they stand side by side."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from paddy import *
from rice import *
from plants import garden
W = 6.; HILLS = rows(W - 1.25, W - 1.25, .25, 6, .020)
def shape(w):
    n = w.noise; x, y = w.X, w.Y; q = np.minimum(W / 2 - np.abs(x), W / 2 - np.abs(y)); own = ss(q, .0, .30); q = q + (.055 * n(.7, 1, 3) + .020 * n(.14, 2, 3)) * own; s = ss(q, .47, .17); field = -.052 + .024 * n(.75, 3, 3) + .012 * n(.16, 4, 3); top = .165 + (.020 * n(.8, 5, 2) + .010 * n(.13, 6, 3)) * own - .022 * ss(q, .13, .0) * ss(n(.6, 7, 2), -.8, .6) * own; h = field * (1 - s) + top * s + .006 * n(.045, 8, 3) * (own * .7 + .3)
    for px, py, a in STEPS: c, d = math.cos(a), math.sin(a); u, v = (x - px) * c + (y - py) * d, (y - py) * c - (x - px) * d; e = np.sqrt((u / .115) ** 2 + (v / (.043 + .010 * np.sin(u * 22))) ** 2); h = h - .030 * ss(e, 1.05, .70) + .010 * np.exp(-((e - 1.18) / .16) ** 2)  # bare feet in the soft mud
    k = np.zeros_like(h)
    for px, py, _ in HILLS:
        i, j = np.abs(w.x - px) < .12, np.abs(w.y - py) < .12
        if i.any() and j.any(): k[np.ix_(j, i)] += np.exp(-((w.x[i][None] - px) ** 2 + (w.y[j][:, None] - py) ** 2) / .0028)
    return h + .022 * k, 0.
_q = np.random.default_rng(12); STEPS = [(-W / 2 + .40 + .03 * _q.normal() + .10 * (i % 2), -1.9 + i * .47 + .04 * _q.normal(), 1.57 + .2 * _q.normal()) for i in range(6)] + [(.6 + i * .5, W / 2 - .36 - .10 * (i % 2), .15 * _q.normal()) for i in range(4)]
G = Wet(W, W, shape, seed=2)
def paint(): G.paint(); blade_skin(GREEN); stem_skin()
def build():
    q = np.random.default_rng(17); P = HILLS.copy(); P[:, 2] = G.at(P[:, :2]) - .012; out = [*G.ground(), *G.pool()]; k = dict(stems=pick(12, 6, 4, 2), leaves=pick(4, 3, 2, 2), seg=pick(5, 3, 2, 2), cross=pick(3, 2, 2, 2))
    with coarse(1): out += hills(P, "green", 18, .92, **k)
    n = pick(3400, 800, 220, 60); s, t = q.uniform(-W / 2 + .02, W / 2 - .02, n), W / 2 - .02 - .36 * q.random(n) ** .8; side = q.integers(0, 4, n); E = np.where((side < 2)[:, None], np.stack([s, np.where(side % 2, t, -t)], 1), np.stack([np.where(side % 2, t, -t), s], 1)); z = G.at(E); thick = look(Window(G.plan, 20, pad=0).noise(.55, 21, 3), 20, G.plan, E); ok = (z > .015) & (q.random(n) < .58 + .6 * thick); E, z = E[ok], z[ok]; out.append(tufts(np.c_[E, z - .004], q.uniform(.05, .17, len(E)) * (1 + .6 * np.clip(thick[ok], 0, 1)), 23)); return bag(*out)
VIEWS, STAGE = ((32, 16), (0, 38)), garden
CLOSE = (30, 13, -1.1, -2.2, .16, 2.0)
if __name__ == "__main__": release("paddy_field", "nature", "Paddy field", paint, build, VIEWS, 1.15)
