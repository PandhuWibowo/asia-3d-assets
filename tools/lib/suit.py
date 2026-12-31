"""What goes with a suit or a jacket of an airline: a necktie, golden bands around the sleeves, and wings of brass. The wings are invented; they belong to no airline."""
import math
import numpy as np
from body import unit
from cloths import dye
from complexion import noise3
from ground import F32, mix, ss
from kit import Cloth, fine, flow, rest, slab, turned_
from nusantara import spread_out, thin
from trims import bell, grid
def necktie(p, worn, long=.36, wide=(.021, .034), knot=(.033, .036), name="tie"):
    """A necktie on the shirt `worn`: the knot between the points of the collar, and the blade down to `long` metres below it, where a jacket hides the rest. wide = half its width below the knot and at the lower end. Gives (parts, width, length) for the picture."""
    s = Cloth(worn); g = worn["g"]; front = [q for q in g.pieces if q.name == "front"][0]; L = max(float(e[:, 1].max()) for e in front.edges); E = dict(zip(front.names, front.edges)); y0 = float(E["neck_a"][-1, 1]) if "neck_a" in E else L - .078; n, m = fine(120, 44), fine(25, 11); ys = np.linspace(y0 - .004, y0 - long, n); q = [s.place("front", 0., y) for y in ys]; C = flow(np.array([a[0] for a in q]), 14); N = unit(flow(np.array([a[1] for a in q]), 30)); t = unit(np.gradient(C, axis=0)); N = unit(N - t * (N * t).sum(1, keepdims=True)); side = np.cross(t, N); side *= np.sign(side[:, :1]); c = np.linspace(-1, 1, m); k = np.linspace(0, 1, n)
    w = wide[0] + (wide[1] - wide[0]) * k ** .8; w = w * (1 - .22 * bell(k / .05)); X = C[:, None] + side[:, None] * (c * w[:, None])[..., None]; Y, M, _ = s.near(X.reshape(-1, 3)); high = float(np.median(((Y - X.reshape(-1, 3)) * np.repeat(N, m, 0)).sum(1))); lift = ((Y.reshape(n, m, 3) - C[:, None]) * N[:, None]).sum(-1); lift = np.maximum(lift, high)
    for _ in range(12): lift[1:-1] = .5 * lift[1:-1] + .25 * (lift[:-2] + lift[2:]); lift[:, 1:-1] = .5 * lift[:, 1:-1] + .25 * (lift[:, :-2] + lift[:, 2:])
    fold = np.exp(-(k / .16) ** 2)[:, None]; H = X + N[:, None] * (lift + .0042 + .0030 * (1 - c[None] ** 2) + fold * (.0050 - .0062 * bell(c[None] / .30)))[..., None]; NN = np.repeat(N[:, None], m, 1); out = [thin(p, s, H, NN, c, name, .0024, (0., 1., 0., .84))]
    # the knot: wider above, a little askew, with the fold of the cloth over it
    a, b = knot; u = np.arange(fine(48, 20)) / fine(48, 20) * 2 * math.pi; e = lambda v, r: np.sign(v) * np.abs(v) ** r; rows = np.linspace(0, 1, fine(22, 9)); R = []; up = -t[0]; o = C[0] + N[0] * (float(lift[0].mean()) + .0055)
    for r in rows: half = a / 2 * (.60 + .40 * r ** .8) * (1 + .10 * math.sin(math.pi * r)); deep = .0088 * (.70 + .30 * math.sin(math.pi * min(r * 1.1, 1))); mid = o + up * (r * b - .010) + side[0] * .0012 * (r - .5) + N[0] * .0012 * math.sin(math.pi * r); R.append(mid + side[0] * (half * e(np.cos(u), .62))[:, None] + N[0] * (deep * e(np.sin(u), .72))[:, None] + up * (-.0030 * np.sin(u) * (r - .5) * 2)[:, None])
    for q, z in ((.80, -.0006), (.40, .0014), (.04, .0018)): R.append(R[len(rows) - 1].mean(0) + (R[len(rows) - 1] - R[len(rows) - 1].mean(0)) * q + up * z)
    low = [R[0].mean(0) + (R[0] - R[0].mean(0)) * q + up * z for q, z in ((.04, .0010), (.5, .0002), (.85, -.0010))]; R = low + R; V = np.concatenate(R); T = grid(len(R), len(u)); G = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T if (G * (V[T].mean(1) - V.mean(0))).sum() > 0 else T[:, ::-1]; z = (V - o) @ up; x = (V - o) @ side[0]; U = np.column_stack([.5 + (x * .80 + z * .60) / .070, .92 + (z * .80 - x * .60) / .45]).clip(.002, .998); out.append(rest(p, name, V, T, U[T], np.repeat(s.near(o[None])[2], len(V), 0))); return out, .070, .44
