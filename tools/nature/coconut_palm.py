"""Leaning coconut palm with fruit."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    r = m.rng; H = 9.5; T = [(1.5 * (t ** 1.7), .15 * math.sin(t * 3), H * t) for t in np.linspace(0, 1, 22 >> m.level)]; m.tube("palm_bark", T, [.3 * math.exp(-t * 14) + .17 - .05 * t for t in np.linspace(0, 1, len(T))], 16); top = np.array(T[-1]); n = 26
    for i in range(n):
        yaw = i * 2.39996; k = i / n; pitch = 1.25 - 1.75 * k + r.normal(0, .07); L = 4.3 * (1 - .28 * abs(k - .5)) * r.uniform(.9, 1.08); seg = 14 >> m.level; pts = []; p = top.copy() + (0, 0, .1); a = pitch; d = np.array([math.cos(yaw), math.sin(yaw), 0])
        for j in range(seg + 1): pts.append(p.copy()); p += (d * math.cos(a) + np.array([0, 0, 1]) * math.sin(a)) * L / seg; a -= (1.55 + .35 * k) / seg
        pts = np.array(pts); m.tube("banana_stem", pts, np.linspace(.045, .008, len(pts)), 6, 0, False); side = np.cross(d, (0, 0, 1)); q = (46, 26, 13)[m.level]; V, F, UV = [], [], []; tt = np.linspace(.14, .995, q); P0 = np.stack([np.interp(tt, np.linspace(0, 1, len(pts)), pts[:, c]) for c in range(3)], 1); TG = np.gradient(P0, axis=0); TG /= np.linalg.norm(TG, axis=1)[:, None]
        for j in range(q):
            t = tt[j]; l = 1.0 * math.sin(np.pi * min(1, t * .86 + .12)) ** .7 * r.uniform(.88, 1.1); w = (.032, .055, .11)[m.level]
            for s in (-1, 1):
                D_ = side * s * .8 + TG[j] * .62 + np.array([0, 0, -.12]) + r.normal(0, .05, 3); D_ /= np.linalg.norm(D_); A = P0[j]; B = A + D_ * l * .5 + (0, 0, -.04 * l); C = A + D_ * l * .93 + (0, 0, -.36 * l); e = TG[j] * w; b = len(V); V += [A - e * .6, A + e * .6, B - e, B + e, C]; UV += [(0, 0), (1, 0), (0, .5), (1, .5), (.5, 1)]; F += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4)] if s > 0 else [(b + 1, b, b + 2, b + 3), (b + 3, b + 2, b + 4)]
        m.mesh("leaf_palm", V, F, UV)
    for i in range(9):
        a = i * 2.4; e = m.at(*(top + (math.cos(a) * .27, math.sin(a) * .27, -.2 - .13 * (i % 3))), i * 40, 15); e.__enter__(); m.lathe("coconut", [(.001, -.15), (.09, -.12), (.13, 0), (.11, .09), (.001, .15)], 12); e.__exit__(None, None, None)
export_scenery("coconut_palm", make, dict(category="nature", title="Coconut palm"))
