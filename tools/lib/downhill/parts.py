"""Everything that is bolted to the bike: saddle and post, brakes with levers and hoses, shifter, cables, and the cover on the chainstay."""
from solid import *
from downhill.frame import BB, CHAINSTAY, DOWN_ROWS, RW, SEAT, ST, arm_plan, arm_middle, fr, leg, on_leg, rear, wide
from downhill.fork import ALONG, AXLE, OUT, X, bar_at
from downhill.wheels import FLOTOR, RLOTOR
seat_px = lambda *q: [((290 + x / 8 - 497) * .0021, (485 - 180 - y / 8) * .0021 + .354) for x, y in q]
ST3 = np.array((ST[0], 0, ST[1]))
# ---------------------------------------------------------------- saddle, post, clamp
TOPLINE = np.array(seat_px((66, 392), (80, 372), (110, 355), (240, 325), (400, 290), (560, 250), (700, 215), (850, 175), (960, 145), (1040, 127), (1085, 134), (1108, 152)))
EDGE = np.array(seat_px((66, 396), (130, 430), (250, 460), (330, 464), (400, 436), (470, 400), (560, 348), (700, 292), (850, 246), (960, 222), (1030, 196), (1108, 160)))
WIDE = np.array([(-.4180, .0300), (-.4120, .0480), (-.4000, .0610), (-.3800, .0690), (-.3550, .0712), (-.3300, .0680), (-.3050, .0590), (-.2800, .0475), (-.2500, .0365), (-.2200, .0295), (-.1900, .0245), (-.1650, .0205), (-.1520, .0160), (-.1462, .0105), (-.1436, .0040)])
def saddle_top(s, x):
    """Height of the cover, x = 0 in the middle and 1 at the rim."""
    a, b = np.interp(s, *TOPLINE.T), np.interp(s, *EDGE.T); return b + (a - b) * np.maximum(1 - np.abs(x) ** 2.6, 0) ** .5
def saddle():
    n, m = seg(150, 20), seg(72, 12); t = (1 - np.cos(np.linspace(0, np.pi, n + 1))) / 2; s = WIDE[0, 0] + (WIDE[-1, 0] - WIDE[0, 0]) * t; soft = lambda v: np.convolve(np.pad(v, 4, "edge"), np.hanning(11)[1:-1] / np.hanning(11).sum(), "valid") if LEVEL[0] < 2 else v; w, a, b = soft(np.interp(s, *WIDE.T)), soft(np.interp(s, *TOPLINE.T)), soft(np.interp(s, *EDGE.T)); f = np.linspace(0, np.pi, m + 1); c, h = np.cos(f), np.sin(f); x = np.sign(c) * np.abs(c) ** .80; up = h ** .74
    dent = .0042 * np.exp(-(x[None] * w[:, None] / .0085) ** 2) * (np.clip((s + .395) / .05, 0, 1) * np.clip((-.200 - s) / .05, 0, 1))[:, None]; Z = b[:, None] + (a - b)[:, None] * up[None] - dent; top = np.stack([np.repeat(s[:, None], m + 1, 1), x[None] * w[:, None], Z], -1); y = np.linspace(-1, 1, m + 1); low = np.stack([np.repeat(s[:, None], m + 1, 1), y[None] * w[:, None], b[:, None] + (np.minimum(.013, (a - b) * .55)[:, None] * (1 - np.abs(y) ** 3)[None])], -1)
    skin = Piece(quads(top)[0], "saddle", smooth=70); base = Piece(quads(low)[0], "saddle_base", smooth=60); out = [skin if skin.N[:, :, 2].mean() > 0 else skin.over(), base if base.N[:, :, 2].mean() < 0 else base.over()]
    for i in (0, -1): r = np.concatenate([top[i], low[i][1:-1]]); mid = r.mean(0); q = np.stack([r, np.roll(r, -1, 0), np.repeat(mid[None], len(r), 0)], 1); out.append(Piece(q, "saddle_base", smooth=60))
    skin = out[0]; k = (skin.P[..., 0].min(1) + skin.P[..., 0].max(1)) / 2; tail = k < -.3985; skin.M[tail] = number("saddle_gloss"); mark = (k > -.3985) & (k < -.3925); skin.M[mark] = number("saddle_mark")
    if LEVEL[0] < 2:
        for side in (1, -1):
            for level in (.62, .30):  # seams that hold the panels of the cover together
                q = np.linspace(-.392, -.165, 48); u = level; xx = u * np.interp(q, *WIDE.T); zz = np.interp(q, *EDGE.T) + (np.interp(q, *TOPLINE.T) - np.interp(q, *EDGE.T)) * (1 - u ** 2.5) ** .5; e = .0042 * np.exp(-(xx / .0085) ** 2) * (np.clip((q + .395) / .05, 0, 1) * np.clip((-.200 - q) / .05, 0, 1)); out.append(hose(np.c_[q, xx * side, zz - e - .0001], .00042, "saddle_seam", 6, exact=True, ends=False))
    rails = seat_px((300, 425), (330, 452), (410, 463), (480, 445), (640, 395), (720, 370), (800, 300), (850, 262), (930, 225))
    for side in (1, -1): out.append(hose([(q[0], side * v, q[1]) for q, v in zip(rails, (.030, .026, .0225, .0220, .0220, .0205, .0165, .0140, .0110))], .0035, "rail", 16, 6))
    return bag(*out)
