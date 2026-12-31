"""Cloth for a close camera: woven thread by thread on the flat pieces of a garment (garb.py), with stripes, checks, and batik, stitched hems and seams, and buttons.
Everything is painted in millimetres on the cloth: x = along the weft, y = along the warp. A pattern is a function of the place and gives the colour of the warp and that of the weft (linear light)."""
import math, os, sys
import numpy as np
from complexion import Chart, by_rows, cells3, noise3, sampled, srgb
from garb import away, length
from ground import F32, SHARP, hexa, mix, ss
from solid import LEVEL
bell = lambda t: np.exp(-t * t)
linear = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4).astype(F32)
dye = lambda c: linear(hexa(c)) if isinstance(c, str) else np.asarray(c, F32)

# ---------------------------------------------------------------- patterns: f(x, y, piece) -> colour of the warp, colour of the weft, height in mm
def lines(t, stripes, base):
    """Stripes across t (0..1 over one repeat): [(middle, width, colour)] on the base colour."""
    C = np.broadcast_to(dye(base), (*t.shape, 3)).copy()
    for mid, wide, c in stripes: d = np.abs((t - mid + .5) % 1 - .5); C[d < wide / 2] = dye(c)
    return C
def lurik(base, stripes, repeat=24., weft=None):
    """Hand-woven stripes: only the warp is coloured, the weft is dark."""
    return lambda x, y, k: (lines((x / repeat) % 1, stripes, base), np.broadcast_to(dye(weft or base), (*x.shape, 3)), None)
def checks(base, stripes, repeat=92., head=None):
    """A checked cloth: the same stripes run both ways. head = (from, to, base, stripes): the band of another pattern that a sarong has at the back."""
    def f(x, y, k):
        A, B = lines((x / repeat) % 1, stripes, base), lines((y / repeat) % 1, stripes, base)
        if head: a, b, c, s = head; on = (x > a) & (x < b); A[on] = lines((x / repeat * 2) % 1, s, c)[on]; B[on] = B[on] * .55 + lines((y / repeat * 2) % 1, s, c)[on] * .45
        return A, B, None
    return f
def camouflage(base, spots, seed=21, cells=2.2):
    """An invented pattern of torn blots, printed in several colours one over the other. spots = [(colour, how wide a blot is in mm, share of the cloth it covers 0..1, how much longer than high)]."""
    from math import erf
    cut = [float(np.interp(1 - q, [.5 + .5 * erf(t / .335) for t in np.linspace(-1, 1, 201)], np.linspace(-1, 1, 201))) for _, _, q, _ in spots]
    def f(x, y, k):
        a, b = (np.floor(v / F32(cells)) * F32(cells) for v in (x, y)) if cells else (x, y); C = np.broadcast_to(dye(base), (*x.shape, 3)).copy(); K = (k * 71.).astype(F32)
        for i, ((c, wide, _, long), t) in enumerate(zip(spots, cut)): n = noise3((a / F32(long), b, K), wide, seed + 5 * i, 4); C[n > t] = dye(c)
        return C, C, None
    return f
def even_colour(c): return lambda x, y, k: (np.broadcast_to(dye(c), (*x.shape, 3)), np.broadcast_to(dye(c), (*x.shape, 3)), None)

# ---------------------------------------------------------------- where the pieces lie in the picture
def packed(g, gap=.012):
    """Lays the pieces side by side into a square. Gives the place in the picture for every flat point of the garment, and pixels per metre for a picture one pixel wide."""
    P = g.pieces; box = [(g.flat[g.piece == k].min(0), g.flat[g.piece == k].max(0)) for k in range(len(P))]; order = sorted(range(len(P)), key=lambda k: -(box[k][1] - box[k][0])[1])
    def lay(side):
        x = y = high = gap; out = {}; high = 0
        for k in order:
            w, h = box[k][1] - box[k][0] + gap
            if x + w > side: x = gap; y += high; high = 0
            if w + gap > side or y + h > side: return None
            out[k] = np.array((x, y)) - box[k][0]; x += w; high = max(high, h)
        return out
    side = math.sqrt(sum(float(np.prod(b - a + gap)) for a, b in box))
    while (at := lay(side)) is None: side *= 1.01
    U = np.empty_like(g.flat)
    for k, o in at.items(): U[g.piece == k] = (g.flat[g.piece == k] + o) / side
    return U, 1 / side

