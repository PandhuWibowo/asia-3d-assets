"""What sits on top of the clothes: belts and their loops, shoulder straps, name plates, sewn badges, pens, a staff card on its ribbon.
Everything is laid on the draped garment while the person stands, takes over the bones of the cloth below it, and goes back to the rest pose with it (folk.py).
A part is (name of the material, points, triangles, corners in the picture, shares of the bones)."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cloths
from body import Room, unit
from complexion import by_rows, noise3, srgb
from ground import F32, hexa, mix, ss
from shoes import metal, outwards, tube
from solid import LEVEL
from trims import bell, corners, grid, lin, normals_from
from wardrobe import four, hull
UP = np.array((0, 0, 1.)); fine = lambda a, b: a if LEVEL[0] == 0 else b
class Cloth:
    """The outside of a garment that is worn (what Folk.wear gives): the nearest place, the way outwards, the shares of the bones."""
    def __init__(s, *worn):
        V, T, N, W, n = [], [], [], [], 0
        for c in worn: g = c["g"]; V.append(g.X.astype(float)); T.append(g.who[g.T] + n); N.append(c["N"]); W.append(c["W"]); n += g.n
        s.V, s.T, s.N, s.W = (np.concatenate(x) for x in (V, T, N, W)); s.tree = BVHTree.FromPolygons(s.V.tolist(), s.T.tolist()); s.worn = worn
    def near(s, P):
        X, N, W = np.empty((len(P), 3)), np.empty((len(P), 3)), np.empty((len(P), s.W.shape[1]))
        for i, p in enumerate(np.asarray(P, float)):
            x, _, t, _ = s.tree.find_nearest(Vector(p)); x = np.array(x); t = s.T[t]; a, b, c = s.V[t]; u, v, w = b - a, c - a, x - a; uu, uv, vv, wu, wv = u @ u, u @ v, v @ v, w @ u, w @ v; d = max(uu * vv - uv * uv, 1e-20); k = np.clip((0, (vv * wu - uv * wv) / d, (uu * wv - uv * wu) / d), 0, 1); k[0] = max(1 - k[1] - k[2], 0); k /= k.sum(); X[i], N[i], W[i] = x, k @ s.N[t], k @ s.W[t]
        return X, unit(N), W
    def place(s, piece, x, y, k=0):
        """The place on the cloth that was cut at x, y of a piece: (point, outwards, up along the cloth)."""
        g = s.worn[k]["g"]; i, w, _ = cloths.spot(g, piece, x, y); p = (g.X[i] * w[:, None]).sum(0); n = unit((s.worn[k]["N"][i] * w[:, None]).sum(0)); j, v, _ = cloths.spot(g, piece, x, y + .012); up = (g.X[j] * v[:, None]).sum(0) - p; return p.astype(float), n, unit(up - n * (up @ n))
def rest(p, name, V, T, U, W):
    """From the standing pose, where it was laid on, to the rest pose."""
    bone, share = four(np.asarray(W, float)); return name, p.b.back(np.asarray(V, float), bone, share), T, U, W
def slab(O, thick, bevel=.0004, hollow=0., back=False, rings=()):
    """A plate with the convex outline O (x, y), lying on z = 0: (points, triangles). back = it is closed below as well; rings = more rows of points on its face, so that it can be bent."""
    n = len(O); c = O.mean(0); t = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = unit(np.stack([t[:, 1], -t[:, 0]], 1)); N *= np.sign((N * (O - c)).sum()); rows = [(-bevel * .4, 0.), (0, bevel * .5), (0, thick - bevel), (-bevel * .3, thick - bevel * .3), (-bevel, thick)] + ([(-bevel * 2.2, thick), (-bevel * 3.2, thick - hollow)] if hollow else []); high = rows[-1][1]; V = np.concatenate([np.column_stack([O + N * d, np.full(n, z)]) for d, z in rows] + [np.column_stack([c + (O + N * rows[-1][0] - c) * q, np.full(n, high)]) for q in rings]); rows = rows + [(0, high)] * len(rings); T = grid(len(rows), n); V = np.vstack([V, (*c, rows[-1][1])]); e = (len(rows) - 1) * n; i = np.arange(n); T = np.vstack([T, np.stack([e + i, e + (i + 1) % n, np.full(n, len(V) - 1)], 1)])
    if back: V = np.vstack([V, (*c, 0.)]); T = np.vstack([T, np.stack([(i + 1) % n, i, np.full(n, len(V) - 1)], 1)])
    return V, outwards(V, T, np.tile((*c, thick * .4), (len(V), 1)))
def rounded(w, h, r, n=None):
    """A rectangle with round corners, against the clock."""
    n = n or fine(8, 3); a = np.linspace(0, math.pi / 2, n); return np.concatenate([np.column_stack([sx * (w / 2 - r) + r * np.cos(a + q), sy * (h / 2 - r) + r * np.sin(a + q)]) for sx, sy, q in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi))])
def plate(p, cloth, piece, x, y, w, h, name, thick=.0014, r=.0012, lift=.0006, turn=0., k=0, outline=None, hollow=0.):
    """A stiff plate on the cloth: a name, a pin, a badge. Its picture lies across the whole plate."""
    c, n, up = cloth.place(piece, x, y, k); side = np.cross(up, n); q = math.radians(turn); up, side = up * math.cos(q) + side * math.sin(q), side * math.cos(q) - up * math.sin(q); O = rounded(w, h, r) if outline is None else np.asarray(outline) * (w, h); V, T = slab(O, thick, min(.0005, thick * .35), hollow); P = c + side * V[:, :1] + up * V[:, 1:2] + n * V[:, 2:]; low = V[:, 2] < 1e-9; X, N, _ = cloth.near(P[low]); push = max(0., float(((X - P[low]) @ n).max())) + lift; P = P + n * push; W = np.tile(cloth.near(c[None])[2], (len(P), 1)); U = np.column_stack([V[:, 0] / w + .5, V[:, 1] / h + .5]).clip(.002, .998); return rest(p, name, P, T, U[T], W)
def patch(p, cloth, piece, x, y, O, name, thick=.0012, k=0, box=None):
    """A sewn-on badge that bends with the cloth; O = its outline (convex) in metres."""
    c, n, up = cloth.place(piece, x, y, k); side = np.cross(up, n); m, rows = len(O), fine(9, 4); rings = np.concatenate([O * q for q in np.linspace(1, .08, rows)] + [O[:1] * 0]); P = c + side * rings[:, :1] + up * rings[:, 1:2]; X, N, W = cloth.near(P); T = grid(rows, m); e = (rows - 1) * m; i = np.arange(m); T = np.vstack([T, np.stack([e + i, e + (i + 1) % m, np.full(m, len(rings) - 1)], 1)]); q = X[T]; T = T if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * N[T[:, 0]]).sum() > 0 else T[:, ::-1]; V = np.vstack([X + N * thick, X[:m] - N[:m] * .0004]); W = np.vstack([W, W[:m]]); b = len(rings); j = (i + 1) % m; F = np.vstack([np.stack([i, b + i, b + j], 1), np.stack([i, b + j, j], 1)]); F = outwards(V, F, np.tile(X.mean(0), (len(V), 1))); size = box or np.abs(O).max(0) * 2; U = np.vstack([rings, O]) / size + .5; T = np.vstack([T, F]); return rest(p, name, V, T, U[T].clip(.002, .998), W)
def belt(p, c, top, high=.034, thick=.0034, name="belt", tail=.10, start=0.):
    """A leather belt around the waistband of the trousers c. top = height of its upper edge on the standing person. Gives the belt and remembers its way for the buckle and the loops."""
    s = Cloth(c); X = s.V; m = top - high / 2; k = np.abs(X[:, 2] - m) < high * .62; H = hull(X[k][:, :2]); n = fine(220, 72); a = np.arange(n) / n * 2 * math.pi; D = np.stack([np.sin(a), -np.cos(a)], 1); mid = (H.min(0) + H.max(0)) / 2; r = ((H - mid) @ D.T).max(0) + .0012; f = np.fft.rfft(r); f[14:] = 0; r = np.fft.irfft(f, n); r = np.maximum(r, ((H - mid) @ D.T).max(0) + .0004); dr = (np.roll(r, -1) - np.roll(r, 1)) / (4 * math.pi / n); O = mid + D * r[:, None] + np.stack([np.cos(a), np.sin(a)], 1) * dr[:, None]; t = np.roll(O, -1, 0) - np.roll(O, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([t[:, 1], -t[:, 0]], 1); N *= np.sign((N * (O - mid)).sum()); far = np.r_[0, np.cumsum(np.linalg.norm(np.roll(O, -1, 0) - O, axis=1))]; C = far[-1]
    e = high / 2; prof = [(0, -e + .0010), (.0008, -e + .0002), (thick - .0010, -e), (thick, -e + .0012), (thick, e - .0012), (thick - .0010, e), (.0008, e - .0002), (0, e - .0010), (0, e - .0010), (0, -e + .0010)]; rows = [np.column_stack([O + N * d, np.full(n, m + z)]) for d, z in prof]; V = np.concatenate(rows); T = outwards(V, grid(len(rows), n), np.tile(np.column_stack([O + N * thick / 2, np.full(n, m)]), (len(rows), 1))); u = far / C * .98 + .01; vs = [.03, .05, .10, .13, .87, .90, .95, .97, .94, .06];  # the inner side shows the same strip of the picture, seen from behind
    U = corners(len(rows), n, u, [.5 * v for v in vs]); base = grid(len(rows), n); U = U if (T == base).all() else U[:, ::-1]; k = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-12; out = [("belt", V, T[k], U[k])]
    # the end that goes through the buckle and lies on the belt
    q = np.linspace(0, 1, fine(64, 22)); q = -.026 + (tail + .026) * (1 - (1 - q) ** 1.7); on = lambda s_: np.stack([np.interp(s_ % C, far, np.r_[O[:, i], O[0, i]]) for i in (0, 1)], 1); no = lambda s_: unit(np.stack([np.interp(s_ % C, far, np.r_[N[:, i], N[0, i]]) for i in (0, 1)], 1)); point = np.sqrt(np.clip(1 - (1 - np.clip((tail - q) / (high * .72), 0, 1)) ** 2, .004, 1)); P, M = on(q), no(q); lift = thick + .0003 + .0012 * bell((q + .004) / .016); rows = [np.column_stack([P + M * (lift + d)[:, None], m + z * point]) for d, z in ((0, -e), (thick * .6, -e), (thick * .9, -e + .0008), (thick * .9, -e + .0040), (thick * .9, e - .0040), (thick * .9, e - .0008), (thick * .6, e), (0, e))]; V2 = np.concatenate([*rows, rows[0]]); T2 = grid(9, len(q), closed=False); T2 = outwards(V2, T2, np.tile(np.column_stack([P + M * (lift + thick / 2)[:, None], np.full(len(q), m)]), (9, 1))); uu = .02 + (q + .026) / C; U2 = corners(9, len(q), uu, [.51, .52, .535, .58, .92, .965, .98, .99, 1.], closed=False); U2 = U2 if (T2 == grid(9, len(q), closed=False)).all() else U2[:, ::-1]; out.append(("belt", V2, T2, U2)); p.way = dict(on=on, no=no, m=m, C=C, high=high, thick=thick, cloth=s, c=c); s.belt = p.way; done = []
    for name_, V_, T_, U_ in out: done.append(rest(p, name, V_, T_, U_, s.near(V_)[2]))
    return done
def buckle(p, kind="frame", name="buckle", size=(.044, .046), at=0., picture=None):
    """frame = a bar bent to a rectangle, with a pin; plate = a flat plate over the belt."""
    w = p.way; c = np.r_[w["on"](np.array([at]))[0], w["m"]]; n = np.r_[w["no"](np.array([at]))[0], 0.]; side = np.cross(UP, n); put = lambda V, l=0.: c + side * V[:, :1] + UP * V[:, 1:2] + n * (V[:, 2:] + l); W = w["cloth"].near(c[None])[2]; out = []; curve = lambda x: -x * x / (2 * .135)
    if kind == "frame":
        half, z = size[0] / 2, lambda x: 2.35 * w["thick"] + curve(x) + .0008; O = rounded(size[0], size[1], .007, fine(14, 4)); O = np.vstack([(half, 0.), O, (half, 0.)]); P = np.column_stack([O, z(O[:, 0])]); V, T = tube(P, .0021, fine(16, 6), .72, UP * 0 + (0, 0, 1.)); out.append((V, T))  # the ends meet on the straight side, below the tip of the pin
        a = np.radians(np.linspace(-30, -270, fine(18, 6))); x = np.r_[np.linspace(-half, half - .004, fine(14, 4))[1:], half - .004 + .0052 * np.sin(np.linspace(0, math.pi / 2, fine(9, 4)))[1:]]; high = z(x) + .0026 + .0005 * np.sin(np.pi * (x + half) / size[0]).clip(0); P = np.vstack([np.column_stack([-half + .0034 * np.cos(a), 0 * a, z(-half) + .0026 * np.sin(a)]), np.column_stack([x, 0 * x, high])]); r = np.r_[np.full(len(a), .0015), np.interp(x, (-half, half - .004), (.0017, .0014)) * np.sqrt(np.clip(1 - ((x - half + .004) / .0052).clip(0, 1) ** 2, .003, 1))]  # the pin goes around the bar, lies on the other one, and has a round tip
        t = unit(np.gradient(P, axis=0)); V, T = tube(P, r, fine(12, 5), .85, np.column_stack([-t[:, 2], 0 * a[:1].repeat(len(t)), t[:, 0]])); out.append((V, T))
    else:
        O = rounded(*size, .003); O = np.vstack([a + (b - a) * np.linspace(0, 1, max(1, int(np.linalg.norm(b - a) / .004)), endpoint=False)[:, None] for a, b in zip(O, np.roll(O, -1, 0))])
        V, T = slab(O, .0022, .0006, .0004 if picture else 0., back=True, rings=(.8, .6, .4, .2)); x = np.linspace(-size[0] / 2, size[0] / 2, 57); h = (np.column_stack([w["on"](at + x), 0 * x + w["m"]]) - c) @ n + np.where(x > -.0265, w["thick"] * 1.9 + .0003 + .0012 * bell((x + .004) / .016), w["thick"]); k = np.polyfit(x, h, 2); bent = lambda x_: np.polyval(k, x_); V[:, 2] += bent(V[:, 0]) + float((h - bent(x)).max()) + .0004; out.append((V, T))  # bent like the belt, and nowhere below the end that lies on it
    return [rest(p, name, put(V), T, (np.column_stack([V[:, 0] / size[0] * .96 + .5, V[:, 1] / size[1] * .96 + .5]).clip(.002, .998))[T], np.tile(W, (len(V), 1))) for V, T in out]
def keeper(p, at, name="belt", wide=.011):
    """The small loop of leather that holds the end of the belt."""
    w = p.way; q = np.linspace(at - wide / 2, at + wide / 2, 5); P, M = w["on"](q), w["no"](q); e = w["high"] / 2 + .0008; t = w["thick"]; rows = [np.column_stack([P + M * d, np.full(5, w["m"] + z)]) for d, z in ((.0002, -e), (t * 2.1, -e), (t * 2.1 + .0014, -e + .0012), (t * 2.1 + .0014, e - .0012), (t * 2.1, e), (.0002, e))]; V = np.concatenate(rows); T = grid(6, 5, closed=False); T = outwards(V, T, np.tile(np.column_stack([P + M * t, np.full(5, w["m"])]), (6, 1))); base = grid(6, 5, closed=False); U = corners(6, 5, np.linspace(.60, .62, 5), [.60, .64, .66, .84, .86, .90], closed=False); return [rest(p, name, V, T, U if (T == base).all() else U[:, ::-1], w["cloth"].near(V)[2])]
def loops(p, c, turns=(.62, -.62, 1.57, -1.57, 2.55, -2.55, 3.1416), wide=.011, over=.010):
    """Loops of the cloth of the trousers that hold the belt: they are added to the garment itself, so they are woven from the same cloth."""
    w = p.way; g, U = c["g"], c["U"]; t = g.T[len(g.T) // 2]; k = [q.name for q in g.pieces].index("front_l"); mid = g.flat[(g.piece == k)].mean(0); i = np.flatnonzero(g.piece == k); i = i[np.argmin(np.abs(g.flat[i] - mid).sum(1))]; m = 5; e = w["high"] / 2; t = w["thick"] * 1.08; prof = [(-.0004, e + over + .002), (.0010, e + over), (t * .8, e + .0030), (t + .0004, e - .0010), (t + .0006, 0), (t + .0004, -e + .0010), (t * .8, -e - .0030), (.0010, -e - over), (-.0004, -e - over - .002)]; prof = [(np.interp(q, np.arange(len(prof)), [a for a, _ in prof]), np.interp(q, np.arange(len(prof)), [b for _, b in prof])) for q in np.linspace(0, len(prof) - 1, fine(25, 9))]
    for a in turns:
        at = (a % (2 * math.pi)) / (2 * math.pi) * w["C"]; q = np.linspace(at - wide / 2, at + wide / 2, m); P, M = w["on"](q), w["no"](q); up = np.column_stack([P, np.zeros(m)]); out = []
        for lift in (.0011, 0.):
            for d, z in prof: Z = np.column_stack([P, np.full(m, w["m"] + z)]); X, N, _ = w["cloth"].near(Z) if abs(z) > e + .001 else (Z, np.column_stack([M, 0 * q]), None); out.append(X + np.column_stack([M, 0 * q]) * (d + lift) if abs(z) > e + .001 else Z + np.column_stack([M * (d + lift), 0 * q]))
        V = np.concatenate(out); r = len(prof); A = grid(r, m, closed=False); n = r * m; edge = []
        for c0 in (0, m - 1): j = np.arange(r - 1) * m + c0; edge += [np.stack([j, j + m, j + n], 1), np.stack([j + m, j + m + n, j + n], 1)]
        T = np.vstack([A, A[:, ::-1] + n, *edge]); mid_ = np.concatenate([np.column_stack([P + M * .0, np.full(m, w["m"] + z)]) for _ in (0, 1) for d, z in prof]); q_ = V[A]; front = (np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0]) * np.r_[M[m // 2], 0]).sum() > 0; T = T if front else np.vstack([A[:, ::-1], A + n, *(e_[:, ::-1] for e_ in edge)]); sc = c["scale"]; u = U[i] + np.concatenate([np.column_stack([np.linspace(-wide / 2, wide / 2, m), np.full(m, z)]) for _ in (0, 1) for d, z in prof]) * sc; c.setdefault("more", []).append((V, T, u[T], w["cloth"].near(V)[2]))
def straps(p, c, wide=.046, long=.125, lift=.0022, thick=.0018, name="strap", start=.006):
    """Shoulder straps: along the seam on the shoulder, from the sleeve to the collar, with a pointed end."""
    s, over = under_collar(Cloth(c)); g = c["g"]; out = []; n, m = fine(26, 9), fine(13, 5)
    for e in ("shoulder_a", "shoulder_b"):
        L = g.X[g.who[g.rim[("front", e)]]].astype(float); L = L if np.abs(L[0, 0]) > np.abs(L[-1, 0]) else L[::-1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; X, N, _ = s.near(L); hid = [i for i in range(len(L)) if over and over.ray_cast(Vector(X[i] + N[i] * .0004), Vector((0, 0, 1.)), .05)[0] is not None]; long_ = min(long, (far[hid[0]] + .006 if hid else far[-1]) - start); q = start + np.linspace(0, 1, n) * long_; C = np.stack([np.interp(q, far, L[:, i]) for i in range(3)], 1); t = unit(np.gradient(C, axis=0)); X, N, _ = s.near(C); N = unit(N * .3 + UP); side = unit(np.cross(t, N)); w = wide / 2 * np.interp(q - start, (0, long_ - .016, long_), (1, .84, .10)); y = np.linspace(-1, 1, m); P = C[:, None] + side[:, None] * (y[None, :, None] * w[:, None, None]) + N[:, None] * .02; P = P.reshape(-1, 3); X, M, W = s.near(P); H = X + M * lift; H = H.reshape(n, m, 3)
        for _ in range(8): H[1:-1] = .5 * H[1:-1] + .25 * (H[:-2] + H[2:]); H[:, 1:-1] = .5 * H[:, 1:-1] + .25 * (H[:, :-2] + H[:, 2:])
        X, M, W = s.near(H.reshape(-1, 3)); d = ((H.reshape(-1, 3) - X) * M).sum(1); sewn = np.repeat(np.interp(q - start, (0, .004, .016), (-.0016, -.0004, lift * .6)), m); most = np.repeat(np.interp(q - start, (0, .010, .035, .070), (-.0010, .0012, .0042, .0060)), m); H = H.reshape(-1, 3) + M * (np.clip(d, sewn, np.maximum(most, sewn)) - d)[:, None]; A = grid(n, m, closed=False); q_ = H[A]; A = A if np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0])[:, 2].sum() > 0 else A[:, ::-1]; V = np.vstack([H + M * thick, H]); k = n * m; rim = np.r_[np.arange(m), np.arange(1, n) * m + m - 1, (n - 1) * m + np.arange(m - 2, -1, -1), np.arange(n - 2, 0, -1) * m]; a, b = rim, np.roll(rim, -1); E_ = np.vstack([np.stack([a, b, b + k], 1), np.stack([a, b + k, a + k], 1)]); E_ = outwards(V, E_, np.tile(H.mean(0), (len(V), 1))); U = np.column_stack([np.tile(np.linspace(.02, .98, m), n), np.repeat(np.linspace(.02, .98, n), m)]); U = np.vstack([U, U]); T = np.vstack([A, E_]); out.append(rest(p, name, V, T, U[T], np.vstack([W, W]))); mid = (n - 5) * m + m // 2; out[-1] = out[-1] + ((H[mid] + M[mid] * thick, M[mid], W[mid]),)
    return out
def under_collar(s, names=("fall", "collar", "stand")):
    """A garment without its collar: what a ribbon around the neck lies on, and the collar that lies on the ribbon."""
    import copy
    n, own = 0, []
    for c in s.worn: g = c["g"]; k = np.isin(np.array([x.name for x in g.pieces])[g.piece[g.T[:, 0]]], names); own.append(k)
    own = np.concatenate(own)
    if not own.any(): return s, None
    b = copy.copy(s); b.T = s.T[~own]; b.tree = BVHTree.FromPolygons(s.V.tolist(), b.T.tolist()); return b, BVHTree.FromPolygons(s.V.tolist(), s.T[own].tolist())
def slipped(s, over, P, c, thin=.0012, room=.0036):
    """The ribbon P comes to lie flat on the cloth where the collar covers it, and the collar rises a little above it."""
    X, N, _ = s.near(P); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; hid = np.array([over.ray_cast(Vector(x + n * .0004), Vector(n), .035)[0] is not None for x, n in zip(X, N)]); e = np.flatnonzero(hid[: len(P) * 2 // 3])
    if not len(e): return P
    e = e[-1]; k = ss(far - far[e], .004, .040)[:, None]; P = (X + N * thin) * (1 - k) + P * k; g = c["g"]; i = np.unique(g.who[np.isin(np.array([x.name for x in g.pieces])[g.piece], ("fall",))]); Q = g.X[i].astype(float); use = slice(0, min(e + 3, len(P))); d = np.linalg.norm(Q[:, None] - P[use][None], axis=2); q = d.argmin(1); v = Q - X[q]; h = (v * N[q]).sum(1); side = np.linalg.norm(v - h[:, None] * N[q], axis=1); up = np.maximum(room - h, 0) * (h > -.006) * ss(side, .020, .0095); D = np.zeros((g.n, 3)); D[i] = N[q] * up[:, None]
    for _ in range(3): I, J = g.edge; m = np.stack([np.bincount(np.r_[I, J], np.r_[D[J, a], D[I, a]], g.n) for a in range(3)], 1) / np.maximum(np.bincount(np.r_[I, J], minlength=g.n), 1)[:, None]; keep = np.zeros(g.n, bool); keep[i] = True; D = np.where(keep[:, None] & (np.linalg.norm(m, axis=1) > np.linalg.norm(D, axis=1))[:, None], m, D)
    g.X = (g.X + D).astype(g.X.dtype); c["S"] = c["S"] + D[c["who"]]; return P
def card(p, *worn, top=None, long=.36, wide=.0155, size=(.056, .088), name="card", ribbon="ribbon"):
    """A staff card on a ribbon around the neck. It hangs on the chest."""
    s = Cloth(*worn); f = p.f; z1 = float(s.V[:, 2].max()); V = s.V; s, over = under_collar(s); R = Room(V, np.column_stack([s.T, s.T[:, 2]]), .006, .03, box=(np.r_[-.24, V[:, 1].min() - .08, z1 - long - .16], np.r_[.24, V[:, 1].max() + .06, z1 + .04])); neck = p.b.j[p.at["neck_01"]]; out = []; low = z1 - long; k = np.abs(V[:, 0]) < .03; y = float(V[k & (np.abs(V[:, 2] - low) < .02)][:, 1].min()); ring = np.array((0., y - .012, low)); n = fine(56, 20); from trims import rope
    for sg in (1, -1):
        A = np.array((sg * .060, neck[1] + .012, z1 + .004)); X, N, _ = s.near(A[None]); A = X[0] + N[0] * .003; P, M = rope(R, A, ring + (sg * .004, 0, .004), .0030, n, 700, out=(sg * .02, -.03, 0)); P = slipped(s, over, P, worn[-1]) if over else P; t = unit(np.gradient(P, axis=0)); M = unit(M - t * (M * t).sum(1, keepdims=True))
        for _ in range(8): M[1:-1] = .5 * M[1:-1] + .25 * (M[:-2] + M[2:]); M = unit(M - t * (M * t).sum(1, keepdims=True))
        w = np.cross(t, M); half = wide / 2 * np.interp(np.arange(n), (0, n - 8, n - 1), (1, 1, .55)); y_ = np.array((-1, -.5, 0, .5, 1)); rows = P[:, None] + w[:, None] * (y_[None, :, None] * half[:, None, None]) + M[:, None] * .0006; H = rows.reshape(-1, 3); A_ = grid(n, 5, closed=False); q = H[A_]; A_ = A_ if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * np.repeat(M, 5, 0)[A_[:, 0]]).sum() > 0 else A_[:, ::-1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; U = np.column_stack([np.tile((y_ + 1) / 2 * .96 + .02, n), np.repeat(far / .60, 5)]); V2 = np.vstack([H, H - np.repeat(M, 5, 0) * .0007]); T = np.vstack([A_, A_[:, ::-1] + len(H)]); U = np.vstack([U, U]); out.append(rest(p, ribbon, V2, T, U[T].clip(.002, .998), np.vstack([s.near(H)[2]] * 2)))
    W = s.near(ring[None])[2]; tip = ring; hook = np.array([(0, 0, 0), (0, 0, -.006), (.0035, 0, -.011), (0, 0, -.016), (-.0035, 0, -.011), (0, 0, -.0065)]) + tip - (0, .002, 0); q = np.linspace(0, 5, fine(30, 12)); H = np.stack([np.interp(q, np.arange(6), hook[:, i]) for i in range(3)], 1); V2, T = tube(H, .0011, fine(8, 5)); out.append(rest(p, "hook", V2, T, np.full((len(T), 3, 2), .5), np.tile(W, (len(V2), 1)))); O = rounded(*size, .004); V2, T = slab(O, .0024, .0007); c = tip + (0, -.002, -.016 - size[1] / 2); down = c - (0, 0, size[1] / 2); d, _ = R(np.array([down, c])); lean = math.atan2(max(0., .006 - float(d[0])) - max(0., .006 - float(d[1])), size[1] / 2); y = -V2[:, 2] - .0012; z = V2[:, 1]; P = np.column_stack([-V2[:, 0], y, z]) + c; deep = max(0., .0052 - float(R(P)[0].min())); a = math.asin(min(.9, deep / size[1])) if deep else 0.; q = P - tip; P = tip + np.column_stack([q[:, 0], q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)]); deep = max(0., .0030 - float(R(P)[0].min())); P[:, 1] -= deep; T = outwards(P, T, np.tile(P.mean(0), (len(P), 1))); U = np.column_stack([.5 - V2[:, 0] / size[0] * -1 * -1, V2[:, 1] / size[1] + .5]).clip(.004, .996); U[:, 0] = .5 + (P[:, 0] - P[:, 0].mean()) / size[0]; out.append(rest(p, name, P, T, U[T].clip(.004, .996), np.tile(W, (len(P), 1)))); return out
def heaped(s, p, parts):
    """The clothes s together with parts that lie on them, such as lapels: what the next thing lies on. parts = what rest() gives."""
    import copy
    V, T, N, W, n = [s.V], [s.T], [s.N], [s.W], len(s.V)
    for _, v, t, _, w in parts: v = p.b.there(np.asarray(v, float), *four(w)); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); V.append(v); T.append(np.asarray(t) + n); N.append(unit(np.stack([np.bincount(t.ravel(), np.repeat(c[:, k], 3), len(v)) for k in range(3)], 1) + 1e-15)); W.append(w); n += len(v)
    b = copy.copy(s); b.V, b.T, b.N, b.W = (np.concatenate(x) for x in (V, T, N, W)); b.tree = BVHTree.FromPolygons(b.V.tolist(), b.T.tolist()); return b
def turned_(prof, c, axis, n):
    """A round thing: prof = [(radius, height)] around the axis through c."""
    x = unit(np.cross(axis, UP + (.01, 0, 0))); y = np.cross(axis, x); a = np.arange(n) / n * 2 * math.pi; ring = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; V = np.concatenate([c + axis * z + ring * max(r, 1e-5) for r, z in prof]); T = grid(len(prof), n); q = V[T]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); T = T[np.linalg.norm(m, axis=1) > 1e-13]; q = V[T]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return V, T if ((q.mean(1) - V.mean(0)) * m).sum() > 0 else T[:, ::-1]
class Outside:
    """Keeps a line around the neck on the uppermost layer: seen from the front on the chest, from above on the shoulders, from behind at the nape. Around the neck it stays outside the collar. s = what it lies on, worn = the garments with their collars."""
    def __init__(o, s, worn, neck):
        X = [np.zeros((0, 3))]
        for c in worn: g = c["g"]; X.append(g.X[g.who[np.isin(np.array([q.name for q in g.pieces])[g.piece], ("collar", "stand", "fall"))]].astype(float))
        X = np.concatenate(X); o.s = s; o.axis = np.array((0, (X[:, 1].min() + X[:, 1].max()) / 2 if len(X) else neck[1] - .035)); o.a = np.linspace(-math.pi, math.pi, 73); t = np.arctan2(X[:, 0], o.axis[1] - X[:, 1]); far = np.hypot(X[:, 0], X[:, 1] - o.axis[1]); o.ring = np.array([max([.050, *far[np.abs((t - a + math.pi) % (2 * math.pi) - math.pi) < .10]]) for a in o.a]); o.foot = float(X[:, 2].min()) if len(X) else 9.
    def __call__(o, P, r):
        q = P[:, :2] - o.axis; a = np.arctan2(P[:, 0], -q[:, 1]); w = np.hypot(*q.T); near = ss(P[:, 2], o.foot - r - .022, o.foot - r + .002) * ss(np.abs(a), .55, .95); P[:, :2] += q / np.maximum(w, 1e-6)[:, None] * (np.maximum(np.interp(a, o.a, o.ring) + r + .001 - w, 0) * near)[:, None]; b, c = ss(np.abs(a), .75, 1.45)[:, None], ss(np.abs(a), 1.9, 2.8)[:, None]; way = unit(np.array((0, -1., .12)) * (1 - b) + np.array((0, 0, 1.)) * b * (1 - c) + np.array((0, .45, 1.)) * c)
        for i in range(1, len(P) - 1): h = o.s.tree.ray_cast(Vector(P[i] + way[i] * .10), Vector(-way[i]), .16)[0]; P[i] += way[i] * max(0., r + .0006 - float((P[i] - np.array(h)) @ way[i])) if h is not None else 0.
        return P
def stethoscope(p, worn, parts=(), left=(.082, .285), right=(-.080, .215), r=.0046):
    """A stethoscope laid around the neck, over the collar: the chest piece hangs on the left side, the ear tubes on the right one. parts = lapels and collars that it lies on; left, right = (across, how far below the neck) where the rubber ends."""
    s = heaped(Cloth(*worn), p, parts); z1 = float(s.V[:, 2].max()); neck = p.b.j[p.at["neck_01"]]; V = s.V; R = Room(V, np.column_stack([s.T, s.T[:, 2]]), .005, .03, box=((-.24, V[:, 1].min() - .06, z1 - .48), (.24, neck[1] + .16, z1 + .05))); out = []; say = lambda name, v, t, w: out.append(rest(p, name, v, t, np.full((len(t), 3, 2), .5), w)); lay = lambda q, gap: (lambda X, N, W: (X + N * gap, N, W))(*s.near(q))
    def front(x, z): y = np.array([s.tree.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0] or (x, neck[1] - .1, z)])[0]; return np.array(y, float) - (0, r, 0)
    back = s.tree.ray_cast(Vector((0, neck[1] + .4, z1 - .030)), Vector((0, -1, 0)))[0]; nape = np.array(back, float) + (0, r, .012); way = [front(left[0], z1 - left[1]), front(left[0] * .95, z1 - left[1] * .55), front(left[0] * .88, z1 - .075), np.array((.066, neck[1] + .012, z1 + .004)), np.array((.044, nape[1] - .014, nape[2] + .006)), nape]; way = way + [q * (-1, 1, 1) for q in way[-2:-4:-1]] + [front(right[0] * .88, z1 - .075), front(right[0] * .95, z1 - right[1] * .55), front(right[0], z1 - right[1])]
    way = np.array(way); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]; n = fine(230, 70); P = np.stack([np.interp(np.linspace(0, d[-1], n), d, way[:, i]) for i in range(3)], 1)
    outside = Outside(s, worn, neck)
    for k in range(260):
        P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:]); P[1:-1, 2] -= .00006
        if k % 4 == 3 or k > 250: P = outside(P, r)
        if k % 20 == 19: d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, i]) for i in range(3)], 1)
    m = fine(16, 7); v, t = tube(P, r, m); W = s.near(P)[2]; around = lambda W, m: np.vstack([np.repeat(W, m, 0), W[:1], W[-1:]]); say("rubber_tube", v, t, around(W, m))
    # the chest piece: a stem, the flat side on the cloth, the bell outside
    e = P[0]; _, N, w = s.near(e[None]); down = unit((P[0] - P[min(8, n - 1)])[None])[0]; c, N, _ = lay((e + down * .036)[None], 0.); N = unit(N + (0, -.6, 0))[0]; down = unit((down - N * (down @ N))[None])[0]; c = c[0] + N * .0012; q = np.array([c + down * (.0225 * math.cos(a)) + np.cross(N, down) * (.0225 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24)]); c = c + N * max(0., .0010 - float(R(q)[0].min())); prof = [(0, 0), (.0200, 0), (.0219, .0009), (.0224, .0022), (.0224, .0044), (.0212, .0056), (.0130, .0064), (.0086, .0080), (.0080, .0100), (.0086, .0122), (.0138, .0152), (.0150, .0164), (.0148, .0174), (.0138, .0172), (.0100, .0150), (.0050, .0136), (0, .0134)]; v, t = turned_(prof, c, N, fine(64, 24)); say("steel", v, t, np.repeat(w, len(v), 0)); stem = np.array([e - down * .006, e, e + (c + N * .0075 - down * .010 - e) * .55, c + N * .0085 - down * .004]); a = np.linspace(0, 3, fine(20, 8)); stem = np.stack([np.interp(a, np.arange(4), stem[:, i]) for i in range(3)], 1); v, t = tube(flow(stem), np.interp(a, (0, .9, 1., 3), (r + .0006, r + .0006, .0031, .0031)), m); say("steel", v, t, np.repeat(w, len(v), 0))
    # the ear tubes: the rubber forks, two bent steel tubes lie side by side on the chest, a spring holds them
    e = P[-1]; down = unit((P[-1] - P[-min(9, n)])[None])[0]; _, N, w = s.near(e[None]); down = unit((down * (.25, 1, 1) + (0, 0, -.5))[None])[0]; side = unit(np.cross(N[0], down)[None])[0]; far = np.linspace(0, 1, fine(56, 18)); long = .150; steel = []
    for sg in (1, -1):
        x = sg * (.0042 + .0230 * ss(far, .02, .55) - .0125 * ss(far, .72, 1.)); q = e + down * (far * long)[:, None] + side * x[:, None]; X, M, Wq = lay(q, .0040); X = flow(X, 6); X += M * np.maximum(.0036 - R(X)[0], 0)[:, None]; cut = int(.24 * len(far)); a, b = X[: cut + 1], X[cut:]; v, t = tube(np.vstack([e - down * .010, e - down * .003, a[1:]]), np.r_[.0050, .0050, np.linspace(.0050, .0036, len(a) - 1)], m); say("rubber_tube", v, t, around(np.vstack([Wq[:2], Wq[1: cut + 1]]), m)); v, t = tube(b, .0027, m); say("steel", v, t, around(Wq[cut:], m)); steel.append((b, M[cut:], Wq[cut:]))
        o = unit((X[-1] - X[-3])[None])[0]; v, t = turned_([(0, -.0045), (.0036, -.0040), (.0046, -.0015), (.0062, .0020), (.0064, .0050), (.0052, .0082), (.0028, .0100), (0, .0104)], X[-1], o, fine(28, 12)); say("ear_tip", v, t, np.repeat(Wq[-1:], len(v), 0))
    k = int(.16 * len(steel[0][0])); a, b = steel[0][0][k], steel[1][0][k]; M = steel[0][1][k]; x = np.linspace(0, 1, fine(24, 9)); q = a + (b - a) * x[:, None] + down * (.020 * np.sin(np.pi * x) ** .8)[:, None] + M * .0016; v, t = tube(q, .0030, fine(10, 5), .22, M); say("steel", v, t, around(np.repeat(steel[0][2][k: k + 1], len(q), 0), fine(10, 5))); return out
def flow(P, rounds=3):
    P = P.copy()
    for _ in range(rounds): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
    return P
# ---------------------------------------------------------------- pictures
def leather(colour, long=1., high=.034, stitched=True, shine=.4, seed=4, holes=()):
    """A strip of leather: the lower half of the picture is the belt around the waist, the upper half its end. holes = how far from the buckle they are punched through that end, in millimetres."""
    def f(size):
        c = lin(colour); sx, sy = long * 1000 / size, high * 2000 / size
        def rows(r0, r1):
            pad = 2; r = np.arange(r0 - pad, r1 + pad); y = ((r + .5) / size).astype(F32)[:, None]; x = ((np.arange(size) + .5) / size).astype(F32)[None]; X = np.broadcast_to(x * F32(long * 1000), (len(r), size)); Y = np.broadcast_to((y % F32(.5)) * F32(high * 2000), (len(r), size)); P = (X, Y, np.broadcast_to(y * F32(90), X.shape)); big, mid, fine_ = noise3(P, 26., seed, 3), noise3(P, 4., seed + 1, 2), np.abs(noise3(P, .9, seed + 2, 2)); h = F32(.030) * ss(fine_, 0, .11).astype(F32) + F32(.02) * mid; d = np.minimum(Y - F32(high * 30), F32(high * 970) - Y); C = np.broadcast_to(c, (*X.shape, 3)) * (1 + F32(.12) * big + F32(.10) * mid)[..., None]; rough = F32(.62 - .3 * shine) + F32(.08) * big
            if stitched: row = bell((d - 3.2) / .36).astype(F32); dash = ss(np.abs((X / F32(3.4)) % 1 - F32(.5)), .46, .36).astype(F32); h += F32(.15) * row * dash - F32(.15) * bell((d - 3.2) / .8).astype(F32); C *= (1 - F32(.3) * row * (1 - dash))[..., None]
            up = y > F32(.5); wear = ss(d, 1.4, -.2).astype(F32); C = mix(C, np.clip(c * 1.8 + F32(.03), 0, 1), F32(.35) * wear); cut = slice(pad, -pad); h = np.where(up, h - F32(.25) * bell((X - F32(20 * long + 26 + 27)) / F32(1.2)).astype(F32), h)
            for at in holes: r = np.hypot(X - F32(20 * long + 26 + at), Y - F32(high * 500)); r = np.where(up, r, F32(99)); C = C * (1 - F32(.94) * ss(r, 2.0, 1.6).astype(F32) - F32(.22) * bell((r - 2.3) / .5).astype(F32))[..., None]; h = h - F32(.5) * ss(r, 2.3, 1.5).astype(F32); rough = np.where(r < 1.8, F32(.95), rough)
            gx, gy = np.gradient(h, axis=1) / F32(sx), np.gradient(h, axis=0) / F32(sy); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32)[cut], np.stack([-gx * k, -gy * k, k], -1).astype(F32)[cut], np.stack([np.ones_like(rough), np.clip(rough, .1, 1), 0 * rough], -1).astype(F32)[cut]
        return (*by_rows(size, rows), {"Coat Weight": .3 * shine, "Coat Roughness": .3})
    return f
def drawn(make, w, h, rough=.45, metallic=0., relief=.0, coat=0., mm=60., thread=0., grain=.0, both=0):
    """The picture of a plate, a card, or a badge from a drawing: make(Canvas) paints on w x h units. relief = height of the light parts in millimetres, thread = 1 for stitched pictures, mm = width of the thing."""
    def f(size):
        import labels
        from ground import blur
        k = max(1, int(round(min(2048, max(512, size // 2)) / max(w, h)))); keep = labels.SHARP; labels.SHARP = k
        try: c = labels.Canvas(w, h, "#ffffff"); make(c); a = c.done()
        finally: labels.SHARP = keep
        H, W = a.shape[:2]; step = mm / W; g = a.mean(-1); y, x = np.meshgrid(np.arange(H, dtype=F32) * F32(step), np.arange(W, dtype=F32) * F32(step), indexing="ij"); P = (x, y, 0 * x); n = noise3(P, 3., 7, 3); height = F32(relief) * blur(g, 1) + F32(grain) * noise3(P, .35, 8, 2)
        if thread: s = np.sin((x * F32(.92) + y * F32(.39)) * F32(2 * math.pi / .42)); row = np.abs(((x * F32(-.39) + y * F32(.92)) / F32(3.0) + F32(.12) * s) % 1 - F32(.5)); height += F32(.055) * s + F32(.03) * ss(row, .5, .42); a = a * (1 + F32(.10) * s)[..., None]
        o = np.dstack([np.ones_like(g), np.clip(rough + .12 * n, .05, 1), np.full_like(g, metallic)]).astype(F32); return np.clip(a, 0, 1).astype(F32), normals_from(height, step), o, ({"Coat Weight": coat, "Coat Roughness": .08} if coat else {})
    return f
def webbing(base, stripes=(), wide=15.5, long=600., text=None):
    """A woven ribbon; stripes = [(place across 0..1, width, colour)]."""
    def f(size):
        w = max(128, size // 16); h = max(1024, size); y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij"); x, y = x.astype(F32), y.astype(F32); C = np.broadcast_to(lin(base), (h, w, 3)).copy()
        for at, wd, c in stripes: C = mix(C, lin(c), ss(np.abs(x - at), wd / 2 + .01, wd / 2 - .01).astype(F32))
        X, Y = x * F32(wide), y * F32(long); rib = np.sin(X * F32(2 * math.pi / .9)) * np.sin((Y + F32(.45) * np.floor(X / F32(.45))) * F32(2 * math.pi / 1.0)); edge = np.minimum(X, wide - X); ht = F32(.06) * rib + F32(.10) * ss(edge, .9, .3).astype(F32); C = C * (1 + F32(.13) * rib + F32(.08) * noise3((X, Y, 0 * X), 9., 3, 2))[..., None]; gx, gy = np.gradient(ht, axis=1) / (wide / w), np.gradient(ht, axis=0) / (long / h); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([np.ones_like(x), np.full_like(x, .86), 0 * x]).astype(F32)
    return f
def twilled(colour, wide=46., long=125., stitched=True, seed=5, thread=.5):
    """A strip of the cloth of a uniform: its oblique ribs and a row of stitches along the edges. The picture lies across the strip and along it."""
    def f(size):
        w, h = max(256, size // 4), max(512, size // 2); y, x = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij"); X, Y = x.astype(F32) * F32(wide), y.astype(F32) * F32(long); P = (X, Y, 0 * X); rib = np.sin((X + Y) * F32(2 * math.pi / (thread * 2.1))); th = np.sin(X * F32(2 * math.pi / thread)) * np.sin(Y * F32(2 * math.pi / thread)); ht = F32(.05) * rib + F32(.02) * th; C = np.broadcast_to(lin(colour), (h, w, 3)) * (1 + F32(.09) * rib + F32(.07) * noise3(P, 7., seed, 3) + F32(.05) * noise3(P, .7, seed + 1, 1))[..., None]; d = np.minimum(np.minimum(X, wide - X), np.minimum(Y + 9, long - Y))
        if stitched: row = bell((d - 3.) / .34).astype(F32); dash = ss(np.abs(((X + Y) / F32(2.6)) % 1 - F32(.5)), .46, .34).astype(F32); ht += F32(.10) * row * dash - F32(.12) * bell((d - 3.) / .9).astype(F32); C = C * (1 - F32(.25) * row * (1 - dash))[..., None]
        gx, gy = np.gradient(ht, axis=1) / (wide / w), np.gradient(ht, axis=0) / (long / h); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([np.ones_like(X), np.full_like(X, .88), 0 * X]).astype(F32)
    return f
def stud(p, spot, r=.0055, name="stud", lift=0.):
    """A small round button of metal at (point, outwards, shares of the bones) of the standing person."""
    P, n, W = spot; x = unit(np.cross(n, UP)); y = np.cross(n, x); m = fine(28, 10); a = np.arange(m) / m * 2 * math.pi; prof = [(1., 0.), (1.02, .25), (.94, .55), (.72, .86), (.40, 1.), (.0001, 1.05)]; V = np.concatenate([P + n * (lift + z * r * .55) + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r * q for q, z in prof]); T = outwards(V, grid(len(prof), m), np.tile(P, (len(V), 1))); U = (np.concatenate([np.column_stack([np.cos(a), np.sin(a)]) * q for q, _ in prof]) * .48 + .5); return rest(p, name, V, T, U[T].clip(.002, .998), np.tile(np.asarray(W).reshape(1, -1), (len(V), 1)))
def ranked(colour, bars=2, gold="#c9a04a", wide=46., long=125., first=20., apart=10., high=5.4):
    """A shoulder strap with bars of gold thread across it, counted from its outer end."""
    ground = twilled(colour, wide, long)
    def f(size):
        C, N, O = ground(size); h, w = C.shape[:2]; y, x = np.meshgrid((np.arange(h, dtype=F32) + .5) / h * F32(long), (np.arange(w, dtype=F32) + .5) / w * F32(wide), indexing="ij"); ht = np.zeros_like(x); C, O = C.copy(), O.copy()
        for k in range(bars): d = np.minimum(high / 2 - np.abs(y - (first + k * apart)), wide * .36 - np.abs(x - wide / 2)); on = ss(d, -.05, .20).astype(F32); s = np.sin((x + F32(.18) * y) * F32(2 * math.pi / .48)); ht += on * (F32(.55) * ss(d, 0, 1.1).astype(F32) + F32(.07) * s); C = mix(C, srgb(np.broadcast_to(lin(gold), C.shape) * (F32(.86) + F32(.24) * s)[..., None]).astype(F32), on); O[..., 1] = mix(O[..., 1:2], np.full_like(O[..., 1:2], .44), on)[..., 0]; O[..., 2] = np.maximum(O[..., 2], F32(.55) * on)
        gx, gy = np.gradient(ht, axis=1) / (wide / w), np.gradient(ht, axis=0) / (long / h); n = np.dstack([N[..., 0] - gx, N[..., 1] - gy, N[..., 2]]); return C, (n / np.linalg.norm(n, axis=2, keepdims=True)).astype(F32), O
    return f
