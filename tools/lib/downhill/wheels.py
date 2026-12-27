"""Wheels of the downhill bike: knobbly tyre, rim, 32 crossed spokes, hubs, and brake discs. Every part turns around x through (0, 0, 0)."""
from solid import *
RIM, SEATED = .2755, .2985  # where the spokes end, and where the tyre leaves the rim
def around(P):
    """Angle around the axle, without a jump inside a triangle."""
    a = np.arctan2(P[..., 2], P[..., 0]); return a[:, :1] + (a - a[:, :1] + np.pi) % (2 * np.pi) - np.pi
def strip(r0, r1):
    """Texture coordinates of a printed ring: once around, readable from both sides, tops of the letters outwards."""
    def f(P, N): side = np.sign(P[..., 1].mean(1))[:, None]; return np.stack([around(P) * side / (2 * np.pi) - .25 * side, (np.hypot(P[..., 0], P[..., 2]) - r0) / (r1 - r0)], -1)
    return f
PRINT = (.3040, .3262)
CARCASS = np.array([(.0145, .2978), (.0172, .3002), (.0188, .3012), (.0196, .3022), (.0214, .3040), (.0262, .3115), (.0286, .3185), (.0296, .3262), (.0290, .3320), (.0266, .3375), (.0222, .3418), (.0160, .3447), (.0085, .3462), (0, .3467)])
def _profile():
    q = curve_part(np.c_[CARCASS, np.zeros(len(CARCASS))], False, 6)[:, :2]; q[-1] = CARCASS[-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return q, s[-1] - s
def _knob(w, l, h, cut_=0, ramp=.0010, lean=.0009, soft=.0006, long=False):
    """One block of the tread: s = along the tyre, x = across, z = height. cut_ = groove across it; long = groove along it."""
    if long: return _knob(l, w, h, cut_, 0, lean, soft).to((0, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1))
    a = l / 2; g = .00055
    if LEVEL[0] >= 2: P1 = np.array([(-a - lean, -.0010), (-a, h - ramp), (a, h), (a + lean, -.0010)]); soft = 0
    elif LEVEL[0] == 1: P1 = np.array([(-a - lean, -.0010), (-a, h - ramp * .8), (a, h), (a + lean, -.0010)])
    else: P1 = np.array([(-a - lean, -.0010), (-a, h - ramp - soft), (-a + soft * .3, h - ramp - soft * .3), (-a + soft, h - ramp * .8)] + ([(-g - .0002, h - ramp * .3), (-g, h - ramp * .3 - .0003), (-g, h - cut_), (g, h - cut_), (g, h - ramp * .3 - .0003), (g + .0002, h - ramp * .3)] if cut_ else []) + [(a - soft, h), (a - soft * .3, h - soft * .3), (a, h - soft), (a + lean, -.0010)])
    half = lambda z: w / 2 + lean * (1 - np.clip(z, 0, h) / h); P2 = P1.copy(); P2[:, 1] = np.minimum(P2[:, 1], h - ramp - soft) if soft else P2[:, 1]; rows = []
    line = [(P2, 1, 0), (P1, 1, soft)] if soft else [(P1, 1, 0)]; line = line + [(p, -k, i) for p, k, i in line[::-1]]
    for p, k, inset in line: rows.append(np.stack([p[:, 0], k * (half(p[:, 1]) - inset), p[:, 1]], 1))
    P, _ = quads(np.stack(rows)); _, T = filled([P2 if area(P2) > 0 else P2[::-1]]); q = P2 if area(P2) > 0 else P2[::-1]; end = lambda k: np.stack([q[:, 0], k * half(q[:, 1]), q[:, 1]], 1)[T]; A, B = end(1), end(-1); out = np.concatenate([P, A, B[:, ::-1]]); c = np.array((0, 0, h * .4)); m = np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0]); side = dot(m[:len(P)], P.mean(1) - c).sum()
    if side < 0: out[:len(P)] = out[:len(P), ::-1]
    if np.cross(A[0, 1] - A[0, 0], A[0, 2] - A[0, 0])[1] < 0: out[len(P):] = out[len(P):, ::-1]
    return Piece(out, "tyre", smooth=32)
