"""Plastic of the underbone motorcycle: nose, leg shields, inner cover, tunnel, side covers, tail, and mudguards. Every part is a moulded shell with a turned-back rim, and real gaps run between them."""
from underbone.plan import *
from panels import *
from underbone.marks import lettering
GAP = .0012
def away(a, b, gap=GAP * 2):
    """Where one panel ends because another begins: used by both sides of a gap."""
    return lambda P: np.maximum(a(P), -(b(P) - gap))
# ---------------------------------------------------------------- front
def _soft(t): return np.clip(1 - t * t, 0, None) ** 3
def shield_patch():
    """Left leg shield. Rows from the neck down to the foot, columns from the wheel to the rider's leg."""
    front = np.array([(.384, .066, .912), (.439, .088, .810), (.470, .099, .712), (.474, .102, .625), (.452, .106, .535), (.404, .113, .435), (.345, .121, .340), (.292, .128, .262)]); rear = np.array([(.322, .086, .906), (.316, .130, .792), (.297, .168, .690), (.270, .191, .592), (.249, .200, .492), (.236, .197, .390), (.228, .184, .305), (.223, .166, .240)]); rows = []
    for a, b, k in zip(front, rear, (.004, .012, .018, .022, .023, .020, .015, .010)):
        way = b - a; out = unit(np.array((-way[1], way[0], 0)) * -1.); rows.append([a + way * t + out * k * 4 * t * (1 - t) * (1.15 - .3 * t) for t in (0, .22, .46, .72, 1.)])
    return Patch(rows, (1, 1, 0), relief=lambda P: -.006 * _soft((P[:, 0] - .345 - (P[:, 2] - .52) * .34) / .030) * _soft((P[:, 2] - .535) / .30))
VENT = [(.424, .588), (.404, .612), (.340, .520), (.316, .446), (.332, .438), (.386, .512)]
def shields():
    p = shield_patch(); p.near = p.painted = 4; vent = outline(VENT, .008); vent.fine = .0050; marks = [(outline(FLASH[0], .0006), "paint_silver"), (outline(FLASH[1], .0006), "paint_black")] if LEVEL[0] < 3 else []; far = LEVEL[0] > 1; p.relief = None if far else p.relief
    red = panel(p, "paint", holes=[] if far else [vent], marks=[*([(vent, "plastic")] if far else []), *marks], turn=(.0045, .010), inside="plastic_grain", fine=pick(.005, .005, .0026, .0040))
    if far: return bag(red).both()  # from far away the vent is a black field in the paint
    line = lambda d: shrink(rounded2(VENT, .008, 8), d); ring_ = lay(p, plate([line(GAP), line(.0065)[::-1]], -.012, 0, "plastic", .0009), (0, 0))
    deep = shield_patch(); own = p.relief; deep.relief = lambda P: own(P) - .0085; F = poly(VENT, .008); return bag(red, ring_, lay(deep, plate([line(.0040), *cells(F, .0098, .0022)], -.0016, 0, "plastic", .0003), (0, 0))).both()
def cells(F, d, wall, margin=.0010):
    """Six-sided holes inside a flat shape, d apart, with walls between them."""
    lo, hi = F.lo, F.hi; out = []; q = hexagon((d - wall) / math.sqrt(3), start=30)
    for j in range(int((hi[1] - lo[1]) / (d * .8660)) + 2):
        for i in range(int((hi[0] - lo[0]) / d) + 2):
            c = np.array((lo[0] + (i + .5 * (j % 2)) * d, lo[1] + j * d * .8660)); g = q + c
            if F(g[:, 0], g[:, 1]).max() < -margin: out.append(g)
    return out
