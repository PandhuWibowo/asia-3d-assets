"""Skin, painted in space. Pores, lines, spots, and colours are functions of the place on the body in millimetres, so nothing is stretched and no seam shows where two pictures meet.
The colour is what two dyes leave of the light: melanin (brown) and blood (red). Heights are in millimetres and become normals; the shape itself stays in the mesh."""
import math, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from ground import F32, hexa, mix, ss
MELANIN, BLOOD = np.array((.33, .66, 1.), F32), np.array((.07, .80, .60), F32)  # what one unit of each dye takes out of red, green, and blue
THREADS = int(os.environ.get("THREADS", os.cpu_count()))
linear = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
bell = lambda x: np.exp(-x * x)

# ---------------------------------------------------------------- chance in space
AX, AY, AZ = 0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D; U32 = np.uint32
_r = np.random.default_rng(20); _g = unit(_r.standard_normal((4096, 3))).astype(F32); GX, GY, GZ = _g[:, 0].copy(), _g[:, 1].copy(), _g[:, 2].copy()
def _stir(h): h = h ^ (h >> U32(15)); h = h * U32(0x2C1B3C6D); h = h ^ (h >> U32(12)); h = h * U32(0x297A2D39); return h ^ (h >> U32(15))
def noise3(P, size, seed=0, octaves=1, rough=.5):
    """Smooth noise, about -1..1, that changes over `size` millimetres. size may be a triple for x, y, and z."""
    size = np.broadcast_to(np.asarray(size, float), 3); out, amp, all_ = 0., 1., 0.
    for o in range(octaves):
        q = [p * F32(2 ** o / s) + F32(31.7 * (k + 1) + 7.31 * o + 1.37 * seed) for k, (p, s) in enumerate(zip(P, size))]; i = [np.floor(a) for a in q]; f = [a - b for a, b in zip(q, i)]; h = i[0].astype(np.int32).astype(U32) * U32(AX) + i[1].astype(np.int32).astype(U32) * U32(AY) + i[2].astype(np.int32).astype(U32) * U32(AZ) + U32((seed * 7919 + o * 104729) & 0xFFFFFFFF)
        u, v, w = (t * t * t * (t * (t * 6 - 15) + 10) for t in f)
        def corner(a, b, c): g = _stir(h + U32((a * AX + b * AY + c * AZ) & 0xFFFFFFFF)) & U32(4095); return GX[g] * (f[0] - F32(a)) + GY[g] * (f[1] - F32(b)) + GZ[g] * (f[2] - F32(c))
        edge = lambda b, c: (lambda l, r: l + (r - l) * u)(corner(0, b, c), corner(1, b, c)); side = lambda c: (lambda l, r: l + (r - l) * v)(edge(0, c), edge(1, c)); l, r = side(0), side(1); out = out + (l + (r - l) * w) * F32(amp); all_ += amp * amp; amp *= rough
    return out * F32(1.9 / math.sqrt(all_))
def cells3(P, size, seed=0, jitter=.92, second=True):
    """One scattered point in every cube of `size` millimetres (size may be a triple): distance to the nearest, distance to the second nearest, and two random numbers of the nearest. Distances are in millimetres of the longest side."""
    size = np.broadcast_to(np.asarray(size, float), 3); big = F32(size.max()); q = [p * F32(1 / s) + F32(57.3 * (k + 1) + 2.17 * seed) for k, (p, s) in enumerate(zip(P, size))]; i = [np.floor(a) for a in q]; f = [a - b for a, b in zip(q, i)]; h = i[0].astype(np.int32).astype(U32) * U32(AX) + i[1].astype(np.int32).astype(U32) * U32(AY) + i[2].astype(np.int32).astype(U32) * U32(AZ) + U32((seed * 15485863 + 77) & 0xFFFFFFFF)
    a, b, own = np.full(f[0].shape, 9., F32), np.full(f[0].shape, 9., F32), np.zeros(f[0].shape, U32); low = F32(.5 - jitter / 2); k = F32(jitter / 1023)
    for dz in (0, -1, 1):
        for dy in (0, -1, 1):
            for dx in (0, -1, 1):
                m = _stir(h + U32((dx * AX + dy * AY + dz * AZ) & 0xFFFFFFFF)); x = (m & U32(1023)).astype(F32) * k + low + F32(dx) - f[0]; y = ((m >> U32(10)) & U32(1023)).astype(F32) * k + low + F32(dy) - f[1]; z = ((m >> U32(20)) & U32(1023)).astype(F32) * k + low + F32(dz) - f[2]; d = x * x + y * y + z * z; near = d < a
                if second: b = np.where(near, a, np.minimum(b, d))
                a = np.where(near, d, a); own = np.where(near, m, own)
    own = _stir(own ^ U32(0x5BD1E995)); return np.sqrt(a) * big, np.sqrt(b) * big if second else None, (own & U32(65535)).astype(F32) / 65535, (own >> U32(16)).astype(F32) / 65535

