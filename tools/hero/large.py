"""What large things need to stay sharp. One 8K picture for a whole house has 4 mm per pixel, so walls, roofs, and floors get pictures that repeat instead (surfaces.py), half a millimetre per pixel.
What makes them look like one place comes on top: a second texture layout with the shade of corners and eaves, and vertex colours with clouds of tone and the dirt that rain splashes up."""
import bpy, copy, math, numpy as np
import aged, shape, surfaces
from bake import say
from shape import dot, ids, labels, unit
AREA = 45.  # square metres; with more than that, one 8K picture has less than a pixel per millimetre
R_EDGE = dict(plaster=.006, boards=.003, bricks=.005, blocks=.008, andesite=.016, rock=.012, rubble=.02, corridor=.002, concrete=.010, timber=.0045, planks=.003, coated=.0025, tiles=.004, shingles=.004)  # how round the edges of boxes are, in metres
linear = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4)
hexed = lambda c: "#" + "".join(f"{round(255 * float(v)):02x}" for v in np.where(np.asarray(c) <= .0031308, np.asarray(c) * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055).clip(0, 1))
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def solid(q):
    """Without triangles that have two corners in the same place. Blender falls over them."""
    P = q["P"].astype(np.float32); ok = np.all([np.abs(P[:, i] - P[:, j]).max(1) > 1e-7 for i, j in ((0, 1), (1, 2), (2, 0))], 0); return {k: v[ok] for k, v in q.items()}
def flats(q): P = q["P"].astype(float); c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); size = np.linalg.norm(c, axis=1); return P, c / np.maximum(size, 1e-14)[:, None], size / 2
def pieces(q):
    """(number of the body of every triangle, point numbers of its corners, how many points there are). A body holds together along its edges. Two bars that only meet in a corner of a window frame stay two, and no point belongs to both."""
    v = ids(q["P"])[1].ravel(); n = len(v) // 3; T = v.reshape(n, 3); nv = int(v.max()) + 1 if n else 0
    if not n: return np.zeros(0, int), T, 0
    a, b = T.astype(np.int64).ravel(), np.roll(T, -1, 1).astype(np.int64).ravel(); e = np.unique(np.minimum(a, b) * nv + np.maximum(a, b), return_inverse=True)[1].ravel(); count = np.bincount(e); order = np.argsort(e, kind="stable"); end = np.cumsum(count); two = count == 2; A, B = [order[end[two] - 2] // 3], [order[end[two] - 1] // 3]; many = np.flatnonzero(count > 2)
    if len(many):
        P, F, _ = flats(q); X = q["P"].reshape(-1, 3).astype(float); inner = unit(P.mean(1)[:, None] - P); go = unit(np.roll(P, -1, 1) - P).reshape(-1, 3); into = unit(inner.reshape(-1, 3) - go * dot(inner.reshape(-1, 3), go)[:, None])  # from the edge towards the middle of the triangle
        for k in many:  # more than two triangles at one edge: those belong together that enclose the smallest wedge, and next to each other in the file if several do
            c = order[end[k] - count[k]:end[k]]; one, two_ = c[a[c] < b[c]], c[a[c] > b[c]]
            if not len(one) or not len(two_) or len(c) > 64: continue
            f, g = one // 3, two_ // 3; x = into[one] @ into[two_].T; y = -np.einsum("ij,kj->ik", F[f], into[two_]); wedge = np.degrees(np.arctan2(y, x)) % 360.; wedge = np.where(wedge < .5, 360., wedge); far = np.abs(f[:, None] - g[None]); used = set(), set()
            for i in np.lexsort((far.ravel(), np.round(wedge, 0).ravel())):
                i, j = divmod(int(i), len(g))
                if i in used[0] or j in used[1]: continue
                used[0].add(i); used[1].add(j); A.append(f[i:i + 1]); B.append(g[j:j + 1])
    A, B = np.concatenate(A), np.concatenate(B); lab = np.arange(n)
    while True:
        new = lab.copy(); m = np.minimum(new[A], new[B]); np.minimum.at(new, A, m); np.minimum.at(new, B, m); new = new[new]
        if (new == lab).all(): break
        lab = new
    part = np.unique(lab, return_inverse=True)[1].ravel(); own = np.unique(np.repeat(part, 3).astype(np.int64) * nv + v, return_inverse=True)[1].ravel(); return part, own.reshape(n, 3), int(own.max()) + 1
# ---------------------------------------------------------------- shape
def meet(A, B, eps):
    """True if a triangle of A and one of B overlap in the plane."""
    for X, Y in ((A, B), (B, A)): e = np.roll(X, -1, 1) - X; X_ = np.stack([-e[..., 1], e[..., 0]], -1); X_ /= np.maximum(np.linalg.norm(X_, axis=-1, keepdims=True), 1e-12); a, b = np.einsum("nki,nji->nkj", X_, X), np.einsum("nki,mji->nkmj", X_, Y); s = ((a.max(-1)[..., None] <= b.min(-1) + eps) | (b.max(-1) <= a.min(-1)[..., None] + eps)).any(1); free = s if X is A else free | s.T
    return not free.all()
def apart(q, step):
    """Parts that overlap in the same plane, like the bars of a window frame in its corners, move apart by a hair, the smaller one up. Otherwise each lies in the shade of the other, and the corner turns black."""
    P, F, area = flats(q); part, T, nv = pieces(q); d = dot(F, P[:, 0]); g = np.unique(np.round(F * 400).astype(int), axis=0, return_inverse=True)[1].ravel(); order = np.lexsort((d, g)); new = np.r_[True, (np.diff(g[order]) != 0) | (np.diff(d[order]) > step * .2)]; plane = np.empty(len(P), int); plane[order] = np.cumsum(new) - 1; moved = 0; push = {}
    for k in np.flatnonzero(np.bincount(plane) > 2):
        on = np.flatnonzero(plane == k); names, sizes = np.unique(part[on], return_inverse=True)[0], None
        if len(names) < 2: continue
        n = F[on[0]]; u = unit(np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0))); w = np.cross(n, u); flat = np.stack([P[on] @ u, P[on] @ w], -1); sets = sorted(((area[on][part[on] == p].sum(), p) for p in names), reverse=True); tri = {p: flat[part[on] == p] for p in names}; box = {p: (t.reshape(-1, 2).min(0), t.reshape(-1, 2).max(0)) for p, t in tri.items()}; rank = {}
        for i, (_, p) in enumerate(sets):
            used = set()
            for _, o in sets[:i]:
                if (np.minimum(box[p][1], box[o][1]) - np.maximum(box[p][0], box[o][0])).min() > step and len(tri[p]) * len(tri[o]) < 250000 and meet(tri[p], tri[o], step * .5): used.add(rank[o])
            rank[p] = next(r for r in range(len(sets) + 1) if r not in used)
            if rank[p]: rows = on[part[on] == p]; [push.setdefault(v, []).append(n * step * min(rank[p], 5)) for v in np.unique(T[rows])]; moved += 1
    if push:
        off = np.zeros((nv, 3))
        for v, ways in push.items():
            out = np.zeros(3)
            for m in ways:
                if out @ unit(m) < np.linalg.norm(m) * .99: out += m
            off[v] = out
        q = {**q, "P": (P + off[T]).astype(np.float32)}
    return q, moved