def nose_patch():
    rows = [[(.420, 0, .908), (.417, .026, .908), (.409, .050, .906), (.396, .062, .902)], [(.463, 0, .846), (.459, .034, .846), (.448, .062, .843), (.428, .077, .838)], [(.500, 0, .766), (.495, .040, .766), (.481, .072, .763), (.456, .089, .758)], [(.516, 0, .694), (.511, .040, .694), (.496, .074, .692), (.470, .094, .688)], [(.508, 0, .640), (.503, .036, .641), (.490, .070, .643), (.468, .095, .646)], [(.488, 0, .606), (.484, .032, .608), (.473, .064, .614), (.456, .092, .622)]]
    return Patch(mirrored(rows), (1, 0, 0))
def nose():
    """The cover in front of the neck, with a black shield in its middle that carries the badge."""
    p = nose_patch(); shield = outline([(-.030, .888), (.030, .888), (.046, .800), (.036, .700), (0, .652), (-.036, .700), (-.046, .800)], .010, axes=(1, 2)); red = panel(p, "paint", holes=[shield], turn=(.004, .008), inside="plastic_grain"); slot = lambda k: outline([(-.030 + k * .004, .738 - k * .020), (.030 - k * .004, .738 - k * .020), (.027 - k * .004, .727 - k * .020), (-.027 + k * .004, .727 - k * .020)], .003, axes=(1, 2)); dark = panel(p, "paint_black", keep=lambda P: shield(P) + GAP, holes=[slot(k) for k in range(3)], turn=(.002, .006), inside="plastic_grain"); return bag(red, dark)
def inner_patch():
    """The black cover that faces the rider's legs, from the left shield to the right one."""
    rear = np.array([(.323, .076, .902), (.317, .119, .790), (.299, .155, .690), (.272, .178, .592), (.251, .187, .492), (.238, .184, .390), (.230, .171, .305), (.225, .153, .250)]); rows = []
    for (s, x, z), mid, deep in zip(rear, (.238, .240, .236, .234, .244, .258, .264, .264), (.000, .008, .024, .034, .038, .034, .026, .020)): hug = np.clip((z - .66) / .20, 0, 1); rows.append([(mid, 0, z), (mid + .004 + .010 * hug, x * (.26 + .14 * hug), z), (max(mid, s) + deep - .020 * hug, x * (.60 + .16 * hug), z), (s + deep * .55 - .006 * hug, x * (.86 + .05 * hug), z), (s + .001, x, z)])
    return Patch(mirrored(rows), (-1, 0, 0))
def inner():
    p = inner_patch(); q, n = (v[0] for v in p.look(p.find([(-.054, .800)], (1, 2)))); body = panel(p, "plastic_grain", holes=[lambda P: np.linalg.norm(P - q, axis=1) - .0168], turn=(.003, .006))
    lock = bag(turned([(.0120, .0045), (.0158, .0045), (.0168, .0030), (.0168, -.012)][::-1], "chrome", 48, .0005), turned([(0, -.0005), (.0118, -.0005), (.0122, .0042)][::-1], "steel_black", 40, .0003), plate([[(-.0012, -.0050), (.0012, -.0050), (.0012, .0050), (-.0012, .0050)]], -.0004, .0004, "rubber", 0)).aim(q, n)
    hq, hn = (v[0] for v in p.look(p.find([(0, .742)], (1, 2)))); hook = bag(hose([hq + hn * a + np.array((0, 0, b)) for a, b in ((0, .004), (.014, .002), (.026, -.010), (.034, -.018), (.044, -.012), (.047, .000))], [.0052, .0048, .0044, .0044, .0044, .0040], "plastic", 16), turned([(.0125, 0), (.0125, .002), (.0100, .004), (0, .0044)], "plastic", 32, .0004).aim(hq + (0, 0, .002), hn)); screws = [screw(p.look(p.find([(x, z)], (1, 2)))[0][0], p.look(p.find([(x, z)], (1, 2)))[1][0], .0095, .0022, "bolt", style="dome") for x, z in ((.120, .700), (-.120, .700), (.165, .420), (-.165, .420), (.140, .285), (-.140, .285))]
    return bag(body, lock, hook, *screws)
