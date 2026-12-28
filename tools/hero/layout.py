"""Lays the surface of a model out flat, with few and large pieces.
Every piece needs a strip of empty texture around it. A bicycle cut into 45,000 pieces spends nearly the whole texture on those strips, so
1. charts() joins neighbouring triangles into smooth patches that can be flattened without much stretch,
2. flatten() lets Blender unroll each patch,
3. nets() folds patches out along the edges they share, like the net of a box, as long as nothing overlaps and the net fills its rectangle well,
4. chop() cuts hoops and arcs that would waste their rectangle,
5. pack() finds the largest scale at which everything fits, small pieces also into the holes of large ones."""
import bpy, math, numpy as np
from bake import corners, say
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
dot = lambda a, b: (a * b).sum(-1)
cross2 = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
def weld(P): q = (P.reshape(-1, 3).astype(np.float32) + 0.).copy(); f, v = np.unique(q.view(np.dtype((np.void, 12))).ravel(), return_index=True, return_inverse=True)[1:]; return len(f), v.reshape(-1, 3)
def joined(a, b, n):
    """Number of the group for n things, of which a[i] and b[i] belong together."""
    lab = np.arange(n)
    while True:
        m = np.minimum(lab[a], lab[b]); new = lab.copy(); np.minimum.at(new, lab[a], m); np.minimum.at(new, lab[b], m); new = new[new]
        if (new == lab).all(): return np.unique(lab, return_inverse=True)[1].ravel()
        lab = new
class Skin:
    """Triangles of one object with their neighbours: f1, f2 = the two sides of every inner edge, k1, k2 = which edge of the triangle it is."""
    def __init__(s, o, weight):
        s.o = o; P = s.P = corners(o, ())["P"].astype(float); s.n = len(P); s.nv, s.v = weld(P); c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s.area = np.maximum(np.linalg.norm(c, axis=1) / 2, 1e-16); s.F = unit(c); s.w = weight
        a, b = s.v, np.roll(s.v, -1, 1); key = (np.minimum(a, b) * s.nv + np.maximum(a, b)).ravel(); order = np.argsort(key, kind="stable"); k = key[order]; first = np.r_[True, k[1:] != k[:-1]]; begin = np.flatnonzero(first); count = np.diff(np.r_[begin, len(k)]); two = begin[count == 2]; h1, h2 = order[two], order[two + 1]
        s.f1, s.f2, s.k1, s.k2 = h1 // 3, h2 // 3, h1 % 3, h2 % 3; s.va, s.vb = a.ravel()[h1], b.ravel()[h1]; ok = (b.ravel()[h2] == s.va) & (s.f1 != s.f2); d = np.roll(P, -1, 1) - P; s.len3 = np.linalg.norm(d, axis=2); s.len = s.len3[s.f1, s.k1]; s.bend = np.degrees(np.arccos(np.clip(dot(s.F[s.f1], s.F[s.f2]), -1, 1)))
        for x in "f1", "f2", "k1", "k2", "va", "vb", "len", "bend": setattr(s, x, getattr(s, x)[ok])
        e = unit(d); inside = np.arccos(np.clip(-dot(e, np.roll(e, 1, 1)), -1, 1)); s.missing = 2 * math.pi - np.bincount(s.v.ravel(), inside.ravel(), s.nv); edge = np.ones((s.n, 3), bool); edge[s.f1, s.k1] = edge[s.f2, s.k2] = False; s.open = np.zeros(s.nv, bool); s.open[s.v[edge]] = True; s.open[np.roll(s.v, -1, 1)[edge]] = True