def boxes(q, radius):
    """Beams, posts, and slabs: boxes get narrow slanted edges that catch the light. radius = metres for every triangle, 0 where nothing may change."""
    P, F, area = flats(q); part, T, nv = pieces(q); count = np.bincount(part); r = np.asarray(radius)[q["M"]]; cand = np.flatnonzero(count == 12)
    if not len(cand): return q
    order = np.argsort(part, kind="stable"); begin = np.r_[0, np.cumsum(count)[:-1]]; idx = order[begin[cand][:, None] + np.arange(12)]; idx = idx[r[idx].min(1) > 0]
    if not len(idx): return q
    n = F[idx]; a0 = n[:, 0]; side = np.abs(np.einsum("mki,mi->mk", n, a0)) < .01; a1 = n[np.arange(len(n)), side.argmax(1)]; a2 = np.cross(a0, a1); A = np.stack([a0, a1, a2], 1); co = np.einsum("mki,mji->mkj", n, A); pr = np.einsum("mkci,mji->mkcj", P[idx], A); lo, hi = pr.min((1, 2)), pr.max((1, 2)); c, h = (lo + hi) / 2, (hi - lo) / 2; good = side.any(1) & (np.abs(co).max(2) > .9999).all(1) & (np.abs(np.abs(pr - c[:, None, None]) - h[:, None, None]) < 1e-5 + 1e-4 * h.max(1)[:, None, None, None]).all((1, 2, 3)) & (h.min(1) > .004); idx, A, c, h, co = idx[good], A[good], c[good], h[good], co[good]; m = len(idx)
    if not m: return q
    face = np.abs(co).argmax(2) * 2 + (np.take_along_axis(co, np.abs(co).argmax(2)[..., None], 2)[..., 0] < 0); rows = np.arange(m); src = np.stack([idx[rows, (face == f).argmax(1)] for f in range(6)], 1); R = np.minimum(r[idx].min(1), h.min(1) * .35); p0 = P[src][:, :, 0]; e1, e2 = P[src][:, :, 1] - p0, P[src][:, :, 2] - p0; u0 = q["U"][src][:, :, 0].astype(float); d1, d2 = q["U"][src][:, :, 1] - u0, q["U"][src][:, :, 2] - u0; g11, g12, g22 = dot(e1, e1), dot(e1, e2), dot(e2, e2); det = np.maximum(g11 * g22 - g12 ** 2, 1e-18); size = np.stack([h[:, 1] * h[:, 2]] * 2 + [h[:, 0] * h[:, 2]] * 2 + [h[:, 0] * h[:, 1]] * 2, 1); out = []
    def at(*v): w = np.stack([np.broadcast_to(x, (m,)) for x in v], 1); return np.einsum("mj,mji->mi", c + w, A)
    def uv(f, p): x = p - p0[rows, f]; a, b = dot(x, e1[rows, f]), dot(x, e2[rows, f]); D = det[rows, f]; s, t = (g22[rows, f] * a - g12[rows, f] * b) / D, (g11[rows, f] * b - g12[rows, f] * a) / D; return u0[rows, f] + d1[rows, f] * s[:, None] + d2[rows, f] * t[:, None]
    def add(f, pts, nor, away):
        p = np.stack(pts, 1); turn = dot(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), away) < 0; k = np.where(turn[:, None], (0, 2, 1), (0, 1, 2)); take = lambda a: np.take_along_axis(a, k[..., None], 1); s = src[rows, f]; out.append({**{x: v[s] for x, v in q.items()}, "P": take(p).astype(np.float32), "N": take(np.stack(nor, 1)).astype(np.float32), "U": take(np.stack([uv(f, x) for x in pts], 1)).astype(np.float32)})
    def corner(i, s, j, t, k, w): v = [0, 0, 0]; v[i], v[j], v[k] = s * h[:, i], t * (h[:, j] - R), w * (h[:, k] - R); return at(*v)  # the point of face (i, s) next to the edges towards j and k
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for s in (1, -1):
            f = np.full(m, i * 2 + (s < 0)); no = A[:, i] * s; q4 = [corner(i, s, j, t, k, w) for t, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; add(f, [q4[0], q4[1], q4[2]], [no] * 3, no); add(f, [q4[0], q4[2], q4[3]], [no] * 3, no)
            for t in (1, -1):  # the edge between face i and face j runs along k
                f2 = np.where(size[:, i * 2] >= size[:, j * 2], i * 2 + (s < 0), j * 2 + (t < 0)); n2 = A[:, j] * t; a = [corner(i, s, j, t, k, w) for w in (-1, 1)]; b = [corner(j, t, i, s, k, w) for w in (-1, 1)]; add(f2, [a[0], a[1], b[1]], [no, no, n2], no + n2); add(f2, [a[0], b[1], b[0]], [no, n2, n2], no + n2)
    for s in (1, -1):
        for t in (1, -1):
            for w in (1, -1): f = np.stack([size[:, 0], size[:, 2], size[:, 4]], 1).argmax(1); f = f * 2 + (np.array([s, t, w])[f] < 0); no = [A[:, 0] * s, A[:, 1] * t, A[:, 2] * w]; add(f, [corner(0, s, 1, t, 2, w), corner(1, t, 0, s, 2, w), corner(2, w, 0, s, 1, t)], no, sum(no))
    rest = np.ones(len(P), bool); rest[idx.ravel()] = False; return {k: np.concatenate([v[rest], *(o[k] for o in out)]) for k, v in q.items()}
def finer(q, target, budget):
    """Cuts every edge that is longer than target(places) in half, again and again, so that vertex colours have something to hold on to. Neighbours agree, because only the place of an edge decides."""
    for _ in range(12):
        P = q["P"].astype(float); a, b = P, np.roll(P, -1, 1); cut = np.linalg.norm(b - a, axis=2) > target((a + b) / 2); n = len(P)
        if not cut.any() or n + cut.sum() * 1.4 > budget: return q
        code = cut @ np.array([1, 2, 4]); tri, src = [], []
        def add(rows, *faces): [(tri.append(np.tile(f, (len(rows), 1))), src.append(rows)) for f in faces]
        add(np.flatnonzero(code == 0), (0, 1, 2)); add(np.flatnonzero(code == 7), (0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))
        for r in range(3): c0, c1, c2, m0, m1 = r, (r + 1) % 3, (r + 2) % 3, 3 + r, 3 + (r + 1) % 3; add(np.flatnonzero(code == 1 << r), (c0, m0, c2), (m0, c1, c2)); add(np.flatnonzero(code == (1 << r | 1 << (r + 1) % 3)), (m0, c1, m1), (c0, m0, m1), (c0, m1, c2))
        T, S = np.concatenate(tri), np.concatenate(src); new = {}
        for k, v in q.items():
            if v.ndim == 3: c = np.concatenate([v, (v + np.roll(v, -1, 1)) / 2], 1); x = c[S[:, None], T]; new[k] = (unit(x.astype(float)) if k == "N" else x).astype(np.float32)
            else: new[k] = v[S]
        q = new
    return q
# ---------------------------------------------------------------- texture layout in metres
UPRIGHT = "roof", "shingles", "thatch", "sheet", "shutter"  # their upper end has to lie up the slope
ALONG = "timber", "cane", "ridge"  # their grain runs along the part
CAPS = dict(roof="ridge", shingles="ridge", sheet="coated")  # what the narrow parts of a roof get
WIDEST = .34  # metres; one board is not wider, so wider wood is glued from several
def even(U, area, flat):
    """Metres that one unit of an even texture layout covers, or 0 if the layout stretches."""
    ok = (flat > 1e-12) & (area > 1e-9)
    if not ok.any(): return 0.
    s = np.sqrt(area[ok] / flat[ok]); k = np.argsort(s); mid = s[k][np.searchsorted(np.cumsum(area[ok][k]), area[ok].sum() / 2)]; return float(mid) if area[ok][np.abs(s / mid - 1) < .12].sum() > .85 * area.sum() else 0.
def grained(image):
    """0 if the grain of a wood picture runs along u, 1 if it runs along v."""
    w, h = image.size; a = np.empty(w * h * image.channels, np.float32); image.pixels.foreach_get(a); g = a.reshape(h, w, image.channels)[..., :3].mean(2); return int(np.abs(np.diff(g, axis=1)).mean() > np.abs(np.diff(g, axis=0)).mean())
def parts_of(q):
    """Number of the connected part of every triangle, and for every part its middle, its three directions (longest first), its size along them, and whether it is round."""
    part, T, _ = pieces(q); n = part.max() + 1; P, F, area = flats(q); w = np.maximum(area, 1e-12); tot = np.bincount(part, w, n); c = P.mean(1); m = np.stack([np.bincount(part, w * c[:, i], n) for i in range(3)], 1) / tot[:, None]; X = (P - m[part][:, None]).reshape(-1, 3); k3, w3 = np.repeat(part, 3), np.repeat(w, 3); C = np.stack([np.stack([np.bincount(k3, w3 * X[:, i] * X[:, j], n) for j in range(3)], 1) for i in range(3)], 1); E = np.linalg.eigh(C)[1][:, :, ::-1]; pr = np.einsum("ni,nij->nj", X, E[k3]); size = np.zeros((n, 3)); lo = np.full((n, 3), 9e9)
    for i in range(3): np.maximum.at(size[:, i], k3, pr[:, i]); np.minimum.at(lo[:, i], k3, pr[:, i])
    ways = np.unique(np.column_stack([part, np.round(F * 12)]).astype(int), axis=0)[:, 0]; return part, m, E.transpose(0, 2, 1), size - lo, np.bincount(ways, minlength=n) > 9
def layout(q, i, look, spec, info):
    """Texture coordinates of the material i for a picture that covers wide x long metres. The layout of the asset stays if it is even; beams get their grain along the beam, round poles are unrolled, roofs get their rows across the slope."""
    on = np.flatnonzero(q["M"] == i); P, F, area = flats({"P": q["P"][on]}); U = q["U"][on].astype(float); kind, wide, long = spec[0].__name__, spec[1], spec[2]
    if kind in ("panes", "carved", "teak") or look.color and kind in ("mosaic", "cutstone", "hardwood", "washed"): return  # their pictures have a fixed place on the wall, and planks, slabs, and small tiles are laid by the asset
    d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; k = even(U, area, np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2) if look.color else 0.; up = np.array((0, 0, 1.)); t = np.cross(up, F); level = np.linalg.norm(t, axis=1) < (.04 if kind in UPRIGHT else .30); t = np.where(level[:, None], (1., 0, 0), t); t = unit(t - F * dot(t, F)[:, None]); w = np.cross(F, t); box = lambda t, w: np.stack([np.einsum("nki,ni->nk", P, t), np.einsum("nki,ni->nk", P, w)], -1)
    if kind in ALONG or spec[5] in ("boards", "timber_old"):
        part, mid, ways, size, round_ = info; r = part[on]; a = ways[r, 0]; a = a * np.sign(a[np.arange(len(a)), np.abs(a).argmax(1)])[:, None]; cap = np.abs(dot(a, F)) > .85; w1 = unit(np.where(cap[:, None], ways[r, 1], a) - F * dot(np.where(cap[:, None], ways[r, 1], a), F)[:, None]); V = box(np.cross(w1, F), w1); g = grained(look.color) if k else 1; R = np.random.default_rng(7).random((len(mid), 2))
        if k: own = U * k if g else np.stack([-U[..., 1], U[..., 0]], -1) * k; bent = round_[r]; V = np.where(bent[:, None, None], own, V)
        else:  # once around the pole; the seam lies at the back, below
            b1 = np.array((0, -.8, .6)) - a * dot(a, np.array((0, -.8, .6)))[:, None]; b1 = np.where(np.linalg.norm(b1, axis=1, keepdims=True) > .1, b1, ways[r, 2]); b1 = unit(b1); b2 = np.cross(a, b1); d = P - mid[r][:, None]; x, y = np.einsum("nki,ni->nk", d, b1), np.einsum("nki,ni->nk", d, b2); th = np.arctan2(y, x); th = th[:, :1] + (th - th[:, :1] + np.pi) % (2 * np.pi) - np.pi; rad = np.bincount(r, area * np.hypot(x, y).mean(1), len(mid)) / np.maximum(np.bincount(r, area, len(mid)), 1e-12); turn = th * rad[r][:, None] if kind != "cane" else th / (2 * np.pi) * wide; side = round_[r] & ~cap; V = np.where(side[:, None, None], np.stack([turn, np.einsum("nki,ni->nk", d, a)], -1), V)
        V = V / (wide, long) + (R[r] * ((1, 1) if kind != "cane" else (0, 1)))[:, None]
    elif kind in UPRIGHT and not level.all(): V = box(t, w) / (wide, long)
    elif k: V = U * k / (wide, long)
    else: V = box(t, w) / (wide, long)
    q["U"] = q["U"].copy(); q["U"][on] = V
def split_wood(A, notes):
    """Wood and bamboo materials are used for walls, single boards, and poles alike, and those of a roof for its slopes and for the caps along its ridge. Every part gets the surface that fits its size."""
    names = {}; out = {}; set_ = {*A.own.get("surfaces", {}), *A.own.get("keep", ())}
    for me, q in A.parts.items():
        M = q["M"].copy(); info = parts_of(q); part, _, _, size, round_ = info; s = np.sort(size, 1)[:, ::-1]
        for i, l in enumerate(list(A.looks[:A.count])):
            spec = surfaces.choose(l.name, l.kind, bool(l.color)) if l.group == "main" else None; roof = spec and CAPS.get(spec[0].__name__)
            if not spec or l.name in set_ or l.name in notes and not roof or l.kind != "wood" and not roof: continue
            v = spec[5]; old = "old" in v; one = "timber_old" if old else "timber"; wide = s[:, 1] > WIDEST; pick = np.where(round_, "cane", np.where(s[:, 1] > .16, "bamboo", "cane")) if v == "bamboo" else np.where(wide, v if v.startswith("planks") else "boards" if not old else v, one); pick = np.where(round_ & (v != "bamboo"), one, pick) if not roof else np.where(s[:, 1] < .46, roof, v); on = M == i
            for x in np.unique(pick[part[on]]) if on.any() else ():
                key = l.name, str(x)
                if key not in names: n = copy.copy(l); n.name = l.name if v == x else f"{l.name}_{x}"; n.wood = str(x); names[key] = len(A.looks); A.looks.append(n)
                q["M"][on & (pick[part] == x)] = names[key]
        A.info[me] = info
def prepare(A, own):
    """Decides which materials get repeating pictures and lays them out. Gives {number of the material: (painter, wide, long, colour it is painted in, options, variant)}."""
    notes = A.info.get("aged", {}); A.count = len(A.looks); A.info = {}; split_wood(A, notes); share = np.zeros(len(A.looks)); times = {me: sum(o.data == me for o in A.nodes) for me in A.parts}
    for me, q in A.parts.items(): share += np.bincount(q["M"], flats(q)[2] * ~q["H"], len(A.looks)) * times[me]
    main = np.array([l.group == "main" for l in A.looks]); total = share[main].sum(); big = {}; tiled = own.get("tiled", total > AREA)
    for i, l in enumerate(A.looks):
        if l.group != "main" or l.screen or l.glow.max() > 0 or l.kind in ("print", "paper", "lamp") or l.name in own.get("keep", ()) or not share[i]: continue
        v = own.get("surfaces", {}).get(l.name) or getattr(l, "wood", None); old = l.name in notes and v in (None, "roof_clay"); spec = aged.spec(l.name, notes[l.name]) if old else surfaces.spec(v) if v else aged.brick(l.name, hexed(tint(l))) if l.name.startswith("brick") else surfaces.choose(l.name, l.kind, bool(l.color), float(np.mean(tint(l))))
        if spec and not A.thing.outside and spec[5] in ("plaster", "concrete_pale"): spec = surfaces.spec("plaster_clean")  # no rain has run down a wall inside a house
        if spec and tiled and A.size > 50 and spec[0] in (surfaces.plaster, surfaces.concrete, surfaces.coated): spec = (spec[0], 12., 12., *spec[3:5], spec[5] + "_wide")  # a tower is seen from far away, where a pattern of four metres would show
        if spec and tiled and (old or share[i] > max(.6, total * .005)): big[i] = spec; l.group = "tile"
        elif spec and l.kind == "wood": l.skin = spec  # small wooden things: the same painters, but in the one shared picture
    edge = np.array([R_EDGE.get(big[i][0].__name__, 0.) if i in big else 0. for i in range(len(A.looks))])
    for me, q in A.parts.items():
        for i, l in enumerate(A.looks):
            spec = big.get(i) or getattr(l, "skin", None)
            if spec and (q["M"] == i).any(): layout(q, i, l, spec, A.info[me])
        if big: A.parts[me] = boxes(q, edge)
    if big: say(f"{total:.0f} square metres; repeating pictures for", {A.looks[i].name: f"{s[5]} {share[i]:.0f}" for i, s in big.items()}, f"; {share[main].sum() - share[list(big)].sum():.0f} left for the shared picture")
    return big
# ---------------------------------------------------------------- real relief: waves of iron, rows of roof tiles
def relief(kind, u, v):
    """Height in metres at texture coordinates, the same shape as in the picture (surfaces.py). The normals stay flat, since the picture already holds the slopes."""
    if kind == "sheet": return .0088 * (1 + np.cos(u * 26 * 2 * np.pi))
    if kind == "shutter": y = (v * 26) % 1; return .0075 * np.sqrt(np.maximum(1 - ((y - .46) / .54) ** 2, 0))
    if kind == "bamboo": x = (u * 36) % 1 * 2 - 1; return 2 / 36 * .48 * np.sqrt(np.maximum(1 - (x * 1.02) ** 2, 0))
    x, y = u * 20 % 1, (v * 16 - 1e-4) % 1; return .0150 + .0235 * (.55 * np.sin((x - .06) * 6.283) + .20 * np.sin((x + .02) * 12.566)) + .0165 * (1 - y)
def lines(kind, fine):
    """Where the surface has to be cut, in one unit of the picture: along u and along v."""
    n = max(4, round(8 * fine)); every = lambda k: np.arange(k) / k
    if kind == "sheet": return every(26 * max(4, 2 * round(3 * fine))), every(4)
    if kind == "shutter": return every(2), np.sort(np.concatenate([(np.arange(26) + f) / 26 for f in (0., .02, .10, .25, .46, .70, .88, .98)]))
    if kind == "bamboo": return np.sort(np.concatenate([(np.arange(36) + f) / 36 for f in (0., .06, .2, .5, .8, .94)])), every(4)
    return np.sort((np.arange(20)[:, None] + np.arange(n) / n).ravel() / 20), np.sort(np.concatenate([np.arange(16) / 16, (np.arange(16) + .022) / 16]))
def clip(V, n, axis, bound, sign, eps=1e-7):
    """Cuts convex polygons, all at once: V = (polygons, corners, values), n = corners in use. What lies beyond the bound goes away."""
    i = np.arange(V.shape[1])[None]; used = i < n[:, None]; nx = np.where(i + 1 < n[:, None], i + 1, 0); d = sign * (V[..., axis] - bound[:, None]); d[np.abs(d) < eps] = 0; e = np.take_along_axis(d, nx, 1); W = np.take_along_axis(V, nx[..., None], 1); keep, cross = used & (d >= 0), used & (d * e < 0); t = np.where(cross, d / np.where(cross, d - e, 1), 0)[..., None]
    out = np.empty((len(V), V.shape[1] * 2, V.shape[2])); out[:, ::2], out[:, 1::2] = V, V * (1 - t) + W * t; mask = np.empty(out.shape[:2], bool); mask[:, ::2], mask[:, 1::2] = keep, cross; order = np.argsort(~mask, 1, kind="stable"); n = mask.sum(1); top = max(int(n.max(initial=0)), 3); out = np.take_along_axis(out, order[:, :top, None], 1); ok = n > 2; return out[ok], n[ok], ok
def sliced(q, along):
    """Cuts all triangles into the cells of a grid in texture coordinates. along = the lines in one unit of the picture, along u and along v."""
    names = [k for k, v in q.items() if v.ndim == 3]; wide = np.cumsum([0] + [q[k].shape[2] for k in names]); V = np.concatenate([q[k].astype(float) for k in names], 2); n = np.full(len(V), 3); row = np.arange(len(V)); at_u = int(wide[names.index("U")])
    for axis, L in enumerate(along):
        m = len(L); order = lambda x: (np.floor(x) * m + np.searchsorted(L, x - np.floor(x), "right")).astype(np.int64) - 1; place = lambda k: k // m + L[k % m]; c = np.where(np.arange(V.shape[1])[None] < n[:, None], V[..., at_u + axis], np.nan); a, b = order(np.nanmin(c, 1) + 1e-6), order(np.nanmax(c, 1) - 1e-6); many = np.maximum(b - a + 1, 1); r = np.repeat(np.arange(len(V)), many); cell = a[r] + np.arange(len(r)) - np.repeat(np.cumsum(many) - many, many)
        V, n, row = V[r], n[r], row[r]; V, n, ok = clip(V, n, at_u + axis, place(cell), 1); row, cell = row[ok], cell[ok]; V, n, ok = clip(V, n, at_u + axis, place(cell + 1), -1); row = row[ok]
    tri = [V[n > i + 1][:, [0, i, i + 1]] for i in range(1, V.shape[1] - 1)]; rows = np.concatenate([row[n > i + 1] for i in range(1, V.shape[1] - 1)]); T = np.concatenate(tri); return solid({**{k: v[rows] for k, v in q.items() if v.ndim != 3}, **{k: T[..., wide[i]:wide[i + 1]].astype(np.float32) for i, k in enumerate(names)}})
RELIEF = "sheet", "roof", "shutter", "bamboo"
def carved(q, big, budget=170000):
    """Cuts the surfaces that get real relief along their waves and rows. raised() lifts them afterwards."""
    rows = {i: (q["M"] == i) & ~q["H"] for i, s in big.items() if s[0].__name__ in RELIEF}; rows = {i: r for i, r in rows.items() if r.any()}
    if not rows: return q, np.zeros(len(q["P"]), bool)
    P, F, area = flats(q); cost = lambda f: sum(area[r].sum() / big[i][1] / big[i][2] * 2 * len(lines(big[i][0].__name__, f)[0]) * len(lines(big[i][0].__name__, f)[1]) for i, r in rows.items()); fine = 1.
    while cost(fine) > budget and fine > .5: fine -= .125
    keep = ~np.any(list(rows.values()), 0); out, lift = [{k: v[keep] for k, v in q.items()}], [np.zeros(keep.sum(), bool)]
    for i, r in rows.items():
        if cost(fine) > budget * 1.6: out.append({k: v[r] for k, v in q.items()}); lift.append(np.zeros(r.sum(), bool)); continue
        x = sliced({k: a[r] for k, a in q.items()}, lines(big[i][0].__name__, fine)); out.append(x); lift.append(np.ones(len(x["P"]), bool))
    return {k: np.concatenate([x[k] for x in out]) for k in q}, np.concatenate(lift)
def raised(q, lift, big):
    """Lifts the cut surfaces by their relief and closes their sides, so that eaves show waves and the ends of the tiles."""
    if not lift.any(): return q
    P, F, area = flats(q); h = np.zeros(q["U"].shape[:2])
    for i, s in big.items(): r = lift & (q["M"] == i); h[r] = relief(s[0].__name__, q["U"][r][..., 0].astype(float), q["U"][r][..., 1].astype(float))
    new = {k: v.copy() for k, v in q.items()}; new["P"] = (P + F[:, None] * h[..., None]).astype(np.float32); on = np.flatnonzero(lift); plane = np.unique(np.column_stack([np.round(F[on] * 200), np.round(dot(F[on], P[on, 0]) * 500)[:, None], q["M"][on]]).astype(int), axis=0, return_inverse=True)[1].ravel(); k = np.round(P[on] * 2e4).astype(np.int64); pt = np.unique(k.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3); n = pt.max() + 1; a, b = pt.ravel(), np.roll(pt, -1, 1).ravel(); pl = np.repeat(plane, 3); key = (np.minimum(a, b) * n + np.maximum(a, b)) * (plane.max() + 1) + pl; _, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); e = np.flatnonzero((cnt[inv.ravel()] == 1) & (a != b)); f, c = on[e // 3], e % 3; d = (c + 1) % 3; ha, hb = h[f, c], h[f, d]; ok = np.maximum(ha, hb) > .001; f, c, d, ha, hb = f[ok], c[ok], d[ok], ha[ok], hb[ok]
    A, B, A2, B2 = P[f, c], P[f, d], P[f, c] + F[f] * ha[:, None], P[f, d] + F[f] * hb[:, None]; N = unit(np.cross(B - A, F[f])); long = np.array([big[i][2] for i in q["M"][f]]); down = lambda u, x: u + np.stack([0 * x, x / long], 1); sides = []
    for tri in ((A, B, B2), (A, B2, A2)):
        x = {k: v[f].copy() for k, v in q.items()}; x["P"] = np.stack(tri, 1).astype(np.float32); x["N"] = np.repeat(N[:, None], 3, 1).astype(np.float32)
        for k in ("U", "V", "C"):
            if k not in q: continue
            va, vb = q[k][f, c].astype(float), q[k][f, d].astype(float); la, lb = (down(va, ha), down(vb, hb)) if k == "U" else (va * .55, vb * .55) if k == "C" else (va, vb); at = {id(A): la, id(B): lb, id(A2): va, id(B2): vb}; x[k] = np.stack([at[id(y)] for y in tri], 1).astype(np.float32)
        sides.append(x)
    say(f"relief: {len(on)} triangles lifted, {len(f) * 2} close the sides"); return solid({k: np.concatenate([new[k], *(x[k] for x in sides)]) for k in q})
# ---------------------------------------------------------------- materials
def tint(look):
    """The average colour of a material in the normal model, linear."""
    c = np.array(look.factor[:3], float)
    if look.color: im = look.color; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)[::7, :3]; c = c * linear(a).mean(0)
    return c
