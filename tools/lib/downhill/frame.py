"""Main frame, swingarm, links, and coil shock of the downhill bike. Sizes were read from photos: fr() turns places in an enlarged side photo into metres."""
from solid import *
RW, FW, WHEEL, BB = np.array((-.612, .354)), np.array((.612, .354)), .354, np.array((-.163, .362))
MAIN, TOP, NOSE, EYE, LOW = np.array((-.203, .398)), np.array((-.137, .556)), np.array((-.0173, .522)), np.array((-.0405, .5965)), np.array((-.208, .4445))  # pivots: swingarm, swingarm to link, link to frame, both ends of the shock
HEAD, DOWN, AHEAD = np.array((.2577, .9718)), np.array((.4478, -.8942)), np.array((.8942, .4478))  # line of the fork legs: a point on it, down along it, forward across it
fr = lambda X, Y: (.000525 * X - .2982, .9945 - .000525 * Y)
rows = lambda *q: [(*fr(X, Y), a / 1000, b * .000525, r / 1000, *c) for X, Y, a, b, r, *c in q]
def leg(t, x=0., p=0.): q = HEAD + DOWN * t + AHEAD * p; return np.array((q[0], x, q[1]))
D3, N3 = np.array((DOWN[0], 0, DOWN[1])), np.array((AHEAD[0], 0, AHEAD[1]))
def on_leg(piece, x=0.): return piece.to(leg(0, x), D3, (0, 1, 0), N3)  # local s = down the leg, z = forward
wide = lambda c, x: np.array((c[0], x, c[1]))
def across(c, r, h, edge=.0008, **q): return rod(wide(c, -h), wide(c, h), r, edge=edge, **q)
ST = np.array((-.4337, .9011))  # up along the seat tube
SEAT = np.array(fr(176, 505))
DOWN_ROWS = ((1128, 226, 23, 48, 14), (1070, 246, 25, 53, 15), (1010, 276, 26, 55, 15), (962, 326, 27, 54.5, 16), (927, 388, 27.5, 53, 16), (880, 472, 27.5, 52, 16), (830, 558, 27.5, 51, 16), (756, 692, 27.5, 49, 16), (700, 790, 28, 46, 16), (660, 862, 28.5, 45, 16), (603, 930, 30, 45, 16), (533, 1000, 33, 43.5, 16), (430, 1072, 37, 45, 16), (340, 1130, 40, 47, 16), (296, 1168, 40.5, 44, 16), (262, 1200, 40.5, 39, 16))
def main_frame():
    top = Tube(rows((1088, 128, 23, 50, 12), (1010, 186, 24, 56, 12), (908, 240, 24, 57, 12), (750, 339, 23.5, 52, 12), (666, 398, 22.5, 49, 12), (585, 459, 21, 42, 11), (509, 518, 19.5, 35, 11), (430, 574, 18, 31, 11), (360, 624, 17.5, 28.5, 11), (301, 670, 17.5, 27, 11), (268, 696, 17, 26, 11)), section=crest(.70, .62, .005))
    down = Tube(rows(*DOWN_ROWS), section=crest(.74, .74, .012))
    seat = rod(wide(SEAT + ST * .004, 0), wide(np.array(fr(292, 748)), 0), .0193, edge=.0006); brace = Tube(rows((476, 512, 12, 24, 9), (430, 532, 12, 22, 9), (370, 548, 12.5, 21.5, 9), (300, 551, 13, 22, 9), (240, 545, 13.5, 24, 9), (205, 542, 14, 26, 9)), section=crest(.7, .7, .005))
    fork = Tube(rows((282, 700, 21, 33, 9), (288, 735, 30, 31, 8), (294, 775, 41, 33, 7), (300, 830, 43, 34, 7), (314, 900, 43, 36, 7), (330, 990, 43, 41, 7), (342, 1060, 42.5, 44, 8), (330, 1112, 41.5, 42, 8), (306, 1150, 40, 33, 8)))
    gate = Field(lambda s, x, z: (lambda u: _pill(x, u, .0315, .098, .024))((s + .134) * .19 + (z - .5105) * .98), (-.3, -.032, .39), (.0, .032, .63))
    head0, head1 = leg(.022, 0, -.006), leg(.134, 0, -.006); head = join(.006, rod(head0, head1, .0250, .0282, edge=.0012), rod(leg(.022, 0, -.006), leg(.034, 0, -.006), .0272, edge=.0015), rod(leg(.119, 0, -.006), leg(.134, 0, -.006), .0305, edge=.0015))
    nose = join(.010, across(NOSE, .0165, .0425, .0012), slab(poly([fr(498, 992), fr(516, 908), fr(548, 882), fr(600, 868), fr(652, 832), fr(662, 852), fr(612, 916), fr(558, 966), fr(520, 1000)], .004), -.0355, .0355, .005)); shell = join(.012, across(BB, .0252, .0415, .0010), across(MAIN, .0155, .0305, .0010), slab(poly([MAIN + (-.006, -.010), MAIN + (.004, .013), (-.100, .420), (-.080, .4085), BB + (.0135, -.0212), BB + (-.012, -.018)], .003), -.0285, .0285, .004))
    def seam(tube): return lambda s, x, z: tube.around(s, x, z)
    round_seat = lambda s, x, z: np.arctan2(x, (s - SEAT[0]) * ST[1] - (z - SEAT[1]) * ST[0]) * .0193
    lower = cut(.0045, fork, gate); body = join(.0022, join(.009, down, shell), top, head, brace, seat, lower, nose)
    beads = [weld(top, head, .0052, seam(top)), weld(down, head, .0054, seam(down)), weld(brace, seat, .0042, seam(brace), .0044), weld(brace, top, .0040, seam(brace), .0044), weld(top, seat, .0054, seam(top)), weld(seat, lower, .0042, round_seat, .0046), weld(down, lower, .0050, seam(down)), weld(nose, down, .0052, lambda s, x, z: x + s), weld(top, down, .0044, lambda s, x, z: x)]
    bores = [across(BB, .0205, .06, 0), across(MAIN, .0075, .06, 0), across(NOSE, .0095, .06, 0), rod(leg(0, 0, -.006), leg(.16, 0, -.006), .0225), rod(wide(SEAT + ST * .03, 0), wide(np.array(fr(292, 720)), 0), .0160)]; slot = block(wide(SEAT - ST * .012, 0) + (-.02, 0, .008), (.016, .0012, .022), .001)
    if LEVEL[0]: return solid(cut(.0008, join(.0012, body, *beads), *bores, slot), .00085, "frame", 150000, 34)
    return bag(solid(cut(.0008, body, *bores, slot), .00085, "frame", 150000, 34), solid(cut(0, join(0, *beads), *bores), .00042, "frame", 120000, 34, out_of=body))
