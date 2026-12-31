"""The bare body of the city bus as a spare part: painted sheet with all openings, folded edges, roof with its hatches, lining, floor with the boxes over the wheels, and the cover over the engine."""
from busshape import *
ROWS = (.62, .70, .955, 1.22); NAME = [("LINTARAYA", NAME_AT, .865, .200), ("LINTARAYA", -NAME_AT, .865, .200)]; DOTS = [(-3.90, "bus_green"), (-4.24, "bus_yellow"), (-4.58, "bus_orange")]
def livery(p):
    """The paint as marks: green below, a yellow band, black around the windows, the name, and three dots."""
    band = lambda a, b: Flat(lambda u, z: np.maximum(a - z, z - b), (-99, a), (99, b)); out = [(band(-1, .62), "bus_green"), (band(.62, .70), "bus_yellow")]
    around = lambda u: (np.asarray(u) + HALF) % (2 * HALF) - HALF; black = Flat(lambda u, z: np.where(np.abs(around(u)) < 1.52, .955 - z, np.maximum(1.22 - z, np.abs(around(u)) - (HALF - 1.060))), (-99, .955), (99, 3)); black.fine = .030
    for f, _ in out: f.fine = 0
    out.append((black, "bus_black"))
    if LEVEL[0] < 2: out += [(words(*w), "bus_green") for w in NAME]
    for s, mat in DOTS:
        for k in (1, -1): f = round_((k * U(s), 1.0), .092); f.fine = .012; out.append((f, mat))
    return [(p.inside(f)[0], mat) for f, mat in out]
def outer():
    """One sheet all around the bus. It begins and ends in the middle of the front door."""
    m = U(5.0); p = Skin(m - 2 * HALF, m, SILL, GUTTER, rows=ROWS); a = panel(p, "bus_white", holes=p.inside(*cuts(), *(arch(a) for a in AXLES)), marks=livery(p), thick=.0016, turn=(.0024, .0140), h=pick(.036, .044, .040, .036), fine=pick(.0090, .0200, .0180, .016), back=False); return bag(a, flat_letters(NAME, "bus_green"))
def flat_letters(what, mat):
    """For the first light version the letters lie on the skin as flat pieces."""
    from underbone.marks import outlines
    out = []
    for text, u, z, high in what if LEVEL[0] == 2 else ():
        for g in outlines(text, high, 2): A, T = filled(g); out.append(Piece(under(A + (u, z), -.0014)[T], mat, N=leaning(*(A + (u, z)).T)[T]))
    return bag(*out)
def roof(deep, mat, inside=False):
    """Round towards the edges, flat in the middle. deep = how far below the outside; inside = seen from the cabin."""
    n = pick(18, 9, 5, 3); arc = lambda a, b: list(np.linspace(a, b, n)); half_ = [0, *np.linspace(.15, .80, pick(6, 4, 3, 2)), *arc(skin.Q1, skin.Q2), *np.linspace(skin.Q2, skin.Q3, pick(60, 34, 16, 8))[1:-1], *arc(skin.Q3, skin.Q4), *np.linspace(skin.Q4, HALF, pick(7, 5, 3, 2))[1:]]; u = np.array([-v for v in half_[:0:-1]] + half_)[1:]; t = np.linspace(0, math.pi / 2, pick(18, 10, 6, 4)); rows, nor = [], []
    for a in t: z = np.full(len(u), HIGH - .30 + .30 * math.sin(min(a, math.pi / 2 - 2e-3))); m = leaning(u, np.minimum(z, HIGH - .0008)); rows.append(place(u, z) - m * deep); nor.append(m)
    G, M = np.stack(rows), np.stack(nor); G[-1][:, 2] = HIGH - deep; M[-1] = (0, 0, 1); G, M = (np.concatenate([q, q[:, :1]], 1) for q in (G, M)); P, N = quads(G)[0], quads(M)[0]; f = dot(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), N.mean(1)) < 0; P[f], N[f] = P[f][:, ::-1], N[f][:, ::-1]; V, T = filled([G[-1][:-1, :2]]); lid = np.c_[V, np.full(len(V), HIGH - deep)][T]; lid = lid if np.cross(lid[:, 1] - lid[:, 0], lid[:, 2] - lid[:, 0])[:, 2].sum() > 0 else lid[:, ::-1]; p = Piece(np.concatenate([P, lid]), mat, N=np.concatenate([unit(N), np.broadcast_to((0., 0., 1.), lid.shape)])); return p.over() if inside else p