MADE = {}
def surface(spec, px):
    """The same painters for the shared picture: a picture of the colour and one with (height in metres, roughness, open sky), made once for each surface."""
    painter, wide, long, ref, options, name = spec; key = "raw_" + name
    if key not in MADE:
        c, r = surfaces.raw(painter, wide, long, ref, options, px); h, w = c.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :3] = c; a = bpy.data.images.new(key, w, h); a.colorspace_settings.name = "sRGB"; a.pixels.foreach_set(q.ravel()); q[..., :3] = r; b = bpy.data.images.new(key + "_relief", w, h, float_buffer=True); b.colorspace_settings.name = "Non-Color"; b.pixels.foreach_set(q.ravel()); a.update(); b.update(); MADE[key] = a, b, linear(c.astype(np.float32)[::3, ::3]).mean((0, 1)), float(r[::5, ::5, 1].mean()); say("surface", name, f"{w} x {h} for the shared picture")
    return MADE[key]
def dressed(look, spec, px, shade=None):
    """The material: a repeating picture in a neutral colour, times the colour of the asset. shade = stand-in picture with the shade of the corners, in the second texture layout."""
    from ground import hexa, skin
    painter, wide, long, ref, options, name = spec; want = tint(look) / getattr(look, "dim", 1.)
    if ref and name not in surfaces.FINAL and (want / linear(hexa(ref))).max() > .96: ref = hexed(np.minimum(np.maximum(linear(hexa(ref)), want * 1.15), 1)); name = f"{name}_{ref[1:]}"  # a factor only darkens: a colour lighter than the paint gets a picture of its own in lighter paint
    if name not in MADE: c, n, o = surfaces.painted(painter, wide, long, ref, options, min(px, 4 * px / max(wide, long))); MADE[name] = linear(c.astype(np.float32)[::3, ::3]).mean((0, 1)), skin(name, c.astype(np.float32), n.astype(np.float32), o.astype(np.float32)); MADE[name][1].name += "_base"; del c, n, o; say("surface", name, f"{wide:g} x {long:g} m")
    mean, base = MADE[name]; m = base.copy(); m.name = look.name; N = m.node_tree; b = N.nodes["Principled BSDF"]; f = np.clip(want / np.maximum(mean, 1e-4), 0, 1) if ref and name not in surfaces.FINAL else np.ones(3)
    def times(socket, value):
        l = b.inputs[socket].links[0]; s = l.from_socket; N.links.remove(l)
        if np.ndim(value): x = N.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; N.links.new(s, x.inputs[6]); x.inputs[7].default_value = (*map(float, value), 1); N.links.new(x.outputs[2], b.inputs[socket])
        else: x = N.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; N.links.new(s, x.inputs[0]); x.inputs[1].default_value = float(value); N.links.new(x.outputs[0], b.inputs[socket])
    times("Base Color", f)
    if painter in (surfaces.coated, surfaces.gelcoat): times("Roughness", min(1., look.rough / .8) if painter is surfaces.coated else look.rough / .5); times("Metallic", look.metal)
    if shade:
        g = next(x for x in N.nodes if x.type == "GROUP"); l = g.inputs[0].links[0]; N.links.remove(l); t, u, s = N.nodes.new("ShaderNodeTexImage"), N.nodes.new("ShaderNodeUVMap"), N.nodes.new("ShaderNodeSeparateColor"); t.image = shade; u.uv_map = "Hero"; N.links.new(u.outputs[0], t.inputs[0]); N.links.new(t.outputs[0], s.inputs[0]); N.links.new(s.outputs[0], g.inputs[0])
    return m
