"""Things made by hand, for the hero models: boards that are never quite straight, with edges rubbed round and knocked in, pegs, nails, and screws.
Blender coordinates in metres as in scenery.py: x = right, y = back, z = up; the front faces -Y. Everything goes into a Model of scenery.py."""
from market import *
from solid import shade
def tri(q):
    """Quads (n, 4, k) as triangles."""
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def add(m, mat, P, U=None, angle=40, N=None):
    """Triangles (n, 3, 3) with their texture coordinates; the normals run smoothly over everything that turns less than `angle`."""
    P = np.asarray(P, float); ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-13; P = P[ok]; U = np.zeros((len(P), 3, 2)) if U is None else np.asarray(U, float)[ok]; N = shade(P, angle) if N is None else N[ok]
    m.mesh(mat, P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), U.reshape(-1, 2), 0, N.reshape(-1, 3), True)
def drift(R, s, size, power=1.):
    """A smooth random line over the places s (metres), about -1..1, that changes over `size` metres."""
    out = np.zeros(np.shape(s)); k = 6
    for i in range(k): out = out + R.normal() * np.sin(s * 2 * np.pi / (size * R.uniform(.55, 2.2)) + R.uniform(0, 6.3))
    return out / math.sqrt(k / 2) / 1.6 * power
def plank(m, mat, c, size, along="x", seed=0, r=.004, cup=0., bow=0., twist=0., skew=0., side=0., worn=1., saw=0., step=.016, taper=1., shape=None, flat=False):
    """A sawn board. c = centre, size = (x, y, z), along = direction of the grain. r = how round the edges are; worn = dents in them; cup, bow, and side = how far it bends across, along, and sideways; skew = metres that an end is cut off square;
    saw = height of the marks of the saw; taper = size of the lower end compared to the upper; shape(l, w, t) moves the points further, with l, w, t in metres from the centre."""
    R = np.random.default_rng([seed, 77]); g = "xyz".index(along); o = [i for i in range(3) if i != g]; o = o if size[o[0]] >= size[o[1]] or flat else o[::-1]; L, W, T = size[g], size[o[0]], size[o[1]]; r = min(r, T * .45); e = min(r * .8, .004); n = max(4, round(L / step)); l = np.r_[-L / 2 + e * (1 - np.sin(np.radians((90, 60, 30)))), np.linspace(-L / 2 + e, L / 2 - e, n + 1), L / 2 - e * (1 - np.sin(np.radians((30, 60, 90))))]; inset = np.r_[e * (1 - np.cos(np.radians((90, 60, 30)))), np.zeros(n + 1), e * (1 - np.cos(np.radians((30, 60, 90))))]
    rr = np.stack([r * (1 + .20 * drift(R, l, .16) + .10 * drift(R, l, .035)) for _ in range(4)], 1)  # one radius for each of the four edges
    for _ in range(R.poisson(L * 5 * worn)): a = R.uniform(-.5, .5) * L; b = R.uniform(.003, .011); k = R.integers(4); rr[:, k] += r * R.uniform(.3, 1.3) * np.exp(-((l - a) / b) ** 2)
    rr = np.clip(rr, r * .35, min(T, W) * .46); q = 4; nw, nt = max(1, round(W / .022)), max(1, round(T / .022)); S = ((1, 1), (-1, 1), (-1, -1), (1, -1)); rows, un = [], []; corner = np.cumsum([0, W, T, W, T])  # where the sharp corners lie on the unfolded board
    for k, (sw, st) in enumerate(S):  # around the section, against the clock: a corner, then the straight part to the next one
        a0 = math.pi / 2 * k; a = a0 + np.linspace(0, math.pi / 2, q + 1); rk = np.maximum(rr[:, k] - inset, 1e-5)[:, None]; C = np.stack([sw * (W / 2 - inset[:, None] - rk) + rk * np.cos(a), st * (T / 2 - inset[:, None] - rk) + rk * np.sin(a)], -1); rows.append(C); un.append(corner[k] + rk * (2 * np.linspace(0, 1, q + 1)[None] - 1)); s2 = S[(k + 1) % 4]; r2 = np.maximum(rr[:, (k + 1) % 4] - inset, 1e-5)[:, None]; a2 = a0 + math.pi / 2; E = np.stack([s2[0] * (W / 2 - inset[:, None] - r2) + r2 * math.cos(a2), s2[1] * (T / 2 - inset[:, None] - r2) + r2 * math.sin(a2)], -1); d = nw if k % 2 == 0 else nt; f = np.arange(1, d) / d; rows.append(C[:, -1:] * (1 - f)[None, :, None] + E * f[None, :, None]); un.append((corner[k] + rk) * (1 - f) + (corner[k + 1] - r2) * f)
    X = np.concatenate(rows, 1); un = np.concatenate(un, 1); un = np.c_[un, un[:, :1] + corner[4]]; k = X.shape[1]; w, t = X[..., 0], X[..., 1]; l2 = np.repeat(l[:, None], k, 1); u = l2 / (L / 2); z = 1 - (1 - taper) * (1 - (u + 1) / 2); w, t = w * z, t * z
    if saw: t = t + saw * np.stack([drift(R, l + .15 * v, .05) for v in np.linspace(0, 1, k)], 1) * np.sign(t)
    t = t + cup * ((2 * w / W) ** 2 - .33) + bow * (1 - u ** 2); w = w + side * (1 - u ** 2); a = twist * u; w, t = w * np.cos(a) - t * np.sin(a), w * np.sin(a) + t * np.cos(a); l2 = l2 + skew * (2 * w / W) * u ** 9 * np.sign(u)
    if shape: l2, w, t = shape(l2, w, t)
    P = np.zeros((len(l), k, 3)); P[..., g], P[..., o[0]], P[..., o[1]] = l2, w, t; P += np.asarray(c, float); flip = np.linalg.det(np.eye(3)[[o[0], o[1], g]]) < 0
    i, j = np.meshgrid(np.arange(len(l) - 1), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % k; Q = np.stack([P[i, j], P[i, j2], P[i + 1, j2], P[i + 1, j]], 1); UV = np.stack([np.stack([un[b, a], l[b]], 1) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))], 1); tris, uv = [tri(Q)], [tri(UV)]
    for e_, way in ((0, -1), (len(l) - 1, 1)): a, b = P[e_], np.roll(P[e_], -1, 0); mid = np.repeat(P[e_].mean(0)[None], k, 0); tris.append(np.stack([mid, a, b] if way > 0 else [mid, b, a], 1)); f = lambda p: np.stack([(p - np.asarray(c, float))[:, o[0]], (p - np.asarray(c, float))[:, o[1]]], 1); uv.append(np.stack([f(x) for x in ([mid, a, b] if way > 0 else [mid, b, a])], 1))
    tris, uv = np.concatenate(tris), np.concatenate(uv); add(m, mat, tris[:, ::-1] if flip else tris, uv[:, ::-1] if flip else uv)
