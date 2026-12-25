"""Tuft of tall wild grass."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    r = m.rng; n = (130, 65, 28)[m.level]; V, F, UV = [], [], []; g = (4, 3, 2)[m.level]
    for i in range(n):
        a = r.uniform(0, 6.283); q = .2 * math.sqrt(r.uniform(0, 1)); p = np.array([q * math.cos(a), q * math.sin(a), 0]); d = np.array([math.cos(a + r.normal(0, .5)), math.sin(a + r.normal(0, .5)), 0]); L = r.uniform(.35, .85); b = r.uniform(.5, 1.5); e = 1.45 - q; w = r.uniform(.008, .014) * (1, 1.5, 2.4)[m.level]; s = np.array([-d[1], d[0], 0]); k = len(V)
        for j in range(g + 1): t = j / g; W = w * (1 - t ** 2) + .0008; V += [p - s * W, p + s * W]; UV += [(0, t), (1, t)]; p = p + (d * math.cos(e) + np.array([0, 0, 1]) * math.sin(e)) * L / g; e -= b / g
        F += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(g)]
    m.blades("leaf_grass", V, F, UV, [(0, -.1, .99)] * len(V))
export_scenery("grass_clump", make, dict(category="nature", title="Tall grass"))