def coloured(objects):
    """Blender shows vertex colours only if the material asks for them."""
    for o in objects:
        if o.type != "MESH" or not o.data.color_attributes: continue
        for m in o.data.materials:
            b = m and m.node_tree and next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if not b or m.get("coloured") or not b.inputs["Base Color"].links or any(x.type in ("VERTEX_COLOR", "ATTRIBUTE") for x in m.node_tree.nodes): continue
            N = m.node_tree; l = b.inputs["Base Color"].links[0]; s = l.from_socket; N.links.remove(l); x, v = N.nodes.new("ShaderNodeMix"), N.nodes.new("ShaderNodeVertexColor"); v.layer_name = o.data.color_attributes[0].name; x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; N.links.new(s, x.inputs[6]); N.links.new(v.outputs[0], x.inputs[7]); N.links.new(x.outputs[2], b.inputs["Base Color"]); m["coloured"] = True
def cloud(P, size, seed):
    """Smooth random numbers in space, about -1..1."""
    x = P / size; i = np.floor(x).astype(np.int64); f = x - i; f = f * f * (3 - 2 * f); out = 0.
    for k in range(8): o = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); j = i + o; h = np.sin(j[..., 0] * 127.1 + j[..., 1] * 311.7 + j[..., 2] * 74.7 + seed * 53.3) * 43758.5453; out = out + (h - np.floor(h)) * np.prod(np.where(o, f, 1 - f), -1)
    return out * 2 - 1
