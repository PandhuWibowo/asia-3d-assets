"""Drivetrain of the downhill bike: cranks, chainring, chain with every link, cassette, derailleur and its hanger, chain guide, and pedals. The chain runs on the right side, x < 0."""
from solid import *
from downhill.frame import BB, RW, across, wide
PITCH, RINGX, COGX, ARM, LEAN = .0127, -.0555, -.0690, .165, -4.6  # length of a link, where the chainring and the smallest sprocket sit, crank length and angle
COGS, GEAR = (11, 12, 13, 14, 15, 17, 19, 21, 23, 25), 4
HANG = RW + (.003, -.028); GUIDE, KNUCKLE = np.array((-.5725, .2880)), np.array((-.5585, .2935))
pitch_radius = lambda T: PITCH / (2 * math.sin(math.pi / T))
def teeth(T, phase=0., tip=.0023, wide_=.0010):
    """Outline of a sprocket with T teeth; a valley lies at the angle `phase`."""
    R, r = pitch_radius(T), .00396; out = []; a = np.radians(pick(np.linspace(-62, 62, 7), np.linspace(-55, 55, 3), (-45, 45), (0,)))
    for i in range(T):
        t = phase + 2 * math.pi * i / T; e, f = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); out += [e * (R - r * math.cos(k)) + f * r * math.sin(k) for k in a]; t += math.pi / T; e, f = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); out += [e * (R + tip * .55) - f * wide_ * 1.45, e * (R + tip) - f * wide_ * .6, e * (R + tip) + f * wide_ * .6, e * (R + tip * .55) + f * wide_ * 1.45][:: pick(1, 1, 3, 3)]
    return np.array(out)
# ---------------------------------------------------------------- the way of the chain
def route(circles):
    """A belt around circles (centre, radius, +1 or -1 = which way round). Gives a function: metres -> place, and the length."""
    n = len(circles); lines = []
    for i in range(n):
        (c1, r1, k1), (c2, r2, k2) = circles[i], circles[(i + 1) % n]; D = np.subtract(c2, c1); L = np.linalg.norm(D); t = math.atan2(D[1], D[0]) + math.asin((r1 * k1 - r2 * k2) / L); m = np.array((math.sin(t), -math.cos(t))); lines.append((c1 + m * r1 * k1, c2 + m * r2 * k2, t))
    parts = []
    for i in range(n):
        c, r, k = circles[i]; a, b = lines[i - 1], lines[i]; t0 = math.atan2(*(a[1] - c)[::-1]); t1 = math.atan2(*(b[0] - c)[::-1]); d = ((t1 - t0) * k) % (2 * math.pi); parts += [("arc", d * r, (np.array(c, float), r, t0, k), i), ("line", np.linalg.norm(b[1] - b[0]), (b[0], unit(b[1] - b[0])), i)]
    ends = np.r_[0, np.cumsum([p[1] for p in parts])]
    def at(u):
        """Place, and which circle it is on (whole numbers) or how far between two of them."""
        u = u % ends[-1]; j = min(int(np.searchsorted(ends, u, "right")) - 1, len(parts) - 1); kind, L, q, i = parts[j]; v = u - ends[j]
        if kind == "arc": c, r, t0, k = q; t = t0 + k * v / r; return c + r * np.array((math.cos(t), math.sin(t))), float(i)
        return q[0] + q[1] * v, i + v / L
    return at, ends[-1]
