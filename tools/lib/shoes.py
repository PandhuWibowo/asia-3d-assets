"""Closed shoes: leather, cloth, or rubber drawn over a last, on a sole, with laces. Made around the feet of the person who wears them; the right one is the left one mirrored.
A last is the foot itself with room for the toes. The upper is stretched over it like a skin from the sole to the opening for the ankle, which is how a shoemaker does it.
Places are seen from under the ankle: across (towards the big toe), forwards, up, in metres."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import Room, unit
from complexion import by_rows, cells3, noise3, srgb
from ground import F32, mix, ss
from solid import LEVEL
from trims import bell, corners, grid, lin
# side, back, front = height of the opening above the inner sole, sole = thickness at the heel and under the ball, toe = room before the toes, box = height of the toes, round = half width and depth of the tip, lace = rows of laces
KINDS = dict(derby=dict(round=(.0300, .034), side=.054, back=.062, front=.082, sole=(.024, .013), toe=.016, box=.027, lace=5, bow=1, welt=.0036, arch=.006),
             sneaker=dict(round=(.0360, .034), side=.056, back=.068, front=.090, sole=(.026, .020), toe=.012, box=.033, lace=6, bow=1, welt=.0030, arch=0.),
             boot=dict(round=(.0360, .036), side=.185, back=.185, front=.190, sole=(.028, .018), toe=.014, box=.034, lace=10, bow=0, welt=.0045, arch=.006),
             rubber=dict(round=(.0380, .036), side=.235, back=.235, front=.240, sole=(.026, .017), toe=.014, box=.036, lace=0, bow=0, welt=.0030, arch=.004, wide=.014),
             flat=dict(round=(.0290, .030), side=.038, back=.050, front=-1., sole=(.012, .007), toe=.008, box=.019, lace=0, bow=0, welt=.0010, arch=0.))
DENSE = 1440  # directions in which an outline is measured
def tube(P, r, m=8, flat=1., up=None):
    """A round (or flattened) string along the points P: (points, triangles)."""
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); n = np.tile(np.array((0, 0, 1.)) if up is None else up, (len(P), 1)) if up is None or np.ndim(up) == 1 else np.asarray(up, float); n = unit(n - t * (n * t).sum(1, keepdims=True))
    for _ in range(3): n[1:-1] = .5 * n[1:-1] + .25 * (n[:-2] + n[2:]); n = unit(n - t * (n * t).sum(1, keepdims=True))
    w = np.cross(t, n); a = np.arange(m) / m * 2 * math.pi; r = np.broadcast_to(np.asarray(r, float), (len(P),)); V = (P[:, None] + w[:, None] * (np.cos(a)[None, :, None] * r[:, None, None]) + n[:, None] * (np.sin(a)[None, :, None] * r[:, None, None] * flat)).reshape(-1, 3); T = grid(len(P), m); k = len(V); V = np.vstack([V, P[:1], P[-1:]]); i = np.arange(m); j = (i + 1) % m; T = np.vstack([T, np.stack([j, i, np.full(m, k)], 1), np.stack([(len(P) - 1) * m + i, (len(P) - 1) * m + j, np.full(m, k + 1)], 1)]); return V, outwards(V, T, np.vstack([np.repeat(P, m, 0), P[:1] + t[:1], P[-1:] - t[-1:]]))
def outwards(V, T, middle):
    """Turns all triangles the other way if they look inwards."""
    q = V[T]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return T if (n * (q.mean(1) - middle[T].mean(1))).sum() > 0 else T[:, ::-1]
def knitted(colour, size, around=236., long=158.):
    """A knitted sock: ribs from top to bottom, and in them the small stitches. The picture lies around the leg and up it."""
    w, h = max(512, size // 2), max(512, size // 2); y, x = np.meshgrid((np.arange(h) + .5) / h * long, (np.arange(w) + .5) / w * around, indexing="ij"); x, y = x.astype(F32), y.astype(F32); P = (x, y, 0 * x); rib = np.cos(x * F32(2 * math.pi / 2.62)); s = np.abs((x / F32(.655)) % 1 - F32(.5)); stitch = np.sin((y / F32(.62) + s * F32(1.1)) * F32(2 * math.pi)); ht = F32(.16) * rib + F32(.035) * stitch * (F32(.6) + F32(.4) * rib); C = np.broadcast_to(lin(colour), (h, w, 3)) * (1 + F32(.30) * rib + F32(.12) * stitch + F32(.10) * noise3(P, 6., 5, 3) + F32(.10) * noise3(P, .5, 6, 1))[..., None]
    gx, gy = np.gradient(ht, axis=1) / (around / w), np.gradient(ht, axis=0) / (long / h); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([(F32(.80) + F32(.20) * rib).clip(0, 1), np.full_like(x, .92), 0 * x]).astype(F32)
class Shoes:
    """kind = one of KINDS; colour = the upper, sole, lace, lining; every measure of KINDS can be given anew. lift = how high the foot stands in it (Folk lift)."""
    def __init__(s, body, m, kind="derby", colour="#1a1512", sole="#16120f", lace=None, lining="#4a3626", shine=.5, dust=.35, seed=3, socks="#1b1b1f", **how):
        from wardrobe import hull
        s.b, s.kind, s.colours, s.shine, s.dust, s.seed = body, kind, (colour, sole, lace or colour, lining), shine, dust, seed; h = s.how = {**KINDS[kind], **how}; s.socks = socks if h["side"] < .1 and h["front"] > 0 else None; s.leg = None; s.F, s.fx, s.fy = m.F / 1000, m.fx, m.fy; at = s.at = body.rig.at; b = body; own = lambda *n: sum(b.share[:, k] * np.isin(b.bone[:, k], [at[q + "_l"] for q in n]) for k in range(4)); foot, leg = own("foot", "ball"), own("foot", "ball", "calf"); L = np.stack([(b.V - s.F) @ s.fx, (b.V - s.F) @ s.fy, b.V[:, 2]], 1); s.lift = float(L[foot > .5, 2].min()); fine = LEVEL[0] == 0; n = s.n = 144 if fine else 64; all_ = np.arange(DENSE) / DENSE * 2 * math.pi; E_ = np.stack([np.cos(all_), np.sin(all_)], 1); take = None
        def around(P, r, soft=.13):
            """The outline of the points P from above, r wider."""
            H = hull(P[:, :2]); c = (H.min(0) + H.max(0)) / 2; own_ = ((H - c) @ E_.T).max(0); k = np.fft.rfft(own_); sup = np.fft.irfft(k * np.exp(-(np.arange(len(k)) * soft) ** 2 / 2), DENSE); sup += r + .8 * max(0., float((own_ - sup).max())); ds = (np.roll(sup, -1) - np.roll(sup, 1)) / (4 * math.pi / DENSE); W = c + E_ * sup[:, None] + np.stack([-E_[:, 1], E_[:, 0]], 1) * ds[:, None]  # rounded with a bell curve, which never makes a corner
            if take is None: return W
            return np.stack([np.interp(take, np.arange(DENSE + 1), np.r_[W[:, i], W[0, i]]) for i in (0, 1)], 1)
        E = np.concatenate([b.Q[:, [i, (i + 1) % 4]] for i in range(4)]); E = E[(leg[E] > .5).all(1)]
        def cut(z):
            """Where the edges of the skin of foot and leg pass the height z: between two rings of points there are none to look for."""
            p, q = L[E[:, 0]], L[E[:, 1]]; k = (p[:, 2] - z) * (q[:, 2] - z) < 0; p, q = p[k], q[k]; return p + (q - p) * ((z - p[:, 2]) / (q[:, 2] - p[:, 2]))[:, None]
        F = L[(foot > .5) & (L[:, 2] < s.lift + .030)][:, :2]; far = F[:, 1].max(); tip = F[F[:, 1] > far - .045]; a_, b_ = h["round"]; e = np.linspace(0, math.pi, 40); c = .5 * (tip[:, 0].min() + tip[:, 0].max()) + .003; F = np.vstack([F, np.column_stack([c + a_ * np.sign(np.cos(e)) * np.abs(np.cos(e)) ** .85, far + h["toe"] - b_ + b_ * np.sin(e) ** .85])]); O = around(F, .0045); far_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(O, -1, 0) - O, axis=1))]; q4 = DENSE // 4; take = np.concatenate([np.interp(np.arange(n // 4) / (n // 4), (lambda w: (w - w[0]) / (w[-1] - w[0]))(.62 * far_[q * q4:(q + 1) * q4 + 1] / far_[-1] + .38 * np.linspace(0, .25, q4 + 1)), np.arange(q * q4, (q + 1) * q4 + 1)) for q in range(4)]); ang = take / DENSE * 2 * math.pi; D = np.stack([np.cos(ang), np.sin(ang)], 1); O = np.stack([np.interp(take, np.arange(DENSE + 1), np.r_[O[:, i], O[0, i]]) for i in (0, 1)], 1); y0, y1 = O[:, 1].min(), O[:, 1].max(); s.long = long = y1 - y0; v = lambda y: (y - y0) / long; mid = O.mean(0); q = v(O[:, 1]); O[:, 0] -= .008 * bell((q - .42) / .16) * (O[:, 0] > mid[0])
        for _ in range(3): O = .5 * O + .25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
        y0, y1 = O[:, 1].min(), O[:, 1].max(); s.y0, s.y1, s.long = y0, y1, y1 - y0; s.ball = float((b.J[at["ball_l"]] - s.F) @ s.fy); heel, fore = h["sole"]; s.top = lambda y: fore + (heel - fore) * ss(v_(y), .55, .28) + .007 * ss(v_(y), .80, 1.04) ** 1.5; s.low = lambda y: h["arch"] * ss(v_(y), .285, .300) * ss(v_(y), .56, .42) + .007 * ss(v_(y), .80, 1.04) ** 1.5; v_ = s.v = lambda y: (np.asarray(y) - s.y0) / s.long; t = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); s.O, s.N = O, N
        # the last: the foot, and around it a form with room for the toes
        foot_ = (leg > .5) & (L[:, 2] < s.lift + max(h["side"], .06) + .07); used = foot_[b.Q].all(1); lo, hi = np.r_[O.min(0) - .02, -.01], np.r_[O.max(0) + .02, s.lift + max(h["side"], h["back"], .09) + .05]; box = (lo, hi); wide = h.get("wide", 0.); R = Room(L, b.Q[used], .0035, .02, box=box); ys = np.linspace(y0 + .0015, y1 - .0015, 44); ring = []; P = L[(foot > .3)]; tops = np.array([P[np.abs(P[:, 1] - y) < .006][:, 2].max() if (np.abs(P[:, 1] - y) < .006).any() else 0. for y in ys]); tops = np.minimum(tops, s.lift + .062); yt = y1 - .058; box_ = h["box"] * np.sqrt(np.clip(1 - np.clip((ys - yt) / (y1 - yt), 0, 1) ** 2.6, 0, 1)) * (ys > yt - .03); base = s.top(ys); tops = np.maximum(tops, base + box_); tops[0] = tops[1]
        for _ in range(3): tops[1:-1] = np.maximum(tops[1:-1], .25 * tops[:-2] + .5 * tops[1:-1] + .25 * tops[2:])
        a = np.linspace(0, 2 * math.pi, 36, endpoint=False)
        for y, top, z in zip(ys, tops, base): d = O[:, 1] - y; k = np.flatnonzero(np.sign(d) != np.sign(np.roll(d, -1))); x = np.sort([O[i, 0] + (O[(i + 1) % n, 0] - O[i, 0]) * d[i] / (d[i] - d[(i + 1) % n]) for i in k]); c, w = (x[0] + x[-1]) / 2, max((x[-1] - x[0]) / 2 - .0030, .0004); p = lambda t, e: np.sign(t) * np.abs(t) ** e; hill = max(top - z, .002); ring.append(np.column_stack([c + w * p(np.cos(a), .80), np.full(36, y), np.where(np.sin(a) > 0, z + hill * p(np.sin(a), .80), z + .004 * np.sin(a))]))
        V = np.vstack(ring + [ring[0].mean(0)[None], ring[-1].mean(0)[None]]); m_ = len(ring) * 36; i = np.arange(36); j = (i + 1) % 36; T = np.vstack([grid(len(ring), 36), np.stack([j, i, np.full(36, m_)], 1), np.stack([m_ - 36 + i, m_ - 36 + j, np.full(36, m_ + 1)], 1)]); T = outwards(V, T, np.vstack([np.repeat([r.mean(0) for r in ring], 36, 0), ring[0].mean(0)[None] + (0, .01, 0), ring[-1].mean(0)[None] - (0, .01, 0)])); R.also(Room(V, np.column_stack([T, T[:, 2]]), .0035, .02, box=box)); s.R = R
        # the opening, and the skin between it and the sole. The heel is wider than the ankle, and at the back the edge follows the heel
        zc = s.lift + max(h["side"], .088); leg_ = L[(leg > .5) & (np.abs(L[:, 2] - zc) < .012)]; C = around(leg_ if len(leg_) > 8 else cut(zc), .0050 + wide, .30); f, r = np.clip(D[:, 1], 0, 1), np.clip(-D[:, 1], 0, 1); low_ = cut(s.lift + h["back"] - .004) if h["side"] < .1 else []; C = C if len(low_) < 9 else C + (around(low_, .0046 + wide, .22) - C) * ss(r, .15, .75)[:, None]; high = s.lift + h["side"] + (h["back"] - h["side"]) * r ** 2 + ((h["front"] if h["front"] > 0 else .010) - h["side"]) * f ** (3 if h["front"] > 0 else 1.4)
        if h["front"] < 0: C[:, 1] += f ** 1.4 * (s.ball - .012 - C[:, 1])  # an open shoe: the edge runs in front of the instep
        rows = s.rows = 40 if fine else 20; k = np.linspace(0, 1, rows)[:, None, None]; A = np.column_stack([O - N * .0022, s.top(O[:, 1])]); B = np.column_stack([C, high])
        for _ in range(12 if s.socks else 0):  # the edge stays clear of the foot at its own height, not only where the ankle was measured
            d, u = R(B); u = unit(u * (1, 1, 0)); B[:, :2] += u[:, :2] * np.maximum(.0046 + wide - d, 0)[:, None]; B[:, :2] = .5 * B[:, :2] + .25 * (np.roll(B, 1, 0) + np.roll(B, -1, 0))[:, :2]
        if h["front"] < 0:  # the edge of an open shoe lies on the instep, not in it
            for _ in range(140): d, _u = R(B); B[:, 2] += .0005 * ((d < .0031) & (f > .02))
            for _ in range(5): B = .5 * B + .25 * (np.roll(B, 1, 0) + np.roll(B, -1, 0))
        P = A * (1 - k) + B * k; P[1:-1, :, 2] += (.02 * np.sin(np.pi * k))[1:-1, :, 0]; gap = .0028
        for it in range(700 if fine else 300):
            Q = .25 * (np.roll(P, 1, 1) + np.roll(P, -1, 1))[1:-1] + .25 * (P[:-2] + P[2:]); d, u = R(Q.reshape(-1, 3)); P[1:-1] = (Q.reshape(-1, 3) + u * np.maximum(gap - d, 0)[:, None]).reshape(Q.shape)
        if s.socks: zs = np.arange(s.lift + .046, s.lift + .205, .0045 if fine else .012); s.leg = np.stack([np.column_stack([around(cut(z), .0014), np.full(n, z)]) for z in zs]); s.leg[1:-1] = .5 * s.leg[1:-1] + .25 * (s.leg[:-2] + s.leg[2:])
        if s.socks:  # inside the shoe the sock lies under the leather
            tree = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), outwards(P.reshape(-1, 3), grid(rows, n), (P.mean(1, keepdims=True) * np.ones_like(P)).reshape(-1, 3)).tolist()); X = s.leg.reshape(-1, 3); edge = P[-1]
            for i, q in enumerate(X):
                if q[2] > edge[np.argmin(((edge[:, :2] - q[:2]) ** 2).sum(1)), 2] + .001: continue
                x, m, _, _ = tree.find_nearest(Vector(q)); far = (Vector(q) - x).dot(m)
                if far > -.0012: X[i] = q - np.array(m) * (far + .0012)
            s.leg = X.reshape(s.leg.shape)
        s.P = P; s.mid = P[:, n // 4]; s.build()
    def world(s, V): return s.F + V[:, :1] * s.fx + V[:, 1:2] * s.fy + V[:, 2:] * (0, 0, 1.)
    def build(s):
        """All parts of the left shoe: (material, points, triangles, corners in the picture)."""
        n, P, O, N, h, out = s.n, s.P, s.O, s.N, s.how, []; u = np.r_[np.arange(n), n] / n; k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; V = P.reshape(-1, 3); T = grid(s.rows, n); U = corners(s.rows, n, u, .30 + .69 * k / k[-1]); c = np.broadcast_to(s.mid[None], (1,) + s.mid.shape); inner = P.mean(1, keepdims=True) * np.ones_like(P); t = outwards(V, T, inner.reshape(-1, 3)); U = U if t is T else U[:, ::-1]; s.upper = (V, t); s.v_of = .30 + .69 * k / k[-1]; out.append(("shoe", V, t, U))
        # the edge of the opening, rolled inwards, and the lining behind it
        e = P[-1]; m = e.mean(0); inwards = unit((m - e) * (1, 1, 0)); roll = [e, e + inwards * .0006 + (0, 0, .0007), e + inwards * .0022 + (0, 0, .0009), e + inwards * .0034 - (0, 0, .0004), e + inwards * .0040 - (0, 0, .006), e + inwards * .0046 - (0, 0, .024)]; roll[4:] = [s.within(r) for r in roll[4:]]; V = np.concatenate(roll); T = grid(len(roll), n); U = corners(len(roll), n, .5 + .49 * u, [.285, .280, .272, .264, .25, .14]); t = T if (np.cross(V[T[:n, 1]] - V[T[:n, 0]], V[T[:n, 2]] - V[T[:n, 0]]) @ (0, 0, 1.)).sum() > 0 else T[:, ::-1]; out.append(("shoe", V, t, U if t is T else U[:, ::-1])); bottom = np.vstack([roll[-1], [m - (0, 0, .024)]]); T = np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1); g = np.cross(bottom[T[:, 1]] - bottom[T[:, 0]], bottom[T[:, 2]] - bottom[T[:, 0]])[:, 2].sum(); T = T if g > 0 else T[:, ::-1]; out.append(("shoe", bottom, T, np.full((n, 3, 2), (.75, .16))))
        # the sole: its edge, its tread
        w, y = h["welt"], O[:, 1]; top, low = s.top(y), s.low(y); side = [(-.0024, top), (w - .0012, top + .0002), (w, top - .0008), (w + .0002, top - .0028), (w - .0004, top - .0040), (w - .0002, top * .55 + low * .45), (w - .0004, low + .0016), (w - .0020, low)]; rows = [np.column_stack([O + N * d, z]) for d, z in side]; V = np.concatenate(rows); T = grid(len(rows), n); cen = np.tile(np.r_[O.mean(0), .01], (len(V), 1)); cen[:, 1] = np.clip(V[:, 1], y.min() + .03, y.max() - .04); t = outwards(V, T, cen); U = corners(len(rows), n, u, [.118, .108, .100, .086, .078, .050, .018, .008]); out.append(("shoe", V, t, U if t is T else U[:, ::-1])); mid = O.mean(0); rings = [O + N * (w - .0020)] + [np.column_stack([mid[0] + (O[:, 0] - mid[0]) * q, mid[1] + (O[:, 1] - mid[1]) * (q * .4 + .6)]) for q in (.9, .72, .5, .25, .02)]; V = np.concatenate([np.column_stack([r, s.low(r[:, 1])]) for r in rings]); T = grid(len(rings), n); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2].sum(); T = T if g < 0 else T[:, ::-1]; U = np.column_stack([.01 + .46 * s.v(V[:, 1]), .21 + (V[:, 0] - mid[0]) / s.long * .46]); out.append(("shoe", V, T, U[T])); s.parts_ = out
        if s.socks: V = s.leg.reshape(-1, 3); T = grid(len(s.leg), n); U = corners(len(s.leg), n, u, np.linspace(.002, .998, len(s.leg))); t = outwards(V, T, np.repeat(s.leg.mean(1), n, 0)); out.append(("sock", V, t, U if t is T else U[:, ::-1]))
        if h["lace"]: s.laces()
    def within(s, P, deep=.0014):
        """The lining stays behind the leather, also where the upper leans inwards below its edge."""
        from mathutils import Vector
        V, T = s.upper; tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); out = np.array(P, float)
        for _ in range(3):
            for i, p in enumerate(out): q, n, *_ = tree.find_nearest(Vector(p)); h = float((p - np.array(q)) @ np.array(n)); out[i] = p - np.array(n) * max(0., h + deep)
        return out
    def empty(s, thick=.0026):
        """The left shoe without a foot in it: the lining goes down to an insole. The same list as parts_."""
        P, n = s.P, s.n; q1, q2 = np.gradient(P, axis=0), (np.roll(P, -1, 1) - np.roll(P, 1, 1)) / 2; N = np.cross(q1, q2); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); r = s.rows // 2; N *= np.sign((N[r] * (P[r] - P[r].mean(0))).sum())
        for _ in range(4): N[1:-1] = .5 * N[1:-1] + .25 * (N[:-2] + N[2:]); N = .5 * N + .25 * (np.roll(N, 1, 1) + np.roll(N, -1, 1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        e = P[-1]; m = e.mean(0); inwards = unit((m - e) * (1, 1, 0)); rows = [e, e + inwards * .0006 + (0, 0, .0007), e + inwards * .0018 + (0, 0, .0009), e + inwards * .0027 - (0, 0, .0002)]; floor = lambda y: s.top(y) + .0050; I = P - N * thick; low = next(i for i in range(s.rows) if (P[i][:, 2] - s.top(P[i][:, 1])).min() > .0075)
        for i in range(s.rows - 2, low - 1, -1): Q = I[i].copy(); Q[:, 2] = np.maximum(Q[:, 2], floor(Q[:, 1]) + .0004); rows.append(Q)
        O = rows[-1]; mid = O.mean(0); caps = [np.column_stack([mid[0] + (O[:, 0] - mid[0]) * q, mid[1] + (O[:, 1] - mid[1]) * (q * .4 + .6), np.zeros(n)]) for q in (.96, .80, .55, .28, 0.)]
        for c in caps: c[:, 2] = floor(c[:, 1]) - .0004
        rows += caps; V = np.concatenate(rows); T = grid(len(rows), n); u = np.r_[np.arange(n), n] / n; U = corners(len(rows), n, .5 + .49 * u, np.r_[.285, .280, .272, np.linspace(.264, .130, len(rows) - 3)]); g = np.cross(V[T[:n, 1]] - V[T[:n, 0]], V[T[:n, 2]] - V[T[:n, 0]])[:, 2].sum(); t = T if g > 0 else T[:, ::-1]
        return [x for i, x in enumerate(s.parts_) if i not in (1, 2) and x[0] != "sock"] + [("shoe", V, t, U if t is T else U[:, ::-1])]
    def on(s, y, x):
        """The place on the upper at y forwards and x beside the middle of the instep, and the way outwards."""
        if not hasattr(s, "tree"): V, T = s.upper; s.tree = BVHTree.FromPolygons(V.tolist(), T.tolist())
        c = np.interp(y, s.mid[::-1, 1], s.mid[::-1, 0]) if s.mid[0, 1] > s.mid[-1, 1] else np.interp(y, s.mid[:, 1], s.mid[:, 0]); from mathutils import Vector; z = float(np.interp(y, s.mid[::-1, 1], s.mid[::-1, 2])); q, n, *_ = s.tree.find_nearest(Vector((c + x, y, z + .004))); return np.array(q), np.array(n)
    def laces(s):
        """Laces from hole to hole, and a bow."""
        k = s.how["lace"]; a = s.mid[::-1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; gap = .0125 if s.kind != "boot" else .0165; s.eyes, out = [], []; r = np.random.default_rng(s.seed)
        for i in range(k):
            d = .010 + gap * i; y = float(np.interp(d, far, a[:, 1])); z = float(np.interp(d, far, a[:, 2])); wide = .0135 + .0012 * (k - i) / k; pair = []
            for x in (-wide, wide):
                from mathutils import Vector
                c = float(np.interp(d, far, a[:, 0])); s.on(y, 0) if not hasattr(s, "tree") else None; q, n, *_ = s.tree.find_nearest(Vector((c + x, y, z))); pair.append((np.array(q), np.array(n)))
            s.eyes.append(pair)
        def over(p, q, lift=.0022, r_=.00155, sag=0.):
            t = np.linspace(0, 1, 13)[:, None]; (a_, na), (b_, nb) = p, q; X = a_ + (b_ - a_) * t; n = unit(na + (nb - na) * t); from mathutils import Vector
            for i in range(len(X)): w, m, *_ = s.tree.find_nearest(Vector(X[i])); w, m = np.array(w), np.array(m); d = (X[i] - w) @ m; X[i] += m * max(0, .0004 - d)
            X += n * (lift * np.sin(np.pi * t) ** .45 - .0010) + (0, 0, 0); return tube(X, r_, 8, .62, n)
        for i, (p, q) in enumerate(s.eyes):
            out.append(over(p, q))
            if i and s.kind != "derby": out.append(over(s.eyes[i - 1][0], q, .0030)); out.append(over(s.eyes[i - 1][1], p, .0036))
        for p, q in s.eyes:
            for c, n in (p, q): x = unit(np.cross(n, (0, 1., 0))); y = np.cross(n, x); t = np.arange(16) / 16 * 2 * math.pi; ring = c + n * .0004 + (np.cos(t)[:, None] * x + np.sin(t)[:, None] * y) * .0024; V, T = _hoop(ring, n, .00062); out.append((V, T, "eyelet"))
        if s.how["bow"]:
            (a_, na), (b_, nb) = s.eyes[0]; c = (a_ + b_) / 2; n = unit(na + nb); x = unit(b_ - a_); y = np.cross(n, x); y = y if y[1] > 0 else -y; k0 = c + n * .0045; t = np.linspace(0, 1, 26)[:, None]
            for sg in (-1, 1):
                w = np.sin(np.pi * t); loop = k0 + sg * x * (.030 * np.sin(np.pi * t) ** .8) + y * ((.5 - t) * .020 * w ** .5 + .010 * w) + n * (.0050 * w - .010 * w ** 2 * t); s._rest(loop); out.append(tube(loop, .00150, 8, .62)); u = np.linspace(0, 1, 18)[:, None]; end = k0 + sg * x * (.020 * u + .006 * np.sin(5 * u)) + y * (.034 * u - .012 * u * u) + n * (.003 * np.sin(np.pi * u) - .012 * u); s._rest(end); out.append(tube(end, np.r_[np.full(15, .0015), .0011, .0011, .0010], 8, .7))
            t = np.linspace(0, 1, 9)[:, None]; out.append(tube(k0 - y * .0042 + y * .0084 * t + n * (.0024 * np.sin(np.pi * t)), .0026, 10, .75, n))
        for q in out: V, T = q[:2]; name = q[2] if len(q) > 2 else "lace"; s.parts_.append((name, V, T, np.full((len(T), 3, 2), .5)))
    def _rest(s, X):
        """Keeps a string on top of the shoe."""
        from mathutils import Vector
        for i in range(len(X)): w, m, *_ = s.tree.find_nearest(Vector(X[i])); w, m = np.array(w), np.array(m); d = (X[i] - w) @ m; X[i] += m * max(0, .0016 - d)
    def solid(s):
        """The left and the right shoe in the standing pose as closed solids, for the trousers that fall over them."""
        from wardrobe import filled
        out = []
        for q in "lr":
            P = []
            for (name, V, T, U, W), side in zip(s.parts(), ["l"] * len(s.parts_) + ["r"] * len(s.parts_)):
                if name in ("shoe", "lace") and side == q: bone = np.argsort(-W, 1)[:, :4]; share = np.take_along_axis(W, bone, 1); X = s.b.there(V, bone, share); P += [X, X[T].mean(1)]
            P = np.concatenate(P); c = s.b.j[s.at[f"foot_{q}"]][:2]; P[:, :2] += unit(P[:, :2] - c) * .0015; P[:, 2] += .0015; out.append(filled(P, c, 112, .008))
        return out
    def parts(s):
        out, b, at = [], s.b, s.at
        for sg in (1, -1):
            q = "l" if sg > 0 else "r"
            for name, V, T, U in s.parts_:
                X = s.world(V); W = np.zeros((len(V), len(b.rig.names))); k = ss(V[:, 1], s.ball - .014, s.ball + .014); c = ss(V[:, 2], s.lift + .070, s.lift + .150); W[:, at[f"ball_{q}"]] = k * (1 - c); W[:, at[f"calf_{q}"]] = c; W[:, at[f"foot_{q}"]] = (1 - k) * (1 - c)
                if sg < 0: X = X * (-1, 1, 1) + (b.J[at["foot_r"]] * (1, 1, 0) - b.J[at["foot_l"]] * (-1, 1, 0))
                out.append((name, X, T if sg > 0 else T[:, ::-1], U if sg > 0 else U[:, ::-1], W))
        return out
    # ------------------------------------------------------------ pictures
    def pictures(s):
        from person import linear, plain
        from ground import hexa
        return dict(sock=lambda n: knitted(s.socks, n), shoe=lambda n: s.picture(max(1024, n // 2)), lace=lambda n: plain("lace", linear(hexa(s.colours[2])), .80), eyelet=lambda n: metal("eyelet", "#8d8a84" if s.kind != "derby" else "#2a2622"))
    def picture(s, size):
        """The upper with its grain, folds, seams, and dust, the edge of the sole, the tread, and the lining."""
        n, P, h, kind = s.n, s.P, s.how, s.kind; G = np.concatenate([P, P[:, :1]], 1).astype(F32); vr = np.interp((np.arange(size) + .5) / size, s.v_of, np.arange(s.rows)); cu = (np.arange(size) + .5) / size * n; i0 = np.floor(cu).astype(int).clip(0, n - 1); fu = (cu - i0).astype(F32); q1 = np.concatenate([np.gradient(G[:, :-1], axis=0), np.gradient(G[:, :-1], axis=0)[:, :1]], 1); q2 = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) / 2; up = np.cross(np.gradient(P, axis=0), q2); up /= np.maximum(np.linalg.norm(up, axis=2, keepdims=True), 1e-9); up *= np.sign((up[s.rows // 2] * (P[s.rows // 2] - P[s.rows // 2].mean(0))).sum()); up = np.concatenate([up, up[:, :1]], 1).astype(F32); stepv = float(np.linalg.norm(np.diff(P, axis=0), axis=2).mean() * (s.rows - 1) * 1000 / (.69 * size)); stepu = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(1) * n * 1000 / size
        col, sole, lace, lining = (lin(c) for c in s.colours); th = self_throat = s.mid; y_of = lambda d: float(np.interp(d, np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.mid[::-1], axis=0), axis=1))], s.mid[::-1, 1])); throat = y_of(.012 + (.0125 if kind != "boot" else .0165) * max(h["lace"] - 1, 0) + .006) if h["lace"] else s.y1; ctr = lambda y: np.interp(y, s.mid[::-1, 1], s.mid[::-1, 0]).astype(F32); topz = lambda y: np.interp(y, s.mid[::-1, 1], s.mid[::-1, 2]).astype(F32)
        def rows(r0, r1):
            pad = 2; r = np.clip(np.arange(r0 - pad, r1 + pad), 0, size - 1); v = ((r + .5) / size).astype(F32); H = len(r); V = np.broadcast_to(v[:, None], (H, size)); U_ = np.broadcast_to(((np.arange(size) + .5) / size).astype(F32)[None], (H, size)); on = V >= .298; j = np.clip(np.floor(vr[r]).astype(int), 0, s.rows - 2); fv = (vr[r] - j).astype(F32)[:, None, None]; get = lambda A: (A[j][:, i0] * (1 - fu)[None, :, None] + A[j][:, i0 + 1] * fu[None, :, None]) * (1 - fv) + (A[j + 1][:, i0] * (1 - fu)[None, :, None] + A[j + 1][:, i0 + 1] * fu[None, :, None]) * fv; X = get(G); M = get(up); flat = ~on; X = np.where(flat[..., None], np.stack([V * F32(.4), U_ * F32(.3), V * 0], -1), X); mm = (X[..., 0] * F32(1000), X[..., 1] * F32(1000), X[..., 2] * F32(1000)); x, y, z = X[..., 0], X[..., 1], X[..., 2]
            big, mid, small = noise3(mm, 38., s.seed, 3), noise3(mm, 7., s.seed + 1, 2), noise3(mm, 1.1, s.seed + 2, 2); hgt = np.zeros((H, size), F32); C = np.broadcast_to(col, (H, size, 3)).copy(); rough = np.full((H, size), F32(.62 - .34 * s.shine)); off = x - ctr(y); ztop = topz(y); hf = np.clip((z - s.top(y).astype(F32)) / np.maximum(ztop - s.top(y).astype(F32), .01), 0, 1).astype(F32); fw = s.v(y).astype(F32); sm = lambda a, p, q: ss(a, p, q).astype(F32); dirt = np.zeros((H, size), F32)
            if on.any():
                ballv = float(s.v(s.ball)); top_ = sm(M[..., 2], .25, .75)
                if kind == "sneaker": wv = np.sin(mm[0] * F32(2 * math.pi / 1.1) + 0) * np.sin((mm[1] + mm[2]) * F32(2 * math.pi / 1.1)); hgt += F32(.05) * wv * on; C *= (1 + F32(.10) * wv + F32(.08) * small)[..., None]; rough[:] = .92
                elif kind == "rubber": hgt += F32(.03) * mid; rough = F32(.36) + F32(.10) * mid
                else:
                    f1, f2 = cells3(mm, 1.15 if kind == "boot" else .75, s.seed + 5)[:2] if False else (np.abs(noise3(mm, .9, s.seed + 5, 2)), np.abs(noise3(mm, 1.9, s.seed + 6, 2))); hgt += (F32(.055 if kind == "boot" else .022) * (ss(f1, 0, .10) + F32(.6) * ss(f2, 0, .12))).astype(F32); C *= (1 + F32(.10) * mid + F32(.10) * big + F32(.05) * small)[..., None]
                # folds where the foot bends
                for k, (at_, deep, wid) in enumerate(((.015, .55, 1.5), (-.030, .75, 1.7), (-.070, .50, 1.5), (-.012, .32, .9), (-.050, .30, .9))): c = ballv + at_ + .035 * (off / F32(.045)) ** 2 + F32(.012) * noise3(mm, 24., s.seed + 11 + k, 2); d = (fw - c) * F32(s.long * 1000); g = np.exp(-(d / F32(wid)) ** 2) * top_ * sm(np.abs(off), .046, .020); hgt -= F32(deep) * g; hgt += F32(deep * .55) * np.exp(-((d - F32(wid * 2.1)) / F32(wid * 1.5)) ** 2) * top_ * sm(np.abs(off), .046, .020); dirt += F32(.35) * g; rough += F32(.10) * g
                seam = lambda d, H_: None
                def edge(d, high, stitches=(1.8, 4.0)):
                    """d = millimetres inside the upper layer: a step at its edge, and rows of stitches."""
                    nonlocal hgt, C, dirt
                    hgt += F32(high) * sm(d, -.15, .55); hgt -= F32(.25) * np.exp(-((d + F32(.35)) / F32(.4)) ** 2); along = (y * F32(1000) * F32(.72) + z * F32(1000) * F32(.69) + x * F32(500)) / F32(2.6)
                    for q in stitches: row = np.exp(-((d - F32(q)) / F32(.34)) ** 2); dash = sm(np.abs(along % 1 - F32(.5)), .46, .36); hgt += F32(.16) * row * dash - F32(.16) * np.exp(-((d - F32(q)) / F32(.75)) ** 2); C *= (1 - F32(.25) * row * (1 - dash))[..., None]
                    dirt += F32(.4) * np.exp(-((d + F32(.5)) / F32(.6)) ** 2)
                if h["lace"]:
                    yq = F32(s.y0) + F32(s.long) * (F32(.50) + F32(max(float(s.v(throat)) - .50, .02)) * hf ** F32(.8)); d1 = (yq - y) * F32(1000) * F32(.80); d2 = (np.abs(off) - F32(.0075)) * F32(1000); inner = np.where((hf > .55) & (y > F32(s.mid[-1, 1]) - F32(.01)), np.minimum(d1, d2), d1); edge(np.where(on, inner, -9), .9); tongue = (d1 > 0) & (d2 < 0) & (hf > .55); C[tongue] *= F32(.72)
                if kind == "sneaker": cap = (y - F32(s.y1 - .034) + F32(.010) * (off / F32(.03)) ** 2) * F32(1000); edge(np.where(on, cap, -9), .8, (1.6,)); C = mix(C, lin("#d9d4c8"), sm(cap, -.1, .2)); rough = np.where(cap > 0, F32(.55), rough)
                if kind in ("derby", "boot"): back = (F32(s.y0 + .012) + F32(.004) * sm(z, .02, .06) - y) * F32(1000); edge(np.where(on & (hf > .02), F32(9) - np.abs(off - 0) * 1000 * 0 + np.minimum(back, 0) * 1 - F32(9) + F32(0), -9), .5, (1.6,))
                collar = (V - F32(s.v_of[-1])) * F32(-1 / (.69 * size) * size) * F32(stepv * size * .69) ; d = (F32(.99) - V) * F32(stepv * size); hgt += F32(.35) * sm(d, 5.5, 4.2) * on; hgt -= F32(.2) * np.exp(-((d - F32(5.6)) / F32(.5)) ** 2) * on
                low = sm(hf, .22, .0); dirt += F32(.9) * low * np.clip(F32(.55) + big + F32(.6) * mid, 0, 1) + F32(.25) * np.clip(big + mid * F32(.5), 0, 1) * top_; scuff = sm(noise3((mm[0], mm[1] * F32(.35), mm[2]), 3.2, s.seed + 21, 3), .22, .5) * sm(fw, .80, .97); C = mix(C, np.clip(col * 1.9 + F32(.05), 0, 1), (F32(.35) * scuff)); rough += F32(.25) * scuff
            if flat.any():
                edge_, tread, lin_ = V < .124, (V >= .124) & (U_ < .5), (V >= .124) & (U_ >= .5); C = np.where((flat & (edge_ | tread))[..., None], sole, C); C = np.where((flat & lin_)[..., None], lining, C); rough = np.where(flat, F32(.72), rough); grooves = np.exp(-((V - F32(.080)) / F32(.0022)) ** 2) + (.6 if kind != "derby" else 0) * np.exp(-((V - F32(.030)) / F32(.002)) ** 2); dash = sm(np.abs((U_ * F32(s.long * 2.4 / .0042)) % 1 - F32(.5)), .42, .30); welt = np.exp(-((V - F32(.104)) / F32(.0022)) ** 2) * dash if kind in ("derby", "boot") else V * 0; hgt = np.where(flat & edge_, -F32(.35) * grooves + F32(.22) * welt + F32(.06) * small, hgt); C = np.where((flat & edge_)[..., None], C * (1 + F32(.5) * welt)[..., None], C); a = (U_ * F32(46)) % 1; rib = sm(np.abs(a - F32(.5)), .30, .22); hgt = np.where(flat & tread, F32(.8) * rib, hgt); hgt = np.where(flat & lin_, F32(.05) * small, hgt); dirt = np.where(flat & edge_, F32(.55) * np.clip(F32(.5) + big + mid, 0, 1) + F32(.4) * sm(V, .05, .01), np.where(flat & tread, F32(.6) * (1 - rib), dirt))
            C = mix(C, lin("#8a7558"), (np.clip(dirt, 0, 1) * F32(s.dust * .8)).astype(F32)); rough = np.clip(rough + F32(.35) * np.clip(dirt, 0, 1) * F32(s.dust), .12, 1); sv = F32(stepv); su = np.interp(vr[r], np.arange(s.rows), stepu).astype(F32)[:, None] if on.any() else F32(stepv); su = np.where(on, su, F32(stepv)); gx = np.gradient(hgt, axis=1) / su; gy = np.gradient(hgt, axis=0) / sv; k = 1 / np.sqrt(1 + gx * gx + gy * gy); N = np.stack([-gx * k, -gy * k, k], -1).astype(F32); cut = slice(pad, H - pad); return srgb(np.clip(C, 0, 1)).astype(F32)[cut], N[cut], np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1).astype(F32)[cut]
        c, nn, o = by_rows(size, rows); more = {"Coat Weight": .35 * s.shine, "Coat Roughness": .22} if kind in ("derby", "boot", "flat") else {}; return c, nn, o, more
def _hoop(ring, n, r):
    """A small ring of metal."""
    m, k = len(ring), 8; c = ring.mean(0); a = np.arange(k) / k * 2 * math.pi; e = unit(ring - c); V = (ring[:, None] + e[:, None] * (np.cos(a)[None, :, None] * r) + n * (np.sin(a)[None, :, None] * r)).reshape(-1, 3); i = np.arange(m); T = []
    for p in range(k): q = (p + 1) % k; j = (i + 1) % m; T += [np.stack([i * k + p, j * k + p, j * k + q], 1), np.stack([i * k + p, j * k + q, i * k + q], 1)]
    return V, outwards(V, np.concatenate(T), np.repeat(ring, k, 0))
def metal(name, colour, rough=.32):
    from person import linear, plain
    from ground import hexa
    m = plain(name, linear(hexa(colour)), rough); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.; return m