def charts(s, tiny, spread=62., turn=60., crease=35.):
    """Number of the patch for every triangle. All normals of a patch lie within `spread` degrees of its middle, and it bends in two directions at once by at most `turn` degrees. tiny = area below which a patch may break these rules a little, to disappear in a neighbour."""
    lab = joined(s.f1[s.bend < .05], s.f2[s.bend < .05], s.n); K = lab.max() + 1; A = np.bincount(lab, s.area, K); axis = unit(np.stack([np.bincount(lab, s.area * s.F[:, i], K) for i in range(3)], 1)); half = np.zeros(K); logw = np.bincount(lab, s.area * np.log(s.w), K) / A; bent = np.zeros(K); per = np.bincount(np.repeat(lab, 3), s.len3.ravel(), K)
    inner = lab[s.f1] == lab[s.f2]; per -= 2 * np.bincount(lab[s.f1][inner], s.len[inner], K); live = np.flatnonzero(~inner); corner = s.v.ravel(); rounds = 0
    while len(live):
        i, j = lab[s.f1[live]], lab[s.f2[live]]; out = i != j; live, i, j = live[out], i[out], j[out]
        if not len(live): break
        lo, hi = np.minimum(i, j), np.maximum(i, j); key, pair = np.unique(lo * K + hi, return_inverse=True); pair = pair.ravel(); I, J = key // K, key % K; m = len(key); L = np.bincount(pair, s.len[live], m); E = np.bincount(pair, minlength=m); bend = np.bincount(pair, s.len[live] * s.bend[live], m) / np.maximum(L, 1e-20)
        q = np.unique(np.concatenate([pair * s.nv + s.va[live], pair * s.nv + s.vb[live]])); arcs = np.bincount(q // s.nv, minlength=m) - E
        # points that would come to lie inside the patch, and how far they are from flat
        on = np.unique(np.concatenate([s.va[live], s.vb[live]])); small = np.full(s.nv, K); big = np.full(s.nv, -1); lc = np.repeat(lab, 3); np.minimum.at(small, corner, lc); np.maximum.at(big, corner, lc); mixed = np.zeros(s.nv, bool); mixed[corner[(lc != small[corner]) & (lc != big[corner])]] = True; on = on[~mixed[on] & ~s.open[on]]; at = np.searchsorted(key, small[on] * K + big[on]); hit = (at < m) & (key[np.minimum(at, m - 1)] == small[on] * K + big[on]); gain = np.bincount(at[hit], s.missing[on[hit]], m)
        apart = np.degrees(np.arccos(np.clip(dot(axis[I], axis[J]), -1, 1))); wide = np.maximum(np.maximum(half[I], half[J]), (half[I] + half[J] + apart) / 2); bows = np.degrees(np.abs(bent[I] + bent[J] + gain)); least = np.minimum(A[I], A[J]); loose = least < tiny; share = L / np.maximum(np.minimum(per[I], per[J]), 1e-20); dw = np.abs(logw[I] - logw[J])
        ok = (arcs <= 1) & (wide <= np.where(loose, 80., spread)) & (bows <= np.where(loose, 120., turn)) & (bend <= np.where(loose, 100., crease)) & ((dw < .25) | loose); cost = np.where(ok, wide / spread + .9 * (1 - np.minimum(share, 1)) + .4 * bend / crease + dw + np.arange(m) * 1e-9, np.inf)
        best = np.full(K, np.inf); np.minimum.at(best, I, cost); np.minimum.at(best, J, cost); go = np.flatnonzero(ok & (cost == best[I]) & (cost == best[J]))
        if not len(go): break
        a, b = I[go], J[go]; t = np.clip((wide[go] - half[a]) / np.maximum(apart[go], 1e-9), 0, 1); held = wide[go] <= half[a] + 1e-9; over = wide[go] <= half[b] + 1e-9; t = np.where(held, 0, np.where(over, 1, t)); ang = np.radians(apart[go]); si = np.maximum(np.sin(ang), 1e-9); new = np.where((ang < 1e-5)[:, None], axis[a], axis[a] * (np.sin((1 - t) * ang) / si)[:, None] + axis[b] * (np.sin(t * ang) / si)[:, None])
        axis[a] = unit(new); half[a] = wide[go]; logw[a] = (logw[a] * A[a] + logw[b] * A[b]) / (A[a] + A[b]); A[a] += A[b]; bent[a] += bent[b] + gain[go]; per[a] += per[b] - 2 * L[go]
        to = np.arange(K); to[b] = a; kept = np.ones(K, bool); kept[b] = False; new = np.cumsum(kept) - 1; lab = new[to[lab]]; K = int(kept.sum()); A, axis, half, logw, bent, per = A[kept], axis[kept], half[kept], logw[kept], bent[kept], per[kept]; rounds += 1
    return lab
def flatten(skins, labs):
    """Texture coordinates in metres for the corners of every triangle, patch by patch, from Blender's own unwrapping."""
    bpy.ops.object.select_all(action="DESELECT")
    for s, lab in zip(skins, labs):
        s.o.select_set(True); me = s.o.data; me.uv_layers.active = me.uv_layers["Hero"]; e = np.empty(s.n * 3, np.int32); me.loops.foreach_get("edge_index", e); seam = np.ones(len(me.edges), bool); n = len(seam); count = np.bincount(e, minlength=n); low, high = np.full(n, 1 << 40), np.full(n, -1); q = np.repeat(lab, 3); np.minimum.at(low, e, q); np.maximum.at(high, e, q); seam = (low != high) | (count != 2); me.edges.foreach_set("use_seam", seam)
    bpy.context.view_layer.objects.active = skins[0].o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="CONFORMAL", fill_holes=False, correct_aspect=False, margin=0); bpy.ops.object.mode_set(mode="OBJECT"); out = []; bad = total = 0
    for s, lab in zip(skins, labs):
        u = np.empty(s.n * 6, np.float32); s.o.data.uv_layers["Hero"].uv.foreach_get("vector", u); u = u.reshape(-1, 3, 2).astype(float); K = lab.max() + 1
        # a patch that came out folded or badly stretched is seen straight from its front instead
        N = unit(np.stack([np.bincount(lab, s.area * s.F[:, i], K) for i in range(3)], 1)); x = unit(np.cross(N, np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]))); y = np.cross(N, x); mid = np.stack([np.bincount(lab, s.area * s.P.mean(1)[:, i], K) for i in range(3)], 1) / np.bincount(lab, s.area, K)[:, None]; q = s.P - mid[lab][:, None]; plain = np.stack([dot(q, x[lab][:, None]), dot(q, y[lab][:, None])], -1)
        def judge(u):
            c = cross2(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]) / 2; g = np.sqrt(np.bincount(lab, s.area, K) / np.maximum(np.bincount(lab, np.abs(c), K), 1e-20)); u = u * g[lab][:, None, None]; c = c * g[lab] ** 2; r = c / s.area; return u, np.bincount(lab, s.area * (r <= .02), K) / np.bincount(lab, s.area, K), np.bincount(lab, s.area * (np.maximum(r, 1 / np.maximum(r, .05)) > 3.), K) / np.bincount(lab, s.area, K)
        u, flip, far = judge(u); plain, flip2, far2 = judge(plain); use = (flip + .5 * far) > (flip2 + .5 * far2) + .01; u = np.where(use[lab][:, None, None], plain, u); bad += int(use.sum()); total += K; out.append(u)
    say(f"layout: {total} patches, {bad} of them seen straight from the front"); return out