def chain_pins():
    """Turns the cage of the derailleur until a whole number of links fits, then walks along the way link by link."""
    base = [(np.array(BB), pitch_radius(36), 1), (np.array(RW), pitch_radius(COGS[GEAR]), 1), (GUIDE, pitch_radius(11), -1)]
    def walk(turn_):
        a = math.radians(turn_); tension = GUIDE + .058 * np.array((math.sin(a), -math.cos(a))); at, L = route(base + [(tension, pitch_radius(11), 1), (np.array((-.2430, .2985)), .0040, -1)]); return tension, at, L
    def pins(at, count):
        u, out = 0., [at(0.)]
        for _ in range(count):
            lo, hi = u + PITCH * .98, u + PITCH * 1.03
            for _ in range(22): m = (lo + hi) / 2; lo, hi = (m, hi) if np.linalg.norm(at(m)[0] - out[-1][0]) < PITCH else (lo, m)
            u = (lo + hi) / 2; out.append(at(u))
        return out, u
    _, at, L = walk(24.); count = int(round(L / PITCH / 2)) * 2; lo, hi = 2., 50.
    f = lambda t: (lambda w: pins(w[1], count)[1] - w[2])(walk(t)); a = f(lo)
    for _ in range(26):
        m = (lo + hi) / 2; b = f(m); lo, hi, a = (m, hi, b) if (a > 0) == (b > 0) else (lo, m, a)
    tension, at, L = walk((lo + hi) / 2); out, u = pins(at, count); cog = COGX + GEAR * .00395; xs = [RINGX, cog, cog, cog, (cog * .25 + RINGX * .75)]; x = lambda w: np.interp(w, range(6), xs + [RINGX]); return np.array([(p[0], x(w), p[1]) for p, w in out[:-1]]), [w for _, w in out[:-1]], tension
def _link(r, x0, x1, waist):
    n = pick(12, 4, 3, 2); a = np.linspace(-np.pi / 2, np.pi / 2, n + 1); h = PITCH / 2; end = np.c_[h + r * np.cos(a), r * np.sin(a)]; mid = [(0, r * waist)] if LEVEL[0] < 2 else []; o = np.vstack([end, mid, end * (-1, -1), [(0, -r * waist)] if mid else np.empty((0, 2))]) if mid else np.vstack([end, end * (-1, -1)]); return plate([o], x0, x1, "chain", 0)
def chain():
    pins, where, tension = chain_pins(); n = len(pins); outer = _link(.00415, .00205, .0029, .80).both(); inner = _link(.00435, .00118, .0020, .80).both(); roller = turned([(.00387, -.00112), (.00387, .00112)], "chain", 20, 0, least=pick(8, 6, 5, 4)); pin = turned([(0, -.00305), (.0016, -.00305), (.0018, -.0029), (.0018, .0029), (.0016, .00305), (0, .00305)], "chain_pin", 12, 0) if LEVEL[0] == 0 else turned([(.0018, .0019), (.0018, .0029), (0, .00305)], "chain_pin", 6, 0, least=6).both() if LEVEL[0] == 1 else None; out = []
    if LEVEL[0] == 3: loop = np.vstack([pins[::3], pins[:1]]); return hose(loop, 1, "chain", section=[(-.0028, -.0040), (.0028, -.0040), (.0028, .0040), (-.0028, .0040)], exact=True, ends=False, up=(0, 1, 0), smooth=30), pins, where, tension
    for i in range(n):
        a, b = pins[i], pins[(i + 1) % n]; d = unit(b - a); c = unit(np.cross(d, (0, 1, 0))); e = np.cross(c, d); m = (a + b) / 2; out.append((outer if i % 2 == 0 else inner).to(m, d, e, c))
        if LEVEL[0] < 3: out.append(roller.to(a, d, e, c))
        if pin and i % 2 == 0: out += [pin.to(a, d, e, c), pin.to(b, d, e, c)]
    return bag(*out), pins, where, tension
