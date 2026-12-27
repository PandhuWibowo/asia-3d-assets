"""Fork with two crowns, headset, stem, handlebar, grips, levers, and shifter. The fork is built lying along s: s = metres down the leg, z = metres in front of it."""
from solid import *
from downhill.frame import AHEAD, DOWN, HEAD, FW, SEAT, ST, leg, on_leg, wide
X, AXLE = .0785, (.7111, .0402)  # half the distance between the legs, and the front axle seen from them
OUT, ALONG = np.array((-.495, -.869)), np.array((-.869, .495))  # direction from the axle to the front caliper, and along the caliper
POSTS = [np.array(AXLE) + OUT * .0975 + ALONG * d for d in (.0371, -.0371)]
def lowers():
    legs = [rod((.366, X, 0), (.704, X, 0), .0218, .0196, edge=.0022).both(), rod((.360, X, 0), (.384, X, 0), .0240, .0232, edge=.0018).both()]
    outer = poly([(.410, -.098), (.386, -.1005), (.362, -.0985), (.342, -.086), (.329, -.062), (.3225, -.032), (.3215, 0), (.3225, .032), (.329, .062), (.342, .086), (.362, .0985), (.386, .1005), (.410, .098), (.418, .083), (.404, .064), (.378, .056), (.358, .047), (.3475, .028), (.3450, 0), (.3475, -.028), (.358, -.047), (.378, -.056), (.404, -.064), (.418, -.083)], curve=5)
    arch = slab(outer, .0045, .0360, .004, "z"); side = poly([(.330, .022), (.336, .052), (.350, .074), (.372, .086), (.384, .080), (.372, .064), (.352, .053), (.3425, .036), (.3395, .022)], .002); slots = [slab(Flat(lambda s, x, k=k: side(s, x * k), (side.lo[0], min(side.lo[1] * k, side.hi[1] * k)), (side.hi[0], max(side.lo[1] * k, side.hi[1] * k))), .000, .0265, 0, "z") for k in (1, -1)]
    arch = cut(.0025, arch, *slots); shield = slab(poly([(.3275, -.020), (.3275, .020), (.3335, .0235), (.3395, .016), (.3395, -.016), (.3335, -.0235)], .001), .0355, .0372, .0006, "z")
    foot = slab(poly([(.640, -.0195), (.676, -.0190), (.705, -.0165), (.7135, -.002), (.722, .010), (.7345, .026), (.7365, .042), (.730, .0565), (.716, .0650), (.700, .0650), (.684, .055), (.668, .034), (.650, .0195)], curve=5), .0580, .0915, .0030).both(); bosses = [rod((AXLE[0], .0560, AXLE[1]), (AXLE[0], .0935, AXLE[1]), .0232, edge=.0018).both(), rod((.700, X, 0), (.7095, X, 0), .0165, edge=.0015).both()]
    rib = Tube([(.392, .030, .0030, .0110, .0025, X), (.45, .0215, .0032, .0070, .0025, X), (.52, .0165, .0030, .0050, .0025, X), (.60, .0150, .0026, .0040, .002, X)], sides=2)
    lugs = []
    for q in POSTS:
        base = np.array((q[0] + (.010 if q is POSTS[0] else -.026), -.006)); lugs += [rod((*(q + OUT * -.001),)[:1] + (.0580,) + (*(q + OUT * -.001),)[1:], (*(q - OUT * .013),)[:1] + (.0580,) + (*(q - OUT * .013),)[1:], .0088, edge=.0010), Tube([(*(q - OUT * .0090), .0085, .0085, .004, .0595), (*((q + base) / 2 - OUT * .004), .0085, .0095, .004, .0650), (*base, .0100, .0110, .004, .0700)])]
    body = join(.006, *legs, *bosses, foot, rib); body = join(.008, body, arch); body = join(.005, body, *lugs); body = join(.0008, body, shield); bore = rod((.35, X, 0), (.40, X, 0), .0186).both(); thread = [rod((*(q + OUT * .01),)[:1] + (.0580,) + (*(q + OUT * .01),)[1:], (*(q - OUT * .02),)[:1] + (.0580,) + (*(q - OUT * .02),)[1:], .0030) for q in POSTS]
    split = [block((AXLE[0] + .0225, -.0750, AXLE[1] - .004), (.014, .030, .0010), 0)]; body = cut(.0008, body, bore, *thread, rod((AXLE[0], -.12, AXLE[1]), (AXLE[0], .12, AXLE[1]), .0101), rod((AXLE[0], .0905, AXLE[1]), (AXLE[0], .12, AXLE[1]), .0165).both(), *split); return on_leg(solid(body, .0008, "fork_lower", 130000, 34))