def crosses(a, b, eps):
    """True if a line of a = (x1, y1, x2, y2) really crosses one of b."""
    if not len(a) or not len(b): return False
    p, q, r, t = a[:, None, :2], a[:, None, 2:], b[None, :, :2], b[None, :, 2:]; d, e = q - p, t - r; h1, h2 = cross2(d, r - p), cross2(d, t - p); h3, h4 = cross2(e, p - r), cross2(e, q - r); la, lb = np.linalg.norm(d, axis=-1) * eps, np.linalg.norm(e, axis=-1) * eps
    return bool((((h1 > la) & (h2 < -la)) | ((h1 < -la) & (h2 > la))).__and__(((h3 > lb) & (h4 < -lb)) | ((h3 < -lb) & (h4 > lb))).any())
def inside(p, tris):
    """True if one of the points lies in one of the triangles."""
    if not len(p) or not len(tris): return False
    a, b, c = tris[None, :, 0], tris[None, :, 1], tris[None, :, 2]; q = p[:, None]; return bool(((cross2(b - a, q - a) > 0) & (cross2(c - b, q - b) > 0) & (cross2(a - c, q - c) > 0)).any())
TURNS = np.radians(np.arange(0, 90, 5.)); DIRS = np.stack([np.cos(TURNS), np.sin(TURNS)]), np.stack([-np.sin(TURNS), np.cos(TURNS)])
def frame(p, strip):
    """Area of the smallest rectangle around points, with the empty strip, and its direction."""
    x, y = p @ DIRS[0], p @ DIRS[1]; a = (np.ptp(x, axis=0) + strip) * (np.ptp(y, axis=0) + strip); i = int(a.argmin()); return a[i], TURNS[i]
