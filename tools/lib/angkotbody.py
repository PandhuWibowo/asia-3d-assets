"""The bare body of the angkot as a spare part: pressed sheet with the openings for the doors, the windows, and the lamps, folded edges with their rubber, roof with ribs, lining, floor, step, wheel housings, and the cover over the engine."""
from angkotshape import *
STRIPES = [((.612, .780), "van_yellow"), ((.582, .600), "van_cream")]; ROWS = (.582, .600, .612, .780)
def stripes(p):
    """The painted bands as marks for a panel on the skin."""
    out = []
    for (a, b), mat in STRIPES: f = Flat(lambda u, z, a=a, b=b: np.maximum(a - z, z - b), (-9, a), (9, b)); f.fine = 0; out.append((p.inside(f)[0], mat))  # the rows of the skin lie on their edges
    return out
def slab_(s, x, z, a, b, c, mat, edge=.002, r=.006): """A flat box with round corners, seen from above: half its size forward, across, and up."""; return plate([rounded2(np.array([(-a, -b), (a, -b), (a, b), (-a, b)]), r, 4)], -c, c, mat, min(edge, c * .8)).to((s, x, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
def outer():
    """One sheet all around the van. It begins and ends in the middle of the side door, where there is nothing."""
    m = U(-.03); p = Skin(m - 2 * HALF, m, SILL, 1.680, rows=ROWS); h = pick(.030, .034, .030, .030); sheet_ = panel(p, "van_green", holes=p.inside(*cuts()), marks=[*stripes(p), *((f, "van_ink") for f in p.inside(*signs(SIGNS)))], thick=.0014, turn=(.0020, .0110), h=h, fine=pick(.0070, .0160, .0130, .010), back=False)
    return bag(sheet_, thin(SIGNS))
def words(text, u, z, high):
    """Painted letters as an outline in (u, z), centred at u and standing on z. Seen from outside, u grows to the right all around the van."""
    from underbone.marks import outlines
    glyphs = []
    for g in outlines(text, high, 4):
        f = poly(g[0] + (u, z))
        for h in g[1:]: f = f - poly(h + (u, z))
        glyphs.append((g[0][:, 0].min() + u - .01, g[0][:, 0].max() + u + .01, f))
    def f(a, b):
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); out = np.full(a.shape, .05)
        for lo, hi, g in glyphs:
            on = (a > lo) & (a < hi) & (b > z - .3 * high) & (b < z + 1.3 * high)
            if on.any(): out[on] = np.minimum(out[on], g(a[on], b[on]))
        return out
    w = Flat(f, (glyphs[0][0], z - .3 * high), (glyphs[-1][1], z + 1.3 * high)); w.fine = high * pick(.05, .032, .14, .3); return w
SIGNS = [("ANGKOT 07", U(-1.13), .653, .084), ("ANGKOT 07", -U(-1.13), .653, .084), ("PASAR - TERMINAL", -U(.060), .668, .054), ("07", 0., .638, .116)]
def signs(what): return [words(*w) for w in what] if LEVEL[0] < 2 else []
def thin(what):
    """For the first light version the letters lie on the skin as flat pieces, which takes fewer triangles than cutting them into it."""
    from underbone.marks import outlines
    out = []
    for text, u, z, high in what if LEVEL[0] == 2 else ():
        for g in outlines(text, high, 2): A, T = filled(g); out.append(Piece(under(A + (u, z), -.0012)[T], "van_ink", N=leaning(*(A + (u, z)).T)[T]))
    return bag(*out)
def dome(deep, mat, ribs, inside=False):
    """The roof: round towards the edges, flat in the middle, with ribs pressed into it. deep = how far below the outside; inside = seen from the cabin."""
    n = pick(22, 11, 6, 4); arc = lambda a, b: list(np.linspace(a, b, n)); half_ = [0, *np.linspace(.1, .5, pick(5, 4, 3, 2)), *arc(Q1 * K, Q2 * K), *np.linspace(Q2 * K, Q3 * K, pick(40, 24, 12, 7))[1:-1], *arc(Q3 * K, Q4 * K), *np.linspace(Q4 * K, HALF, pick(6, 5, 3, 2))[1:]]; u = np.array([-v for v in half_[:0:-1]] + half_)[1:]; t = np.linspace(0, math.pi / 2, pick(16, 9, 5, 4)); rows = []
    for a in t: z = HIGH - .180 + .180 * math.sin(min(a, math.pi / 2 - 1e-3)); rows.append(place(u, np.full(len(u), z)) - leaning(u, np.full(len(u), min(z, HIGH - .0004))) * deep)
    G = np.stack(rows); G[-1][:, 2] = HIGH - deep; closed = np.concatenate([G, G[:, :1]], 1); side = quads(closed)[0]; loop = G[-1][:, :2]; F = poly(loop); X = np.arange(-2, 3) * .156; a, b = -1.42, .90; xs = np.unique(np.round(np.r_[np.linspace(-.37, .37, 9) if LEVEL[0] < 2 else (-.37, .37), (X[:, None] + .0255 * np.linspace(-1, 1, pick(11, 7, 5, 3))[None]).ravel()] if ribs else np.linspace(-.37, .37, 5), 5)); ss = np.unique(np.round(np.r_[np.linspace(-1.9, 1.7, pick(46, 26, 12, 7)), a + .03, a + .06, b - .03, b - .06] if ribs else np.linspace(-1.9, 1.7, 9), 5))
    ss = np.r_[-1.445, ss[(ss > -1.435) & (ss < .97)], .98]; S, Q = np.meshgrid(ss, xs, indexing="ij"); d = np.abs(Q[..., None] - X).min(-1) / .0255; run = np.clip(np.minimum(S - a, b - S) / .06, 0, 1); z = HIGH - deep + (.0105 * np.cos(np.clip(d, 0, 1) * math.pi / 2) ** 2 * np.sin(run * math.pi / 2) if ribs else np.zeros(S.shape)); g = np.stack([S, Q, z], -1); edge_ = np.concatenate([g[:, 0], g[-1, 1:], g[-2::-1, -1], g[0, -2:0:-1]])[:, :2]; assert F(edge_[:, 0], edge_[:, 1]).max() < -.010, "the ribbed field sticks out of the flat top"; V, T = filled([loop, edge_]); lid = np.concatenate([np.c_[V, np.full(len(V), HIGH - deep)][T], quads(g)[0]]); up = np.cross(lid[:, 1] - lid[:, 0], lid[:, 2] - lid[:, 0])[:, 2] > 0; lid[~up] = lid[~up][:, ::-1]; c = np.cross(side[:, 1] - side[:, 0], side[:, 2] - side[:, 0]); mid = side.mean(1); out = np.c_[mid[:, 0] * .2, mid[:, 1], np.full(len(mid), .4)]; side = side[:, ::-1] if dot(c, out).sum() < 0 else side; p = Piece(np.concatenate([side, lid]), mat, smooth=40)
    edge = p.P[..., 2] < HIGH - .1799 - (deep if deep else 0) * .3; edge &= np.abs(p.P[..., 2] - G[0][:, 2].mean()) < 2e-4
    if edge.any() and not deep: q = p.P[edge]; near = np.concatenate([((g[:, None] - G[0][None]) ** 2).sum(-1).argmin(1) for g in np.array_split(q, len(q) // 2000 + 1)]); p.N[edge] = leaning(u, np.full(len(u), HIGH - .1800))[near]
    return p.over() if inside else p
def folds():
    """What stands around the openings: the edge the doors close against, the flange for the windscreen, and the walls between the outer sheet and the lining."""
    out = []; step = [(.0010, .0100), (.0010, .0300), (-.0150, .0315), (-.0155, .0470)]
    for g, r in ((DOOR, .022), (mirror_points(DOOR), .022), (SLIDE, .030), (behind(HATCH), .050)): out += [edging(g, r, step, "van_green"), rubber(g, r, -.0060, .0285, .0052)]
    out += [edging(SCREEN, .070, [(.0010, .0100), (.0010, .0150), (-.0120, .0160), (-.0125, .0420)], "van_green"), edging(QUARTER, .028, [(.0010, .0100), (.0010, .0400)], "van_green")]
    for k, cs in ((1, SMALL), (-1, SMALL)):
        for c in cs: g = [(k * U(a), z) for a, z in window(c)]; out.append(edging(g, .045, [(.0010, .0100), (.0010, .0400)], "van_green"))
    out.append(edging([(-U(a), z) for a, z in window(*LONG)], .045, [(.0010, .0100), (.0010, .0400)], "van_green")); return bag(*out)
def pane(points, r, deep=.006, mat="van_glass", grow=.004):
    """Glass that follows the skin, with its rubber."""
    f = poly(points, r).grow(grow); p = Skin(f.lo[0] - .02, f.hi[0] + .02, f.lo[1] - .01, f.hi[1] + .01, deep); return bag(panel(p, mat, keep=p.inside(f)[0], thick=.0040, h=pick(.030, .045, .026, .013), fine=pick(.008, .020, .0130, .010)), rubber(points, r, .0005, .0015, .0085, section=lip()))
def lip(a=.0105, b=.0048): """Outline of a rubber profile that holds a pane: a round lip outside, a flat back."""; return np.array([(a * x, b * y) for x, y in ((-1, 0), (-.75, .7), (-.2, 1), (.35, .85), (1, .1), (1, -.5), (.6, -1), (-.8, -1))])
def lining():
    """Boards on the inside, dark below the floor."""
    m = U(-.03); p = Skin(m - 2 * HALF, m, SILL + .006, 1.668, .038, out=-1); W = lambda *a: poly(window(*a), .045).grow(.003); left = lambda g, r, d: on_side(poly([(U(a), z) for a, z in g], r).grow(d), 1); holes = [poly(SCREEN, .070).grow(-.0115), both(poly(DOOR, .022).grow(-.0150)), left(SLIDE, .030, -.0150), left(QUARTER, .028, .003), on_side(W(SMALL[0])), on_side(W(SMALL[1])), on_side(W(*LONG), -1), rear(poly(HATCH, .050).grow(-.0150)), on_side(arch(AXLES[0], .340)), on_side(arch(AXLES[1], .340))]
    low = Flat(lambda u, z: z - FLOOR, (-9, 0), (9, FLOOR)); low.fine = 1.; return bag(panel(p, "van_lining", holes=p.inside(*holes), marks=[(p.inside(low)[0], "van_under")], thick=.0012, rims=False, back=False, h=pick(.036, .044, .026, .013), fine=pick(.010, .030, .0180, .010)), dome(.030, "van_lining", False, True))
HUMP = (.745, .275, .250, .612)  # cover over the engine: middle, half its length, half its width, and its top
NOTCH = (-.425, .365, .548, .246)  # the step at the side door: from, to, how far inside it begins, and its height
STEP = (.588, .893, .566, .246)  # the same below both front doors
def floor():
    """Ribbed rubber on sheet, cut out for the wheels, the step, and the engine."""
    u = np.linspace(-HALF, HALF, 260, endpoint=False); ring = place(u, np.full(260, FLOOR)) - leaning(u, np.full(260, FLOOR)) * .036; inn = poly(ring[:, :2]); S, X = np.meshgrid(np.linspace(-1.92, 1.92, 5), np.linspace(-.74, .74, 3), indexing="ij"); p = Patch(np.stack([S, X, np.full(S.shape, FLOOR)], -1), (0, 0, 1)); half_ = math.sqrt(.345 ** 2 - (FLOOR - R) ** 2); rect = lambda P, a, b, c, d: np.maximum(np.maximum(a - P[:, 0], P[:, 0] - b), np.maximum(c - P[:, 1], P[:, 1] - d))
    holes = [lambda P: rect(P, NOTCH[0], NOTCH[1], NOTCH[2], 2), lambda P: rect(np.c_[P[:, 0], np.abs(P[:, 1])], STEP[0], STEP[1], STEP[2], 2), lambda P: rect(P, HUMP[0] - HUMP[1] + .01, HUMP[0] + HUMP[1] - .01, -HUMP[2] + .01, HUMP[2] - .01), *(lambda P, a=a: rect(np.c_[P[:, 0], np.abs(P[:, 1])], a - half_, a + half_, .3160, 2) for a in AXLES)]; out = [panel(p, "van_mat", keep=lambda P: inn(P[:, 0], P[:, 1]), holes=holes, thick=.0120, inside="van_under", h=pick(.06, .09, .026, .013), fine=pick(.02, .05, .0130, .010))]
    for a in AXLES:  # housings over the wheels
        t = np.radians(np.linspace(-14, 194, pick(48, 26, 14, 9))); c = np.c_[a + .345 * np.cos(t), R + .345 * np.sin(t)]; wide = place(U(c[:, 0]), c[:, 1])[:, 1] - .030
        for r, mat, flip in ((.345, "van_mat", 1), (.342, "van_under", -1)):
            q = np.c_[a + r * np.cos(t), R + r * np.sin(t)]; g = np.stack([np.c_[q[:, 0], np.full(len(q), .3160), q[:, 1]], np.c_[q[:, 0], wide, q[:, 1]]]); P = quads(g)[0]; o = P.mean(1) - np.array((a, 0, R)); o[:, 1] = 0; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[:, ::-1] if dot(n, o).sum() * flip < 0 else P; out.append(Piece(P, mat, smooth=40).both())
        k = np.radians(np.linspace(12.5, 167.5, pick(48, 26, 14, 9))); c = np.c_[a + .345 * np.cos(k), R + .345 * np.sin(k)]; w = plate([c], .3130, .3160, "van_under", .0010, back="van_mat"); out += [w.both(), hose(np.c_[c[:, 0], np.full(len(c), .3160), c[:, 1]], .0060, "van_mat", 10, exact=True).both()]  # open below, where the axles go through
    a, b, x, z = NOTCH; m, l = (a + b) / 2, (b - a) / 2; w = .712; out += [slab_(m, (x + w) / 2, z - .004, l, (w - x) / 2, .004, "van_mat", .001, .002), *(slab_(m, x + .020 + .0225 * i, z + .0012, l - .015, .0060, .0018, "van_mat", .0012, .004) for i in range(6)), plate([[(-l, z - .006), (l, z - .006), (l, FLOOR), (-l, FLOOR)]], -.004, 0, "van_mat", 0, back="van_under").to((m, x + .004, 0)), slab_(m, x - .012, FLOOR + .0015, l, .018, .0032, "van_alloy", .0012, .003)]
    out += [plate([[(x, z - .006), (w + .004, z - .006), (w + .012, FLOOR + .002), (x, FLOOR + .002)]], -.0015, .0015, "van_mat", 0).to((k, 0, 0), (0, 1, 0), (1, 0, 0)) for k in (a, b)]
    a, b, x, z = STEP; m, l = (a + b) / 2, (b - a) / 2; out += [q.both() for q in (slab_(m, (x + w) / 2, z - .004, l, (w - x) / 2, .004, "van_mat", .001, .002), plate([[(-l, z - .006), (l, z - .006), (l, FLOOR), (-l, FLOOR)]], -.004, 0, "van_mat", 0, back="van_under").to((m, x + .004, 0)), slab_(m, x - .010, FLOOR + .0015, l, .012, .0030, "van_alloy", .0012, .003), plate([[(x, z - .006), (w + .004, z - .006), (w + .012, FLOOR + .002), (x, FLOOR + .002)]], -.0015, .0015, "van_mat", 0).to((a, 0, 0), (0, 1, 0), (1, 0, 0)))]
    c, l, w, t = HUMP; hood = cut(.002, block((c, 0, (t + .20) / 2), (l, w, (t - .20) / 2), .030), block((c, 0, (t + .10) / 2 - .012), (l - .010, w - .010, (t - .10) / 2), .022), Field(lambda s, x, z: z - FLOOR + .006, (c - 1, -1, 0), (c + 1, 1, FLOOR - .006))); out.append(solid(hood, .0060, "van_mat", 14000, 40)); out += [bag(slab_(c + k * (l - .012), .12, .42, .010, .018, .010, "van_steel"), slab_(c + k * (l - .012), -.12, .42, .010, .018, .010, "van_steel")) for k in (-1, 1)]; return bag(*out)
def front_grille():
    p = Skin(-.340, .340, .338, .477, .026); out = [panel(p, "van_under", thick=.001, h=.05, rims=False, back=False), rubber(GRILLE, .018, .0015, -.0005, .0052, "van_alloy")]; u = np.linspace(-.326, .326, pick(40, 22, 10, 6)); blade = [(-.011, -.0022), (.009, -.0010), (.011, .0008), (.009, .0022), (-.011, .0016)]
    for i in range(6): z = .3605 + i * .0187; out.append(hose(under(np.c_[u, np.full(len(u), z)], .0115), 1., "van_black", section=blade, exact=True, up=(0, 0, 1)))
    return bag(*out, *(hose(under([(k, .347), (k, .468)], .021), .0045, "van_under", 8) for k in (-.165, 0, .165)))
def gutters():
    """The drip rails, the rail of the side door, and the aerial."""
    u = np.r_[np.linspace(.830, 1.0, 12), np.linspace(1.03, U(-1.62), pick(60, 34, 16, 9))]; sect = [(-.0070, 0), (-.0070, .0035), (0, .0050), (.0060, .0110), (.0078, .0100), (.0040, .0020), (.0030, 0)]; rail = lambda us, z, s, mat: cord_(np.c_[us, np.full(len(us), z)], 0., s, mat); one = rail(u, 1.6320, sect, "van_green"); v = np.linspace(U(-.470), U(-1.625), pick(40, 24, 12, 7)); track = [(-.0140, 0), (-.0140, .0120), (-.0100, .0140), (-.0100, .0040), (.0100, .0040), (.0100, .0140), (.0140, .0120), (.0140, 0)]
    a = under([(-.72, 1.38)], -.002)[0]; out = [one, one.mirror(), rail(v, .9080, track, "van_alloy"), turned([(.0150, -.004), (.0150, .004), (.0090, .012), (.0060, .022), (0, .023)], "van_rubber", 28).aim(a, leaning(-.72, 1.38)), hose([a, a + (.02, -.008, .03), a + (-.05, -.030, .32), a + (-.20, -.050, .66)], [.0030, .0030, .0020, .0012], "van_steel", 8)]; return bag(*out)
def cord_(c, deep, section, mat):
    """A profile laid along places (u, z): its first direction runs across the line on the skin, the second away from the skin."""
    Q = under(c, deep); m = leaning(*np.asarray(c).T); T = unit(np.gradient(Q, axis=0)); A = unit(np.cross(m, T)); S = np.asarray(section, float); S = np.vstack([S, S[:1]]); g = Q[None] + S[:, None, :1] * A[None] + S[:, None, 1:] * m[None]; g[-1] = g[0]; P = quads(g)[0]; _, F = filled([S[:-1]]); lids = [g[:-1, 0][F], g[:-1, -1][F][:, ::-1]]; mid = g[:-1].mean(0); c_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[:, ::-1] if dot(c_, P.mean(1) - mid[np.arange(len(P)) % (len(Q) - 1)]).sum() < 0 else P; return Piece(np.concatenate([P, *lids]), mat, smooth=36)
def inside():
    """The rail to hold on to below the roof."""
    out = [hose([(.36, 0, 1.716), (-.6, 0, 1.716), (-1.56, 0, 1.716)], .0120, "van_alloy", 18)]
    for s in (.30, -.60, -1.50): out += [turned([(.0220, 0), (.0220, .004), (.0110, .008), (.0085, .020), (.0085, .118)], "van_alloy", 28, .0008).aim((s, 0, HIGH - .030), (0, 0, -1)), turned([(.0165, -.016), (.0165, .016)], "van_alloy", 28, .002).aim((s, 0, 1.716), (1, 0, 0))]
    return bag(*out)
def body(): return [("body", None, bag(outer(), dome(0., "van_green", True), folds(), pane(QUARTER, .028), lining(), floor(), front_grille(), gutters(), inside()), np.zeros(3))]
