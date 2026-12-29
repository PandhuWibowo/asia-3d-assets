"""Rain that carves a mountain. Every place sends its water to a lower neighbour; the more water passes, the deeper the bed, and slopes that are too steep slide down.
A map lies around the summit like a spider's web: rows = directions (they close into a circle), columns = distances that grow by the same factor, so that every cell is square, small near the summit and larger at the foot. On an ordinary grid the valleys of a cone would follow the grid; here they run straight down, as rain does. Only numpy, no Blender. The steps are implicit (Braun and Willett 2013), so that they may be long."""
import numpy as np
F32 = np.float32; AROUND = [(0, 1, 1.), (0, -1, 1.), (1, 0, 1.), (-1, 0, 1.), (1, 1, 2 ** .5), (-1, 1, 2 ** .5), (1, -1, 2 ** .5), (-1, -1, 2 ** .5)]
class Web:
    """n directions, from r0 to r1 metres from the summit."""
    def __init__(w, n, r0, r1): w.n, w.r0, w.r1, w.turn = n, r0, r1, 2 * np.pi / n; w.m = int(round(np.log(r1 / r0) / w.turn)); w.a = (np.arange(n) + .5) * w.turn; w.r = r0 * np.exp((np.arange(w.m) + .5) * w.turn); w.dx = (w.r * w.turn)[None]; w.A, w.R = np.meshgrid(w.a, w.r, indexing="ij"); w.X, w.Y = w.R * np.cos(w.A), w.R * np.sin(w.A)
    def finer(w): return Web(w.n * 2, w.r0, w.r1)
    def at(w, z, x, y):
        """Values of a map of this web at places x, y: smooth, also in its slopes."""
        n, m = z.shape; i = (np.arctan2(y, x) / w.turn - .5) % n; j = np.clip(np.log(np.maximum(np.hypot(x, y), w.r0) / w.r0) / w.turn - .5, 0, m - 1.001); (a, A), (b, B) = cubic(i), cubic(j); a = [(a + k) % n for k in range(4)]; b = [np.clip(b + k, 0, m - 1) for k in range(4)]; return sum(A[k] * sum(B[l] * z[a[k], b[l]] for l in range(4)) for k in range(4))
def cubic(t):
    i = np.floor(t); f = (t - i).astype(F32); g = 1 - f; return i.astype(np.int32) - 1, (g ** 3 / 6, (3 * f ** 3 - 6 * f * f + 4) / 6, (3 * g ** 3 - 6 * g * g + 4) / 6, f ** 3 / 6)
def beside(z, i, j):
    """The map moved so that every cell holds its neighbour at (i, j)."""
    if i: z = np.roll(z, -i, 0)
    return z if not j else np.concatenate([z[:, 1:], z[:, -1:]], 1) if j > 0 else np.concatenate([z[:, :1], z[:, :-1]], 1)
def doubled(z, m):
    """Twice as many cells in both directions, smooth between the old ones."""
    n, k = z.shape; (i, W), (j, V) = cubic((np.arange(n * 2) + .5) / 2 - .5), cubic(np.clip((np.arange(m) + .5) * k / m - .5, 0, k - 1)); a = sum(z[(i + d) % n] * W[d][:, None] for d in range(4)); return sum(a[:, np.clip(j + d, 0, k - 1)] * V[d][None] for d in range(4))
def drain(z, base, dx, q, loose=.5):
    """Where the water of every cell goes (the number of the next cell; at the foot of the mountain itself), how long that step is, and the cells sorted from the foot upwards in steps. The way across the corner of a cell is taken by chance as often as the slope asks for it (rho8), or all valleys would run in eight directions."""
    n, m = z.shape; best = np.zeros_like(z); own = np.arange(n * m, dtype=np.int32).reshape(n, m); to = own.copy(); long = np.broadcast_to(dx, z.shape).astype(z.dtype).copy(); u = q.random(z.shape, F32)
    for i, j, d in AROUND: s = (z - beside(z, i, j)) / (dx if d == 1 else dx * (d + loose * (u - .5))); on = s > best; best = np.where(on, s, best); to = np.where(on, beside(own, i, j), to); long = np.where(on, d * dx, long)
    to = np.where(base, own, to).ravel(); step = (to != own.ravel()).astype(np.int32); p = to
    while True:
        more = step + step[p]; p2 = p[p]
        if (p2 == p).all(): break
        step, p = more, p2
    order = np.argsort(step, kind="stable"); return to, long.ravel(), order, np.cumsum(np.bincount(step))