def _pill(a, b, ha, hb, r): p, q = np.abs(a) - ha + r, np.abs(b) - hb + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
def rear(X, Y, x=-.07): f = 5.2 / (5.2 + x); px, py = 721 + (150 + X / 5 - 721) / f, 245 + (380 + Y / 5 - 245) / f; return (px - 497) * .0021, (485 - py) * .0021 + .354
def arm_plan():
    """Side view of the swingarm: one forging with a window in it, read from the side photo."""
    up = lambda X, Y: rear(X, Y, -np.interp(X, (237, 430, 560, 712, 914, 1113, 1240, 1391), (.081, .079, .0755, .0705, .065, .062, .0615, .0625))); lo = lambda X, Y: rear(X, Y, -np.interp(X, (237, 440, 600, 800, 1000, 1130, 1263), (.081, .076, .069, .0615, .053, .0465, .0368))); at = lambda c, r, *a: [tuple(c + r * np.array((math.cos(math.radians(k)), math.sin(math.radians(k))))) for k in a]
    outer = poly([*at(TOP, .0140, 20, 75, 118), up(1240, 86), up(1100, 149), up(900, 235), up(700, 324), up(500, 412), up(400, 452), *at(RW, .0205, 65, 105, 145, 185, 225, 265), lo(330, 594), lo(420, 590), lo(520, 600), lo(700, 609), lo(900, 620), lo(1030, 628), lo(1110, 616), lo(1175, 574), lo(1232, 505), *at(MAIN, .0165, -52, -10, 32), (-.1950, .4260), (-.1945, .4560), (-.1850, .4920), (-.1730, .5185), (-.1550, .5355), *at(TOP, .0140, -78, -30)], curve=5)
    window = poly([up(560, 473), up(700, 388), up(900, 303), up(1100, 218), up(1188, 184), up(1218, 200), lo(1206, 300), lo(1184, 378), lo(1152, 440), lo(1104, 484), lo(1035, 498), lo(860, 492), lo(700, 487)], .0035); return outer.cut(window, .001)