def tyre():
    q, reach = _profile(); full = np.vstack([q * (1, 1), (q * (-1, 1))[-2::-1]]); lines = np.column_stack([full[:, 1], full[:, 0]]); n = pick(180, 96, 56, 28); step = pick(1, 2, 4, 7); keep = np.unique(np.r_[np.arange(0, len(q), step), len(q) - 1]); half_ = q[keep]; full = np.vstack([half_, (half_ * (-1, 1))[-2::-1]])
    body = turned([(r, x) for x, r in full[::-1]], "tyre", n, 0, smooth=60); r = np.hypot(body.P[..., 0], body.P[..., 2]).mean(1); side = np.abs(body.P[..., 1].mean(1)) > .018; on = side & (r > PRINT[0]) & (r < PRINT[1]); body.M[on] = number("tyre_print"); U = strip(*PRINT)(body.P, body.N); body.U[on] = U[on]; out = [body]
    if LEVEL[0] == 0:
        for r0, x0, a in ((.3006, .0181, .0005), (.3031, .0205, .0004), (.3270, .02965, .0004), (.3285, .0295, .0004)): out += [turned([(r0 - a, x0 - a * .4), (r0 - a * .3, x0 + a * .8), (r0 + a * .3, x0 + a * .8), (r0 + a, x0 - a * .4)], "tyre", n, 0, smooth=70).both()]
        t = np.linspace(0, 2 * np.pi, 361)[:-1]; ribs = [np.stack([np.array((math.cos(a) * r1, x1, math.sin(a) * r1)) for r1, x1 in ((.3292, .02945), (.3318, .0290))]) for a in t]
    def place(y, f, w, l, h, yaw=0, **k):
        """y = metres from the middle over the tread, f = place in the pitch."""
        x = np.interp(y, reach[::-1], q[::-1, 0]); r = np.interp(y, reach[::-1], q[::-1, 1]); e = .002; d = np.array((np.interp(y + e, reach[::-1], q[::-1, 0]) - np.interp(y - e, reach[::-1], q[::-1, 0]), np.interp(y + e, reach[::-1], q[::-1, 1]) - np.interp(y - e, reach[::-1], q[::-1, 1]))); d = d / np.linalg.norm(d); normal = np.array((-d[1], d[0])); p = _knob(w, l, h, **k).turn(yaw, (0, 0, 1)); return p.to((0, x, r), (1, 0, 0), (0, d[0], d[1]), (0, normal[0], normal[1])).turn(-360 / PITCHES * f, (0, 1, 0))
    PITCHES = pick(36, 36, 36, 18); cutc = .0030; unit_ = [place(.0076, .00, .0112, .0118, .0072, 4, cut_=cutc), place(.0132, .50, .0124, .0104, .0073, -3, cut_=cutc), place(.0215, .23, .0088, .0125, .0076, 16, cut_=.0026), place(.0222, .74, .0082, .0112, .0074, -14), place(.0312, .02, .0100, .0158, .0088, 0, cut_=.0036, long=True), place(.0318, .52, .0096, .0136, .0084, 0, cut_=.0034)]; unit_ = unit_ if LEVEL[0] < 3 else [place(.0100, 0, .0150, .0190, .0072), place(.0218, .5, .0090, .0200, .0074), place(.0315, .2, .0100, .0190, .0084)]; one = bag(*unit_); other = one.mirror().turn(-360 / PITCHES * .10)
    return bag(*out, bag(one, other).ring(PITCHES))