def filled(z, base, rounds=20, slope=2e-3):
    """Small pits without a way out get a floor, so that the water goes on."""
    for _ in range(rounds):
        low = np.min([beside(z, i, j) for i, j, _ in AROUND], 0); pit = (z <= low) & ~base
        if not pit.any(): break
        z = np.where(pit, low + slope, z)
    return z
def water(to, order, ends, rain):
    """How much water passes every cell, in square metres of ground above it: its own rain and all that comes from there."""
    a = rain.ravel().astype(np.float64).copy()
    for k in range(len(ends) - 1, 0, -1): c = order[ends[k - 1]:ends[k]]; np.add.at(a, to[c], a[c])
    return a
def slipped(z, dx, talus, base, part=.16):
    """What lies steeper than it can hold slides to the lower neighbours."""
    out = np.zeros_like(z); talus = np.broadcast_to(talus, z.shape); wide = np.broadcast_to(dx, z.shape)
    for i, j, d in AROUND: o = beside(z, i, j); out += (np.maximum(o - z - beside(talus, i, j) * d * dx, 0) - np.maximum(z - o - talus * d * dx, 0)) * part / d
    return np.where(base, z, z + out)
def carve(z, base, web, steps, rock, rate, q, creep=.8, power=.5, start=60., rain=1., slide=4):
    """Lets the rain work. rock(z) = (how well it resists, the steepest slope that holds, as a tangent) at these heights, rate = depth of a step, start = how many square metres of ground must lie above a place before water cuts a bed there, creep = how much the soil wanders (square metres per step). Gives (heights, water)."""
    z = z.astype(np.float64); dx = web.dx; rain = np.broadcast_to(np.asarray(rain) * dx * dx, z.shape); soft = np.clip(creep / dx ** 2, 0, .8)
    for _ in range(steps):
        hard, talus = rock(z); z = filled(z, base); to, long, order, ends = drain(z, base, dx, q); a = water(to, order, ends, rain); f = rate * np.maximum(a ** power - start ** power, 0) / long / np.broadcast_to(hard, z.shape).ravel(); v = z.ravel().copy()
        for k in range(1, len(ends)): c = order[ends[k - 1]:ends[k]]; v[c] = (v[c] + f[c] * v[to[c]]) / (1 + f[c])
        z = v.reshape(z.shape)
        for _ in range(slide): z = slipped(z, dx, talus, base)
        for _ in range(2): z = np.where(base, z, z + soft / 2 * (sum(beside(z, i, j) for i, j, _ in AROUND[:4]) / 4 - z))
    return z, a.reshape(z.shape)
def streaks(z, web, noise, long=40, step=.8):
    """Noise drawn out along the way that things fall: rills, screes, and rows of blocks."""
    ga, gr = (np.roll(z, -1, 0) - np.roll(z, 1, 0)), (beside(z, 0, 1) - beside(z, 0, -1)); s = np.maximum(np.hypot(ga, gr), 1e-9); ua, ur = (-ga / s).astype(F32), (-gr / s).astype(F32); n, m = z.shape; i, j = (g.astype(F32) for g in np.mgrid[0:n, 0:m]); total = noise.astype(F32).copy(); weight = 1.; at = lambda: (np.rint(i).astype(np.int32) % n, np.clip(np.rint(j), 0, m - 1).astype(np.int32)); k = at()
    for t in range(long): i, j = i + ua[k] * step, j + ur[k] * step; k = at(); w = 1 - (t + 1) / (long + 1); total += noise[k] * w; weight += w
    return total / weight
def lumps(web, size, q, octaves=4, rough=.55):
    """Smooth noise on a web, about -1..1, that changes over `size` metres."""
    out = np.zeros(web.X.shape, F32); tot, amp = 0., 1.
    for _ in range(octaves):
        if size < web.dx.min() * 2: break
        k = int(np.ceil(2 * web.r1 / size)) + 5; g = q.standard_normal((k, k)).astype(F32); (i, A), (j, B) = cubic(web.X / size + k / 2), cubic(web.Y / size + k / 2); fade = np.clip(size / web.dx - 1.5, 0, 1); out += (amp * 1.6 * fade * sum(A[a] * sum(B[b] * g[np.clip(i + a, 0, k - 1), np.clip(j + b, 0, k - 1)] for b in range(4)) for a in range(4))).astype(F32); tot += amp * amp; amp *= rough; size /= 2.03
    return out / tot ** .5