def phase_of(pins, where, i, c):
    k = [j for j, w in enumerate(where) if abs(w - i) < 1e-9]; p = pins[k[len(k) // 2]]; return math.atan2(p[2] - c[1], p[0] - c[0])
# ---------------------------------------------------------------- cranks
def crank_label(P, N): return np.stack([(P[..., 0] + .035) / .225, (P[..., 2] + .0305) / .061], -1)
def crank_arm(spider):
    """Right arm, lying along s; the outer side looks to -x."""
    rows = [(-.006, 0, .0135, .0215, .006, -.0762), (.020, 0, .0128, .0214, .006, -.0775), (.050, 0, .0110, .0198, .006, -.0800), (.090, 0, .0094, .0172, .006, -.0830), (.130, 0, .0083, .0155, .006, -.0850), (.165, 0, .0078, .0152, .006, -.0856)]
    arm = Tube(rows, section=crest(.86, .86, .0025)); boss = rod((0, -.0600, 0), (0, -.0912, 0), .0222, .0205, edge=.0018); eye = rod((ARM, -.0776, 0), (ARM, -.0935, 0), .0154, edge=.0016); parts = [arm, boss, eye]
    if spider:
        for t in (45.6, 135.6, 225.6, 315.6): e = np.array((math.cos(math.radians(t)), math.sin(math.radians(t)))); parts += [Tube([(*(e * .010), .0055, .0125, .003, -.0665), (*(e * .028), .0050, .0092, .003, -.0640), (*(e * .044), .0043, .0076, .003, -.0615), (*(e * .052), .0040, .0082, .003, -.0608)]), slab(round_(e * .052, .0086), -.0648, -.0568, .0010)]
    body = join(.005, *parts); shape = poly([(.030, .0105), (.075, .0098), (.120, .0078), (.146, .0060), (.146, -.0060), (.120, -.0078), (.075, -.0098), (.030, -.0105), (.026, 0)], curve=4); body = cut(.0012, body, Field(lambda s, x, z: rim(shape(s, z), x + .0884 + (s - .03) * .048, 0), (.02, -.12, -.012), (.15, -.08, .012)))
    holes = [rod((0, -.12, 0), (0, 0, 0), .0106), rod((ARM, -.12, 0), (ARM, 0, 0), .0072)] + ([rod((*(np.array((math.cos(math.radians(t)), math.sin(math.radians(t)))) * .052),)[:1] + (-.0700,) + (math.sin(math.radians(t)) * .052,), (math.cos(math.radians(t)) * .052, -.0625, math.sin(math.radians(t)) * .052), .0068) for t in (45.6, 135.6, 225.6, 315.6)] if spider else [block((.0215, -.075, -.004), (.010, .0010, .03), 0)])
    p = solid(cut(.0008, body, *holes), .00065, "crank", 42000, 34); on = p.N[:, :, 1].mean(1) < -.45; p.U[on] = crank_label(p.P, p.N)[on]; p.M[on] = number("crank_label"); return p
def cranks(phase):
    centre = np.array((BB[0], 0, BB[1])); out = [crank_arm(True).turn(-LEAN).move(*centre)]; left = crank_arm(False).mirror().turn(180 - LEAN).move(*centre); out.append(left); a = math.radians(LEAN)
    n = seg(360, 60); t = np.linspace(0, 2 * np.pi, n, endpoint=False); near = np.abs((np.degrees(t) - LEAN - 45.6 + 45) % 90 - 45); k = np.clip((13 - near) / 6, 0, 1); k = k * k * (3 - 2 * k); hole = (.0612 - .0165 * k)[:, None] * np.c_[np.cos(t), np.sin(t)]; bolt_at = [np.array((math.cos(math.radians(q)), math.sin(math.radians(q)))) * .052 for q in LEAN + 45.6 + np.arange(4) * 90]
    out += [plate([teeth(36, phase), hole, *[ring2(.0040, 16, c) for c in bolt_at]], RINGX - .0010, RINGX + .0010, "chainring", .0003).move(BB[0], 0, BB[1])]
    if LEVEL[0] < 2: out += [turned([(.0590, RINGX - .0011), (.0600, RINGX - .0016), (.0645, RINGX - .0016), (.0655, RINGX - .0011)], "chainring", 120, .0002).move(*centre)]
    for c in bolt_at: out += [turned([(.0030, RINGX - .0075), (.0064, RINGX - .0075), (.0066, RINGX - .0068), (.0066, RINGX - .0058)], "steel", 28, .0002).move(c[0] + BB[0], 0, c[1] + BB[1]), screw((c[0] + BB[0], RINGX - .0068, c[1] + BB[1]), (0, -1, 0), .0104, .0014, "steel", .52), turned([(0, RINGX + .0034), (.0060, RINGX + .0034), (.0062, RINGX + .0010)][::-1], "steel", 20, .0002).move(c[0] + BB[0], 0, c[1] + BB[1])]
    out += [turned([(.0104, -.0902), (.0120, -.0902), (.0120, .0902), (.0104, .0902)], "steel", 48, .0003).move(*centre), _flip(turned([(.0104, -.0900), (.0104, .0900)], "steel_dark", 32, 0)).move(*centre), turned([(.0106, -.0915), (.0165, -.0915), (.0172, -.0905), (.0172, -.0895)], "steel", 56, .0003).move(*centre), turned([(.0172, .0895), (.0172, .0905), (.0165, .0915), (.0106, .0915)], "bolt", 56, .0003).move(*centre)]
    tt = np.linspace(0, 2 * np.pi, seg(192, 24), endpoint=False); cup = plate([(.0222 - .0014 * (np.sin(tt * 16) > .3))[:, None] * np.c_[np.cos(tt), np.sin(tt)], ring2(.0125, 40)], .0418, .0505, "bolt", .0006); out += [cup.move(*centre), cup.mirror().move(*centre)]
    for z in (.0145, -.0145): out.append(screw((.0215, .0758, z), (0, 0, 1 if z > 0 else -1), .0078, .0030, "bolt").turn(180 - LEAN).move(*centre))
    return bag(*out)
def _flip(p): return p.copy()._flip()
# ---------------------------------------------------------------- pedals
def pedal():
    """Flat pedal around its axle: s = forward, x = outwards from the crank, seen from the right side."""
    plan = poly([(-.050, -.030), (-.0525, 0), (-.050, .030), (-.043, .047), (-.022, .0505), (0, .0495), (.022, .0505), (.043, .047), (.050, .030), (.0525, 0), (.050, -.030), (.043, -.046), (.022, -.0495), (0, -.0485), (-.022, -.0495), (-.043, -.046)], curve=4)
    dish = lambda s, x: .0088 - .0022 * np.clip(1 - (np.hypot(s / 1.15, x) / .043) ** 2, 0, 1); body = Field(lambda s, x, z: rim(plan(s, x), np.abs(z) - dish(s, x), .0016), (-.055, -.052, -.009), (.055, .053, .009)); pockets = []
    for q in ([(.0125, -.0360), (.0125, -.0045), (.0400, -.0045), (.0415, -.0220), (.0370, -.0370), (.0250, -.0395)], [(.0125, .0045), (.0125, .0370), (.0250, .0405), (.0370, .0375), (.0415, .0230), (.0400, .0045)]):
        for k in (1, -1): pockets.append(slab(poly([(s * k, x) for s, x in q], .0030), -.02, .02, 0, "z"))
    axle = rod((0, -.050, 0), (0, .050, 0), .0092, edge=.002); body = join(.002, cut(.0014, body, *pockets), axle); body = cut(.0006, body, rod((0, .043, 0), (0, .06, 0), .0065), *[rod((s, x, -.02), (s, x, .02), .0012) for s, x in PINS]); out = [solid(body, .00065, "pedal", 52000, 32)]
    for s, x in PINS:
        for k in (1, -1): z = float(dish(np.array(s), np.array(x))); out.append(screw((s, x, (z - .0002) * k), (0, 0, k), .0034, .0044, "steel", .5, n=12) if LEVEL[0] == 0 else turned([(.0017, 0), (.0017, .0038), (.0012, .0044), (0, .0044)], "steel", 6, 0, least=6).aim((s, x, (z - .0002) * k), (0, 0, k)))
    return bag(*out, turned([(.0055, -.0665), (.0072, -.0665), (.0072, -.0560), (.0092, -.0555), (.0092, -.0525), (.0078, -.0515), (.0078, -.0480)], "steel", 40, .0003), turned([(.0062, .0440), (.0062, .0478), (0, .0480)], "bolt", 24, .0003))
PINS = [(s * k, x) for k in (1, -1) for s, x in ((.0468, -.0290), (.0482, -.0100), (.0482, .0110), (.0468, .0300), (.0330, .0455), (.0330, -.0440))]
def pedals():
    """One pedal, made for the left side around its own middle, and where the right and the left axle sit in the cranks."""
    p = pedal(); a = math.radians(LEAN); e = np.array((math.cos(a), 0, math.sin(a))) * ARM; c = np.array((BB[0], 0, BB[1])); return p, c + e, c - e
# ---------------------------------------------------------------- chain guide
def guide():
    """Upper and lower guide on a plate behind the ring, and a skid under it."""
    c = np.array(BB); pol = lambda r, a: c + r * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))); arc = lambda r, a, b, n=14: [tuple(pol(r, t)) for t in np.linspace(a, b, n)]; out = []
    band = poly(arc(.0905, 92, 152) + arc(.0610, 152, 92), .003); top = slab(band, -.0672, -.0448, .0030); room = slab(poly(arc(.0800, 80, 165) + arc(.0500, 165, 80)), -.0606, -.0503, .0010); mouth = slab(poly(arc(.0830, 84, 100) + arc(.0600, 100, 84)), -.0620, -.0490, 0); cap = slab(poly(arc(.0925, 100, 146) + arc(.0800, 146, 100), .002), -.0640, -.0480, .0025); out.append(solid(cut(.0010, join(.002, top, cap), room, mouth, slab(poly(arc(.0745, 108, 143) + arc(.0665, 143, 108), .002), -.08, -.0655)), .0006, "guard", 22000, 34))
    low = poly([(-.2660, .3150), (-.2240, .3180), (-.2120, .3000), (-.2200, .2790), (-.2480, .2735), (-.2630, .2860)], .003); shoe = slab(low, -.0680, -.0440, .0030); gap = slab(poly([(-.280, .3060), (-.200, .3115), (-.200, .2930), (-.280, .2880)]), -.0608, -.0500, .0010); out.append(solid(cut(.0010, shoe, gap, slab(poly([(-.2530, .2860), (-.2300, .2885), (-.2260, .2835), (-.2470, .2790)], .001), -.08, -.0665)), .0006, "guard", 16000, 34))
    boom = poly(arc(.0885, 150, 98) + arc(.0360, 98, 130, 5) + arc(.0330, 160, 200, 5) + [(-.2080, .3140), (-.2140, .2820), (-.2470, .2780), (-.2620, .2900), (-.2580, .3130)] + arc(.0820, 205, 190, 4) + arc(.0560, 178, 165, 4), .003); windows = [ring2(.0042, 24, pol(.050, 128)), ring2(.0055, 24, pol(.066, 200))]; out += [solid(cut(.0006, slab(boom, -.0462, -.0432, .0008), rod(wide(c, -.06), wide(c, -.03), .0262), *[rod(wide(q.mean(0), -.06), wide(q.mean(0), -.03), np.linalg.norm(q[0] - q.mean(0))) for q in windows]), .0006, "bolt", 14000, 34)]
    skid = poly(arc(.0905, 236, 322) + arc(.0715, 322, 236), .003); out.append(solid(cut(.0008, slab(skid, -.0530, -.0468, .0022), slab(poly(arc(.0845, 250, 308) + arc(.0775, 308, 250), .0015), -.08, -.0512)), .0006, "guard", 12000, 34)); arm = poly([tuple(pol(.0345, 250)), tuple(pol(.0345, 300)), tuple(pol(.0790, 300)), tuple(pol(.0790, 246))], .003); out.append(plate([smooth2([pol(.034, 238), pol(.080, 244), pol(.080, 302), pol(.034, 312), pol(.036, 275)], 5)], -.0466, -.0436, "bolt", .0006))
    spots = [(pol(.0705, 142), -.0672, 1), (pol(.0705, 109), -.0672, 1), (np.array((-.2235, .3060)), -.0680, 1), (pol(.0810, 262), -.0512, 1), (pol(.0810, 296), -.0512, 1), (np.array((-.2465, .3060)), -.0680, 0)]; out += [screw(wide(q, x), (0, -1, 0), .0088, .0026, "bolt" if k else "anodized_gold", .5, style="dome") for q, x, k in spots]; return bag(*out)
