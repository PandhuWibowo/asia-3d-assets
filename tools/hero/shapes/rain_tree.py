"""Rain tree (trembesi): a short thick trunk under a crown like an umbrella, with leaves of many small leaflets."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
def leaves():
    """Four twigs. Each carries leaves with four or five pairs of side stalks, and these carry six to eight pairs of leaflets, the outer ones larger."""
    q = np.random.default_rng(5); out = []; shape = lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .9) ** .45 * (.80 + .20 * u); look = vein_leaf(shape, ("#466c26", "#92b34a"), 6, .7, .10, .50, .0004, "#a9b46a", .05, 3, .13)
    for k in range(4):
        s = Spray(.84, .84, 1024 * FINER / 2 / .84); twig = np.array([(.015 * math.sin(t * 5 + k), t) for t in np.linspace(0, .56, 14)]); s.stem(twig, .0045, .0018, "#6b5a3c")
        for j in range(7):  # one leaf after the other, left and right, from the back to the front
            side = 1 if (j + k) % 2 else -1; at = twig[min(1 + j * 2, 13)]; a = side * q.uniform(.85, 1.10) * (1 - .07 * j) if j < 6 else q.uniform(-.2, .2); L = q.uniform(.24, .28) * (1 - .02 * j); axis = [at + np.array([math.sin(a + side * .25 * t), math.cos(a + side * .25 * t)]) * L * t for t in np.linspace(0, 1, 9)]; tone = q.uniform(-.14, .14)
            for p in range(5):
                t = .24 + .18 * p; b = np.array([np.interp(t, np.linspace(0, 1, 9), [c[m] for c in axis]) for m in (0, 1)]); l = L * (.36 + .10 * p) * (1.05 if p < 4 else .9)
                for sd in (-1, 1):
                    e = a + side * .25 * t + sd * (1.02 - .08 * p); d = np.array([math.sin(e), math.cos(e)]); n = 5 + (p + 1) // 2; pin = [b + d * l * v + np.array([0, .012 * v * v]) for v in np.linspace(0, 1, 6)]; s.stem(pin, .0011, .0006, "#7d8446")
                    for m in range(n):
                        v = (m + .7) / n; c = b + d * l * v + np.array([0, .012 * v * v]); size = l / n * (1.05 + .45 * v)
                        for z in (-1, 1): s.leaf(c, e + z * q.uniform(1.05, 1.25) * (1 - .30 * v), size * q.uniform(.9, 1.08), size * .50, look, z * .12, (q.normal(0, .12), q.normal(0, .12)), tone + q.normal(0, .07), .30, int(q.integers(40)))
            s.stem(axis, .0019, .0010, "#7d7a42")
        out.append(s)
    return out
def paint(): bark("bark", ("#2a241f", "#857565"), 1024, .9, 1.8, .013, .036, 4.2, .22, "#aaa294", seed=2); atlas("leaf_fine", leaves(), 1.16)
def build():
    q = np.random.default_rng(3); w = Wood([(0, 0, -.14)], [-1]); T = w.line([(0, 0, .06)] + [(.10 * math.sin(z * 1.1) * ss(z, .1, 1), .08 * math.sin(z * 1.6) * ss(z, .1, 1), z) for z in np.linspace(.25, 2.5, 10)], 0); R = 6.6
    for i in range(6): a = i * 1.047 + q.uniform(-.22, .22); d = np.array([math.cos(a), math.sin(a), 0]); L = q.uniform(2.4, 3.5); s = T[-1 - i % 3]; w.line([w.P[s] + d * L * t ** 1.15 + UP * (2.9 * t ** .72) + q.normal(0, .035, 3) for t in np.linspace(.12, 1, 9)], s)
    g = []  # the crown is a wide dome of many smaller ones
    for i in range(19): r, a = R * .86 * math.sqrt((i + .3) / 19), i * 2.4; c = np.array([r * math.cos(a), r * math.sin(a), 5.7 + 2.9 * math.sqrt(1 - (r / R) ** 2) + q.uniform(-.35, .35)]); s = q.uniform(1.5, 2.2); d = smooth_unit(q.normal(0, 1, (190, 3)) + (0, 0, .7)); g.append(c + d * (s, s, s * .52) * q.uniform(.82, 1.02, (190, 1)))
    g = np.concatenate(g)
    w.grow(g, .26, .34, 2.2, .08, .15, 4); w.thick(.44, .0055).soften(); P, D, R_ = np.array(w.P), w.depth(), w.R; tip = np.flatnonzero((R_ < .012) & ~w.dead & (P[:, 2] > 4.9 - .05 * np.hypot(P[:, 0], P[:, 1]))); d = smooth_unit(P[tip] - P[np.maximum(np.array(w.parent)[tip], 0)]); print("grown", len(P), "ends", len(tip)); q = np.random.default_rng(9)
    k = np.random.default_rng(1).permutation(len(tip))[:int(len(tip) * pick(1., 1., .42, .20))]; m = pick(3, 1, 1, 1); at = np.repeat(P[tip][k], m, 0); al = np.repeat(d[k], m, 0) * .7 + smooth_unit(q.normal(0, 1, (len(at), 3)) * (1, 1, .45)) * .9 + UP * .15; size = pick(.72, .95, 1.35, 1.95)
    tree = bag(branches(w, "bark", (.9, 1.8), trunk=flare(2, 7, .8, .75, .045)), cards(at - smooth_unit(al) * .05, al, (size, size), "leaf_fine", 4, 6, .30, (0, 0, 4.2), .72)); tree.P *= .87; return tree  # as large as the normal tree
VIEWS, STAGE = ((30, 5, 0, 0, 4.3, 24),), garden
CLOSE = (22, 2, 3.0, -4.0, 6.0, 6.2)
if __name__ == "__main__": release("rain_tree", "nature", "Rain tree", paint, build, VIEWS)
