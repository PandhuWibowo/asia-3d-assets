"""Wheels of the angkot, the pickup, and the buses, as spare parts: hollow tyres with a cut tread and raised letters, rims of pressed steel, wheel nuts, valves.
Every part turns around x through (0, 0, 0), and the outside of a wheel looks to +x. The makes are invented."""
from solid import *
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from ground import ss
from underbone.plan import MATERIALS, finish, folded, hexnut
from underbone.marks import raised
from underbone.wheels import ring_of
MATERIALS.update(tyre=finish("#1c1c1d", 0, .86), wheel_steel=finish("#8e9295", .45, .40), wheel_white=finish("#c4c5c0", .1, .40), hub_black=finish("#15161a", 0, .46), nut_steel=finish("#8b8d8f", 1, .40), valve_rubber=finish("#141415", 0, .7), valve_cap=finish("#3a3b3d", 0, .5), lead=finish("#8d9092", .8, .52))
OUTER = [(0, .740), (.035, .790), (.090, .858), (.220, .955), (.380, 1.), (.550, .992), (.700, .958), (.800, .912), (.880, .855), (.935, .785), (.972, .680), (.990, .480), (1, 0)]  # half a tyre: (share of the way from the rim to the road, share of half the width)
INNER = [(.925, 0), (.920, .500), (.880, .670), (.790, .785), (.620, .868), (.400, .885), (.200, .800), (.080, .670), (0, .570)]
def outwards(p):
    """A closed body whose faces look outwards."""
    return p if np.einsum("ij,ij->i", p.P[:, 0], np.cross(p.P[:, 1], p.P[:, 2])).sum() > 0 else p.over()
def sheet(path, t, fine=4):
    """The outline of a metal sheet, 2 t thick, along the line path = [(radius, x)]."""
    q = curve_part(np.c_[np.asarray(path, float), np.zeros(len(path))], False, pick(fine, 3, 1, 1))[:, :2]; d = unit(np.gradient(q, axis=0)); n = np.c_[-d[:, 1], d[:, 0]] * t; return np.vstack([q + n, (q - n)[::-1], (q + n)[:1]])
class Size:
    """R = radius, width = of the tyre, rim = radius where the tyre sits, pitches = how often the tread repeats, deep = of the grooves."""
    def __init__(s, R, width, rim, pitches, deep, ribs, words, grid): s.R, s.half, s.rim, s.pitches, s.deep, s.ribs, s.words, s.grid = R, width / 2, rim, pitches, deep, ribs, words, grid
VAN = Size(.282, .165, .1651, 58, .0072, dict(zigzag=(.0170, .0024, .0027), straight=(.0420, .0027), lug=.0021, slit=.0011), (("CAKAR NIAGA", 90, .0165), ("165 R13 C  8PR", 270, .0115), ("TUBELESS", 0, .0085), ("STEEL BELTED RADIAL", 180, .0070)), .0016)
BUS = Size(.500, .275, .2858, 74, .0140, dict(zigzag=(.0270, .0034, .0052), straight=(.0720, .0056), lug=.0036, slit=.0014), (("CAKAR LINTAS", 90, .0300), ("275/70 R22.5  148/145M", 270, .0170), ("TUBELESS", 0, .0140), ("REGROOVABLE", 180, .0120)), .0026)
def arranged(lines, box):
    """Triangles of the rectangle box = (x0, y0, x1, y1) in which every one of the lines is an edge. Lines run on over the border; what lies outside falls away."""
    x0, y0, x1, y1 = box; V, E = [], []
    for g, closed in [*lines, ([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True)]: n = len(g); k = len(V); V += [Vector((float(x) * 1000, float(y) * 1000)) for x, y in g]; E += [(k + i, k + (i + 1) % n) for i in range(n if closed else n - 1)]
    v, _, f, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); v = np.array([tuple(q) for q in v]) / 1000; f = np.array([q for q in f if len(q) == 3]); m = v[f].mean(1); f = f[(m[:, 0] > x0) & (m[:, 0] < x1) & (m[:, 1] > y0) & (m[:, 1] < y1)]; use, f = np.unique(f, return_inverse=True); v, f = v[use], f.reshape(-1, 3); e = 2e-6
    for i, q in ((0, x0), (0, x1), (1, y0), (1, y1)): v[np.abs(v[:, i] - q) < e, i] = q
    low, high = np.flatnonzero(v[:, 1] == y0), np.flatnonzero(v[:, 1] == y1)  # above and below the same places, so that one piece fits onto the next
    for i in high: v[i, 0] = v[low[np.argmin(np.abs(v[low, 0] - v[i, 0]))], 0]
    a, b = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; area_ = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; f = np.where(area_[:, None] < 0, f[:, ::-1], f); return v, f[np.abs(area_) > 1e-13]
