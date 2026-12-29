"""Ground as a simulation. Heights, stones, cracks, mud, and water are functions of the place, so the shape and the pictures of every size come from the same ground.
Blender coordinates in metres: x = across, y = along, z = up. Everything repeats along y, so that pieces join end to end.
DETAIL=0 is the hero model, 1 the normal one, 2 and 3 are the lighter versions."""
import bmesh, bpy, math, os, sys, tempfile, zlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from solid import LEVEL, Piece, bag, pick, unit
TMP = tempfile.mkdtemp(); F32 = np.float32
def hexa(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)
def ss(x, a, b): """0 at a, 1 at b, smooth between; a may be larger than b."""; t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, f):
    """From a (f = 0) to b (f = 1), both colours or both maps. Only colours need one more axis on f: with maps it would make width x height x height numbers."""
    f = f[..., None] if np.ndim(f) == 2 and max(np.ndim(a), np.ndim(b)) in (1, 3) else f; return a + (b - a) * f

# ---------------------------------------------------------------- places
class Plan:
    """A rectangle of ground around the origin, wide x long metres. Everything repeats along y, and with tile = True also along x."""
    tile = False
    def __init__(s, wide, long): s.wide, s.long, s.memo = wide, long, {}
    def random(s, key, shape, flat=False):
        k = (key, shape, flat)
        if k not in s.memo: r = np.random.default_rng([zlib.crc32(str(key).encode()), *shape]); s.memo[k] = (r.random(shape, F32) if flat else r.standard_normal(shape, F32))
        return s.memo[k]
    def paint(s, px, f, rows=192):
        """Runs f(window) in strips on all processors and puts the strips together. px = pixels per metre. The sides of the picture become multiples of 8, so that it can be halved three times."""
        W = round(s.wide * px); px = max(8, round(W / 8) * 8) / s.wide if HERO and W % 8 else px; H = round(s.long * px)
        if HERO and H % 8: return [stretched(a, round(H / 8) * 8) for a in s.paint_(px, f, rows)]
        return s.paint_(px, f, rows)
    def paint_(s, px, f, rows):
        H = round(s.long * px); parts = [(a, min(a + rows, H)) for a in range(0, H, rows)]
        with ThreadPoolExecutor(int(os.environ.get("THREADS", os.cpu_count()))) as ex: out = list(ex.map(lambda r: f(Window(s, px, *r)), parts))
        return [np.concatenate(a) for a in zip(*out)]
def stretched(a, n):
    """A picture that repeats along its rows, with n rows."""
    H = len(a); t = (np.arange(n) + .5) * H / n - .5; j = np.floor(t).astype(int); k = (t - j).astype(F32).reshape(-1, *[1] * (a.ndim - 1)); return a[j % H] * (1 - k) + a[(j + 1) % H] * k
def along_wall(plan, px, f):
    """A picture for a wall that is plan.long metres long and plan.wide metres high. Only y repeats in a plan, so the wall is painted lying down and turned here."""
    c, n, ro = plan.paint(px, f); return c.swapaxes(0, 1), n.swapaxes(0, 1)[..., [1, 0, 2]], ro.swapaxes(0, 1)