# ---------------------------------------------------------------- pictures of a body
def drawn(uv, values, size):
    """Triangles in a square picture: uv = triangles x 3 x 2 (0..1), values = triangles x 3 x channels. Gives the picture and where it is covered. Row 0 is at the bottom."""
    q = uv * size - .5; lo, hi = np.ceil(q.min(1) - 1e-3).astype(int).clip(0), np.floor(q.max(1) + 1e-3).astype(int).clip(max=size - 1); w = hi - lo + 1; far = w.max(1); a, b, c = q[:, 0], q[:, 1], q[:, 2]; e, f = b - a, c - a; d = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; fine = (w > 0).all(1) & (np.abs(d) > 1e-9); out, on, k, least = np.zeros((size * size, values.shape[2]), F32), np.zeros(size * size, bool), 1, 0
    while least < size:
        pick = np.flatnonzero(fine & (far <= k) & (far > least)); step = max(1, 3000000 // (k * k)); gx, gy = (g.ravel() for g in np.meshgrid(np.arange(k), np.arange(k)))
        for s in range(0, len(pick), step):
            t = pick[s:s + step]; x, y = lo[t, :1] + gx, lo[t, 1:] + gy; dx, dy = x - a[t, :1], y - a[t, 1:]; w1, w2 = (dx * f[t, 1:] - f[t, :1] * dy) / d[t, None], (e[t, :1] * dy - dx * e[t, 1:]) / d[t, None]; w0 = 1 - w1 - w2; ok = (np.minimum(np.minimum(w0, w1), w2) > -2e-3) & (x < size) & (y < size); r, j = np.nonzero(ok); v = values[t[r]]; at = y[r, j] * size + x[r, j]; out[at] = v[:, 0] * w0[r, j, None] + v[:, 1] * w1[r, j, None] + v[:, 2] * w2[r, j, None]; on[at] = True
        least, k = k, k * 2
    return out.reshape(size, size, -1), on.reshape(size, size)
def filled(a, on):
    """Carries the values beyond the edges of the pieces, so that no pixel outside shows at a seam."""
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); from bake import fill; return fill(a, on[..., None])
class Chart:
    """One picture of a body. Knows for every pixel the place on the skin (millimetres), how far a step across and up the picture goes there, and what else is given for the corners. The maps are small and are read smoothly."""
    def __init__(c, tri, uv, place, normal, more=None, size=2048):
        """tri = triangles (corners of the picture), uv = corners x 2, place and normal = corners x 3 in millimetres, more = {name: number for every corner}."""
        A, B, C = (tri[:, k] for k in range(3)); du1, du2 = uv[B] - uv[A], uv[C] - uv[A]; e1, e2 = place[B] - place[A], place[C] - place[A]; d = du1[:, 0] * du2[:, 1] - du1[:, 1] * du2[:, 0]; d = np.where(np.abs(d) < 1e-14, 1e-14, d); pu, pv = (e1 * du2[:, 1:] - e2 * du1[:, 1:]) / d[:, None], (e2 * du1[:, :1] - e1 * du2[:, :1]) / d[:, None]; big = np.linalg.norm(np.cross(e1, e2), axis=1)[:, None]; U, V, W = np.zeros_like(place), np.zeros_like(place), np.zeros((len(place), 1))
        for k in range(3): np.add.at(U, tri[:, k], pu * big); np.add.at(V, tri[:, k], pv * big); np.add.at(W, tri[:, k], big)
        U, V = U / np.maximum(W, 1e-12), V / np.maximum(W, 1e-12); n = unit(normal); t = U - n * (U * n).sum(1, keepdims=True); a = np.linalg.norm(t, axis=1); t = t / np.maximum(a, 1e-9)[:, None]; b = V - n * (V * n).sum(1, keepdims=True); s = (b * t).sum(1); r = np.linalg.norm(b - t * s[:, None], axis=1); more = more or {}; c.names = ["x", "y", "z", "a", "s", "r", *more]
        val = np.column_stack([place, np.maximum(a, 1.), s, np.maximum(r, 1.), *more.values()]).astype(F32); m, c.on = drawn(uv[tri], val[tri], size); c.map, c.size = filled(m, c.on), size
    def rows(c, size, r0, r1, pad=0):
        """The maps at the pixels of rows r0 to r1 of a picture of that size, as {name: array}, with `pad` more pixels around."""
        k = c.size / size; ty, tx = ((np.arange(r0 - pad, r1 + pad) + .5) * k - .5).clip(0, c.size - 1.001), ((np.arange(-pad, size + pad) + .5) * k - .5).clip(0, c.size - 1.001); j, i = np.floor(ty).astype(int), np.floor(tx).astype(int); g, f = (ty - j).astype(F32)[:, None], (tx - i).astype(F32)[None]; out = {}
        for n, name in enumerate(c.names): m = c.map[..., n]; t = m[j] * (1 - g) + m[j + 1] * g; out[name] = t[:, i] * (1 - f) + t[:, i + 1] * f
        out["u"], out["v"] = np.broadcast_to((((np.arange(-pad, size + pad) + .5) / size).astype(F32))[None], (len(ty), len(tx))), np.broadcast_to((((np.arange(r0 - pad, r1 + pad) + .5) / size).astype(F32))[:, None], (len(ty), len(tx))); return out
    def tilt(c, h, w, size):
        """Normals from heights in millimetres. h and w have one more pixel on every side than the result."""
        cut = (slice(1, -1), slice(1, -1)); hu, hv = (h[1:-1, 2:] - h[1:-1, :-2]) * F32(size / 2), (h[2:, 1:-1] - h[:-2, 1:-1]) * F32(size / 2); gx = hu / w["a"][cut]; gy = (hv - gx * w["s"][cut]) / w["r"][cut]; k = 1 / np.sqrt(1 + gx * gx + gy * gy); return np.dstack([-gx * k, -gy * k, k])
