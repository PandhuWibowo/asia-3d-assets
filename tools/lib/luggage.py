"""Suitcases of the invented brand RANTARA: shells with a relief, the zip or the frame between their halves, a lock with three number wheels, handles, casters, and the lining.
Drawn in millimetres; see millimetres.py for the coordinates, the frames, and the flat outlines. A case stands on its casters and looks to the front; its halves meet at s = 0, and the front half opens around the left edge."""
from functools import partial
from rekala import bamboo
import millimetres, solid
from millimetres import *
solid.ROUND, solid.COUNT, solid.LOOSE, solid.GRID = (1., .42, .22, .14), (1., .11, .032, .008), (4e-6, 5e-5, 2e-4, 6e-4), [.55, 1.1, 1.9, 3.]
MATERIALS.update(
    trim_dark=("#1d1f22", 0, .50, {}), rubber_black=("#141516", 0, .78, {}), wheel_grey=("#3a3d41", 0, .55, {}), aluminium_tube=("#c3c6c8", 1, .30, {}), steel_bright=("#cfcabd", 1, .20, {}), button_dark=("#2b2e32", 0, .42, {}), dial_ivory=("#e9e4d6", 0, .45, {}), print_dark=("#17181a", 0, .5, {}),
    print_white=("#d9dbd8", 0, .45, {}), tape_cloth=("#17191b", 0, .90, {}), zip_teeth=("#0f1011", 0, .42, {}), lining_cloth=("#5d6a68", 0, .95, {}), strap_cloth=("#23272a", 0, .88, {}))
release = partial(millimetres.release, brand="Rantara", category="gear")
EDGE = 5.                                                # how far from the middle the shells end; the zip or the frame lies between them
ease = lambda t: (lambda k: k * k * (3 - 2 * k))(np.clip(t, 0, 1))
# ---------------------------------------------------------------- the shape of a shell
class Box:
    """A box with round edges: a grid on the sharp box that is laid onto the round one. W, H, D = its size, r = the radii of its edges towards s, x, and z, lift = how high it stands, seam = where its halves meet (s), behind = where its handles stand (s)."""
    def __init__(b, W, H, D, r=(38., 60., 60.), lift=62., seam=0., behind=-44.):
        b.size, b.h, b.r, b.lift, b.z = (W, H, D), np.array((D, W, H)) / 2., np.array(r, float), lift, lift + H / 2; p, q = b.r[:2]
        b.a, b.q = b.h[1] - q, math.pi / 4 * (3 * (p + q) - math.sqrt((3 * p + q) * (p + 3 * q))); b.C = b.a + b.q + b.h[0] - p; b.seam = b.a + b.q / 2; b.s0, b.behind = seam, behind   # half of the flat front; how long the bend is; from the middle of the front to s = 0; the middle of the bend
    def reach(b, side): return b.C - side * b.s0         # from the middle of the front, or of the back, to where the halves meet
    def go(b, c):
        """Along the belt: c = millimetres from the middle of the front, around the side to where the halves meet. Gives s and x on the sharp box."""
        k = np.abs(c); t = np.clip((k - b.a) / b.q, 0, 1) * np.pi / 2; side = np.maximum(t, np.pi / 4)
        return b.h[0] - b.r[0] * (1 - np.tan(np.pi / 2 - side)) - np.maximum(k - b.a - b.q, 0), np.sign(c) * np.where(k <= b.a, k, b.a + b.r[1] * np.tan(np.minimum(t, np.pi / 4)))
    def rise(b, step, bends, more=()):
        """Rows from the lower edge to the upper one: the flat part in steps, the bends in equal turns; more = heights that need a row of their own."""
        flat = b.h[2] - b.r[2]; m = max(1, int(round(2 * flat / step))); t = flat + b.r[2] * np.tan(np.linspace(0, np.pi / 4, bends + 1)); own = [k for k in more if abs(k) < flat - 1.5]; z = np.linspace(-flat, flat, m + 1)
        if own: z = np.array([k for k in z if abs(abs(k) - flat) < .1 or min(abs(k - o) for o in own) > 1.6] + own)
        return np.unique(np.round(np.r_[-t, z, t], 4))
    def at(b, s, x, z, out=0.):
        """A place on the round box, in metres: s, x, z on the sharp box, counted from the middle of the case; out = millimetres away from the surface."""
        p = np.stack(np.broadcast_arrays(*(np.asarray(k, float) for k in (s, x, z))), -1); q = np.clip(p, b.r - b.h, b.h - b.r); e = (p - q) / b.r; n = e / np.maximum(np.linalg.norm(e, axis=-1, keepdims=True), 1e-9); return (q + n * b.r + unit(n / b.r) * np.asarray(out, float)[..., None] + (0, 0, b.z)) * .001
    def calm(b, x, z, soft=None):
        """1 on the faces, 0 in the corners, where the relief of three sides would meet."""
        k = [ease((np.abs(v) - (b.h[i] - b.r[i] * 1.35)) / (b.r[i] * .75)) for i, v in ((1, x), (2, z))]; return 1 - k[0] * k[1]
    def field(b, out=0.):
        """The same shape for solid(), this many millimetres larger."""
        def f(s, x, z):
            p = np.stack(np.broadcast_arrays(s, x, z), -1) * 1000. - (0, 0, b.z); q = np.clip(p, b.r - b.h, b.h - b.r); e = (p - q) / b.r; k = np.linalg.norm(e, axis=-1); g = np.linalg.norm(e / b.r, axis=-1); inside = (np.abs(p) - b.h).max(-1); return np.where(k > 1e-6, (k - 1) * k / np.maximum(g, 1e-9), inside) * .001 - out * .001
        return Field(f, (np.r_[-b.h] + (0, 0, b.z) - out) * .001, (np.r_[b.h] + (0, 0, b.z) + out) * .001)
    def loop(b, n=None, less=0.):
        """The outline where the halves meet, seen from the front, closed: x, z, and the way outwards."""
        n = n or pick(20, 9, 5, 3); h, r = b.h[1:] - less, np.maximum(b.r[1:] - less, 1.); t = np.linspace(0, np.pi / 2, n + 1); out = []
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): a = t + i * np.pi / 2; c, d = np.cos(a), np.sin(a); out.append(np.stack([sx * (h[0] - r[0]) + r[0] * c, sz * (h[1] - r[1]) + r[1] * d, c / r[0], d / r[1]], 1))
        g = np.concatenate(out); g[:, 2:] = unit(g[:, 2:]); g[:, 1] += b.z; return g
def faces(g, mat, out, smooth=60):
    """Triangles of a grid of places that look away from the point `out` (s, x, z) in millimetres; mat = one name or one for every column of cells."""
    P = quads(g)[0]; c = P.mean(1) - np.asarray(out, float) * .001; up = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * c).sum() > 0; M = mat
    if not isinstance(mat, str): n, m = g.shape[0] - 1, g.shape[1] - 1; one = np.repeat([solid.number(k) for k in mat], m); M = np.r_[one, one]
    return Piece(P if up else P[:, ::-1], M, smooth=smooth)