def spline(t): i = np.floor(t); f = (t - i).astype(F32); g = 1 - f; return i.astype(int) - 1, (g ** 3 / 6, (3 * f ** 3 - 6 * f * f + 4) / 6, (3 * g ** 3 - 6 * g * g + 4) / 6, f ** 3 / 6)
class Window:
    """Rows r0 to r1 of a picture of the plan, with `pad` more pixels on every side."""
    def __init__(w, plan, px, r0=0, r1=None, pad=1): w.plan, w.px, w.pad = plan, px, pad; W, H = round(plan.wide * px), round(plan.long * px); w.x = ((np.arange(-pad, W + pad) + .5) / px - plan.wide / 2).astype(F32); w.y = ((np.arange(r0 - pad, (H if r1 is None else r1) + pad) + .5) / px - plan.long / 2).astype(F32)
    X = property(lambda w: np.broadcast_to(w.x[None], (len(w.y), len(w.x)))); Y = property(lambda w: np.broadcast_to(w.y[:, None], (len(w.y), len(w.x))))
    def noise(w, scale, seed, octaves=3, rough=.5, along=1.):
        """Smooth noise, about -1..1, that changes over `scale` metres (along y: scale x along). What is finer than a pixel is left out."""
        out, amp, all_ = np.zeros((len(w.y), len(w.x)), F32), 1., 0.
        for o in range(octaves):
            sx = scale * .5 ** o; all_ += amp * amp
            if sx * w.px > 1.3:
                sy = sx * along; ny = max(1, round(w.plan.long / sy)); tile = w.plan.tile; nx = max(1, round(w.plan.wide / sx)) if tile else int(math.ceil(w.plan.wide / sx)) + 6; L = w.plan.random(seed * 131 + o, (ny, nx)); j, b = spline((w.y / w.plan.long + .5) * ny + 8 * ny); i, a = spline((w.x / w.plan.wide + .5) * nx + 8 * nx if tile else (w.x + w.plan.wide / 2) / sx + 2); i = i % nx if tile else np.clip(i, 0, nx - 4)
                t = sum(L[(j + k) % ny] * b[k][:, None] for k in range(4)); out += sum(t[:, (i + k) % nx if tile else i + k] * a[k][None] for k in range(4)) * F32(amp)
            amp *= rough
        return out * F32(1.04 / math.sqrt(all_))
    def at(w, a, px):
        """A coarse map of the plan at the pixels of this window."""
        H, W = a.shape[:2]; ty, tx = (w.y + w.plan.long / 2) * px - .5, np.clip((w.x + w.plan.wide / 2) * px - .5, 0, W - 1.001); j, i = np.floor(ty).astype(int), np.floor(tx).astype(int); g, f = (ty - j).astype(F32)[:, None], (tx - i).astype(F32)[None]; t = a[j % H].astype(F32) * (1 - g) + a[(j + 1) % H].astype(F32) * g; return t[:, i] * (1 - f) + t[:, i + 1] * f
    def cells(w, size, seed, numbers=2, jitter=.92, warp=None):
        """The nearest of many scattered points, one in every square of `size` metres: vector to it (x, y), distance, and random numbers of that point."""
        ny = max(3, round(w.plan.long / size)); sy = w.plan.long / ny; nx = int(math.ceil(w.plan.wide / size)) + 6; R = w.plan.random(("cells", seed), (2 + numbers, ny, nx), True); u, v = (w.x + w.plan.wide / 2) / size + 2.5, (w.y / w.plan.long + .5) * ny + 4 * ny; u, v = np.broadcast_to(u[None], (len(v), len(u))), np.broadcast_to(v[:, None], (len(v), len(u)))
        if warp: u, v = u + warp[0] / size, v + warp[1] / sy
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = (u - i).astype(F32), (v - j).astype(F32); best = np.full(fu.shape, 9e9, F32); bx, by, n = np.zeros_like(best), np.zeros_like(best), np.zeros(best.shape, np.int32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                q = ((j + dj) % ny) * nx + np.clip(i + di, 0, nx - 1); dx, dy = (di + .5 - jitter / 2 + jitter * R[0].ravel()[q] - fu) * F32(size), (dj + .5 - jitter / 2 + jitter * R[1].ravel()[q] - fv) * F32(sy); d = dx * dx + dy * dy; k = d < best; best = np.where(k, d, best); bx, by, n = np.where(k, dx, bx), np.where(k, dy, by), np.where(k, q, n)
        return bx, by, np.sqrt(best), [R[2 + m].ravel()[n] for m in range(numbers)]
    def plates(w, size, seed, along=1., jitter=.85, warp=None):
        """Plates like those of bark or dry mud, `along` times as long as wide: how far the crack is (0 = in it, about 1 = middle), and a random number for every plate. Needs a plan with tile = True."""
        nx, ny = max(3, round(w.plan.wide / size)), max(3, round(w.plan.long / size / along)); R = w.plan.random(("plates", seed), (3, ny, nx), True); u, v = np.broadcast_arrays(((w.x / w.plan.wide + .5) * nx + 4 * nx)[None], ((w.y / w.plan.long + .5) * ny + 4 * ny)[:, None])
        if warp: u, v = u + warp[0] / size, v + warp[1] / size / along
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = (u - i).astype(F32), (v - j).astype(F32); a, b, n = np.full(fu.shape, 9e9, F32), np.full(fu.shape, 9e9, F32), np.zeros(fu.shape, np.int32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1): q = ((j + dj) % ny) * nx + (i + di) % nx; d = np.hypot(di + .5 - jitter / 2 + jitter * R[0].ravel()[q] - fu, dj + .5 - jitter / 2 + jitter * R[1].ravel()[q] - fv); k = d < a; b = np.where(k, a, np.minimum(b, d)); a = np.where(k, d, a); n = np.where(k, q, n)
        return b - a, R[2].ravel()[n]
    def mosaic(w, size, seed, status, warp=None, jitter=.85):
        """Plates of a cracked surface: distance to the nearest crack, distance to the nearest plate of another kind (negative on plates where status is False), number and middle of the plate. status(x, y) tells the kind of a plate from its middle."""
        ny = max(3, round(w.plan.long / size)); sy = w.plan.long / ny; nx = int(math.ceil(w.plan.wide / size)) + 6; R = w.plan.random(("cells", seed), (2, ny, nx), True); J, I = np.mgrid[0:ny, 0:nx]; cx, cy = (I - 2.5 + .5 - jitter / 2 + jitter * R[0]) * size - w.plan.wide / 2, (J + .5 - jitter / 2 + jitter * R[1]) * sy - w.plan.long / 2; kind = np.asarray(status(cx, cy)).ravel()
        u, v = np.broadcast_to(((w.x + w.plan.wide / 2) / size + 2.5)[None], (len(w.y), len(w.x))), np.broadcast_to(((w.y / w.plan.long + .5) * ny + 4 * ny)[:, None], (len(w.y), len(w.x)))
        if warp: u, v = u + warp[0] / size, v + warp[1] / sy
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = (u - i).astype(F32), (v - j).astype(F32); best = np.full(fu.shape, 9e9, F32); ax, ay, n = np.zeros_like(best), np.zeros_like(best), np.zeros(best.shape, np.int32)
        def point(di, dj): q = ((j + dj) % ny) * nx + np.clip(i + di, 0, nx - 1); return q, (di + .5 - jitter / 2 + jitter * R[0].ravel()[q] - fu) * F32(size), (dj + .5 - jitter / 2 + jitter * R[1].ravel()[q] - fv) * F32(sy)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1): q, dx, dy = point(di, dj); d = dx * dx + dy * dy; k = d < best; best = np.where(k, d, best); ax, ay, n = np.where(k, dx, ax), np.where(k, dy, ay), np.where(k, q, n)
        edge, other = np.full_like(best, 9.), np.full_like(best, size * 2)
        for dj in (-2, -1, 0, 1, 2):
            for di in (-2, -1, 0, 1, 2):
                q, dx, dy = point(di, dj); lx, ly = dx - ax, dy - ay; l = np.sqrt(lx * lx + ly * ly); same = l < 1e-6; e = np.where(same, 9., ((ax + dx) * lx + (ay + dy) * ly) / np.maximum(2 * l, 1e-9)); edge = np.minimum(edge, e); other = np.where(~same & (kind[q] != kind[n]), np.minimum(other, e), other)
        return edge, np.where(kind[n], other, -other), n, cx.ravel()[n], cy.ravel()[n]
    def splits(w, size, seed, warp, turn=.20, uneven=.36):
        """Plates of a slab that broke along nearly straight lines, one crack after the other: distance to the nearest crack, and a random number for every plate."""
        q = np.random.default_rng([seed, 77]); a, b = w.plan.wide / 2, w.plan.long / 2; u, v = (w.X + warp[0]).ravel(), (w.Y + warp[1]).ravel(); far, num = np.full(u.size, 9., F32), np.zeros(u.size, F32); todo = [(np.arange(u.size), np.array([(-a, -b), (a, -b), (a, b), (-a, b)], float))]
        def half(g, s): out = []; [out.extend(([g[i]] if s[i] >= 0 else []) + ([g[i] + (g[j] - g[i]) * s[i] / (s[i] - s[j])] if s[i] * s[j] < 0 else [])) for i, j in zip(range(len(g)), np.roll(np.arange(len(g)), -1))]; return np.array(out)
        while todo:
            k, g = todo.pop(); x, y = g.T; e = np.roll(g, -1, 0) - g; l = np.hypot(*e.T); i = int(l.argmax())
            if .5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)) < size ** 2 * q.uniform(.5, 1.7): num[k] = q.random(); continue
            p = g[i] + e[i] * (.5 + q.uniform(-.5, .5) * uneven); t = math.atan2(e[i, 1], e[i, 0]) + q.normal(0, turn); m = np.array([math.cos(t), math.sin(t)]); s = (u[k] - p[0]) * m[0] + (v[k] - p[1]) * m[1]; far[k] = np.minimum(far[k], np.abs(s)); c = (g - p) @ m; todo += [(k[s >= 0], half(g, c)), (k[s < 0], half(g, -c))]
        return far.reshape(w.X.shape), num.reshape(w.X.shape)
    def stones(w, size, seed, share, flat=.62, round_=False, pile=0.):
        """Loose stones, at most one in every square of `size`: (height, share of the pixel that is stone, two random numbers). share = how many of the squares have one, a number or a map."""
        x, y, d, (a, b, c, e) = w.cells(size, seed, 4, .80); r = size * (.25 + .24 * a); t = b * 6.283; p, q = x * np.cos(t) + y * np.sin(t), (y * np.cos(t) - x * np.sin(t)) * (1.05 + .55 * c)
        k = (np.sqrt(p * p + q * q) if round_ else np.maximum(np.maximum(np.abs(p), np.abs(q)), np.maximum(np.abs(p * .62 + q * .78), np.abs(p * .68 - q * .73)) * .96)) / r; there = e < share; dome = np.sqrt(np.maximum(1 - k * k, 0)) if round_ else np.minimum(np.maximum(1 - k, 0) * 2.3, 1.) ** .6 * (1 + .25 * (x * np.cos(t * 3) + y * np.sin(t * 3)) / r); return np.where(there, dome * r * flat + pile * c * size * (k < 1), 0), ss(k, 1., 1 - 1.6 / (w.px * r + 1.6)) * there, b, c