SEATSTAY = (-.612, -.545, -.485, -.42, -.335, -.2514, -.200, -.137), (.0810, .0790, .0755, .0705, .0650, .0620, .0615, .0625), (.0065, .0080, .0088, .0094, .0096, .0088, .0076, .0050), (.354, .383, .409, .438, .475, .511, .5275, .556)
CHAINSTAY = (-.612, -.545, -.470, -.385, -.300, -.2465, -.227, -.203), (.0810, .0760, .0690, .0615, .0530, .0465, .0405, .0368), (.0065, .0092, .0106, .0106, .0092, .0076, .0066, .0060), (.354, .3565, .352, .349, .347, .352, .378, .398)
def arm_middle(s, z):
    """Where the middle of the forging lies (metres from the middle of the bike) and half its thickness."""
    a, b = ([np.interp(s, q[0], v) for v in q[1:]] for q in (SEATSTAY, CHAINSTAY)); w = np.clip((z - b[2]) / np.maximum(a[2] - b[2], .012), 0, 1) ** 1.5; return b[0] + (a[0] - b[0]) * w, b[1] + (a[1] - b[1]) * w
def swingarm():
    plan = arm_plan()
    def sheet(s, x, z): p = plan(s, z); c, t = arm_middle(s, z); return rim(p, np.abs(np.abs(x) - c) - t * (.62 + .38 * np.clip(-p / .0115, 0, 1)), .0028)
    side = Field(sheet, (plan.lo[0], -.092, plan.lo[1]), (plan.hi[0], .092, plan.hi[1])); ears = [slab(round_(TOP, .0140), .0572, .0678, .0012).both(), slab(round_(MAIN, .0165), .0310, .0428, .0012).both(), slab(round_(RW, .0200), .0752, .0872, .0015).both()]
    hold = join(.004, slab(round_(LOW, .0125), .0145, .0225, .001).both(), Tube([(*LOW, .006, .0110, .003, .0190), (LOW[0] - .003, LOW[1] - .001, .010, .0115, .004, .028), (-.2110, .4440, .0040, .0110, .003, .0385)], sides=2)); bridge = Tube([(-.2280, .446, .042, .0050, .004), (-.2360, .428, .042, .0060, .004), (-.2360, .408, .040, .0058, .004)])
    body = join(.005, side, *ears, hold, bridge); tabs = [Tube([(c[0], c[1], .0042, .0088, .003, .0802), (c[0] + .001, c[1] - .012, .0050, .0100, .003, .0800), (c[0] + .002, c[1] - .028, .0060, .0115, .003, .0798)], sides=1, end=.002) for c in CALIPER_FEET] + [rod(wide(c, .0760), wide(c, .0844), .0088, edge=.001) for c in CALIPER_FEET]
    left = join(.004, body, *tabs); bores = [across(TOP, .0062, .2, 0), across(MAIN, .0072, .2, 0), across(RW, .0066, .2, 0), across(LOW, .0040, .0245, 0), rod(wide(TOP, .0640), wide(TOP, .08), .0098).both(), *[rod(wide(c, .07), wide(c, .1), .0030) for c in CALIPER_FEET]]
    return solid(cut(.0007, left, *bores), .00085, "swingarm", 120000, 34)
CALIPER_FEET = [np.array((-.5830, .4035)), np.array((-.5480, .4040))]  # tabs for the rear brake
def link_plan():
    k, u = .124 / 529., unit(NOSE - TOP); v = np.array((-u[1], u[0])); a0 = math.atan2(-27, 528); c, s = math.cos(-a0), math.sin(-a0)
    def px(*q): return [tuple(TOP + u * ((x - 100) * c - (527 - y) * s) * k + v * ((x - 100) * s + (527 - y) * c) * k) for x, y in q]
    return px, k
