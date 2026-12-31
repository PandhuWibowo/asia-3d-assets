"""Body panels of vehicles: smooth surfaces through a net of points, cut to any outline, with real thickness, a rounded or turned-back rim, and holes.
Coordinates as in solid.py: s = forward, x = left, z = up, in metres. The surface bends without a jump, so that the sky mirrors in it as in moulded plastic or pressed steel."""
from solid import *
def cardinal(t, q, sharp=()):
    """Weights of a cubic spline through values at t: value = W @ values and slope = D @ values at the places q. At the numbers in `sharp` the line may have a corner."""
    t = np.asarray(t, float); q = np.clip(np.asarray(q, float), t[0], t[-1]); n = len(t); W, D = np.zeros((len(q), n)), np.zeros((len(q), n)); cuts = [0, *sorted(k for k in sharp if 0 < k < n - 1), n - 1]
    for a, b in zip(cuts, cuts[1:]):
        on = np.flatnonzero((q >= t[a]) & ((q < t[b]) | (b == n - 1))); m = b - a + 1; T = t[a:b + 1]; h = np.diff(T); I, M = np.eye(m), np.zeros((m, m))
        if m > 2:
            B = np.zeros((m - 2, m)); i = np.arange(m - 2); B[i, i], B[i, i + 1], B[i, i + 2] = 6 / h[:-1], -6 / h[:-1] - 6 / h[1:], 6 / h[1:]
            M[1:-1] = np.linalg.solve(np.diag(2 * (h[:-1] + h[1:])) + np.diag(h[1:-1], 1) + np.diag(h[1:-1], -1), B)
        i = np.clip(np.searchsorted(T, q[on], "right") - 1, 0, m - 2); H = h[i][:, None]; u, w = (T[i + 1] - q[on])[:, None], (q[on] - T[i])[:, None]; A, C = I[i] / H - M[i] * H / 6, I[i + 1] / H - M[i + 1] * H / 6
        W[on, a:b + 1] = (M[i] * u ** 3 + M[i + 1] * w ** 3) / (6 * H) + A * u + C * w; D[on, a:b + 1] = (M[i + 1] * w ** 2 - M[i] * u ** 2) / (2 * H) - A + C
    return W, D
