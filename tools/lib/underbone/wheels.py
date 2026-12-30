"""Wheels of the underbone motorcycle: street tyres with grooves and raised letters, cast rims with five double spokes, a drilled brake disc in front, and a drum behind. Every part turns around x through (0, 0, 0)."""
from underbone.plan import *
from underbone.marks import raised
SIDE = [(0, .47), (.025, .58), (.12, .70), (.25, .90), (.43, .995), (.58, 1.), (.71, .95), (.82, .82), (.90, .64), (.96, .41), (.992, .20), (1, 0)]  # half a tyre: (how far from the rim to the ground, half width)
def tyre(R, half, pitches=28, name="80/90-17"):
    """The grooves are cut into the rubber, 4 mm deep, and run out to the shoulders one after the other on both sides."""
    high = R - RIM; edge = [(RIM + a * high, b * half) for a, b in SIDE]; f = poly(edge + [(r, -x) for r, x in edge[-2::-1]], 0, pick(5, 3, 2, 1), (0, 2 * len(edge) - 2)); rho = half * 1.03; P = 2 * np.pi * R / pitches; k = half / .0355
    main = bar(np.array([(.0060, -.002), (.0125, .008), (.0215, .023), (.0335, .034), (.0370, .036)]) * (k, 1), [.0014, .0019, .0021, .0017, .0016]); short = bar(np.array([(.0150, .034), (.0225, .047), (.0320, .055)]) * (k, 1), [.0012, .0015, .0013]); lines = ((.10, .0005), (.155, .0004), (.60, .0004))
    def fn(s, x, z):
        r = np.hypot(s, z); d = f(r, x)
        if np.max(r) < RIM + high * .62: return d if LEVEL[0] else d - sum(a * np.exp(-((r - RIM - t * high) / .0007) ** 2) for t, a in lines) * (np.abs(x) > half * .5)
        u = rho * np.arctan2(np.abs(x), r - (R - rho)); y = np.arctan2(z, s) * R + np.where(x < 0, P / 2, 0); y = y % P; g = np.abs(np.abs(u) - .0026 * k * np.sin(np.arctan2(z, s) * pitches) * np.sign(x)) - .0016; g = np.minimum(g, np.minimum.reduce([q(u, y + j * P) for j in (-1, 0, 1) for q in (main, short)])) if LEVEL[0] < 3 else g
        return rim(d, -np.maximum(g, -.0042 - d), .0006 if not LEVEL[0] else 0)
    body = solid(Field(fn, (-R, -half, -R), (R, half, R)), .0017, "tyre", 135000, 34, crisp=True); out = [body]
    if not LEVEL[0]:
        for side in (1, -1):
            for words, at, tall in (("CAKAR", 90, .0125), ("JALAN  " + name, 270, .0070), ("TUBELESS", 0, .0062), ("M/C 38P", 180, .0062)): out.append(ring_of(raised(words, tall, .0007, "tyre", 0), RIM + high * .335, at, lambda r: np.interp((r - RIM) / high, [a for a, _ in SIDE], [b * half for _, b in SIDE]), side))
    return bag(*out)
def ring_of(p, r0, at, across, side):
    """Bends letters around a ring: their foot stands r0 from the axle, and their backs lie on the side wall across(r)."""
    q = p.copy(); u, w, t = p.P[..., 0], p.P[..., 2], p.P[..., 1]; r = r0 + w; a = math.radians(at) + side * u / (r0 + w.mean()); q.P = np.stack([r * np.cos(a), side * (across(r) - .0002 + t), r * np.sin(a)], -1); c = np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0]); was = np.cross(p.P[:, 1] - p.P[:, 0], p.P[:, 2] - p.P[:, 0])[:, 1]; q.P = q.P[:, ::-1] if (np.sign(c[:, 1] * side) * np.sign(was)).sum() < 0 else q.P; q.N = shade(q.P, 40); return q
def cast(wide, hub, deep=.0185, five=5):
    """Rim, spokes, and hub flow into each other as they come out of the mould. wide = half the width between the flanges."""
    w = wide; ring_ = polar([(.2222, w + .0030), (.2230, w + .0040), (.2222, w + .0052), (.2185, w + .0054), (.2140, w + .0040), (.2078, w - .0010), (.2026, w * .62), (.2006, w * .30), (.2000, 0), (.2006, -w * .30), (.2026, -w * .62), (.2078, -w + .0010), (.2140, -w - .0040), (.2185, -w - .0054), (.2222, -w - .0052), (.2230, -w - .0040), (.2222, -w - .0030), (.2168, -w - .0010), (.2159, -w), (.2110, -w * .5), (.2110, w * .5), (.2159, w), (.2168, w + .0010)], pick(4, 3, 2, 1), 0, (0, 16, 17, 18, 19, 20, 21, 22))
    line, groove = (lambda q: bar(q[:, :2], q[:, 2]))(path3([(.026, .0095, .0088), (.090, .0165, .0074), (.150, .0265, .0068), (.206, .0415, .0078)], 8)), (lambda q: bar(q[:, :2], q[:, 2]))(path3([(.058, .0128, .0030), (.090, .0165, .0034), (.150, .0265, .0032), (.186, .0355, .0026)], 8))
    def arms(s, x, z): o, a = folded(s, z, five, math.pi / 2); a = np.abs(a); tall = np.interp(o, [.02, .06, .20], [deep, deep * .92, .0118]); d = rim(line(o, a), np.abs(x) - tall, .0030); return rim(d, -np.maximum(groove(o, a), tall - .0026 - np.abs(x)), .0008) if LEVEL[0] < 2 else d
    return solid(join(.0095, ring_, Field(arms, (-.207, -deep, -.207), (.207, deep, .207)), hub), .0013, "wheel_alloy", 170000, 36, exact=True, crisp=True)