# ---------------------------------------------------------------- cassette, hanger, derailleur
def cassette(phase):
    out = []
    if LEVEL[0] == 3: return turned([(.0100, COGX - .001)] + [(pitch_radius(T), COGX + i * .00395 + k) for i, T in enumerate(COGS) for k in (-.001, .001)][::1] + [(.0170, COGX + len(COGS) * .00395)], "cog", 24, 0, least=14).move(RW[0], 0, RW[1])
    for i, T in enumerate(COGS):
        R = pitch_radius(T); x = COGX + i * .00395; ph = phase if i == GEAR else phase + i * .37; holes = [ring2(.0172, 40)]
        if T >= 19 and LEVEL[0] < 2:
            m, r0, r1 = 6 if T < 23 else 7, .0225, R - .0072; a = np.arange(m) * 2 * np.pi / m + i * .2
            for t in a: w = math.pi / m; holes.append(rounded2([(r * math.cos(t + s), r * math.sin(t + s)) for r, s in ((r0, -w + .0040 / r0), (r1, -w + .0040 / r1), (r1, 0), (r1, w - .0040 / r1), (r0, w - .0040 / r0))], .0016, pick(3, 1)))
        out.append(plate([teeth(T, ph, .0021, .0009), *holes], x - .0008, x + .0008, "cog", pick(.00022, 0)))
        if i: out.append(turned([(.0172, x - .0032), (min(.0205, R - .004), x - .0032), (min(.0205, R - .004), x - .0008)], "cog", 40, 0))
    t = np.linspace(0, 2 * np.pi, seg(144, 24), endpoint=False); lock = plate([ring2(.0168, 56), (.0118 + .0010 * np.sign(np.sin(t * 12)))[:, None] * np.c_[np.cos(t), np.sin(t)]], COGX - .0042, COGX - .0008, "steel", .0004); return bag(*out, lock).move(RW[0], 0, RW[1])
