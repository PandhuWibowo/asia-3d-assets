"""The intercity bus taken apart. Doors, glass, lamps, bumpers, and the desk come from the builders of the city bus, which here get the measures of a coach; what only a coach has stands below: its paint, the high floor with the steps at the entrance, the luggage hold with its flaps, reclining seats, and the racks above them."""
import busbody, buscabin, busdoors, busframe, busshape
from buscabin import *
from buscabin import _flat2
from busdoors import *
MATERIALS.update(coach_teal=finish("#1f4e5f", 0, .26, coat=1), coach_yellow=finish("#e0a030", 0, .26, coat=1), coach_red=finish("#c5502c", 0, .26, coat=1), coach_cloth=finish("#2b3f58", 0, .86), coach_head=finish("#b9552f", 0, .86), coach_rack=finish("#d6d4cc", 0, .55))
SKINS = (1., 6., 1.25, 3.55, .42, 1.75, .34, (5.55, -5.55)); PARTS = (busshape, busbody, busdoors, buscabin, busframe)
skin.measures(*SKINS); ROUND = skin.HALF
DECK_AT, FRONT_AT, HOLD, EDGE = 1.25, .95, (.43, 1.17), 4.30  # height of the main floor, of the floor beside the driver, bottom and ceiling of the hold, and where the main floor begins
LINE = (1.08, 1.14)  # the yellow line around the bus
GLASS = (1.755, 2.868); PILLARS = (3.60, 2.15, .70, -.75, -2.20, -3.65, -5.10)
FLAPS = [(2.69 - 1.205 * i, 1.515 - 1.205 * i) for i in range(4)]; FLAP = (.425, 1.045)
ENTRY_ = box(U(5.51), U(4.59), .398, 2.830); SIDE = lambda g: [g, mirror_points(g)]
NAMES = [("KELANARA", U(1.90), 1.330, .270), ("KELANARA", -U(1.90), 1.330, .270)]; SMALL_NAMES = [("BUS ANTARKOTA", U(1.90), 1.200, .075), ("BUS ANTARKOTA", -U(1.90), 1.200, .075)]
def livery(p):
    """Dark blue up to the yellow line, black around the glass, and three bands that sweep up towards the rear on both sides."""
    band = lambda a, b: Flat(lambda u, z: np.maximum(a - z, z - b), (-99, a), (99, b)); around = lambda u: (np.asarray(u) + ROUND) % (2 * ROUND) - ROUND; side = lambda u: U(0) - np.abs(around(u)); lean_ = lambda z: -.10 - 3.0 * np.clip((z - LINE[1]) / 2.1, 0, 1) ** 1.45; out = []
    for a, b, mat in ((0, 1.36, "coach_yellow"), (0, .62, "coach_teal"), (.82, 1.36, "coach_red")): f = Flat(lambda u, z, a=a, b=b: np.maximum(np.maximum(side(u) - lean_(z) + a, lean_(z) - b - side(u)) * .55, LINE[1] - z), (-99, LINE[1]), (99, 9)); f.fine = .030; out.append((f, mat))
    low, line, back = band(-1, LINE[0]), band(*LINE), Flat(lambda u, z: np.maximum(ROUND - 1.02 - np.abs(around(u)), z - 1.985), (-99, 0), (99, 1.985)); low.fine = line.fine = 0; back.fine = .030
    black = Flat(lambda u, z: np.where(np.abs(around(u)) < 1.556, LINE[1] - z, np.maximum(np.maximum(1.722 - z, z - 2.900), np.abs(around(u)) - (ROUND - 1.060))), (-99, LINE[1]), (99, 9)); black.fine = .030; out += [(back, "coach_teal"), (low, "coach_teal"), (line, "coach_yellow"), (black, "bus_black")]
    if LEVEL[0] < 2: out += [(words(*w), "coach_teal") for w in NAMES] + [(words(*w), "coach_red") for w in SMALL_NAMES]
    return [(p.inside(f)[0], mat) for f, mat in out]