def ribs(b, pitch, high, rim=16., flat=.40, side=1):
    """Columns for a relief of upright ribs around half a case: c and the height there. flat = the share of a rib that is its flat top."""
    R = b.reach(side); end = R - rim; n = max(1, int(round(2 * end / pitch))); e = (1 - flat) / 2; f, h = pick(((0, .16 * e, .5 * e, .84 * e, e, 1 - e, 1 - .84 * e, 1 - .5 * e, 1 - .16 * e), (0, .07, .5, .93, 1, 1, .93, .5, .07)), ((0, e * .45, e, 1 - e, 1 - e * .45), (0, .42, 1, 1, .42)), ((0, .5), (0, 1.)), ((0,), (.6,)))
    if LEVEL[0] == 3: n = max(4, n // 6)
    B = np.linspace(-end, end, n + 1); w = B[1] - B[0]; c = np.r_[-R + EDGE, (B[:-1, None] + w * np.array(f)[None]).ravel(), end, R - EDGE]; k = np.r_[0, np.tile(h, n), h[0], 0] * high
    i = [int(np.abs(c - q * b.seam).argmin()) for q in (-1, 1)]; c[i] = -b.seam, b.seam
    return c, k
def plain(b, step, more=(), side=1):
    """Columns for a shell without upright ribs: the flat parts in steps, the bends in equal turns. more = places, in millimetres from the middle of the front, that need a column of their own."""
    e, R = b.a + b.q, b.reach(side) - EDGE; keep = np.r_[b.a + b.q * np.linspace(0, 1, 2 * pick(9, 5, 3, 1) + 1), R]; keep = np.r_[-keep, keep]; own = np.array([k for k in more if abs(k) < R and np.abs(keep - k).min() > 1.6]); m = max(1, int(round(2 * b.a / step))); n = max(1, int(round((R - e) / step)))
    free = np.r_[np.linspace(-b.a, b.a, m + 1)[1:-1], np.linspace(e, R, n + 1)[1:-1], -np.linspace(e, R, n + 1)[1:-1]]; free = np.array([k for k in free if not len(own) or np.abs(own - k).min() > 1.6]); c = np.unique(np.round(np.r_[keep, own, free], 3)); c[[int(np.abs(c - q * b.seam).argmin()) for q in (-1, 1)]] = -b.seam, b.seam; return c
def borders(b, places, soft=9., side=-1):
    """The columns that half a shell, usually the one behind, needs where the flat patches on its sides end."""
    k = pick((0, .2, .4, .6, .8, 1), (0, .35, .65, 1), (0, 1), ()); return [math.copysign(b.C - side * at[0] + q * (h[0] + soft * v), at[1]) for at, h in places if at[1] is not None and abs(at[1]) > b.h[1] - 2 for q in (-1, 1) for v in k]
def across(low, widths, high):
    """Rows for a relief of lying ribs, from below to above: the height of every row and how far it stands out. widths, high = one number for every rib."""
    z, k = [], []
    for w, h in zip(widths, high):
        e = min(4.6, w * .30); f = pick(((0, 0), (.16 * e, .07), (.5 * e, .5), (.84 * e, .93), (e, 1), (w - e, 1), (w - .84 * e, .93), (w - .5 * e, .5), (w - .16 * e, .07)), ((0, 0), (e * .45, .42), (e, 1), (w - e, 1), (w - e * .45, .42)), ((0, 0), (e, 1), (w - e, 1)), ((0, 0),)); z += [low + q for q, _ in f]; k += [h * v for _, v in f]; low += w
    return np.array([*z, low]), np.array([*k, 0.])
def patches(b, places, soft=9., zones=()):
    """A factor for the relief that is 0 on the flat patches under handles, plates, and feet: places = [((s, x, z), (half sizes))], None = everywhere; zones = functions that tell how far a place lies outside."""
    def f(P):
        p, k = P * 1000., 1.
        for at, half in places: d = np.max([np.abs(p[..., i] - at[i]) - half[i] for i in range(3) if at[i] is not None], 0); k = k * ease(d / soft)
        for far in zones: k = k * ease((far(p[..., 0], p[..., 1], p[..., 2]) - .5) / 12)
        return k
    return f
def shell(b, side, mat, c, high, flat=(), wave=None, drift=None, step=(6., 15., 60., 200.), rim=13., rows=None, relief=None, upper=True):
    """Half of a case without its lining: the belt around front and sides, and the lids above and below. side = 1 for the front half, -1 for the one behind. c, high = columns and the relief on them; wave(c, z) = how far a column strays to the side, drift(c, z) = how far a row strays upwards; relief(c, z, height) = the heights once more, where z goes on over the edges of the lids; flat = patches()."""
    assert np.abs(c).max() < b.reach(side) - EDGE + .01, "a column of the shell lies beyond the seam"
    keep = patches(b, flat, 9., [seat(b, *q) for q in casters(b)] + [nook(b, i, j) for i in (-1, 1) for j in (-1, 1) if upper]); s, x = b.go(c); own = sorted({float(np.round(at[2] - b.z + q * (h[2] + k * 9.), 2)) for at, h in flat if at[2] is not None for q in (-1, 1) for k in pick((0, .2, .4, .6, .8, 1), (0, .35, .65, 1), (0, 1), (0,))}); z = b.rise(pick(*step), pick(10, 5, 3, 1), own) if rows is None else rows; mid = np.array((side * b.h[0] * .2, 0, b.z)); out = []
    def lay(S, X, Z, k):
        """Lays a grid onto the shell: first without the relief, to see what lies where."""
        S, X, Z, k = np.broadcast_arrays(S, X, Z, k); P = b.at(side * S, X, Z); k = k * b.calm(X, Z) * ease((S - side * b.s0 - rim) / 9.) * keep(P) if LEVEL[0] < 3 else k * 0; return b.at(side * S, X, Z, k)
    shift = (lambda q, v: wave(q, v) * (1 - ease((np.abs(q) - b.a + 70) / 68))) if wave else (lambda q, v: 0. * q); X = x[:, None] + shift(c[:, None], z[None]); Z = z[None] + (drift(c[:, None], z[None]) * ease((b.h[2] - b.r[2] - np.abs(z)) / 60)[None] if drift and LEVEL[0] < 3 else 0); K = high[:, None] * np.ones(len(z)); K = relief(c[:, None], z[None], K) if relief else K; out.append(faces(lay(s[:, None], X, Z, K), mat, mid))
    j = np.abs(c) <= b.seam + 1e-6; r = np.flatnonzero(c >= b.seam - 1e-6)
    for e in (-1, 1): x_ = x[j] + shift(c[j], np.full(j.sum(), e * b.h[2])); k = high[j][:, None] * np.ones(len(r)); k = relief(c[j][:, None], e * (b.h[2] + b.h[0] - s[r])[None], k) if relief else k; out.append(faces(lay(s[r][None], x_[:, None], e * b.h[2], k), mat if isinstance(mat, str) else [m for m, a, d in zip(mat, j, j[1:]) if a and d], mid))
    return bag(*out)
def lining(b, side, deep, mat="lining_cloth", thick=3.4):
    """The cloth inside of half a case. deep = how far its bottom lies from where the halves meet; behind it there is room for the tubes of the handle."""
    W, H, _ = b.size; i = Box(W - 2 * thick, H - 2 * thick, 2 * deep, (min(max(26., b.r[0] - b.h[0] + deep), deep * .6), b.r[1] - thick, b.r[2] - thick), b.lift + thick, b.s0); n = pick(10, 4, 2, 1); m = pick(24, 6, 2, 1); c = np.unique(np.round(np.r_[np.linspace(-i.a, i.a, m + 1), [k * (i.a + i.q * t) for k in (-1, 1) for t in np.linspace(0, .5, n + 1)], [k * (i.a + i.q * t) for k in (-1, 1) for t in np.linspace(.5, 1, n + 1)], -i.reach(side), i.reach(side)], 3)); z = i.rise(pick(24., 90., 300., 900.), n)
    s, x = i.go(c); puff = lambda S, X, Z: -(1.1 * np.sin(X / 37.) * np.sin(Z / 41.) + .7 * np.sin(X / 17. + Z / 23.)) * (LEVEL[0] < 1); mid = (side * deep * .3, 0, b.z); out = [faces(i.at(side * s[:, None], x[:, None], z[None], puff(0, x[:, None], z[None])), mat, mid)]; j = np.abs(c) <= i.seam + 1e-3; r = np.flatnonzero(c >= i.seam - 1e-3)
    for e in (-1, 1): out.append(faces(i.at(side * s[r][None], x[j][:, None], e * i.h[2]), mat, mid))
    q = bag(*out); return q.over()
def belt(b, line, mat, part=None, smooth=45, n=None):
    """A band around the case where its halves meet: line = [(how far out, s), ...] in millimetres. part = (from, to) along the loop, 0 to 1, for a band that does not go all the way around."""
    g = b.loop(n); g = np.vstack([g, g[:1]])
    if part: d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g[:, :2], axis=0), axis=1))]; u = np.unique(np.r_[np.linspace(part[0], part[1], 2), (d / d[-1])[(d / d[-1] > part[0]) & (d / d[-1] < part[1])]]); g = np.stack([np.interp(u, d / d[-1], g[:, i]) for i in range(4)], 1)
    L = np.asarray(line, float); P = np.stack([np.broadcast_to(L[None, :, 1] + b.s0, (len(g), len(L))), g[:, None, 0] + g[:, None, 2] * L[None, :, 0], g[:, None, 1] + g[:, None, 3] * L[None, :, 0]], -1) * .001; P = quads(P)[0]; return P, smooth, mat
