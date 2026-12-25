"""Branching trees with leaf cards."""
from scenery import *
def tree(m, height, first, spread, crown, leaf, size, flat=.5, levels=4, seed=1, r0=.3, twigs=(7, 5, 3)):
    """crown = (radius, half height, centre height) of the ellipsoid that the branches grow into."""
    r = np.random.default_rng(seed); tips = []; cr, ch, cz = crown; wob = r.normal(0, .12, (4, 2)); wob[0] = 0
    T = [(wob[i][0], wob[i][1], first * i / 3) for i in range(4)]; flare = [r0 * 1.55, r0 * 1.05, r0 * .95, r0 * .85]; m.tube("bark", T, flare, 18)
    for i in range(6): a = i * 1.05 + .3; d = np.array([math.cos(a), math.sin(a), 0]); m.tube("bark", [d * r0 * 2.6 + (0, 0, -.05), d * r0 * 1.5 + (0, 0, .16), d * r0 * .8 + (0, 0, .75)], [r0 * .12, r0 * .34, r0 * .3], 8, 0, False)
    def grow(p, d, l, rad, lev):
        pts = [p]; q = p.copy(); e = d.copy()
        for i in range(4): e = e + r.normal(0, .13, 3) + np.array([0, 0, .1 if lev < 2 else -.02]); e /= np.linalg.norm(e); q = q + e * l / 4; pts.append(q.copy())
        if lev <= (4, 3, 2)[m.level]: m.tube("bark", pts, np.linspace(rad, rad * .55, 5), (12, 9, 7, 5, 5)[min(lev, 4)] * (1 << m.level if lev > 1 else 1), 0, False)
        if lev >= levels: tips.extend(pts[2:]); return
        if lev >= levels - 1: tips.append(pts[-1])
        for i in range((4, 4, 3, 3)[min(lev, 3)]):
            t = r.uniform(.45, 1) if i else 1; b = np.array(pts[int(round(t * 4))]); a = r.uniform(0, 6.283); goal = np.array([cr * math.sqrt(r.uniform(.1, 1)) * math.cos(a), cr * math.sqrt(r.uniform(.1, 1)) * math.sin(a), cz + ch * r.uniform(-.5, 1)]) - b; goal /= np.linalg.norm(goal); n = e * .75 + goal * .8 + r.normal(0, .3, 3) * (1, 1, flat); n /= np.linalg.norm(n); grow(b, n, l * r.uniform(.58, .78), rad * .55, lev + 1)
    top = np.array(T[-1]); k = 5
    for i in range(k): a = i * 6.283 / k + r.uniform(-.3, .3); d = np.array([math.cos(a) * spread, math.sin(a) * spread, 1]); grow(top, d / np.linalg.norm(d), (height - first) * .42, r0 * .55, 1)
    tips = np.array(tips); n = twigs[m.level]; P_ = np.repeat(tips, n, 0) + r.normal(0, 1, (len(tips) * n, 3)) * size * np.array([.55, .55, .3]); o = np.stack([P_[:, 0] / cr, P_[:, 1] / cr, (P_[:, 2] - cz) / ch + .5], 1); m.cards(leaf, P_, size * (1, 1.3, 1.9)[m.level], o, center=(0, 0, cz - ch * .8), jitter=.55)
