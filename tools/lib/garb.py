"""Clothes the way a tailor makes them: pieces of cloth are cut flat, sewn together along their edges, put around a body, and left to gravity. The folds come by themselves.
A piece is an outline in metres: x = along the weft, y = along the warp (up). Its flat shape stays the place on the cloth for the painter, so stripes and batik run the way they do on real clothes.
Woven cloth does not stretch along its threads, gives way on the bias, and folds as soon as it is pushed together: that is all the simulation knows, besides the body (body.Room) and gravity."""
import math, time
import numpy as np
F32 = np.float32
def length(P): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def even(P, n): s = length(P); t = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(t, s, P[:, k]) for k in range(2)], 1)
def line(*p): return np.array(p, float)
def bow(*p, n=16):
    """A smooth curve through the points."""
    P = np.array(p, float); E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for k in range(len(P) - 1): a, b, c, d = E[k:k + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])
class Piece:
    """edges = [(name, points)], one after the other around the piece, against the clock. place(x, y) says where the piece is held before it is sewn."""
    def __init__(p, name, edges, place, **how): p.name, p.place, p.how = name, place, how; p.names = [n for n, _ in edges]; p.edges = [np.array(e, float) for _, e in edges]
def inside(P, L):
    """Which of the points P lie in the closed outline L."""
    x, y = P[:, 0], P[:, 1]; a, b = L, np.roll(L, -1, 0); c = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return c
def away(P, L, closed=True):
    """Distance of the points P from a line."""
    a, b = (L, np.roll(L, -1, 0)) if closed else (L[:-1], L[1:]); d = np.full(len(P), 1e9)
    for p, q in zip(a, b): v = q - p; t = np.clip(((P - p) @ v) / max(v @ v, 1e-12), 0, 1); d = np.minimum(d, np.hypot(*(P - p - t[:, None] * v).T))
    return d
def _groups(I, J, n, seed=1):
    """Sorts pairs into groups in which no point occurs twice, so that a whole group can be moved at once."""
    left = np.arange(len(I)); out = []; r = np.random.default_rng(seed)
    while len(left):
        i, j = I[left], J[left]; k = r.permutation(len(left)).astype(np.int64); m = np.full(n, len(left), np.int64); np.minimum.at(m, i, k); np.minimum.at(m, j, k); ok = (m[i] == k) & (m[j] == k); out.append(left[ok]); left = left[~ok]
    return out