# ---------------------------------------------------------------- maps in one piece, about 5 mm fine
def blur(a, n):
    """Box blur of n pixels, twice; repeats along y."""
    n = max(1, int(n)) | 1
    for _ in range(2):
        for ax in (0, 1): p = np.pad(a, [(n // 2 + 1, n // 2) if i == ax else (0, 0) for i in (0, 1)], mode="wrap" if ax == 0 else "edge").astype(np.float64).cumsum(ax); a = ((p[n:] - p[:-n]) if ax == 0 else (p[:, n:] - p[:, :-n])) / n
    return a.astype(F32)
def shade_map(h, px, reach=(.03, .12, .4)):
    """How open each place of a height map lies: 1 on the flat, less in holes and under walls."""
    out = np.ones_like(h)
    for r in reach: out *= 1 - .55 * np.clip((blur(h, r * px) - h) / r * 1.7, 0, 1)
    return out
def pieces(on):
    """Number of the connected piece of every pixel, 0 where there is none."""
    n = np.where(on, np.arange(1, on.size + 1).reshape(on.shape), 0)
    while True:
        old = n
        for ax in (0, 1):
            for back in (False, True): n = _sweep(n, on, ax, back)
        if (n == old).all(): return n
def _sweep(n, on, ax, back):
    a, o = (n if ax else n.T), (on if ax else on.T); a, o = (a[:, ::-1], o[:, ::-1]) if back else (a, o); big = a.max() + 1; runs = np.cumsum(~o, 1) + np.arange(len(a))[:, None] * (a.shape[1] + 1); key = np.where(o, a, 0) + runs.astype(np.int64) * big; m = np.maximum.accumulate(key, 1) - runs * big; out = np.where(o, m, 0); out = out[:, ::-1] if back else out; return out if ax else out.T
def outlines(f, px, plan, tol, least=0.):
    """The lines around f > 0, in metres, with the inside on the left. They close along the border of the plan."""
    H, W = f.shape; g = np.full((H + 2, W + 2), -1e-4, F32); g[1:-1, 1:-1] = np.where(np.abs(f) < 1e-7, 1e-7, f); H, W = g.shape; on = g > 0; code = on[:-1, :-1] * 1 + on[:-1, 1:] * 2 + on[1:, 1:] * 4 + on[1:, :-1] * 8; hor, ver = (lambda j, i: j * W + i), (lambda j, i: H * W + j * W + i); after = np.full(2 * H * W, -1, np.int64)
    sides = dict(b=lambda j, i: hor(j, i), r=lambda j, i: ver(j, i + 1), t=lambda j, i: hor(j + 1, i), l=lambda j, i: ver(j, i))
    for c, segs in {1: ["bl"], 2: ["rb"], 3: ["rl"], 4: ["tr"], 5: ["bl", "tr"], 6: ["tb"], 7: ["tl"], 8: ["lt"], 9: ["bt"], 10: ["rb", "lt"], 11: ["rt"], 12: ["lr"], 13: ["br"], 14: ["lb"]}.items():
        j, i = np.nonzero(code == c)
        for a, b in segs: after[sides[a](j, i)] = sides[b](j, i)
    start = np.flatnonzero(after >= 0); nxt = after.tolist(); seen = np.zeros(len(after), bool); loops = []
    for s in start.tolist():
        if seen[s]: continue
        loop, k = [], s
        while not seen[k]: seen[k] = True; loop.append(k); k = nxt[k]
        k = np.array(loop); v = k >= H * W; k = np.where(v, k - H * W, k); j, i = k // W, k % W; a = g[j, i]; b = np.where(v, g[np.minimum(j + 1, H - 1), i], g[j, np.minimum(i + 1, W - 1)]); t = a / (a - b); P = np.stack([i + np.where(v, 0, t), j + np.where(v, t, 0)], 1); P = (P - .5) / px - (plan.wide / 2, plan.long / 2); P, must = cornered(np.clip(P, (-plan.wide / 2, -plan.long / 2), (plan.wide / 2, plan.long / 2)), plan); size = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
        if abs(size) > least: loops.append(sparse(P, tol, must))
    return [l for l in loops if len(l) > 2]
def cornered(P, plan):
    """A closed line that runs along the sides of the plan gets the exact corners of the plan. Also tells which points have to stay: these corners, and where the line meets a side."""
    on = np.abs(np.abs(P) - (plan.wide / 2, plan.long / 2)) < 1e-6; next_, Q = np.roll(on, -1, 0), np.roll(P, -1, 0); one, two = on[:, 0] & ~on[:, 1] & next_[:, 1] & ~next_[:, 0], on[:, 1] & ~on[:, 0] & next_[:, 0] & ~next_[:, 1]; at = np.flatnonzero(one | two); new = np.where(one[at, None], np.c_[P[at, 0], Q[at, 1]], np.c_[Q[at, 0], P[at, 1]]); P = np.insert(P, at + 1, new, 0)
    on = np.abs(np.abs(P) - (plan.wide / 2, plan.long / 2)) < 1e-6; side = on.any(1); return P, on.all(1) | (side & ~(np.roll(side, 1) & np.roll(side, -1)))
def divided(P, plan, step):
    """More points where a closed line runs along a side of the plan, at the same places on opposite sides: there it can follow the heights, and two pieces still join."""
    out = []
    for p, q in zip(P, np.roll(P, -1, 0)):
        out.append(p[None])
        for k, half in enumerate((plan.wide / 2, plan.long / 2)):
            if abs(abs(p[k]) - half) > 1e-6 or abs(p[k] - q[k]) > 1e-6: continue
            a, b = p[1 - k], q[1 - k]; t = np.arange(math.ceil(min(a, b) / step), math.floor(max(a, b) / step) + 1) * step; t = t[(t > min(a, b) + step * .3) & (t < max(a, b) - step * .3)]; t = t if b > a else t[::-1]; new = np.full((len(t), 2), p[k]); new[:, 1 - k] = t; out.append(new)
    return np.concatenate(out)
def sparse(P, tol, must=None):
    """Leaves out points of a closed line that lie within tol of what is left. The points in `must` stay."""
    k = np.flatnonzero(must) if must is not None else (); n = len(P)
    if len(k) > 1: P = np.roll(P, -k[0], 0); k = np.r_[k - k[0], n]
    else: k = np.array([0, int(np.argmax(((P - P[0]) ** 2).sum(1))), n])
    keep = np.zeros(n + 1, bool); keep[k] = True; Q = np.r_[P, P[:1]]; todo = list(zip(k[:-1].tolist(), k[1:].tolist()))
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        d = Q[b] - Q[a]; l = np.hypot(*d); q = Q[a + 1:b] - Q[a]; e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / l if l > 1e-9 else np.hypot(q[:, 0], q[:, 1]); k = int(e.argmax())
        if e[k] > tol: keep[a + 1 + k] = True; todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return P[keep[:-1]]

# ---------------------------------------------------------------- shapes
def look(a, px, plan, P):
    """Values of a map at places P (n x 2)."""
    H, W = a.shape; x, y = np.clip((P[:, 0] + plan.wide / 2) * px - .5, 0, W - 1.001), np.clip((P[:, 1] + plan.long / 2) * px - .5, 0, H - 1.001); i, j = x.astype(int), y.astype(int); f, g = x - i, y - j; return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
def triangles_of(loops, more):
    """Triangles between lines and loose points: (places, triangles, how many of the places lie on the lines)."""
    P = np.vstack([*loops, more]) if len(more) else np.vstack(loops); E, k = [], 0
    for g in loops: E += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]; k += len(g)
    size = np.abs(P).max(); v, lines, F, _, known, *_ = delaunay_2d_cdt([Vector(p) for p in (P / size).tolist()], E, [], 0, 1e-8); V = np.array([tuple(p) for p in v]) * size; T = np.array([f for f in F if len(f) == 3], int); a = V[T]; turn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) < 0; T[turn] = T[turn][:, ::-1]; T = T[inside(T, len(V), [e for e, k in zip(lines, known) if k])] if loops else T; a = V[T]; return V, T[np.abs(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])) > 2e-8]  # three points on one line would stand upright as soon as they get their heights