def around(b, line, mat, look, **k):
    """belt() as a Piece whose triangles look the way `look` = (out, s) says."""
    P, smooth, mat = belt(b, line, mat, **k); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); c = P.mean(1) - np.array((0, 0, b.z)) * .001; o = n[:, 0] * look[1] + (n[:, 1:] * c[:, 1:]).sum(1) / np.maximum(np.linalg.norm(c[:, 1:], axis=1), 1e-9) * look[0]; return Piece(P if o.sum() > 0 else P[:, ::-1], mat, smooth=smooth)
# ---------------------------------------------------------------- the zip
HINGE = (.30, .45)                                       # the part of the loop, counted from the right side over the top, where the halves hang together
def along(b, at, less=0.):
    """Places on the loop: at = millimetres from its start. Gives x, z, the way outwards, and the length of the loop."""
    g = b.loop(24); g = np.vstack([g, g[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g[:, :2], axis=0), axis=1))]; at = np.asarray(at, float) % d[-1]; q = np.stack([np.interp(at, d, g[:, i]) for i in range(4)], -1); q[..., 2:] = unit(q[..., 2:]); return q, d[-1]
def zipper(b, side):
    """One half of the zip that goes around the case: a rubber cord on the rim of the shell, the tape, and the teeth."""
    o = [(0, 8.2), (1.5, 7.9), (2.4, 6.9), (2.5, 5.6), (1.8, 4.6), (.4, 4.2), (-1.2, 4.1)] if LEVEL[0] < 2 else [(0, 8.2), (2.4, 6.4), (-1.2, 4.1)]; line = lambda L: [(q, side * s) for q, s in L]
    out = [around(b, line(o), "rubber_black", (1, 0)), around(b, line([(-1.2, 4.1), (-1.0, 0)]), "tape_cloth", (1, 0)), around(b, line([(-4.2, 0), (-4.2, 9.), (-3.2, 9.4)]), "tape_cloth", (-1, 0)), around(b, line([(-1.0, 0), (-4.2, 0)]), "tape_cloth", (0, -side))]
    if LEVEL[0] > 1: return bag(*out, *([around(b, line([(-1.1, 2.6), (.5, 1.6), (.5, 0)]), "zip_teeth", (1, 0))] if LEVEL[0] == 2 else []))
    _, L = along(b, 0); pitch = 2.9; n = int(L / pitch); u = (np.arange(n) + (0 if side > 0 else .5)) / n; u = u[(u < HINGE[0]) | (u > HINGE[1])]; q, _ = along(b, u * L); w = pitch * .25; T = mm([(-w, -1.35), (w, -1.35), (w, 2.7), (-w, 2.7)]); T = plate(rounded2(T, .0004, 2) if LEVEL[0] < 1 else T, -.0011, .0011, "zip_teeth", pick(.0005, 0)); t = T.P * 1000
    tx, tz = -q[:, 3], q[:, 2]; P = np.stack([np.broadcast_to(side * t[None, :, :, 2] + b.s0, (len(q), *t.shape[:2])), q[:, None, None, 0] + tx[:, None, None] * t[None, ..., 0] + q[:, None, None, 2] * t[None, ..., 1], q[:, None, None, 1] + tz[:, None, None] * t[None, ..., 0] + q[:, None, None, 3] * t[None, ..., 1]], -1) * .001; P = P.reshape(-1, 3, 3); P = P[:, ::side]
    v = np.cross(P[:len(t), 1] - P[:len(t), 0], P[:len(t), 2] - P[:len(t), 0]); m = P[:len(t)].mean((0, 1)); P = P if (v * (P[:len(t)].mean(1) - m)).sum() > 0 else P[:, ::-1]; return bag(*out, Piece(P, "zip_teeth", smooth=50))