def hanger():
    """The replaceable hanger, traced from a photo of the spare part. Pixels: axle hole at (418, 237), derailleur hole at (410, 455)."""
    k = .0282 / 218.2; u = unit(HANG - RW); v = np.array((-u[1], u[0])); px = lambda *q: [tuple(RW + u * (y - 237) * k - v * (x - 418) * k * -1) for x, y in q]
    outline = poly(px((418, 148), (365, 160), (322, 185), (300, 225), (290, 285), (283, 345), (300, 366), (352, 362), (362, 385), (345, 425), (322, 470), (325, 520), (355, 556), (398, 578), (430, 578), (424, 556), (432, 538), (462, 520), (490, 480), (512, 420), (545, 320), (552, 262), (530, 212), (500, 175), (462, 155)), curve=4, sharp=(5, 14)); ring_ = slab(round_(RW, 66 * k), -.0962, -.0872, .0012)
    body = join(.0025, slab(outline, -.0938, -.0872, .0012), ring_); body = cut(.0007, body, across(RW, 47 * k, .2, 0), across(HANG, 42 * k, .2, 0), slab(bar(px((352, 352), (398, 344), (452, 336), (505, 318), (556, 306)), .00035), -.10, -.0932, 0)); c = px((322, 290))[0]
    return bag(solid(body, .0004, "hanger", 9000, 34), screw(wide(c, -.0936), (0, -1, 0), .0082, .0016, "steel", .36), plate([ring2(.0074, 40, RW), hexagon(.0036, RW)], -.0968, -.0940, "bolt", .0005), plate([hexagon(.0037, RW)], -.0945, -.0942, "steel_dark", 0))