def soil(q, open_, thing):
    """Vertex colours: clouds of tone, dark corners, and the band of dirt that rain throws against the foot of a wall."""
    P = q["P"].astype(float); up = q["N"][..., 2].astype(float); h = P[..., 2] - thing.low; side = ss(np.abs(up), .6, .2); k = .96 + .040 * cloud(P, 2.3, 1) + .025 * cloud(P, .8, 2) if thing.outside else .985 + .010 * cloud(P, 2.3, 1) + .008 * cloud(P, .8, 2); k *= 1 - (.16 + .16 * thing.dirt if thing.outside else .12) * (1 - open_); foot = ss(h + .10 * cloud(P, .30, 3), .62, .04) * side * thing.dirt * 1.1 if thing.outside else 0 * h; c = k[..., None] * (1 - foot[..., None] * (1 - np.array((.56, .46, .34)))); return np.clip(c, 0, 1).astype(np.float32)
def same_tone(parts, looks, big):
    """Dark corners and dirt make a wall darker. Its colour gets lighter by as much, so that from a distance the hero is as light as the normal model."""
    for i, s in big.items():
        c, a = zip(*((q["C"][q["M"] == i].mean(1), flats({"P": q["P"][q["M"] == i]})[2]) for q in parts.values() if "C" in q)); a = np.concatenate(a); dim = (np.concatenate(c) * a[:, None]).sum(0) / max(a.sum(), 1e-9) if len(a) else np.ones(3); looks[i].dim = np.clip(dim, .5, 1)
        if (s[3] is None or s[5] in surfaces.FINAL) and 0 < dim.mean() < .94:  # painted in its final colours: less of the darkness instead
            for q in (q for q in parts.values() if "C" in q): on = q["M"] == i; q["C"][on] = q["C"][on] ** (np.log(.94) / np.log(dim.mean()))
def sample(a, V):
    """Values of a picture (rows from the bottom) at texture coordinates, a little inside of every triangle."""
    n = len(a); u = V * .94 + V.mean(1, keepdims=True) * .06; x, y = np.clip(u[..., 0] * n - .5, 0, n - 1.001), np.clip(u[..., 1] * n - .5, 0, n - 1.001); i, j = x.astype(int), y.astype(int); f, g = x - i, y - j; return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