def crowns():
    out = []
    for t0, t1, r, rc, deep in ((-.0165, .0125, .0243, .0245, .0165), (.1370, .1690, .0262, .0255, .0195)):
        plan = poly([(-X, r * .93), (-.050, .0205), (-.022, .0190), (0, .0205), (.022, .0190), (.050, .0205), (X, r * .93), (X + r * .75, r * .5), (X + r * .75, -r * .5), (X, -r * .97), (.050, -.0225), (.026, -.0285), (0, -.0315), (-.026, -.0285), (-.050, -.0225), (-X, -r * .97), (-X - r * .75, -r * .5), (-X - r * .75, r * .5)], curve=4); circ = lambda x, z, q: round_((x, z), q)
        for x in (X, -X): plan = plan.join(circ(x, 0, r), .006)
        plan = plan.join(circ(0, -.006, rc), .006); b = slab(plan, t0, t1, .0028, "s"); low = t0 > .1
        lugs = [rod((t, x + k * .0105, -r + .004), (t, x + k * .0105, -r - .0075), .0063, edge=.0008) for x in (X, -X) for t in ((t0 + .0085, t1 - .0085) if low else ((t0 + t1) / 2,)) for k in (1, -1)]; pads = [block(((t0 + t1) / 2, x, -r - .0015), ((t1 - t0) / 2 - .001, .0168, .0065), .003) for x in (X, -X)]
        b = join(.004, b, *pads); pocket = [slab(poly([(.018 * k, .0085), (.051 * k, .0115), (.0525 * k, -.0130), (.030 * k, -.0165), (.024 * k, -.004)], .003), t0 - .01, t0 + (.011 if not low else .006), 0, "s") for k in (1, -1)]; under = [slab(poly([(.020 * k, .0110), (.050 * k, .0125), (.0515 * k, -.0140), (.030 * k, -.0185), (.025 * k, -.004)], .003), t1 - (.011 if not low else .016), t1 + .01, 0, "s") for k in (1, -1)]
        slits = [block(((t0 + t1) / 2, x, -r - .004), (.03, .0008, .013), 0) for x in (X, -X)]; holes = [rod((t0 - .01, x, 0), (t1 + .01, x, 0), .0173) for x in (X, -X)] + [rod((t0 - .01, 0, -.006), (t1 + .01, 0, -.006), .0140)]
        for t in ((t0 + .0085, t1 - .0085) if low else ((t0 + t1) / 2,)):
            for x in (X, -X): holes.append(rod((t, x - .03, -r - .0045), (t, x + .03, -r - .0045), .0028)); holes.append(rod((t, x + (.0112 if x > 0 else -.0112), -r - .0045), (t, x + (.04 if x > 0 else -.04), -r - .0045), .0050)); out.append(on_leg(screw((t, x + (.0100 if x > 0 else -.0100), -r - .0045), (0, 1 if x > 0 else -1, 0), .0088, .0052, "bolt")))
        out.append(on_leg(solid(cut(.0009, b, *pocket, *under, *slits, *holes), .0006, "crown", 46000, 34)))
    return bag(*out)