def seatpost():
    o = wide(SEAT, 0) - ST3 * .050; top = np.array(seat_px((604, 470))[0]); L = (top - SEAT) @ ST + .050; tube = turned([(0, 0), (.0150, 0), (.0158, .0012), (.0158, L), (0, L)], "post", 72, .0004).aim(o, ST3)
    plan = poly(seat_px((470, 424), (560, 398), (600, 392), (640, 402), (676, 430), (668, 466), (642, 500), (576, 520), (548, 494), (490, 482), (474, 456)), .002, 4); head = join(.004, slab(plan, -.0150, .0150, .0025), rod((-.292, -.0285, .8800), (-.292, .0285, .8800), .0085, edge=.0012), Tube([(-.3080, .8752, .0300, .0040, .002), (-.2790, .8838, .0300, .0040, .002)])); hole = slab(poly(seat_px((588, 446), (596, 434), (626, 431), (636, 446), (628, 459), (596, 461)), .001), -.05, .05); grooves = [rod((-.3271, k * .0221, .8716), (-.2600, k * .0221, .8925), .0036) for k in (1, -1)]
    out = [tube, solid(cut(.0010, head, hole, *grooves), .0006, "post", 24000, 34)]; d = unit(np.array((.0671, 0, .0209))); n = np.array((-d[2], 0, d[0])); c = np.array((-.2935, 0, .8832))
    for k in (1, -1): lid = cut(.0006, block((0, 0, .0028), (.0165, .0068, .0040), .0018), rod((-.05, 0, 0), (.05, 0, 0), .0036)); out.append(solid(lid, .0005, "bolt", 5000, 34).to(c + (0, k * .0221, 0), d, (0, 1, 0), n))
    out += [screw((-.292, .0285, .8800), (0, 1, 0), .0115, .0045, "steel"), screw((-.292, -.0285, .8800), (0, -1, 0), .0115, .0045, "steel")]; return bag(*out)