def tunnel():
    """The cover over the frame tube that the rider steps across."""
    path = np.array([(.268, .668), (.216, .594), (.152, .545), (.088, .521), (.034, .526), (-.006, .556), (-.028, .606), (-.034, .668)]); T = unit(np.gradient(path, axis=0)); n = np.c_[T[:, 1], -T[:, 0]]; rows = []
    for p, m, wide, deep in zip(path, n, (.082, .062, .055, .056, .064, .076, .083, .080), (.050, .072, .094, .104, .108, .100, .070, .046)): rows.append([(p[0] - m[0] * d * deep, wide * w, p[1] - m[1] * d * deep) for w, d in ((0, 0), (.46, .02), (.82, .16), (.98, .48), (1.04, 1.))])
    p = Patch(mirrored(rows), (0, 0, 1)); body = panel(p, "plastic_grain", turn=(.003, .004)); mat_ = panel(Patch(mirrored(rows), (0, 0, 1), relief=lambda P: .0011 + .0017 * _step(-_ribs(P) / .0009)), "rubber", keep=outline([(.190, -.030), (.190, .030), (.020, .038), (.020, -.038)], .012, axes=(0, 1)), thick=.0016, back=False, h=(.00125, .0070), fine=.0100); return bag(body, mat_)
def _step(t): t = np.clip(t * .5 + .5, 0, 1); return t * t * (3 - 2 * t)
def _ribs(P): return np.maximum(np.abs((P[:, 0] / .0150) % 1 - .5) * .0150 - .0016, np.maximum(np.abs(P[:, 1]) - .026, np.maximum(P[:, 0] - .176, .032 - P[:, 0])))
S_ = np.array((-.036, -.140, -.270, -.400, -.530, -.660, -.770, -.862))
SIDE_ = dict(top=((.678, .700, .716, .732, .752, .776, .797, .806), (.079, .098, .113, .117, .111, .097, .075, .050)), crease=((.608, .625, .642, .664, .692, .729, .765, .789), (.092, .121, .136, .138, .130, .113, .087, .057)), hollow=((.570, .575, .594, .622, .658, .703, .748, .778), (.087, .112, .1265, .129, .122, .106, .081, .053)), low=((.520, .515, .535, .568, .614, .672, .728, .766), (.087, .111, .1255, .1285, .121, .104, .078, .050)))
def side_patch(relief=None): return Patch([[(s, SIDE_[k][1][i], SIDE_[k][0][i]) for k in ("top", "crease", "hollow", "low")] for i, s in enumerate(S_)], (0, 1, 0), sv=(1,), relief=relief)
STRIPE_WHITE = [(-.094, .582), (-.300, .610), (-.520, .662), (-.735, .744), (-.560, .688), (-.330, .631), (-.116, .598)]; STRIPE_BLACK = [(-.098, .562), (-.300, .586), (-.500, .628), (-.690, .704), (-.500, .649), (-.300, .601), (-.094, .575)]
FLASH = [[(.300, .700), (.322, .700), (.262, .420), (.250, .420)], [(.332, .700), (.341, .700), (.279, .420), (.274, .420)]]  # stripes down the leg shield
def slanted(P): return P[:, 0] + .040 + np.clip(.650 - P[:, 2], 0, .3) * .30
def side_text():
    """The name on both side covers; it reads forward on the left and backward along the bike on the right."""
    a, b = np.array((-.300, .668)), np.array((-.115, .6440)); return lettering("LINCAH", b, .0215, a - b, flip=-1), lettering("LINCAH", a + (.034, .0), .0215, b - a)