def disc(R=.110, inner=.0355):
    """Brake disc with three rows of holes, on five arms."""
    t = np.linspace(0, 2 * np.pi, seg(360, 60), endpoint=False); pol = lambda r, a: (r * math.cos(a), r * math.sin(a)); loops = [np.c_[R * np.cos(t), R * np.sin(t)], ring2(inner, 72)]
    if LEVEL[0] < 3: loops += [ring2(.0034, 16, pol((.0845, .0930, .1015)[i % 3], 2 * math.pi * i / 45 + (i % 3) * .02)) for i in range(45)]
    for i in range(5):
        a, b = 2 * math.pi * i / 5 + .30, 2 * math.pi * (i + 1) / 5 - .02; arc = lambda r, u, v: [pol(r, q) for q in np.linspace(u, v, pick(14, 7, 5, 4))]; loops.append(rounded2(arc(.0715, a - .08, b) + arc(.0500, b - .02, a + .04), .0030 if LEVEL[0] else np.r_[.004, np.zeros(12), .004, .004, np.zeros(12), .004], 5))
    return plate(loops, -.0020, .0020, "disc", pick(.0003, .0003, 0, 0))
DISC = -.0460  # middle of the brake disc
def front():
    hub = join(.004, cyl((0, 0), .0290, -.0420, .0420, .002), cyl((0, 0), .0400, .0280, .0420, .002)); feet = Field(lambda s, x, z: (lambda o, a: rim(np.hypot(o - .0430, a) - .0098, np.abs(x + .0370) - .0070, .001))(*folded(s, z, 5)), (-.055, -.044, -.055), (.055, -.030, .055)); a = np.radians(np.arange(5) * 72)
    out = [cast(.0190, join(.006, hub, feet)), disc().move(0, DISC, 0), *(bolt((math.cos(q) * .0430, DISC - .0020, math.sin(q) * .0430), (0, -1, 0), .0080, .0050) for q in a), turned([(.0085, -.0590), (.0135, -.0590), (.0145, -.0580), (.0145, -.0430), (.0085, -.0420)], "zinc", 36), turned([(.0150, -.0432), (.0210, -.0428), (.0225, -.0415), (.0225, -.0400)], "rubber", 36)]; return bag(*out)
def tyre_front(): return tyre(FR, .0355, 28, "70/90-17")
def tyre_rear(): return tyre(RR, .0405, 28, "80/90-17")
def valve(): return bag(turned([(.0062, 0), (.0058, .006), (.0040, .010), (.0036, .026)], "rubber", 24, .0003), turned([(.0033, .024), (.0033, .032), (.0042, .0325), (.0042, .0400), (.0030, .0412), (0, .0414)], "zinc", 20, .0003)).aim((0, 0, -.2005), (0, 0, 1))
def rear():
    ribs = Field(lambda s, x, z: rim(np.hypot(s, z) - .0745, np.abs(np.abs(x + .012) - .0085) - .0014, .0006), (-.075, -.024, -.075), (.075, 0, .075)); hub = join(.003, cyl((0, 0), .0700, -.0300, .0040, .003), cyl((0, 0), .0420, -.005, .0400, .003), ribs); return bag(cast(.0215, hub, .0195), turned([(.0730, .0540), (.0730, .0590), (.0300, .0590)], "steel_black", 72), turned([(.0420, .0400), (.0520, .0405), (.0520, .0530), (.0400, .0545)], "cast_silver", 48))
def speedo():
    """The small gear box of the speedometer cable, left of the front hub."""
    box = join(.003, cyl((0, 0), .0315, .0428, .0575, .0025), rod((.004, .0510, .018), (.030, .0530, .038), .0062, edge=.001)); return bag(solid(box, .0014, "cast_silver", 9000, 40), turned([(.0095, .0570), (.0130, .0575), (.0130, .0600)], "zinc", 30))
def panel():
    """The plate that closes the rear drum, with the arm that opens the brake shoes."""
    n = 8; web = Field(lambda s, x, z: (lambda o, a: rim(np.maximum(o - .060, .022 - o), np.maximum(np.abs(a) - .0016, np.abs(x + .0400) - .0030), .001))(*folded(s, z, n, .2)), (-.06, -.044, -.06), (.06, -.036, .06)); boss = cyl((.052, .010), .0110, -.0520, -.0330, .0015); anchor = cyl((-.050, .014), .0085, -.0440, -.0330, .001); body = solid(join(.0025, cyl((0, 0), .0690, -.0385, -.0310, .002), cyl((0, 0), .0180, -.0560, -.0320, .0015), boss, anchor, web), .0009, "cast_silver", 46000, 38, exact=True, crisp=True)
    arm = plate([bar_loop([(.052, .010), (.060, -.066)], [.0105, .0070]), ring2(.0040, 16, (.052, .010))], -.0580, -.0535, "zinc", .0004); return bag(body, arm, bolt((.052, -.0580, .010), (0, -1, 0), .006), turned([(.0052, -.0640), (.0052, -.0500), (0, -.0500)], "zinc", 20).move(.060, 0, -.066))
def bar_loop(points, w):
    """Outline of a flat arm with round ends."""
    A, B = np.asarray(points[0], float), np.asarray(points[-1], float); d = unit(B - A); n = np.array((-d[1], d[0])); m = pick(14, 8, 5, 4); f = lambda c, r, s: [c + r * (n * math.cos(t) + d * s * math.sin(t)) for t in np.linspace(0, math.pi, m)]; return np.array(f(B, w[-1], 1) + [p for p in f(A, w[0], -1)[::-1]])