def bar(m, mat, a, b, w, h=None, **k):
    """The same between two points; w lies level, h stands."""
    a, b = Vector(a), Vector(b); d = b - a; old = m.M; m.M = old @ Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); plank(m, mat, (0, 0, 0), (w, h or w, d.length), "z", flat=True, **k); m.M = old
def facing(m, at, way):
    """A frame at `at` whose z axis points to `way`."""
    return m.M @ Matrix.Translation(at) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()
def spun(m, mat, line, n=24, angle=40):
    """A turned part around the z axis of the frame: line = (radius, z) from below to above."""
    q = np.array(line, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); G = np.stack([q[:, None, 0] * np.cos(a), q[:, None, 0] * np.sin(a), np.repeat(q[:, 1:], n, 1)], -1); i, j = (x.ravel() for x in np.meshgrid(np.arange(len(q) - 1), np.arange(n), indexing="ij")); j2 = (j + 1) % n; Q = np.stack([G[i, j], G[i, j2], G[i + 1, j2], G[i + 1, j]], 1); far = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; UV = np.stack([np.stack([x / n * 2 * np.pi * q[:, 0].max(), far[y]], 1) for x, y in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))], 1); add(m, mat, tri(Q), tri(UV), angle)
def peg(m, mat, at, way, r=.006, high=.0006, seed=0):
    """The end of a wooden peg: a little proud of the board and rounded by sanding."""
    old = m.M; m.M = facing(m, at, way) @ Matrix.Rotation(seed * 2.4, 4, "Z"); spun(m, mat, [(r, -.004), (r, high * .3), (r * .93, high * .8), (r * .7, high), (0, high * 1.05)], 20, 50); m.M = old
def nail(m, at, way, r=.0035, deep=.0003, seed=0, mat="nail"):
    """A nail driven in by hand: a flat round head, slightly askew, with the pattern of the hammer."""
    R = np.random.default_rng([seed, 5]); old = m.M; m.M = facing(m, at, way) @ Matrix.Rotation(R.uniform(-.10, .10), 4, "X") @ Matrix.Rotation(R.uniform(-.10, .10), 4, "Y"); spun(m, mat, [(r * .45, -.006), (r * .5, -deep - .0007), (r, -deep - .0002), (r * 1.02, -deep + .0002), (r * .92, -deep + .0007), (r * .5, -deep + .0009), (0, -deep + .0008)], 18, 50); m.M = old
PLAIN.update(nail=("#4a4139", .75, .55, {}))