def on_x(p, x=0., z=0.):
    """A turned part, made along x, laid along the leg."""
    return on_leg(p.to((0, x, z), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
def uppers():
    out = []
    for side in (1, -1):
        x = X * side; body = turned([(.0142, -.0215), (.0175, -.0215), (.0175, .1700)], "stanchion", 72, .0006); mark = turned([(.0175, .1700), (.0175, .3560)], "stanchion_label", 96, 0)
        mark = mark.uv(lambda P, N, k=side: np.stack([(P[..., 1] - .170) / .186, _turnv(P, k)], -1)); out += [on_x(body, x), on_x(mark, x), on_x(turned([(.0175, .3560), (.0175, .3800)], "stanchion", 48, 0), x)]
        out += [on_x(turned([(.0176, .3535), (.0196, .3530), (.0216, .3560), (.0226, .3600), (.0186, .3602)], "seal", 72, .0006), x), on_x(turned([(.0227, .3594), (.0236, .3594), (.0236, .3612), (.0227, .3612)], "anodized_red", 72, .0003), x)]
        cap = ring2(.0158, 72); out += [on_x(plate([cap, hexagon(.0082)], -.0262, -.0205, "bolt", .0009), x), on_x(turned([(0, -.0236), (.0084, -.0236)], "bolt", 12, 0), x)]
        t = np.linspace(0, 2 * np.pi, seg(96, 20), endpoint=False); band = plate([(.0098 + .0005 * np.sign(np.sin(t * 14)))[:, None] * np.c_[np.cos(t), np.sin(t)]], -.0362, -.0262, "anodized_blue" if side < 0 else "bolt", .0008); out.append(on_x(band, x)) if side < 0 else out.append(on_x(turned([(0, -.0350), (.0068, -.0350), (.0072, -.0340), (.0072, -.0262)], "bolt", 40, .0006), x))
        guard = join(.004, rod((.0520, 0, 0), (.0770, 0, 0), .0222, edge=.0022), block((.0645, -.004 * side, -.0200), (.0125, .0130, .0105), .003)); guard = cut(.0008, guard, rod((.04, 0, 0), (.09, 0, 0), .0174), *[block((t, 0, .0235), (.0011, .02, .0025), 0) for t in (.0585, .0645, .0705)]); out.append(on_leg(solid(guard, .0007, "rubber_black", 12000, 34), x))
        out.append(on_x(turned([(0, .7230), (.0062, .7230), (.0070, .7220), (.0070, .7130), (.0100, .7120), (.0100, .7085)] [::-1], "anodized_red" if side < 0 else "bolt", 40, .0005), x))
    out += [on_x(turned([(.0110, -.058), (.0143, -.058), (.0143, .170), (.0110, .170)], "steel_dark", 56), 0, -.006), on_x(turned([(.0144, .0128), (.0225, .0128), (.0262, .0155), (.0266, .0200), (.0266, .0222), (.0144, .0222)], "headset", 72, .0006), 0, -.006), on_x(turned([(.0144, .1338), (.0300, .1338), (.0300, .1352), (.0280, .1368), (.0144, .1372)], "headset", 72, .0005), 0, -.006)]
    axle = turned([(.0062, -.0925), (.0098, -.0925), (.0100, .0925), (.0062, .0925)], "steel_dark", 48); hub = leg(AXLE[0], 0, AXLE[1]); out.append(axle.move(*hub))
    for k in (1, -1):
        lid = bag(plate([ring2(.0160, 64), ring2(.0098, 48)], .0885, .0922, "bolt", .0006), plate([ring2(.0097, 48), hexagon(.0052)], .0890, .0932, "steel", .0004), plate([hexagon(.0054)], .0850, .0855, "steel_dark", 0)); out.append((lid if k > 0 else lid.mirror()).move(*hub))
    out += [on_leg(screw((AXLE[0] + .0165, -.0830, AXLE[1] - .0075), (0, 0, -1), .0072, .004, "bolt")), on_leg(screw((AXLE[0] + .0165, -.0670, AXLE[1] - .0075), (0, 0, -1), .0072, .004, "bolt"))]; return bag(*out)
def _turnv(P, k):
    """How far around the tube, 0..1, with the middle at the outer side; the letters read down the leg on both sides."""
    f = np.arctan2(-P[..., 0], P[..., 2] * k); mean = np.arctan2(np.sin(f).mean(1), np.cos(f).mean(1))[:, None]; f = mean + (f - mean + np.pi) % (2 * np.pi) - np.pi; return .5 - f / (2 * np.pi)
BAR = leg(-.050, 0, .0375)
def bar_path(x): return np.array([np.interp(abs(x), (0, .055, .085, .125, .25, .395), v) for v in ((0, 0, -.003, -.008, -.030, -.056), (0, 0, .008, .020, .029, .039))])
def bar_at(x): e = .002; p = bar_path(x); q = (bar_path(abs(x) + e) - bar_path(abs(x) - e)) / (2 * e); o = BAR + (p[0], x, p[1]); return o, unit(np.array((q[0] * np.sign(x), 1, q[1] * np.sign(x))) * np.sign(x))
def cockpit():
    out = []; base = block((-.0215, 0, -.004), (.0050, .0235, .0225), .004); neck = Tube([(-.022, -.002, .0215, .0200, .006), (-.034, .008, .0205, .0165, .006), (-.046, .024, .0200, .0125, .005), (-.050, .034, .0215, .0140, .005)]); clamps = [rod((-.050, x - .0085, .0375), (-.050, x + .0085, .0375), .0212, edge=.0014) for x in (.0165, -.0165)]
    lids = [block((-.050 + k * .0205, x, .0390), (.0062, .0085, .0110), .002) for x in (.0165, -.0165) for k in (1, -1)]; stem = join(.005, base, neck); stem = join(.004, stem, *clamps, *lids); lighten = [slab(poly([(-.030, -.012), (-.030, .004), (-.041, .012), (-.044, .004), (-.036, -.010)], .002), -.03, .03)]
    stem = cut(.0010, stem, rod((-.050, -.05, .0375), (-.050, .05, .0375), .0158), slab(poly([(-.0275, -.0125), (-.0275, .0035), (-.0375, .0110), (-.0415, .0025), (-.0345, -.0105)], .002), -.03, .03), Field(lambda s, x, z: .0605 - z, (-.2, -.1, .058), (.1, .1, .2)), rod((-.06, 0, -.006), (0, 0, -.006), .0146), *[block((-.050 + k * .021, x, .0375), (.009, .02, .0007), 0) for x in (.0165, -.0165) for k in (1, -1)]); out.append(on_leg(solid(stem, .0005, "stem", 46000, 34)))
    out += [on_leg(screw((-.050 + k * .0208, x, .0485), (0, 0, 1), .0082, .0040, "bolt")) for x in (.0165, -.0165) for k in (1, -1)] + [on_leg(screw((-.0262, x, z), (-1, 0, 0), .0092, .0042, "bolt")) for x in (.0165, -.0165) for z in (-.0175, .0105)]
    out += [on_x(turned([(0, -.0600), (.0150, -.0600), (.0158, -.0590), (.0158, -.0560), (.0100, -.0560)], "bolt", 56, .0005), 0, -.006), on_leg(screw((-.0600, 0, -.006), (-1, 0, 0), .0090, .0025, "bolt"))]
    xs = np.r_[np.linspace(-.3955, .3955, seg(150, 30) + 1)]; q = np.array([BAR + (bar_path(x)[0], x, bar_path(x)[1]) for x in xs]); k = np.clip((np.abs(xs) - .034) / .085, 0, 1); q[:, 0], q[:, 2] = _soft(q[:, 0]), _soft(q[:, 2]); out.append(hose(q, .0159 - .0048 * k * k * (3 - 2 * k), "handlebar", 40, exact=True, up=(1, 0, 0)))
    for side in (1, -1):
        o0, ax = bar_at(.258 * side); o1 = bar_at(.3965 * side)[0]; ax = unit(o1 - o0); L = np.linalg.norm(o1 - o0); up = unit(np.cross(ax, (1, 0, 0))) * -side; n = seg(72, 16); out.append(grip(L).aim(o0, ax, (0, 0, 1)))
    return bag(*out)
def _soft(a, n=9): k = np.hanning(n + 2)[1:-1]; k /= k.sum(); return np.convolve(np.pad(a, n // 2, "edge"), k, "valid")
def grip(L):
    """Lock-on grip along x: rubber with ribs and blocks, and a metal ring with a screw at both ends."""
    n, m = pick(74, 24, 16, 12), pick(92, 42, 12, 10); t, y = np.linspace(0, 2 * np.pi, n + 1), np.linspace(.0085, L - .0095, m + 1); T, Y = np.meshgrid(t, y); r = np.full(T.shape, .01520)
    if LEVEL[0] < 2:
        rib = np.abs((Y / .0042) % 1 - .5) * 2; low = (np.cos(T) > .15); block_ = (np.maximum(np.abs((T * 6 / np.pi) % 1 - .5), np.abs((Y / .0075 + np.floor(T * 6 / np.pi) * .5) % 1 - .5)) < .36); r = r + np.where(low, .0009 * np.clip((rib - .35) * 4, 0, 1), .0009 * block_); r = np.where((Y < .012) | (Y > L - .013), .0154, r)
    g = np.stack([r * np.cos(T), Y, r * np.sin(T)], -1); g[:, -1] = g[:, 0]; out = [Piece(quads(g)[0], "grip", smooth=42)]
    for a, b in ((0, .0085), (L - .0095, L - .0010)):
        ring = turned([(.0112, a), (.0168, a), (.0168, b), (.0112, b)], "bolt", 64, .0007); out += [ring, screw((-.0125, (a + b) / 2, .0108), (-.70, 0, .71), .0050, .0012, "steel", .55)]
    return bag(*out, turned([(.0115, L - .0012), (.0150, L - .0012), (.0150, L + .0016), (.0135, L + .0026), (0, L + .0030)], "grip", 48, .0005))