def seat_clamp():
    """Collar with a red band and a lever that points to the rear."""
    o = wide(SEAT, 0) + ST3 * .001; back = np.array((-ST[1], 0, ST[0])); back = back if back[0] < 0 else -back; out = [turned([(.0194, -.0135), (.0226, -.0135), (.0232, -.0125), (.0232, -.0100), (.0222, -.0092), (.0222, -.0018), (.0232, -.0010), (.0232, .0012), (.0226, .0022), (.0160, .0022)], "bolt", 72, .0005).aim(o, ST3), turned([(.0223, -.0090), (.0231, -.0088), (.0231, -.0022), (.0223, -.0020)], "anodized_red", 72, .0002).aim(o, ST3)]
    lug = solid(cut(.0008, block((0, 0, 0), (.0062, .0105, .0066), .002), block((0, 0, 0), (.02, .0011, .02), 0)), .0005, "bolt", 5000, 34); at = o - ST3 * .0056 + back * .0262; out += [lug.to(at, back, (0, 1, 0), ST3), turned([(0, -.0185), (.0052, -.0185), (.0058, -.0178), (.0058, -.0110), (.0024, -.0105), (.0024, .0110), (.0066, .0115), (.0066, .0175), (0, .0182)], "bolt", 40, .0005).move(*at)]
    blade = np.array([at + (0, .0145, 0) + back * u + ST3 * v for u, v in ((-.002, 0), (.012, -.002), (.026, -.007), (.036, -.0095))]); out.append(hose(blade + np.array([(0, w, 0) for w in (0, .001, .0005, -.002)]), [.0052, .0047, .0052, .0058], "bolt", 20, 8, section=np.c_[np.cos(np.linspace(0, 2 * np.pi, 20, endpoint=False)) * 1.15, np.sin(np.linspace(0, 2 * np.pi, 20, endpoint=False)) * .62], up=(0, 1, 0))); return bag(*out)
def badge():
    """Small metal shield on the front of the head tube, with the mountain of the maker standing out."""
    from downhill.livery import peak
    from downhill.frame import AHEAD, DOWN
    up, ahead = np.array((-DOWN[0], 0, -DOWN[1])), np.array((AHEAD[0], 0, AHEAD[1])); r = .0262; shield = poly([(-.0125, .0165), (.0125, .0165), (.0125, -.0050), (0, -.0190), (-.0125, -.0050)], .0025); mark = peak((0, .0020), .0205); skin = lambda d: Field(lambda s, x, z: np.hypot(s, x) - r - d, (0, -.016, -.022), (.034, .016, .022)); face = Field(lambda s, x, z: shield(x, z), (.0, -.016, -.022), (.034, .016, .022)); sign = Field(lambda s, x, z: mark(x, z), (.0, -.016, -.022), (.034, .016, .022)); border = Field(lambda s, x, z: np.abs(shield(x, z) + .0011) - .0005, (.0, -.016, -.022), (.034, .016, .022))
    plate_ = solid(join(0, within(.0003, face, skin(.0010)), within(.0002, sign, skin(.0015)), within(.0002, border, skin(.0014))), .00025, "badge", 14000, 34); at = leg(.0785, 0, -.006); return plate_.to(at, ahead, (0, 1, 0), up)