def letters_(what, _): return bag(flat_letters(what, "coach_teal"), flat_letters(SMALL_NAMES, "coach_red") if LEVEL[0] == 2 else bag())
def floor():
    """The main floor over the hold, the lower one beside the driver, the steps at the entrance, the hold itself, the housings of the wheels, and the shelf over the engine."""
    out = []; wall = lambda s, z, d=.047: float(place(U(s), z)[1]) - d
    def deck(s, z, mat="bus_floor", cut_=(), y0=None, thick=.010):  # a board from s[0] back to s[1]; its sides follow the walls
        a = np.linspace(s[0], s[1], pick(40, 24, 12, 8)); w = np.array([wall(q, z) for q in a]); q = np.vstack([np.c_[a, w], np.c_[a, -w if y0 is None else np.full(len(a), y0)][::-1]]); return plate([q, *cut_], -thick, 0, mat, .001, back="bus_under").to((0, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    rear_edge = place(np.linspace(U(-5.40), 2 * ROUND - U(-5.40), 80), np.full(80, 1.92)); rim_ = rear_edge - leaning(np.linspace(U(-5.40), 2 * ROUND - U(-5.40), 80), np.full(80, 1.92)) * .048
    out += [deck((EDGE, -5.44), DECK_AT), plate([np.vstack([rim_[:, :2], [(-5.40, rim_[-1, 1]), (-5.40, rim_[0, 1])]])], -.018, 0, "coach_rack", .003, back="bus_under").to((0, 0, 1.92), (1, 0, 0), (0, 0, 1), (0, 1, 0)), plate([box(-wall(-5.4, 1.6), wall(-5.4, 1.6), DECK_AT, 1.905)], -.004, .004, "bus_lining", .001).to((-5.420, 0, 0), (0, 1, 0), (1, 0, 0))]
    well = (4.50, 5.57, .500); v = np.linspace(-1.36, U(4.30), 120); g = place(v, np.full(120, FRONT_AT)) - leaning(v, np.full(120, FRONT_AT)) * .050; h = g[g[:, 0] > EDGE - .02]; k = [(EDGE, wall(EDGE, FRONT_AT)), (well[0], wall(well[0], FRONT_AT)), (well[0], well[2]), (well[1], well[2])]; nose = h[h[:, 0] > well[1]][:, :2]; nose = nose[np.argsort(-nose[:, 1])]; right = np.linspace(well[1], EDGE, 14); right = np.c_[right, [-wall(q, FRONT_AT) for q in right]]
    out.append(plate([np.vstack([k, nose, right])], -.012, 0, "bus_floor", .001, back="bus_under").to((0, 0, FRONT_AT), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    w0 = wall(5.05, .55, .052); treads = [(.430, .820, w0), (.690, well[2], .820)]; m, l = (well[0] + well[1]) / 2, (well[1] - well[0]) / 2
    for z, a, b in treads: out += [slab_(m, (a + b) / 2, z - .006, l, (b - a) / 2, .006, "bus_floor", .001, .003), slab_(m, b - .022, z + .0012, l - .01, .020, .0022, "bus_rail", .0008, .003), *(slab_(m, b - .070 - .030 * i, z + .0008, l - .03, .0050, .0012, "bus_grey", .0006, .002) for i in range(5))]
    for x, a, b in ((.820, .430, .690), (well[2], .690, FRONT_AT)): out.append(plate([box(well[0], well[1], a - .010, b - .004)], -.004, .004, "bus_floor", .001).to((0, x, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    out += [plate([[(w0, .420), (w0 + .02, FRONT_AT), (well[2], FRONT_AT), (well[2], .420)]], -.004, .004, "bus_lining", .001).to((s, 0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1)) for s in well[:2]]; out += [slab_(m, well[2] - .022, FRONT_AT + .0016, l, .020, .0022, "bus_rail", .0008, .003)]
    out += [plate([box(-wall(EDGE, 1.1), wall(EDGE, 1.1), FRONT_AT, DECK_AT - .002)], -.004, .004, "bus_floor", .001).to((EDGE, 0, 0), (0, 1, 0), (1, 0, 0)), slab_(EDGE - .022, 0, DECK_AT + .0016, .020, .300, .0022, "bus_rail", .0008, .003), solid(block((EDGE + .140, 0, FRONT_AT + .072), (.140, .300, .076), .010), .0060, "bus_floor", 9000, 40), slab_(EDGE + .258, 0, FRONT_AT + .1500, .018, .290, .0022, "bus_rail", .0008, .003)]  # one more step up to the seats
    out += [slab_(-.55, k * .335, DECK_AT + .0012, 4.70, .0060, .0014, "bus_grey", .0006, .002) for k in (-1, 1)]  # the edges of the aisle
    # the hold: bottom, ceiling, and a wall at each end; it goes through from side to side
    a, b = FLAPS[0][0] + .035, FLAPS[-1][1] - .010; out += [deck((a, b), HOLD[0], "bus_under", thick=.008), deck((a, b), HOLD[1], "bus_under", thick=.008)]; e = [wall(s, .8) for s in (a, b)]; out += [plate([box(-w, w, HOLD[0], HOLD[1])], -.004, .004, "bus_grey", .001).to((s, 0, 0), (0, 1, 0), (1, 0, 0)) for s, w in zip((a, b), e)]
    out += [solid(block((s, k * .62, sum(HOLD) / 2), (.022, .022, (HOLD[1] - HOLD[0]) / 2), .004), .0050, "bus_grey", 3000, 38) for s in [(FLAPS[i][1] + FLAPS[i + 1][0]) / 2 for i in range(3)] for k in (-1, 1)]
    r = .605
    for a in busshape.AXLES:  # round housings over the wheels, below the floor
        t = np.radians(np.linspace(-14, 194, pick(56, 30, 16, 10))); c = np.c_[a + r * np.cos(t), R + r * np.sin(t)]; wide = place(U(c[:, 0]), c[:, 1])[:, 1] - .036
        for q_, mat, flip in ((r, "bus_under", 1), (r - .004, "bus_under", -1)): q = np.c_[a + q_ * np.cos(t), R + q_ * np.sin(t)]; g = np.stack([np.c_[q[:, 0], np.full(len(q), .530), q[:, 1]], np.c_[q[:, 0], wide, q[:, 1]]]); P = quads(g)[0]; o = P.mean(1) - np.array((a, 0, R)); o[:, 1] = 0; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[:, ::-1] if dot(n, o).sum() * flip < 0 else P; out.append(Piece(P, mat, smooth=40).both())
        out.append(plate([c], .5260, .5300, "bus_under", .0010).both())
    return bag(*out)
def small_lamps():
    """Amber lamps along both sides, and the drip rail that closes the bands of paint at the roof."""
    out = []
    for k in (1, -1): out += [on(bag(plate([rounded2(np.array(box(-.052, .052, -.021, .021)), .006)], -.002, .0050, "bus_dark", .0014), plate([rounded2(np.array(box(-.046, .046, -.0155, .0155)), .005)], .0040, .0125, "orange", .0040)), k * U(s), z) for s, z in ((4.22, 1.215), (2.92, 1.215), (.0, 1.215), (-1.75, 1.215), (-3.70, .800), (-4.90, .800))]
    v = np.linspace(-ROUND, ROUND, pick(300, 170, 80, 44)); rail = [(-.008, -.001), (-.008, .003), (0, .005), (.006, .013), (.009, .012), (.004, .001)]; out.append(cord_(np.c_[v, np.full(len(v), 3.246)], 0., rail, "bus_white")); g = ENTRY_; v = np.linspace(g[0][0] - .05, g[1][0] + .05, 24); out.append(cord_(np.c_[v, np.full(24, 2.885)], 0., rail, "bus_black")); return bag(*out)
def flap(i=0):
    """The flap of a luggage hold, hinged above: painted outside, a tray of pressed sheet inside, with a sunk latch, two hinges, and two gas struts."""
    a, b = FLAPS[i]; g = box(U(a), U(b), *FLAP); f = poly(g, .030).grow(-.0045); m = (g[0][0] + g[1][0]) / 2; (u0, z0), (u1, z1) = f.lo, f.hi; p = Skin(u0 - .01, u1 + .01, z0 - .01, z1 + .01); i = Skin(u0 - .01, u1 + .01, z0 - .01, z1 + .01, .0290, out=-1)
    press = lambda u, z: -.0060 * smooth_(-_flat2(np.abs(np.abs(u - m) - (u1 - u0) * .25) - (u1 - u0) * .185, np.abs(z - (z0 + z1) / 2 + .01) - .195, .045), 0, .016); i = Skin(u0 - .01, u1 + .01, z0 - .01, z1 + .01, .0290, press if LEVEL[0] < 3 else None, out=-1)
    out = [panel(p, "coach_teal", p.inside(f)[0], thick=.0014, turn=(.0040, .0230), h=pick(.034, .046, .044, .030), fine=pick(.007, .017, .018, .016), back=False), panel(i, "bus_grey", i.inside(f.grow(-.010))[0], thick=.0012, turn=(.0030, .0050), h=pick(.012, .024, .044, .030), fine=pick(.007, .018, .018, .016), back=False)]
    latch = bag(plate([rounded2(np.array(box(-.080, .080, -.034, .034)), .010)], 0, .0036, "bus_dark", .0012), solid(cut(.003, block((0, .0070, 0), (.066, .0090, .024), .005), block((0, .0130, -.007), (.054, .0090, .013), .004)), .0018, "bus_dark", 9000, 40, exact=True), turned([(.0085, .003), (.0085, .0170), (.0066, .0185), (0, .0185)], "van_steel", 28, .0004).move(.055, 0, .013)); out += [on(latch, m, z0 + .115, .0006), on(bag(solid(block((0, .010, 0), (.044, .012, .030), .005), .0024, "bus_dark", 4000, 38), solid(rod((0, .010, -.028), (0, .010, -.090), .0060), .0018, "van_steel", 2500, 38)), m, z0 + .115, .0280, -1)]
    for k in (-1, 1):
        out.append(on(solid(join(.003, block((0, .014, -.026), (.034, .005, .032), .003), rod((-.038, .010, .012), (.038, .010, .012), .0095, edge=.002)), .0022, "van_steel", 6000, 36, crisp=True), m + k * .40, z1 - .022, .0290, -1)); out += [on(bolt((x, .0200, -.036), (0, 1, 0), .0070), m + k * .40, z1 - .022, .0290, -1) for x in (-.018, .018)]; e = m + k * ((u1 - u0) / 2 - .050); q = [under([(e, z)], d)[0] for z, d in ((z0 + .080, .046), (z0 + .330, .052), (z0 + .310, .052), (z0 + .545, .058))]; out += [hose(q[:2], .0095, "bus_dark", 22, exact=True), hose(q[2:], .0045, "van_alloy", 14, exact=True), *(on(solid(rod((0, 0, 0), (0, .024, 0), .0085, edge=.002), .0018, "van_steel", 1800, 38), e, z, .0280, -1) for z in (z0 + .080, z0 + .545))]
    s = [(-.0060, -.0005), (.0060, -.0005), (.0075, .0060), (0, .0115), (-.0075, .0060)]; c = np.linspace(u0 + .030, u1 - .030, pick(40, 20, 10, 6)); out.append(cord_(np.c_[c, np.full(len(c), z0 + .030)], .0300, [(x, -y) for x, y in s][::-1], "van_rubber")); return [("flap", None, bag(*out), under([(m, z1)], .02)[0])]
def flap_places(): return [(f"{side}_{i + 1}", np.diag([1., k, 1.]), np.array((-1.205 * i, 0, 0)), "intercity_bus") for side, k in (("left", 1), ("right", -1)) for i in range(4)]
def rack():
    """The rack for bags along one side: a curved shelf with a rail in front, and below it, for every row, two reading lamps, two round vents, and a call button."""
    city_(); a, b = 4.10, -5.35; n = pick(70, 34, 14, 7); s = np.linspace(a, b, n); wall = lambda z: np.array([float(place(U(q), z)[1]) for q in s]) - .052; w0 = wall(2.94)
    line = [(-.010, 2.985), (-.020, 2.955), (-.110, 2.938), (-.240, 2.934), (-.345, 2.944), (-.392, 2.962), (-.408, 2.990), (-.406, 3.018), (-.392, 3.030), (-.378, 3.018), (-.374, 2.992), (-.350, 2.976), (-.240, 2.962), (-.110, 2.966), (-.040, 2.982), (-.030, 3.000)]; q = curve_part(np.array(line), False, pick(8, 5, 3, 2))[:, :2] if LEVEL[0] < 3 else np.array(line); q = np.vstack([q, q[:1]]); g = np.stack([np.c_[s, w0 + x, np.full(n, z)] for x, z in q]); P = quads(g)[0]; c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); loop = np.array(q[:-1])
    low = P.mean(1)[:, 2].argmin(); P = P if c[low, 2] < 0 else P[:, ::-1]; _, T = filled([loop]); lids = [np.stack([np.full(T.shape, e), w0[k] + loop[T][..., 0], loop[T][..., 1]], -1) for k, e in ((0, a), (-1, b))]; m = np.cross(lids[0][:, 1] - lids[0][:, 0], lids[0][:, 2] - lids[0][:, 0])[:, 0].sum() > 0; lids = [lids[0] if m else lids[0][:, ::-1], lids[1][:, ::-1] if m else lids[1]]; out = [Piece(np.concatenate([P, *lids]), "coach_rack", smooth=42)]
    bar_ = np.c_[s, w0 - .392, np.full(n, 3.098)]; out += [hose(bar_, .0110, "van_alloy", 16, exact=True)]
    for q_ in np.linspace(a - .06, b + .06, 13): w = float(place(U(q_), 2.94)[1]) - .052; out += [solid(join(.008, block((q_, w - .392, 3.060), (.012, .0060, .042), .004), block((q_, w - .392, 3.024), (.020, .0100, .010), .004)), .0030, "van_alloy", 2500, 40)]
    for q_ in np.linspace(a - .30, b + .30, 9): w = float(place(U(q_), 2.94)[1]) - .052; out += [solid(join(.010, block((q_, w - .010, 2.985), (.022, .0100, .060), .006), block((q_, w - .060, 2.930), (.018, .060, .0070), .005)), .0034, "coach_rack", 3500, 40)]
    for r in SEAT_ROWS:
        q_ = r + .02; w = float(place(U(q_), 2.94)[1]) - .052; o = np.array((q_, w - .235, 2.934)); down = lambda p, x, y: p.to(o + (x, y, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)); out.append(down(plate([rounded2(np.array(box(-.150, .150, -.062, .062)), .022, 8)], -.010, .0130, "bus_grey", .0050), 0, 0))
        for k in (-1, 1): out += [down(bag(turned([(.0270, .012), (.0270, .0165), (.0235, .0185), (.0205, .0150)], "bus_dark", 40, .0008), turned([(.0205, .0150), (.0200, .0195), (.0120, .0225), (0, .0235)], "bus_dark", 32, .0008), *(plate([box(-.0190, .0190, -.0010, .0010)], .0190, .0240, "bus_dark", .0003).turn(60 * j, (0, 1, 0)) for j in range(3))), k * .110, 0), down(bag(turned([(.0190, .012), (.0190, .0158), (.0160, .0172), (.0140, .0140)], "van_steel", 36, .0006), turned([(.0140, .0140), (.0090, .0158), (0, .0164)], "bus_bulb", 28, .0010)), k * .046, .026), down(turned([(.0080, .012), (.0080, .0156), (.0066, .0166), (0, .0166)], "bus_dark", 24, .0005), k * .046, -.022)]
        out.append(down(bag(plate([rounded2(np.array(box(-.0130, .0130, -.0090, .0090)), .003)], .012, .0155, "bus_button", .0008), plate([rounded2(np.array(box(-.0220, .0220, -.0110, .0110)), .003)], .0125, .0142, "bus_lining", .0004).move(0, 0, .040)), 0, -.020))
    skin.measures(); return [("rack", None, bag(*out), np.array((0, 1.0, 2.9)))]
SEAT_ROWS = [3.52 - .775 * i for i in range(12)]; SEAT_X = .752
def seat_pair():
    """Two reclining seats: thick cushions with sewn channels, side bolsters, headrests in another colour, armrests that fold up, a net for the bottle, and foot rests for the row behind."""
    f = "bus_frame"; out = []; T = math.radians(-14); back_ = lambda q, x: q.turn(math.degrees(T), (0, 1, 0)).move(-.215, x, .800)
    for j, x in enumerate((-.232, .232)):
        out += [cushion((.235, .205, .060), .117, "coach_cloth", r=.050, seed=3 + j).to((.030, x, .430), (1, 0, 0), (0, 1, 0), (.09, 0, 1)), piping((.2352, .2052), .050, 0).to((.030, x, .418), (1, 0, 0), (0, 1, 0), (.09, 0, 1))]
        seat = bag(cushion((.345, .180, .046), .115, "coach_cloth", r=.040, seed=9 + j).to((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)), *(cushion((.300, .036, .040), .150, "coach_cloth", r=.024, seed=15 + k).to((.024, k * .178, -.040), (0, 0, 1), (0, 1, 0), (1, 0, 0)) for k in (-1, 1)), cushion((.110, .150, .046), .110, "coach_head", r=.040, seed=20 + j).to((.012, 0, .372), (0, 0, 1), (0, 1, 0), (1, 0, 0)), *(cushion((.070, .030, .036), .140, "coach_head", r=.022, seed=22 + k).to((.034, k * .150, .372), (0, 0, 1), (0, 1, 0), (1, 0, 0)) for k in (-1, 1)))
        shell = solid(Field(lambda s, y, z: rim(np.abs(s + .056 - .020 * smooth_(np.abs(y), .10, .21)) - .012, _flat2(np.abs(y) - .214, np.abs(z - .060) - .420, .070), .007), (-.080, -.216, -.365), (-.010, .216, .485)), .0050, "bus_dark", 22000, 40); net = [hose([(-.082, -.180, z), (-.094, 0, z - .012), (-.082, .180, z)], .0022, "bus_grey", 6, 8) for z in np.linspace(-.250, -.090, 6)] + [hose([(-.080 - .010 * (1 - (y / .18) ** 2), y, -.262), (-.082 - .012 * (1 - (y / .18) ** 2), y, -.082)], .0018, "bus_grey", 6, 1, exact=True) for y in np.linspace(-.170, .170, 11)] + [hose([(-.076, -.186, -.078), (-.098, 0, -.092), (-.076, .186, -.078)], .0055, "bus_dark", 10, 8)]; loop_ = hose([(-.050, .150 * (1 if j else -1), .440), (-.085, .150 * (1 if j else -1), .452), (-.090, .090 * (1 if j else -1), .456), (-.085, .030 * (1 if j else -1), .452), (-.050, .030 * (1 if j else -1), .440)], .0090, "bus_rail", 16, 8)
        out.append(back_(bag(seat, shell, *(net if LEVEL[0] < 2 else []), loop_), x)); out.append(solid(join(.006, block((.020, x, .358), (.225, .200, .014), .008), block((-.195, x, .430), (.030, .150, .070), .012)), .0050, f, 12000, 38))
    for x, wide in ((-.462, .024), (0, .019), (.462, .024)):  # armrests with their hinges
        o = np.array((-.205, x, .640)); out += [solid(join(.010, block((.150, x, .640), (.165, wide, .020), .015), block((-.105, x, .640), (.115, .0115, .0150), .006), rod((-.205, x - wide, .640), (-.205, x + wide, .640), .030, edge=.004)), .0036, "bus_dark", 9000, 42), *(turned([(.0150, 0), (.0150, .003), (.0100, .005), (0, .0055)], "bus_grey", 28, .0008).aim(o + (0, k * wide, 0), (0, k, 0)) for k in (-1, 1)), solid(block((-.212, x, .520), (.026, .008, .130), .004), .0044, f, 4000, 38)]
    for s in (.150, -.130): out.append(solid(block((s, 0, .322), (.016, .440, .022), .004), .0048, f, 5000, 38))
    for s, y in ((.150, -.300), (-.130, -.300)): out += [solid(block((s, y, .160), (.020, .016, .150), .004), .0048, f, 4000, 38)]
    out += [slab_(.010, -.300, .0050, .200, .034, .0050, f, .0014, .008), *(bolt((s, -.300 + q, .0100), (0, 0, 1), .0090) for s in (-.110, .070, .180) for q in (-.018, .018)), *(plate([rounded2(np.array(box(-.034, .034, -.050, .050)), .008)], -.0050, 0, "van_steel", .001).to((s, .4470, .322), (1, 0, 0), (0, 1, 0), (0, 0, 1)) for s in (.150, -.130))]
    for x in (-.232, .232): out += [hose([(-.140, x - .150, .320), (-.330, x - .150, .235), (-.350, x - .140, .222), (-.350, x + .140, .222), (-.330, x + .150, .235), (-.140, x + .150, .320)], .0090, f, 14, 6), solid(block((-.352, x, .224), (.030, .130, .012), .008), .0040, "van_rubber", 5000, 40)]
    out += [bag(rod_piece(np.array((-.150, -.440, .385)), np.array((-.150, -.478, .385)), .0070, "van_steel"), solid(block((-.128, -.484, .385), (.036, .007, .011), .005), .0020, "bus_dark", 1800, 38))]
    for x in (-.232, .232): out += [hose([(-.120, x + k * .206, .400), (-.080, x + k * .200, .470), (.020, x + k * .110, .505), (.050, x + k * .040, .508)], 1., "bus_strap", steps=8, section=[(-.0235, -.0008), (.0235, -.0008), (.0235, .0008), (-.0235, .0008)], up=(1, 0, .1)) for k in (-1, 1)] + [solid(block((.055, x, .512), (.030, .036, .010), .006), .0022, "bus_dark", 4000, 38), solid(block((.055, x + .014, .5225), (.012, .012, .0016), .001), .0010, "bus_button", 1200, 36)]
    return [("seats", None, bag(*out), np.zeros(3))]
def window_places_():
    """Six of these windows on each side, one behind the other."""
    return [(f"{side}_{i + 1}", np.diag([1., k, 1.]), np.array((q - PILLARS[1], 0, 0)), "intercity_bus") for side, k in (("right", 1), ("left", -1)) for i, q in enumerate(PILLARS[:-1])]
def seat_places(): return [(f"{side}_{i + 1}", np.diag([1., k, 1.]), np.array((s, k * SEAT_X, DECK_AT)), "intercity_bus") for side, k in (("left", 1), ("right", -1)) for i, s in enumerate(SEAT_ROWS)]
MEASURES = dict(HALF=ROUND, SILL=.36, FLOOR=DECK_AT, AXLES=(3.35, -2.75), HIGH=3.55, GUTTER=3.25, SCREEN=box(-1.420, 1.420, 1.220, 2.900), SIGN=box(-.880, .880, 2.980, 3.180), ENTRY=ENTRY_, DOORS=(ENTRY_,), BAYS=[q for a, b in FLAPS for q in SIDE(box(U(a), U(b), *FLAP))], LOW=GLASS[0], TOP=GLASS[1], POSTS=PILLARS, FIXED=[(1, 4.540, 3.604)],
    LAMP=box(.722, 1.418, .640, .906), GRILLE=box(-.555, .555, .620, .810), TAIL=box(.980, 1.262, .900, 1.660), HATCH=box(-.925, .925, .640, 1.860), REAR=box(-1.035, 1.035, 2.080, 2.700), CORNER=[(U(-5.104), GLASS[0]), (ROUND - 1.074, GLASS[0]), (ROUND - 1.074, GLASS[1]), (U(-5.104), GLASS[1])], DRIVER=mirror_points([(1.452, GLASS[0]), (U(3.604), GLASS[0]), (U(3.604), GLASS[1]), (1.452, GLASS[1])]),
    REAR_PAINT=("coach_teal", LINE), SIGN_TEXT="ANTARKOTA - DESA", MIRROR_AT=((1.18, 3.080), (6.06, 1.560, 2.330)), DESK=1.560, DROP=.200, ROWS=(*LINE, 1.722, 2.900), NAME=NAMES, livery=livery, flat_letters=letters_, floor=floor, small_lamps=small_lamps)
def city_(): skin.measures(*SKINS)
def coach(build):
    """A builder of the city bus, run with the measures of the coach."""
    def made(*a):
        new = dict(MEASURES, city=city_); old = [{k: vars(m)[k] for k in new if k in vars(m)} for m in PARTS]
        for m, o in zip(PARTS, old): vars(m).update({k: new[k] for k in o})
        try: city_(); return build(*a)
        finally:
            for m, o in zip(PARTS, old): vars(m).update(o)
            skin.measures()
    return made
LIFT = FRONT_AT - .42  # how much higher the driver of a coach sits than the one of the city bus
def desk():
    buscabin.FLOOR = .42; return buscabin.dashboard()  # it is drawn with the low floor and then lifted
def chassis():
    """The frame of the city bus with the axles of the coach, and the long shaft from the steering column down to its joint."""
    (name, on_, piece, at), = busframe.chassis(); low = np.array((WHEEL[0] - TILT[0] * (WHEEL[2] - .372) / TILT[2], WHEEL[1], .392)); top = np.array((WHEEL[0] - TILT[0] * (WHEEL[2] - .436) / TILT[2], WHEEL[1], FRONT_AT - .014)); go = unit(top - low); return [(name, on_, bag(piece, rod_piece(low + go * .030, top - go * .020, .0150, "van_steel"), *(turned([(.012, -.030), (.026, -.026), (.026, .026), (.012, .030)], "bus_cast", 30, .002).aim(low + go * k, go) for k in (.045, .495))), at)]
body, door_entry, windscreen_, sign_, window_driver_, window_corner_, window_rear_, engine_door_, headlight_, tail_light_, bumper_front_, bumper_rear_, mirror_, dashboard_ = (coach(f) for f in (busbody.body, busdoors.door_front, busdoors.windscreen, busdoors.sign, busdoors.window_driver, busdoors.window_corner, busdoors.window_rear, busdoors.engine_door, busdoors.headlight, busdoors.tail_light, busdoors.bumper_front, busdoors.bumper_rear, busdoors.mirror, desk))
chassis_ = coach(chassis)
flap_ = coach(flap)
window_ = coach(lambda: busdoors.window(PILLARS[1] - .004, PILLARS[2] + .004))
skin.measures()