def links():
    """The cast link, traced from a photo of the spare part. The same one sits on both sides."""
    px, k = link_plan(); eyes = [round_(px((x, y))[0], r * k) for x, y, r in ((100, 527, 53), (431, 243, 43), (628, 500, 73))]
    body = poly(px((62, 488), (112, 428), (172, 384), (250, 322), (330, 262), (392, 214), (431, 200), (468, 224), (520, 290), (570, 350), (622, 402), (672, 440), (700, 486), (694, 535), (655, 570), (610, 566), (560, 548), (470, 531), (400, 523), (330, 517), (270, 513), (235, 526), (200, 549), (168, 570), (135, 580), (96, 580), (60, 556), (48, 524)), curve=6)
    window = poly(px((402, 292), (462, 292), (528, 392), (514, 420), (330, 362), (322, 342)), .0022); inner = poly(px((388, 268), (474, 268), (556, 398), (528, 440), (318, 380), (296, 340)), .003); plan = body
    for e in eyes: plan = plan.join(e, .004)
    b = join(.003, slab(plan, -.0055, .0055, .0014), *[slab(e, -w, w, .0010) for e, w in zip(eyes, (.0066, .0070, .0070))]); arm = slab(poly(px((150, 470), (260, 400), (330, 420), (480, 465), (560, 478), (540, 520), (400, 505), (250, 495), (190, 520)), .003), .0045, .0074, .0016); b = join(.004, b, arm)
    b = cut(.0014, b, slab(inner, .0035, .02), slab(inner, -.02, -.0035), slab(window, -.02, .02)); b = cut(.0007, b, slab(round_(TOP, 45 * k), -.0046, .02), slab(round_(px((431, 243))[0], 31 * k), .0032, .02), slab(round_(NOSE, 60 * k), -.0050, .02), *[slab(round_(c, r * k), -.02, .02) for c, r in ((TOP, 34), (px((431, 243))[0], 18), (NOSE, 52))])
    return solid(b, .0004, "link", 24000, 34).move(0, .0505, 0)
def pivots():
    """Axles, bearings, and caps of the four joints."""
    out = []; px, k = link_plan(); eye = px((431, 243))[0]
    def bearing(c, x, r, inside, w): return [turned([(inside, 0), (inside + .0016, 0), (inside + .0018, -.0004), (inside + .0018, -w)], "steel", 40, .0002).move(c[0], x, c[1]), turned([(inside + .0019, -.0005), (r - .0019, -.0005)], "seal", 40, 0).move(c[0], x, c[1]), turned([(r - .0018, -w), (r - .0018, -.0004), (r - .0016, 0), (r, 0)], "steel", 40, .0002).move(c[0], x, c[1])]
    def cap(c, x, r, h=.0030, key=.32):
        """The flat cap with three notches from the photo."""
        t = np.linspace(0, 2 * np.pi, seg(108, 24), endpoint=False); notch = np.abs((t / (2 * np.pi) * 3 + .1) % 1 - .5) < .075; q = np.where(notch, r * .80, r)[:, None] * np.c_[np.cos(t), np.sin(t)]; hexa = hexagon(r * key)
        return [plate([q, ring2(r * .62, 48)], 0, h * .8, "bolt", .0005), turned([(r * .62, h * .78), (r * .60, h * .45), (r * .44, h * .40)], "bolt", 48, .0002), plate([ring2(r * .45, 40), hexa], h * -.2, h * .62, "bolt", .0004), plate([hexagon(r * key * 1.03)], -h * .7, -h * .55, "bolt", 0)]
    for side in (1, -1):
        for c, x, r, h in ((TOP, .0668, .0098, .0040), (NOSE, .0560, .0142, .0036), (MAIN, .0420, .0125, .0030)): out += [p.move(c[0], x, c[1]) if side > 0 else p.move(c[0], x, c[1]).mirror() for p in cap(np.zeros(2), 0, r, h)]
        q = screw((eye[0], .0536, eye[1]), (0, 1, 0), .0118, .0036, "bolt", .5); out.append(q if side > 0 else q.mirror())
        b = bag(bearing(TOP, .0460, .0105, .0062, .005), bearing(NOSE, .0555, .0141, .0095, .006)); out.append(b if side > 0 else b.mirror())
    out += [turned([(0, -.058), (.0092, -.058), (.0092, .058), (0, .058)], "steel_dark", 32).move(NOSE[0], 0, NOSE[1]), turned([(0, -.045), (.0072, -.045), (.0072, .045), (0, .045)], "steel_dark", 24).move(MAIN[0], 0, MAIN[1])]; return bag(*out), eye
