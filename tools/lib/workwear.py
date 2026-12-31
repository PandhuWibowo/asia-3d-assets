"""What people wear over their clothes at work: an apron with its pocket, neck loop, and bow, and the denim of their trousers. The apron is laid around the clothes like a cloth that is drawn tight, below the hips it hangs."""
import math
import numpy as np
from mathutils import Vector
from body import Room, unit
from cloths import dye
from complexion import noise3
from ground import F32, ss
from kit import Cloth, Outside, flow, heaped, rest
from nusantara import fine, spread_out, thin
from shoes import tube
from trims import bell
from wardrobe import hull
def denim(warp="#27406b", weft="#8f9db0", worn=.42, seed=4):
    """Blue threads along, white ones across, paler where the leg rubs."""
    def f(x, y, k):
        P = (x, y, 0 * x + k * 90); w = np.clip(F32(worn) * (F32(.45) + F32(.8) * noise3(P, 120., seed, 2) + F32(.35) * noise3((x * F32(.5), y * F32(3.), 0 * x), 30., seed + 1, 2)), 0, .8)[..., None]; streak = noise3((x / F32(1.1), y / F32(90.), 0 * x), 1., seed + 2, 1)[..., None]; A = np.broadcast_to(dye(warp), (*x.shape, 3)); return (A + (dye(weft) - A) * w * F32(.45)) * (1 + F32(.22) * streak), np.broadcast_to(dye(weft), (*x.shape, 3)) * F32(.8) + A * F32(.2), None
    return f
def _fold(M, P, R, half, bone):
    """A flat band along P: M = which way its flat side looks. Gives a narrow grid."""
    t = unit(np.gradient(P, axis=0)); M = unit(M - t * (M * t).sum(1, keepdims=True))
    for _ in range(10): M[1:-1] = .5 * M[1:-1] + .25 * (M[:-2] + M[2:]); M = unit(M - t * (M * t).sum(1, keepdims=True))
    w = np.cross(t, M); y = np.linspace(-1, 1, 5); return P[:, None] + w[:, None] * (y[None, :, None] * half) + M[:, None] * (.0008 * (1 - y ** 2))[None, :, None], np.repeat(M[:, None], 5, 1), y
