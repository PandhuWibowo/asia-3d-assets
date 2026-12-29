"""Three river boulders of andesite: worn round by floods, with old break faces, cracks, and pits, specks of white and black mineral, lichen, moss on top, and dried silt at the foot.
Every boulder is a closed surface around its middle, painted on the six sides of a cube. Shape and picture come from the same functions of the place, so there are no seams."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
from mathutils.bvhtree import BVHTree
SIDES = [np.array(s, F32) for s in (((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (0, 0, 1), (-1, 0, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, -1, 0), (0, 0, -1)))]  # right, up, out
#        middle        half axes          seed  cells of the picture (column, row, size), six columns and rows
STONES = [((0, 0), (1.5, 1.15, .95), 1, [(0, 0, 2), (2, 0, 2), (4, 0, 2), (0, 2, 2), (2, 2, 2), (4, 2, 2)]), ((1.55, -.5), (.75, .85, .55), 2, [(i, 4, 1) for i in range(6)]), ((-1.15, -.95), (.5, .42, .36), 3, [(i, 5, 1) for i in range(6)])]
GUTTER = 1 / 6 / 64.  # the picture goes on a little beyond the edge of every side, so that smaller pictures do not mix neighbours
dot = lambda a, b: (a * b).sum(-1); one = lambda x: np.clip(x, 0, 1)
_table = np.random.default_rng(91).standard_normal((8, 64, 64, 64)).astype(F32).reshape(8, -1); _turns = [np.linalg.qr(np.random.default_rng(k + 50).normal(size=(3, 3)))[0].astype(F32) for k in range(8)]
def noise3(P, size, seed, octaves=3, rough=.5, least=0.):
    """Smooth noise in space, about -1..1, that changes over `size` metres. Bumps smaller than `least` are left out."""
    out = np.zeros(P.shape[:-1], F32); amp, tot = 1., 0.
    for o in range(octaves):
        if size < least: break
        k = (seed * 3 + o) % 8; q = P @ _turns[k] / F32(size) + F32(seed * 7.31 + o * 3.7); i = np.floor(q); f = q - i; i = i.astype(np.int32) & 63; j = (i + 1) & 63; f = f * f * f * (f * (f * 6 - 15) + 10); T = _table[(seed + o * 5) % 8]; x0, x1, y0, y1, z0, z1 = i[..., 0] << 12, j[..., 0] << 12, i[..., 1] << 6, j[..., 1] << 6, i[..., 2], j[..., 2]; a, b, c = f[..., 0], f[..., 1], f[..., 2]
        out += F32(amp * 1.45) * (((T[x0 | y0 | z0] * (1 - a) + T[x1 | y0 | z0] * a) * (1 - b) + (T[x0 | y1 | z0] * (1 - a) + T[x1 | y1 | z0] * a) * b) * (1 - c) + ((T[x0 | y0 | z1] * (1 - a) + T[x1 | y0 | z1] * a) * (1 - b) + (T[x0 | y1 | z1] * (1 - a) + T[x1 | y1 | z1] * a) * b) * c); tot += amp * amp; amp *= rough; size *= .5
    return out / F32(max(tot, 1e-9) ** .5)
def dots(P, size, seed, share):
    """The nearest of scattered points in space, at most one in every cube of `size` metres: distance / size, and two random numbers of that point."""
    q = P / F32(size) + F32(seed * 5.17); i = np.floor(q).astype(np.int32); f = (q - i).astype(F32); best = np.full(f.shape[:-1], 9., F32); r1, r2 = np.zeros_like(best), np.zeros_like(best); T = np.random.default_rng(seed + 300).random((5, 32768)).astype(F32); T[0][T[4] > share] = 50.
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1): k = (((i[..., 0] + a) & 31) << 10) | (((i[..., 1] + b) & 31) << 5) | ((i[..., 2] + c) & 31); d = np.sqrt((a + .2 + .6 * T[0][k] - f[..., 0]) ** 2 + (b + .2 + .6 * T[1][k] - f[..., 1]) ** 2 + (c + .2 + .6 * T[2][k] - f[..., 2]) ** 2); on = d < best; best = np.where(on, d, best); r1, r2 = np.where(on, T[3][k], r1), np.where(on, T[2][k], r2)
    return best, r1, r2
class Stone:
    def __init__(s, at, half, seed, cells):
        q = np.random.default_rng(seed * 17 + 4); s.at, s.half, s.seed, s.cells = np.array((*at, half[2] * .4), F32), np.array(half, F32), seed, cells; n = q.normal(size=(12, 3)); s.n = (n / np.linalg.norm(n, axis=1, keepdims=True)).astype(F32); s.h = q.uniform(.70, .95, 12).astype(F32); w = q.normal(size=(4, 3)); s.splits = [((v / np.linalg.norm(v)).astype(F32), float(f * min(half))) for v, f in zip(w, (-.35, .10, .45, -.05))]  # old cracks run through the whole stone
    def place(s, d):
        """Where the surface lies in the direction d (unit vectors): a round stone, cut by worn break faces, with bumps down to 5 cm."""
        c = d @ s.n.T; k = 34.; r = -np.log(np.exp(-k) + np.exp(-k * s.h / np.maximum(c, .05)).sum(-1)) / k; p = d * (r * (1 + .055 * noise3(d, 1.1, s.seed, 2, .5)))[..., None] * s.half; low = -.45 * s.half[2]; p = np.concatenate([p[..., :2], (low + np.logaddexp(0, (p[..., 2:] - low) / .03) * .03)], -1) + s.at; e = d / s.half; e = e / np.linalg.norm(e, axis=-1, keepdims=True); size = float(s.half.mean()); q = p * (1.1 / size) ** .5; a = noise3(q, .52, s.seed + 1, 4, .42); step = noise3(q, .40, s.seed + 9, 2, .5)
        return p + e * ((.016 * a + .011 * np.tanh(step * 4.) + .0035 * noise3(q, .10, s.seed + 5, 2, .6)) * size)[..., None]
    def directions(s, side, u, v): right, up, out = SIDES[side]; d = out + right * np.tan(np.pi / 4 * u)[..., None] + up * np.tan(np.pi / 4 * v)[..., None]; return (d / np.linalg.norm(d, axis=-1, keepdims=True)).astype(F32)
    def shape(s, n):
        """Six grids of n x n fields. A point on an edge has the same place and the same normal on both sides."""
        t = np.linspace(-1, 1, n + 1); u, v = np.meshgrid(t, t); out = []; s.grids = []
        for side in range(6):
            d = s.directions(side, u, v).reshape(-1, 3); help_ = np.where((np.abs(d[:, 2]) < .8)[:, None], np.array((0, 0, 1.), F32), np.array((1., 0, 0), F32)); a = np.cross(d, help_); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); e = 1.6 / n; f = lambda x: s.place((lambda q: q / np.linalg.norm(q, axis=1, keepdims=True))(d + x).astype(F32)); P = s.place(d); N = smooth_unit(np.cross(f(a * e) - f(-a * e), f(b * e) - f(-b * e))); N = np.where((dot(N, d) < 0)[:, None], -N, N); s.grids.append((P, N)); i = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :-1].ravel(); x, y, size = s.cells[side]
            cut = np.linalg.norm(P[i] - P[i + n + 2], axis=1) <= np.linalg.norm(P[i + 1] - P[i + n + 1], axis=1); T = np.where(cut[:, None, None], np.stack([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)], 1), np.stack([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)], 1)).reshape(-1, 3); inner = lambda t, at: (at + GUTTER * 6 + (t * .5 + .5) * (size - 12 * GUTTER)) / 6; U = np.stack([inner(u, x), inner(v, y)], -1).reshape(-1, 2); out.append((P, T, N, U))
        return out
def rocks(): return [Stone(*q) for q in STONES]
def build(): n = pick((92, 60, 38), (44, 28, 18), (22, 14, 10), (12, 8, 6)); return bag(*(piece(P, T, "boulder", N, U) for s, k in zip(rocks(), n) for P, T, N, U in s.shape(k)))
def light(stones, n=26, rays=48):
    """How much sky every point of a coarse net on the stones sees: less between them and near the ground."""
    G = [[g for g in s.grids] for s in stones if s.shape(n)]; V, F, k = [], [], 0; t = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :-1].ravel(); quads = np.stack([t, t + 1, t + n + 2, t + n + 1], 1)
    for g in G:
        for P, _ in g: V.append(P); F.append(quads + k); k += len(P)
    V = np.concatenate(V); lo, hi = V.min(0) - 6, V.max(0) + 6; ground = np.array([(lo[0], lo[1], 0), (hi[0], lo[1], 0), (hi[0], hi[1], 0), (lo[0], hi[1], 0)]); tree = BVHTree.FromPolygons([tuple(map(float, v)) for v in np.r_[V, ground]], [*map(lambda f: tuple(map(int, f)), np.concatenate(F)), (k, k + 1, k + 2, k + 3)]); q = np.random.default_rng(2); D = q.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); out = []
    for g in G:
        own = []
        for P, N in g: own.append(np.array([sum(1. if tree.ray_cast(Vector(p + v * .02), Vector(w), 5.)[0] is None else .0 for w in [d if d @ v > 0 else -d for d in D]) / rays if p[2] > -.02 else 0. for p, v in zip(P.astype(float), N.astype(float))]).reshape(n + 1, n + 1))
        out.append(own)
    return out
MOSS = [hexa(c) for c in ("#1d2610", "#2c3716", "#3f4a1f", "#5d6233")]
def surface(s, side, sky, u, v, step):
    """Colour, normal, and roughness at the places u, v of one side (padded by one pixel). step = how much of a side one pixel is."""
    p = s.place(s.directions(side, u, v)); Pv, Pu = np.gradient(p, axis=0), np.gradient(p, axis=1); N = np.cross(Pu, Pv); J = np.linalg.norm(N, axis=-1, keepdims=True); N = N / np.maximum(J, 1e-12); T = Pu / np.maximum(np.linalg.norm(Pu, axis=-1, keepdims=True), 1e-9); B = np.cross(N, T); px = float(np.median(np.sqrt(J))); least = px * 1.6; n = lambda size, k, o=3, r=.5: noise3(p, size, s.seed * 11 + k, o, r, least); m = len(sky) - 1; x, y = np.clip((u * .5 + .5) * m, 0, m - .001), np.clip((v * .5 + .5) * m, 0, m - .001); i, j = x.astype(int), y.astype(int); f, g = (x - i).astype(F32), (y - j).astype(F32); see = ((sky[j, i] * (1 - f) + sky[j, i + 1] * f) * (1 - g) + (sky[j + 1, i] * (1 - f) + sky[j + 1, i + 1] * f) * g).astype(F32); z = p[..., 2]; up = N[..., 2]
    wide, mid, small, fine, grit = n(.55, 1, 4, .6), n(.12, 2, 4, .6), n(.030, 3, 4, .62), n(.0075, 4, 3, .6), n(.0024, 5, 2, .6); crack = np.zeros_like(z); bend = .045 * n(.22, 6, 4, .5) + .10 * n(.8, 7, 1)
    for k, (way, far) in enumerate(s.splits): f = np.abs((p - s.at) @ way - far + bend * (1 if k % 2 else -1)); crack = np.maximum(crack, ss(f, .0016 + .0030 * one(.5 + n(.16, 23 + k, 2)), .0003) * ss(n(.38, 27 + k, 2), -.1, .45) * ss(np.abs(N @ way), .90, .70))
    pit = np.zeros_like(z)
    for size, k, much in ((.050, 8, .05), (.022, 9, .10), (.0095, 10, .22)):
        if size > px * 6: d, a, _ = dots(p, size, s.seed * 5 + k, much); r = .16 + .26 * a; pit = np.maximum(pit, np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * size * r * .75)
    h = .0040 * mid + .0017 * small + .0007 * fine + .00028 * grit - .009 * crack - pit; hollow = ss(-.55 * mid - .55 * small, .2, 1.4)
    c = mix(hexa("#565854"), hexa("#a5a298"), np.clip(.46 + .16 * wide + .15 * mid + .15 * small + .10 * fine + .06 * grit, 0, 1)); c = mix(c, hexa("#8f7355"), ss(n(.34, 11, 4, .6) + .3 * small, .35, 1.4) * .50)
    drip = noise3(p * np.array((1, 1, .22), F32) + .035 * np.stack([n(.14, 31, 3), n(.14, 32, 3), 0 * z], -1), .10, s.seed * 11 + 12, 4, .6, least); c = mix(c, hexa("#33352f"), ss(drip + .35 * wide, .45, 1.35) * ss(up, .85, .2) * .62); c = mix(c, hexa("#c4bfb0"), ss(-drip + .3 * small, .85, 1.6) * .35)
    for size, k, tone, much in ((.0065, 13, "#ded9ca", .20), (.0048, 14, "#2b2b29", .24), (.0030, 15, "#cfcabb", .30)):
        if size > px * 2.5: d, a, _ = dots(p, size, s.seed * 5 + k, much); c = mix(c, hexa(tone), ss(d, .16 + .24 * a, .06 + .20 * a) * .62)
    c = c * (1 - .55 * crack - .35 * ss(pit, .0, .004) - .22 * hollow)[..., None]
    for size, k, tone, much, high in ((.16, 16, "#a9b09a", .30, .0009), (.085, 17, "#c2c4b2", .32, .0008), (.060, 18, "#b28e36", .10, .0010), (.045, 19, "#5c6355", .30, .0006)):  # lichen: flat rosettes with a pale rim, more where rain and light come
        d, a, b = dots(p, size, s.seed * 5 + k, much); r = .20 + .30 * a; d = d + .055 * small + .030 * fine + .05 * mid; on = ss(d, r, r - .03) * ss(up + .5 * wide, -.35, .35) * ss(z, .16, .34); ring_ = ss(np.abs(d - r * .86), .055, .0); t = hexa(tone) * (.86 + .18 * ring_ + .16 * fine + .10 * grit)[..., None]; c = mix(c, t, on * (.60 + .25 * ring_) * ss(np.abs(n(.012, k + 5, 2)), .02, .16)); h = h + on * high * (.5 + .5 * ring_ + .4 * fine)
    lush = n(.21, 20, 5, .62); moss = ss(up * .95 + .46 * lush + .22 * hollow + .30 * crack + .12 * small + .10 * fine, .90, 1.10) * ss(z, .20, .42); tuft = n(.016, 21, 3, .65); hair = n(.0042, 22, 2, .6); green = (lambda t: mix(np.stack(MOSS)[t.astype(int)], np.stack(MOSS)[np.minimum(t.astype(int) + 1, 3)], t % 1))(np.clip(1.35 + .75 * tuft + .5 * lush + .30 * hair, 0, 2.999)) * (.88 + .15 * tuft + .14 * hair)[..., None]; c = mix(c, green, moss * .96); h = h * (1 - .75 * moss) + moss * (.0070 + .0045 * tuft + .0014 * hair)
    line = .13 + .035 * wide + .012 * mid; silt = ss(z + .02 * small, line + .05, line - .05); c = mix(c, mix(hexa("#7d6b52"), hexa("#b3a184"), np.clip(.5 + .22 * mid + .22 * small + .14 * fine, 0, 1)), silt * (.62 + .25 * hollow)); h = h * (1 - .35 * silt); damp = ss(z + .012 * mid, .075, .015); c = c * (1 - .42 * damp)[..., None]; ro = .86 + .05 * small - .34 * damp + .12 * moss - .10 * ss(wide, .6, 1.4) * (1 - moss)
    cavity = np.clip(1 - .55 * hollow - .5 * crack, .25, 1) * (.25 + .75 * see); c = c * (.55 + .45 * np.clip(see * 1.25, 0, 1))[..., None]; hv, hu = np.gradient(h); a = np.cross(Pu + N * hu[..., None], Pv + N * hv[..., None]); a = np.stack([dot(a, T), dot(a, B), dot(a, N)], -1); a /= np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); q = ring
    return c[q].astype(np.float16), a[q].astype(np.float16), np.dstack([cavity, np.clip(ro, .2, 1), 0 * ro])[q].astype(np.float16)
def paint():
    size = 1024 * SHARP; stones = rocks(); sky = light(stones); C, N, O = np.zeros((size, size, 3), np.float16), np.zeros((size, size, 3), np.float16), np.zeros((size, size, 3), np.float16); N[..., 2] = 1; O[...] = (1, .9, 0); jobs = []
    for s, own in zip(stones, sky):
        for side, (x, y, k) in enumerate(s.cells):
            x0, x1, y0, y1 = (int(round(t * size / 6)) for t in (x, x + k, y, y + k))
            for a in range(y0, y1, 160): jobs.append((s, own[side], side, x, y, k, x0, x1, a, min(a + 160, y1)))
    def do(q):
        s, own, side, x, y, k, x0, x1, a, b = q; at = lambda t, o: ((t + .5) / size * 6 - o - 6 * GUTTER) / (k - 12 * GUTTER) * 2 - 1; u, v = np.meshgrid(at(np.arange(x0 - 1, x1 + 1), x).astype(F32), at(np.arange(a - 1, b + 1), y).astype(F32)); C[a:b, x0:x1], N[a:b, x0:x1], O[a:b, x0:x1] = surface(s, side, own, u, v, 12 / size / k)
    with ThreadPoolExecutor(int(os.environ.get("THREADS", os.cpu_count()))) as ex: list(ex.map(do, jobs))
    skin("boulder", C.astype(F32), N.astype(F32), O.astype(F32))
VIEWS, STAGE = ((32, 18), (0, 40)), garden
CLOSE = (20, 20, .62, -.62, .62, 1.55)
if __name__ == "__main__": release("boulders", "nature", "Boulders", paint, build, VIEWS)