def inside(T, n, E):
    """Which triangles lie inside the lines: from the outside in, every line that is crossed changes the side."""
    key = lambda a, b: np.minimum(a, b).astype(np.int64) * n + np.maximum(a, b); e = np.array(E); line = np.unique(key(e[:, 0], e[:, 1])); k = key(T.ravel(), np.roll(T, -1, 1).ravel()); who = np.repeat(np.arange(len(T)), 3); o = np.argsort(k, kind="stable"); k, who = k[o], who[o]; two = np.flatnonzero(k[1:] == k[:-1]); a, b = who[two], who[two + 1]; wall = np.isin(k[two], line); lab = np.arange(len(T)); x, y = a[~wall], b[~wall]
    while True:
        old = lab; lab = lab.copy(); q = np.minimum(old[x], old[y]); np.minimum.at(lab, old[x], q); np.minimum.at(lab, old[y], q); lab = lab[lab]; lab = lab[lab]
        if (lab == old).all(): break
    alone = np.r_[True, k[1:] != k[:-1]] & np.r_[k[1:] != k[:-1], True]; side = {int(l): bool(np.isin(kk, line)) for l, kk in zip(lab[who[alone]], k[alone])}; near = {}
    for p, q in set(zip(lab[a[wall]].tolist(), lab[b[wall]].tolist())): near.setdefault(p, set()).add(q); near.setdefault(q, set()).add(p)
    todo = list(side)
    while todo:
        p = todo.pop()
        for q in near.get(p, ()):
            if q not in side: side[q] = not side[p]; todo.append(q)
    return np.array([side.get(int(l), False) for l in np.unique(lab)])[np.searchsorted(np.unique(lab), lab)]