def by_rows(size, f, step=64):
    """Runs f(r0, r1) for all rows of a picture on all processors and puts the strips together."""
    parts = [(a, min(a + step, size)) for a in range(0, size, step)]; first = f(*parts[0]); out = [np.empty((size, *a.shape[1:]), a.dtype) for a in first]
    def one(p):
        for o, a in zip(out, first if p == parts[0] else f(*p)): o[p[0]:p[1]] = a
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, parts))
    return out
def sampled(m, size, r0, r1, pad=0):
    """A coarser square picture at the pixels of rows r0 to r1 of a larger one."""
    n = len(m); k = n / size; ty, tx = ((np.arange(r0 - pad, r1 + pad) + .5) * k - .5).clip(0, n - 1.001), ((np.arange(-pad, size + pad) + .5) * k - .5).clip(0, n - 1.001); j, i = np.floor(ty).astype(int), np.floor(tx).astype(int); g, f = (ty - j).astype(F32), (tx - i).astype(F32); e = (slice(None), None) + (None,) * (m.ndim - 2); t = m[j] * (1 - g)[e] + m[j + 1] * g[e]; e = (None, slice(None)) + (None,) * (m.ndim - 2); return t[:, i] * (1 - f)[e] + t[:, i + 1] * f[e]

# ---------------------------------------------------------------- drawn lines and shapes, in the plane of a picture
def curve(points, n=60, closed=False):
    """A smooth line through the points (Catmull-Rom)."""
    p = np.asarray(points, float); p = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); m = len(p) - 3; t = np.linspace(0, m - 1e-9, n); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
def to_line(U, V, line, reach):
    """Distance from every pixel to a line of points, and how far along the line (0..1) the nearest place is. Further away than `reach` it only says so."""
    a, b = line[:-1], line[1:]; e = b - a; l2 = np.maximum((e * e).sum(1), 1e-18); long = np.r_[0, np.cumsum(np.sqrt(l2))]; d, s = np.full(U.shape, 9., F32), np.zeros(U.shape, F32); near = (U > line[:, 0].min() - reach) & (U < line[:, 0].max() + reach) & (V > line[:, 1].min() - reach) & (V < line[:, 1].max() + reach)
    if not near.any(): return d, s
    u, v = U[near], V[near]; best, at = np.full(u.shape, 81., F32), np.zeros(u.shape, F32)
    for k in range(len(a)): t = np.clip(((u - a[k, 0]) * e[k, 0] + (v - a[k, 1]) * e[k, 1]) / l2[k], 0, 1); q = (u - a[k, 0] - t * e[k, 0]) ** 2 + (v - a[k, 1] - t * e[k, 1]) ** 2; m = q < best; best = np.where(m, q, best); at = np.where(m, (long[k] + t * (long[k + 1] - long[k])) / long[-1], at)
    d[near], s[near] = np.sqrt(best), at; return d, s
def inside(U, V, loop):
    """Is the pixel inside the closed line?"""
    out = np.zeros(U.shape, bool); a, b = loop, np.roll(loop, -1, 0); near = (U > loop[:, 0].min()) & (U < loop[:, 0].max()) & (V > loop[:, 1].min()) & (V < loop[:, 1].max()); u, v = U[near], V[near]; r = np.zeros(u.shape, bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: r ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
    out[near] = r; return out
def dyed(tone, melanin, blood):
    """The colour of the skin `tone` (linear) with more or less of the two dyes. Gives linear light."""
    return np.exp(-(-np.log(np.maximum(tone, 1e-4)) + melanin[..., None] * MELANIN + blood[..., None] * BLOOD)).astype(F32)
