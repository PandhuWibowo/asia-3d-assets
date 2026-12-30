"""Bags of thin plastic film. A flat sleeve is welded shut at both ends, filled with something solid and a little air, and left alone until it lies still.
Film does not stretch but folds at once when it is pushed together, and out of that come the pleats along the welds and the dents in the sides: nobody has to draw them.
Coordinates as Blender counts them: x = right, y = away from the front, z = up, in metres."""
import numpy as np
F32 = np.float32
def _pairs(X, a, b, rest, pull, push, still):
    """Moves the points a and b (index pairs that share no point) towards their distance `rest`: with the strength pull when they are too far apart, push when they are too close."""
    P, Q = X[a], X[b]; d = Q - P; L = np.sqrt((d * d).sum(-1)) + 1e-12; e = (L - rest) / L; e *= np.where(e > 0, pull, push); wa, wb = still[a], still[b]; s = wa + wb; s = np.where(s > 0, e / np.maximum(s, 1e-6), 0)[..., None] * d; X[a] = P + s * wa[..., None]; X[b] = Q - s * wb[..., None]
class Bag:
    """A sleeve wide x high metres (lying flat), welded over `weld` metres at the top and the bottom. block = half sizes and corner radius of what lies in it."""
    def __init__(b, wide, high, weld, block, step=.0015, seed=1, air=1., tilt=(0., 0., 0.)):
        b.wide, b.high, b.weld, b.half, b.round, b.air, b.r = wide, high, weld, np.array(block[:3], F32), block[3], air, np.random.default_rng(seed); b.tilt = tilt; b.N, b.M = round(wide / step / 4) * 4, round(high / step / 2) * 2; b.lay()
    def lay(b, X=None):
        n, m = 2 * b.N, b.M + 1; b.dx, b.dz = b.wide / b.N, b.high / b.M
        if X is None:
            i = np.arange(n); x = np.where(i <= b.N, i, 2 * b.N - i) * b.dx - b.wide / 2; y = np.where((i > 0) & (i < b.N), -1., np.where(i > b.N, 1., 0.)); X = np.empty((n, m, 3), F32); X[..., 0] = x[:, None]; X[..., 2] = np.arange(m)[None] * b.dz - b.high / 2; h = b.half + .001; k = np.clip((h[0] + .004 - np.abs(X[..., 0])) / .01, 0, 1) * np.clip((h[2] + .006 - np.abs(X[..., 2])) / .01, 0, 1); X[..., 1] = y[:, None] * (.0004 + h[1] * k)
        b.X = X.astype(F32); S = round(b.weld / b.dz); i = np.arange(1, b.N); b.shut = np.r_[0:S + 1, m - S - 1:m]; b.front, b.back = i, (2 * b.N - i) % n; b.still = np.ones((n, m), F32)
        a = np.arange(n); J = np.arange(m); pick = lambda I, K: tuple(np.meshgrid(I % n, K, indexing="ij")); b.sets = []
        for c in (0, 1): I = a[c::2]; b.sets.append((pick(I, J), pick(I + 1, J), b.dx, "film")); K = J[c:-1:2]; b.sets.append((pick(a, K), pick(a, K + 1), b.dz, "film"))
        g = float(np.hypot(b.dx, b.dz))
        for c in (0, 1): K = J[c:-1:2]; b.sets.append((pick(a, K), pick(a + 1, K + 1), g, "skew")); b.sets.append((pick(a + 1, K), pick(a, K + 1), g, "skew"))
        for c in (0, 1): I = np.r_[a[2 * c::4], a[2 * c + 1::4]]; b.sets.append((pick(I, J), pick(I + 2, J), 2 * b.dx, "bend")); K = np.r_[J[2 * c:-2:4], J[2 * c + 1:-2:4]]; b.sets.append((pick(a, K), pick(a, K + 2), 2 * b.dz, "bend"))
    def solid(b):
        """Keeps the film outside what it holds."""
        X = b.X; q = np.abs(X) - (b.half - b.round); q = np.maximum(q, 0); d = np.sqrt((q * q).sum(-1)); inside = (np.abs(X) < b.half - b.round).all(-1); k = (d < b.round) & ~inside & (d > 1e-9); n = q[k] / d[k][:, None] * np.sign(X[k]); X[k] += n * (b.round - d[k])[:, None]
        if inside.any(): y = X[inside]; y[:, 1] = np.where(y[:, 1] < 0, -b.half[1], b.half[1]); X[inside] = y
    def welds(b):
        """Both sheets are one at the ends."""
        j = b.shut; f, k = np.ix_(b.front, j), np.ix_(b.back, j); m = (b.X[f] + b.X[k]) / 2; b.X[f] = b.X[k] = m
    def normals(b): X = b.X; a = np.roll(X, -1, 0) - np.roll(X, 1, 0); c = np.gradient(X, axis=1); return np.cross(a, c)
    def settle(b, steps, rounds=8, push=.12, bend=.05, blow=1., calm=.90):
        V = np.zeros_like(b.X); how = dict(film=(1., push), skew=(.45, push * .5), bend=(0., bend))
        for t in range(steps):
            old = b.X.copy(); N = b.normals(); N /= np.sqrt((N * N).sum(-1, keepdims=True)) + 1e-12; go = min(1, (t + 1) / (steps * .3)); b.X += V * calm + N * (b.air * blow * go * .0000016)
            for _ in range(rounds):
                for a, c, L, kind in b.sets: _pairs(b.X, a, c, L, *how[kind], b.still)
                b.welds(); b.solid()
            V = b.X - old
        return float(np.abs(V).max())
    def finer(b):
        """The same bag with points at half the distance."""
        X = b.X; n, m = X.shape[:2]; Y = np.empty((2 * n, 2 * m - 1, 3), F32); w = np.array((-1, 9, 9, -1), F32) / 16; r = lambda k, ax: np.roll(X, k, ax); Y[::2, ::2] = X; Y[1::2, ::2] = w[0] * r(1, 0) + w[1] * X + w[2] * r(-1, 0) + w[3] * r(-2, 0); Z = Y[:, ::2]; P = np.pad(Z, ((0, 0), (1, 1), (0, 0)), mode="reflect", reflect_type="odd"); Y[:, 1::2] = w[0] * P[:, :-3] + w[1] * P[:, 1:-2] + w[2] * P[:, 2:-1] + w[3] * P[:, 3:]; b.N, b.M = b.N * 2, b.M * 2; b.lay(Y)
def filled(wide, high, weld, block, seed=1, air=1., steps=(260, 200, 120), step=.003, **how):
    """The points of a filled bag, (around, up, 3): around starts at the left side, runs over the front to the right side and back behind it."""
    b = Bag(wide, high, weld, block, step, seed, air); b.X[..., 1] += b.r.normal(0, .0002, b.X.shape[:2]).astype(F32) * (np.abs(b.X[..., 1]) > .0003)
    for k, n in enumerate(steps):
        if k: b.finer()
        b.settle(n, rounds=(10, 10, 8)[min(k, 2)], blow=(3., 1.6, 1.)[min(k, 2)], **how)
    return b