def side(k=1):
    """Cover from the seat to the tail lamp: painted above, with two stripes and the name, and black below. k = 1 left, -1 right."""
    p = side_patch(); red = panel(p, "paint", keep=slanted, marks=[(outline(STRIPE_WHITE, .0008, 6, (0, 3)), "paint_silver"), (outline(STRIPE_BLACK, .0008, 6, (0, 3)), "paint_black"), (side_text()[0 if k > 0 else 1], "paint_silver")], turn=(.0035, .009), inside="plastic_grain", fine=.0036)
    s = (-.0800, -.140, -.235, -.345, -.450); up = [(np.interp(-q, -S_, SIDE_["low"][0]) - .0028, np.interp(-q, -S_, SIDE_["low"][1]) - .003) for q in s]; low = [(.440, .084), (.428, .094), (.442, .101), (.484, .101), (.560, .106)]; rows = [[(q, a[1], a[0]), (q, a[1] * .55 + b[1] * .45 + .008 * (1 - k * .22), a[0] * .55 + b[0] * .45), (q, b[1], b[0])] for k, (q, a, b) in enumerate(zip(s, up, low))]
    c = Patch(rows, (0, 1, 0), relief=lambda P: .0020 * np.clip(1 - np.maximum(np.abs(P[:, 0] + .175) - .055, 0) / .012 - np.maximum(np.abs(P[:, 2] - .480 + (P[:, 0] + .175) * .10) - .014, 0) / .012, 0, 1)); black = panel(c, "plastic_grain", turn=(.003, .008)); lock = screw(c.look(c.find([(-.100, .478)]))[0][0], c.look(c.find([(-.100, .478)]))[1][0], .0150, .0030, "bolt", key=.4, style="dome"); out = bag(red, black, lock); return out if k > 0 else out.mirror()
def housing(lens):
    """The closed rear of the tail lamp, with two nuts and its cable: nobody sees it on the motorcycle, but everybody does when the lamp lies on a table."""
    n = pick(28, 14, 7, 4); u, v = np.linspace(0, lens.tu[-1], n), np.linspace(0, lens.tv[-1], n); path = np.concatenate([np.c_[u, 0 * v], np.c_[0 * u + u[-1], v][1:], np.c_[u[::-1], 0 * v + v[-1]][1:], np.c_[0 * u, v[::-1]][1:-1]]); p = lens.raw(path); mid = (p.min(0) + p.max(0)) / 2; at = lambda x, q, own=0.: np.c_[p[:, 0] * own + x * (1 - own) + .0030 * own, mid[1] + (p[:, 1] - mid[1]) * q, mid[2] + (p[:, 2] - mid[2]) * q]
    G = np.stack([at(0, .975, 1.), at(-.8500, .975), at(-.8436, .960), at(-.8400, .910), at(-.8400, .55), at(-.8400, 0.)]); G = np.concatenate([G, G[:, :1]], 1); T = quads(G)[0]; T = T[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-12]; a = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T if dot(a, T.mean(1) - mid).sum() > 0 else T[:, ::-1]
    return bag(Piece(T, "plastic"), *(hexnut((-.8400, k * .0240, .7600), (1, 0, 0), .0055, .0050) for k in (1, -1)), turned([(.0075, 0), (.0070, .0050), (.0046, .0090), (0, .0090)], "rubber", 20).to((-.8402, 0, .7420), (1, 0, 0), (0, 1, 0), (0, 0, 1)), hose([(-.834, 0, .7420), (-.816, 0, .7412), (-.796, .006, .7380), (-.776, .016, .7370)], .0034, "rubber", 10))