def shock(eye):
    """Coil shock with a separate reservoir. Runs from the link through the gate in the seat tube to the swingarm."""
    a, b = np.array((eye[0], 0, eye[1])), np.array((LOW[0], 0, LOW[1])); d = b - a; L = np.linalg.norm(d); d = d / L; up = np.cross((0, 1, 0), d); up = up if up[2] > 0 else -up; local = lambda p: p.to(a, d, (0, 1, 0), np.cross(d, (0, 1, 0))); w = 1 if np.cross(d, (0, 1, 0)) @ up > 0 else -1; out = []
    def along(line, mat, n=64, edge=.0004): return turned(line, mat, n, edge).to(a, np.array((0, 1., 0)), d, np.cross((0, 1, 0), d))
    head = join(.004, rod((0, -.0125, 0), (0, .0125, 0), .0125, edge=.0010), rod((.004, 0, 0), (.040, 0, 0), .0205, edge=.0015), block((.017, -.004, .024 * w), (.0125, .0135, .015), .004), rod((.004, -.006, .040 * w), (.036, -.006, .040 * w), .0205, edge=.002), rod((.010, -.030, .030 * w), (.010, .016, .030 * w), .0078, edge=.0008), rod((.026, -.030, .024 * w), (.026, .016, .024 * w), .0078, edge=.0008))
    head = cut(.0006, head, rod((0, -.03, 0), (0, .03, 0), .0070)); out.append(local(solid(head, .0005, "shock_black", 26000, 34)))
    out += [local(turned([(.0068, -.040), (.0088, -.040), (.0088, -.0128), (.0112, -.0128), (.0112, .0128), (.0088, .0128), (.0088, .040), (.0068, .040)], "steel", 40)), local(turned([(0, -.0435), (.0052, -.0435), (.0052, .0435), (0, .0435)], "steel_dark", 20))]
    tank = turned([(0, .030), (.0190, .030), (.0205, .032), (.0205, .100), (.0196, .104), (.0196, .108), (.0165, .1105), (0, .1105)], "shock_label", 72, .0008); tank = tank.uv(lambda P, N: np.stack([np.arctan2(P[..., 0], P[..., 2]) / (2 * np.pi) + .5, (P[..., 1] - .030) / .0805], -1)); out.append(tank.to(a + np.array((0, -.006, 0)) + np.cross(d, (0, 1, 0)) * .040 * w, np.array((0, 1., 0)), d, np.cross((0, 1, 0), d)))
    for x0, h, z0, colour in ((.010, 1, .030, "anodized_blue"), (.026, 1, .024, "anodized_red")):
        t = np.linspace(0, 2 * np.pi, seg(96, 16), endpoint=False); knob = plate([(.0086 + .0006 * np.sign(np.sin(t * 16)))[:, None] * np.c_[np.cos(t), np.sin(t)]], 0, .0065, colour, .0005); out += [local(knob.move(x0, .0165, z0 * w)), local(screw((x0, .0228, z0 * w), (0, 1, 0), .0100, .0022, "shock_black", .42)), local(screw((x0, -.0300, z0 * w), (0, -1, 0), .0130, .0018, "shock_black", .45)), local(turned([(.0089, .0148), (.0092, .0152), (.0092, .0162), (.0089, .0166)], "steel", 32, 0).move(x0, 0, z0 * w))]
    r, wire = .0262, .0052; out += [along([(0, .036), (.0165, .036), (.0165, .128), (.0140, .131), (0, .131)], "shock_black", 56), along([(0, .128), (.0063, .128), (.0063, L - .010), (0, L - .010)], "chrome", 32)]
    t = np.linspace(0, 2 * np.pi, seg(120, 20), endpoint=False); collar = plate([(.0300 - .0022 * (np.sin(t * 9) > .55))[:, None] * np.c_[np.cos(t), np.sin(t)], ring2(.0166, 56)], .0425, .0500, "shock_black", .0007); out += [collar.to(a, np.array((0, 1., 0)), d, np.cross((0, 1, 0), d)), along([(.0166, .0500), (.0300, .0500), (.0300, .0520), (.0205, .0525), (.0205, .058), (.0166, .058)], "shock_black", 56)]
    out += [coil(a + d * .0520, a + d * (L - .0250), r, wire, 6.6, "spring", 16), along([(.0064, L - .0250 + .0052), (.0315, L - .0250 + .0052), (.0315, L - .0165), (.0240, L - .0135), (.0100, L - .012), (.0064, L - .012)], "shock_black", 64), along([(.0063, L - .052), (.0135, L - .052), (.0150, L - .048), (.0150, L - .032), (.0125, L - .028), (.0063, L - .028)], "bumper", 40, .001)]
    end = cut(.0006, join(.004, rod((0, -.0125, 0), (0, .0125, 0), .0118, edge=.0010), rod((-.018, 0, 0), (0, 0, 0), .0096, edge=.0008)), rod((0, -.03, 0), (0, .03, 0), .0050)); out += [solid(end, .0005, "shock_black", 6000, 34).to(b, d, (0, 1, 0), np.cross(d, (0, 1, 0))), turned([(0, -.0235), (.0050, -.0235), (.0050, .0235), (0, .0235)], "steel", 24).move(*b), screw(b + (0, .0225, 0), (0, 1, 0), .0095, .0040, "bolt"), screw(b + (0, -.0225, 0), (0, -1, 0), .0095, .0040, "bolt")]; return bag(*out)