class Garment:
    """seams = [((piece, edge), (piece, edge))]: the two edges are sewn together, the second one runs against the first (as two neighbours do). A third entry True = both run the same way, as where a collar is folded over. step = distance of the points in metres."""
    def __init__(g, pieces, seams, step=.014):
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        g.pieces, g.seams, g.step, g.halved = pieces, seams, step, 0; at = {(p.name, n): (k, i) for k, p in enumerate(pieces) for i, n in enumerate(p.names)}; g.at = at; parts = {key: max(1, round(length(pieces[k].edges[i])[-1] / step)) for key, (k, i) in at.items()}
        for _ in range(6):
            for a, b, *_ in seams: parts[a] = parts[b] = max(parts[a], parts[b])
        flat, piece, tri, rim, base = [], [], [], {}, 0
        for k, p in enumerate(pieces):
            loop = []
            for i, n in enumerate(p.names): e = even(p.edges[i], parts[(p.name, n)]); rim[(p.name, n)] = np.arange(len(loop), len(loop) + len(e)); loop.extend(e[:-1])
            loop = np.array(loop); m = len(loop)
            for n in p.names: rim[(p.name, n)] = rim[(p.name, n)] % m + base
            lo, hi = loop.min(0), loop.max(0); X, Y = np.meshgrid(np.arange(math.floor(lo[0] / step), math.ceil(hi[0] / step) + 1) * step, np.arange(math.floor(lo[1] / step), math.ceil(hi[1] / step) + 1) * step); G = np.stack([X.ravel(), Y.ravel()], 1); G = G[inside(G, loop)]; G = G[away(G, loop) > .55 * step]; P = np.vstack([loop, G])
            v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(q) for q in P.tolist()], [], [list(range(m))], 1, 1e-7, True); back = np.array([o[0] if o else -1 for o in ov]); assert (back >= 0).all(), (p.name, "the outline crosses itself"); T = back[np.array([list(x) for x in f])]; flat.append(P); piece.append(np.full(len(P), k)); tri.append(T + base); base += len(P)
        g.flat, g.piece, g.T = np.vstack(flat), np.concatenate(piece), np.vstack(tri); par = np.arange(base)
        def root(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for a, b, *same in seams:
            for i, j in zip(rim[a], rim[b] if same else rim[b][::-1]): x, y = root(i), root(j); par[max(x, y)] = min(x, y)
        r = np.array([root(i) for i in range(base)]); _, g.who = np.unique(r, return_inverse=True); g.rim = rim; g.n = g.who.max() + 1; S = np.zeros((base, 3))
        for k, p in enumerate(pieces): i = g.piece == k; S[i] = p.place(g.flat[i, 0], g.flat[i, 1])
        g.X = g.mean(S); g.V = np.zeros_like(g.X); g.free = np.ones(g.n, F32); g.tie()
    def mean(g, S):
        """One value for every point of the cloth out of the values of all pieces that meet there."""
        S = np.asarray(S, float); c = np.bincount(g.who, minlength=g.n); return np.stack([np.bincount(g.who, S[:, k], g.n) for k in range(S.shape[1])], 1).astype(F32) / c[:, None].astype(F32) if S.ndim > 1 else np.bincount(g.who, S, g.n) / c
    def tie(g):
        """The threads: which points keep which distance."""
        T, f, w = g.T, g.flat, g.who; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); L = np.linalg.norm(f[E[:, 0]] - f[E[:, 1]], axis=1); d = np.abs(f[E[:, 0]] - f[E[:, 1]]); straight = d.min(1) < .34 * d.max(1); a, b = w[E[:, 0]], w[E[:, 1]]; key = np.minimum(a, b).astype(np.int64) * g.n + np.maximum(a, b); u, i, inv, c = np.unique(key, return_index=True, return_inverse=True, return_counts=True); inv = inv.ravel()
        rest = np.bincount(inv, L) / c; st = np.bincount(inv, straight) / c > .3; I, J = u // g.n, u % g.n; ok = I != J; g.edge = (I[ok], J[ok]); g.sets = []
        def add(I, J, L, kind):
            for q in _groups(I, J, g.n): g.sets.append((I[q], J[q], L[q].astype(F32), kind))
        k = ok & st; add(I[k], J[k], rest[k], "thread"); k = ok & ~st; add(I[k], J[k], rest[k], "bias")
        # bending: how far the four points of two neighbouring triangles are from lying flat (Bergou and others, "A quadratic bending model for inextensible surfaces", 2006)
        a, b, c_ = f[T[:, 0]], f[T[:, 1]], f[T[:, 2]]; area = np.abs(np.cross(b - a, c_ - a)) / 2 + 1e-12; g.area = np.bincount(w[T].ravel(), np.repeat(area / 3, 3), g.n); g.mass = (1 / g.area).astype(F32)
        tri = np.tile(np.arange(len(T)), 3); far = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); o = np.argsort(inv, kind="stable"); q = inv[o]; two = np.flatnonzero((q[1:] == q[:-1]) & np.r_[True, q[1:-1] != q[:-2]]); m, n = o[two], o[two + 1]
        def local(e):
            """Cotangents of the angles at both ends of the edge."""
            p, q, r = f[E[e, 0]], f[E[e, 1]], f[far[e]]; same = w[E[e, 0]] == I[inv[e]]; p, q = np.where(same[:, None], p, q), np.where(same[:, None], q, p); cot = lambda o, x, y: ((x - o) * (y - o)).sum(1) / (np.abs(np.cross(x - o, y - o)) + 1e-12); return cot(p, q, r), cot(q, p, r)
        (c01, c02), (c03, c04) = local(m), local(n); K = np.stack([c02 + c04, c01 + c03, -c01 - c02, -c03 - c04], 1); H = np.stack([I[inv[m]], J[inv[m]], w[far[m]], w[far[n]]], 1); ok = (H[:, 2] != H[:, 3]) & (np.abs(K).max(1) < 40); pc = np.maximum(g.piece[E[m, 0]], g.piece[E[n, 0]]); c3 = np.array([p.how.get("stiff", 1.) for p in g.pieces]) ** 3; near = np.minimum(c3[g.piece[E[m, 0]]], c3[g.piece[E[n, 0]]]); near = np.where(g.piece[E[m, 0]] == g.piece[E[n, 0]], near, np.maximum(c3[g.piece[E[m, 0]]], c3[g.piece[E[n, 0]]]))
        g.hinge = (H[ok], K[ok].astype(F32), ((area[tri[m]] + area[tri[n]]) / 3)[ok].astype(F32), near[ok].astype(F32)); g.count = c
    def finer(g):
        """The same clothes with points at half the distance."""
        T, w = g.T, g.who; E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); N = len(g.flat); u, inv = np.unique(E[:, 0].astype(np.int64) * N + E[:, 1], return_inverse=True); inv = inv.ravel(); a, b = u // N, u % N; m = len(T); q = N + inv; ab, bc, ca = q[:m], q[m:2 * m], q[2 * m:]; old = {k: v for k, v in g.rim.items()}
        lo, hi = np.minimum(w[a], w[b]).astype(np.int64), np.maximum(w[a], w[b]); _, first, mid = np.unique(lo * g.n + hi, return_index=True, return_inverse=True); mid = mid.ravel(); half = lambda A: np.concatenate([A, ((A[lo[first]] + A[hi[first]]) / 2).astype(A.dtype)])
        look = {(int(x), int(y)): N + i for i, (x, y) in enumerate(zip(a, b))} ; g.rim = {k: np.array([x for p, s in zip(v[:-1], v[1:]) for x in (p, look[(min(p, s), max(p, s))])] + [v[-1]]) for k, v in old.items()}
        g.flat = np.vstack([g.flat, (g.flat[a] + g.flat[b]) / 2]); g.piece = np.concatenate([g.piece, g.piece[a]]); g.who = np.concatenate([w, g.n + mid]); X = half(g.X); g.V, g.free = half(g.V) * 0, half(g.free); g.n = len(X); g.X = X; g.T = np.concatenate([np.stack(t, 1) for t in ((T[:, 0], ab, ca), (ab, T[:, 1], bc), (ca, bc, T[:, 2]), (ab, bc, ca))]); g.step /= 2; g.halved += 1; g.tie(); return g
    def points(g, piece=None, edge=None):
        """The numbers of the cloth points of a piece or of one of its edges."""
        return np.unique(g.who[g.rim[(piece, edge)] if edge else np.flatnonzero(g.piece == [p.name for p in g.pieces].index(piece))])
    def settle(g, rooms, steps, rounds=2, push=.6, bias=(.22, .10), soft=.018, calm=.985, pull=.004, rub=.35, start=0., aim=None, after=None, say=None, high=.7):
        """Lets the cloth fall until it hangs. rooms = [(room, gap in metres, points or None)]: the last one wins. soft = bending length of the cloth in metres (1.8 cm = cotton shirt, 3 = denim, 1.2 = silk): how far a strip sticks out before it bows.
        pull = how much longer the threads may get under their own weight over the height `high`; everything else follows from it, because a cloth that hangs still does not know how strong the pull of the earth is, only how it compares to the stiffness.
        start = how deep the cloth may still be in the body at the beginning. aim = (points, where to, how strongly) holds or leads points. after(g, k) runs in every step."""
        X, V, free = g.X.astype(F32), g.V.astype(F32), g.free * g.mass; how = dict(thread=(1., push), bias=bias); down = pull * rounds * g.step ** 2 / high; fall = np.array((0, 0, -down), F32); H, K, A, stiff = g.hinge; give = A / (soft ** 3 * down * stiff); wH = free[H]; S = (K * K * wH).sum(1); often = 1
        while often < 12 and np.bincount(H.ravel(), (K * K * wH / (S + give * often)[:, None]).ravel(), g.n).max() > .45: often += 1
        kw = (K * wH / (S + give * often)[:, None]).astype(F32); most = F32(.35 * g.step); t0 = time.time(); live = (g.free > 0)[:, None]; flat = H.ravel()
        for k in range(steps):
            old = X.copy(); X = X + (V * calm + fall) * live; ease = start * max(0, 1 - k / (steps * .5)); 
            for _ in range(often): C = (K[:, :, None] * X[H]).sum(1); d = -(kw[:, :, None] * C[:, None]).reshape(-1, 3); X = X + np.stack([np.bincount(flat, d[:, i], g.n) for i in range(3)], 1).astype(F32).clip(-most, most)
            for r in range(rounds):
                for I, J, L, kind in g.sets:
                    a, b = how[kind]; P, Q = X[I], X[J]; d = Q - P; l = np.sqrt((d * d).sum(1)) + 1e-9; e = (l - L) / l; e *= np.where(e > 0, a, b); wi, wj = free[I], free[J]; e /= np.maximum(wi + wj, 1e-6); d *= e[:, None]; X[I] = P + d * wi[:, None]; X[J] = Q - d * wj[:, None]
                if aim: i, to, much = aim; X[i] += (to - X[i]) * much
            for room, gap, who in rooms:
                Y = X if who is None else X[who]; d, n = room(Y); gp = gap if np.isscalar(gap) else gap[who] if who is not None else gap; deep = gp - ease - d; hit = deep > 0
                if hit.any():
                    i = np.flatnonzero(hit) if who is None else who[hit]; q, u = deep[hit][:, None], n[hit]; go = X[i] - old[i]; go -= (go * u).sum(1, keepdims=True) * u; far = np.sqrt((go * go).sum(1, keepdims=True)); X[i] += (np.minimum(q, .006) * u - go * np.minimum(1, rub * np.maximum(q, .3 * down) / np.maximum(far, 1e-12))) * live[i]
            g.X = X
            if after: after(g, k); X = g.X
            V = np.clip(X - old, -.35 * g.step, .35 * g.step)
            if say and (k + 1) % say == 0: print(f"  step {k + 1}: {np.sqrt((V * V).sum(1)).max() * 1000:.3f} mm at most, {np.sqrt((V * V).sum(1)).mean() * 1000:.4f} on average, longer by {g.strain()[0] * 100:.2f} % and {g.strain()[1] * 100:.1f} %, {time.time() - t0:.0f} s", flush=True)
        g.X, g.V = X, V; return g
    def strain(g):
        """How much longer the threads are than they were cut: on average, and one in a hundred."""
        e = np.concatenate([np.linalg.norm(g.X[I] - g.X[J], axis=1) / L - 1 for I, J, L, k in g.sets if k == "thread"]); return float(e.mean()), float(np.quantile(e, .99))
    def normals(g):
        """The outside of the cloth at every point."""
        T = g.who[g.T]; a, b, c = g.X[T[:, 0]].astype(float), g.X[T[:, 1]].astype(float), g.X[T[:, 2]].astype(float); n = np.cross(b - a, c - a); out = np.stack([np.bincount(T.ravel(), np.repeat(n[:, k], 3), g.n) for k in range(3)], 1); return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-15)
    def smooth(g, times=1, much=.5, who=None):
        """Takes the last trembling out of the cloth."""
        I, J = g.edge; c = np.bincount(np.r_[I, J], minlength=g.n)
        for _ in range(times): m = np.stack([np.bincount(np.r_[I, J], np.r_[g.X[J, k], g.X[I, k]], g.n) for k in range(3)], 1) / np.maximum(c, 1)[:, None]; d = (m - g.X) * much; g.X = (g.X + (d if who is None else d * who[:, None])).astype(F32)
        return g