def rim():
    w = [(.2990, .0150), (.2996, .0160), (.2992, .0169), (.2978, .0174), (.2770, .0128), (.2757, .0100), (.2752, .0060), (.2751, 0)]; line = w + [(r, -x) for r, x in w[-2::-1]]; n = pick(180, 96, 56, 28); body = turned(line[::-1], "rim_black", n, .0006, smooth=30); inner = turned([(.2990, -.0150), (.2930, -.0140), (.2900, -.0100), (.2900, .0100), (.2930, .0140), (.2990, .0150)], "rim_black", n, 0); inner = inner.over(); r = np.hypot(body.P[..., 0], body.P[..., 2]).mean(1); on = (np.abs(body.P[..., 1].mean(1)) > .0127) & (r < .2979) & (r > .2766); body.M[on] = number("rim_label"); body.U[on] = strip(.2770, .2978)(body.P, body.N)[on]
    valve = bag(turned([(.0042, 0), (.0042, .004), (.0030, .0045), (.0030, .0290), (.0026, .0295), (.0026, .0380), (.0016, .0385), (.0016, .0420), (0, .0420)], "steel", 24, .0002), turned([(.0031, .001), (.0062, .001), (.0062, .0036), (.0031, .0044)], "bolt", 24, .0004)).aim((0, 0, -RIM), (0, 0, 1)); return bag(body, inner, valve)
def spokes(xl, xr, rl=.0290, rr=.0290):
    """Three times crossed, 16 on either side: xl and xr = where the flanges stand."""
    out = []
    for x, r, first in ((xl, rl, 0), (xr, rr, 11.25)):
        for i in range(16):
            lead = i % 2; a = math.radians(i * 22.5 + first); b = a + math.radians(67.5 if not lead else -67.5); out_ = .0021 * (1 if lead else -1) * np.sign(x); hub = np.array((math.cos(a) * r, x + out_, math.sin(a) * r)); e = np.array((math.cos(b) * (RIM + .002), .0022 * np.sign(x), math.sin(b) * (RIM + .002))); d = unit(e - hub); L = np.linalg.norm(e - hub); bow = np.array((0, -out_ * .9, 0)); mid = hub + d * L * .30 + bow * .35; c = hub + d * .0028 + (0, 0, 0)
            q = [hub - (0, out_ * 1.9, 0), hub - (0, out_ * .35, 0), c, mid, e - d * .010] if LEVEL[0] < 2 else [hub, e - d * .008]; out.append(hose(q, [.00105, .00105, .00100, .00092, .00095][:len(q)] if LEVEL[0] < 2 else .001, "spoke", pick(8, 6, 4, 3), pick(3, 2, 1, 1), ends=False))
            if LEVEL[0] == 1: out += [turned([(0, -.0012), (.0021, 0), (.0010, .0008)], "spoke", 6, 0, least=6).aim(hub - (0, out_ * 1.7, 0), (0, np.sign(out_), 0)), turned([(.0019, -.0140), (.0021, -.0020), (.0033, .0010)], "nipple", 6, 0, least=6).aim(e, d)]
            if LEVEL[0] == 0: out += [turned([(0, -.0012), (.0018, -.0010), (.0021, 0), (.0010, .0008)], "spoke", 10, 0).aim(hub - (0, out_ * 1.7, 0), (0, np.sign(out_), 0)), turned([(.0019, -.0140), (.0021, -.0137), (.0021, -.0020), (.0033, -.0005), (.0033, .0010)], "nipple", 8, .0002).aim(e, d)]
    return bag(*out)
def _flange(x, r, inner, t=.0034):
    holes = [ring2(.0014, 10, (math.cos(a) * (r - .0032), math.sin(a) * (r - .0032))) for a in np.radians(np.arange(16) * 22.5 + (0 if x > 0 else 11.25))] if LEVEL[0] < 2 else []; return plate([ring2(r, 96), ring2(inner, 72), *holes], x - t / 2, x + t / 2, "hub", pick(.0006, 0))
def _hub(xl, xr, waist, line):
    a, b = min(xl, xr), max(xl, xr); return [_flange(xl, .0322, waist + .001), _flange(xr, .0322, waist + .001), turned(line, "hub", 72, .0008)]