class Patch:
    """net[i][j] = points (s, x, z) that the surface goes through; i runs along u, j along v, and u and v count metres. out = a direction to which the outside looks. su, sv = rows and columns that are a crease.
    relief(P) = how far the surface stands out at the places P, for beads, steps, and grooves."""
    def __init__(p, net, out=(0, 1, 0), su=(), sv=(), relief=None):
        p.net = np.asarray(net, float); knots = lambda N: np.r_[0, np.cumsum(np.linalg.norm(np.diff(N, axis=0), axis=2).mean(1))]; p.tu, p.tv, p.su, p.sv, p.relief, p.flip = knots(p.net), knots(p.net.transpose(1, 0, 2)), su, sv, None, 1
        g = np.stack(np.meshgrid(np.linspace(0, p.tu[-1], 9)[1:-1], np.linspace(0, p.tv[-1], 9)[1:-1]), -1).reshape(-1, 2); p.flip = 1 if (p.look(g)[1] @ np.asarray(out, float)).mean() > 0 else -1; p.relief = relief
    def plain(p, uv):
        Wu, Du = cardinal(p.tu, uv[:, 0], p.su); Wv, Dv = cardinal(p.tv, uv[:, 1], p.sv); e = lambda a, b: np.einsum("nj,njk->nk", b, np.tensordot(a, p.net, 1)); a, b = e(Du, Wv), e(Wu, Dv); return e(Wu, Wv), unit(np.cross(a, b)) * p.flip, a, b
    def raw(p, uv):
        P, N, *_ = p.plain(uv); return P + N * np.asarray(p.relief(P))[:, None] if p.relief else P
    def look(p, uv):
        """Places and normals."""
        uv = np.asarray(uv, float)
        if not p.relief: return p.plain(uv)[:2]
        e = .0004; lim = np.array((p.tu[-1], p.tv[-1])); d = []
        for k in np.eye(2) * e: a, b = np.clip(uv + k, 0, lim), np.clip(uv - k, 0, lim); d.append(p.raw(a) - p.raw(b))
        return p.raw(uv), unit(np.cross(*d)) * p.flip
    def find(p, Q, axes=(0, 2)):
        """Where on the surface a point with these two coordinates lies: axes (0, 2) = seen from the side, (1, 2) = from the front, (0, 1) = from above."""
        Q = np.asarray(Q, float).reshape(-1, 2); g = np.stack(np.meshgrid(np.linspace(0, p.tu[-1], 40), np.linspace(0, p.tv[-1], 40)), -1).reshape(-1, 2); G = p.plain(g)[0][:, axes]; uv = g[np.concatenate([((q[:, None] - G[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(Q, len(Q) // 4000 + 1)])].copy()
        for _ in range(12):
            P, _, a, b = p.plain(uv); r = Q - P[:, axes]; J = np.stack([a[:, axes], b[:, axes]], -1); d = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]; d = np.where(np.abs(d) < 1e-4, 1e-4, d); step = np.stack([(J[:, 1, 1] * r[:, 0] - J[:, 0, 1] * r[:, 1]) / d, (J[:, 0, 0] * r[:, 1] - J[:, 1, 0] * r[:, 0]) / d], 1); uv = np.clip(uv + np.clip(step, -.03, .03), 0, (p.tu[-1], p.tv[-1]))
        return uv
    def grid(p, h):
        def lines(t, sharp, h): k = [0, *sorted(sharp), len(t) - 1]; return np.unique(np.concatenate([np.linspace(t[a], t[b], max(2, int(math.ceil((t[b] - t[a]) / h)) + 1)) for a, b in zip(k, k[1:])]))
        h = np.broadcast_to(np.asarray(h, float), 2); a, b = lines(p.tu, p.su, h[0]), lines(p.tv, p.sv, h[1]); uv = np.stack(np.meshgrid(a, b, indexing="ij"), -1).reshape(-1, 2); i = np.arange(len(a) * len(b)).reshape(len(a), len(b)); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); P = p.raw(uv); short = np.linalg.norm(P[q[:, 0]] - P[q[:, 2]], axis=1) < np.linalg.norm(P[q[:, 1]] - P[q[:, 3]], axis=1)
        return uv, np.concatenate([q[short][:, [0, 1, 2]], q[short][:, [0, 2, 3]], q[~short][:, [0, 1, 3]], q[~short][:, [1, 2, 3]]])
def split(patch, uv, T, f, paint=False):
    """Cuts the triangles along the line where f(P) = 0. Returns the points, the triangles, and which of them lie inside (f < 0)."""
    value = lambda q: np.asarray(f(patch.raw(q)), float); d = value(uv); d[np.abs(d) < 1e-8] = 0.; E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); E = np.unique(E, axis=0); E = E[(d[E[:, 0]] * d[E[:, 1]]) < 0]
    def among(T, S): m = S.sum(1) < 0; on = (S == 0).any(1) if paint else ~S.any(1); m[on] = value(uv[T[on]].mean(1)) < 0 if on.any() else m[on]; return m  # its corners lie on the line: its middle decides; for paint one corner on the line is enough
    if not len(E): return uv, T, among(T, np.sign(d)[T])
    lo, hi = np.zeros(len(E)), np.ones(len(E)); a, b = uv[E[:, 0]], uv[E[:, 1]]; s0 = np.sign(d[E[:, 0]]); vl, vh = np.abs(d[E[:, 0]]), np.abs(d[E[:, 1]]); t = vl / (vl + vh); last = np.zeros(len(E))
    for _ in range(7):  # false position; an end that stays twice counts half, so that the other one moves too
        v = value(a + (b - a) * t[:, None]) * s0; on = v > 0; vl, vh = np.where(on, v, vl * np.where(last < 0, .5, 1)), np.where(on, vh * np.where(last > 0, .5, 1), -v); lo, hi, last = np.where(on, t, lo), np.where(on, hi, t), np.where(on, 1, -1); t = lo + (hi - lo) * vl / np.maximum(vl + vh, 1e-300)
    cross = a + (b - a) * t[:, None]; uv = uv.copy(); d = d.copy(); edge_u, edge_v = patch.tu[-1], patch.tv[-1]; near = np.minimum(t, 1 - t); order = np.argsort(near); moved = set()
    for k in order[near[order] < .22]:  # a point right next to the line moves onto it, or the cut would leave splinters
        i = int(E[k][0] if t[k] < .5 else E[k][1]); q = uv[i]
        if i in moved or d[i] == 0 or (min(q[0], edge_u - q[0]) < 1e-9 and abs(cross[k][0] - q[0]) > 1e-9) or (min(q[1], edge_v - q[1]) < 1e-9 and abs(cross[k][1] - q[1]) > 1e-9): continue
        moved.add(i); uv[i] = cross[k]; d[i] = 0.
    on = np.sign(d); new = {}; extra = []
    for k, (i, j) in enumerate(E):
        if on[i] * on[j] < 0: new[(int(i), int(j))] = len(uv) + len(extra); extra.append(cross[k])
    S = on[T]; mixed = (S.min(1) < 0) & (S.max(1) > 0); out, inside = [T[~mixed]], [among(T[~mixed], S[~mixed])]
    for tri in T[mixed]:
        for want in (-1, 1):
            g = []
            for i, j in zip(tri, np.roll(tri, -1)):
                if on[i] * want >= 0: g.append(int(i))
                if on[i] * on[j] < 0: g.append(new[(min(int(i), int(j)), max(int(i), int(j)))])
            tris = [(g[0], g[k], g[k + 1]) for k in range(1, len(g) - 1)]; out.append(np.array(tris, int).reshape(-1, 3)); inside.append(np.full(len(tris), want < 0))
    return np.concatenate([uv, np.array(extra).reshape(-1, 2)]), np.concatenate(out), np.concatenate(inside)
def finer(patch, uv, T, f, size, rounds=3):
    """Halves the edges near the line f(P) = 0 until they are shorter than `size`, so that narrow stripes and small holes come out clean. The triangles around them are cut to match."""
    for _ in range(rounds):
        P = patch.raw(uv); d = np.abs(np.asarray(f(P), float)); L = np.linalg.norm(P[T] - P[np.roll(T, -1, 1)], axis=2); on = (L.max(1) > size) & (d[T].min(1) < L.max(1) * 1.05)
        if not on.any(): break
        n = len(uv); key = lambda a, b: np.minimum(a, b) * n + np.maximum(a, b); K = np.stack([key(T[:, i], T[:, (i + 1) % 3]) for i in range(3)], 1); cutting = np.unique(K[on][L[on] > size * .62]); uv = np.concatenate([uv, (uv[cutting // n] + uv[cutting % n]) / 2]); at = np.clip(np.searchsorted(cutting, K), 0, len(cutting) - 1); has = cutting[at] == K; mid = n + at; out = [T[~has.any(1)]]; k = has.sum(1)
        t, m = T[k == 3], mid[k == 3]; out += [np.stack([t[:, 0], m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], t[:, 1], m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], t[:, 2]], 1), m]
        for i in range(3):
            j, l = (i + 1) % 3, (i + 2) % 3; q = (k == 1) & has[:, i]; t, m = T[q], mid[q]; out += [np.stack([t[:, i], m[:, i], t[:, l]], 1), np.stack([m[:, i], t[:, j], t[:, l]], 1)]
            q = (k == 2) & ~has[:, i]; t, m = T[q], mid[q]; out += [np.stack([m[:, j], t[:, l], m[:, l]], 1), np.stack([t[:, i], t[:, j], m[:, j]], 1), np.stack([t[:, i], m[:, j], m[:, l]], 1)]
        T = np.concatenate(out)
    return uv, T
def loops_of(T):
    """The free edges of a mesh as closed lines of point numbers, in the direction of the triangles."""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = int(T.max()) + 1; key = E[:, 0] * n + E[:, 1]; free = E[~np.isin(key, E[:, 1] * n + E[:, 0])]; nxt = {}
    for a, b in free: nxt.setdefault(int(a), []).append(int(b))
    out = []
    while nxt:
        a = next(iter(nxt)); g = [a]
        while a in nxt:
            b = nxt[a].pop(); 
            if not nxt[a]: del nxt[a]
            a = b
            if a == g[0]: break
            g.append(a)
        if len(g) > 2: out.append(np.array(g))
    return out
def edge_path(thick, r=0., deep=0.):
    """How the rim of a panel goes: steps (outwards, along the normal) and normals. r = 0: a round edge; else the sheet turns back with the radius r and stands `deep` metres."""
    n = pick(3, 2, 1, 1); ang = lambda a, b, k: np.linspace(a, b, k + 1); h = thick / 2
    if not r or LEVEL[0] > 1: return [(h * math.sin(t), -h + h * math.cos(t), math.sin(t), math.cos(t)) for t in ang(0, math.pi, n + 1)]
    q = [(r * math.sin(t), -r + r * math.cos(t), math.sin(t), math.cos(t)) for t in ang(0, math.pi / 2, n)] + [(r - h + h * math.cos(t), -r - deep - h * math.sin(t), math.cos(t), -math.sin(t)) for t in ang(0, math.pi, 2)]; return q + [(0., -thick, 0., -1.)]
def panel(patch, mat, keep=None, holes=(), marks=(), thick=.0024, turn=(0., 0.), inside=None, h=.0100, rims=True, back=True, fine=.0050):
    """A panel on a patch. keep(P) < 0 = what remains, holes = functions that are negative in the holes, marks = [(function, material)] for stripes and lenses that lie in the surface.
    turn = (radius, depth) of the rim that is turned back, inside = material of the rear side, back = False leaves the rear side out. h = edge of the triangles (one number, or one along u and one along v), fine = the same next to a cut."""
    k = pick(1, 1.9, 3.4, 6); h = tuple(np.broadcast_to(np.asarray(h, float) * k, 2)); fine = fine * k; near = LEVEL[0] < getattr(patch, "near", 2);  # up to which level of detail the triangles get smaller next to a cut
    uv, T = patch.grid(h)
    for f, want in [(keep, True)] * (keep is not None) + [(q, False) for q in holes]: uv, T = finer(patch, uv, T, f, fine) if near else (uv, T); uv, T, inn = split(patch, uv, T, f); T = T[inn == want]
    if not len(T): return bag()  # smaller than the triangles of this level of detail
    M = np.full(len(T), number(mat))
    for f, other in marks if LEVEL[0] < getattr(patch, "painted", 3) else ():  # painted = 4: the stripes also stay in the lightest version
        was = uv, T; uv, new = finer(patch, uv, T, f, min(fine, getattr(f, "fine", fine) * pick(1, 2.2)), 5 if hasattr(f, "fine") else 3) if near and getattr(f, "fine", 1) else (uv, T); uv, new, inn = split(patch, uv, new, f, True); M = _whose(*was, M, uv, new)
        T = new; M = np.where(inn, number(other), M)
    use, T = np.unique(T, return_inverse=True); uv, T = uv[use], T.reshape(-1, 3); P, N = patch.look(uv); a = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (dot(a, N[T].mean(1)) * 1.).sum() < 0: T = T[:, ::-1]
    mid = uv[T].mean(1, keepdims=True); corner = (uv[T] + (mid - uv[T]) * .02).reshape(-1, 2); n = patch.look(corner)[1].reshape(-1, 3, 3); out = [Piece(P[T], M, N=n)]; back_mat = inside or mat; own = np.linalg.norm(a, axis=1) > 1e-12
    if back:  # the rear side is seldom looked at closely, so it goes without the fine triangles along the cuts
        a, t = patch.grid(tuple(max(v, .0100 * k) * 1.35 for v in h))
        for f, want in [(keep, True)] * (keep is not None) + [(q, False) for q in holes]: a, t = finer(patch, a, t, f, .0080 * k) if near else (a, t); a, t, inn = split(patch, a, t, f); t = t[inn == want]
        q, m = patch.look(a); c = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t = t[:, ::-1] if dot(c, m[t].mean(1)).sum() < 0 else t; mid = a[t].mean(1, keepdims=True); m2 = patch.look((a[t] + (mid - a[t]) * .02).reshape(-1, 2))[1].reshape(-1, 3, 3); q = q - m * thick; out.append(Piece(q[t][:, ::-1], back_mat, N=-m2[:, ::-1]))
    if rims:
        path = edge_path(thick, *turn); closed = getattr(patch, "around", False); sewn = _sewn(patch, uv, T) if closed else T
        for g in loops_of(sewn):
            if closed and np.isin(uv[g, 0], (0., patch.tu[-1])).all(): continue  # points that only one side of the seam has
            p, q = P[g], N[g]; L = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1); at = np.r_[0, np.cumsum(L)]; full = at[-1]; w = min(.0022, full / 12); ring_ = np.vstack([p, p[:1]]); there = lambda t: np.stack([np.interp(t % full, at, ring_[:, k]) for k in range(3)], 1); t = unit(there(at[:-1] + w) - there(at[:-1] - w)); side = unit(np.cross(t, q)); q = unit(np.cross(side, t))
            G = np.stack([p + side * a_ + q * b_ for a_, b_, *_ in path]); K = np.stack([side * c_ + q * d_ for *_, c_, d_ in path]); G, K = np.concatenate([G, G[:, :1]], 1), np.concatenate([K, K[:, :1]], 1); tri, nor = quads(G)[0], quads(K)[0]; m = np.tile(M[_edge_owner(sewn, g)], 2 * (len(path) - 1)); piece = Piece(tri, m, N=unit(nor)); c = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); bad = dot(c, nor.mean(1)) < 0; piece.P[bad], piece.N[bad] = piece.P[bad][:, ::-1], piece.N[bad][:, ::-1]; out.append(piece)
    return bag(*out)
def _sewn(patch, uv, T):
    """The triangles of a patch that goes all the way around: its beginning and its end count as the same points, so that no rim is made where they meet."""
    a, b = np.nonzero(uv[:, 0] < 1e-7)[0], np.nonzero(uv[:, 0] > patch.tu[-1] - 1e-7)[0]; to = np.arange(len(uv))
    if len(a) and len(b): d = np.abs(uv[b, 1][:, None] - uv[a, 1][None]); near = d.argmin(1); ok = d.min(1) < 1e-6; to[b[ok]] = a[near[ok]]
    return to[T]
def _edge_owner(T, g):
    """The triangle at every edge of a line of points."""
    n = int(T.max()) + 1; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = E[:, 0] * n + E[:, 1]; order = np.argsort(key); want = g * n + np.roll(g, -1); return order[np.clip(np.searchsorted(key, want, sorter=order), 0, len(key) - 1)] % len(T)
def _whose(uv, old, M, uv2, new):
    """Which material the pieces of cut triangles had before: the triangle of the old mesh in which their middle lies."""
    from mathutils.bvhtree import BVHTree
    P = np.c_[uv, np.zeros(len(uv))]; tree = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(int(k) for k in t) for t in old]); return np.array([M[tree.find_nearest(Vector((*c, 0.)))[2]] for c in uv2[new].mean(1)])
def outline(points, r=0., curve=0, sharp=(), axes=(0, 2)):
    """A closed line as a function for keep, holes, and marks; axes as in Patch.find."""
    f = poly(points, r, curve, sharp); return lambda P: f(P[:, axes[0]], P[:, axes[1]])
def lay(patch, piece, at, along=(1, 0), axes=(0, 2), lift=0.):
    """Lays a flat piece (s to the right, z up, x thick) onto the surface, as badges and letters are: at = its zero in the view `axes`, along = where its s runs in that view."""
    d = unit(np.asarray(along, float)); up = np.array((-d[1], d[0])); q = piece.P.reshape(-1, 3); Q = np.asarray(at, float) + q[:, :1] * d + q[:, 2:] * up; uv = patch.find(Q, axes); P, N = patch.look(uv); m = piece.N.reshape(-1, 3); e = np.zeros((1, 3)); e[0, list(axes)] = d; a = unit(e - N * dot(N, e)[:, None]); b = np.cross(N, a); g = np.zeros((1, 3)); g[0, list(axes)] = up; b = b * np.sign(dot(b, g))[:, None]
    out = piece.copy(); out.P = (P + N * (q[:, 1:2] + lift)).reshape(-1, 3, 3); out.N = unit(a * m[:, :1] + N * m[:, 1:2] + b * m[:, 2:]).reshape(-1, 3, 3); c = np.cross(out.P[:, 1] - out.P[:, 0], out.P[:, 2] - out.P[:, 0]); bad = dot(c, out.N.mean(1)) < 0; out.P[bad], out.N[bad] = out.P[bad][:, ::-1], out.N[bad][:, ::-1]; return out
def mirrored(half):
    """A net from the middle outwards becomes one across the whole width: half[i][0] lies on the middle plane."""
    H = np.asarray(half, float); return np.concatenate([H[:, :0:-1] * (1, -1, 1), H], 1)
