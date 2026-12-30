"""Cast wheels of the luxury MPV and the electric SUV, as spare parts. The tyres come from roadwheel.py.
Every wheel turns around x through (0, 0, 0), and its outside looks to +x. Designs and makes are invented."""
from roadwheel import *
from underbone.plan import cyl
MATERIALS.update(alloy_dark=finish("#3b3d40", .75, .36), alloy_cut=finish("#c6c9cc", .95, .20), alloy_grey=finish("#74777b", .85, .34), fin_black=finish("#191a1c", .1, .42), cap_black=finish("#101113", 0, .22), cap_ring=finish("#cfd2d5", 1, .14))
MPV = Size(.370, .255, .2540, 70, .0074, dict(zigzag=(.0190, .0014, .0040), straight=(.0560, .0044), lug=.0017, slit=.0008), (("CAKAR SENYAP", 90, .0190), ("255/45 R20  105W", 270, .0110), ("TUBELESS", 0, .0080), ("OUTSIDE", 180, .0075)), .0020)
SUV = Size(.358, .235, .2286, 68, .0074, dict(zigzag=(.0180, .0014, .0038), straight=(.0520, .0042), lug=.0017, slit=.0008), (("CAKAR LISTRIK", 90, .0200), ("235/55 R18  104V", 270, .0115), ("TUBELESS", 0, .0085), ("OUTSIDE", 180, .0078)), .0020)
class Cast:
    """A cast wheel. n = how often its pattern repeats; arm = one arm of a pair, as rows (outwards, away from the middle of the pattern, half its width); face, back = where front and back of the arms lie, as rows (outwards, x)."""
    def __init__(w, z, half, n, arm, face, back, deep=.0180, hub=.0700, seat=.0440, start=90.):
        w.z, w.half, w.n, w.deep, w.hub, w.seat, w.start = z, half, n, deep, hub, seat, math.radians(start); w.arm, w.face, w.back = (np.asarray(a, float) for a in (arm, face, back)); q = path3(w.arm, 10); w.line = q[np.argsort(q[:, 0])]
    def at(w, table, o, i=1): return np.interp(o, table[:, 0], table[:, i])
    def front(w, o): q = curve_part(np.c_[w.face, np.zeros(len(w.face))], False, 8)[:, :2]; return np.interp(o, q[:, 0], q[:, 1])
    def centre(w):
        """Arms and hub in one casting, with holes for the nuts and for the cap."""
        z, h = w.z, w.half; k = w.deep / .0195; end = lambda x: np.interp(x, [h - .047 * k, h - .036 * k, h - .024 * k, h - .0045], [z.rim - w.deep, z.rim - w.deep * .9, z.rim - .0026, z.rim - .0006]) + .0004; line = bar(w.line[:, :2], w.line[:, 2]); top = max(w.face[:, 1]); low = min(w.back[:, 1])
        def arms(s, x, y): o, a = folded(s, y, w.n, w.start); d = line(o, np.abs(a)); f, b = w.front(o), np.interp(o, w.back[:, 0], w.back[:, 1]); return rim(rim(d, np.maximum(x - f, b - x), .0022), o - end(x), 0)
        R = z.rim; body = join(.0090, Field(arms, (-R, low, -R), (R, top, R)), cyl((0, 0), w.hub, low + .004, w.seat, .003), cyl((0, 0), .0420, low + .004, w.seat + .0085, .003)); holes = [cyl((math.cos(a) * .0570, math.sin(a) * .0570), .0128, w.seat - .0060, .2, .0005) for a in w.bolts()] + [cyl((0, 0), .0318, w.seat - .004, .2, .0005)]
        return solid(cut(.0010, body, *holes), pick(.0018, .0026, .0040, .0060), "alloy_dark", pick(110000, 9000, 2600, 700), 36, crisp=True)
    def bolts(w): return np.radians(np.arange(5) * 72 + 90 + (180 / w.n if w.n == 5 else 0))
    def polished(w, mat="alloy_cut", inset=.0017, start=.074):
        """The front of the arms, turned on a lathe after the wheel was painted."""
        out = []; proud = pick(.0004, .0011, .0020, .0028); o = np.linspace(start, w.z.rim - .0095, pick(34, 12, 6, 4)); c, b = np.interp(o, w.line[:, 0], w.line[:, 1]), np.interp(o, w.line[:, 0], w.line[:, 2]) - inset; t = unit(np.c_[np.ones(len(o)), np.gradient(c, o)]); m = np.c_[-t[:, 1], t[:, 0]]; P = np.c_[o, c]; f = lambda q: w.front(q[:, 0]) + proud
        for sign in (1, -1):
            A, B = (P + m * b[:, None]) * (1, sign), (P - m * b[:, None]) * (1, sign); X = [np.c_[q[:, 0], f(q), q[:, 1]] for q in (A, B)]; D = [x - (0, proud + .0010, 0) for x in X]; quad = lambda a, b: np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)]); T = quad(*X); up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1].sum() > 0; sides = [quad(D[0], X[0]), quad(X[1], D[1])]; P3 = np.concatenate([T, *sides]); out.append(Piece(P3 if up else P3[:, ::-1], mat, smooth=30))
        return bag(*out).turn(-math.degrees(w.start), (0, 1, 0)).ring(w.n)
    def cap(w, mark=True):
        x = w.seat + .0015; out = [outwards(turned([(0, x - .004), (.0300, x - .004), (.0305, x + .0030), (.0285, x + .0052), (.0150, x + .0066), (0, x + .0070)], "cap_black", pick(64, 40, 20, 12), .0008)), outwards(turned([(.0268, x + .0040), (.0290, x + .0040), (.0290, x + .0060), (.0268, x + .0064)], "cap_ring", pick(64, 40, 20, 12), .0004))]
        if mark and LEVEL[0] < 2: out += [plate([rounded2(np.array([(-.0125, -.0012 + d), (.0125, -.0012 + d), (.0090, .0016 + d), (-.0090, .0016 + d)]), .0005, 3)], x + .0055, x + .0074, "cap_ring", .0002) for d in (-.0055, 0, .0055)]
        return bag(*out)
    def lugs(w):
        k = w.seat - .0060; one = bag(turned([(.0098, 0), (.0102, .0030), (.0086, .0050)], "nut_steel", 28, .0004), hexnut((0, .0042, 0), (0, 1, 0), .0170, .0130, "nut_steel"), turned([(.0080, .0168), (.0074, .0186), (.0040, .0198), (0, .0200)], "nut_steel", 24, .0005)); return bag(*(one.move(math.cos(a) * .0570, k, math.sin(a) * .0570) for a in w.bolts()))
    def whole(w, extra=lambda: []): z = w.z; a = math.radians(270 + (180 / w.n if w.n == 10 else 0)); r = z.rim - .0125; return bag(barrel(z, w.half, w.deep, "alloy_dark", .0026), w.centre(), w.polished(), valve((math.cos(a) * r, w.half - .020, math.sin(a) * r), (-math.cos(a) * .55, .83, -math.sin(a) * .55)), weight(z, w.half, 203, 5) if LEVEL[0] < 2 else [], *extra())
