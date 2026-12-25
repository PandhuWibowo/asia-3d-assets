"""A 1 m patch of ripe rice, for filling fields."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    r = m.rng; n = (5, 5, 3)[m.level]; C = []
    for i in range(n):
        for j in range(n): C.append(((i + .5) / n - .5 + r.normal(0, .02), (j + .5) / n - .5 + r.normal(0, .02), .42))
    V, F, UV, NO = [], [], [], []
    for c in C:
        a = r.uniform(0, 3.14); s = r.uniform(.8, .98) * (1, 1, 1.35)[m.level]
        for k in range((3, 2, 2)[m.level]): t = a + k * math.pi / (3, 2, 2)[m.level]; d = np.array([math.cos(t), math.sin(t), 0]) * s / 2; b = len(V); o = np.array([c[0], c[1], 0]); V += [o - d, o + d, o + d + (0, 0, s), o - d + (0, 0, s)]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; F.append((b, b + 1, b + 2, b + 3)); NO += [(0, -.25, .97)] * 4
    m.blades("rice_ripe", V, F, UV, NO)
export_scenery("rice_plants", make, dict(category="nature", title="Rice plants"))