def nets(s, lab, u, strip, slack):
    """Folds patches out along shared edges. u changes in place; gives the number of the net for every patch. strip = width of the empty border in the units of u."""
    K = lab.max() + 1; order = np.argsort(lab, kind="stable"); begin = np.r_[0, np.cumsum(np.bincount(lab, minlength=K))]; faces = [order[begin[i]:begin[i + 1]] for i in range(K)]; i, j = lab[s.f1], lab[s.f2]; edge = i != j; border = np.ones((s.n, 3), bool); same = ~edge; border[s.f1[same], s.k1[same]] = border[s.f2[same], s.k2[same]] = False
    group = list(range(K)); member = {k: [k] for k in range(K)}; nxt = np.array([1, 2, 0])
    def rim(k): f = faces[k]; r, c = np.nonzero(border[f]); return np.concatenate([u[f[r], c], u[f[r], nxt[c]]], 1)
    R = {k: rim(k) for k in range(K)}; box = {k: frame(R[k].reshape(-1, 2), strip)[0] for k in range(K)}; e = np.flatnonzero(edge); swap = i[e] > j[e]; lo, hi = np.where(swap, j[e], i[e]), np.where(swap, i[e], j[e]); ka, kb = np.where(swap, s.k2[e], s.k1[e]), np.where(swap, s.k1[e], s.k2[e]); fa, fb = np.where(swap, s.f2[e], s.f1[e]), np.where(swap, s.f1[e], s.f2[e]); key = lo * K + hi; o = np.argsort(key, kind="stable"); cut = np.flatnonzero(np.r_[True, key[o][1:] != key[o][:-1]]) if len(o) else np.empty(0, int); parts = np.split(o, cut[1:]) if len(o) else []
    length = s.len[e]; per = np.array([np.linalg.norm(R[k][:, 2:] - R[k][:, :2], axis=1).sum() for k in range(K)]); score = [length[p].sum() * (1 + length[p].sum() / min(per[lo[p[0]]], per[hi[p[0]]])) for p in parts]
    for t in np.argsort(-np.array(score)) if parts else []:
        p = parts[t]; a, b = int(lo[p[0]]), int(hi[p[0]]); ga, gb = group[a], group[b]
        if ga == gb: continue
        fA, cA, fB, cB = fa[p], ka[p], fb[p], kb[p]
        if len(R[ga]) < len(R[gb]): ga, gb, fA, cA, fB, cB = gb, ga, fB, cB, fA, cA
        X = np.concatenate([u[fA, cA], u[fA, nxt[cA]]]); Y = np.concatenate([u[fB, nxt[cB]], u[fB, cB]]); mx, my = X.mean(0), Y.mean(0); x, y = X - mx, Y - my; c, d = (x * y).sum(), cross2(y, x).sum(); h = math.hypot(c, d)
        if h < 1e-18: continue
        co, si = c / h, d / h; M = np.array([[co, si], [-si, co]]); err = np.linalg.norm(y @ M - x, axis=1).max(); step = np.linalg.norm(u[fA, nxt[cA]] - u[fA, cA], axis=1).mean()
        if err > min(.22 * step, strip * .5): continue
        move = lambda q: (q.reshape(-1, 2) - my) @ M + mx; r = move(R[gb]).reshape(-1, 4); A = R[ga]; both, _ = frame(np.concatenate([A.reshape(-1, 2), r.reshape(-1, 2)]), strip)
        if both > slack * (box[ga] + box[gb]): continue
        lo2, hi2 = r.reshape(-1, 2).min(0) - 1e-9, r.reshape(-1, 2).max(0) + 1e-9; near = A[(np.maximum(A[:, :2], A[:, 2:]) >= lo2).all(1) & (np.minimum(A[:, :2], A[:, 2:]) <= hi2).all(1)]; eps = max(err * 1.5, step * 1e-3)
        if len(near) * len(r) > 6000000 or crosses(near, r, eps): continue
        fb_ = np.concatenate([faces[k] for k in member[gb]]); fa_ = np.concatenate([faces[k] for k in member[ga]]); ub = move(u[fb_]).reshape(-1, 3, 2); ca, cb = u[fa_].mean(1), ub.mean(1); hit = ((ca >= lo2) & (ca <= hi2)).all(1); la, ha = A.reshape(-1, 2).min(0), A.reshape(-1, 2).max(0); hit2 = ((cb >= la) & (cb <= ha)).all(1); some = lambda q, m: q if len(q) <= m else q[np.linspace(0, len(q) - 1, m).astype(int)]
        ta = u[fa_]; ta = ta[(ta.max(1) >= lo2).all(1) & (ta.min(1) <= hi2).all(1)]
        if inside(some(cb[hit2], 400), some(ta, 20000)) or inside(some(ca[hit], 400), some(ub, 20000)): continue
        u[fb_] = ub; gone = member.pop(gb); member[ga] += gone
        for k in gone: group[k] = ga
        # the two sides of the fold take the same points, so that they count as one piece
        ids_ = np.concatenate([s.v[fA, cA], s.v[fA, nxt[cA]]]); q, first = np.unique(ids_, return_index=True); side = faces[lab[fB[0]]]; vv = s.v[side]; at = np.minimum(np.searchsorted(q, vv), len(q) - 1); m = q[at] == vv; new = u[side]; new[m] = X[first][at[m]]; u[side] = new
        R[ga] = np.concatenate([A, r]); del R[gb]; box[ga] = both; del box[gb]
    return np.unique(np.array(group), return_inverse=True)[1].ravel()
