"""Hats of the characters: a peaked cap, a beret, and the caps and head cloths of the regions. Made around the head of the person who wears them.
Places are seen from between the eyes, in metres. Every hat gives parts() like trims.Songkok: (material, points, triangles, corners in the picture, bone), and pictures() for its materials.
Emblems are invented; none belongs to a police, an army, or an airline."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import unit
from complexion import by_rows, noise3, srgb
from ground import F32, hexa, mix, ss
from solid import LEVEL
from trims import bell, corners, grid, lin, normals_from
def bolt(colour, w, h, twill=True, thread=.55, seed=5, fuzz=0., rows=(), rough=.88, paint=None, soft=.0):
    """A piece of cloth w x h millimetres as a picture. fuzz = how much wool stands up, rows = lines of stitches as (which, where): ("y", mm) along the width, ("x", mm) along the height; paint(x, y) may give the colour of every place (linear), soft = height of slow waves in millimetres."""
    def f(size):
        n = max(1024, size // 2); W, H = (n, max(64, int(round(n * h / w / 64)) * 64)) if w >= h else (max(64, int(round(n * w / h / 64)) * 64), n); step = w / W
        def part(r0, r1):
            y = ((np.arange(r0 - 2, r1 + 2, dtype=F32) + F32(.5)) * F32(h / H))[:, None]; x = ((np.arange(W, dtype=F32) + F32(.5)) * F32(step))[None]; x, y = np.broadcast_to(x, (len(y), W)), np.broadcast_to(y, (len(y), W)); P = (x, y, F32(0) * x); t = F32(2 * math.pi / thread); a, b = np.sin(x * t), np.sin(y * t); rib = np.sin((x + y) * t * F32(.48)) if twill else a * b; big, small = noise3(P, 9., seed, 3), noise3(P, .8, seed + 1, 2)
            k = F32(1 - .75 * fuzz); ht = k * (F32(.045) * rib + F32(.018) * a * b) + F32(fuzz * .11) * small + F32(soft) * noise3(P, 24., seed + 3, 2); C = np.broadcast_to(lin(colour), (*x.shape, 3)) if paint is None else paint(x, y); C = C * (1 + F32(.10) * k * rib + F32(.10) * big + F32(.10 + .16 * fuzz) * small)[..., None]
            for q, at in rows:
                d, s = (np.abs(y - F32(at)), x) if q == "y" else (np.abs(x - F32(at)), y); on = bell(d / F32(.34)).astype(F32); dash = ss(np.abs((s / F32(2.7)) % 1 - F32(.5)), .46, .34).astype(F32); ht = ht + F32(.11) * on * dash - F32(.12) * bell(d / F32(.9)).astype(F32); C = C * (1 - F32(.25) * on * (1 - dash))[..., None]
            gx, gy = np.gradient(ht, axis=1) / F32(step), np.gradient(ht, axis=0) / F32(step); q = 1 / np.sqrt(1 + gx * gx + gy * gy); cut = slice(2, -2); return srgb(np.clip(C, 0, 1)).astype(F32)[cut], np.dstack([-gx * q, -gy * q, q]).astype(F32)[cut], np.dstack([np.ones_like(x), np.clip(F32(rough) + F32(.05) * small, 0, 1), F32(0) * x]).astype(F32)[cut]
        out = []
        for r in range(0, H, 256): out.append(part(r, min(H, r + 256)))
        return tuple(np.concatenate([o[i] for o in out]) for i in range(3))
    return f
class Hat:
    """The line around the head on which a hat sits. front, back = its height over the forehead and at the back of the head, room = how far hair and lining keep it from the skin."""
    def __init__(s, V, T, front=.040, back=.020, room=.0040, keep=7):
        s.front, s.back = front, back; tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); s.mid = np.array((0, .068, 0.)); n = s.n = 128 if LEVEL[0] == 0 else 80; s.a = np.arange(n) / n * 2 * math.pi; s.d = np.stack([np.sin(s.a), -np.cos(s.a), np.zeros(n)], 1); r = np.empty(n)
        for i in range(n):
            o = .16
            for _ in range(4): p = s.mid + s.d[i] * o; hit = tree.ray_cast(Vector(s.mid + s.d[i] * .30 + (0, 0, s.rim(p[1]))), Vector(-s.d[i]), .30)[0]; o = float(np.linalg.norm(np.array(hit)[:2] - s.mid[:2])) if hit is not None else o
            r[i] = o
        k = np.fft.rfft(r); k[keep:] = 0; s.r = np.fft.irfft(k, n) + room; s.z = s.rim(s.ring(s.r, 0.)[:, 1]); s.out = []
    def rim(s, y): return s.front + (s.back - s.front) * np.clip((np.asarray(y) + .03) / .19, 0, 1)
    def under(s, P): return P[:, 2] > s.rim(P[:, 1]) + .003
    def ring(s, r, z): return np.column_stack([(s.mid + s.d * np.broadcast_to(r, s.n)[:, None])[:, :2], np.broadcast_to(z, s.n)])
    def round(s, rows, v, k=4):
        """For the hero: k rings instead of one, on a smooth curve through the given ones, so that the outline shows no corners."""
        if LEVEL[0]: return rows, v
        R = np.stack(rows); P = np.concatenate([2 * R[:1] - R[1:2], R, 2 * R[-1:] - R[-2:-1]]); t = np.linspace(0, 1, k, endpoint=False)[:, None, None]; out = [r for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for r in .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3)]; return out + [R[-1]], tuple(np.interp(np.arange(len(out) + 1) / k, np.arange(len(v)), v))
    def loft(s, name, rows, v, flip=False):
        """A shell from rings, the first at the bottom."""
        V = np.concatenate(rows); u = np.r_[np.arange(s.n), s.n] / s.n; s.out.append((name, V, grid(len(rows), s.n, flip=flip), corners(len(rows), s.n, u, v, flip=flip)))
    def sheet(s, name, edge, bulge=0., rows=(1., .94, .84, .70, .52, .32, .14), scale=.30, more=None):
        """A cloth stretched into the closed line `edge`: like a skin of soap, and `bulge` higher in the middle. Seen from above in its picture, `scale` metres wide."""
        c = edge.mean(0); k = np.arange(s.n // 2 + 1); F = np.fft.rfft(edge - c, axis=0); V = np.vstack([np.fft.irfft(F * (q ** k)[:, None], s.n, axis=0) + c + (0, 0, bulge * (1 - q * q)) for q in rows] + [c[None] + (0, 0, bulge)]); V = V if more is None else more(V); T = grid(len(rows), s.n); m = (len(rows) - 1) * s.n; T = np.vstack([T, np.stack([m + np.arange(s.n), m + (np.arange(s.n) + 1) % s.n, np.full(s.n, len(V) - 1)], 1)]); U = (V[:, :2] - s.mid[:2]) / scale * (1, 1) + .5; s.out.append((name, V, T, U[T]))
    def cord(s, name, P, r, turns=None, closed=False):
        """A round cord along the points P."""
        m = turns or (8 if LEVEL[0] == 0 else 5); n = len(P); t = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); a = unit(np.cross(t, (0, 0, 1.))); b = np.cross(a, t); q = np.arange(m) / m * 2 * math.pi; V = (P[:, None] + r * (np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None])).reshape(-1, 3); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.r_[np.arange(m), m] / m
        rows = n + 1 if closed else n; T = grid(rows, m) % (n * m); U = corners(rows, m, u, np.r_[far, far[-1] + np.linalg.norm(P[0] - P[-1])] / .60 if closed else far / .60); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); mid = np.repeat(P, m, 0); flip = (g * (V[T].mean(1) - mid[T[:, 0]])).sum() < 0; s.out.append((name, V, T[:, ::-1] if flip else T, U[:, ::-1] if flip else U))
    def lining(s, name, high=.040, thick=.0016):
        """The band inside, against the forehead."""
        r, z = s.r, s.z; rows = [s.ring(r - thick * .1, z), s.ring(r - thick * .55, z - .0008), s.ring(r - thick, z), s.ring(r - thick * 1.2, z + .010), s.ring(r - thick * 1.4, z + high)]; s.loft(name, rows, (.0, .05, .1, .3, 1.), flip=True)
    def parts(s, origin, bone): return [(a, V + origin, T, U, bone) for a, V, T, U in s.out]
def tangent_plate(s, at, up, w, h, name, bulge=.0035, outline=None):
    """A badge on a hat: at = (place, outwards)."""
    p, n = np.asarray(at[0], float), unit(np.asarray(at[1], float)); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); side = np.cross(up, n); m = 48 if LEVEL[0] == 0 else 20; t = np.arange(m) / m * 2 * math.pi; O = np.stack([np.cos(t) * w / 2, np.sin(t) * h / 2], 1) if outline is None else np.asarray(outline); m = len(O); rows, U = [], []
    for q, lift in ((1.0, -.0012), (1.0, .0008), (.965, .0016), (.80, .0016 + bulge * .45), (.55, .0016 + bulge * .80), (.28, .0016 + bulge)): rows.append(p + side * (O[:, :1] * q) + up * (O[:, 1:] * q) + n * lift); U.append(O * q)
    V = np.vstack(rows + [p[None] + n * (.0017 + bulge)]); U = np.vstack(U + [np.zeros((1, 2))]); U = np.column_stack([.5 + U[:, 0] / w * .98, .5 + U[:, 1] / h * .98]); T = grid(len(rows), m); e = (len(rows) - 1) * m; T = np.vstack([T, np.stack([e + np.arange(m), e + (np.arange(m) + 1) % m, np.full(m, len(V) - 1)], 1)]); g = (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) @ n).sum(); T = T if g > 0 else T[:, ::-1]; s.out.append((name, V, T, U[T]))
class PeakedCap(Hat):
    """A service cap: a stiff band, a crown that is wider than the band and rises to the front, a shiny visor, a cord with two buttons, and a badge."""
    def __init__(s, V, T, crown="#43301f", band="#6a1a1e", cord="#c9a04a", piping=None, badge=None, visor="#0b0b0d", front=.048, back=.028):
        super().__init__(V, T, front, back, room=.0050); s.colours = crown, band, cord, piping or band, visor; s.badge = badge; r, z, a = s.r, s.z, s.a; c = np.cos(a); H = .044
        s.loft("cap_band", [s.ring(r + .0004, z), s.ring(r + .0018, z + .0012), s.ring(r + .0022, z + .010), s.ring(r + .0028, z + H * .5), s.ring(r + .0034, z + H - .002), s.ring(r + .0022, z + H)], (.0, .03, .24, .52, .95, 1.)); s.lining("cap_lining", H)
        edge_r = r + .0250 - .004 * c + .004 * np.abs(np.sin(a)); edge_z = z + H + .031 + .021 * c + .004 * c * c; t = np.array((0., .06, .22, .42, .62, .80, .93, 1.)); f = lambda q: (1 - (1 - q) ** 1.45); rows = [s.ring((r + .0022) * (1 - f(q)) + edge_r * f(q) + .0045 * math.sin(math.pi * q) * (.6 + .4 * c), (z + H) + (edge_z - z - H) * q ** 1.12) for q in t]; s.loft("cap_side", *s.round(rows, tuple(t))); s.edge = edge = s.ring(edge_r, edge_z); P = edge + s.d * .0006 + (0, 0, .0008); s.cord("cap_piping", P, .0017, closed=True)
        s.sheet("cap_top", edge + (0, 0, .0012), bulge=.0035)
        # the visor
        n, m = (41, 11) if LEVEL[0] == 0 else (19, 5); q = np.linspace(-1, 1, n); A = np.radians(64) * q; R = np.interp(A % (2 * math.pi), np.r_[a, 2 * math.pi], np.r_[r, r[0]]); d = np.stack([np.sin(A), -np.cos(A), 0 * A], 1); inner = s.mid + d * (R + .0016)[:, None]; inner[:, 2] = s.rim(inner[:, 1]) + .0030; L = .056 * np.clip(np.cos(q * math.pi / 2), 0, 1) ** .62; way = unit(d * .45 + np.array((0, -.55, 0))); phi = np.radians(29 + 13 * np.abs(q) ** 2); w = np.linspace(0, 1, m); up = []
        for x in w: droop = np.radians(9) * x; e = way * np.cos(phi + droop)[:, None] - np.array((0, 0, 1.)) * np.sin(phi + droop)[:, None]; up.append(inner + e * (L * x)[:, None])
        up = np.stack(up); N = unit(np.cross(np.gradient(up, axis=0) + 1e-9, np.gradient(up, axis=1))); N = N * np.sign(N[..., 2:]); thick = .0021; S_ = up.reshape(-1, 3); D = (up - N * thick).reshape(-1, 3); G = grid(m, n, closed=False); g = np.cross(S_[G[:, 1]] - S_[G[:, 0]], S_[G[:, 2]] - S_[G[:, 0]])[:, 2].sum(); G = G if g > 0 else G[:, ::-1]; U = np.column_stack([np.tile((q + 1) / 2, m), np.repeat(w * .48, n)]); s.out.append(("cap_visor", S_, G, U[G])); s.out.append(("cap_visor", D, G[:, ::-1], (U * (1, 1) + (0, .51))[G[:, ::-1]])); rim = up[-1] - N[-1] * thick / 2; s.cord("cap_visor_edge", rim, thick * .62)
        # the cord above the visor, with a button at both ends
        B = np.radians(np.linspace(-72, 72, 61 if LEVEL[0] == 0 else 25)); R = np.interp(B % (2 * math.pi), np.r_[a, 2 * math.pi], np.r_[r, r[0]]); d = np.stack([np.sin(B), -np.cos(B), 0 * B], 1); base = s.mid + d * (R + .0046)[:, None]; base[:, 2] = s.rim(base[:, 1]) + .0080
        for k in (-1, 1): s.cord("cap_cord", base + d * (.0008 + .0009 * math.cos(0))+ np.array((0, 0, .0021 * k)), .0019)
        for i in (0, -1): tangent_plate(s, (base[i] + d[i] * .0010, d[i]), (0, 0, 1), .0125, .0125, "cap_button", .0026)
        if badge: i = 0; low = s.mid + s.d[0] * (r[0] + .0040) + (0, 0, s.z[0] + H * .72); n_ = unit(np.array((0, -1, -.10))); tangent_plate(s, (low + n_ * .0012, n_), (0, 0, 1), .036, .042, "cap_badge", .0040)
    def pictures(s):
        from kit import drawn
        from shoes import metal
        from person import plain
        crown, band, cord, piping, visor = s.colours; out = dict(cap_band=bolt(band, 600, 44, False, .5, 3, .5, (("y", 2.2), ("y", 41.5))), cap_side=bolt(crown, 640, 60, True, .55, 4, .15), cap_top=bolt(crown, 300, 300, True, .55, 6, .15, soft=.35), cap_piping=lambda n: plain("cap_piping", lin(piping), .7), cap_lining=lambda n: plain("cap_lining", lin("#2a211a"), .7), cap_visor=patent(visor), cap_visor_edge=lambda n: plain("cap_visor_edge", lin(visor) * .8, .28), cap_cord=braid(cord), cap_button=lambda n: metal("cap_button", cord, .28))
        if s.badge: out["cap_badge"] = drawn(s.badge, 180, 210, .30, .92, .55, mm=36.)
        return out
class Beret(Hat):
    """A beret of felted wool with a leather edge: upright over the left eye, where the badge is, and drawn down over the right ear."""
    def __init__(s, V, T, colour="#24402c", edge="#121110", badge=None, front=.050, back=.026, seed=4):
        super().__init__(V, T, front, back, room=.0040); s.colours = colour, edge; s.badge = badge; r, z, a = s.r, s.z, s.a; g = np.random.default_rng(seed); w = (.5 + .5 * np.cos(a + math.radians(98))) ** 1.25; up = (.5 + .5 * np.cos(a - math.radians(24))) ** 2; ph = g.uniform(0, 6.28, 6); wave = sum(np.sin(k * a + ph[j]) / (1 + .25 * j) for j, k in enumerate((5, 7, 9, 12))) * .5
        s.loft("beret_edge", [s.ring(r - .0006, z), s.ring(r + .0012, z + .0010), s.ring(r + .0016, z + .0070), s.ring(r + .0012, z + .0132), s.ring(r + .0002, z + .0142)], (.0, .1, .5, .9, 1.)); s.lining("beret_edge", .020)
        rows = [(r + .0004, z + .0125), (r + .0030 + .003 * w, z + .0165 - .002 * w), (r + .0075 + .021 * w + .0008 * wave * w, z + .0260 - .0165 * w + .004 * up), (r + .0095 + .039 * w + .0022 * wave * w - .002 * up, z + .0400 - .0300 * w + .010 * up), (r + .0085 + .051 * w + .0026 * wave * w - .004 * up, z + .0530 - .0330 * w + .014 * up), (r + .0050 + .053 * w + .0020 * wave * w - .006 * up, z + .0635 - .0290 * w + .016 * up), (r - .0010 + .047 * w + .0014 * wave * w - .009 * up, z + .0705 - .0205 * w + .014 * up), (r - .0100 + .038 * w + .0008 * wave * w - .010 * up, z + .0750 - .0105 * w + .010 * up)]; rings = [s.ring(*q) for q in rows]; s.loft("beret_side", *s.round(rings, tuple(np.linspace(0, 1, len(rings)))))
        crease = lambda V: V + np.column_stack([0 * V[:, 0], 0 * V[:, 0], .0022 * np.sin((V[:, 0] * .8 + V[:, 1]) * 62 + 1.3) * bell((V[:, 0] + .055) / .055) * bell((V[:, 1] - .07) / .07)]) * (np.arange(len(V)) >= s.n)[:, None]
        s.sheet("beret_top", rings[-1], bulge=.0075, more=crease)
        for k in (-1, 1):  # the two ends of the ribbon that runs through the edge
            q = np.linspace(0, 1, 12); b = s.mid + s.d[s.n // 2] * (r[s.n // 2] + .0030) + (0, 0, s.z[s.n // 2] + .006); C = b + np.column_stack([k * (.002 + .012 * q + .003 * np.sin(q * 4)), .0010 + .004 * np.sin(q * 3), -.046 * q]); side = np.array((1., 0, 0)); X = np.stack([C - side * .0040, C + side * .0040], 1).reshape(-1, 3); G = grid(12, 2, closed=False); gg = np.cross(X[G[:, 1]] - X[G[:, 0]], X[G[:, 2]] - X[G[:, 0]])[:, 1].sum(); G = G if gg > 0 else G[:, ::-1]; U = np.column_stack([np.tile((.02, .98), 12), np.repeat(q, 2)]); s.out += [("beret_ribbon", X, G, U[G]), ("beret_ribbon", X - (0, .0004, 0), G[:, ::-1], U[G[:, ::-1]])]
        if badge: A = math.radians(27); d = np.array((math.sin(A), -math.cos(A), 0.)); R = float(np.interp(A, a, r)); at = s.mid + d * (R + .0075) + (0, 0, float(s.rim((s.mid + d * R)[1])) + .041); P = next(x[1] for x in s.out if x[0] == "beret_side"); h = np.array((math.cos(A), math.sin(A), 0.)); Q = P[(np.abs((P - at) @ h) < .020) & (np.abs(P[:, 2] - at[2]) < .024) & ((P - at) @ d > -.03)]; c = Q.mean(0); n_ = np.linalg.svd(Q - c)[2][2]; n_ = n_ * np.sign(n_ @ d); up_ = unit(np.array((0, 0, 1.)) - n_ * n_[2]); q = P - c; far = np.hypot(q @ np.cross(up_, n_) / .0185, (q @ up_) / .0215); w_ = ss(far, 2.2, .9) * (q @ d > -.03) * np.repeat(np.interp(np.linspace(0, 7, len(P) // s.n), np.arange(8), (0, .3, 1, 1, 1, 1, .5, 0)), s.n); P -= n_ * ((q @ n_) * w_)[:, None]; tangent_plate(s, (c + n_ * .0008, n_), (0, 0, 1), .034, .040, "beret_badge", .0035)  # a stiff backing keeps the felt flat behind the badge
    def pictures(s):
        from kit import drawn
        from person import plain
        c, e = s.colours; out = dict(beret_edge=patent(e), beret_side=bolt(c, 640, 90, False, .8, 14, 1., rough=.95, soft=.25), beret_top=bolt(c, 300, 300, False, .8, 15, 1., rough=.95, soft=.35), beret_ribbon=lambda n: plain("beret_ribbon", lin("#0d0d0e"), .6))
        if s.badge: out["beret_badge"] = drawn(s.badge, 180, 210, .30, .92, .55, mm=34.)
        return out
def patent(colour):
    """Shiny leather: smooth above, dull below."""
    def f(size):
        n = max(512, size // 4); y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing="ij"); x, y = x.astype(F32), y.astype(F32); P = (x * F32(150), y * F32(110), 0 * x); top = y < .5; e = noise3(P, 7., 3, 3); g = noise3(P, .7, 4, 2); scratch = ss(np.abs(noise3((x * F32(14), y * F32(120), 0 * x), .9, 8, 1)), .03, 0) * ss(noise3(P, 12., 9, 1), .1, .5); h = np.where(top, F32(.010) * e, F32(.05) * g); C = np.broadcast_to(lin(colour), (n, n, 3)) * (1 + F32(.2) * e + F32(.5) * scratch * top)[..., None]; o = np.dstack([np.ones_like(x), np.where(top, F32(.16) + F32(.05) * e + F32(.20) * scratch, F32(.75)), 0 * x]); return srgb(np.clip(C, 0, 1)).astype(F32), normals_from(h, 150 / n), o.astype(F32), {"Coat Weight": .6, "Coat Roughness": .08}
    return f
def braid(colour, wide=12., metallic=.75):
    """Gold thread twisted into a cord: the picture runs around the cord and 60 cm along it."""
    def f(size):
        w, h = max(64, size // 32), max(1024, size); y, x = np.meshgrid((np.arange(h) + .5) / h * 600, (np.arange(w) + .5) / w, indexing="ij"); x, y = x.astype(F32), y.astype(F32); s = np.sin((x + y / F32(5.2)) * F32(4 * math.pi)); t = np.sin((x * F32(-.4) + y / F32(.62)) * F32(2 * math.pi)); h_ = F32(.16) * s + F32(.03) * t; C = np.broadcast_to(lin(colour), (h, w, 3)) * (F32(.80) + F32(.28) * s + F32(.14) * t)[..., None]; gx, gy = np.gradient(h_, axis=1) / (wide / w), np.gradient(h_, axis=0) / (600 / h); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([F32(.75) + F32(.25) * s, np.full_like(x, .42), np.full_like(x, metallic)]).astype(F32)
    return f