MPV_CAST = Cast(MPV, .0958, 10, [(.050, .0085, .0080), (.095, .0125, .0066), (.150, .0200, .0060), (.205, .0350, .0068), (.254, .0520, .0100)], [(0, .0500), (.055, .0520), (.110, .0640), (.180, .0790), (.226, .0850), (.260, .0855)], [(0, .0100), (.07, .0180), (.150, .0420), (.226, .0560), (.260, .0540)])
SUV_CAST = Cast(SUV, .0884, 5, [(.046, .0150, .0100), (.090, .0190, .0118), (.130, .0235, .0125), (.180, .0390, .0150), (.229, .0560, .0200)], [(0, .0500), (.055, .0530), (.110, .0650), (.170, .0745), (.205, .0780), (.235, .0785)], [(0, .0100), (.07, .0180), (.140, .0380), (.205, .0500), (.235, .0480)])
def fins():
    """Between two pairs of blades of the SUV: eight dark bars that lead the air past the wheel. They end inside the blades."""
    w = SUV_CAST; out = []
    for i in range(8):
        o = .0890 + .0166 * i; wide = lambda q: np.interp(q, [.060, .084, .117, .168, .218], [.0270, .0380, .0566, .0743, .0890]); x = float(w.front(np.array([o]))[0]) - .0100; bow = .0035; a = np.linspace(-1, 1, pick(9, 5, 3, 2)); mid = o + bow * (1 - a * a); line = lambda d: np.c_[(mid + d), a * wide(o + d)]; loop = np.vstack([line(.0034), line(-.0034)[::-1]]); out.append(plate([loop], x - .0115, x, "fin_black", pick(.0012, .0010, 0, 0)))
    return bag(*out).turn(-math.degrees(w.start) - 36, (0, 1, 0)).ring(5)
def mpv_wheel(): return [("wheel", None, MPV_CAST.whole(), O), ("tyre", "wheel", tyre(MPV), O), ("nuts", "wheel", MPV_CAST.lugs(), O), ("cap", "wheel", MPV_CAST.cap(), O)]
def suv_wheel(): return [("wheel", None, SUV_CAST.whole(lambda: [fins()]), O), ("tyre", "wheel", tyre(SUV), O), ("nuts", "wheel", SUV_CAST.lugs(), O), ("cap", "wheel", SUV_CAST.cap(), O)]