def chop(s, net, u, strip, most, least=.80):
    """Cuts long bent pieces in two where the halves need clearly less room than the whole: a mudguard or a hoop fills only a small part of its rectangle. What is longer than `most` is always cut, because it would not fit into the picture."""
    same = net[s.f1] == net[s.f2]; a, b, ka, kb = s.f1[same], s.f2[same], s.k1[same], s.k2[same]; nxt = np.array([1, 2, 0]); tied = np.abs(u[a, ka] - u[b, nxt[kb]]).max(1) + np.abs(u[a, nxt[ka]] - u[b, kb]).max(1) < 1e-6 * max(1, np.abs(u).max()); a, b = a[tied], b[tied]; o = np.argsort(net[a], kind="stable"); a, b = a[o], b[o]; n = net.max() + 1; ea = np.r_[0, np.cumsum(np.bincount(net[a], minlength=n))]; order = np.argsort(net, kind="stable"); ef = np.r_[0, np.cumsum(np.bincount(net, minlength=n))]; new = net.copy(); at = np.zeros(s.n, int); top = n
    todo = [(order[ef[k]:ef[k + 1]], a[ea[k]:ea[k + 1]], b[ea[k]:ea[k + 1]]) for k in range(n)]; tri = np.abs(cross2(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0])) / 2
    while todo:
        f, x, y = todo.pop(); p = u[f].reshape(-1, 2); room, t = frame(p, strip)
        d = np.array([math.cos(t), math.sin(t)]); e = np.array([-d[1], d[0]]); d, e = (d, e) if np.ptp(p @ d) > np.ptp(p @ e) else (e, d); long = np.ptp(p @ d) > most
        if len(f) < 2 or tri[f].sum() > .55 * room and not long: continue
        c = u[f].mean(1); ax, ay = c @ d, c @ e; w = tri[f]; at[f] = np.arange(len(f)); best = None
        def level(v, k): o = np.argsort(v); r = np.cumsum(w[o]) / w.sum() * k; out = np.empty(len(v), int); out[o] = np.minimum(r.astype(int), k - 1); return out
        box_ = (p.min(0) + p.max(0)) / 2; sector = lambda k: ((np.arctan2((c - box_) @ e, (c - box_) @ d) / (2 * math.pi) + .5 / k) * k).round().astype(int) % k
        for cutting in (level(ax, 2), level(ax, 3), sector(4), sector(6), sector(8)):
            keep = cutting[at[x]] == cutting[at[y]]; lab = joined(at[x[keep]], at[y[keep]], len(f)); m = lab.max() + 1
            if not 1 < m <= 16: continue
            parts = [f[lab == i] for i in range(m)]; rooms = sum(frame(u[g].reshape(-1, 2), strip)[0] for g in parts) * (1 + .02 * m)
            if (long or rooms < least * room) and (best is None or rooms < best[0]): best = rooms, parts, lab, keep
        if best is None: continue
        _, parts, lab, keep = best
        for i, g in enumerate(parts):
            if i: new[g] = top; top += 1
            within = keep & (lab[at[x]] == i); todo.append((g, x[within], y[within]))
    return np.unique(new, return_inverse=True)[1].ravel()