def around_line(points, w, ends=(5, 3, 2)):
    """The outline of a line with these half widths, its ends round."""
    P = np.asarray(points, float); W = np.broadcast_to(np.asarray(w, float), (len(P),)); d = unit(np.diff(P, axis=0)); n = np.c_[-d[:, 1], d[:, 0]]; k = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]) if len(P) > 2 else np.vstack([n, n]); k = unit(k); k[1:-1] /= np.maximum((k[1:-1] * n[1:]).sum(1), .5)[:, None]; m = pick(*ends); t = np.linspace(0, np.pi, m + 1)[1:-1]
    cap = lambda c, way, r: [c + r * (np.cos(x) * np.array((-way[1], way[0])) + np.sin(x) * way) for x in t]; return np.array([*(P + k * W[:, None]), *cap(P[-1], d[-1], W[-1]), *(P - k * W[:, None])[::-1], *cap(P[0], -d[0], W[0])])
def tyre(z):
    """Two zigzag grooves and two straight ones run around it. Between them the ribs have slits, and at the shoulders the grooves run out over the edge. One pitch of one half is laid out flat, and then repeated around the wheel."""
    high, w, R = z.R - z.rim, z.half, z.R; side_ = [(z.rim + a * high, b * w) for a, b in OUTER]; full = np.array(side_ + [(r, -x) for r, x in side_[-2::-1]]); m = pick(10, 3, 2, 1); q = curve_part(np.c_[full, np.zeros(len(full))], False, m)[:, :2]; q = q[:(len(OUTER) - 1) * m + 1][::-1]; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at = 5 * m; end = far[at]; t = np.gradient(q, axis=0); t[0] = (0, 1); N = unit(np.c_[t[:, 1], -t[:, 0]]); P = 2 * np.pi * R / z.pitches; n = pick(4, 2, 2, 1)
    lay = lambda u, y, h: (lambda r, x, a: np.stack([r * np.cos(a), x, r * np.sin(a)], -1))(np.interp(u, far, q[:, 0]) + np.interp(u, far, N[:, 0]) * h, np.interp(u, far, q[:, 1]) + np.interp(u, far, N[:, 1]) * h, y / R)
    c1, wave, h1 = z.ribs["zigzag"]; c2, h2 = z.ribs["straight"]; lug, slit = z.ribs["lug"], z.ribs["slit"]; bars = [([(c2 + h2 + .0015, P * .10), (w * .80, P * .20), (end - lug * 1.6, P * .25)], (lug * .8, lug, lug * 1.35))] + ([([(c1 + h1 + wave, P * .52), (c2 - h2 + .001, P * .78)], (slit, slit)), ([(slit * 2.6, P * .30), (c1 - h1 - wave * .2, P * .42)], (slit, slit))] if LEVEL[0] < 2 else []); fields = [bar(a, b) for a, b in bars]; zig = lambda y: np.abs((y / P) % 1 - .5) * 4 - 1
    if LEVEL[0] < 3:
        steep, soft = slit * .45, .0004; lines = [(np.array([(u, -P), (u, 2 * P)]), False) for u in far[pick(3, 2, 2):at:pick(3, 2, 2)]] + [(np.array([(-.01, P * i / n), (end + .01, P * i / n)]), False) for i in range(1, n)]
        for v in ((soft, 0., -steep) if not LEVEL[0] else (0., -steep)):
            for k in (-1, 1): lines += [(np.array([(c1 + wave * zig(np.array(y * P + 1e-12)) + k * (h1 + v / .8), y * P) for y in np.arange(-1, 2.01, .5)]), False), (np.array([(c2 + k * (h2 + v), -P), (c2 + k * (h2 + v), 2 * P)]), False)]
            for a, b in bars: g = around_line(a, np.asarray(b) + v); lines += [(g + (0, j * P), True) for j in (-1, 0, 1)]
        V, T = arranged(lines, (0, 0, end, P)); u, y = V.T; g = np.minimum((np.abs(u - c1 - wave * zig(y)) - h1) * .8, np.abs(u - c2) - h2)
        for f in fields: g = np.minimum.reduce([g, *(f(u, y + j * P) for j in (-1, 0, 1))])
        deep = z.deep * (1 - ss(u, end * .80, end * .985) * .92); h = np.interp(g, (-steep, 0., soft), (-1., 0., 0.)) * deep; h -= .8 * soft * np.interp(g, (-steep, 0., soft), (0., 1., 0.)) if not LEVEL[0] else 0; one = lay(u, y, h)[T]; half_ = [one, None]; other = lay(u, y + P / 2, h) * (1, -1, 1); half_[1] = other[T][:, ::-1]; one = np.concatenate(half_)
    else:
        u = np.r_[0, [c + k * v for c, v in ((c1, h1 + wave * .4), (c2, h2)) for k in (-1, 1) for _ in (0, 1)], end * .82, end]; h = np.zeros(len(u)); h[[2, 3, 6, 7]] = -z.deep; u[[2, 6]] += .0006; u[[3, 7]] -= .0006; u = np.sort(u); a = lay(u, 0., h); b = lay(u, P, h); one = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)]); one = np.concatenate([one, (one * (1, -1, 1))[:, ::-1]])
    if np.einsum("ij,ij->i", one[:, 0], np.cross(one[:, 1], one[:, 2])).sum() < 0: one = one[:, ::-1]
    step = z.pitches; a = np.arange(step) * 2 * np.pi / step; turn_ = np.array([[(np.cos(k), 0, np.sin(k)), (0, 1, 0), (-np.sin(k), 0, np.cos(k))] for k in a]); tread = np.concatenate([one @ M for M in turn_]); seg_ = step * (n if not LEVEL[0] else 1); k = np.arange(seg_ + 1) % seg_ * 2 * np.pi / seg_; C = np.stack([np.cos(k), np.sin(k)], 1)
    fine = [(.075, .013, .0011), (.125, .005, .0006), (.590, .006, .0007), (.625, .006, .0007)][:pick(4, 1)] if LEVEL[0] < 2 else []; wall = q[at:].copy(); back = np.sort(np.r_[(wall[:, 0] - z.rim) / high, [c + k for c, b, _ in fine for k in (-b - .003, -b, b, b + .003)]])[::-1]; wall = np.c_[z.rim + back * high, np.interp(z.rim + back * high, wall[::-1, 0], wall[::-1, 1]) + sum((v * np.interp(np.abs(back - c), (b, b + .0029), (1, 0)) for c, b, v in fine), np.zeros(len(back)))];  # rings on the side wall
    inner = np.array([(z.rim + a * high, b * w) for a, b in INNER]); inner = curve_part(np.c_[np.vstack([inner[::-1], inner[1:] * (1, -1)]), np.zeros(2 * len(inner) - 1)], False, pick(4, 1, 1, 1))[:, :2]
    line = np.vstack([wall, inner, wall[::-1] * (1, -1)]); G = np.stack([line[:, None, 0] * C[None, :, 0], np.broadcast_to(line[:, 1:], (len(line), len(C))), line[:, None, 0] * C[None, :, 1]], -1); H = G[1:-1] if n == 2 and LEVEL[0] else G; body = np.concatenate([np.stack([H[:-1, :-1], H[1:, :-1], H[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([H[:-1, :-1], H[1:, 1:], H[:-1, 1:]], 2).reshape(-1, 3, 3)]); body = body if np.einsum("ij,ij->i", body[:, 0], np.cross(body[:, 1], body[:, 2])).sum() > 0 else body[:, ::-1]; 
    if n == 2 and LEVEL[0]:  # the side wall has half as many edges as the tread: its first row takes in the places between
        c = (np.arange(step) + .5) * 2 * np.pi / step; M = np.stack([wall[0, 0] * np.cos(c), np.full(step, wall[0, 1]), wall[0, 0] * np.sin(c)], 1)
        for sign, i, j in ((1, 0, 1), (-1, -1, -2)):
            a, b, mid = G[i], G[j], M * (1, sign, 1); more = np.concatenate([np.stack([a[:-1], b[:-1], mid], 1), np.stack([mid, b[:-1], b[1:]], 1), np.stack([mid, b[1:], a[1:]], 1)]); g = np.cross(more[:, 1] - more[:, 0], more[:, 2] - more[:, 0]); body = np.concatenate([body, more if (g[:, 1] * sign).sum() > 0 else more[:, ::-1]])
    out = [Piece(np.concatenate([tread, body]), "tyre", smooth=36)]
    for side in (1, -1) if not LEVEL[0] else (1,) if LEVEL[0] == 1 else ():
        for words, at_, tall in z.words[:4 if not LEVEL[0] else 2]: out.append(ring_of(raised(words, tall, z.deep * .17, "tyre", 0, pick(2, 1)), z.rim + high * .300, at_, lambda r: np.interp(r, wall[::-1, 0], wall[::-1, 1]), side))
    return bag(*out)
def barrel(z, half, deep, mat, t=.0017):
    """The well of the rim between its two flanges. half = half the width between them, deep = how far its floor lies below the seat of the tyre."""
    r = z.rim; k = deep / .0195; path = [(r + .0165 * k ** .3, half + .0100), (r + .0172 * k ** .3, half + .0062), (r + .0120, half + .0016), (r + .0020, half), (r - .0006, half - .0045), (r - .0026, half - .024 * k), (r - deep * .9, half - .036 * k), (r - deep, half - .047 * k), (r - deep, half - .078 * k), (r - deep * .9, half - .086 * k), (r - .0030, half - .100 * k), (r - .0006, -half + .0045), (r + .0020, -half), (r + .0120, -half - .0016), (r + .0172 * k ** .3, -half - .0062), (r + .0165 * k ** .3, -half - .0100)]
    return outwards(turned(sheet(path, t, 2), mat, pick(220, 170, 72, 40), 0, smooth=42))
def disc(path, t, holes, mat, lip=.0022):
    """The pressed middle of the rim. holes = (how many, how far out, half their length around, their radius); lip = how far their edges bend inwards."""
    n, far, long, r = holes; q = curve_part(np.c_[np.asarray(path, float), np.zeros(len(path))], False, pick(6, 2, 2, 1))[:, :2]; at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = unit(np.gradient(q, at, axis=0)); N = np.c_[-k[:, 1], k[:, 0]]; N *= np.sign(N[len(N) // 2, 1]); u0 = at[np.argmax(q[:, 0] >= far)]; Y = 2 * np.pi / n * far
    if LEVEL[0] > 1:
        body = outwards(turned(sheet(path, t, 2), mat, pick(0, 0, 60, 32), 0, smooth=42)); x = np.interp(far, q[:, 0], q[:, 1]); dark = [plate([(lambda a: np.c_[np.sign(np.cos(a)) * long + r * np.cos(a), far + r * np.sin(a)])(np.linspace(0, 2 * np.pi, 9)[:-1] + .01)], x + t, x + t + .0012, "hub_black", 0).turn(360 / n * i) for i in range(n)]; return bag(body, *dark)
    m = pick(14, 6); slot = lambda v: around_line([(u0, Y / 2 - long), (u0, Y / 2 + long)], r + v, (12, 7)); lines = [(np.array([(u, -Y), (u, 2 * Y)]), False) for u in at[1:-1]] + [(np.array([(-.01, Y * i / m), (at[-1] + .01, Y * i / m)]), False) for i in range(1, m)] + [(slot(v), True) for v in pick((0., .0012, .0028, .0050), (0., .0030))]; V, T = arranged(lines, (0, 0, at[-1], Y)); u, y = V.T; d = np.hypot(np.maximum(np.abs(y - Y / 2) - long, 0), u - u0) - r; c = V[T].mean(1); T = T[poly(slot(0.))(c[:, 0], c[:, 1]) > 0]; bend = -lip * np.exp(-np.maximum(d, 0) / .0018)
    lay = lambda h: (lambda c, x, a: np.stack([c * np.cos(a), x, c * np.sin(a)], -1))(np.interp(u, at, q[:, 0]) + np.interp(u, at, N[:, 0]) * h, np.interp(u, at, q[:, 1]) + np.interp(u, at, N[:, 1]) * h, y / far); A, B = lay(bend + t), lay(bend - t); g = np.cross(A[T[:, 1]] - A[T[:, 0]], A[T[:, 2]] - A[T[:, 0]])[:, 1].sum(); T = T if g > 0 else T[:, ::-1]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, first, count = np.unique(np.sort(E, 1), axis=0, return_index=True, return_counts=True); E = E[first[count == 1]]; E = E[~((y[E] == 0).all(1) | (y[E] == Y).all(1))]
    one = np.concatenate([A[T], B[T][:, ::-1], np.stack([A[E[:, 1]], A[E[:, 0]], B[E[:, 0]]], 1), np.stack([A[E[:, 1]], B[E[:, 0]], B[E[:, 1]]], 1)]); return Piece(np.concatenate([one @ np.array([(math.cos(k), 0, math.sin(k)), (0, 1, 0), (-math.sin(k), 0, math.cos(k))]) for k in np.arange(n) * 2 * np.pi / n]), mat, smooth=40)
def nuts(n, far, x, across, high, mat="nut_steel"):
    """Wheel nuts with a cone below and a round end."""
    k = across / 2; one = bag(turned([(k * 1.18, 0), (k * 1.20, high * .10), (k * .98, high * .22)], mat, 28, .0004), hexnut((0, high * .16, 0), (0, 1, 0), across, high * .60, mat), turned([(k * .86, high * .70), (k * .80, high * .86), (k * .52, high * .97), (0, high)], mat, 26, .0006)); return bag(*(one.move(math.cos(a) * far, x, math.sin(a) * far) for a in np.radians(np.arange(n) * 360 / n + 90)))
def valve(o, axis, k=1.): return bag(turned([(.0078 * k, -.002), (.0074 * k, .004), (.0052 * k, .009), (.0046 * k, .026 * k)], "valve_rubber", 24, .0004), turned([(.0038 * k, .024 * k), (.0050 * k, .0255 * k), (.0050 * k, .0350 * k), (.0040 * k, .0368 * k), (0, .0370 * k)], "valve_cap", 22, .0004)).aim(o, axis)
def weight(z, half, at, wide, mat="lead"):
    """The piece of lead that balances the wheel, clipped onto the flange."""
    a = np.radians(np.linspace(at - wide, at + wide, 9)); r = z.rim + .0105; return hose([(math.cos(q) * r, half + .0062, math.sin(q) * r) for q in a], .0040, mat, 10, 2, section=rounded2([(-1, -1.5), (1, -1.5), (1, 1.5), (-1, 1.5)], .5, 3))
# ---------------------------------------------------------------- the wheels: [(name, on which other part, surface, where its origin is)]
O = np.zeros(3)
def van_rim():
    r = VAN.rim - .0195 - .0035; path = [(.0305, .0340), (.0560, .0340), (.0660, .0352), (.0820, .0445), (.0960, .0470), (.1060, .0415), (.1200, .0265), (.1330, .0170), (r - .0015, .0125), (r, .0060), (r, -.0060)]
    return bag(barrel(VAN, .0625, .0195, "wheel_steel"), disc(path, .0018, (10, .1135, .0055, .0090), "wheel_steel"), valve((0, .0400, -.1530), (0, .80, .60)), weight(VAN, .0625, 203, 6) if LEVEL[0] < 2 else [])
def van_nuts(): return bag(nuts(4, .0500, .0358, .0190, .0190), outwards(turned([(.0, .0300), (.0320, .0300), (.0352, .0362), (.0352, .0440), (.0318, .0492), (.0200, .0524), (0, .0530)], "hub_black", 60, .0012)))
def angkot_wheel(): return [("wheel", None, van_rim(), O), ("tyre", "wheel", tyre(VAN), O), ("nuts", "wheel", van_nuts(), O)]
def angkot_tyre(): return [("tyre", None, tyre(VAN), O)]
def bus_rim(side=1, inset=0.):
    """side = 1: the middle bulges outwards, as on a front axle; -1: the same rim the other way round. inset = how much further in the middle lies."""
    r = BUS.rim - .0270 - .0075; path = [(.1405, .1420), (.1950, .1420), (.2060, .1405), (.2200, .1290), (.2330, .1060), (.2440, .0860), (r - .0010, .0720), (r, .0600), (r, .0300)]; path = [(a, x - inset) for a, x in path]; p = bag(barrel(BUS, .1048, .0270, "wheel_white", .0026), disc(path, .0050, (10, .2255, .0040, .0230), "wheel_white", .004), valve((0, .0800, -.2480), (0, .93, .36), 1.25)); return p if side > 0 else p.turn(180, (0, 0, 1))
def bus_nuts(x, cap): return bag(nuts(10, .1675, x, .0330, .0300), cap)
def bus_hub(x):
    """The hub that comes through the middle of the front wheel, with its cap and eight screws."""
    return bag(outwards(turned([(0, x - .050), (.1385, x - .050), (.1385, x + .004), (.1180, x + .012), (.0980, x + .040), (.0940, x + .058), (0, x + .058)], "hub_black", 84, .002)), outwards(turned([(0, x + .056), (.0860, x + .056), (.0860, x + .064), (.0560, x + .072), (.0480, x + .096), (0, x + .100)], "nut_steel", 72, .002)), *(hexnut((math.cos(a) * .0720, x + .0665, math.sin(a) * .0720), (0, 1, .0), .0130, .0070, "nut_steel") for a in np.radians(np.arange(8) * 45 + 22.5)))
def bus_wheel_front(): return [("wheel", None, bus_rim(1, .0560), O), ("tyre", "wheel", tyre(BUS), O), ("nuts", "wheel", bus_nuts(.0910, bus_hub(.0910)), O)]
def bus_tyre(): return [("tyre", None, tyre(BUS), O)]
GAP = .330  # from the middle of one tyre of a pair to the middle of the other
def bus_wheel_rear():
    """Two wheels side by side, their middles back to back: the outer one is hollow."""
    face = -GAP / 2 + .0050; hub = bag(outwards(turned([(0, face - .030), (.1385, face - .030), (.1385, face + .062), (.1290, face + .070), (.1120, face + .078), (.1060, face + .118), (0, face + .124)], "hub_black", 84, .002)), *(hexnut((math.cos(a) * .0900, face + .1190, math.sin(a) * .0900), (0, 1, 0), .0170, .0090, "nut_steel") for a in np.radians(np.arange(10) * 36)))
    t = tyre(BUS); return [("wheel", None, bus_rim(-1), O), ("tyre", "wheel", t, O), ("wheel_inner", "wheel", bus_rim(1).move(0, -GAP, 0), O - (0, GAP, 0)), ("tyre_inner", "wheel_inner", t.move(0, -GAP, 0), O - (0, GAP, 0)), ("nuts", "wheel", bus_nuts(-.1370, hub), O)]