def silk(colour, stripe=None, wide=.07, long=.44, every=16.):
    """The cloth of a necktie: silk in a fine oblique weave; stripe = the colour of slanting stripes."""
    def f(x, y, k):
        C = np.broadcast_to(dye(colour), (*x.shape, 3)).copy(); rib = np.sin((x + y) * F32(2 * math.pi / 1.1)); C *= (1 + F32(.16) * rib + F32(.05) * noise3((x, y, 0 * x), 22., 9, 2))[..., None]
        if stripe: d = np.abs(((x - y) / F32(every)) % 1 - F32(.5)) * F32(every); C = mix(C, dye(stripe), ss(d, 1.6, 1.3).astype(F32))
        return C, C, None
    return spread_out(f, wide, long, .55, .52, 12)
def banded(colour, gold="#cda349", bands=4, first=62., high=10., gap=5.):
    """The cloth of a jacket with golden bands around the sleeves; first = height of the lowest one above the hem, in millimetres. Pieces of a coat: 0 and 1 the fronts, 2 the back, 3 and 4 the sleeves."""
    def f(x, y, k):
        C = np.broadcast_to(dye(colour), (*x.shape, 3)).copy(); arm = k >= 3; z = y - F32(first); i = np.clip(np.floor(z / F32(high + gap)), 0, bands - 1); d = z - i * F32(high + gap); on = (np.clip(np.minimum(d, high - d) / F32(.3) + F32(.5), 0, 1) * arm).astype(F32); rib = np.sin((x * F32(.8) + y * F32(.6)) * F32(2 * math.pi / 1.3)); C = mix(C, dye(gold), on); C *= (1 + F32(.18) * rib * on)[..., None]; return C, C, on * (F32(.55) + F32(.08) * rib), on
    return f
def wings(o, n, up, span=.074):
    """A pair of wings of brass with a round shield in the middle: [(points, triangles)]. o = the middle, n = the way out."""
    side = np.cross(up, n); out = []; h = span / 2
    for sg in (1, -1):
        for i in range(7):
            a = math.radians(-14 + 9.5 * i); long = h * (.90 - .105 * i); wide = h * .155 * (1 - .05 * i); root = np.array((sg * h * .14, h * (-.10 + .055 * i))); d = np.array((sg * math.cos(a), math.sin(a) * .80)); e = np.array((-d[1], d[0])); v = np.arange(fine(28, 12)) / fine(28, 12) * 2 * math.pi; r = (np.cos(v) + 1) / 2; O = root + d * (r * long)[:, None] + e * (np.sin(v) * wide / 2 * (.55 + .75 * r) * (1 - .55 * np.maximum(r - .8, 0) * 5 * .5))[:, None]; V, T = slab(O, .0011, .0004); lift = .0004 + .00022 * (6 - i); out.append((o + side * V[:, :1] + up * V[:, 1:2] + n * (V[:, 2:] + lift), T))
    z = h * .27
    for q, prof in ((0., [(0, 0), (1.0, 0), (1.04, .10), (.98, .20), (.84, .22), (.78, .14), (.52, .15), (.44, .26), (.22, .34), (0, .36)]),): V, T = turned_([(a * z, b * z) for a, b in prof], o + n * .0004, n, fine(48, 20)); out.append((V, T))
    return out
def pinned_wings(p, cloth, piece, x, y, span=.074, name="wings"):
    """The wings on the cloth: x, y = the place on the piece as it was cut."""
    c, n, up = cloth.place(piece, x, y); side = np.cross(up, n); X, _, _ = cloth.near(np.array([c + side * a for a in np.linspace(-span / 2, span / 2, 9)])); o = c + n * max(0., float(((X - c) @ n).max())); w = cloth.near(c[None])[2]; return [rest(p, name, V, T, np.full((len(T), 3, 2), .5), np.repeat(w, len(V), 0)) for V, T in wings(o, n, up, span)]