# ---------------------------------------------------------------- brakes
def caliper():
    """Lies over the disc: s = along its rim, z = distance from the axle, x = away from the disc towards the bolts."""
    plan = poly([(-.0290, .0845), (-.0235, .0785), (.0235, .0785), (.0290, .0845), (.0310, .1000), (.0240, .1165), (-.0240, .1165), (-.0310, .1000)], .004); small = poly([(-.0275, .0855), (-.0220, .0795), (.0220, .0795), (.0275, .0855), (.0295, .1000), (.0235, .1160), (-.0235, .1160), (-.0295, .1000)], .004)
    a = join(.0025, slab(plan, .0034, .0180, .0022), slab(small, -.0165, -.0034, .0022)); bridge = block((0, .0008, .1105), (.0250, .0172, .0060), .0030); pots = [rod((k * .0125, .010, .0932), (k * .0125, .0212, .0932), .0100, edge=.0014) for k in (1, -1)] + [rod((k * .0125, -.0192, .0932), (k * .0125, -.010, .0932), .0098, edge=.0014) for k in (1, -1)]
    ears = [f for k in (1, -1) for f in (rod((k * .0371, .0155, .0987), (k * .0371, .0155, .1072), .0082, edge=.0010), block((k * .0300, .0145, .1032), (.0085, .0068, .0040), .0025))]; body = join(.003, a, bridge, *pots, *ears); window = block((0, .0004, .112), (.0170, .0094, .0125), .001)
    body = cut(.0008, body, window, block((0, 0, .09), (.05, .0032, .0130), 0), *[rod((k * .0371, .0155, .09), (k * .0371, .0155, .12), .0032) for k in (1, -1)], *[rod((k * .0125, .0204, .0932), (k * .0125, .03, .0932), .0078) for k in (1, -1)]); p = solid(body, .0006, "caliper", 52000, 34); on = (p.N[:, :, 1].mean(1) > .9) & (p.P[..., 1].mean(1) > .0165) & (np.abs(p.P[..., 0]).max(1) < .0275) & (p.P[..., 2].min(1) > .1030); out = [p]
    p.M[on] = number("caliper_label"); p.U[on] = np.stack([(.0275 - p.P[..., 0]) / .055, (p.P[..., 2] - .1030) / .0137], -1)[on]
    for k in (1, -1):
        out += [turned([(.0030, .0200), (.0072, .0200), (.0076, .0206), (.0076, .0212), (.0068, .0214), (.0060, .0206), (0, .0204)], "anodized_red" if k > 0 else "bolt", 48, .0002).move(k * .0125, 0, .0932), turned([(0, -.0204), (.0060, -.0204), (.0066, -.0198), (.0066, -.0190)], "bolt", 40, .0002).move(k * .0125, 0, .0932)]
        out += [turned([(.0033, .1072), (.0068, .1072), (.0070, .1076), (.0070, .1084), (.0033, .1086)], "steel", 36, .0002).to((k * .0371, .0155, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), screw((k * .0371, .0155, .1085), (0, 0, 1), .0098, .0052, "steel"), screw((k * .0238, .0176, .1105), (0, 1, 0), .0066, .0024, "steel", .5)]
        out.append(plate([rounded2([(-.0148, .0842), (.0148, .0842), (.0155, .1000), (-.0155, .1000)], .002)], *((.0011, .0032) if k > 0 else (-.0032, -.0011)), "pad", .0003))
        base = [block((0, k * .0068, .1172), (.0168, .0040, .0009), .0004)]; ribs = [block((-.0160 + i * .0053, k * .0068, .1232), (.0007, .0046, .0068), .0005) for i in range(7)]; out.append(solid(join(.0006, *base, *ribs, block((0, k * .0036, .1100), (.0140, .0008, .0080), .0003)), .0004, "fins", 9000, 34))
    n = np.array((.0325, .0100, .1105)); out += [turned([(0, -.0058), (.0046, -.0058), (.0050, -.0052), (.0050, .0052), (.0046, .0058), (.0030, .0060), (.0030, .0085), (0, .0088)], "steel", 32, .0003).to(n, (1, 0, 0), (0, 0, 1), (0, -1, 0)), turned([(.0030, 0), (.0034, .0005), (.0034, .0100), (.0029, .0106), (.0029, .0170), (0, .0172)], "bolt", 28, .0003).aim(n + (.0035, 0, 0), (1, 0, 0))]; return bag(*out), n + (.0195, 0, 0)
def on_front(p): a, o = (np.array((q[0], 0, q[1])) for q in (ALONG, OUT)); f = lambda q: q[..., :1] * a + q[..., 1:2] * np.array((0, 1., 0)) + q[..., 2:] * o + np.array((AXLE[0], FLOTOR, AXLE[1])); return (on_leg(p.to((AXLE[0], FLOTOR, AXLE[1]), a, (0, 1, 0), o)) if isinstance(p, Piece) else (lambda q: np.array([leg(*v) for v in np.atleast_2d(q)]))(f(np.asarray(p, float))))
REAR = math.radians(66)
RT, RR = np.array((math.sin(REAR), 0, -math.cos(REAR))), np.array((math.cos(REAR), 0, math.sin(REAR)))
def on_rear(p): o = np.array((RW[0], RLOTOR, RW[1])); return p.to(o, RT, (0, 1, 0), RR) if isinstance(p, Piece) else np.atleast_2d(p) @ np.array([RT, (0, 1, 0), RR]) + o
def rear_mount():
    """The bracket that carries the rear caliper on two tabs of the swingarm."""
    from downhill.frame import CALIPER_FEET
    P1, P2 = (np.array(RW) + (RR * .0985 + RT * k * .0371)[[0, 2]] for k in (-1, 1)); arc = lambda r, a, b, n: [tuple(np.array((-.5665, .4500)) + r * np.array((math.cos(math.radians(t)), math.sin(math.radians(t))))) for t in np.linspace(a, b, n)]
    plan = poly(arc(.0505, 172, 348, 13) + arc(.0385, 340, 180, 13), .002, 3); y = RLOTOR + .0155; body = join(.004, slab(plan, y - .0048, y + .0040, .0015), *[rod((*(p - RR[[0, 2]] * .0150),)[:1] + (y,) + (*(p - RR[[0, 2]] * .0150),)[1:], (*p,)[:1] + (y,) + (*p,)[1:], .0082, edge=.0010) for p in (P1, P2)], *[rod(wide(c, y - .0055), wide(c, y + .0045), .0092, edge=.0012) for c in CALIPER_FEET])
    out = [solid(cut(.0007, body, *[rod(wide(c, y - .02), wide(c, y + .02), .0032) for c in CALIPER_FEET]), .0006, "caliper", 22000, 34)]; return bag(*out, *[screw(wide(c, y - .0053), (0, -1, 0), .0098, .0048, "steel") for c in CALIPER_FEET])
def brakes():
    """Front caliper, rear caliper with its bracket, and where the two hoses begin."""
    c, end = caliper(); return on_front(c), bag(on_rear(c), rear_mount()), on_front(end)[0], on_rear(end)[0]
def on_bar(x, tilt):
    """Place and directions of something that sits on the handlebar: forward and down by `tilt` degrees, outwards, up."""
    o, ax = bar_at(x); f = np.array((math.cos(math.radians(tilt)), 0, -math.sin(math.radians(tilt)))); f = unit(f - ax * (f @ ax)); u = np.cross(f, ax); return o, f, ax, u if u[2] > 0 else -u
def lever():
    """Brake lever: s = forward, x = outwards, z = up, around the middle of the handlebar."""
    clamp = rod((0, -.0065, 0), (0, .0065, 0), .0160, edge=.0014); neck = block((.0175, 0, -.0005), (.0130, .0070, .0078), .003); tube = rod((.0305, -.0450, -.0015), (.0285, .0270, -.0015), .0088, .0100, edge=.0016); tank = block((.0300, -.0165, .0075), (.0110, .0225, .0062), .0035); ears = slab(poly([(.0205, .0140), (.0370, .0140), (.0395, .0235), (.0350, .0310), (.0260, .0300)], .003), -.0110, .0105, .0018, "z"); body = join(.004, clamp, neck, tube, tank, ears)
    body = cut(.0009, body, rod((0, -.05, 0), (0, .05, 0), .0111), block((-.012, 0, 0), (.006, .02, .0007), 0), slab(poly([(.0260, .0190), (.0420, .0150), (.0440, .0400), (.0240, .0400)], .001), -.0058, .0058, 0, "z"), rod((-.0135, -.0, -.03), (-.0135, 0, .03), .0024)); out = [solid(body, .0006, "lever_body", 40000, 34)]
    path = [(.0315, .0235), (.0395, .0350), (.0470, .0540), (.0492, .0740), (.0480, .0900), (.0502, .1020)]; blade = slab(bar(curve_part(np.c_[np.array(path), np.zeros(6)], False, 6)[:, :2], np.interp(np.linspace(0, 5, 31), range(6), (.0064, .0050, .0040, .0037, .0038, .0046))), -.0052, .0052, .0019, "z"); blade = cut(.0007, blade, *[rod((.03, y, 0), (.07, y, 0), .0027) for y in (.0560, .0650, .0740)], rod((.0315, .0235, -.02), (.0315, .0235, .02), .0030)); out.append(solid(blade, .00055, "lever_blade", 20000, 34))
    out += [screw((.0315, .0235, .0104), (0, 0, 1), .0088, .0020, "bolt"), screw((.0315, .0235, -.0109), (0, 0, -1), .0088, .0020, "bolt"), hose([(.0285, .0265, -.0012), (.0385, .0325, -.0012)], .0026, "steel", 14), screw((-.0135, 0, .0085), (0, 0, 1), .0080, .0042, "bolt")]
    lid = rounded2([(.0205, -.0375), (.0395, -.0375), (.0395, .0045), (.0205, .0045)], .004); top = plate([lid], .0134, .0152, "lever_label", .0006).to((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); on = top.N[:, :, 2].mean(1) > .9; top.U = np.stack([(top.P[..., 1] + .0375) / .042, (top.P[..., 0] - .0205) / .019], -1); top.M[~on] = number("lever_body"); out += [top] + [screw((x, y, .0151), (0, 0, 1), .0042, .0006, "steel", .5) for x, y in ((.0232, -.0348), (.0368, .0018))]
    t = np.linspace(0, 2 * np.pi, seg(96, 16), endpoint=False); out += [plate([(.0062 + .0004 * np.sign(np.sin(t * 12)))[:, None] * np.c_[np.cos(t), np.sin(t)]], .0285, .0345, "anodized_red", .0005).move(.0285, 0, -.0015), turned([(0, -.0660), (.0028, -.0660), (.0032, -.0650), (.0034, -.0560), (.0046, -.0555), (.0046, -.0490), (.0052, -.0485), (.0052, -.0445)], "bolt", 32, .0003).move(.0305, 0, -.0015)]; return bag(*out), np.array((.0305, -.0655, -.0015))
def shifter():
    clamp = rod((0, -.0045, 0), (0, .0045, 0), .0150, edge=.0012); pod = rod((.0050, .0010, -.0120), (.0050, .0010, -.0310), .0190, .0180, edge=.0040); nose = block((.0135, -.0130, -.0210), (.0095, .0130, .0070), .0045); body = join(.005, clamp, block((.0030, 0, -.0140), (.0085, .0045, .0060), .002), pod, nose); body = cut(.0008, body, rod((0, -.05, 0), (0, .05, 0), .0111), block((-.012, 0, 0), (.006, .02, .0007), 0), slab(ring_flat((.0050, .0010), .0135, .0128), -.0330, -.0302, 0, "z")); p = solid(body, .0006, "lever_body", 26000, 34); on = (p.N[:, :, 2].mean(1) < -.9) & (p.P[..., 2].mean(1) < -.0300) & (np.hypot(p.P[..., 0] - .0050, p.P[..., 1] - .0010).max(1) < .0127); p.M[on] = number("shifter_label"); p.U[on] = np.stack([(p.P[..., 1] + .0117) / .0254, .5 - (p.P[..., 0] - .0050) / .0254], -1)[on]
    big = slab(bar([(.0050, .0010), (-.0110, .0120), (-.0230, .0260), (-.0290, .0390)], [.0075, .0052, .0056, .0088]), -.0345, -.0312, .0012, "z"); small = slab(bar([(.0050, .0010), (.0180, .0130), (.0205, .0270), (.0170, .0380)], [.0070, .0048, .0048, .0072]), -.0275, -.0246, .0011, "z"); pads = [solid(cut(.0006, f, *[block((c[0] + d * k, c[1] + e * k, c[2]), (.0060, .0004, .0012), 0) for k in (-.0045, -.0015, .0015, .0045)]), .0005, "lever_blade", 7000, 34) for f, c, (d, e) in ((big, (-.0290, .0390, -.0345), (0, 1)), (small, (.0170, .0380, -.0275), (0, 1)))]
    barrel = turned([(0, -.0470), (.0026, -.0470), (.0030, -.0460), (.0030, -.0380), (.0046, -.0375), (.0050, -.0365), (.0050, -.0280), (.0044, -.0270), (.0044, -.0250)], "anodized_red", 32, .0004).move(.0140, 0, -.0210); return bag(p, *pads, screw((.0050, .0010, -.0340), (0, 0, -1), .0100, .0022, "bolt"), screw((-.0135, 0, .0050), (0, 0, 1), .0070, .0036, "bolt"), barrel), np.array((.0140, -.0465, -.0210))
def ring_flat(c, r0, r1): return Flat(lambda a, b: np.maximum(np.hypot(a - c[0], b - c[1]) - r0, r1 - np.hypot(a - c[0], b - c[1])), np.array(c) - r0, np.array(c) + r0)
# ---------------------------------------------------------------- hoses and cables
def tube_point(X_, side, lift):
    """A place on the underside of the down tube: X_ = where along it (pixels of the enlarged side photo), side = to the left, lift = above the metal."""
    R = np.array([q[:4] for q in DOWN_ROWS]); o = np.argsort(R[:, 0]); g = lambda k, x: np.interp(x, R[o, 0], R[o, k]); a, b = (np.array(fr(x, g(1, x))) for x in (X_ + 4, X_ - 4)); d = unit(a - b); n = np.array((d[1], -d[0])); c = np.array(fr(X_, g(1, X_))) + n * (g(3, X_) * .000525 + lift); return np.array((c[0], side, c[1]))
def cables(front_end, rear_end, gear_end):
    """Hose of the front brake from the left lever; then rear brake and gears from the right side, around the head and along the down tube."""
    out = []; at = lambda f, p: np.asarray(p) @ np.array([f[1], f[2], f[3]]) + f[0]; L, Rr, Sh = on_bar(.232, 38), on_bar(-.232, 38), on_bar(-.196, 38); a0, a1 = at(L, LEVER_END), at(L, LEVER_END + (0, -.040, 0)); b0, b1 = at(Rr, LEVER_END), at(Rr, LEVER_END + (0, -.045, 0)); c0, c1 = at(Sh, SHIFT_END), at(Sh, SHIFT_END + (0, -.035, 0))
    def run(points, r, mat, clips=()): out.append(hose(points, r, mat, 12, 10, ends=True))
    near = on_front(np.array([(.080, .0120, .108), (.105, .0180, .100)])); run([a0, a1, leg(-.010, .075, .110), leg(.130, .066, .105), leg(.270, .060, .066), leg(.350, .0640, .040), leg(.420, X - .021, .012), leg(.520, X - .0225, .002), leg(.590, X - .0215, -.012), near[1], near[0], front_end], .0025, "hose_black"); first = out.pop()
    under = [tube_point(x, .0085, .0032) for x in (1040, 960, 860, 700, 600, 500, 400)]; gear = [tube_point(x, -.0020, .0030) for x in (1030, 960, 860, 700, 600, 500, 400)]; B = np.array((BB[0], 0, BB[1]))
    stay = lambda q, x, z: np.array((q, x, z)); run([b0, b1, leg(-.030, -.060, .120), leg(.075, .012, .135), leg(.175, .056, .070), leg(.205, .044, .012), leg(.205, .022, -.030)] + under + [B + (.004, .012, -.0300), B + (-.040, .024, -.0060), stay(-.240, .0360, .3560), stay(-.300, .0428, .3300), stay(-.385, .0505, .3300), stay(-.470, .0580, .3340), stay(-.505, .0655, .3500), stay(-.516, .0745, .3830), stay(-.512, .0780, .4080), rear_end + RT * .020 - RR * .006, rear_end], .0025, "hose_black")
    run([c0, c1, leg(-.020, -.040, .100), leg(.080, .020, .112), leg(.170, .046, .060), leg(.200, .034, .008), leg(.205, .012, -.030)] + gear + [B + (.004, -.002, -.0290), B + (-.040, -.014, -.0060), stay(-.240, -.0350, .3560), stay(-.300, -.0428, .3290), stay(-.385, -.0505, .3290), stay(-.480, -.0600, .3320), stay(-.560, -.0720, .3240), stay(-.625, -.0850, .2930), stay(-.6430, -.0935, .2920), stay(-.6400, -.0945, .3080), gear_end + np.array((-.018, 0, -.030)), gear_end], .0021, "cable_black")
    for x in (930, 780, 560, 440):  # clips that hold both on the frame
        p, q = tube_point(x, .0032, .0030), tube_point(x + 8, .0032, .0030); d = unit(q - p); n = unit(np.cross(d, (0, 1, 0))); n = n if n[2] < 0 else -n; clip = solid(cut(.0004, block((0, 0, 0), (.0048, .0110, .0036), .0016), rod((-.02, .0053, -.0003), (.02, .0053, -.0003), .0026), rod((-.02, -.0052, -.0003), (.02, -.0052, -.0003), .0022)), .0004, "bolt", 2500, 34); out += [clip.to(p, d, (0, 1, 0), n), screw(p + n * .0034, n, .0052, .0012, "steel", .5, style="dome")]
    return first, bag(*out)
# ---------------------------------------------------------------- cover on the right chainstay
def stay_guard():
    """Neoprene sleeve against the slap of the chain, closed with velcro underneath and held by two straps."""
    lo = lambda X_, Y: rear(X_, Y, -np.interp(X_, (237, 440, 600, 800, 1000, 1130, 1263), (.081, .076, .069, .0615, .053, .0465, .0368))); plan = arm_plan(); area_ = poly([lo(514, 474), lo(700, 481), lo(900, 487), lo(1036, 492), lo(1052, 560), lo(1040, 642), lo(900, 634), lo(700, 622), lo(506, 614)], .001)
    def around(grow, soft=0.):
        def fn(s, x, z): p = plan(s, z) - grow; c, t = arm_middle(s, z); wave = soft * (np.sin(s * 410 + z * 90) * .5 + np.sin(s * 173 - z * 260 + 1.3) * .5); return rim(p, np.abs(-x - c) - t * (.72 + .28 * np.clip(-p / .0115, 0, 1)) - grow - wave, .0035)
        return Field(fn, (plan.lo[0], -.096, plan.lo[1]), (plan.hi[0], -.028, plan.hi[1]))
    line = bar([lo(530, 583), lo(700, 592), lo(900, 602), lo(1030, 606)], .00045); body = within(.0016, around(.0030, .00045), slab(area_, -.1, -.02)); body = cut(.0009, body, within(0, slab(line, -.12, 0), Field(lambda s, x, z: -(-x - arm_middle(s, z)[0] - .0085), (-.7, -.12, .3), (-.1, 0, .6)))); out = [solid(body, .0007, "neoprene", 30000, 40)]
    for X0 in (552, 966): strap = poly([lo(X0 - 9, 440), lo(X0 + 9, 440), lo(X0 + 7, 680), lo(X0 - 11, 680)], 0); out.append(solid(within(.0006, around(.0041), slab(strap, -.12, -.01)), .0005, "strap", 7000, 34))
    return bag(*out)
LEVER_END, SHIFT_END = np.array((.0305, -.0655, -.0015)), np.array((.0140, -.0465, -.0210))
def controls():
    l, _ = lever(); s, _ = shifter(); out = []
    for x in (.232, -.232): o, f, ax, u = on_bar(x, 38); out.append(l.to(o, f, ax, u))
    o, f, ax, u = on_bar(-.196, 38); return bag(*out, s.to(o, f, ax, u))