def empty(t, size, n=40):
    """Up to three large empty rectangles between the triangles t of a piece that is size = (width, height) large: the room inside a ring or beside an arc."""
    cell = max(size) / n; w, h = max(1, math.ceil(size[0] / cell)), max(1, math.ceil(size[1] / cell)); full = np.zeros((w + 2, h + 2), bool); a, e1, e2 = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; need = np.maximum(2, np.ceil(np.maximum(np.linalg.norm(e1, axis=1), np.linalg.norm(e2, axis=1)) / cell * 1.5)).astype(int) + 1
    for k in np.unique(need):
        g = np.linspace(0, 1, k); x, y = np.meshgrid(g, g); f = x + y <= 1.0001; x, y = x[f], y[f]; m = need == k; q = ((a[m][:, None] + e1[m][:, None] * x[None, :, None] + e2[m][:, None] * y[None, :, None]) / cell).astype(int); full[np.clip(q[..., 0], 0, w - 1) + 1, np.clip(q[..., 1], 0, h - 1) + 1] = True
    full = full | np.roll(full, 1, 0) | np.roll(full, -1, 0); full = (full | np.roll(full, 1, 1) | np.roll(full, -1, 1))[1:-1, 1:-1]; out = []
    for _ in range(3):
        run = np.zeros(h, int); best = (0,)
        for x in range(w):
            run = np.where(full[x], 0, run + 1); stack = []
            for y in range(h + 1):
                v = run[y] if y < h else 0; start = y
                while stack and stack[-1][1] >= v:
                    start, tall = stack.pop(); area = tall * (y - start)
                    if area > best[0]: best = area, x - tall + 1, start, tall, y - start
                stack.append((start, v))
        if best[0] < w * h * .04: break
        _, x, y, a_, b_ = best; full[x:x + a_, y:y + b_] = True; out.append((x * cell, y * cell, min(a_ * cell, size[0] - x * cell), min(b_ * cell, size[1] - y * cell)))  # the last cell can reach past the edge of the piece
    return out
