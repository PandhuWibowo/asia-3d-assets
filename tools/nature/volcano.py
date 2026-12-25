"""Volcano for the horizon: 2 km wide, seen from far away."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
R, H = 1000., 520.
def shape(x, y):
    q = np.hypot(x, y) / R; a = np.arctan2(y, x); P_ = [Vector((math.cos(t) * 2.4 + 5, math.sin(t) * 2.4, u * .8)) for t, u in zip(a.ravel(), q.ravel())]; gully = np.array([1 - abs(noise.noise(p * 2.3)) * 1.9 + .45 * (1 - abs(noise.noise(p * 5.1)) * 2) for p in P_]).reshape(q.shape); rough = np.array([noise.fractal(Vector((u / 170, v / 170, 3)), .9, 2.1, 5) for u, v in zip(x.ravel(), y.ravel())]).reshape(q.shape)
    cone = np.clip((1 - q) / .93, 0, None) ** 1.75; z = H * cone + 30 * gully * np.sin(np.pi * np.clip(q, 0, 1) ** .6) * np.clip((q - .08) / .2, 0, 1) + 14 * rough * np.clip(1.05 - q, 0, 1); rim = .1 + .008 * np.sin(a * 3 + 1); crater = q < rim; lip = H * ((1 - rim) / .93) ** 1.75; z = np.where(crater, lip - 70 * (1 - (q / rim) ** 2) + 10 * rough, z); z += 14 * np.exp(-((q - rim) / .014) ** 2) * (.4 + np.sin(a + .8)); return np.maximum(z * np.clip((1 - q) * 14, 0, 1), 0), gully, rough
def skin():
    n = 512 if FAST else 1024; v, u = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; s = 256; vs, us = np.mgrid[0:s, 0:s] / (s - 1) * 2 - 1; z, g, r = shape(us * R, vs * R); i = np.clip((np.arange(n) / (n - 1) * (s - 1)), 0, s - 1.001); lo = i.astype(int); f = i - lo
    def up(q): a = q[lo][:, lo] * (1 - f) + q[lo][:, lo + 1] * f; b = q[lo + 1][:, lo] * (1 - f) + q[lo + 1][:, lo + 1] * f; return a * (1 - f)[:, None] + b * f[:, None]
    z, g, r = up(z), up(g), up(r); rng = np.random.default_rng(2); d = rng.normal(0, 1, (n, n)); d = (d + np.roll(d, 1, 0) + np.roll(d, 1, 1) + np.roll(d, (1, 1), (0, 1))) / 2; k = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)[..., None]
    h = z / H + r * .05 - (g - 1) * .05; forest = np.array([.12, .17, .08]) * (1 + .16 * d + .5 * (g - .9))[..., None]; field = np.array([.25, .29, .15]) * (1 + .1 * d)[..., None]; scrub = np.array([.24, .23, .13]) * (1 + .1 * d)[..., None]; ash = np.array([.29, .26, .24]) * (1 + .07 * d + .35 * (g - .9))[..., None]
    c = field * (1 - k(.02, .1, h)) + forest * k(.02, .1, h); c = c * (1 - k(.42, .55, h)) + scrub * k(.42, .55, h); c = c * (1 - k(.55, .7, h)) + ash * k(.55, .7, h); return c
FOLIAGE["volcano_skin"] = (skin, "#ffffff", None, .95)
def make(m):
    n, k = ((200, 110), (100, 55), (48, 26))[m.level]; q = np.r_[0, np.linspace(.012, .11, k // 4), np.linspace(.12, 1, k - k // 4)]; a = np.linspace(0, 2 * np.pi, n + 1); Q, A = np.meshgrid(q, a, indexing="ij"); X, Y = Q * np.cos(A) * R, Q * np.sin(A) * R; Z = shape(X, Y)[0]; V = np.stack([X, Y, Z], -1); da, dq = np.gradient(V, axis=1), np.gradient(V, axis=0); da[:, 0] = da[:, -1] = V[:, 1] - V[:, -2]; N = np.cross(dq, da); N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]; N[0] = (0, 0, 1); c = n + 1
    m.mesh("volcano_skin", V.reshape(-1, 3), [(i * c + j, (i + 1) * c + j, (i + 1) * c + j + 1, i * c + j + 1) for i in range(len(q) - 1) for j in range(n)], (np.stack([X, Y], -1).reshape(-1, 2) / R + 1) / 2, 0, N.reshape(-1, 3), True)
export_scenery("volcano", make, dict(category="nature", title="Volcano (background)"), ((20, 5), (0, 28)), 1.25)