def relief(h, px, plan, tol, coarse=5, want=None):
    """Places where a height map needs points, so that no spot is further than tol from the surface between them. want = where it matters."""
    H, W = h.shape; n = 2 ** coarse; J, I = np.r_[np.arange(0, H - 1, n), H - 1], np.r_[np.arange(0, W - 1, n), W - 1]; P = {(int(j), int(i)) for j in J for i in I}; jj, ii = np.meshgrid(J[:-1], I[:-1], indexing="ij"); jj, ii = jj.ravel(), ii.ravel()
    while n > 1 and len(jj):
        m = n // 2; k = np.linspace(0, 1, 5); err = np.zeros(len(jj)); j2, i2 = np.minimum(jj + n, H - 1), np.minimum(ii + n, W - 1); care = np.zeros(len(jj), bool)
        for a in k:
            for b in k: y, x = np.round(jj + (j2 - jj) * a).astype(int), np.round(ii + (i2 - ii) * b).astype(int); err = np.maximum(err, np.abs(h[y, x] - ((h[jj, ii] * (1 - b) + h[jj, i2] * b) * (1 - a) + (h[j2, ii] * (1 - b) + h[j2, i2] * b) * a))); care |= want[y, x] if want is not None else True
        s = (err > tol) & care; jj, ii, j2, i2 = jj[s], ii[s], j2[s], i2[s]; jm, im = np.minimum(jj + m, H - 1), np.minimum(ii + m, W - 1)
        for y, x in ((jj, im), (jm, ii), (jm, im), (jm, i2), (j2, im)): P.update(zip(y.tolist(), x.tolist()))
        jj, ii = np.r_[jj, jj, jm, jm], np.r_[ii, im, ii, im]; ok = (jj < H - 1) & (ii < W - 1); jj, ii = jj[ok], ii[ok]; n = m
    q = np.array(sorted(P), float); at = lambda k, N, L: np.where(k <= 0, 0., np.where(k >= N - 1, L, (k + .5) / px)); return np.stack([at(q[:, 1], W, plan.wide) - plan.wide / 2, at(q[:, 0], H, plan.long) - plan.long / 2], 1)