def place(w, h, holes, G, strip=0):
    """Puts rectangles, measured in cells and standing upright, into a square of G cells, the tallest first. holes = {number: empty rectangles inside it}. Gives the lower left corners and which ones lie on their side, or None if they do not fit."""
    n = len(w); X, Y, T = np.empty(n, int), np.empty(n, int), np.zeros(n, bool); sky = np.zeros(G, np.int64); free = np.empty((0, 4), np.int64); least = int(w.min())
    for i in np.argsort(-h * 100000 - w, kind="stable"):
        a, b = int(w[i]), int(h[i]); spot = None
        if len(free):  # the gap that is filled best
            size = free[:, 2] * free[:, 3]; s1 = np.where((free[:, 2] >= a) & (free[:, 3] >= b), size, 1 << 60); s2 = np.where((free[:, 2] >= b) & (free[:, 3] >= a), size, 1 << 60); k1, k2 = int(s1.argmin()), int(s2.argmin())
            if min(s1[k1], s2[k2]) < 1 << 60:
                T[i] = s2[k2] < s1[k1]; k = k2 if T[i] else k1; p, q = (b, a) if T[i] else (a, b); x, y, W, H = map(int, free[k]); spot = x, y; one, two = [(x + p, y, W - p, H), (x, y + q, p, H - q)], [(x + p, y, W - p, q), (x, y + q, W, H - q)]; big = lambda r: max(v[2] * v[3] for v in r); rest = one if big(one) > big(two) else two; free = np.delete(free, k, 0)
        if spot is None:
            m, k = sky, 1
            while k * 2 <= a: m = np.maximum(m[:len(m) - k], m[k:]); k *= 2
            m = np.maximum(m[:G - a + 1], m[a - k:a - k + G - a + 1]) if a > k else m[:G - a + 1]; C = np.r_[0, np.cumsum(sky)]; x = int((2 * m - (C[a:] - C[:G - a + 1]) / a).argmin()); y = int(m[x]); spot = x, y
            if y + b > G: return None
            low = sky[x:x + a]; e = np.flatnonzero(np.diff(low)) + 1; e = np.r_[0, e, a]; rest = [(x + int(p), int(low[p]), int(q - p), y - int(low[p])) for p, q in zip(e, e[1:]) if low[p] < y]; sky[x:x + a] = y + b
        X[i], Y[i] = spot; rest = rest + [(spot[0] + (int(h[i]) - strip - hy - hh if T[i] else hx), spot[1] + (hx if T[i] else hy), hh if T[i] else hw, hw if T[i] else hh) for hx, hy, hw, hh in holes.get(int(i), [])]; rest = [r for r in rest if r[2] >= least and r[3] >= least]
        if rest: free = np.concatenate([free, np.array(rest, np.int64)])
    return X, Y, T
def pack(sizes, inner, margin):
    """The largest scale at which all rectangles fit into the unit square: (scale, corners, turned)."""
    n = len(sizes); G = 8192 if n > 1500 else 4096; strip = max(1, round(margin * G)); lo, hi, best = 0., G / math.sqrt((sizes[:, 0] * sizes[:, 1]).sum()), None; k = hi * .85
    for step in range(60):
        w, h = (np.ceil(sizes[:, i] * k).astype(int) + strip for i in (0, 1)); found = None
        if w.max() <= G and h.max() <= G: found = place(w, h, {i: [(math.ceil(x * k), math.ceil(y * k), int(a * k), int(b * k)) for x, y, a, b in r] for i, r in inner.items()}, G, strip)
        if found: lo, best = k, (k / G, np.stack(found[:2], 1) / G + strip / G / 2, found[2])
        else: hi = k
        if best and (hi / lo < 1.006 or step > 8): break
        k = (lo + hi) / 2 if best else k * .88
    return best
