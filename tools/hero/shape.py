"""Shape of a hero model, made from the finished GLB of an asset: rounds what is meant to be round, takes out what nobody can see, and lays the surface out flat."""
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from bake import corners, say
from layout import lay
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
dot = lambda a, b: (a * b).sum(-1)
def ids(P): q = (P.reshape(-1, 3).astype(np.float32) + 0.).copy(); return np.unique(q.view(np.dtype((np.void, 12))).ravel(), return_index=True, return_inverse=True)[1:]
def labels(T, n):
    """Number of the connected piece for every triangle; T holds the point numbers of its corners."""
    lab = np.arange(n)
    while True:
        new = lab.copy(); np.minimum.at(new, T.ravel(), np.repeat(lab[T].min(1), 3)); new = new[new]
        if (new == lab).all(): return np.unique(lab[T[:, 0]], return_inverse=True)[1].ravel()
        lab = new
def eased(q, widest=32., least=1.5):
    """Smooth normals where flat strips stand for a curve, like the eight sides of a small pipe. One fold alone, like a roof, stays sharp: a curve needs a strip that turns the same way on both sides. An edge whose two sides already share their normals is left as it is, and so is a face that is shaded round already, like a windscreen: the rim of a pane must not pull at the reflections beside it."""
    P = q["P"].astype(float); n = len(P); first, v = ids(P); v = v.reshape(n, 3); nv = len(first); c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); size = np.linalg.norm(c, axis=1); F = c / np.maximum(size, 1e-14)[:, None]; a, b = v, np.roll(v, -1, 1); key = np.minimum(a, b).ravel() * nv + np.maximum(a, b).ravel(); _, e, count = np.unique(key, return_inverse=True, return_counts=True); e = e.ravel(); order = np.argsort(e, kind="stable"); ends = np.cumsum(count); two = count == 2
    i, j = order[ends[two] - 2], order[ends[two] - 1]; f1, f2 = i // 3, j // 3; Q = q["N"].astype(float).reshape(-1, 3); after = lambda k: k - k % 3 + (k % 3 + 1) % 3; broken = np.minimum(dot(Q[i], Q[after(j)]), dot(Q[after(i)], Q[j])) < math.cos(math.radians(.3)); ang = np.degrees(np.arccos(np.clip(dot(F[f1], F[f2]), -1, 1))); flat = ang < least / 3; facet = np.arange(n)
    while True:  # triangles that lie in one plane belong together
        new = facet.copy(); m = np.minimum(new[f1[flat]], new[f2[flat]]); np.minimum.at(new, f1[flat], m); np.minimum.at(new, f2[flat], m); new = new[new]
        if (new == facet).all(): break
        facet = new
    own = q["N"].astype(float); smooth = np.zeros(n, bool); smooth[facet[(dot(own, np.roll(own, 1, 1)) < math.cos(math.radians(least / 10))).any(1)]] = True
    bend = (ang > least) & (ang < widest) & broken & ~smooth[facet[f1]] & ~smooth[facet[f2]]; pairs = np.unique(np.sort(np.stack([facet[f1[bend]], facet[f2[bend]]], 1), 1), axis=0)
    if not len(pairs): return q
    near = np.bincount(pairs.ravel(), minlength=n); curve = near >= 2; ok = curve[pairs].any(1); curve[pairs[ok].ravel()] = True; good = set(map(int, pairs[ok][:, 0] * n + pairs[ok][:, 1])); N = q["N"].astype(float).copy(); plain = dot(N, F[:, None]) > .9995; r = v.ravel(); order = np.argsort(r, kind="stable"); deg = np.bincount(r, minlength=nv); begin = np.r_[0, np.cumsum(deg)[:-1]]; w = np.arccos(np.clip(-dot(unit(np.roll(P, -1, 1) - P), np.roll(unit(np.roll(P, -1, 1) - P), 1, 1)), -1, 1)) * size[:, None]
    table = np.sort(np.fromiter(good, np.int64, len(good))) if good else np.array([-1])
    for k in np.unique(deg[deg > 1]):
        g = np.flatnonzero(deg == k)
        for part in np.array_split(g, max(1, len(g) * k * k // 4000000)):
            o = order[begin[part][:, None] + np.arange(k)]; f = o // 3; A, B = facet[f][:, :, None], facet[f][:, None, :]; code = (np.minimum(A, B) * n + np.maximum(A, B)); at = np.minimum(np.searchsorted(table, code), len(table) - 1); link = (table[at] == code) | (A == B); m = unit(np.einsum("gij,gj,gja->gia", link, w.ravel()[o] + 1e-20, F[f])); use = plain.ravel()[o] & curve[facet[f]]; N.reshape(-1, 3)[o[use]] = m[use]
    return {**q, "N": N.astype(np.float32)}
def fours(q):
    """For every triangle the edge (0, 1, 2) that only cuts a flat four-sided face into two halves, or -1."""
    P, N = q["P"].astype(float), q["N"].astype(float); n = len(P); first, v = ids(q["P"]); v = v.reshape(n, 3); F = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); a, b = v, np.roll(v, -1, 1); _, e, count = np.unique(np.minimum(a, b).ravel() * len(first) + np.maximum(a, b).ravel(), return_inverse=True, return_counts=True); order = np.argsort(e.ravel(), kind="stable"); ends = np.cumsum(count); two = count == 2; i, j = order[ends[two] - 2], order[ends[two] - 1]; f, g, k, l = i // 3, j // 3, i % 3, j % 3
    A, B, C, D = P[f, k], P[f, (k + 1) % 3], P[f, (k + 2) % 3], P[g, (l + 2) % 3]; turn = lambda x, y, z: dot(np.cross(y - x, z - y), F[f]); convex = (turn(C, A, D) > 0) & (turn(D, B, C) > 0); U = q["U"]; same = (dot(N[f, k], N[g, (l + 1) % 3]) > .9999) & (dot(N[f, (k + 1) % 3], N[g, l]) > .9999) & (np.abs(U[f, k] - U[g, (l + 1) % 3]).max(1) < 1e-5) & (np.abs(U[f, (k + 1) % 3] - U[g, l]).max(1) < 1e-5); ok = (dot(F[f], F[g]) > math.cos(math.radians(.5))) & (q["M"][f] == q["M"][g]) & same & convex; L = np.linalg.norm(B - A, axis=1); best = np.zeros(n); np.maximum.at(best, f[ok], L[ok]); np.maximum.at(best, g[ok], L[ok]); ok &= (L >= best[f]) & (L >= best[g]); out = np.full(n, -1); out[f[ok]], out[g[ok]] = k[ok], l[ok]; return out
def split(q, tol):
    """One round of refinement. Every edge follows the arc that the normals at its ends ask for; where two smooth faces meet at a crease, the arc runs along the crease.
    Four-sided faces stay four-sided: they are cut across, or in four around a middle that follows the four sides. An arc of its own for the diagonal would miss the sides by a little, and a polished rim shows that as a row of notches."""
    P, N, U, M = q["P"].astype(float), q["N"].astype(float), q["U"].astype(float), q["M"]; n = len(P); first, v = ids(P); v = v.reshape(n, 3); nv = len(first); F = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    a, b = v, np.roll(v, -1, 1); turn = a > b; lo, hi = np.where(turn, b, a), np.where(turn, a, b); eid, e0, e, count = np.unique(lo.ravel() * nv + hi.ravel(), return_index=True, return_inverse=True, return_counts=True); e = e.ravel()
    N2 = np.roll(N, -1, 1); NA, NB = np.where(turn[..., None], N2, N).reshape(-1, 3), np.where(turn[..., None], N, N2).reshape(-1, 3); F3 = np.repeat(F, 3, 0); lean = np.minimum(dot(NA, F3), dot(NB, F3)); along = unit(np.roll(P, -1, 1) - P).reshape(-1, 3); trust = (lean > .64) | ((lean > .40) & (np.maximum(np.abs(dot(NA, along)), np.abs(dot(NB, along))) < .25)); order = np.argsort(e, kind="stable"); ends = np.cumsum(count); one, two = order[ends - count], order[ends - 1]
    A, B = P.reshape(-1, 3)[first][lo.ravel()[one]], P.reshape(-1, 3)[first][hi.ravel()[one]]; d = B - A; L = np.linalg.norm(d, axis=1); dh = d / np.maximum(L, 1e-12)[:, None]
    # Where four four-sided faces meet, a line of points goes straight on. Its arcs follow that line, so that a ring stays a circle in its own plane.
    kind = q["D"] if "D" in q else np.full(n, -1); pair = count == 2; twin = np.full(n * 3, -1); twin[one[pair]], twin[two[pair]] = two[pair], one[pair]; row, col = np.arange(n * 3) // 3, np.arange(n * 3) % 3; cross = (kind[row] == col) & (twin >= 0); cross &= cross[twin]; ahead, behind = row * 3 + (col + 1) % 3, row * 3 + (col + 2) % 3; ahead, behind = (np.where(cross[x], x[twin[x]], x) for x in (ahead, behind)); go = lambda table, i: np.where(i >= 0, table[i], -1); on1 = go(ahead, go(twin, ahead)); on2 = go(twin, go(behind, go(twin, go(behind, twin)))); follow = np.where((on1 == on2) & ~cross, on1, -1)
    there = np.where(turn.ravel()[one], twin[one], one); fits = pair & (turn.ravel()[one] != turn.ravel()[two]); ends_ = P.reshape(-1, 3); start, stop = lambda i: ends_[i], lambda i: ends_[i // 3 * 3 + (i % 3 + 1) % 3]
    def line_at(half, sign):
        i = np.where(fits, go(follow, np.where(fits, half, 0)), -1); w = (stop(i) - start(i)) * sign; l = np.linalg.norm(w, axis=1); w = w / np.maximum(l, 1e-12)[:, None]; t = np.where((l > 3 * L)[:, None], w, np.where((L > 3 * l)[:, None], dh, unit(w * L[:, None] + dh * l[:, None]))); return np.where(((i >= 0) & (dot(t, dh) > .80))[:, None], t, dh)
    TA, TB = line_at(go(twin, there), -1), line_at(there, 1)
    def bulge(n1, n2, way, sign):
        c = np.cross(n1, n2); s = np.linalg.norm(c, axis=1); crease = s > .035; c = c / np.maximum(s, 1e-12)[:, None]; m = unit(n1 + n2); t = np.where(crease[:, None], c * dot(dh, c)[:, None], way - m * dot(way, m)[:, None]); t = unit(t); co = dot(t, dh); side = t - dh * co[:, None]; si = np.linalg.norm(side, axis=1); ok = (co > .70) & (si > 1e-5)
        return np.where(ok[:, None], side / np.maximum(si, 1e-12)[:, None] * (si / (1 + co) * L / 2)[:, None] * sign, 0), co > .70
    pa, oka = bulge(NA[one], NA[two], TA, 1); pb, okb = bulge(NB[one], NB[two], TB, -1); out = (pa + pb) / 2; good = oka & okb & (count <= 2) & (np.bincount(e, ~trust, len(count)) == 0)
    # The rim of an open surface and the border between two materials follow the line of their own points. The normals may lean out of the plane of that line, and then it would come out in waves.
    m1, m2 = M[one // 3], M[two // 3]; lone = count == 1; rim = np.flatnonzero(lone | ((count == 2) & (m1 != m2))); by = np.where(m1 <= m2, one, two)[rim]; w = np.where(turn.ravel()[by], -1., 1.)[:, None] * dh[rim]; s0, s1 = a.ravel()[by], b.ravel()[by]; into, onto, li, lo_ = np.zeros((nv, 3)), np.zeros((nv, 3)), np.zeros(nv), np.zeros(nv); into[s1], onto[s0], li[s1], lo_[s0] = w, w, L[rim], L[rim]
    line = (np.bincount(s1, minlength=nv) == 1) & (np.bincount(s0, minlength=nv) == 1) & (dot(into, onto) > .64)
    if len(rim): turned = np.where(line, np.arccos(np.clip(dot(into, onto), -1, 1)), 0.); most = np.zeros(nv); np.maximum.at(most, s0, turned[s1]); np.maximum.at(most, s1, turned[s0]); soft = np.zeros(nv, bool); soft[s0[q["S"][by // 3]]] = soft[s1[q["S"][by // 3]]] = True; line &= soft | (turned < .02) | (most > turned * .10)  # one bend alone, like the peak of a gable, is a corner; a curve goes on at the next point. Leaves and cloth (S) bend as they like.
    t = np.where((li > 3 * lo_)[:, None], into, np.where((lo_ > 3 * li)[:, None], onto, unit(into * lo_[:, None] + onto * li[:, None])))
    bow = lambda v_, sign: (t[v_] - w * dot(t[v_], w)[:, None]) * (line[v_] * sign * L[rim] / 2 / np.maximum(1 + dot(t[v_], w), .1))[:, None]
    has = line[s0] | line[s1]; keep = has | lone[rim]; own = (bow(s0, 1) + bow(s1, -1)) / np.maximum(line[s0].astype(int) + line[s1], 1)[:, None]; out[rim[keep]] = own[keep]; good[rim[keep]] = has[keep] & (lone[rim] | good[rim])[keep]; lined = np.zeros(len(count), bool); lined[rim[keep]] = True; far = np.linalg.norm(out, axis=1); cut = good & (far > tol) & (far < L * .30)
    # An arc goes on beyond its ends. A long edge that stops at both ends, like the side of a pole between two small rims, is straight, whatever the shading says.
    ev = np.concatenate([lo.ravel()[one], hi.ravel()[one]]); ed = np.concatenate([dh, -dh]); el = np.concatenate([L, L]); on = np.zeros(len(ev), bool); order2 = np.argsort(ev, kind="stable"); deg = np.bincount(ev, minlength=nv); begin = np.r_[0, np.cumsum(deg)[:-1]]
    for k in np.unique(deg[deg > 1]):
        g = np.flatnonzero(deg == k)
        for part in np.array_split(g, max(1, len(g) * k * k // 4000000)): r = order2[begin[part][:, None] + np.arange(k)]; on[r] = ((np.einsum("gia,gja->gij", ed[r], ed[r]) < -.6) & (el[r][:, None, :] > el[r][:, :, None] * .30)).any(-1)
    cut &= on[:len(L)] | on[len(L):] | (far < L * .012) | lined
    loose = np.flatnonzero(cut & (count == 1))  # an open edge stays straight if another point lies on it, or a gap would open there
    if len(loose):
        pts = P.reshape(-1, 3)[first]; k = KDTree(nv); [k.insert(p, i) for i, p in enumerate(pts)]; k.balance()
        for i in loose:
            for p, _, r in k.find_range(Vector((A[i] + B[i]) / 2), L[i] * .49):
                w = np.array(p) - A[i]; s = w @ dh[i]
                if np.linalg.norm(w - dh[i] * s) < max(1e-5, L[i] * 1e-3): cut[i] = False; break
    # Four-sided faces: a b c is the triangle on one side of the diagonal, b a d the one on the other side
    E = e.reshape(n, 3); f, g, k, l = one // 3, two // 3, one % 3, two % 3; fold = ~lined & (dot(F[f], F[g]) > .70) & (np.abs(dot(out, unit(F[f] + F[g]))) < far * .5); d4 = np.flatnonzero((count == 2) & (kind[f] == k) & (kind[g] == l)); f, g, k, l = f[d4], g[d4], k[d4], l[d4]; mate = np.arange(n); mate[f], mate[g] = g, f
    def apart(out, cut):
        """The small triangles, how many edges were cut, and the triangles in which one of the small ones has turned over."""
        lean = np.zeros((n, 3, 3)); slip = np.zeros((n, 3, 2)); way = np.full(len(d4), -1)
        if len(d4):
            sides = np.stack([E[g, (l + 1) % 3], E[g, (l + 2) % 3], E[f, (k + 1) % 3], E[f, (k + 2) % 3]], 1); c4 = cut[sides]; o1, o2 = (k + 2) % 3, (l + 2) % 3; out[d4] = (out * cut[:, None])[sides].sum(1) / 2 + (P[f, o1] + P[g, o2] - A[d4] - B[d4]) / 4; cut[d4] = np.abs(dot(out[d4], unit(F[f] + F[g]))) > tol
            for t, x, w, m in ((f, k, g, o2), (g, l, f, o1)): slip[t, x] = (U[t, (x + 2) % 3] + U[w, m] - U[t, x] - U[t, (x + 1) % 3]) / 4; lean[t, x] = N[f, o1] + N[g, o2]
            for r in 0, 1: way[c4[:, r] & c4[:, r + 2] & ~c4[:, 1 - r] & ~c4[:, 3 - r]] = r
            cut[d4[way >= 0]] = False
        if not cut.any(): return None
        mid = (A + B) / 2 + out; s = cut[e].reshape(n, 3); pick = lambda a: np.concatenate([a, a[:, [1, 2, 0]]], 1); PM = mid[e].reshape(n, 3, 3); NM = unit(N + N2 + lean); UM = (U + np.roll(U, -1, 1)) / 2 + slip; C = [np.concatenate(x, 1) for x in ((P, PM), (N, NM), (U, UM))]  # corners 0 1 2, middles 3 (0-1) 4 (1-2) 5 (2-0)
        code = s @ np.array([1, 2, 4]); code[f[way >= 0]] = code[g[way >= 0]] = -1; tri, src, diag = [], [], []
        def add(rows, *faces, still=None): [(tri.append(np.tile(x, (len(rows), 1))), src.append(np.repeat(rows[:, None], 3, 1)), diag.append(np.full(len(rows), -1) if still is None else still[i][kind[rows]])) for i, x in enumerate(faces)]
        from_, corner = np.stack([f, g, f, f, g, g, f, f], 1), np.stack([k, (l + 2) % 3, (k + 1) % 3, (k + 2) % 3, 3 + (l + 1) % 3, 3 + (l + 2) % 3, 3 + (k + 1) % 3, 3 + (k + 2) % 3], 1)  # a d b c and the middles of a-d d-b b-c c-a
        for r, faces in enumerate((((0, 4, 6), (0, 6, 3), (4, 1, 2), (4, 2, 6)), ((0, 1, 5), (0, 5, 7), (7, 5, 2), (7, 2, 3)))): [(tri.append(corner[way == r][:, x]), src.append(from_[way == r][:, x]), diag.append(np.full((way == r).sum(), 2 - i % 2 * 2))) for i, x in enumerate(faces)]
        for r in range(3):
            c0, c1, c2, m0, m1, m2 = r, (r + 1) % 3, (r + 2) % 3, 3 + r, 3 + (r + 1) % 3, 3 + (r + 2) % 3
            rows = np.flatnonzero(code == 1 << r); add(rows, (c0, m0, c2), (m0, c1, c2)); rows = np.flatnonzero(code == (1 << r | 1 << (r + 1) % 3)); short = np.linalg.norm(C[0][rows, c0] - C[0][rows, m1], axis=1) < np.linalg.norm(C[0][rows, m0] - C[0][rows, c2], axis=1); add(rows, (m0, c1, m1)); add(rows[short], (c0, m0, m1), (c0, m1, c2)); add(rows[~short], (c0, m0, c2), (m0, m1, c2))
        add(np.flatnonzero(code == 7), (0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5), still=np.array([[0, 1, 2, -1], [0, 1, 2, -1], [0, 1, 2, -1], [1, 2, 0, -1]])); add(np.flatnonzero(code == 0), (0, 1, 2), still=np.array([[0, 1, 2, -1]])); T, S, D = np.concatenate(tri), np.concatenate(src), np.concatenate(diag); keep = np.argsort(S[:, 0], kind="stable"); T, S, D = T[keep], S[keep], D[keep]
        small = C[0][S, T]; c = np.cross(small[:, 1] - small[:, 0], small[:, 2] - small[:, 0]); over = np.unique(S[dot(c, F[S[:, 0]]) < np.linalg.norm(c, axis=1) * .1, 0])
        return dict(P=small.astype(np.float32), N=unit(C[1][S, T]).astype(np.float32), U=C[2][S, T].astype(np.float32), M=M[S[:, 0]], D=D, **{k: q[k][S].all(1) for k in ("H", "S") if k in q}), int(cut.sum()), over
    # The points of a shape that was cut out of a solid do not form lines. An edge that follows one there swings sideways, over the thin triangles next to it: it stays straight.
    while True:
        new = apart(out.copy(), cut.copy())
        if new is None: return q, 0
        near = np.zeros(len(count), bool); near[E[new[2]]] = near[E[mate[new[2]]]] = True; near &= fold & cut
        if not near.any(): return new[:2]
        cut = cut & ~near
def rounded(q, tol, budget, rounds=5):
    """Refines until no arc is further than tol metres from its chord. When that takes more triangles than the budget allows, the smallest arcs stay as they are."""
    q = {"S": np.zeros(len(q["P"]), bool), **q, "D": fours(q)}
    for _ in range(rounds):
        t = tol
        while True:
            new, k = split(q, t)
            if len(new["P"]) <= budget: break
            t *= 1.6
        if not k: break
        q = new
    return q
def hidden(q, block, reach, seed=3):
    """True for triangles that cannot see further than `reach`: the backs of plates, and all that is buried in other parts. block = a BVHTree of the whole model. Large triangles are looked at in many places."""
    P = q["P"].astype(float); c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(c, axis=1) / 2; F = unit(c); r = np.random.default_rng(seed); D = unit(r.normal(size=(6000, 3))); a, b = r.random((2, 6000)); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]; out = np.ones(len(P), bool); rays = np.clip(64 + area / reach ** 2 * 9000, 64, 6000).astype(int); W = np.column_stack([1 - a - b, a, b]) * .96 + .04 / 3; lift = reach * 2e-3
    for i in range(len(P)):
        if area[i] < 1e-14: continue
        for j in range(rays[i]):
            k = D[j] @ F[i]
            if abs(k) < .06: continue
            if block.ray_cast(Vector(W[j] @ P[i] + F[i] * lift), Vector(D[j] if k > 0 else -D[j]), reach)[0] is None: out[i] = False; break
    return out
def traits(q):
    """For every triangle: the long direction of its part (for wood grain) and a random number of the part."""
    first, v = ids(q["P"]); T = v.reshape(-1, 3); key = labels(T, len(first)); n = key.max() + 1; P = q["P"].astype(float); c = P.mean(1); w = np.maximum(np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1), 1e-12); tot = np.bincount(key, w, n); m = np.stack([np.bincount(key, w * c[:, i], n) for i in range(3)], 1) / tot[:, None]; X = (P - m[key][:, None]).reshape(-1, 3); k3, w3 = np.repeat(key, 3), np.repeat(w, 3)
    C = np.stack([np.stack([np.bincount(k3, w3 * X[:, i] * X[:, j], n) for j in range(3)], 1) for i in range(3)], 1); _, E = np.linalg.eigh(C); axis = E[:, :, 2]; axis *= np.sign(axis[np.arange(n), np.abs(axis).argmax(1)])[:, None]; return axis[key], np.random.default_rng(5).random(n)[key]
def build(name, q, materials):
    n = len(q["P"]); first, v = ids(q["P"]); me = bpy.data.meshes.new(name); me.vertices.add(len(first)); me.vertices.foreach_set("co", q["P"].reshape(-1, 3)[first].astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set("vertex_index", v.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
    for m in materials: me.materials.append(m)
    me.polygons.foreach_set("material_index", q["M"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.uv.foreach_set("vector", q["U"].astype(np.float32).ravel()); me.uv_layers.new(name="Hero"); me.normals_split_custom_set(q["N"].reshape(-1, 3).astype(np.float32)); return me
def weld(q, least=2e-6):
    """Points that are a hair apart become one, like the first and the last point of a turned shape. Otherwise the seam counts as the rim of an open surface, and a bottle gets a bulge there."""
    first, v = ids(q["P"]); P = q["P"].reshape(-1, 3)[first].astype(float); near = max(least, float((P.max(0) - P.min(0)).max()) * 4e-7); k = KDTree(len(P)); [k.insert(p, i) for i, p in enumerate(P)]; k.balance(); to = np.arange(len(P))
    for i, p in enumerate(P):
        if to[i] == i: [to.__setitem__(j, i) for _, j, _ in k.find_range(p, near) if j > i and to[j] == j]
    return {**q, "P": P[to][v].reshape(-1, 3, 3).astype(np.float32)}
def clean(q):
    """Without the seams of turned shapes, without triangles that have no surface, and without doubles."""
    q = weld(q); P = q["P"].astype(float); area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); ok = area > 1e-12; _, v = ids(P); T = np.sort(v.reshape(-1, 3), 1); ok &= (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]); key = np.column_stack([v.reshape(-1, 3)[np.arange(len(T))[:, None], (np.argmin(v.reshape(-1, 3), 1)[:, None] + np.arange(3)) % 3]]); _, i = np.unique(key, axis=0, return_index=True); one = np.zeros(len(T), bool); one[i] = True; ok &= one; return {k: a[ok] for k, a in q.items()}

# ---------------------------------------------------------------- texture layout
def get(o, layer="Hero"): a = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[layer].uv.foreach_get("vector", a); return a.reshape(-1, 3, 2).astype(float)
def put(o, u, layer="Hero"): o.data.uv_layers[layer].uv.foreach_set("vector", u.astype(np.float32).ravel()); o.data.update()
def islands(o, u): _, v = ids(corners(o, ())["P"]); key = np.column_stack([v, np.round(u.reshape(-1, 2) * 1e6)]).astype(np.int64); k = np.unique(key, axis=0, return_inverse=True)[1].ravel(); return labels(k.reshape(-1, 3), k.max() + 1)
def unwrap(objects, weight, margin=.0012):
    """Cuts the surface into flat pieces and packs them into one square. weight(object) = how much sharper than usual each triangle should be; a piece takes the average.
    The materials are away meanwhile: Blender corrects for the shape of the picture in the active material, and that stretches every piece it rotates."""
    kept = {o: list(o.data.materials) for o in objects}; [o.data.materials.__setitem__(i, None) for o in objects for i in range(len(o.data.materials))]; total = lay(objects, weight, margin); [o.data.materials.__setitem__(i, x) for o, m in kept.items() for i, x in enumerate(m)]
    d = [(lambda u, P: (np.abs(np.cross(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])), np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)))(get(o), corners(o, ())["P"].astype(float)) for o in objects]; s, a = (np.concatenate(x) for x in zip(*d)); say(f"layout: {total} pieces, {s.sum() / 2:.0%} of the texture used, {math.sqrt(s.sum() / a.sum()):.3f} of its width a metre"); return math.sqrt(s.sum() / a.sum())