def tail(alone=False):
    """The piece between the seat and the lamp, and the lamp itself: red in the middle, amber at the sides, chrome behind. alone = with a closed housing, for the lamp as a spare part."""
    rows = [[(-.772, 0, .809), (-.772, .030, .809), (-.772, .056, .805), (-.772, .072, .799)], [(-.830, 0, .816), (-.830, .026, .815), (-.828, .047, .810), (-.826, .058, .801)], [(-.884, 0, .814), (-.882, .022, .813), (-.874, .040, .808), (-.864, .049, .799)], [(-.906, 0, .803), (-.903, .021, .802), (-.892, .038, .799), (-.874, .046, .794)]]; top = panel(Patch(mirrored(rows), (0, 0, 1)), "paint", turn=(.003, .006), inside="plastic_grain", h=.0060)
    net = [[(-.908, 0, .798), (-.905, .020, .797), (-.893, .038, .795), (-.868, .049, .789)], [(-.921, 0, .774), (-.917, .022, .773), (-.902, .041, .771), (-.868, .0535, .766)], [(-.920, 0, .748), (-.916, .021, .747), (-.899, .038, .745), (-.866, .049, .741)], [(-.906, 0, .724), (-.902, .018, .724), (-.888, .032, .724), (-.862, .041, .723)]]
    amber = lambda P: .0265 + (P[:, 2] - .76) * .12 - np.abs(P[:, 1]); form = Patch(mirrored(net), (-1, 0, 0)); lens = panel(form, "red", marks=[(amber, "orange")], turn=(.0025, .010), h=.0035, thick=.0022)
    if alone: return bag(top, lens, housing(form))
    shell = Patch((np.asarray(mirrored(net)) * (1, .97, 1)) + (.026, 0, 0), (-1, 0, 0)); bowl = panel(shell, "lamp_chrome", h=.006, back=True, inside="plastic", rims=True); return bag(top, lens, bowl)
def mudguard_rear():
    """Black guard behind the wheel with the number plate, its lamp, and a reflector, and the arch above the tyre."""
    path = np.array([(-.700, .706), (-.790, .724), (-.858, .714), (-.912, .652), (-.945, .550), (-.966, .420)]); T = unit(np.gradient(path, axis=0)); n = np.c_[T[:, 1], -T[:, 0]] ; rows = []
    for (s, z), m, w, d in zip(path, n, (.060, .056, .058, .070, .074, .068), (.012, .014, .030, .046, .046, .034)): rows.append([(s, 0, z), (s, w * .60, z), (s - m[0] * d * .16, w * .92, z - m[1] * d * .16), (s - m[0] * d, w, z - m[1] * d)])
    guard = panel(Patch(mirrored(rows), (-1, 0, .6)), "plastic_grain", turn=(.002, .002), thick=.0030); a = np.radians(np.linspace(28, 152, 9)); R = RR + .040; arch = [[(RW[0] + (R - q) * math.cos(t), x, RW[1] + (R - q) * math.sin(t)) for x, q in ((0, 0), (.036, .002), (.054, .012), (.060, .034))] for t in a]; inner_ = panel(Patch(mirrored(arch), (0, 0, 1)), "plastic_grain", thick=.0025); return bag(guard, inner_)
def mudguard_front():
    """Painted fender between the fork legs. Rows from the tip to the rear, columns from the middle to the side."""
    A = np.array((29, 38, 50, 66, 84, 100, 118, 136, 152, 164)); R = np.array((.3160, .3125, .3105, .3095, .3095, .3095, .3095, .311, .314, .3175)); W_ = np.array((.036, .0500, .0565, .0600, .0605, .0605, .0600, .0585, .0545, .046)); D = np.array((.008, .020, .032, .044, .056, .066, .064, .048, .032, .018)); rows = []
    for a, r, w, d in zip(np.radians(A), R, W_, D): rows.append([(FW[0] + (r - q) * math.cos(a), x, FW[1] + (r - q) * math.sin(a)) for x, q in ((0, 0), (w * .36, .0012), (w * .70, .0062), (w * .92, .0170), (w, min(.026 + d * .30, .0188 + d * .60)), (w, .020 + d))])
    p = Patch(mirrored(rows), (0, 0, 1), relief=lambda P: .0016 * np.exp(-(P[:, 1] / .0045) ** 4)); black = lambda P: np.maximum(np.abs(P[:, 1]) - .0170, np.maximum(-np.abs(P[:, 1]) + .0095, 0)); band = lambda P: np.abs(np.abs(P[:, 1]) - .0150) - .0035; return panel(p, "paint", marks=[(band, "paint_silver")], turn=(.0025, .005), thick=.0026, inside="plastic_grain")