def disc(size):
    """Brake disc: a ring of slanted windows on six swept arms, screwed to the hub. size = radius."""
    k, m = 36, 6; t = np.linspace(0, 2 * np.pi, seg(432, 72), endpoint=False); wave = size - .0010 + .0010 * np.cos(t * 18); outline = wave[:, None] * np.c_[np.cos(t), np.sin(t)]; pol = lambda r, a: (r * math.cos(a), r * math.sin(a)); r1, r2 = size - .0124, size - .0026; loops = [outline, ring2(.0175, 64)]
    for i in range(k):
        a = 2 * math.pi * i / k; w, tilt = .062, .045 if i % 2 else -.012
        if LEVEL[0] < 3: loops.append(rounded2([pol(r1, a - w), pol(r1, a + w * .75), pol(r2, a + w * .75 + tilt), pol(r2, a - w + tilt)], .0013, pick(4, 2)))
    r3, r4, turn_ = .0345, size - .0156, -.62
    for i in range(m):
        a = 2 * math.pi * i / m; f = lambda r, s: a + s + turn_ * (r - r3) / (r4 - r3); lo, hi = [.17 + .030 * (1 - x) for x in (0, 1)], None; half_ = lambda r: math.pi / m - .0042 / r; long, over, under = pick((21, 36, 15), (7, 7, 5))
        path = [pol(r, f(r, half_(r))) for r in np.linspace(r3 + .002, r4, long)]; back = [pol(r, f(r, -half_(r))) for r in np.linspace(r4, r3 + .002, long)]; top = [pol(r4, x) for x in np.linspace(f(r4, half_(r4)), f(r4, -half_(r4)), over)[1:-1]]; bottom = [pol(r3, x) for x in np.linspace(f(r3, -half_(r3)), f(r3, half_(r3)), under)[1:-1]]; g = np.array(path + top + back + bottom); corner = np.zeros(len(g)); corner[[0, long - 1, long + over - 2, 2 * long + over - 3]] = .0012; loops.append(g if LEVEL[0] else rounded2(g, corner, 8))
    ring_ = plate(loops, -.0009, .0009, "disc", pick(.00022, 0)); pads = [screw((math.cos(a) * .0220, .0009, math.sin(a) * .0220), (0, 1, 0), .0078, .0022, "bolt", .5, style="dome") for a in np.radians(np.arange(6) * 60 + 30)]; return bag(ring_, plate([ring2(.0262, 72), ring2(.0172, 48)], -.0030, -.0009, "hub", .0003), *pads)
FLOTOR, RLOTOR = .0425, .0560  # brake discs, left of the middle
def front():
    out = _hub(.0290, -.0330, .0165, [(.0100, -.0545), (.0140, -.0545), (.0150, -.0520), (.0150, -.0420), (.0195, -.0400), (.0205, -.0350), (.0205, -.0310), (.0172, -.0270), (.0150, -.0120), (.0150, .0120), (.0172, .0230), (.0205, .0270), (.0205, .0330), (.0180, .0355), (.0180, FLOTOR - .0032), (.0150, FLOTOR), (.0150, .0520), (.0140, .0545), (.0100, .0545)]); return bag(*out, disc(.1015).move(0, FLOTOR, 0), spokes(.0290, -.0330))
def rear():
    out = _hub(.0400, -.0215, .0165, [(.0065, -.0750), (.0105, -.0750), (.0120, -.0735), (.0120, -.0700), (.0172, -.0690), (.0172, -.0290), (.0200, -.0270), (.0212, -.0200), (.0180, -.0160), (.0155, -.0060), (.0155, .0200), (.0180, .0330), (.0212, .0380), (.0212, .0440), (.0190, .0475), (.0190, RLOTOR - .0032), (.0150, RLOTOR), (.0150, .0700), (.0120, .0735), (.0105, .0750), (.0065, .0750)]); return bag(*out, disc(.1015).move(0, RLOTOR, 0), spokes(.0400, -.0215))