def hatch(s):
    """Hatch in the roof for fresh air and for leaving in an emergency."""
    z = HIGH; g = lambda a, b: [rounded2(np.array(box(-a, a, -b, b)), .060, 8)]; flat = lambda q, z0, z1, mat, e: plate(q, z0, z1, mat, e).to((s, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); return bag(flat(g(.400, .345), -.002, .016, "bus_dark", .004), flat(g(.415, .360), .020, .058, "bus_white", .016), *(flat(g(.300, .035), .050, .064, "bus_white", .006).move(0, y, 0) for y in (-.20, 0, .20)))
def folds():
    """What stands around the openings: the edge the doors close against with its rubber, the flanges the glass is glued to, and the walls between the outer sheet and the lining."""
    out = []; step = [(.0010, .0120), (.0010, .0380), (-.0200, .0395), (-.0205, .0560)]
    for g in DOORS: out += [edging(g, .035, step, "bus_dark"), rubber(g, .035, -.0080, .0360, .0065)]
    for g in BAYS: out += [edging(g, .030, [(.0010, .0120), (.0010, .0300), (-.0160, .0310), (-.0165, .0600)], "bus_dark"), rubber(g, .030, -.0060, .0290, .0055)]
    out += [edging(behind(HATCH), .040, [(.0010, .0120), (.0010, .0300), (-.0250, .0310), (-.0255, .0700)], REAR_PAINT[0] if BAYS else "bus_green"), edging(SCREEN, .10, [(.0010, .0120), (.0010, .0180), (-.0180, .0190), (-.0185, .0500)], "bus_black")]
    for g, r in ((SIGN, .025), (behind(REAR), .060), *sides()): out.append(edging(g, r, [(.0010, .0120), (.0010, .0480)], "bus_black", .016))
    for g in (LAMP, mirror_points(LAMP)): out.append(edging(g, .030, [(.0010, .0120), (.0010, .0600)], "bus_dark"))
    return bag(*out, edging(GRILLE, .020, [(.0010, .0120), (.0010, .0500)], "bus_dark"))
def lining():
    """Boards on the inside, dark below the floor."""
    m = U(5.0); p = Skin(m - 2 * HALF, m, SILL + .008, GUTTER, .046, out=-1); f = lambda g, r, d: poly(g, r).grow(d); holes = [f(SCREEN, .10, -.0175), f(SIGN, .025, .002), *(f(g, .035, -.020) for g in DOORS), *(f(g, .030, -.016) for g in BAYS), *(f(g, r, .002) for g, r in sides()), rear(f(REAR, .060, .002)), rear(f(HATCH, .040, -.025)), *(arch(a, .600) for a in AXLES)]
    low = Flat(lambda u, z: z - FLOOR, (-99, 0), (99, FLOOR)); low.fine = 1.; return bag(panel(p, "bus_lining", holes=p.inside(*holes), marks=[(p.inside(low)[0], "bus_under")], thick=.0014, rims=False, back=False, h=pick(.045, .055, .046, .040), fine=pick(.014, .040, .030, .020)), roof(.040, "bus_lining", True))
DECK = (-4.42, -5.905, .960)  # the raised floor over the engine: from, to, and its height
def floor():
    """Rubber on boards, cut out for the wheels, with a yellow edge at the doors, and the platform over the engine at the rear."""
    u = np.linspace(-HALF, HALF, 420, endpoint=False); ring = place(u, np.full(420, FLOOR)) - leaning(u, np.full(420, FLOOR)) * .045; inn = poly(ring[:, :2]); S, X = np.meshgrid(np.linspace(-6.1, 6.1, 5), np.linspace(-1.25, 1.25, 3), indexing="ij"); p = Patch(np.stack([S, X, np.full(S.shape, FLOOR)], -1), (0, 0, 1)); r = .605; half_ = math.sqrt(r ** 2 - (FLOOR - R) ** 2)
    holes = [lambda P, a=a: np.maximum(np.abs(P[:, 0] - a) - half_, .530 - np.abs(P[:, 1])) for a in AXLES]; out = [panel(p, "bus_floor", keep=lambda P: np.maximum(inn(P[:, 0], P[:, 1]), DECK[0] - P[:, 0]), holes=holes, thick=.0200, inside="bus_under", h=pick(.12, .18, .06, .04), fine=pick(.03, .08, .030, .020))]
    for a in AXLES:  # boxes over the wheels
        t = np.radians(np.linspace(-14, 194, pick(56, 30, 16, 10))); c = np.c_[a + r * np.cos(t), R + r * np.sin(t)]; wide = place(U(c[:, 0]), c[:, 1])[:, 1] - .036
        for q_, mat, flip in ((r, "bus_floor", 1), (r - .004, "bus_under", -1)):
            q = np.c_[a + q_ * np.cos(t), R + q_ * np.sin(t)]; g = np.stack([np.c_[q[:, 0], np.full(len(q), .530), q[:, 1]], np.c_[q[:, 0], wide, q[:, 1]]]); P = quads(g)[0]; o = P.mean(1) - np.array((a, 0, R)); o[:, 1] = 0; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[:, ::-1] if dot(n, o).sum() * flip < 0 else P; out.append(Piece(P, mat, smooth=40).both())
        k = np.radians(np.linspace(-7.6, 187.6, pick(56, 30, 16, 10))); c = np.c_[a + r * np.cos(k), R + r * np.sin(k)]; out += [plate([c], .5260, .5300, "bus_under", .0010, back="bus_floor").both(), hose(np.c_[c[:, 0], np.full(len(c), .530), c[:, 1]], .0080, "bus_grey", 10, exact=True).both()]
    for g in DOORS:  # the edge at the doors
        a, b = U(0) - g[0][0], U(0) - g[1][0]; m, l = (a + b) / 2, abs(a - b) / 2; w = float(place(U(m), FLOOR)[1]); out += [slab_(m, w - .110, FLOOR + .0022, l + .02, .045, .0028, "bus_rail", .0014, .004), slab_(m, w - .032, FLOOR + .0026, l + .02, .026, .0034, "van_alloy", .0016, .003), *(slab_(m, w - .150 - .024 * i, FLOOR + .0010, l + .02, .0060, .0014, "bus_floor", .0008, .003) for i in range(5))]
    a, b, z = DECK; v = np.linspace(U(a), U(a) + (HALF - U(a)) * 2, 160); edge = place(v, np.full(160, z)) - leaning(v, np.full(160, z)) * .048; top = np.vstack([edge[:, :2]]); w = float(edge[0, 1]); out += [plate([top], -.010, .010, "bus_floor", .002).to((0, 0, z - .010), (1, 0, 0), (0, 0, 1), (0, 1, 0)), plate([box(-w, w, FLOOR, z - .020)], -.004, .004, "bus_lining", .001).to((a - .004, 0, 0), (0, 1, 0), (1, 0, 0)), slab_(a - .020, 0, z + .0024, .020, w - .01, .0030, "bus_rail", .0014, .003)]
    st = (a + .150, .260); out += [solid(block((st[0], 0, FLOOR + (z - FLOOR) / 4), (.150, .400, (z - FLOOR) / 4), .012), .0070, "bus_floor", 9000, 40), slab_(st[0] + .128, 0, FLOOR + (z - FLOOR) / 2 + .0022, .018, .390, .0026, "bus_rail", .0012, .003)]; return bag(*out)
def front_grille():
    z = GRILLE[0][1]; p = Skin(-.580, .580, z - .015, z + .205, .046); u = np.linspace(-.550, .550, pick(50, 28, 12, 7)); blade = [(-.016, -.0030), (.013, -.0014), (.016, .0010), (.013, .0030), (-.016, .0022)]; out = [panel(p, "bus_under", thick=.001, h=.07, rims=False, back=False), rubber(GRILLE, .020, .0018, -.0008, .0070, "bus_dark")]
    for i in range(6): out.append(hose(under(np.c_[u, np.full(len(u), z + .0190 + i * .0304)], .0170), 1., "bus_dark", section=blade, exact=True, up=(0, 0, 1)))
    return bag(*out, *(hose(under([(k, z + .003), (k, z + .187)], .0330), .0065, "bus_under", 8) for k in (-.28, 0, .28)))
def small_lamps():
    """Amber lamps along both sides, and the drip rail over the doors."""
    out = []
    for k in (1, -1):
        for s in (5.05, 4.0, 2.2, .10, -1.70, -3.75, -5.05):
            if k > 0 and any(U(0) - g[1][0] - .1 < s < U(0) - g[0][0] + .1 for g in DOORS): continue
            out.append(on(bag(plate([rounded2(np.array(box(-.052, .052, -.021, .021)), .006)], -.002, .0050, "bus_dark", .0014), plate([rounded2(np.array(box(-.046, .046, -.0155, .0155)), .005)], .0040, .0125, "orange", .0040)), k * U(s), .755))
        for g in DOORS if k > 0 else (): v = np.linspace(g[0][0] - .05, g[1][0] + .05, 24); out.append(cord_(np.c_[v, np.full(24, 2.600)], 0., [(-.008, -.001), (-.008, .003), (0, .005), (.006, .014), (.009, .013), (.004, .001)], "bus_black"))
    return bag(*out)
def panes(): return bag(*(bonded(glass(a, b, k)) for k, a, b in FIXED))
def bonded(g, vent=None, r=.030, deep=-.0048, step=0.):
    """A pane that is glued onto the skin, with the black print along its edge that hides the glue."""
    f = poly(g, r); p = Skin(f.lo[0] - .01, f.hi[0] + .01, f.lo[1] - .01, f.hi[1] + .01, deep); clear = f.grow(-.052); edge = Flat(lambda u, z: -clear(u, z), f.lo, f.hi); edge.fine = pick(.010, .010, .036); return panel(p, "bus_glass", p.inside(f)[0], holes=p.inside(vent) if vent else (), marks=[(p.inside(edge)[0], "bus_print")], thick=.0056, turn=(.0010, .0050), h=pick(.045, .065, .055, .040), fine=pick(.010, .024, .020, .018), back=True)
def body(): city(); return [("body", None, bag(outer(), roof(0., "bus_white"), hatch(3.55), hatch(-3.35), folds(), panes(), lining(), floor(), front_grille(), small_lamps()), np.zeros(3))]
