"""A 24 x 18 m piece of terraced rice field."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D, H = 24.0, 18.0, .85; g = (.16, .3, .5)[m.level]; X, Y = np.meshgrid(np.linspace(-W / 2, W / 2, int(W / g) + 1), np.linspace(-D / 2, D / 2, int(D / g) + 1)); r = m.rng
    def field(x, y): return (y + D / 2) / D * 5.2 + .75 * np.sin(x * .27 + 1) + .35 * np.sin(x * .55 + y * .3) + .2 * np.sin(x * 1.1 - y * .4) + 1.3
    def ground(h): k = np.floor(h); f = h - k; s = np.clip((f - .8) / .2, 0, 1); s = s * s * (3 - 2 * s); return (k + s) * H + .16 * np.exp(-((f - .045) / .035) ** 2), k, f
    h = field(X, Y); Z, K, f = ground(h); n, c = X.shape; Z = Z + .02 * np.sin(X * 5) * np.cos(Y * 4.3); V = np.stack([X, Y, Z], -1).reshape(-1, 3); NO = np.stack([-np.gradient(Z, axis=1) / g, -np.gradient(Z, axis=0) / g, np.ones_like(Z)], -1).reshape(-1, 3); NO /= np.linalg.norm(NO, axis=1)[:, None]
    I = np.arange(n * c).reshape(n, c); Q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); fm = f[:-1, :-1].ravel(); flat = (fm > .12) & (fm < .78)
    for mat, sel in (("mud", flat), ("grass_ground", ~flat)): q = Q[sel]; u, idx = np.unique(q, return_inverse=True); m.mesh(mat, V[u], idx.reshape(-1, 4), V[u][:, :2] + V[u][:, 2:] * .7, 0, NO[u], True)
    for e, flip in ((I[0], 0), (I[-1], 1), (I[:, 0], 1), (I[:, -1], 0)):  # sides
        top = V[e]; low = top * (1, 1, 0) - (0, 0, .3); k = len(e); al = top[:, 0] + top[:, 1]; m.mesh("mud", np.r_[low, top], [(i, i + 1, k + i + 1, k + i) if not flip else (i + 1, i, k + i, k + i + 1) for i in range(k - 1)], np.c_[np.r_[al, al], np.r_[low[:, 2], top[:, 2]]])
    s = (.3, .42, .7)[m.level]; gx, gy = np.meshgrid(np.arange(-W / 2 + .2, W / 2 - .1, s), np.arange(-D / 2 + .2, D / 2 - .1, s)); P_ = np.c_[gx.ravel(), gy.ravel()] + r.normal(0, .025, (gx.size, 2)); z, k, f = ground(field(P_[:, 0], P_[:, 1])); ok = (f > .14) & (f < .77)
    for kind, mat in ((0, "rice_green"), (1, "rice_ripe")):
        sel = ok & (k % 3 == (1 if kind else 2)) | (ok & (k % 3 == 0) & (kind == 0) & ((np.arange(len(k)) % 2) == 0)); V, F, UV = [], [], []
        for (x, y), q, kk in zip(P_[sel], z[sel], k[sel]):
            a = r.uniform(0, 3.14); w = (.8 if kk % 3 else .42) * r.uniform(.85, 1.1) * (1, 1.2, 1.7)[m.level]; hh = min(w, .85)
            for t in (a, a + 1.571): d = np.array([math.cos(t), math.sin(t), 0]) * w / 2; o = np.array([x, y, q - .02]); b = len(V); V += [o - d, o + d, o + d + (0, 0, hh), o - d + (0, 0, hh)]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; F.append((b, b + 1, b + 2, b + 3))
        m.blades(mat, V, F, UV, [(0, -.25, .97)] * len(V))
    for kk in range(int(h.min()), int(h.max()) + 1):  # water stands in the young fields
        if kk % 3: continue
        sel = (K[:-1, :-1].ravel() == kk) & (fm > .07) & (fm < .83); q = Q[sel]
        if len(q): u, idx = np.unique(q, return_inverse=True); W_ = V_ = np.c_[np.stack([X, Y], -1).reshape(-1, 2)[u], np.full(len(u), kk * H + .05)]; m.mesh("water", W_, idx.reshape(-1, 4), W_[:, :2], 0, [(0, 0, 1)] * len(u), True)
export_scenery("rice_terrace", make, dict(category="nature", title="Rice terrace"), ((25, 24), (0, 14)), 1.15)