def derailleur(pins, where, tension):
    out = []; G, T, K = GUIDE, tension, KNUCKLE; cog = COGX + GEAR * .00395; d = unit(T - G); n = np.array((-d[1], d[0]))
    for i, c in ((2, G), (3, T)):
        ph = phase_of(pins, where, i, c); holes = [ring2(.0060, 24)] + ([ring2(.0024, 12, (.0128 * math.cos(a), .0128 * math.sin(a))) for a in np.arange(5) * 2 * np.pi / 5] if LEVEL[0] < 2 else []); out += [plate([teeth(11, ph, .0024, .0009), *holes], cog - .0011, cog + .0011, "jockey", .0003).move(c[0], 0, c[1]), turned([(.0024, cog - .0040), (.0074, cog - .0040), (.0078, cog - .0034), (.0078, cog + .0034), (.0074, cog + .0040), (.0024, cog + .0040)], "steel", 32, .0003).move(c[0], 0, c[1])]
        out += [screw(wide(c, cog - .0082), (0, -1, 0), .0082, .0024, "bolt", .5, style="dome"), screw(wide(c, cog + .0080), (0, 1, 0), .0070, .0016, "bolt", .5, style="dome")]
    outer = curve_part([tuple(G + n * .0125 - d * .004), tuple(G - d * .0130), tuple(G - n * .0130 - d * .002), tuple((G + T) / 2 - n * .0098), tuple(T - n * .0118), tuple(T + d * .0122), tuple(T + n * .0118), tuple((G + T) / 2 + n * .0070)], True, 6)[:, :2]; slot = rounded2([tuple(G + d * .018 - n * .0045), tuple(G + d * .018 + n * .0025), tuple(T - d * .016 + n * .0025), tuple(T - d * .016 - n * .0045)], .0025, 4)
    out += [plate([outer, slot], cog - .0082, cog - .0062, "cage", .0004), plate([outer * .999 + G * .001, slot], cog + .0060, cog + .0080, "cage", .0004)]
    top = join(.004, rod(wide(K, cog - .0100), wide(K, -.0985), .0172, .0160, edge=.0018), rod(wide(K, -.0975), wide(K, -.1010), .0118, edge=.0012), block(wide(K + (.0040, -.0135), -.0840), (.0095, .0105, .0062), .003)); lever = rod(wide(K + (.0125, .0070), -.0870), wide(K + (.0205, .0125), -.0870), .0036, edge=.001)
    B = HANG + (-.0245, -.0045); knee = join(.004, rod(wide(HANG, -.0945), wide(HANG, -.1050), .0108, edge=.0012), Tube([(*HANG, .0055, .0092, .004, -.0990), (*(HANG + (-.012, -.0015)), .0062, .0090, .004, -.0985), (*B, .0085, .0100, .004, -.0935)]), block(wide(B + (-.0020, -.0090), -.0925), (.0075, .0105, .0080), .003)); plan = poly([tuple(B + (-.0080, .0040)), tuple(B + (-.0045, -.0140)), tuple(K + (-.0060, -.0125)), tuple(K + (.0060, .0090)), tuple(K + (-.0100, .0150))], .004)
    outside = Field(lambda s, x, z: _flat3(plan(s, z), np.abs(x + .1015 - .0014 * np.sin((s + .60) * 60)) - .0042, .0022), (plan.lo[0], -.108, plan.lo[1]), (plan.hi[0], -.095, plan.hi[1])); inside = slab(poly([tuple(B + (-.0060, .0020)), tuple(B + (-.0030, -.0130)), tuple(K + (-.0050, -.0090)), tuple(K + (.0030, .0070)), tuple(K + (-.0100, .0110))], .003), -.0855, -.0795, .0012)
    out += [solid(join(.0025, top, lever), .0006, "derailleur", 22000, 34), solid(cut(.0008, outside, slab(poly([tuple(B + (.0060, .0000)), tuple(B + (.0080, -.0090)), tuple(K + (-.0120, -.0060)), tuple(K + (-.0110, .0060))], .002), -.12, -.1048)), .0006, "derailleur_label", 14000, 34), solid(inside, .0007, "derailleur", 5000, 34), solid(knee, .0006, "derailleur", 16000, 34)]
    p = out[-3]; p.U = np.stack([(p.P[..., 0] - plan.lo[0]) / (plan.hi[0] - plan.lo[0]), (p.P[..., 2] - plan.lo[1]) / (plan.hi[1] - plan.lo[1])], -1)
    out += [screw(wide(HANG, -.1048), (0, -1, 0), .0150, .0034, "steel", .40), *[screw(wide(c, -.1052), (0, -1, 0), .0052, .0014, "steel", .45) for c in (B + (-.0015, .0000), B + (.0005, -.0100), K + (-.0060, .0085), K + (.0005, -.0065))]]
    barrel = B + (-.0085, -.0130); out += [turned([(.0012, 0), (.0040, .0004), (.0046, .0020), (.0046, .0090), (.0036, .0100), (.0036, .0160), (.0026, .0165)], "steel", 20, .0004).aim(wide(barrel, -.0925), (-.55, 0, -.84)), screw(wide(B + (.0060, -.0150), -.0930), (0, 0, -1), .0072, .0030, "steel")]; return bag(*out), wide(barrel, -.0925) + np.array((-.55, 0, -.84)) * .0165
def _flat3(p, q, r): p, q = p + r, q + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