def flat_uv(P, plan): return np.stack([P[..., 0] / plan.wide + .5, P[..., 1] / plan.long + .5], -1)
def piece(P, T, mat, N=None, U=None, smooth=40):
    """A piece from places in Blender coordinates and triangles. N and U: one for every place."""
    turn = lambda a: np.stack([-a[..., 1], a[..., 0], a[..., 2]], -1); return Piece(turn(np.asarray(P, float))[T], mat, None if N is None else turn(np.broadcast_to(N, np.shape(P)))[T], None if U is None else np.asarray(U)[T], smooth)
def walls(loop, rows, mat, scale=(4., .25), start=0.):
    """A broken edge along a closed line: rows = [points (n x 3)] from the top down. The picture runs along the line and down the wall."""
    G = np.array(rows, float); G = np.concatenate([G, G[:, :1]], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))] + start; d = np.cumsum(np.r_[np.zeros((1, G.shape[1])), np.linalg.norm(np.diff(G, axis=0), axis=2)], 0); U = np.stack([np.broadcast_to(l / scale[0], d.shape), 1 - d / scale[1]], -1)
    a = np.gradient(G, axis=0); b = np.roll(G[:, :-1], -1, 1) - np.roll(G[:, :-1], 1, 1); b = np.concatenate([b, b[:, :1]], 1); N = unit(np.cross(a, b)); n = G.shape[1]; I = np.arange(G.shape[0] * n).reshape(G.shape[:2]); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); return piece(G.reshape(-1, 3), np.concatenate([q[:, :3], q[:, [0, 2, 3]]]), mat, N.reshape(-1, 3), U.reshape(-1, 2))