def apron(p, worn, parts=(), top=.150, hem=.560, bib=.118, wide=.300, waist=None, band=.013, name="apron"):
    """An apron over the clothes. top = how far below the root of the neck the bib begins, hem = height above the floor, bib and wide = half its width at the top and at the waist, measured along the body. Gives (parts, width, length) for the picture."""
    s = heaped(Cloth(*worn), p, parts); at, V = p.at, s.V; arm = s.W[:, [i for n, i in at.items() if n.startswith(("upperarm", "lowerarm", "hand"))]].sum(1); own = V[arm < .30]; neck = p.b.j[at["neck_01"]]; hip = float(p.b.j[at["pelvis"]][2]); zt = float(neck[2]) - top; zw = waist or hip + .125; n, m = fine(150, 60), fine(97, 41); zs = np.linspace(zt, hem, n); c = np.linspace(-1, 1, m); G = np.empty((n, m, 3)); G[..., 2] = zs[:, None]; low = own[(own[:, 2] < hip + .10) & (own[:, 2] > hip - .02)]
    for i, z in enumerate(zs):
        q = own[np.abs(own[:, 2] - z) < .012]; q = np.vstack([q, low]) if z < hip else q; H = hull(q[:, :2]); H = H if ((np.roll(H, -1, 0) - H)[:, 0] * -H[:, 1] + H[:, 0] * (np.roll(H, -1, 0) - H)[:, 1]).sum() else H; a = np.linspace(-math.pi, math.pi, 721); C = (H.min(0) + H.max(0)) / 2; d = np.stack([np.sin(a), -np.cos(a)], 1); E = np.roll(H, -1, 0) - H; cr = lambda u, v: u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]; den = cr(d[:, None], E[None]); den = np.where(np.abs(den) < 1e-9, 1e-9, den); r = cr((H - C)[None], E[None]) / den; k = cr((H - C)[None], d[:, None]) / den; r = np.where((k >= -1e-6) & (k <= 1 + 1e-6) & (r > 0), r, 0).max(1); L = C + d * r[:, None]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; far -= np.interp(0, a, far); half = bib + (wide - bib) * float(ss(np.array((zt - z) / (zt - zw - .02)), .30, 1.)) + .014 * max(0, (zw - z) / (zw - hem)); G[i, :, 0], G[i, :, 1] = (np.interp(c * half, far, L[:, j]) for j in (0, 1))
    for _ in range(14): G[1:-1, :, :2] = .5 * G[1:-1, :, :2] + .25 * (G[:-2, :, :2] + G[2:, :, :2])
    N = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); N = N if (N[:, m // 2, 1]).mean() < 0 else -N; t = np.clip((zw - zs) / (zw - hem), 0, 1)[:, None]; wave = np.sin(c * 7.3 + .6) + .55 * np.sin(c * 13.7 + 2.1 + .8 * t); up = ((zw - zs) / (zt - zw))[:, None]; tight = bell(up / .11); G = G + N * (.0046 + .0060 * t ** 1.3 * (1 + wave * .75) + .0012 * (1 + np.sin(c * 19 + zs[:, None] * 30)) * tight)[..., None]; R = Room(V, np.column_stack([s.T, s.T[:, 2]]), .006, .03, box=((V[:, 0].min() - .02, V[:, 1].min() - .08, hem - .04), (V[:, 0].max() + .02, V[:, 1].max() + .08, float(neck[2]) + .10)))
    for _ in range(3): e, g = R(G.reshape(-1, 3)); G += (g * np.maximum(.0034 - e, 0)[:, None]).reshape(G.shape); G[1:-1, 1:-1] = .4 * G[1:-1, 1:-1] + .15 * (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:])
    long = float(np.linalg.norm(np.diff(G[:, m // 2], axis=0), axis=1).sum()); across = 2 * wide; out = [thin(p, s, G[::-1], N[::-1], c, name, .0011)]
    y = (zs - hem) / (zt - hem); i0, i1 = (int(np.argmin(np.abs(y - q))) for q in (.40, .20)); j0, j1 = (int(np.argmin(np.abs(c - q))) for q in (-.50, .50)); g, gn = G[i0: i1 + 1, j0: j1 + 1], N[i0: i1 + 1, j0: j1 + 1]; puff = np.sin(np.linspace(0, math.pi, g.shape[1]))[None] * ss(np.linspace(1, 0, g.shape[0]), 0, 1.)[:, None]; out.append(thin(p, s, (g + gn * (.0017 + .0035 * puff)[..., None])[::-1], gn[::-1], np.linspace(-1, 1, g.shape[1]), name, .0011, ((c[j0] + 1) / 2, (c[j1] + 1) / 2, y[i1], y[i0])))
    # the loop around the neck, the ties around the waist, and their bow
    outside = Outside(s, worn, neck)
    def strip(P, push=.0030, rounds=160, collar=False):
        for k in range(rounds):
            P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:]); e, g = R(P); P[1:-1] += (g * np.maximum(push - e, 0)[:, None])[1:-1]
            if collar and (k % 8 == 7 or k > rounds - 4): P[1:-1] = outside(P.copy(), push)[1:-1]
        return P
    way = lambda q, n: (lambda q, d: np.stack([np.interp(np.linspace(0, d[-1], n), d, q[:, k]) for k in range(3)], 1))(np.asarray(q, float), np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); a, b = G[2, 3], G[2, -4]; a, b = (a, b) if a[0] > b[0] else (b, a); top_ = lambda x, y: np.array(s.tree.ray_cast(Vector((x, y, 2.5)), Vector((0, 0, -1)))[0] or (x, y, neck[2])); back = np.array(s.tree.ray_cast(Vector((0, neck[1] + .4, neck[2] - .004)), Vector((0, -1, 0)))[0] or (0, neck[1] + .08, neck[2])); P = [a - (0, 0, .012), a + (-.010, -.002, .05), top_(.074, neck[1] - .03) + (0, 0, .004), top_(.066, neck[1] + .03) + (0, 0, .004), back + (.034, .004, .012), back + (0, .006, .006)]; P = P + [q * (-1, 1, 1) for q in P[-2:1:-1]] + [b + (.010, -.002, .05), b - (0, 0, .012)]; P = strip(way(P, fine(150, 50)), collar=True); H, M, y5 = _fold(R(P)[1] + np.array((0, 0, .05)), P, R, band / 2, None); out.append(thin(p, s, H, M, y5, "apron_band"))
    iw = int(np.argmin(np.abs(zs - zw))); ends = []
    for q in (G[iw, 1], G[iw, -2]):
        sg = np.sign(q[0]); hb = own[np.abs(own[:, 2] - zw) < .012]; H = hull(hb[:, :2]); H = H[np.argsort(np.arctan2(sg * H[:, 0], H[:, 1] - H[:, 1].mean()))]; H = H[(sg * H[:, 0] > -.004) & (H[:, 1] > q[1] + .012)]; H = H[np.argsort(-sg * H[:, 0] + 0 * H[:, 1])] if len(H) else H; P = np.vstack([q[None], np.column_stack([H, np.full(len(H), zw + .002)]), [(0, H[:, 1].max() + .002, zw + .004)]]); P = P[np.argsort(np.arctan2(P[:, 1] - hb[:, 1].mean(), sg * P[:, 0] + 1e-6))]; P = strip(way(P, fine(90, 32)), rounds=60); H, M, y5 = _fold(R(P)[1], P, R, band / 2, None); out.append(thin(p, s, H, M, y5, "apron_band")); ends.append(P[-1])
    o = (ends[0] + ends[1]) / 2; o = o + R(o[None])[1][0] * .004; nn = unit((R(o[None])[1] * (1, 1, .2)))[0]; side = unit(np.cross(nn, (0, 0, 1.))[None])[0]; u = np.linspace(0, 1, fine(48, 18))
    for sg in (1, -1):
        loop = o + side * (sg * (.052 * np.sin(np.pi * u) ** .8 * (1 - .10 * u)))[:, None] + np.array((0, 0, 1.)) * (.017 * np.sin(2 * np.pi * u) - .016 * np.sin(np.pi * u))[:, None] + nn * (.0035 + .010 * np.sin(np.pi * u) ** 2)[:, None]; tail = o + side * (sg * (.010 * u + .030 * u ** 1.6))[:, None] - np.array((0, 0, 1.)) * (.150 * u + .012 * np.sin(3 * u))[:, None] * (1 if sg > 0 else .86) + nn * (.004 + .004 * np.sin(5 * u))[:, None]
        for P, far in ((loop, .0025), (tail, .0030)): e, g = R(P); P = flow(P + g * np.maximum(far - e, 0)[:, None], 2); H, M, y5 = _fold(np.repeat(nn[None], len(P), 0) + (side * .0)[None], P, R, band / 2, None); out.append(thin(p, s, H, M, y5, "apron_band"))
    k = np.linspace(-1, 1, fine(12, 6)); v, f = tube(o + nn * .0050 + np.array((0, 0, 1.)) * (k * .0075)[:, None], .0075 * np.sqrt(np.clip(1.12 - k ** 2, 0, 1)), fine(16, 8), .62, nn); out.append(rest(p, "apron_band", v, f, np.full((len(f), 3, 2), .5), np.repeat(s.near(o[None])[2], len(v), 0))); return out, across, long
def apron_cloth(colour, trim, wide, long, seed=8):
    """Strong cotton with a sewn edge, and the seams of the pocket."""
    def f(x, y, k):
        X, Y = x - F32(wide * 500), y; C = np.broadcast_to(dye(colour), (*x.shape, 3)).copy(); P = (x, y, 0 * x); d = np.minimum(np.minimum(x, F32(wide * 1000) - x), np.minimum(y, F32(long * 1000) - y)); C *= (1 + F32(.10) * noise3(P, 60., seed, 2) + F32(.16) * ss(noise3(P, 26., seed + 1, 3), .15, .5).astype(F32) * F32(-1))[..., None]
        def line(e, w=.35): a = np.clip(F32(1.) - np.abs(e) / F32(w), 0, 1); C[:] = C * (1 - a[..., None] * F32(.55)) + dye(trim) * (a * F32(.55))[..., None]
        line(d - 11); w, lo, hi = F32(wide * 1000 * .50 / 2), F32(long * 200), F32(long * 400); box = np.maximum(np.abs(X) - w, np.maximum(lo - Y, Y - hi)); line(box + 4); line(box + 7); line(np.where(np.abs(X) < w, hi - Y - 16, F32(9))); return C, C, None
    return spread_out(f, wide, long, .62, .86, seed)
