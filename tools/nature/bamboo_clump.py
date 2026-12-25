"""Dense clump of tall bamboo."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    r = m.rng; C = []; O = []
    for i in range((34, 24, 14)[m.level]):
        a = i * 2.4; q = .17 * math.sqrt(i); x, y = q * math.cos(a), q * math.sin(a); H = r.uniform(6.5, 10); lean = np.array([x, y]) * 1.05 + r.normal(0, .22, 2); R = r.uniform(.032, .05); at = lambda t: np.array([x + lean[0] * t ** 2.4 * 2.2, y + lean[1] * t ** 2.4 * 2.2, H * t * (1 - .1 * t * t)]); n = (24, 10, 5)[m.level]; ts = np.linspace(0, 1, n + 1); pts, rr = [], []
        for t in ts:
            k = R * (1 - .82 * t)
            if m.level == 0: pts += [at(max(t - .004, 0)), at(t + .001), at(t + .005)]; rr += [k, k * 1.22, k]
            else: pts.append(at(t)); rr.append(k)
        m.tube("bamboo_green", pts[1:] if m.level == 0 else pts, rr[1:] if m.level == 0 else rr, 8, 0, False)
        for t in np.linspace(.3, 1, (13, 10, 9)[m.level]): c = at(t); o = r.normal(0, 1, 3) * (.36, .36, .16) + (lean[0] * .3, lean[1] * .3, -.1); C.append(c + o); O.append((c * (1, 1, 0) + r.normal(0, .5, 3)) + (.01, 0, .2))
    m.cards("leaf_bamboo", C, (1.05, 1.25, 1.75)[m.level], O, up=1, cross=2 if m.level < 2 else 1, center=(0, 0, 4.5), jitter=.5)
export_scenery("bamboo_clump", make, dict(category="nature", title="Bamboo clump"))