# ---------------------------------------------------------------- paint
def woven(g, U, scale, size, pattern, thread=.55, ao=None, hems=(), hem=18., twill=False, slub=.5, crumple=.12, worn=.25, rough=.88, seed=3, holes=(), relief=.055, fuzz=.0, stitches=()):
    """Colour (sRGB), normals, and occlusion, roughness, metal of a garment. hems = the edges [(piece, edge)] that are turned up and stitched `hem` millimetres from the edge. holes = [(piece, x, y, length, upright)] buttonholes, stitches = [(piece, points)] lines sewn with a thread, in metres. pattern gives the colours of the threads along and across and how high they lie; a fourth picture says where they are metal."""
    mm = scale * size / 1000; T = g.T; f = g.flat * 1000; n = len(f); rim, seam = np.full(n, 99.), np.full(n, 99.); names = [p.name for p in g.pieces]; sewn = {e for s in g.seams for e in s[:2]}; hems = set(hems)
    for (piece, edge), (k, i) in g.at.items():
        who = np.flatnonzero(g.piece == k); L = g.pieces[k].edges[i] * 1000; d = away(f[who], L, False)
        if (piece, edge) in sewn: seam[who] = np.minimum(seam[who], d)
        if (piece, edge) in hems: rim[who] = np.minimum(rim[who], d)
    own = np.zeros((n, 3)); own[:, :2] = f; c = Chart(T, U, own, np.tile((0, 0, 1.), (n, 1)), dict(ao=np.ones(n) if ao is None else ao[g.who], piece=g.piece.astype(float), rim=rim, seam=seam), min(2048, size)); clear = float(np.clip((mm * thread - 1.2) / 1.6, 0, 1))
    def rows(r0, r1):
        w = c.rows(size, r0, r1, 1); x, y = w["x"], w["y"]; k = np.round(w["piece"]).astype(int); K = (k * 137.).astype(F32); a = x / F32(thread); b = y / F32(thread); i, j = np.floor(a), np.floor(b); u, v = a - i, b - j; A, B, lift, *gold = pattern(x, y, k); over = ((i + j) % 2 < 1) if not twill else ((i + j) % 3 < 1.5)
        tint = noise3((i * F32(.731) + K, y / F32(38.), K), 1., seed, 1), noise3((x / F32(38.), j * F32(.717) + K, K), 1., seed + 1, 1); A, B = A * (1 + .30 * slub * tint[0])[..., None], B * (1 + .30 * slub * tint[1])[..., None]; m = np.where(over, F32(1), F32(0)); m = mix(F32(.62 if not twill else .6), m, F32(clear)); C = mix(B, A, m)
        pa, pb = 1 - (2 * u - 1) ** 2, 1 - (2 * v - 1) ** 2; h = np.where(over, pa * (.55 + .45 * pb), pb * (.55 + .45 * pa)) * F32(relief * 2 * thread) * F32(clear) * (1 + .5 * slub * np.where(over, *tint)); gap = np.clip(1 - np.where(over, pa, pb) * 1.6, 0, 1) * F32(clear); C = C * (1 - .42 * gap)[..., None]
        if lift is not None: h = h + lift
        X = (x, y, K); soft = noise3(X, 60., seed + 2, 3); h = h + crumple * (noise3(X, 34., seed + 3, 2) + .5 * (1 - 2 * np.abs(noise3(X, 21., seed + 4, 1)))) ; C = C * (1 + .10 * worn * soft + .08 * worn * noise3(X, 9., seed + 5, 2))[..., None]; C = mix(C, C.mean(-1, keepdims=True) * F32(1.25) + F32(.02), (np.clip(.10 * worn + .22 * worn * bell(w["rim"] / 1.6) + .10 * worn * bell(w["seam"] / 1.4), 0, .5)).astype(F32))
        # the turned-up edge: thicker, with a row of stitches and small puckers along it
        r, q = w["rim"], w["seam"]; d1, d2 = r - F32(hem), q - F32(5.5)
        for d, much in ((d1, 1.), (d2, .8 * (q < 40))):
            near = np.abs(d) < 4
            if not near.any(): continue
            gx = np.gradient(d, axis=1); gy = np.gradient(d, axis=0); across = np.abs(gx) > np.abs(gy); s = np.where(across, y, x); dash = ss(np.abs((s / F32(2.8)) % 1 - .5), .47, .40); line_ = bell(d / .30) * much; h = h - .10 * bell(d / .85) * much + .11 * line_ * dash - .05 * bell(d / 2.6) * much * (.6 + .8 * noise3((s, d * 0, K), 5., seed + 8, 1)); C = C * (1 - .28 * bell(d / .55) * much * (1 - .75 * dash))[..., None] + (F32(.05) * line_ * dash)[..., None]
        h = h + .10 * ss(d1, .6, -.6) * (r < 98) + .16 * ss(d2, .5, -.5) * (q < 90) - .34 * bell(q / .55); C = C * (1 - .45 * bell(q / .45))[..., None]
        for name, L in stitches:
            L = np.asarray(L, float) * 1000; lo, hi = L.min(0) - 4, L.max(0) + 4; on = (k == names.index(name)) & (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1])
            if not on.any(): continue
            P = np.column_stack([x[on], y[on]]); d, s = np.full(len(P), 99.), np.zeros(len(P)); far = 0.
            for a, b in zip(L[:-1], L[1:]): v = b - a; l = max(float(np.linalg.norm(v)), 1e-9); q_ = np.clip(((P - a) @ v) / (l * l), 0, 1); e = np.linalg.norm(P - a - q_[:, None] * v, axis=1); near = e < d; d[near] = e[near]; s[near] = far + q_[near] * l; far += l
            dash = ss(np.abs((s / 2.8) % 1 - .5), .47, .40); row = bell(d / .30); h[on] += (.11 * row * dash - .10 * bell(d / .85) - .04 * bell(d / 2.6)).astype(F32); C[on] = C[on] * (1 - .28 * bell(d / .55) * (1 - .75 * dash)).astype(F32)[:, None] + (.05 * row * dash).astype(F32)[:, None]
        for name, hx, hy, long, up in holes:
            on = k == names.index(name)
            if not on.any(): continue
            e, o = (x - hx * 1000, y - hy * 1000) if up else (y - hy * 1000, x - hx * 1000); L = long * 500; end = np.maximum(np.abs(o) - L, 0); d = np.hypot(e, end) * on + 99 * ~on; edge = ss(d, 1.9, 1.5) * ss(d, .25, .55); thr = ss(np.abs((o / F32(.42)) % 1 - .5), .5, .2); h = h + .30 * edge * (.6 + .4 * thr); C = mix(C, C.max(-1, keepdims=True) * F32(1.15) + F32(.02), (.55 * edge).astype(F32)); C = C * (1 - .92 * ss(d, .5, .2))[..., None]; h = h - .5 * ss(d, .5, .2)
        cave = 1 - .5 * np.clip(-(h - crumple) / .4, 0, 1); shade = w["ao"].clip(0, 1); C = C * (.80 + .20 * shade)[..., None]; N = c.tilt(h, w, size); cut = (slice(1, -1), slice(1, -1)); return srgb(np.clip(C[cut], 0, 1)).astype(F32), N.astype(F32), np.dstack([np.clip(shade * cave, 0, 1)[cut], np.clip(rough + .05 * soft - .05 * m * clear - (.44 * gold[0] if gold else 0), .1, 1)[cut], (.84 * gold[0] if gold else np.zeros_like(x))[cut]]).astype(F32)
    return by_rows(size, rows, 48)