def rock(seed, round_=0., points=14, squash=.72, finer=1):
    """A stone of about 1 m: a hull around random points; round_ > 0 for river stones. Returns (places, triangles)."""
    r = np.random.default_rng(seed); q = unit(r.normal(size=(points, 3))) * r.uniform(.80, 1., (points, 1)) * (.5, .40, .5 * squash); bm = bmesh.new(); [bm.verts.new(p) for p in q]; h = bmesh.ops.convex_hull(bm, input=bm.verts); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]
    for k in range(finer if round_ else 0): bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True); [bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=round_, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(3)]
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); V, T = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V / np.ptp(V, 0).max(), T
def strew(places, sizes, shapes, mat, seed=1, tiles=4, sink=.25, tilt=.5, smooth=25, metres=.12):
    """Copies of the shapes at the places (n x 3) in all directions. The picture of the material has tiles x tiles kinds of stone; each copy shows one of them."""
    r = np.random.default_rng(seed); out = []
    for k, (V, T) in enumerate(shapes):
        on = np.arange(len(places)) % len(shapes) == k; p, s = places[on], sizes[on]; n = len(p)
        if not n: continue
        a, b, c = r.uniform(0, 6.283, n), r.normal(0, tilt, n), r.normal(0, tilt, n); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c); R = np.stack([np.stack([ca * cb, ca * sb * sc - sa * cc, ca * sb * cc + sa * sc], -1), np.stack([sa * cb, sa * sb * sc + ca * cc, sa * sb * cc - ca * sc], -1), np.stack([-sb, cb * sc, cb * cc], -1)], 1); W = np.einsum("nij,vj->nvi", R, V) * s[:, None, None]; W[..., 2] -= W[..., 2].min(1)[:, None] + sink * s[:, None]; W += p[:, None]
        tri = W[:, T].reshape(-1, 3, 3); flat = V[T]; ax = np.abs(np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0])).argmax(1); two = np.where((ax == 0)[:, None, None], flat[..., [1, 2]], np.where((ax == 1)[:, None, None], flat[..., [0, 2]], flat[..., [0, 1]])); kind = r.integers(0, tiles, (n, 2)); u = np.clip(two[None] * (s / metres)[:, None, None, None], -.46, .46) + .5; U = (u + kind[:, None, None]) / tiles; turn = np.stack([-tri[..., 1], tri[..., 0], tri[..., 2]], -1); out.append(Piece(turn, mat, None, U.reshape(-1, 3, 2), smooth))
    return bag(*out) if out else Piece(np.zeros((0, 3, 3)), mat)

# ---------------------------------------------------------------- pictures
def lit(h, px):
    """Directions of a height map (padded by one pixel) as a normal map, -1..1."""
    gx, gy = (h[1:-1, 2:] - h[1:-1, :-2]) * px / 2, (h[2:, 1:-1] - h[:-2, 1:-1]) * px / 2; k = 1 / np.sqrt(1 + gx * gx + gy * gy); return np.dstack([-gx * k, -gy * k, k])
HERO, SHARP = os.environ.get("HERO"), int(os.environ.get("SHARP", 2)); FINER = max(1, SHARP // 2) if HERO else 1; PICTURES = [{} for _ in range(max(1, min(4, SHARP.bit_length())))]  # HERO = folder for the hero files; its pictures are kept here in up to four sizes, the largest first
def in_sizes(name, a, alpha):
    """Writes a picture of the hero in all sizes and gives back a tiny stand-in for the export. tools/hero/pack.py puts the real ones into the finished files."""
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); from pack import half, srgb, write
    kind = name.rsplit("_", 1)[1]; a = np.clip(np.asarray(a, F32), 0, 1); q = 0 if alpha else 95 if kind == "orm" else 97; r = np.random.default_rng(1)
    if kind == "color": a[..., :3] = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4)  # light is averaged, not colour codes
    for k, files in enumerate(PICTURES):
        if k and min(a.shape[:2]) >= 128: a = half(a)
        if kind == "color": b = np.dstack([srgb(a[..., :3]), a[..., 3:]])
        elif kind == "normal": b = a * 2 - 1; b /= np.maximum(np.linalg.norm(b, axis=2, keepdims=True), 1e-6); b = b * .5 + .5 + (r.random(b.shape, F32) - r.random(b.shape, F32)) * F32(.5 / 255)  # noise hides the steps of 8 bits on still water
        else: b = a
        files[name] = write(f"{TMP}/{name}_{k}", b, q)
    return np.full((4, 4, a.shape[2]), .5, F32)
def save(name, a, alpha=False):
    a = in_sizes(name, a, alpha) if HERO else a; h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=alpha); q = np.ones((h, w, 4), F32); q[..., :a.shape[2]] = np.clip(a, 0, 1); im.alpha_mode = "CHANNEL_PACKED" if alpha else "NONE"; im.pixels.foreach_set(q.ravel()); im.filepath_raw = f"{TMP}/{name}.{'png' if alpha else 'jpg'}"; im.file_format = "PNG" if alpha else "JPEG"; im.save(); return im
