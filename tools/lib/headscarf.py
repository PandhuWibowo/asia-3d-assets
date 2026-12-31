"""A headscarf that is really draped: a cloth cut like a part of a cone, sewn together below the chin, held around the face, and left to fall over head, shoulders, and chest. Below it is a plain cap, so that neither hair nor neck shows."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import Room, triangles, unit
from cloths import even_colour
from garb import Garment, Piece
from kit import fine
from solid import LEVEL
from tailor import beneath
from wardrobe import around_all, four, kept, mark, solid, ss, tag
def face_line(W, T, high=.058, wide=.0705, low=.106, n=181, lift=.0030):
    """The line around the face, from below the chin over temple and forehead back to the chin, on the skin of the head (seen from between the eyes): the first and the last point are the same."""
    a = np.linspace(-math.pi, math.pi, n); mid = (high - low) / 2; r = (high + low) / 2; q = np.column_stack([np.sin(a) * wide * (1 + .05 * np.cos(a)), np.zeros(n), mid + r * np.cos(a)]); tree = BVHTree.FromPolygons(W.tolist(), T.tolist()); down = ss(-np.cos(a), .55, .97); q[:, 1] = .030 * (1 - down) + .024 * down; out = []
    for p in q.tolist(): x, m, _, _ = tree.find_nearest(Vector(p)); out.append(np.array(x) + np.array(m) * lift)
    P = np.array(out); P[-1] = P[0]
    for _ in range(12): c = np.vstack([P[-2:-1], P, P[1:2]]); P = .5 * P + .25 * (c[:-2] + c[2:])
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, far[-1], n), far, P[:, k]) for k in range(3)], 1), float(far[-1])
def capped(V, Q):
    """Closes the body where the head was taken off, so that it has an inside there too."""
    E = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); E = E[E[:, 0] != E[:, 1]]; _, i, times = np.unique(np.sort(E, 1), axis=0, return_index=True, return_counts=True); E = E[i[times == 1]]; n = np.full(len(E), len(V)); return np.vstack([V, V[E[:, 0]].mean(0)]), np.vstack([Q, np.column_stack([E[:, 1], E[:, 0], n, n])])
def middle(V, neck):
    """The axis that runs through the skull and through the neck."""
    up, low = V[V[:, 2] > neck[2] + .16][:, 1], V[np.abs(V[:, 2] - neck[2] - .05) < .012][:, 1]; return np.array((0., float(np.clip((up.min() + up.max()) / 2, low.min() + .025, low.max() - .025))))
def guard(V, axis, low, turns=112, step=.005):
    """The head as the scarf feels it: closed, round about its axis, and without the hollows below the chin and at the nape, where cloth would be caught. V = its points, low = where it ends in the shoulders."""
    a = np.arange(turns) / turns * 2 * math.pi; q = V[:, :2] - axis; w = (np.arctan2(q[:, 0], -q[:, 1]) % (2 * math.pi)) / (2 * math.pi) * turns; far = np.hypot(*q.T); top = float(V[:, 2].max()); crown = top - .055; zs = np.arange(top - .003, low, -step); R = np.zeros((len(zs), turns)); most = np.interp(np.cos(a), (-1, -.3, .1, .5, 1), (.16, .22, .55, 1.4, 2.6))
    for i, z in enumerate(zs):
        k = np.abs(V[:, 2] - z) < .004; r = np.zeros(turns); j = np.round(w[k]).astype(int) % turns; np.maximum.at(r, j, far[k] - (.0035 if z > crown else 0)); ok = r > 0
        if ok.sum() > 6: r = np.interp(np.arange(turns), np.flatnonzero(ok), r[ok], period=turns)
        R[i] = np.maximum(r, R[i - 1] - step * most if i else 0)
    turn = (a[:, None] - a[None] + math.pi) % (2 * math.pi) - math.pi; c = np.cos(turn); h = (R[:, None, :] * c[None]).max(2); R = np.where(c[None] > .05, h[:, None, :] / np.maximum(c[None], .05), 9.).min(2)  # round about the ears too: the hull of every slice
    for _ in range(3): R = .5 * R + .25 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    P = np.stack([axis[0] + np.sin(a) * R, axis[1] - np.cos(a) * R, np.broadcast_to(zs[:, None], R.shape)], -1).reshape(-1, 3); n = len(P); i = np.arange(turns); j = (i + 1) % turns; T = [np.stack([o + i, o + turns + i, o + turns + j, o + j], 1) for o in range(0, n - turns, turns)]; e = n - turns; T += [np.stack([i, j, np.full(turns, n), np.full(turns, n)], 1), np.stack([e + i, np.full(turns, n + 1), np.full(turns, n + 1), e + j], 1)]; V2 = np.vstack([P, [(*axis, top + .0005)], [(*axis, zs[-1])]]); T = np.vstack(T); return V2, T
def undercap(p, line, hull, colour="#33261c", show=.0070, wide=.066, lift=.0013, n=None):
    """The plain cap below the scarf: its hemmed edge looks out around the face, and there is cloth wherever one could look in between scarf and skin. line = the oval of the scarf's own edge (high, wide, low), hull = the head as the scarf feels it."""
    from kit import rest, twilled
    from shoes import outwards
    from trims import corners, grid
    n = n or fine(220, 72); head, T, there = p.upright(); high, broad, low = line; P = there(face_line(*p.skin_of_head, high - show, broad - show * .70, low - show * .35, n=n + 1, lift=0.)[0])[:-1]; middle_ = head[(head[:, 2] > P[:, 2].min()) & (head[:, 2] < P[:, 2].max())].mean(0)
    skin, shell = (BVHTree.FromPolygons(v.tolist(), triangles(q).tolist()) for v, q in ((head, np.column_stack([T[:, :3], T[:, 2]])), hull)); near = lambda t, X: (lambda L: (np.array([list(x[0]) for x in L]), np.array([list(x[1]) for x in L])))([t.find_nearest(Vector(x)) for x in X.tolist()]); ring = lambda X, k: [X := .5 * X + .25 * (np.roll(X, 1, 0) + np.roll(X, -1, 0)) for _ in range(k)][-1]
    x, N = near(skin, P); N = unit(ring(N, 6)); t = np.roll(x, -1, 0) - np.roll(x, 1, 0); o = unit(np.cross(N, t)); o *= np.sign((o * (x - x.mean(0))).sum()); rows, far = [x - N * .0006, x + N * lift * .62 - o * .0002, x + N * lift + o * .0006], [0., .0008, .0016]; ds = .0033 if LEVEL[0] == 0 else .008; Q = rows[-1]
    for i in range(1, int(wide / ds) + 1):
        t = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); o = unit(np.cross(N, t)); o *= np.sign((o * (Q - Q.mean(0))).sum()); k = float(ss(np.array(i * ds), .008, .026)); X = Q + o * ds; a, na = near(skin, X); b, nb = near(shell, X); X = (a + na * lift) * (1 - k) + (b + nb * lift) * k; N = unit(ring(na * (1 - k) + nb * k, 4)); X = ring(X, 2); rows.append(X); far.append(.0016 + i * ds); Q = X
    V = np.concatenate(rows); G = grid(len(rows), n); u = np.r_[0, np.cumsum(np.linalg.norm(np.roll(rows[3], -1, 0) - rows[3], axis=1))]; long = float(u[-1]); u = .003 + u / long * .975; U = corners(len(rows), n, u, np.array(far) / (wide + .004) + .002); turned = outwards(V, G, np.tile(middle_, (len(V), 1))); U = U if turned is G else U[:, ::-1]; z = p.b.j[p.at["neck_01"]][2]; up = np.maximum(ss(V[:, 2], z + .005, z + .085), np.repeat(ss(np.array(far), .045, .020), n)); W = np.zeros((len(V), len(p.at))); W[:, p.at["head"]] = up; W[:, p.at["neck_01"]] = 1 - up
    p.cap = [(V, turned)]; part = rest(p, "undercap", V, turned, U[..., ::-1].clip(.001, .999), W); p.extra.append(("undercap", lambda p, l: [part], dict(undercap=twilled(colour, (wide + .004) * 1000, long * 1000, seed=31, thread=.42))))
    G, far = np.stack(rows), np.array(far); edge = there(face_line(*p.skin_of_head, *line, n=n + 1, lift=lift)[0])[:-1]; off = far[np.linalg.norm(G - edge[None], axis=2).argmin(0)]; off = ring(off, n // 2); M = np.stack([unit(np.cross(np.roll(r, -1, 0) - np.roll(r, 1, 0), q)) for r, q in zip(G, np.gradient(G, axis=0))]); M *= np.sign((M * (G - middle_)).sum())
    def on(s, d):
        """The place on the cap at the share s of the way around the face, d metres behind the edge of the scarf, and the way outwards there."""
        u = (s % 1.) * n; i = u.astype(int) % n; j = (i + 1) % n; a = (u - np.floor(u))[:, None]; v = np.interp(off[i] * (1 - a[:, 0]) + off[j] * a[:, 0] + d, far, np.arange(len(far))); k = np.minimum(v.astype(int), len(far) - 2); b = (v - k)[:, None]; mix_ = lambda A: (A[k, i] * (1 - a) + A[k, j] * a) * (1 - b) + (A[k + 1, i] * (1 - a) + A[k + 1, j] * a) * b; return mix_(G), unit(mix_(M))
    return on
def layers(opening, room, gap, reach=1.15, much=.6):
    """For Garment.settle: keeps the layers of a fold from running through each other. Points that are near each other in space but not on the cloth are pushed apart. opening = the angle of the cone, whose two edges are sewn together. After that whatever was pressed into the body comes out of it at once."""
    c, s = math.cos(opening), math.sin(opening); F = {}
    def out(g):
        d, n = room(g.X); g.X = g.X + (n * np.clip(gap - d, 0, .03)[:, None]).astype("f4")
    def after(g, k):
        if k % 2 and g.halved == 0: return out(g)
        if F.get("n") != g.n: f = np.zeros((g.n, 2), "f4"); f[g.who] = g.flat; F.update(n=g.n, f=f, turned=[f, f @ np.array(((c, -s), (s, c)), "f4"), f @ np.array(((c, s), (-s, c)), "f4")])
        X, h = g.X, g.step * reach; q = np.floor((X - X.min(0)) / h).astype(np.int64) + 1; m = q.max(0) + 2; key = (q[:, 0] * m[1] + q[:, 1]) * m[2] + q[:, 2]; o = np.argsort(key, kind="stable"); line = key[o]; I, J = [], []
        for dx, dy, dz in [(0, 0, 0)] + [(a, b, e) for a in (0, 1) for b in (-1, 0, 1) for e in (-1, 0, 1) if (a, b, e) > (0, 0, 0)]:
            want = key + (dx * m[1] + dy) * m[2] + dz; a, b = np.searchsorted(line, want, "left"), np.searchsorted(line, want, "right"); many = b - a; i = np.repeat(np.arange(g.n), many)
            if len(i): j = o[np.repeat(a - np.r_[0, np.cumsum(many)[:-1]], many) + np.arange(len(i))]; ok = i < j if (dx, dy, dz) == (0, 0, 0) else np.ones(len(i), bool); I.append(i[ok]); J.append(j[ok])
        I, J = np.concatenate(I), np.concatenate(J); d = X[I] - X[J]; far = np.sqrt((d * d).sum(1)); ok = far < h; I, J, d, far = I[ok], J[ok], d[ok], np.maximum(far[ok], 1e-6)
        ok = np.min([((F["f"][I] - t[J]) ** 2).sum(1) for t in F["turned"]], 0) > (2.3 * g.step) ** 2; I, J, d, far = I[ok], J[ok], d[ok], far[ok]
        if len(I): d *= ((h - far) / far * much)[:, None]; n = np.bincount(np.r_[I, J], minlength=g.n); g.X = X + (np.stack([np.bincount(np.r_[I, J], np.r_[d[:, x], -d[:, x]], g.n) for x in range(3)], 1) / np.maximum(n, 1)[:, None]).astype("f4")
        out(g)
    return after
def headscarf(p, worn, colour="#c08a2a", opening=162., front=.33, side=.35, back=.46, pattern=None, size=.020, soft=.0080, stiff=(1.8, 1.3, 1.), slow=(.97, .975, .985), rub=(.04, .08, .25), falls=(.020, .012, .008), steps=(1100, 800, 260), out=.24, gap=.0030, name="headscarf", line_=(.054, .0700, .106), cap="#33261c"):
    """Drapes the scarf over the person p and what is worn. opening = degrees of the cone: more gives more folds; front, side, back = how long the cloth is from the face to the hem."""
    f = p.f; head, T, there = p.upright(); F, around = face_line(*p.skin_of_head, *line_); F = there(F); half = math.radians(opening) / 2; r0 = around / (2 * half); b = p.b; neck = b.j[p.at["neck_01"]]; hull_ = guard(head[head[:, 2] > neck[2] - .03], middle(head, neck), float(neck[2]) - .03); solids = [capped(head, np.column_stack([T[:, :3], T[:, 2]])), hull_, capped(b.S, b.Q[f.head[b.Q].mean(1) < .6])] + [solid(c["g"].X.astype(float), c["g"].who[c["g"].T]) for c in worn]
    deep = lambda u: np.interp(np.abs(u), (0, .30, .62, .90, 1.), (back, back * .5 + side * .5, side, front * .97, front)); us = np.linspace(-1, 1, 141); arc = lambda r, u: np.column_stack([r * np.sin(u * half), r * np.cos(u * half)]); L = max(front, side, back) + .02; low = float(neck[2]) - L; V = np.concatenate([x[0] for x in solids]); lo, hi = np.r_[V[:, :2].min(0) - .10, max(low, .4)], np.r_[V[:, :2].max(0) + .10, head[:, 2].max() + .08]; R = around_all(solids, .008, (lo, hi))
    # where every line of the cloth goes at the beginning: over the head and then down, spread evenly around the body, never inwards
    m = 121; u = np.linspace(-1, 1, m); k = np.abs(u); P = np.stack([np.interp((u + 1) / 2, np.linspace(0, 1, len(F)), F[:, i]) for i in range(3)], 1); axis = middle(head, neck); t = math.pi * np.sign(u) * (1 - k) ** .92; aim = axis + out * np.column_stack([np.sin(t), -np.cos(t)]); ds = .008; way = [P]; reach = np.zeros(m)
    for i in range(int(L / ds) + 2):
        q = way[-1]; d = i * ds; h = unit(np.column_stack([aim - q[:, :2], np.zeros(m)])); on = np.interp(k, (0, .35, .60), (.20, .12, .0)); fall = np.interp(k, (0, .5, .8, 1.), (.10, .55, 1.3, 2.2)) + 2.2 * ss(d, on, on + .10); q = q + unit(h + np.array((0, 0, -1.)) * fall[:, None]) * ds; e, g = R(q); q = q + g * np.maximum(.012 - e, 0)[:, None]
        for _ in range(3): q[1:-1] = .6 * q[1:-1] + .2 * (q[:-2] + q[2:])
        q[0] = q[-1] = (q[0] + q[-1]) / 2; v = q[:, :2] - axis; r = np.linalg.norm(v, axis=1); down = d > on + .06; q[:, :2] += v / np.maximum(r, 1e-6)[:, None] * (np.maximum(reach - r, 0) * down)[:, None]; reach = np.where(down, np.maximum(reach, r), 0); way.append(q)
    way = np.stack(way, 1)
    def place(x, y): r, a = np.hypot(x, y), np.arctan2(x, y) / half; s = np.clip((a + 1) / 2 * (m - 1), 0, m - 1.001); t = np.clip((r - r0) / ds, 0, way.shape[1] - 1.001); i, j = s.astype(int), t.astype(int); s, t = (s - i)[:, None], (t - j)[:, None]; return (way[i, j] * (1 - t) + way[i, j + 1] * t) * (1 - s) + (way[i + 1, j] * (1 - t) + way[i + 1, j + 1] * t) * s
    outer = arc(r0 + deep(us[::-1]), us[::-1]); inner = arc(np.full(141, r0), us); line = lambda a, b_: np.linspace(a, b_, 12); cut = Piece("scarf", [("hem", outer), ("seam_b", line(outer[-1], inner[0])), ("face", inner), ("seam_a", line(inner[-1], outer[0]))], place); steps = steps[:3 if LEVEL[0] == 0 else 2]
    on = undercap(p, line_, hull_, cap) if cap else None
    def rim(g):
        """The hem around the face lies on the cap as an even band, and the folds begin behind it: (points, where they belong, how strictly)."""
        far = np.full(g.n, 9.); np.minimum.at(far, g.who, np.hypot(*g.flat.T)); a = np.zeros(g.n); a[g.who] = np.arctan2(g.flat[:, 0], g.flat[:, 1]) / half; i = np.flatnonzero(far - r0 < .026); x, n = on((a[i] + 1) / 2, np.maximum(far[i] - r0, 0)); return i, (x + n * .0016).astype("f4"), ss(far[i] - r0, .026, .012), ss(far, r0 + .075, r0 + .020)
    def hang(g):
        room = R
        for i, n in enumerate(steps):
            if i: g.finer()
            r = np.full(g.n, 9.); np.minimum.at(r, g.who, np.hypot(*g.flat.T)); a = np.zeros(g.n); a[g.who] = np.arctan2(g.flat[:, 0], g.flat[:, 1]) / half; edge = np.flatnonzero(r < r0 + .012); s = (a[edge] + 1) / 2; goal = np.stack([np.interp(s, np.linspace(0, 1, len(F)), F[:, k]) for k in range(3)], 1); e, m_ = R(goal); goal = goal + m_ * np.maximum(gap - e, 0)[:, None]; g.settle([(room, gap, None)], n, 2, start=.004, calm=slow[i], pull=falls[i], soft=soft * stiff[i], rub=rub[i], aim=(edge, goal.astype("f4"), .30), after=layers(2 * half, room, gap))
            if i == 0: room = around_all(solids, .006, (lo, hi))
            print("FOLK scarf", g.n, "points, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True)
        if on:
            i, goal, k, near = rim(g); g.X[i] += (goal - g.X[i]) * k[:, None].astype("f4"); g.smooth(3, .5, near); g.X[i] += (goal - g.X[i]) * k[:, None].astype("f4"); hold = k > .99; g.V[:] = 0; g.settle([(room, gap, None)], 110, 2, calm=.95, pull=falls[-1], soft=soft * stiff[-1], rub=rub[-1], aim=(i[hold], goal[hold], 1.), after=layers(2 * half, room, gap)); g.smooth(1, .4, near); g.X[i[hold]] = goal[hold]; print("FOLK scarf with its hem, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True)
        return g
    g = kept(b.name + "_scarf" + "5" + tag(opening, front, side, back, soft, *stiff, *slow, *rub, *falls, out, *steps, *line_) + mark(f, solids), lambda: Garment([cut], [(("scarf", "seam_a"), ("scarf", "seam_b"))], size), hang)
    c = p.wear(g, name, turned=[("scarf", "hem", .010), ("scarf", "face", .012)], hem=.010, thick=.0007); w = c["W"].copy(); arms = [i for n, i in p.at.items() if n.startswith(("upperarm", "lowerarm", "hand"))]; w[:, arms] *= .45; w /= w.sum(1, keepdims=True); far = np.full(g.n, 9.); np.minimum.at(far, g.who, np.hypot(*g.flat.T)); up = np.maximum(ss(g.X[:, 2], float(neck[2]) + .005, float(neck[2]) + .085), ss(far - r0, .090, .015))[:, None]; H = np.zeros_like(w); H[:, p.at["head"]] = 1; H[:, p.at["neck_01"]] = 0; w = w * (1 - up) + H * up; c["W"] = w; bone, share = four(w); c["bone"], c["share"] = bone[c["who"]], share[c["who"]]
    [beneath(x, c) for x in worn]; c["paint"] = dict(pattern=pattern or even_colour(colour), thread=.30, slub=.2, crumple=.16, rough=.84, seed=12); p.look["under"] = lambda P: ((P[:, 0] / .056) ** 2 + ((P[:, 2] + .028) / .069) ** 2 > 1) | (P[:, 1] > .034); return c