# ---------------------------------------------------------------- from the draped cloth to a mesh
def made(g, U, turned=(), hem=.018, thick=.0009, double=(), strips=()):
    """Triangles of a finished garment. Every point is a point of the cloth, moved outwards by `lift` metres: gives (point of the cloth, lift, triangles, corners in the picture).
    turned = edges with a turned-up hem, double = pieces of two layers (collars), strips = [(piece, x0, x1, lift) or (piece, x0, x1, lift, y0, y1)]: bands and patches sewn onto a piece, such as the strip with the buttonholes, or a pocket. Their edges lie on the net of the cloth (g.step apart)."""
    names = [p.name for p in g.pieces]; f = g.flat; T = g.T; who, lift, tri, uv = [np.arange(g.n)], [np.zeros(g.n)], [g.who[T]], [U[T]]; m = g.n
    def copy(k, h, flip):
        """Lays the triangles k once more, h = lift of every flat point."""
        nonlocal m
        t = T[k]; own, i = np.unique(g.who[t], return_inverse=True); i = i.reshape(-1, 3) + m; up = np.zeros(len(own)); np.maximum.at(up, (i - m).ravel(), 0); val = np.zeros(g.n); val[g.who[t].ravel()] = h[t.ravel()]; who.append(own); lift.append(val[own]); tri.append(i[:, ::-1] if flip else i); uv.append(U[t][:, ::-1] if flip else U[t]); m += len(own); at = np.full(g.n, -1); at[own] = np.arange(len(own)) + m - len(own); return at
    def side(rim, at0, at1, flip):
        """The narrow side between two layers along a row of flat points."""
        a, b = rim[:-1], rim[1:]; A0, B0, A1, B1 = at0[g.who[a]], at0[g.who[b]], at1[g.who[a]], at1[g.who[b]]; ok = (A0 >= 0) & (B0 >= 0) & (A1 >= 0) & (B1 >= 0); F_ = np.concatenate([np.stack([B0, A0, A1], 1)[ok], np.stack([B0, A1, B1], 1)[ok]]); mid = f[a].mean(0); c = f[g.piece == g.piece[a[0]]].mean(0); d = c - f[a]; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * .0012 * scale; e = c - f[b]; e = e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9) * .0012 * scale; Ua, Ub = U[a], U[b]; W = np.concatenate([np.stack([Ub, Ua, Ua + d], 1)[ok], np.stack([Ub, Ua + d, Ub + e], 1)[ok]]); tri.append(F_[:, ::-1] if flip else F_); uv.append(W[:, ::-1] if flip else W)
    scale = float(np.linalg.norm(U[T[0, 1]] - U[T[0, 0]]) / max(np.linalg.norm(f[T[0, 1]] - f[T[0, 0]]), 1e-12)); base = np.arange(g.n); groups = {}
    for piece, edge, *w in turned: groups.setdefault(piece, []).append((edge, w[0] if w else hem))
    for piece, edges in groups.items():
        if piece in double: continue
        k = names.index(piece); mine = np.flatnonzero(g.piece == k); d = np.full(len(f), 9.)
        for edge, w in edges: d[mine] = np.minimum(d[mine], away(f[mine], g.pieces[k].edges[g.at[(piece, edge)][1]], False) / w)
        t = np.flatnonzero((g.piece[T[:, 0]] == k) & (d[T].max(1) <= 1.02)); at = copy(t, -thick * (1.15 - .5 * np.clip(d, 0, 1)), True)
        for edge, _ in edges: side(g.rim[(piece, edge)], base, at, False)
    for piece in double:
        k = names.index(piece); t = np.flatnonzero(g.piece[T[:, 0]] == k); at = copy(t, np.full(len(f), -1.7 * thick), True)
        for n in g.pieces[k].names:
            if not any((piece, n) in s for s in g.seams): side(g.rim[(piece, n)], base, at, False)
    for piece, x0, x1, up, *ys in strips:
        k = names.index(piece); e = g.step * .01; y0, y1 = ys or (-9., 9.); q = f[T]; t = np.flatnonzero((g.piece[T[:, 0]] == k) & (q[..., 0].min(1) >= x0 - e) & (q[..., 0].max(1) <= x1 + e) & (q[..., 1].min(1) >= y0 - e) & (q[..., 1].max(1) <= y1 + e))
        if not len(t): continue
        at = copy(t, np.full(len(f), up), False); used = np.unique(T[t])
        for axis, v, flip in ((0, x0, True), (0, x1, False), *(((1, y0, False), (1, y1, True)) if ys else ())): r = used[np.abs(f[used, axis] - v) < e * 2]; r = r[np.argsort(f[r, 1 - axis])]; side(r, at, base, flip) if len(r) > 1 else None
    return np.concatenate(who), np.concatenate(lift), np.concatenate(tri), np.concatenate(uv).clip(.0005, .9995)