def slider(way):
    """The slider of the zip with its puller, drawn flat: the zip runs to the right (s), out of the surface = x. way = 1 or -1, where the puller points."""
    G = rounded2(mm([(-9, -6), (7, -6.8), (10, -4), (10, 4), (7, 6.8), (-9, 6)]), .002, 4); out = [plate(G, .0008, .0032, "steel_bright", .0006)]; q = path3(mm([(-6, 3, 0), (-4, 6.2, 0), (2, 6.6, 0), (5, 3, 0)]), 6); out.append(hose(q, .0011, "steel_bright", section=rounded2(np.array([(-1, -2.2), (1, -2.2), (1, 2.2), (-1, 2.2)]), .5, 2), up=(0, 0, 1), exact=True))
    T = rounded2(mm([(2, -3), (6, -4.6), (30, -5.4), (34, 0), (30, 5.4), (6, 4.6), (2, 3)]), .002, 4); out.append(plate([T, ring2(.0017, 16, (.0068, 0))], .0044, .0066, "steel_bright", .0006)); p = bag(*out); return p if way > 0 else p.to((0, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
# ---------------------------------------------------------------- the frame of a case without a zip
def frame(b, side, mat="aluminium_tube"):
    """Half of an aluminium frame: a drawn profile with a groove, and the rubber seal between the halves."""
    o = pick([(-.6, 14.2), (1.5, 14.), (2.5, 13.1), (2.7, 12.), (2.7, 9.4), (2.3, 8.7), (1.5, 8.4), (1.5, 5.6), (2.3, 5.3), (2.7, 4.6), (2.7, 1.9), (2.4, 1.1), (1.6, .8), (-.6, .8)], [(-.6, 14.2), (2.2, 13.6), (2.7, 12.), (2.7, 9.2), (1.5, 8.4), (1.5, 5.6), (2.7, 4.8), (2.7, 1.8), (1.9, .8), (-.6, .8)], [(-.6, 14.2), (2.7, 12.6), (2.7, 1.4), (-.6, .8)]); line = lambda L: [(q, side * s) for q, s in L]
    return bag(around(b, line(o), mat, (1, 0)), around(b, line([(-.6, .8), (-.6, 0)]), "rubber_black", (1, 0)), around(b, line([(-.6, 0), (-5.2, 0)]), "rubber_black", (0, -side)), around(b, line([(-5.2, 0), (-5.2, 11.), (-3.2, 12.)]), mat, (-1, 0)))
def latch(b, z):
    """A latch on the right side: a plate on the half behind with a lever, whose hook grips a catch on the front half. Gives the piece behind and the one in front."""
    put = lambda p, u=0., v=0., o=0.: p.move(*mm(u, o, v)).to(*upright(b, z)); back = [put(loft(rect(66, 34, 7), [(0, -2), (0, 3.2), (.6, 4.6), (2., 5.4)], "aluminium_tube"), 0, -22), put(loft(rect(52, 25, 5), [(0, 3), (0, 8.4), (.8, 10.2), (2.6, 11.2)], "steel_bright"), 0, -20.5)]; front = [put(loft(rect(50, 17, 5), [(0, -2), (0, 3.4), (.8, 5.), (2., 5.6)], "aluminium_tube"), 0, 14.5)]
    if LEVEL[0] < 2: back += [put(plate(rect(30, 27, 3, (0, -1)), .0056, .0088, "steel_bright", .0009)), put(loft(rect(30, 5.2, 2, (0, 12)), [(0, 1), (0, 7.4), (.6, 8.6)], "steel_bright")), *(put(plate(rect(1.3, 13, .6), .0108, .0119, "steel_bright", .0004), 4. * i, -23) for i in (-2, -1, 0, 1, 2)), put(mark(8., "button_dark"), 19, -20.5, 11.1)]
    return bag(*back), bag(*front)
def hinges(b):
    """Two hinges on the left side: an eye on each half and the pin between them."""
    out = [[], []]
    for z in (b.z - b.size[1] * .27, b.z + b.size[1] * .27):
        for i, k in enumerate((-1, 1)): out[i].append(loft(rect(46, 17, 4), [(0, -2), (0, 3.6), (.7, 4.8), (2, 5.4)], "aluminium_tube").to(mm(b.s0 + k * 13.5, -b.h[1], z), (0, 0, 1), (0, -1, 0), (1, 0, 0))); out[i] += [rod_(mm(b.s0, -b.h[1] - 3.4, z + q - 5.5), mm(b.s0, -b.h[1] - 3.4, z + q + 5.5), .0034, "steel_bright") for q in ((-18, 0, 18) if i else (-9, 9))]
    return out
def rod_(a, b, r, mat): a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); return turned([(r, 0), (r, L), (0, L)], mat, 28, .0004).aim(a, b - a)
def closure(long, way=1, tape=17.):
    """A straight zip on a flat cloth: the tape, the teeth of both halves, and a slider at one end. Drawn to the right around its middle."""
    p = 2.9; n = int((long - 6) / p); T = mm([(-p * .25, -1.2), (p * .25, -1.2), (p * .25, 2.7), (-p * .25, 2.7)]); tooth = plate(rounded2(T, .0004, 2) if LEVEL[0] < 1 else T, .0003, .0020, "zip_teeth", pick(.0005, 0)); out = [plate(rect(long, tape, 2), -.0005, .0005, "tape_cloth", .0002)]
    if LEVEL[0] > 1: return bag(*out)
    t = tooth.P[None] + 0; x = (np.arange(n) - (n - 1) / 2) * p * .001; up = np.repeat(t, n, 0); up[..., 0] += x[:, None, None]; low = np.repeat(t, n, 0) * (1, 1, -1); low = low[:, :, ::-1]; low[..., 0] += x[:, None, None] + p * .0005; return bag(*out, *(Piece(q.reshape(-1, 3, 3), "zip_teeth", smooth=50) for q in (up, low)), slider(way).move(*mm(-way * (long / 2 - 16), 0, 0)))
# ---------------------------------------------------------------- what is fixed to a case
def mark(size, mat="aluminium_tube", thick=.5):
    """The sign of the brand: four strips of a rice cake, folded into the needle of a compass; the one that points up is longer."""
    k = size / 20; kite = lambda a, b, w: rounded2(mm([(0, a * k), (w * k, (a + (b - a) * .42) * k), (0, b * k), (-w * k, (a + (b - a) * .42) * k)]), .35 * k * .001, 2); return bag(*(plate(kite(1.5, b, 2.7), 0, thick * .001, mat, .00012).turn(i * 90, (0, 1, 0)) for i, b in enumerate((11.5, 7.6, 7.6, 7.6))))
def rolled(p, r):
    """A flat thing wrapped around a lying drum with the radius r in millimetres, whose axis runs to the right."""
    q = p.copy(); r = r * .001; f = p.P[..., 2] / r; R = r + p.P[..., 1]; c, t = np.cos(f), np.sin(f); q.P = np.stack([p.P[..., 0], R * c, R * t], -1); q.N = np.stack([p.N[..., 0], p.N[..., 1] * c - p.N[..., 2] * t, p.N[..., 1] * t + p.N[..., 2] * c], -1); return q
def dial(digit):
    """One number wheel of the lock, its axis to the right; it shows this digit."""
    r, w = 7.2, 6.2; line = [(3, -w / 2), (r - .7, -w / 2), (r, -w / 2 + .7), (r, w / 2 - .7), (r - .7, w / 2), (3, w / 2)]; drum = lathe(line, "dial_ivory", 60, .1).to((0, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0)); out = [drum]
    if LEVEL[0] > 1: return bag(*out)
    for i in range(10): out.append(rolled(letters(str(i), 3.5, "print_dark", thick=.06), r).turn(((digit - i) % 10) * 36, (1, 0, 0)))
    return bag(*out, *(rolled(plate(rect(.5, 1., .1, (e * (w / 2 - .55), 2.26)), -.0003, .00012, "print_dark", 0), r).turn(i * 36, (1, 0, 0)) for i in range(10) for e in ((-1, 1) if LEVEL[0] < 1 else ())))
def lock(b, z, digits=(1, 7, 8), h=92., w=31.):
    """The lock on the right side, on the half behind; the pullers of the zip end in it. Gives its body and the places of its three number wheels."""
    x, s = b.h[1], b.s0 - w / 2 + 2.; G = rect(h, w, 7); hole = rect(27., 11.5, 2.2, (-12, -2)); put = lambda p, u=0., v=0., o=0.: p.move(*mm(u, o, v)).to(mm(s, x, z), (0, 0, 1), (0, 1, 0), (1, 0, 0))
    if LEVEL[0] > 1: return bag(put(loft(G, [(0, -2), (0, 6), (2, 8.5)], "trim_dark"))), []
    out = [put(plate([G, hole], -.004, .0085, "trim_dark", .0016)), put(plate(rect(28, 12.5, 2, (-12, -2)), -.003, -.0002, "trim_dark", 0)), put(plate([rect(31, 15.5, 3.4, (-12, -2)), rect(27.4, 11.9, 2.3, (-12, -2))], .0083, .0091, "aluminium_tube", .0003))]
    out += [put(loft(rect(15, 11, 3, (22, -2)), [(0, 8), (0, 9.6), (.8, 10.6)], "button_dark")), *(put(plate(rect(.8, 6.5, .3, (18.5 + 2.4 * i, -2)), .0100, .0112, "button_dark", .0003)) for i in range(4)), put(mark(8.), 38, -2, 8.5), *(put(plate(rect(24, 6.4, 2.2, (u, 12.2)), .0055, .0093, "steel_bright", .0008)) for u in (-19, 19))]
    return bag(*out), [((s - 2, x + 1.6, z - 12 + (i - 1) * 8.6), d) for i, d in enumerate(digits)]
def handle(length=214., mat="rubber_black", cap="trim_dark", high=17.):
    """A handle that lies flat and gives way upwards, drawn lying to the right in the frame of its side."""
    e = length / 2; q = curve_part(np.array([(-e + 9, 5.2), (-e + 26, 8.2), (-e * .55, high - 2.2), (0, high), (e * .55, high - 2.2), (e - 26, 8.2), (e - 9, 5.2)], float), False, pick(10, 6, 3, 2)); W, T = 13.5, 4.; k = np.interp(np.abs(q[:, 0]), (0, e * .5, e - 10), (1., .97, .84)); S = rounded2(np.array([(-T, -W), (T, -W), (T, W), (-T, W)]), 3.4, 5); out = [hose(np.c_[q[:, 0], q[:, 1], 0 * q[:, 0]] * .001, k * .001, mat, section=S, up=(0, 0, 1), exact=True, smooth=55)]
    if LEVEL[0] < 2:  # the lower side has cross ribs for the fingers, the upper one a long inlay
        for u in np.linspace(-e * .52, e * .52, pick(25, 17)): v = float(np.interp(u, q[:, 0], q[:, 1])); out.append(plate(rect(2.6, 21, 1.2, n=pick(6, 1)), 0, .0016, mat, .0007).to(mm(u, v - T - .7, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
        i = np.abs(q[:, 0]) < e * .60; p = q[i]; out.append(hose(np.c_[p[:, 0], p[:, 1] + T + .15, 0 * p[:, 0]] * .001, .001, "aluminium_tube", section=rounded2(np.array([(-.5, -3.2), (.5, -3.2), (.5, 3.2), (-.5, 3.2)]), .45, 2), up=(0, 0, 1), exact=True, smooth=55))
    for d in (-1, 1): out.append(loft(rect(46, 37, 11, (d * (e - 12), 0)), [(0, -3), (0, 4.5), (.7, 7.2), (2.6, 9.4), (6., 10.6)], cap)); out += [on_flat(mark(12.), d * (e - 12), 10.5, 0).turn(0)] if LEVEL[0] < 2 else []
    return bag(*out)
GRIP, TUBE = 224., 88.                                   # length of the pull handle, and how far from the middle its tubes stand
def housing(b, mat="trim_dark"):
    """What the pull handle comes out of: a frame on the upper edge behind, with a trough for the grip. Gives the piece and the place of the grip (s, z)."""
    s, z = -b.h[0] + 9.5, b.lift + b.h[2] * 2; w = GRIP / 2 + 13; body = block(mm(s, 0, z - 26), mm(12.5, w, 28.5), .009)
    if LEVEL[0] < 2: body = cut(.0012, body, block(mm(s, 0, z), mm(8.6, GRIP / 2 + 3.4, 23.), .005), block(mm(s - 14, 0, z + 4), mm(12, 44, 21), .012), *(rod(mm(s, e * TUBE, z - 80), mm(s, e * TUBE, z), .0088) for e in (-1, 1)))
    return solid_(body, .0011, mat, 26000), (s, z - 1.5)
def grip(b, at):
    """The grip of the pull handle with its button and the inner tubes, and the outer tubes: two parts that slide into each other."""
    s, z = at; tall = b.size[1]; L = min(tall * .46, 300.); e = GRIP / 2; body = within(0, block(mm(s, 0, z - 9), mm(6.9, e, 10.5), .0062)); G = rect(16.5, 11., 5.2); g = rect(12.6, 7.6, 3.6); out = [solid_(body, .0011, "rubber_black", 16000) if LEVEL[0] < 2 else loft(rect(2 * e, 14, 5), [(0, -19), (0, 0), (2, 1.5)], "rubber_black").to(mm(s, 0, z), *TOP)]
    if LEVEL[0] < 2: out += [on(loft(rect(38, 7.6, 3.2), [(0, -1), (0, .9), (.8, 1.7)], "button_dark"), TOP, s, 0, z + 1.4), *(on(plate(rect(1.2, 6.8, .5), -.0004, .0007, "rubber_black", .0003), TOP, s, x, z + 1.5) for x in np.r_[-e + 14:-e + 74:4.5, e - 74:e - 13:4.5])]
    out += [on(loft(g, [(0, -L + 3), (0, -17)], "aluminium_tube", top=False, low=True), TOP, s, x, z) for x in (-TUBE, TUBE)]; mid = [on(loft(G, [(0, -L), (0, -25.), (.8, -24.)], "aluminium_tube", low=True), TOP, s, x, z) for x in (-TUBE, TUBE)]
    if LEVEL[0] < 2: mid += [on(plate(ring2(.0022, 14), .0050, .0066, "button_dark", .0005), BACK, s, x, z - 34) for x in (-TUBE, TUBE)]
    return bag(*out), bag(*mid)
# ---------------------------------------------------------------- casters
WHEEL, TRAIL = 25., 11.                                  # radius of the wheels, and how far their axle stands behind the pivot
def fork():
    """What turns above the wheels: the pivot, the web between the two wheels, and the hoods over them. Zero = the pivot, on the ground."""
    c = (-TRAIL, WHEEL); hood = slab((round_(mm(*c), .0287) - round_(mm(*c), .0264)) & Flat(lambda s, z: mm(31.) - z + (s - mm(c[0])) * .16, mm(-60, -20), mm(60, 80)), -.0163, .0163, .0008); web = slab(Flat(lambda s, z: np.maximum(np.hypot(s - mm(c[0]), z - mm(c[1])) - .0268, mm(17.) - z), mm(-45, 0), mm(30, 60)), -.0034, .0034, .001); hub = rod(mm(c[0], -5.2, c[1]), mm(c[0], 5.2, c[1]), .0085, edge=.0008)
    top = join(.003, rod(mm(0, 0, 46), mm(0, 0, 57.5), .0145, edge=.0012), slab(poly(mm([(-24, 38), (10, 40), (13, 49), (-13, 52)]), .004), -.012, .012, .003)); return solid_(join(.0016, hood, web, hub, top), .0010, "trim_dark", 24000)
def wheels():
    """The two wheels on one axle, which runs to the right; zero = the middle of the axle."""
    one = lathe([(15.8, -5.6), (22.6, -5.6), (24.4, -4.6), (25., -2.6), (25., 2.6), (24.4, 4.6), (22.6, 5.6), (15.8, 5.6)], "rubber_black", 72, .5); parts = [one]
    if LEVEL[0] > 1: parts.append(lathe([(16.2, -4.9), (16.2, 4.9), (0, 4.9)], "wheel_grey", 24, 0)); return bag(*(bag(*parts).to(mm(0, x, 0), (1, 0, 0), (0, d, 0), (0, 0, 1)) for x, d in ((10.9, 1), (-10.9, -1))))
    gap = [rounded2(np.array([(math.cos(t) * r, math.sin(t) * r) for r, t in ((6.4, a - .30), (13.6, a - .47), (13.9, a - .2), (13.9, a + .2), (13.6, a + .47), (6.4, a + .30))]) * .001, .0012, 3) for a in np.arange(5) * 2 * np.pi / 5 + np.pi / 2]; parts += [plate([ring2(.0155, 72), *gap], .0012, .0042, "wheel_grey", .0006), lathe([(16.3, -5.0), (16.3, 5.0), (15.0, 5.0), (14.6, 4.0), (14.6, -5.0)], "wheel_grey", 72, .3), lathe([(4.4, 3.), (4.4, 5.6), (3.4, 6.4), (0, 6.4)], "steel_bright", 32, .4)]; w = bag(*parts)
    return bag(w.to(mm(0, 10.9, 0)), w.to(mm(0, -10.9, 0), (1, 0, 0), (0, -1, 0), (0, 0, 1)), Piece(turned(mm([(2.2, -8), (2.2, 8)]), "steel_bright", 20, 0).P, "steel_bright"))
def seat(b, s, x, r=30., tall=62.):
    """How far a place (s, x, z in millimetres) lies outside the guard of a caster that stands at s, x."""
    a, c = np.sign(s), np.sign(x); return lambda S, X, Z: np.maximum(np.maximum((b.h[0] - a * S) - (b.h[0] - abs(s) + r), (b.h[1] - c * X) - (b.h[1] - abs(x) + r)), Z - (b.lift + tall) + ((b.h[0] - a * S) + (b.h[1] - c * X)) * .42)
def nook(b, sx, side, r=48.):
    """The same for a guard on an upper corner."""
    return lambda S, X, Z: ((b.h[0] - side * S) * 1.05 + (b.h[1] - sx * X) + (b.lift + b.size[1] - Z) - r * 1.9) / 1.75
def cup(b, s, x, r=30., tall=62., mat="trim_dark", out=2.6):
    """The guard on a lower corner that carries a caster: it follows the shell, a little larger, and ends in the seat of the pivot."""
    side, far = np.array((np.sign(s), np.sign(x))), seat(b, s, x, r, tall); edge = Field(lambda S, X, Z: far(S * 1000, X * 1000, Z * 1000) * .001, mm(-b.h[0] - 9, -b.h[1] - 9, b.lift - 9), mm(b.h[0] + 9, b.h[1] + 9, b.lift + tall + 9))
    skin = cut(.0, within(.0016, b.field(out), edge), b.field(-.6)); stand = rod(mm(s, x, b.lift - 4.2), mm(s, x, b.lift + 2.4), .0225, edge=.0012); lo = mm(min(s, s + side[0] * 60) - (r if side[0] > 0 else 0) - 4, min(x, x + side[1] * 60) - (r if side[1] > 0 else 0) - 4, b.lift - 9); f = join(.004, skin, stand); return solid_(Field(f.fn, np.maximum(lo, f.lo), np.minimum(mm(max(s, s + side[0] * 60) + (r if side[0] < 0 else 0) + 4, max(x, x + side[1] * 60) + (r if side[1] < 0 else 0) + 4, b.lift + tall + 6), f.hi)), .0012, mat, 15000)
def guard(b, sx, side, r=48., mat="trim_dark", out=2.2):
    """A guard on an upper corner."""
    far = nook(b, sx, side, r); edge = Field(lambda S, X, Z: far(S * 1000, X * 1000, Z * 1000) * .001, mm(-b.h[0] - 9, -b.h[1] - 9, b.lift + b.size[1] - 2 * r), mm(b.h[0] + 9, b.h[1] + 9, b.lift + b.size[1] + 9)); f = cut(0, within(.0016, b.field(out), edge), b.field(-.6)); lo = np.array((min(0, side) * (b.h[0] + 6), sx * b.h[1] - (2 * r if sx > 0 else 6), b.lift + b.size[1] - 2 * r)); hi = np.array((max(0, side) * (b.h[0] + 6), sx * b.h[1] + (2 * r if sx < 0 else 6), b.lift + b.size[1] + 6)); return solid_(Field(f.fn, np.maximum(mm(lo), f.lo), np.minimum(mm(hi), f.hi)), .0012, mat, 9000)
def foot(): return lathe([(10.5, -3), (10.5, 3.), (9.6, 5.4), (7.6, 6.2), (4., 6.2), (3.4, 5.2), (0, 5.2)], "rubber_black", 40, .4)
def straps(b, deep, mat="strap_cloth"):
    """Two elastic straps that cross over the clothes in the half behind, with a buckle in the middle."""
    W, H, _ = b.size; s = -deep * .30; out = []; k = np.array([(-1, -.34), (-.5, -.17), (0, 0), (.5, .17), (1, .34)])
    for d in (-1, 1): p = np.c_[np.full(5, s) - (0, 5, 6, 5, 0) + (d > 0) * -1.6, k[:, 0] * (W / 2 - 14), b.z + d * k[:, 1] * H * .8]; q = curve_part(p, False, pick(8, 5, 3, 1)) if LEVEL[0] < 3 else p[::2]; out.append(hose(mm(q), .001, mat, section=np.array([(-.7, -17), (.7, -17), (.7, 17), (-.7, 17)]) if LEVEL[0] else rounded2(np.array([(-.7, -17), (.7, -17), (.7, 17), (-.7, 17)]), .6, 2), up=(0, 0, 1), exact=True, smooth=40))
    if LEVEL[0] < 2: out += [on(loft(rect(62, 44, 9), [(0, -3), (0, 4), (1.2, 6), (4, 7)], "trim_dark"), FRONT, s - 5, 0, b.z), on_flat(mark(18.), 0, 7, 0).to(mm(s - 5, 0, b.z), *FRONT)]
    return bag(*out)
def divider(b, mat="lining_cloth"):
    """The cloth wall that closes the front half, with a zip across it and a pocket of net."""
    W, H, _ = b.size; w, h = W - 26, H - 26; G = rounded2(mm([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]), .046, 10); out = [on(loft(G, [(0, 9), (0, 12.6), (1.2, 13.6)], mat), BACK, b.s0 + 22, 0, b.z)]
    if LEVEL[0] > 1: return bag(*out)
    put = lambda p: p.to(mm(b.s0 + 9, 0, b.z), *BACK); z = h * .25
    out += [put(on_flat(closure(w - 40), 0, 0, z)), put(plate(rect(w - 60, h * .42, 26, (0, -h * .19)), -.0002, .0009, "strap_cloth", .0003)), put(on_flat(letters("RANTARA", 13., "print_white", track=1.35, thick=.3), 0, .9, -h * .19))]; return bag(*out)
# ---------------------------------------------------------------- a whole case
def case(b, front, back, dials=(), ways=(28, -36, 158, 74)):
    """The rows for release(): the half behind with everything that is fixed to it, the front half, the pull handle, the number wheels, and four casters with their wheels."""
    house, at = housing(b); g, m = grip(b, at); hang = (b.s0, -b.h[1] - 1.5, b.z); rows = [("body", None, bag(*back, house), (0, 0, 0)), ("front", "body", bag(*front), hang), ("pull_middle", "body", m, (at[0], 0, at[1])), ("pull_grip", "pull_middle", g, (at[0], 0, at[1]))]; rows += [(f"dial_{i + 1}", "body", dial(d).to((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)), p, 0) for i, (p, d) in enumerate(dials)]; f, w = fork(), wheels()
    for (s, x), a, n in zip(casters(b), ways, ("front_left", "front_right", "rear_left", "rear_right")): up = b.lift - 62.; rows += [(f"caster_{n}", "body" if s < 0 else "front", f, (s, x, up), a), (f"wheel_{n}", f"caster_{n}", w, (s - TRAIL, x, up + WHEEL), 0)]
    return rows
def casters(b): s, x = b.h[0] - 41, b.h[1] - 45; return (s, -x), (s, x), (-s, -x), (-s, x)
def usual(b, side, deep, upper=True, seam=None):
    """What every case has on one of its halves: guards on its corners, the lining, and its half of the zip or of the frame."""
    return [(seam or zipper)(b, side), lining(b, side, deep), *(cup(b, s, x) for s, x in casters(b) if s * side > 0), *(guard(b, e, side) for e in (-1, 1) if upper)]
def upright(b, z, s=None): return mm(b.s0 if s is None else s, b.h[1], z), (0, 0, 1), (0, 1, 0), (1, 0, 0)  # the frame of the right side, lying: what is drawn to the right runs upwards
def grips(b, lock_at, sliders=True, **look):
    """The two handles, the lock with the sliders of the zip in it, and the feet on the left side. Gives the pieces, the number wheels, and the flat places that the relief leaves for them."""
    top, x, side = b.lift + b.size[1], b.h[1], b.z - 60; k, d = lock(b, lock_at); feet = [(s, z) for s in (-b.h[0] * .60,) for z in (b.lift + 120, top - 120)]; o = [on(handle(**look), TOP, b.behind, 0, top), handle(**look).to(*upright(b, side, b.behind)), k, *(slider(-e).to(*upright(b, lock_at + e * 46)) for e in ((-1, 1) if LEVEL[0] < 2 and sliders else ())), *(on(foot(), LEFT, s, -x, z) for s, z in feet)]
    return o, d, [((b.behind, 0, top), (19, 112, 12)), ((b.behind, x, side), (19, 12, 112)), ((b.s0 - 14, x, lock_at), (16, 12, 48)), *(((s, -x, z), (11, 8, 11)) for s, z in feet), ((-b.h[0] + 9.5, 0, top - 26), (15.5, GRIP / 2 + 16, 32))]
def bow(mat, w=17., long=(118., 96.), seed=0.):
    """A ribbon that somebody tied around a handle to know the case again: a band around the handle, a knot, two loops, and two tails. Drawn like the handle: it runs to the right (s), up = x, the front lies at -z."""
    S = np.array([(-.35, -w / 2), (.35, -w / 2), (.35, w / 2), (-.35, w / 2)]); S = S if LEVEL[0] else rounded2(S, .3, 2); n = pick(9, 5, 3, 1); k = 21.6 + seed; strip = lambda p, up, size=1.: hose(curve_part(np.asarray(p, float), False, n) * .001, np.asarray(size) * .001, mat, section=S, up=up, exact=True, smooth=60)
    out = [strip([(0, 21.2, 4), (0, 21.4, 11), (0, 19.4, 14.4), (0, 15, 14.4), (0, 12.6, 11), (0, 12.4, 0), (0, 12.6, -11), (0, 15, -14.4), (0, 19.4, -14.4), (0, 21.4, -11), (0, 21.2, -4)], (1, 0, 0))]; t = np.linspace(0, 1, 13)
    for d, a, L, h in ((1, .52, 47., 21.), (-1, .40, 43., 19.)): u, v = L * np.sin(np.pi * t) ** .8, h * np.sin(2 * np.pi * t) * .55; out.append(strip(np.c_[d * (u * math.cos(a) - v * math.sin(a)), k + 2 + .5 * d + 1.6 * (t - .5) + u * math.sin(a) + v * math.cos(a), -2 - 5 * np.sin(np.pi * t) * d], (0, .12 * d, 1)))
    for d, L in ((1, long[0]), (-1, long[1])): q = np.array([(0, k + 2 + .45 * d, -4), (d * 7, k + 3.5 + .45 * d, -14), (d * 15, k - 8, -23), (d * 21, 3.6, -33), (d * 26, 1.6, -47), (d * 31, 3.4, -33 - (L - 33) * .55), (d * 33, 1.4, -L)], float); out.append(strip(q, (1, 0, .35 * d)))
    knot = within(.0012, block(mm(0, k + 2.4, 0), mm(8.6, 5.2, 9.2), .0036), Field(lambda s, x, z: np.abs(s) - .0068 - .0022 * (np.abs(z) / .009) ** 2, mm(-9, 14, -11), mm(9, 34, 11))); return bag(*out, solid_(knot, .0010, mat, 3000) if LEVEL[0] < 2 else bag())
# ---------------------------------------------------------------- soft cases and bags
def stripes(b, side, unit_, extra=(), step=60.):
    """Columns for a shell of striped cloth and the material of every stripe. unit_ = [(material, width), ...], mirrored around the middle and repeated."""
    R = b.reach(side) - EDGE; w = np.array([q for _, q in unit_]); L = w.sum(); ends = np.cumsum(w); n = int(R / L) + 1; cuts = (np.arange(n)[:, None] * L + ends[None]).ravel() - w[0] / 2; cuts = cuts[(cuts > 0) & (cuts < R - .6)] if LEVEL[0] < 3 else cuts[:0]; c = plain(b, step, [*extra, *cuts, *-cuts], side)
    for k in np.r_[cuts, -cuts]: i = int(np.abs(c - k).argmin()); c[i] = k if abs(c[i] - k) < 1.7 and abs(abs(c[i]) - b.seam) > 1e-6 and 0 < i < len(c) - 1 else c[i]
    c = np.unique(c); m = np.abs(c[1:] + c[:-1]) / 2 + w[0] / 2; return c, [unit_[int(np.searchsorted(ends, k % L))][0] for k in m] if LEVEL[0] < 3 else unit_[0][0]
def piping(b, side, mat, r=2.3, out=.1):
    """A cord sewn into the edge around the front (side = 1) or the back of a case."""
    def edge(h, q): f = h - q; n = pick(8, 4, 2, 1); t = f + q * np.tan(np.linspace(0, np.pi / 4, n + 1)[1:]); return np.r_[-t[::-1], np.linspace(-f, f, pick(12, 7, 3, 2)), t]
    x, z = edge(b.h[1], b.r[1]), edge(b.h[2], b.r[2]); X = np.r_[x, 0 * z[1:] + b.h[1], x[::-1][1:], 0 * z[1:-1] - b.h[1]]; Z = np.r_[0 * x + b.h[2], z[::-1][1:], 0 * x[1:] - b.h[2], z[1:-1]]; i = len(x) + len(z) + len(x) // 2 - 1; q = b.at(side * b.h[0], np.roll(X, -i), np.roll(Z, -i), out); return hose(np.vstack([q, q[:1]]), r * .001, mat, n=pick(14, 7, 4, 3), exact=True, smooth=60, ends=False)
def tag(mat="leather_tan", at=62., far=74.):
    """A leather tag with a name card that hangs on a handle; drawn like the handle, the tag lies towards the front (-z)."""
    G = rect(46, 74, 8); hole = ring2(.0028, 20, mm(0, 30)); win = rect(32, 40, 3, (0, -7)); lie = lambda p: p.to(mm(at, 1.8, -far - 6), (1, 0, 0), (0, 1, 0), (0, 0, -1)).move(0, 0, 0); out = [lie(plate([G, hole, win] if LEVEL[0] < 2 else G, 0, .0034, mat, .0008)), lie(plate(rect(33, 41, 3, (0, -7)), .0006, .0021, "card_print", .0002))]
    if LEVEL[0] < 2: out += [lie(on_flat(letters(w, 2.6, "print_dark", track=1.1, thick=.08), 0, 2.1, z)) for w, z in (("NAME", 7.5), ("CITY", -4.5), ("PHONE", -16.5))] + [lie(plate(rect(26, .35, .1, (0, z)), .0020, .00218, "print_dark", 0)) for z in (2.0, -10., -22.)]
    S = np.array([(-.8, -4), (.8, -4), (.8, 4), (-.8, 4)]); q = np.array([(at, 4.4, -far + 26), (at, 7.5, -far + 38), (at, 9., -26), (at, 14, -16.4), (at, 21.5, -10), (at, 22.6, 0), (at, 20.5, 11), (at, 15, 15.6), (at, 11.2, 9), (at, 10.6, -4), (at, 9.6, -17), (at, 4.8, -26), (at, 1.4, -far + 38), (at, .9, -far + 26)]); out.append(hose(curve_part(q, False, pick(7, 4, 2, 1)) * .001, .001, mat, section=rounded2(S, .5, 2) if LEVEL[0] < 1 else S, up=(1, 0, 0), exact=True, smooth=55)); return bag(*out)
def patch(w, h, words, mat="leather_tan", size=7.5):
    """A sewn-on leather label with the sign and the name pressed into it, drawn flat."""
    out = [loft(rect(w, h, 5), [(0, -1), (0, 1.3), (.25, 1.9), (1, 2.3)], mat)]
    if LEVEL[0] < 2: G = rect(w - 7, h - 7, 3.2, n=6); out += [on_flat(mark(h * .46, "gold_foil", .22), -w / 2 + h * .46, 2.2, 0), on_flat(letters(words, size, "gold_foil", track=1.25, thick=.22), h * .22, 2.2, 0), stitched(np.insert(G, 1, .0023, axis=1), np.tile((0., 1., 0.), (len(G), 1)), "thread_cream", closed=True)]
    return bag(*out)
def pocket(w, h, deep, mat, r=20.):
    """A flat soft pocket, drawn flat around its middle."""
    k = deep / 20.; return loft(rect(w, h, r), pick([(0, -2), (0, 9 * k), (.7, 12.5 * k), (2.2, 15.6 * k), (4.6, 17.8 * k), (9, 19.2 * k), (22, 20.4 * k), (45, 21 * k), (45.6, 21 * k)], [(0, -2), (0, 10 * k), (1.8, 15.4 * k), (6, 18.4 * k), (22, 20.4 * k)], [(0, -2), (0, 11 * k), (5, 18.5 * k)], [(0, -2), (2, 19 * k)]), mat, smooth=62)
MATERIALS.update(leather_tan=("#8a4f2a", 0, .52, {}), leather_brown=("#5b2f1a", 0, .50, {}), thread_cream=("#d9cdae", 0, .8, {}), gold_foil=("#c9a45a", 1, .34, {}), card_print=("#efe9da", 0, .7, {}))
def band(line, across, w, t, mat, n=8, smooth=55, taper=None):
    """A flat strap along points (s, x, z) in millimetres; across = the way its width lies at every point, w and t = its width and thickness."""
    k = curve_part(np.c_[np.asarray(line, float), np.broadcast_to(np.asarray(across, float), (len(line), 3))], False, pick(n, max(2, n * 5 // 8), max(1, n // 3), 1)); q, a = k[:, :3], k[:, 3:]; T = np.gradient(q, axis=0); T = unit(T); a = unit(a - (a * T).sum(1)[:, None] * T); u = np.cross(T, a); e = min(t * .45, 1.); S = np.array([(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]); S = rounded2(S, e, 2) if LEVEL[0] < 1 else S; size = np.ones(len(q)) if taper is None else np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(taper)), taper)
    g = q[:, None] + a[:, None] * (S[None, :, 0] * size[:, None])[..., None] + u[:, None] * S[None, :, 1, None]; g = np.concatenate([g, g[:, :1]], 1) * .001; P = quads(g)[0]; ends = [np.stack([np.broadcast_to(h[0], (len(S) - 2, 3)), h[1:-2], h[2:-1]], 1) for h in (g[0], g[-1])]; out = lambda P, c: P if (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * (P.mean(1) - c)).sum() > 0 else P[:, ::-1]
    m = np.repeat(q[:-1] + np.diff(q, axis=0) / 2, len(S), 0) * .001; m = np.r_[m, m]; return bag(Piece(out(P, m), mat, smooth=smooth), Piece(out(ends[0], (q[0] + T[0] * 5) * .001), mat), Piece(out(ends[1], (q[-1] - T[-1] * 5) * .001), mat))
def ring(w, h, r=2.2, mat="brass_bright", gap=0):
    """A ring of bent wire, w wide and h high, drawn flat (its axis points outwards)."""
    G = rect(w, h, min(w, h) * .42); return hose(np.insert(np.vstack([G, G[:1]]), 1, 0, axis=1), r * .001, mat, n=pick(16, 9, 5, 4), exact=True, up=(0, 1, 0), ends=False, smooth=60)
def stud(r=5., high=2.6, mat="brass_bright"): return turned(mm([(r * .55, -1), (r, 0), (r, high * .4), (r * .82, high * .8), (r * .4, high), (0, high)]), mat, 28, .0006)
MATERIALS.update(brass_bright=("#c49a4a", 1, .24, {}))