def skin(name, color, normal=None, orm=None, alpha=False, both=False, rough=.8, metal=0.):
    """A material from pictures: color (sRGB, maybe with alpha), normal -1..1, orm = (open sky, roughness, metal)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b, link = N.nodes["Principled BSDF"], N.links.new; m.use_backface_culling = not both
    def image(kind, a, data=True, alpha=False): im = save(f"{name}_{kind}", a, alpha); im.colorspace_settings.name = "Non-Color" if data else "sRGB"; t = N.nodes.new("ShaderNodeTexImage"); t.image = im; return t
    c = image("color", color, False, alpha); link(c.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if alpha: link(c.outputs[1], b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    if orm is not None: s = N.nodes.new("ShaderNodeSeparateColor"); link(image("orm", orm).outputs[0], s.inputs[0]); link(s.outputs[1], b.inputs["Roughness"]); link(s.outputs[2], b.inputs["Metallic"]); g = N.nodes.new("ShaderNodeGroup"); g.node_tree = occlusion(); link(s.outputs[0], g.inputs[0])
    if normal is not None: q = N.nodes.new("ShaderNodeNormalMap"); link(image("normal", normal * .5 + .5).outputs[0], q.inputs[1]); link(q.outputs[0], b.inputs["Normal"])
    return m
def occlusion():
    g = bpy.data.node_groups.get("glTF Material Output")
    if not g: g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); g.nodes.new("NodeGroupInput")
    return g
def caustics(px, n=15, strength=.5, seed=3):
    """The net of light that waves draw on the floor of a pool, repeating; about 1 on average. Rays from above are bent by the slope of the surface and counted where they arrive."""
    r = np.random.default_rng(seed); full, px = px, px // 2; g = (np.arange(px * 2) + .5) / (px * 2); X, Y = np.meshgrid(g, g); dx, dy = np.zeros_like(X), np.zeros_like(X)
    for _ in range(n * 2): k = r.integers(-n, n + 1, 2); w = math.hypot(*k); t = 2 * np.pi * (k[0] * X + k[1] * Y) + r.uniform(0, 6.283); a = r.uniform(.4, 1.) / max(w, 1) ** 1.6 if w >= 2 else 0.; dx += a * k[0] * np.cos(t); dy += a * k[1] * np.cos(t)
    f = .018 / max(dx.std(), 1e-9); H = np.histogram2d(((Y + f * dy) % 1).ravel(), ((X + f * dx) % 1).ravel(), bins=px, range=((0, 1), (0, 1)))[0] / 4; y, x = np.fft.fftfreq(px)[:, None], np.fft.rfftfreq(px)[None]; H = np.fft.irfft2(np.fft.rfft2(H) * np.exp(-(y * y + x * x) * (px / 260) ** 2 * 20), s=(px, px)); H = np.fft.irfft2(np.pad(np.fft.fftshift(np.fft.rfft2(H), 0), (((full - px) // 2,) * 2, (0, (full - px) // 2)))[np.fft.ifftshift(np.arange(full))], s=(full, full)) * (full / px) ** 2; return 1 + strength * (np.clip(H, 0, 4) ** .8 - np.mean(np.clip(H, 0, 4) ** .8))
def stone_tiles(name, colours, size=512, tiles=4, seed=5, rough=.85, wet=0.):
    """Pictures for loose stones: tiles x tiles kinds of stone, each about 12 cm wide."""
    size *= FINER; plan = Plan(.12 * tiles, .12 * tiles); r = np.random.default_rng(seed); C = np.array([hexa(colours[k % len(colours)]) * r.uniform(.8, 1.15) for k in r.permutation(tiles * tiles)], F32)
    def f(w): k = (np.clip(((w.y / plan.long + .5) * tiles).astype(int), 0, tiles - 1)[:, None] * tiles + np.clip(((w.x / plan.wide + .5) * tiles).astype(int), 0, tiles - 1)[None]); a, b, c = w.noise(.03, 1, 4, .6), w.noise(.004, 2, 3, .6), w.noise(.0015, 3, 2); v = np.where(np.abs(w.noise(.05, 7, 3)) < .05, .16, 0) * (k % 3 == 0); col = C[k] * (1 + .16 * a + .13 * b + .08 * c + v)[..., None]; h = (a * .0012 + b * .0005 + c * .0002); q = (slice(1, -1),) * 2; return col[q], lit(h, w.px), (rough + .08 * b)[q]
    c, n, ro = plan.paint(size / plan.wide, f); return skin(name, c * (1 - .45 * wet), n, np.dstack([np.ones_like(ro), ro * (1 - .7 * wet), 0 * ro]))