def spot(g, piece, x, y):
    """A place on the cloth: the three points of its triangle and their shares, by its flat place."""
    k = [p.name for p in g.pieces].index(piece); t = np.flatnonzero(g.piece[g.T[:, 0]] == k); a, b, c = (g.flat[g.T[t, i]] for i in range(3)); p = np.array((x, y)); d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); u = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])) / d; i = int(np.argmax(np.minimum(np.minimum(u, v), 1 - u - v))); w = np.clip((1 - u[i] - v[i], u[i], v[i]), 0, 1); return g.who[g.T[t[i]]], w / w.sum(), g.T[t[i]]
def button(r=.0056, high=.0021, holes=4):
    """A sewn-on button: a dish with a rim, a bar of thread over every two holes. Gives points, triangles, corners, and 1 for thread; z points away from the cloth."""
    n = 40 if LEVEL[0] == 0 else 14; prof = [(0, .55), (.50, .55), (.62, .60), (.74, .92), (.86, 1.), (.96, .92), (1., .70), (.99, .35), (.90, 0)]; t = np.arange(n) / n * 2 * math.pi; V = [(0, 0, prof[0][1] * high)]; V += [(p * r * math.cos(a), p * r * math.sin(a), z * high) for p, z in prof[1:] for a in t]; T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(prof) - 2): a, b = 1 + k * n, 1 + (k + 1) * n; T += [q for i in range(n) for q in ((a + i, b + i, b + (i + 1) % n), (a + i, b + (i + 1) % n, a + (i + 1) % n))]
    V, T, M = np.array(V), np.array(T), np.zeros(len(T), int)
    for x in (-.17, .17) if holes == 4 else (0,):
        s, c = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, math.pi, 7), indexing="ij"); w = .085 * r; P = np.stack([x * r + w * np.cos(c), s * .24 * r, .50 * high + (np.sin(c) * w * 1.3 + .30 * high) * np.sqrt(np.clip(1 - s ** 4, 0, 1))], -1).reshape(-1, 3); q = np.array([(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(6) for j in range(6)]); q = np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]); T = np.vstack([T, q + len(V)]); V = np.vstack([V, P]); M = np.r_[M, np.ones(len(q), int)]
    U = np.clip(V[:, :2] / r * .23 + .25, .01, .49); return V, T, U[T] + M[:, None, None] * (.5, 0), M