def seat():
    """Two-level seat: vinyl drawn over foam, with seams, ribs for grip, and a strap for the passenger."""
    s = (.012, .004, -.060, -.160, -.280, -.390, -.455, -.530, -.630, -.720, -.778, -.790); top = (.676, .706, .728, .744, .750, .757, .776, .795, .807, .816, .816, .802); low = (.668, .669, .678, .695, .711, .726, .736, .747, .765, .785, .799, .797); wide = (.030, .048, .076, .108, .127, .131, .130, .127, .117, .101, .080, .060); rows = []
    for a, t, l, w in zip(s, top, low, wide): d = t - l; rows.append([(a, 0, t), (a, w * .40, t - d * .015), (a, w * .74, t - d * .10), (a, w * .945, t - d * .34), (a, w, t - d * .66), (a, w * .965, l)])
    seams = (-.150, -.215, -.280, -.345, -.500, -.565, -.630, -.695); groove = lambda P: -.0022 * sum(np.exp(-((P[:, 0] - q + .10 * P[:, 1] ** 2 / .012 * .10) / .0042) ** 2) for q in seams) * np.clip((np.interp(-P[:, 0], -np.array(s), wide) * .80 - np.abs(P[:, 1])) / .010, 0, 1)
    p = Patch(mirrored(rows), (0, 0, 1), relief=groove); skin_ = panel(p, "vinyl_seat", turn=(.004, .004), h=(.0034, .0110));
    def pan():
        """The base: it follows the lower edge of the cover and stands up behind its front and rear edge, so that nothing is open."""
        U, half, f = np.linspace(0, p.tu[-1], 44), p.tv[-1] / 2, np.array((0, .30, .60, .85, 1.)); at = lambda u, v: p.look(np.c_[np.broadcast_to(u, np.shape(v)), v])[0]; E = at(U, np.full(44, 2 * half)); rows = []
        for k, e in enumerate(E): x = max(abs(e[1]) - .0030, .004) * f; rows.append([(e[0], q, e[2] + .0010 - .011 * (1 - v ** 4) * min(1, .45 + .1 * min(k, 43 - k))) for q, v in zip(x, f)])
        for k, way in ((0, -1), (-1, 1)):  # the lips at the two ends
            v = np.linspace(half, 2 * half, 60); c = at(U[k], v); x = np.array([q[1] for q in rows[k]]); lip = [(E[k][0] + way * .0030, q, np.interp(q, np.abs(c[:, 1]), c[:, 2]) - .0010) for q in x]; foot = [(E[k][0] + way * .0034, q[1], q[2]) for q in rows[k]]; rows[k] = foot; rows = [lip] + rows if k == 0 else rows + [lip]
        return panel(Patch(mirrored(rows), (0, 0, -1)), "plastic_grain", thick=.003)
    q = p.look(np.c_[np.full(40, np.interp(.408, -np.array(s), p.tu)), np.linspace(p.tv[-1] * .02, p.tv[-1] * .98, 40)])
    def piping(side):
        """The cord in the seam; at both ends it runs back into the cover."""
        q, n = p.look(np.c_[np.linspace(.03, p.tu[-1] - .025, 110), np.full(110, p.tv[-1] * (.5 + side * .335))]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; e = np.clip(np.minimum(far, far[-1] - far) / .030, 0, 1); return hose(q - n * (.0040 * (1 - e) ** 2)[:, None], .0021, "vinyl_seam", 10, exact=True)
    strap = hose(q[0] + q[1] * .0022, 1., "vinyl_seam", section=[(-.0016, -.014), (.0016, -.014), (.0016, .014), (-.0016, .014)], up=(1, 0, 0), exact=True); return bag(skin_, piping(1), piping(-1), pan(), strap)
