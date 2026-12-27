"""A mountain road after a flash flood: the river took half of it, and the slabs lie down the bank."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from broken_road import *
line = lambda d, w: np.clip((w / 2 - np.abs(d)) / .004 + .5, 0, 1)
class Washed(Road):
    yellow = staticmethod(lambda x, y: line(x, .12) * np.clip((.75 - np.abs((y + 6.25) % 2.5 - 1.25)) / .004 + .5, 0, 1))
    def gone(r, w): n = w.noise; e = 3.62 - 3.25 * ss(np.abs(w.Y + .25), 4.55, 1.7) + .30 * n(1.5, 31, 2) + .13 * n(.42, 32, 3) + .035 * n(.10, 35, 3); G = e - w.X; return G / blur(np.hypot(*np.gradient(G)) * w.px, .35 * w.px)
    def floor(r, w, G): n = w.noise; d = np.maximum(-G, 0); return -1.66 + .66 * np.exp(-(d / .85) ** 1.4) + .13 * n(1.3, 33, 3) + .045 * n(.35, 34, 3) - .34 * ss(w.X, 3.3, 4.6), np.full(G.shape, -1.80, F32)
    def rise(r, w): return 1.25 * ss(-w.X - r.half - .34, 0, 1.9) * ss(np.abs(w.Y), 4.95, 3.3) + .05 * w.noise(.5, 36, 3) * ss(-w.X - r.half - .3, 0, .5)
    def extra(r):
        out = [box((-r.half - .12, y, -.13), (.19, .985, .27), 0, "cement", .014, tilt=(0, t)) for y, t in zip(np.arange(-4.5, 5), (0, 1, -1, 0, 2, 0, -2, 1, 0, 0))]
        big = jag([(-.80, -1.75), (.86, -1.70), (.94, 1.30), (.30, 1.62), (-.62, 1.10)], .03, 2); out.append(r.rest(big, 1.62, -1.05, -8, .15, (-.20, 0), (0, 5)))
        for k, (x, y, turn, a, b) in enumerate([(1.95, 1.05, 24, .72, .62), (2.35, 1.95, -20, .85, .60), (2.85, .55, 62, .50, .40), (2.75, 2.85, 8, .55, .46), (2.55, -.05, -35, .42, .34), (1.25, .55, 40, .36, .30), (2.62, -2.55, 70, .52, .36), (2.05, -3.15, 15, .34, .28)]): q = np.random.default_rng(k + 5); g = np.array([(-a, -b), (a * .2, -b * 1.12), (a, -b * .8), (a * .92, b * .5), (a * .3, b), (-a * .85, b * .9)]) * q.uniform(.86, 1.08, (6, 2)); out.append(r.rest(jag(g, .035, k), x, y, turn, .15, (.05 if k % 2 else .55, .4 - .1 * k), (q.normal(0, 7), q.normal(0, 7))))
        free = lambda x, y: (look(r.m["gone"], r.px, r.plan, np.stack([x, y], 1)) < -.45) * np.where(look(r.m["pile"] - r.m["high"], r.px, r.plan, np.stack([x, y], 1)) > .02, .04, 1.)
        out += [r.rocks(150, (.13, .85), free), r.rocks(420, (.05, .16), free, 22), r.rocks(900, (.018, .06), lambda x, y: free(x, y) + .5 * (look(r.m["gone"], r.px, r.plan, np.stack([x, y], 1)) < -.2), 23, "gravel", 0, .12)]
        q = np.random.default_rng(6)
        for k in range(pick(26, 13, 5, 0)): y = q.uniform(-3.3, 3.3); g = look(r.m["gone"], r.px, r.plan, np.stack([np.linspace(-.5, 4.5, 200), np.full(200, y)], 1)); x = np.linspace(-.5, 4.5, 200)[np.argmin(np.abs(g))]; z = -.22 - q.uniform(.05, .5); L = q.uniform(.25, .8); out.append(tube(bent((x - .08, y, z), (x + q.uniform(.15, .4), y + q.normal(0, .15), z - L), .035, k, 9), np.linspace(q.uniform(.006, .016), .002, pick(18, 9, 4, 3)), "root", 6))
        out += [branch((-.35, -3.55, .05), (1.75, -2.35, .26), .036, 5, 430), r.litter(40, 5, lambda x, y: 1. * (look(r.m["gone"], r.px, r.plan, np.stack([x, y], 1)) > .1))]; return out
make("washed_out_road", "Washed-out road (jalan putus diterjang banjir)", "half of the road is gone, slabs and boulders by the river", lambda: Washed((), wide=10., long=10., thick=.21, tired=.25, age=.05, dust=.0, damp=.10, lines=lambda x, y: line(np.abs(x) - 2.55, .13), edging=lambda x, y: line(x - .55, .13), gravel=.5, grass=1.5, clear=.34, low=-2.35, parted=(.40,), bottom=("#4f463b", "#8d7f6b"), water="#94806a", flow=.55, rough=1.6, fade=.45, mud=("#4d3a28", "#8a6a48"), seed=5), views=((38, 24), (60, 20, 1.4, 0, -.7, 5.4), (0, 40), (110, 24)))