def apart(uv, piece, margin):
    """Stops if two pieces lie on the same spot of the texture. Points all over the triangles go into cells that are smaller than the gap between two pieces, so a cell never holds points of both."""
    G = math.ceil(2 / margin); size = np.abs(cross2(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])) / 2; r = np.random.default_rng(1); n = np.floor(size * min(2. * G * G, 6e6 / max(size.sum(), .1)) + r.random(len(size))).astype(int); t = np.repeat(np.arange(len(uv)), n)
    a, b = r.random((2, len(t))); f = a + b > 1; a, b = np.where(f, 1 - a, a), np.where(f, 1 - b, b); q = uv[t, 0] + (uv[t, 1] - uv[t, 0]) * a[:, None] + (uv[t, 2] - uv[t, 0]) * b[:, None]; c = np.clip(q * G, 0, G - 1).astype(np.int64) @ (1, G); who = np.empty(G * G, np.int32); who[c] = piece[t]; bad = who[c] != piece[t]
    if bad.any(): raise SystemExit(f"Pieces lie on top of each other in the texture, in {len(np.unique(c[bad]))} cells of {G} x {G}. Look at place() and empty() in layout.py.")
def lay(objects, weight, margin):
    """Puts the finished pieces into the texture layer "Hero", each as sharp as weight(object) asks for and turned so that it fills its rectangle. Gives the number of pieces."""
    skins = [Skin(o, np.maximum(weight(o), 1e-3)) for o in objects]; whole = sum((s.area * s.w ** 2).sum() for s in skins); width = math.sqrt(whole / .62); labs = [charts(s, (margin * 2 * width) ** 2) for s in skins]; n = sum(int(l.max()) + 1 for l in labs); margin = max(.0005, margin * min(1, math.sqrt(2000 / n))); strip = margin * width; flat = flatten(skins, labs); total = 0
    sizes, inner, done = [], {}, []
    for s, lab, u in zip(skins, labs, flat):
        K = lab.max() + 1; w = np.exp(np.bincount(lab, s.area * np.log(s.w), K) / np.bincount(lab, s.area, K)); w = np.exp(np.round(np.log(w) / .1) * .1); u *= w[lab][:, None, None]; net = chop(s, nets(s, lab, u, strip, 1.06)[lab], u, strip, width * .8); n = net.max() + 1; order = np.argsort(net, kind="stable"); begin = np.r_[0, np.cumsum(np.bincount(net, minlength=n))]; done.append((s, u, order, begin, total)); total += n
        for k in range(n):  # turned into its rectangle, and that stands upright
            f = order[begin[k]:begin[k + 1]]; p = u[f].reshape(-1, 2); t = frame(p, strip)[1]; c, d = math.cos(t), math.sin(t); p = p @ np.array([[c, -d], [d, c]]); p = p if np.ptp(p[:, 1]) >= np.ptp(p[:, 0]) else p @ np.array([[0, 1], [-1, 0]]); p -= p.min(0); u[f] = p.reshape(-1, 3, 2); sizes.append(p.max(0))
    sizes = np.array(sizes); room = sizes.prod(1); say(f"layout: {total} pieces need {np.prod(sizes + strip, axis=1).sum() / whole:.2f} times their own surface")
    for s, u, order, begin, first in done:
        for k in range(len(begin) - 1):
            i = first + k; f = order[begin[k]:begin[k + 1]]
            if room[i] > whole * 2e-4 and np.abs(cross2(u[f, 1] - u[f, 0], u[f, 2] - u[f, 0])).sum() / 2 < .75 * room[i]: inner[i] = empty(u[f], sizes[i])
    scale, at, turned = pack(sizes, inner, margin); spots = []
    for s, u, order, begin, first in done:
        for k in range(len(begin) - 1):
            i = first + k; f = order[begin[k]:begin[k + 1]]; q = u[f] * scale; q = np.stack([sizes[i, 1] * scale - q[..., 1], q[..., 0]], -1) if turned[i] else q; u[f] = q + at[i]
        s.o.data.uv_layers["Hero"].uv.foreach_set("vector", u.astype(np.float32).ravel()); s.o.data.update(); net = np.empty(len(u), int); net[order] = first + np.repeat(np.arange(len(begin) - 1), np.diff(begin)); spots.append((u, net))
    apart(*(np.concatenate(x) for x in zip(*spots)), margin); return total
