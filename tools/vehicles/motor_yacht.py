"""Motor yacht SEGARA from Benoa: 37 metres, three decks, an invented design. Its features follow photos of many yachts, its shape follows none of them.
The keel stands on the ground and the water reaches 2.00 m above it (WL), so in a game the model is lowered by two metres.
Nodes: hull > decks > sundeck, and what moves: radar (Z axis), flag, wheel_bridge and wheel_flybridge (their own axis), saloon_door_left and _right and lounge_door_left and _right (they slide along X), propeller_left and _right (Y axis in Blender, Z in the GLB), rudder_left and _right (Z axis), anchor_left and _right.
    blender -b -P tools/vehicles/motor_yacht.py -- assets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from yacht import *
import scenery
NAME, WL = "motor_yacht", 2.0
PLATFORM, MAIN, FORE, UPPER, SUN, ROOF = 2.56, 3.85, 5.35, 6.30, 8.75, 11.30  # heights of the decks
MATERIALS.update({
    "paint_white": ("#eeeeea", 0, .16, dict(coat=1)), "paint_navy": ("#14243a", .1, .2, dict(coat=1)), "paint_bronze": ("#8d6a45", .7, .3, {}), "antifouling_paint": ("#1c2a3c", 0, .6, {}), "trim_black": ("#0c0d10", 0, .22, {}), "plastic_black": ("#17181b", 0, .45, {}),
    "chrome": ("#d9dbde", 1, .10, {}), "steel_dark": ("#3a3c40", .9, .4, {}), "steel_satin": ("#a9adb0", 1, .42, {}), "wood_varnish": ("#8a4a22", 0, .18, dict(coat=1)), "wood_walnut": ("#5b3a24", 0, .35, {}), "wood_floor": ("#a98458", 0, .4, {}),
    "glass_dark": ("#0b1015", 0, .04, dict(alpha=.80)), "glass_clear": ("#cfdde2", 0, .03, dict(alpha=.16)), "cushion_cream": ("#e4ddcf", 0, .88, {}), "cushion_navy": ("#22324a", 0, .88, {}), "leather_cognac": ("#9a4f27", 0, .5, {}), "leather_cream": ("#ddd3c0", 0, .55, {}),
    "ceiling_white": ("#efede8", 0, .6, {}), "curtain_cloth": ("#cfc4b0", 0, .9, {}), "rope_cream": ("#d8cdb4", 0, .9, {}), "rubber_black": ("#17171a", 0, .8, {}), "lamp_warm": ("#ffd9a0", 0, .4, dict(glow=3.)), "lamp_red": ("#c3170f", 0, .2, dict(glow=.8)), "lamp_green": ("#0f9a48", 0, .2, dict(glow=.8)), "lamp_white": ("#ffffff", 0, .3, dict(glow=1.5)),
    "screen_glass": ("#0d2233", 0, .08, dict(glow=.35)), "pool_water": ("#7fd0dc", 0, .04, dict(alpha=.55)), "tile_pool": ("#5fa9bd", 0, .25, {}), "flag_cloth_red": ("#c8102e", 0, .8, {}), "flag_cloth_white": ("#f4f4f2", 0, .8, {}), "raft_white": ("#f0f0ec", 0, .4, {}), "life_orange": ("#e2571c", 0, .55, {}), "bronze": ("#a87b3c", 1, .32, {}), "leaf_green": ("#3f6b35", 0, .7, {}), "stone_white": ("#e9e6df", 0, .2, {})})
L3 = lambda: LEVEL[0] < 3
L2 = lambda: LEVEL[0] < 2
ring_ = lambda r, n=40, c=(0, 0): ring2(r, n * pick(1.6, 2.6, 2, 1.6), c)

# ================================================================ the hull
stem = pchip([0, .05, .35, .9, 1.5, 2.0, 3.2, 4.5, 5.8, 7.2], [7.5, 9.0, 12.2, 14.1, 15.1, 15.65, 16.55, 17.4, 18.15, 18.85])
wide_ = pchip([0, 1.2, 1.7, 2.0, 3.0, 4.0, 4.9, 6.35, 7.3], [3.2, 3.42, 3.53, 3.58, 3.76, 3.86, 3.90, 3.90, 3.87])
keel_ = pchip([-17.6, -12.5, -6, 2], [1.05, .62, .08, 0.]); keel = lambda s: keel_(np.minimum(s, 2.))
def hull(s, z):
    """Half the width of the hull at a place seen from the side."""
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); t = (stem(z) - s) / np.interp(z, (0, 2, 6.5), (17.5, 17., 16.2)); n = np.interp(z, (0, 2, 6.5), (2.05, 2.1, 2.45)); g = np.where(t < 1, 1 - np.maximum(1 - t, 0) ** n, 1.); k = keel(s); low = np.clip((z - k) / np.maximum(1.62 - k, .1), 0, 1); return wide_(z) * g * low ** .58 * (1 - .085 * (np.clip(-4 - s, 0, None) / 13.4) ** 2)
AFT = -17.25
top = pchip([-17.35, -16.7, -16.0, -15.2, -14.4, -13.4, -8, .4, 1.9, 3.3, 4.6, 6.2, 11, 15, 18.85], [2.66, 2.78, 3.28, 4.18, 4.74, 4.93, 4.95, 4.97, 5.18, 5.76, 6.24, 6.42, 6.50, 6.70, 7.02])  # the upper edge of the hull
U_ = lambda: np.unique(np.r_[np.arange(AFT, 6, pick(.4, .8, 2., 4.5)), np.arange(6, 18.9, pick(.28, .55, 1.3, 2.6))])
def inner_x(s, z): e = .01; b = hull(s, z); d = (hull(np.asarray(s) + e, z) - hull(np.asarray(s) - e, z)) / (2 * e); return b - .15 * np.sqrt(1 + np.minimum(d ** 2, 3))
def hull_skins(): V = np.unique(np.r_[np.arange(0, 2, pick(.15, .3, .7, 1.2)), np.arange(2.1, 7.1, pick(.16, .30, .7, 1.4))]); return Skin(lambda s, z: V3(s, hull(s, z), z), U_(), V, -1), Skin(lambda s, z: V3(s, inner_x(s, z), z), U_(), V, 1)
def nose(z, f=hull):
    """Where a side reaches the middle at this height."""
    if f is hull: return stem(z)
    s = np.linspace(9, 18.8, 800); return np.array([s[np.argmax(f(s, h) < .012)] for h in np.atleast_1d(z)])
def stripe(z0, z1, f=hull, a=AFT, hi=None):
    """The outline of a part of the hull between two heights; hi may follow the upper edge."""
    n = pick(90, 46, 16, 7); end = lambda h: float(np.atleast_1d(nose(h, f))[0]); tip = 15. if hi else end(z1)
    if hi:
        for _ in range(30): tip = end(float(hi(tip)))
    Z1 = float(hi(tip)) if hi else z1; s = np.linspace(a, tip, n); up = np.c_[s, hi(s) if hi else np.full(n, z1)]; z = np.linspace(Z1, z0, pick(24, 12, 6, 3)); bow = np.c_[nose(z, f), z]; s = np.linspace(bow[-1, 0], a, n) if np.isscalar(z0) else None; low = np.c_[s, np.full(n, z0)]; return np.vstack([up, bow[1:], low[1:]])
tilted = lambda c, w, h, r=.13, lean=0.: round_([(c[0] - w / 2 - lean, c[1] - h / 2), (c[0] + w / 2 - lean, c[1] - h / 2), (c[0] + w / 2 + lean, c[1] + h / 2), (c[0] - w / 2 + lean, c[1] + h / 2)], r, 5)
PORTS = [(-8.2, 3.12, .62, .30), (-6.6, 3.12, .62, .30), (-3.2, 3.14, 1.35, .40), (-.9, 3.15, .62, .30), (.7, 3.16, .62, .30), (3.0, 3.20, 1.35, .40), (5.3, 3.26, .62, .30), (6.9, 3.30, .62, .30), (9.0, 3.38, 1.10, .38), (11.2, 3.48, .55, .28)]
BIG = round_([(4.75, 5.24), (6.35, 4.32), (11.3, 4.44), (12.95, 4.98), (12.75, 5.24)], [.10, .30, .40, .12, .10], 6)
POCKET = tilted((14.55, 4.30), .78, 1.0, .12, .10)
def hull_part():
    out_, in_ = hull_skins(); S = pchip([3.8, 13.2], [5.2, 5.2]); holes = [tilted(p[:2], p[2], p[3]) for p in PORTS] if L3() else []; side = [out_.sheet([stripe(2.16, None, hi=top), *holes, BIG, *([POCKET] if L3() else [])], "paint_white")]
    # under water: rows from the keel up to the stripe, close together where the bottom lies flat
    zs = np.linspace(.05, 1.96, 200); under = lambda s: np.where(s < 9, keel(s), np.interp(s, stem(zs), zs)); bottom = Skin(lambda s, t: V3(s, hull(s, under(s) + (1.9601 - under(s)) * np.abs(t) ** 1.9) * np.sign(t), under(s) + (1.9601 - under(s)) * np.abs(t) ** 1.9), [0], [0], -1); S_, T_ = np.meshgrid(np.r_[np.linspace(AFT, 9, pick(70, 36, 14, 7)), np.linspace(9, 15.60, pick(36, 18, 8, 4))[1:]], np.linspace(0, 1, pick(22, 12, 6, 4)), indexing="ij"); N_ = bottom.normal(S_, np.maximum(T_, .02)); N_ = np.where(np.isfinite(N_), N_, (0., 0, -1)); a, b = faced(quads(bottom.f(S_, T_))[0], quads(N_)[0]); side.append(Piece(a, "antifouling_paint", b)); side.append(out_.sheet(stripe(1.96, 2.16), "paint_navy"))
    if LEVEL[0] < 3: side.append(out_.stroke(np.array([(AFT, 2.235), (15.6, 2.235)]), .035, "paint_bronze", .004))
    # windows: ports with a steel frame, and the long window of the owner's cabin
    for h in holes: side.append(out_.window(h, "glass_dark", .05, .013))
    bars = [(np.array([(a, 4.2), (a - .62, 5.4)]), .06) for a in (7.6, 9.1, 10.6, 12.0)]; inside = lambda g: np.array([p for p in dense(g, .02, False) if is_inside(p[None], BIG)[0]]); side.append(out_.window(BIG, "glass_dark", .045, 0, bars=[(inside(g), w) for g, w in bars] if L3() else ()))
    if L3(): side.append(out_.rope(BIG, .012, "trim_black", .002, True, 6)); side += [out_.sheet(shrink(BIG, -.10), "curtain_cloth", -.42), *(out_.sheet(shrink(h, -.04), "trim_black", -.30) for h in holes)]
    # the pocket of the anchor: steel plates that take the scratches
    if L3(): side += [out_.reveal(POCKET, 0., -.24, "steel_satin"), out_.sheet(shrink(POCKET, -.01), "steel_dark", -.235), out_.sheet(round_([(13.95, 2.95), (14.65, 2.95), (15.05, 3.74), (14.18, 3.74)], .08), "steel_satin", .005), out_.rope(POCKET, .016, "chrome", .003, True, 8)]
    # rub rails, the seams of the boarding gate and of the shell door, openings for ropes
    side += [out_.rope(np.array([(-15.0, 3.78), (3.9, 3.86)]), .042, "paint_white", .006, n=10)] + ([out_.rope(np.array([(-15.0, 3.78), (3.9, 3.86)]), .014, "chrome", .048, n=8)] if L2() else [])
    if L2():
        gate = lambda a, b, z0, z1: [np.array([(a, z1), (a, z0), (b, z0), (b, z1)])]; side += [out_.stroke(g, .012, "trim_black", .002) for g in gate(-1.9, -.9, 3.96, 4.96) + gate(-13.1, -12.2, 3.96, 4.93)] + [out_.stroke(tilted((-11.6, 3.02), 2.3, 1.1, .10), .012, "trim_black", .002, True)]
        for a, z in ((-13.65, 4.32), (-9.2, 4.36), (1.0, 4.40), (12.9, 5.94), (15.9, 6.12)): g = tilted((a, z), .46, .17, .08); side += [out_.sheet(g, "trim_black", .004), out_.rope(g, .021, "chrome", .006, True, 8)]
        g = ring_(.155, 24, (11.9, 1.05)); side += [out_.sheet(g, "trim_black", .006), out_.rope(g, .02, "steel_dark", .004, True, 8), *(out_.stroke(np.array([(11.76, z), (12.04, z)]), .016, "steel_dark", .012) for z in (.99, 1.05, 1.11))]
        for a in (-15.6, -5, 4, 10): side.append(out_.sheet(tilted((a, 2.62), .10, .05, .02), "trim_black", .003))
    # the inside of the bulwark, and the varnished board on top of it
    foot = pchip([AFT, -14.3, -14.2, 4.6, 4.7, 18], [2.5, 2.5, 3.80, 3.80, 5.3, 5.3]); a = -17.2; tip = float(nose(6.98, inner_x)[0]); s = np.unique(np.r_[np.linspace(a, tip, pick(110, 60, 22, 9)), -14.3, -14.2, 4.6, 4.7]); z = np.linspace(top(tip), 5.3, pick(14, 8, 4, 2)); bow = np.c_[nose(z, inner_x), z]; s2 = np.unique(np.r_[np.linspace(a, bow[-1, 0], pick(60, 30, 12, 6)), -14.3, -14.2, 4.6, 4.7])[::-1]
    side.append(in_.sheet(np.vstack([np.c_[s, top(s)], bow[1:], np.c_[s2, foot(s2)][1:]]), "paint_white"))
    s = np.r_[np.linspace(AFT, 4, pick(60, 34, 14, 7)), np.linspace(4, 18.82, pick(60, 34, 14, 7))[1:]]; z = top(s); c = V3(s, np.maximum(hull(s, z) - .072, 0), z + .016); cap = rounded2([(-.115, -.022), (.115, -.022), (.115, .022), (-.115, .022)], .018, 3); side.append(sweep(c, 0, "wood_varnish", section=cap, smooth=46))
    side.append(slab_(np.array([(18.72, 0), (18.60, .11), (18.2, .30), (18.0, .30), (18.0, 0)]), 6.985, 7.055, "wood_varnish", .015) if L3() else none())
    z = np.linspace(.9, 6.98, pick(40, 24, 10, 5)); bar = sweep(V3(stem(z) - .035, 0 * z, z), .055, "paint_white", up=(0, 1, 0), n=12); z = np.linspace(.75, 3.3, 14); guard_ = sweep(V3(stem(z) - .020, 0 * z, z), .066, "chrome", up=(0, 1, 0), n=12)
    # the stern under water, and the bottom of the platform
    def stern(z0, z1, mat): z = np.linspace(z0, z1, pick(18, 10, 5, 3)); G = np.vstack([np.c_[hull(AFT, z), z], np.c_[-hull(AFT, z), z][::-1]]); A, T = web([G]); return Piece(np.c_[np.full(len(A), AFT), A][T[:, ::-1]], mat, np.tile((-1., 0, 0), (len(T), 3, 1)))
    body = bag(*side).both(); return bag(body, bar, guard_, stern(1.06, 1.96, "antifouling_paint"), stern(1.96, 2.3, "paint_navy"))
def side_line(s, z, off=0.): return V3(s, inner_x(s, z) + off, z)
def around(a, b, z, off=0., n=60):
    """The inside of the bulwark between two places, seen from above: (s, x)."""
    s = np.linspace(a, b, pick(n, n // 2, 12, 6)); return np.c_[s, np.maximum(inner_x(s, z) + off, 0)]

# ================================================================ stern, main deck
def stern_part():
    """The swimming platform, the stairs at both sides, and the block between them with the name."""
    g = round_([(-15.2, -3.36), (-15.2, 3.36), (-17.6, 3.40), (-18.15, 2.9), (-18.15, -2.9), (-17.6, -3.40)], [.02, .02, .55, .5, .5, .55], 8); p = [slab_(g, 2.22, PLATFORM - .012, "paint_white", .05), teak([smaller(g if area(g) > 0 else g[::-1], .10)], PLATFORM, .13)]
    q = g[(g[:, 0] < -15.3)]; q = q[np.argsort(np.arctan2(q[:, 1], -q[:, 0] - 15))]; p.append(sweep(np.c_[q, np.full(len(q), 2.36)], .035, "rubber_black", n=10))
    for e in (1, -1): p += [stairs(-15.75, PLATFORM, -14.2, MAIN, e * 2.42, e * 3.42, 6), *(level_([np.array([(a, e * 3.40), (a + .31, e * 3.40), (a + .31, e * (float(inner_x(a + .31, z)) + .03)), (a, e * (float(inner_x(a, z)) + .03))])], z, 'paint_white') for i in range(1, 6) for a, z in [(-15.75 + .31 * (i - 1), PLATFORM + .215 * i)]), plate(np.array([(-15.62, PLATFORM - .2), (-15.02, 4.60), (-14.72, 4.74), (-13.75, 4.74), (-13.75, 3.6), (-14.2, PLATFORM - .2)]), e * 2.28, e * 2.42, "paint_white", .03)]
    p += [plate(np.array([(-15.42, PLATFORM - .05), (-14.90, 4.52), (-14.62, 4.66), (-14.45, 4.66), (-14.45, 3.6), (-14.2, PLATFORM - .05)]), -2.29, 2.29, "paint_white", .04)]
    lean = math.atan2(.52, 4.52 - PLATFORM + .05); a, c = (-math.cos(lean), 0, math.sin(lean)), (math.sin(lean), 0, math.cos(lean)); on_stern = lambda q, z: q.to((-15.42 + (z - PLATFORM + .05) * math.tan(lean) - .001, 0, z), (0, -1, 0), a, c)
    if L3(): p += [on_stern(words("SEGARA", .30, "paint_navy", .014, track=1.35), 4.20), on_stern(words("BENOA", .105, "paint_navy", .010, track=1.5), 3.90)]
    if L2():
        door = np.array([(-1.95, -.52), (1.95, -.52), (1.95, .52), (-1.95, .52)]); g = np.insert(dense(round_(door, .10), .3), 1, .002, axis=1); p.append(on_stern(sweep(g, .006, "trim_black", True, up=(0, 1, 0), n=6), 3.20)); p += [on_stern(turned([(.05, 0), (.05, .01), (.03, .014)], "chrome", 18, .002).move(x, 0, 0), 3.2) for x in (-1.6, 1.6)]
        p += [cleat((-17.55, e * 2.95, PLATFORM), 20 * e) for e in (-1, 1)] + [cleat((-14.95, e * 3.62, float(top(-14.95)) + .035), 0) for e in ()]
        lad = [sweep(np.array([(-17.95, x, PLATFORM), (-17.95, x, PLATFORM + .62), (-18.05, x, PLATFORM + .74), (-18.20, x, PLATFORM + .66), (-18.24, x, PLATFORM - .1), (-18.24, x, 1.55)]), .019, "chrome", n=12) for x in (-.21, .21)] + [block_((-18.25, 0, z), (.07, .40, .025), "wood_varnish", .008) for z in (2.35, 2.08, 1.82, 1.60)]; p.append(bag(*lad).move(0, 1.7, 0))
    for e in (1, -1): q = np.array([(-16.9, e * 3.28, PLATFORM), (-17.45, e * 3.26, PLATFORM), (-17.82, e * 2.98, PLATFORM), (-18.0, e * 2.55, PLATFORM)]); p.append(rail(q, .86, wires=2, every=.62))
    return bag(*p)
def main_deck():
    """The teak of the main deck with the side decks, the house around the saloon, and what stands behind it."""
    a = around(-14.19, 4.6, MAIN, -.0, 70); g = np.vstack([a, [(4.6, 2.7)], [(-8.62, 2.7)]]); right = np.vstack([g, (g * (1, -1))[::-1]]); p = [teak([simpler(right, .002)], MAIN, .14)]
    p.append(slab_(np.array([(-8.7, -2.8), (4.6, -2.8), (4.6, 2.8), (-8.7, 2.8)]), MAIN - .12, MAIN - .004, "paint_white", 0) if L3() else none())
    house = Ring([(3.80, 5.4, -8.70, 2.86, .3, 3, .22, 2.6), (4.9, 5.4, -8.70, 2.86, .3, 3, .22, 2.6), (6.12, 5.4, -8.62, 2.80, .3, 3, .22, 2.6)]); g = round_([(-8.15, 4.36), (2.75, 4.36), (3.35, 5.86), (-7.95, 5.86)], .10, 5); side = house.side(g); door = house.rear(np.array([(0, 3.88), (1.62, 3.88), (1.62, 5.96), (0, 5.96)]))
    door = door if len(door) else None; full = house.band(3.80, 6.10, a=house.cf); w = [house.sheet([full, side, door], "paint_white")]; bars = [(np.stack([house.side(np.array([(s + .03, z)]))[0] for z in np.linspace(4.36, 5.86, 5)]), .055) for s in np.arange(-6.6, 3.0, 1.52)]; w.append(house.window(side, "glass_dark", .03, bars=bars if L3() else ())); w += [house.sheet([house.band(4.0, 6.02, a=house.cf), side, door], "leather_cream", -.10, back=True)] if L3() else []
    if L2(): w += [house.rope(side, .010, "chrome", .002, True, 6), house.reveal(door, 0, -.10, "trim_black")]
    p.append(bag(*w).both())
    # the wall where the side deck ends, with its door
    z = np.linspace(3.8, 6.25, 9); foot = np.minimum(inner_x(4.5, z) + .06, 3.75)  # it ends inside the side of the hull, which is narrower below
    p.append(bag(plate(np.vstack([[(2.8, 3.8)], np.stack([foot, z], 1), [(2.8, 6.25)]]), 0, .10, "paint_white", 0).to((4.55, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), *([block_((4.44, 3.17, 4.86), (.05, .66, 1.86), "paint_white", .02), block_((4.41, 3.17, 5.30), (.02, .34, .52), "glass_dark", .05), bar_((4.38, 2.92, 4.74), (4.38, 2.92, 4.94), .010, "chrome")] if L2() else [])).both())
    # behind the saloon: sofa, table, chairs, stair to the upper deck, two steel columns
    p += [sofa((-14.02, 0, MAIN), 4.3, 1.0, pillows=((-1.5, "cushion_navy", 12), (-1.05, "leather_cognac", -8), (1.45, "cushion_navy", -10)) if L2() else ()), table((-12.55, .25, MAIN), 1.05, 2.5)]
    p += [chair((-11.55, x, MAIN), 180 + t) for x, t in ((-.55, 4), (.25, 0), (1.05, -5))] if L3() else []
    if L2(): p += flowers((-12.55, .25, MAIN + .74)) + lantern((-12.6, .95, MAIN + .74), .7) + lantern((-14.95 + .42, 2.0, 4.665), .8) + lantern((-14.53, -2.0, 4.665), .8)
    p += [stairs(-12.35, MAIN, -9.62, UPPER, -2.72, -1.86, 11, closed=False), *(rail(np.array([(-12.25, x, MAIN + .15), (-9.62, x, UPPER + .02)]), .88, wires=2, every=1.0) for x in (-2.70, -1.88))]
    p += [bar_((-12.75, e * 3.02, MAIN), (-12.75, e * 3.02, 6.1), .042, "chrome", 16) for e in (1, -1)]
    if L2(): p += [cleat((-13.4, e * 3.42, MAIN), 0) for e in (1, -1)] + [turned([(.075, 0), (.085, .03), (.06, .06), (.06, .22), (.085, .26), (.085, .285), (0, .30)], "chrome", 22, .003).aim((-13.0, e * 3.40, MAIN), (0, 0, 1)) for e in (1, -1)]
    p.append(bag(*((block_((-10.0, 2.32, MAIN + .52), (1.5, .66, 1.04), "paint_white", .03), slab_(round_([(-10.8, 1.95), (-9.2, 1.95), (-9.2, 2.70), (-10.8, 2.70)], .05), MAIN + 1.04, MAIN + 1.08, "stone_white", .012), *(block_((-10.35 + .7 * i, 1.985, MAIN + .52), (.66, .02, .86), "wood_varnish", .008) for i in (0, 1))) if L3() else ()))); return bag(*p)
def flowers(o):
    """A vase with a few round blooms."""
    R = np.random.default_rng(3); p = [turned([(.05, 0), (.075, .03), (.085, .10), (.05, .18), (.055, .21)], "glass_clear", 48, .002).aim(o, (0, 0, 1))]
    for i in range(16): a, r = i * 2.4, .13 * math.sqrt((i + .5) / 16); c = (o[0] + r * math.cos(a), o[1] + r * math.sin(a), o[2] + .33 - r * .5 + R.uniform(-.015, .015)); p.append(turned([(.012, -.03), (.036, -.012), (.040, .008), (.026, .026), (0, .024)], ("stone_white", "cushion_cream", "flag_cloth_red")[i % 3], 10, 0, smooth=80).aim(c, (r * math.cos(a) * 3, r * math.sin(a) * 3, 1)))
    p += [sweep(np.array([o + np.array((0, 0, .05)), o + np.array((.04 * math.cos(a), .04 * math.sin(a), .2)), o + np.array((.15 * math.cos(a), .15 * math.sin(a), .25))]), .012, "leaf_green", n=5) for a in np.arange(7) * .9] if isinstance(o, np.ndarray) else []; return p
def lantern(o, k=1.):
    """A steel lantern with a candle."""
    o = np.asarray(o, float); w, h = .11 * k, .36 * k; p = [block_(o + (0, 0, .008), (w * 2, w * 2, .016), "chrome", .003), block_(o + (0, 0, h), (w * 2, w * 2, .016), "chrome", .003), turned([(w * .9, 0), (w * .35, .09 * k), (0, .10 * k)], "chrome", 16, .002).aim(o + (0, 0, h), (0, 0, 1)), turned([(.042 * k, 0), (.042 * k, .15 * k), (0, .15 * k)], "cushion_cream", 14, .003).aim(o + (0, 0, .016), (0, 0, 1)), turned([(.004, 0), (.011 * k, .015), (.004, .045 * k), (0, .055 * k)], "lamp_warm", 8, 0).aim(o + (0, 0, .165 * k), (0, 0, 1))]
    p += [bar_(o + (a * w * .92, b * w * .92, 0), o + (a * w * .92, b * w * .92, h), .006, "chrome", 6) for a in (-1, 1) for b in (-1, 1)] + [sweep(np.stack([o[0] + 0 * t, o[1] + .06 * k * np.cos(t), o[2] + h + .10 * k + .06 * k * np.sin(t)], -1), .004, "chrome", True, up=(1, 0, 0), n=6) for t in [np.linspace(0, 2 * np.pi, 16, endpoint=False)]]; return p

# ================================================================ the rooms behind the glass
def saloon():
    z = MAIN + .012; p = [level_([np.array([(-8.55, -2.74), (4.5, -2.74), (4.5, 2.74), (-8.55, 2.74)])], z, "wood_floor"), level_([np.array([(-8.55, -2.74), (4.5, -2.74), (4.5, 2.74), (-8.55, 2.74)])], 6.02, "ceiling_white", True), block_((4.46, 0, 4.94), (.08, 5.5, 2.14), "wood_walnut", 0)]
    if not L3(): return bag(*p)
    p += [sofa((-6.3, 2.0, MAIN), 2.9, .95, -90, pillows=((-.9, "leather_cognac", 6), (.95, "cushion_navy", -7))), sofa((-6.3, -2.0, MAIN), 2.9, .95, 90), block_((-6.3, 0, MAIN + .22), (1.5, .85, .40), "wood_walnut", .02), slab_(round_([(-7.1, -.47), (-5.5, -.47), (-5.5, .47), (-7.1, .47)], .06), MAIN + .42, MAIN + .46, "stone_white", .008), level_([round_([(-7.9, -1.45), (-4.7, -1.45), (-4.7, 1.45), (-7.9, 1.45)], .05)], z + .012, "cushion_cream")]
    p += [table((.6, 0, MAIN), 3.1, 1.25, mat="wood_walnut"), *(chair((s, x * 1.05, MAIN), -90 * x, "leather_cream") for s in ((-.35, .6, 1.55) if L2() else (.1, 1.2)) for x in (-1, 1)), block_((-2.6, 2.45, MAIN + .45), (1.9, .5, .90), "wood_walnut", .02), block_((-2.6, -2.45, MAIN + .45), (1.9, .5, .90), "wood_walnut", .02)]
    p += [block_((s, x, 6.005), (1.9, .10, .02), "lamp_warm", .004) for s in (-6.3, -2.4, .9) for x in (-1.3, 1.3)]
    if L2(): p += flowers(np.array((.6, 0, MAIN + .74))) + [plate(np.array([(-.75, 4.62), (.75, 4.62), (.75, 5.5), (-.75, 5.5)]), 0, .04, "paint_bronze", .01).to((4.41, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), plate(np.array([(-.70, 4.67), (.70, 4.67), (.70, 5.45), (-.70, 5.45)]), .03, .045, "paint_navy", 0).to((4.41, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1))]
    folds = lambda s0, s1, x: Piece(quads(np.stack([V3(np.linspace(s0, s1, 25), x + .035 * np.sin(np.arange(25) * np.pi / 2), z_) for z_ in (MAIN + .05, 5.98)]))[0], "curtain_cloth", smooth=80); p += [folds(s, s + .55, e * 2.66) for s in (-8.3, -2.1, 2.5) for e in (1, -1)] if L2() else []; return bag(*p)
def lounge():
    g = np.array([(-5.05, -2.6), (5.9, -2.6), (6.7, -1.9), (7.1, -1.), (7.2, 0), (7.1, 1.), (6.7, 1.9), (5.9, 2.6), (-5.05, 2.6)]); h = np.array([(-5.05, -2.55), (4.9, -2.55), (5.8, -1.6), (6.0, 0), (5.8, 1.6), (4.9, 2.55), (-5.05, 2.55)]); p = [level_([g], UPPER + .012, "wood_floor"), level_([h], 8.44, "ceiling_white", True), block_((2.2, 0, 7.4), (.08, 5.1, 2.1), "wood_walnut", 0)]
    if not L3(): return bag(*p)
    p += [sofa((-2.9, 1.85, UPPER), 3.1, .95, -90, "leather_cream", pillows=((-.9, "cushion_navy", 8),)), block_((-2.9, .55, UPPER + .20), (1.2, .7, .38), "wood_walnut", .02), block_((-1.9, -1.8, UPPER + .53), (2.6, .55, 1.06), "wood_walnut", .02), slab_(round_([(-3.3, -2.15), (-.5, -2.15), (-.5, -1.4), (-3.3, -1.4)], .06), UPPER + 1.06, UPPER + 1.10, "stone_white", .01), *(turned([(.19, 0), (.19, .02), (.03, .04), (.03, .68), (.19, .70), (.20, .77), (0, .78)], "leather_cognac", 20, .004).aim((s, -1.05, UPPER), (0, 0, 1)) for s in (-2.9, -1.9, -.9))]
    # the wheelhouse: a desk that follows the windows, screens, three seats
    d = round_([(4.75, -2.35), (5.45, -2.35), (6.35, -1.45), (6.6, 0), (6.35, 1.45), (5.45, 2.35), (4.75, 2.35), (5.15, 1.45), (5.45, 1.2), (5.45, -1.2), (5.15, -1.45)], .10, 4); p += [slab_(d, UPPER + .02, UPPER + .92, "wood_walnut", .02), slab_(shrink(d, -.02), UPPER + .92, UPPER + .97, "leather_cognac", .02), *(block_((5.62, x, UPPER + 1.12), (.05, .56, .32), "plastic_black", .012, tilt=18) for x in (-1.0, -.35, .35, 1.0)), *(block_((5.591, x, UPPER + 1.127), (.012, .52, .28), "screen_glass", .002, tilt=18) for x in (-1.0, -.35, .35, 1.0)), *(helm_chair((4.35, x, UPPER + .012)) for x in ((-.75, .75) if L2() else (0,)))]
    p += [block_((s, x, 8.425), (1.3, .09, .02), "lamp_warm", .004) for s in (-3.4, -.6) for x in (-1.2, 1.2)] + [lamp((4.2, x, 8.44), (0, 0, -1)) for x in (-1.5, 0, 1.5)]; return bag(*p)

# ================================================================ foredeck
FRONT_ = Ring([(5.30, 9.0, -20, 3.95, 2.3, 2.2, .3, 3), (6.32, 8.92, -20, 3.95, 2.3, 2.2, .3, 3)])
def meets(z):
    """The front wall of the owner's cabin until it reaches the bulwark, seen from above."""
    u = np.linspace(0, FRONT_.cf, 300); q = FRONT_.place(u, np.full(300, z)); ok = q[:, 1] < inner_x(q[:, 0], z) + .02; n = int(np.argmin(ok)) if not ok.all() else 300; u = np.linspace(0, u[n], pick(40, 24, 10, 5)); return u, FRONT_.place(u, np.full(len(u), z))[:, :2]
def foredeck():
    u, w = meets(FORE); tip = float(nose(FORE, inner_x)[0]); b = around(float(w[-1, 0]), tip, FORE, 0, 60); half = np.vstack([w, b[1:-1], [(tip, 0)]]); g = np.vstack([half, (half * (1, -1))[-2:0:-1]]); hatch = round_([(12.5, -.36), (13.35, -.30), (13.35, .30), (12.5, .36)], .09, 5); p = [teak([simpler(g, .002)] + ([hatch] if L3() else []), FORE, .15)]
    if L3(): h = shrink(hatch if area(hatch) > 0 else hatch[::-1], .010); p += [teak([h], FORE + .004, .085, thick=.05), *([turned([(.075, -.004), (.075, .004), (.05, .010), (.045, .004), (0, .004)], "chrome", 24, .001).aim((12.72, 0, FORE + .004), (0, 0, 1)), *(block_((13.30, x, FORE + .006), (.06, .035, .008), "chrome", .002) for x in (-.2, .2))] if L2() else [])]
    p.append(FRONT_.sheet(np.vstack([np.c_[u, np.full(len(u), 5.30)], np.c_[u, np.full(len(u), 6.30)][::-1]]), "paint_white").both())
    # the shoulder between the band around the wheelhouse and the bulwark
    _, w = meets(6.28); a = around(4.3, float(w[-1, 0]), 6.28, .02, 30); g = np.vstack([w[::-1], [(4.3, 0)], a[:-1]]); p.append(level_([g], 6.285, "paint_white")); p.append(level_([g * (1, -1)], 6.285, "paint_white")); lip = np.c_[w, np.full(len(w), 6.262)]; p.append(sweep(np.vstack([lip[::-1], (lip * (1, -1, 1))[1:]]), .035, "paint_white", n=10))
    # steps in the middle, a sun bed at each side, a table
    p.append(stairs(10.35, FORE, 9.38, UPPER + .02, -.44, .44, 4, closed=True)); p += [rail(np.array([(10.28, x, FORE + .24), (9.42, x, UPPER + .02)]), .80, wires=1, every=.9) for x in (-.47, .47)] if L3() else []
    for e in (1, -1):
        q = round_([(8.8, e * .56), (11.0, e * .56), (11.25, e * 1.0), (10.55, e * 2.12), (8.45, e * 2.35)], [.05, .22, .25, .30, .05], 6); q = q if area(q) > 0 else q[::-1]; p.append(slab_(q, FORE, FORE + .30, "paint_white", .03))
        if L3():
            c = smaller(q, .03); c = c[(c[:, 0] > 0)]; cut_ = lambda lo, hi: (lambda r: r if area(r) > 0 else r[::-1])(clip_(c, lo, hi)); p += [slab_(cut_(e * .56, e * 1.40), FORE + .30, FORE + .44, "cushion_cream", .05, 60), slab_(cut_(e * 1.415, e * 2.4), FORE + .30, FORE + .44, "cushion_cream", .05, 60), pile((9.02, e * 1.02, FORE + .62), (.20, .80, .40), "cushion_cream", "cushion_navy", .06, .02, tilt=14), pile((8.88, e * 1.82, FORE + .62), (.20, .74, .40), "cushion_cream", "cushion_navy", .06, .02, tilt=14, turn=e * 12)]
            p += [block_((9.33, e * 1.0, FORE + .64), (.13, .42, .42), "cushion_navy", .055, .035, tilt=24), block_((9.22, e * 1.75, FORE + .64), (.13, .42, .42), "leather_cognac", .055, .035, tilt=24, turn=e * 10)] if L2() else []
    # the working end: two windlasses with their chains, bollards, ropes, the staff at the bow
    for e in (1, -1):
        if L3(): p += [windlass((14.35, e * .62, FORE), e), chain(np.array([(14.50, e * .66, FORE + .115), (15.0, e * .66, FORE + .15), (15.42, e * .66, FORE + .13), (15.62, e * .66, FORE + .02)])), block_((15.02, e * .66, FORE + .065), (.26, .16, .12), "chrome", .02), turned([(.10, 0), (.13, .02), (.10, .05), (.075, .045), (.075, -.02)], "chrome", 24, .003).aim((15.62, e * .66, FORE), (0, 0, 1)), coiled((13.55, e * 1.55, FORE)), coiled((12.1, e * 2.05, FORE), .22, 3)]
        for s in (13.9, 11.4) if L2() else ():
            x = float(inner_x(s, FORE)) - .30; p += [slab_(round_([(s - .30, e * x - .10), (s + .30, e * x - .10), (s + .30, e * x + .10), (s - .30, e * x + .10)], .05), FORE, FORE + .02, "chrome", .006), *(turned([(.07, .02), (.062, .05), (.062, .26), (.085, .29), (.085, .315), (0, .33)], "chrome", 24, .003).aim((s + d, e * x, FORE), (0, 0, 1)) for d in (-.17, .17))]
    # the rail on the bulwark follows the bow, polished steel on varnished wood
    s = np.linspace(8.4, 18.05, pick(60, 34, 14, 7)); z = top(s); one = V3(s, np.maximum(hull(s, z) - .072, 0), z + .036); p += [rail(one * (1, e, 1), .52, wires=1, every=1.2) for e in (1, -1)]; a = one[-1] + (0, 0, .52); p.append(sweep(np.array([a, (18.42, a[1] * .55, a[2] - .01), (18.50, 0, a[2] - .02), (18.42, -a[1] * .55, a[2] - .01), a * (1, -1, 1)]), .019, "chrome", n=12)) if L3() else None
    if L3(): p += [bar_((18.25, 0, 7.04), (18.42, 0, 8.35), .016, "chrome"), turned([(0, -.02), (.028, 0), (0, .03)], "chrome", 12, 0).aim((18.42, 0, 8.36), (0, 0, 1))]
    return bag(*p)
def clip_(G, lo, hi):
    """The part of an outline (s, x) between two values of x."""
    lo, hi = min(lo, hi), max(lo, hi); q = [tuple(p) for p in dense(G, .05)]
    for sign, v in ((1, lo), (-1, hi)):
        r = []
        for a, b in zip(q, q[1:] + q[:1]):
            A, B = sign * (a[1] - v), sign * (b[1] - v)
            if A >= 0: r.append(a)
            if A * B < 0: t = A / (A - B); r.append((a[0] + (b[0] - a[0]) * t, v))
        q = r
    q = np.array(q); return simpler(q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-6], .003)

# ================================================================ upper deck
narrow = lambda s: hull(np.minimum(s, 9.6), 6.3) / 3.9
BAND = Ring([(5.92, 9.0, -12.80, 3.46, 5.6, 2.2, 1.3, 2.5), (5.97, 9.15, -13.02, 3.62, 5.6, 2.2, 1.35, 2.5), (6.10, 9.38, -13.22, 3.76, 5.6, 2.2, 1.4, 2.5), (6.34, 9.45, -13.32, 3.82, 5.6, 2.2, 1.4, 2.5), (6.72, 9.36, -13.27, 3.80, 5.6, 2.2, 1.4, 2.5), (7.27, 9.10, -13.08, 3.70, 5.6, 2.2, 1.4, 2.5)], narrow, V=np.r_[5.97, 6.03, 6.10, 6.2, np.linspace(6.34, 7.2, 8)])
band_top = pchip([-13.4, -6.5, -4.2, -1.2, .8, 9.6], [6.60, 6.64, 6.76, 7.17, 7.26, 7.26])
def upper_deck():
    p = []; notch = .47
    w = [BAND.belt(5.92, band_top, "paint_white", notch), BAND.belt(5.92, UPPER, "paint_white", 0, notch), BAND.belt(UPPER - .02, band_top, "paint_white", notch, off=-.13, back=True)]; q = BAND.band(UPPER - .02, band_top, a=notch); n = len(q) // 2; line = q[n:][::-1]; c = BAND.at(line[:, 0], line[:, 1], -.065); w.append(sweep(c, 0, "paint_white", section=rounded2([(-.078, -.03), (.078, -.03), (.078, .035), (-.078, .035)], .03, 4), smooth=50)); h = np.linspace(UPPER - .02, c[0, 2] + .034, pick(12, 7, 3, 2)); e = [BAND.at(np.full(len(h), notch), h, d)[:, [0, 2]] for d in (.004, -.134)]; w.append(plate(np.vstack([e[0], e[1][::-1]]), notch - .035, notch + .012, "paint_white", .010))
    if L3(): w += [BAND.stroke(BAND.side(np.array([(-12.0, 6.24), (6.2, 6.24)])), .030, "paint_bronze", .004)]
    if L2(): w += [BAND.stroke(BAND.side(np.array([(-6.2 + .16 * i, 6.36 + .062 * i), (-3.4 + .10 * i, 6.36 + .062 * i)])), .024, "trim_black", .003) for i in range(4)]
    p.append(bag(*w).both()); hole = np.array([(-12.05, -2.78), (-9.60, -2.78), (-9.60, -1.80), (-12.05, -1.80)])
    floor = BAND.plan(UPPER, -.12); house = np.array([(-5.15, -2.6), (5.6, -2.6), (6.9, -1.6), (7.3, 0), (6.9, 1.6), (5.6, 2.6), (-5.15, 2.6)]); p.append(teak([simpler(floor, .003), hole, house], UPPER, .14)); under = BAND.plan(5.925, .01); p.append(level_([under, hole], 5.985, "ceiling_white", True))
    if L3():
        for a, b in zip(hole, np.roll(hole, -1, 0)): P = quads(np.stack([np.array([(*a, 5.985), (*b, 5.985)]), np.array([(*a, UPPER), (*b, UPPER)])]))[0]; p.append(Piece(P, "paint_white", smooth=20))
        p += [lamp((s, x, 5.985), (0, 0, -1)) for s in (-11.6, -9.6) for x in (-.7, .8, 2.2)] + [lamp((s, e * 3.22, 5.985), (0, 0, -1), .035) for s in (-7, -4.5, -2, .5, 3) for e in (1, -1)]
        p += [rail(np.array([(-12.05, -1.77, UPPER), (-9.75, -1.77, UPPER)]), .92, every=1.1), rail(np.array([(-12.08, -2.80, UPPER), (-12.08, -1.77, UPPER)]), .92, every=1.0)]
    # rails on the band: aft and along the sides until it is high enough
    u = np.linspace(BAND.cf + 4.6, BAND.end, pick(90, 48, 18, 8)); q = BAND.place(u, np.full(len(u), 6.6)); z = band_top(q[:, 0]); q = BAND.at(u, z, -.065); half = q[:, :]; high = np.clip(7.36 - z, .10, 1); path = np.c_[half[:, :2], z + .03]; k = high > .12; path = path[k]; both_ = np.vstack([path, (path * (1, -1, 1))[-2::-1]]); p.append(rail(both_, .70, wires=2, every=1.25))
    # the house: lounge behind, wheelhouse in front
    H = Ring([(6.22, 7.62, -5.20, 2.74, 3.7, 2.4, .25, 2.6), (7.22, 7.50, -5.20, 2.74, 3.7, 2.4, .25, 2.6), (7.40, 7.36, -5.19, 2.73, 3.7, 2.4, .25, 2.6), (8.36, 6.02, -5.14, 2.64, 3.2, 2.4, .25, 2.6), (8.60, 5.80, -5.12, 2.62, 3.1, 2.4, .25, 2.6)], V=np.r_[np.linspace(6.3, 7.2, 5), np.linspace(7.3, 8.5, 9)]); door = H.rear(np.array([(0, 6.33), (1.42, 6.33), (1.42, 8.34), (0, 8.34)]))
    side = H.side(round_([(-4.75, 7.10), (3.0, 7.10), (3.0, 8.28), (-4.55, 8.28)], [.10, 0, 0, .10], 5)); lowest = pchip([-4.75, 1.5, 3.2, 5.0, 7.5], [7.10, 7.10, 7.18, 7.38, 7.45]); U = np.linspace(0, float(H.side(np.array([(-4.2, 7.7)]))[0, 0]), pick(150, 80, 24, 10)); s_ = H.place(U, np.full(len(U), 7.4))[:, 0]; end = side[(side[:, 0] > U[-1])]; low = np.c_[U, lowest(s_)]; high = np.c_[U, np.full(len(U), 8.28)]; uz = H.side(np.array([(-4.65, 7.2), (-4.65, 7.7), (-4.55, 8.18)])); pane = np.vstack([low, uz, high[::-1]]); full = H.band(6.22, 8.56)
    w = [H.sheet([np.vstack([low, uz, high[::-1], full[len(full) // 2:][::-1], full[:len(full) // 2][::-1]]), door], "paint_white")]; w.append(H.sheet(pane, "glass_dark", -.03))
    if L3():
        edge = np.vstack([low, uz, high[::-1]]); r = edge; A, B = H.at(r[:, 0], r[:, 1], 0), H.at(r[:, 0], r[:, 1], -.05); w.append(Piece(quads(np.stack([A, B]))[0], "trim_black", smooth=50))
        def post(u0, u1, w_): z0, z1 = np.interp(u0, low[:, 0], low[:, 1]), 8.28; return H.stroke(np.array([(u0 + (u1 - u0) * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 5)]), w_, "trim_black", -.022)
        k = H.cf; w += [post(a, a * .97, .07) for a in (.62, 1.86, 3.05, 4.05)] + [post(k + d, k + d - .02, .06) for d in np.arange(1.0, k + 9, 1.5) if k + d < U[-1] - .2]
        w.append(H.belt(6.32, 7.08, "leather_cream", k + .6, H.cf + H.ls, -.09, True)); w.append(H.reveal(door, 0, -.10, "trim_black"))
    if L2():  # wipers, a life ring, lamps in the wall
        for a in (.62, 1.86, 3.05): q = np.array([(a - .10, 7.36), (a - .32, 7.74), (a - .55, 8.10)]); w += [H.rope(q, .009, "plastic_black", .035, n=6), H.rope(q[1:] + (.012, 0), .012, "rubber_black", .012, n=6), turned([(.028, 0), (.028, .04), (.015, .05)], "plastic_black", 12, .002).aim(H.at(a - .10, 7.36), H.normal(a - .10, 7.36))]
        w += [lamp(H.at(float(H.side(np.array([(s, 6.75)]))[0, 0]), 6.75), (0, 1, 0), .04) for s in (-4, -1, 2)]
    p.append(bag(*w).both())
    if L2():
        for e in (1, -1): o = np.array((3.9, e * 2.80, 6.72)); t = np.linspace(0, 2 * np.pi, 28, endpoint=False); c = np.stack([o[0] + .30 * np.cos(t), 0 * t + o[1], o[2] + .30 * np.sin(t)], -1); r = sweep(c, .058, "life_orange", True, up=(0, 1, 0), n=12); r = r.paint("stone_white", lambda m: np.abs(np.mod(np.arctan2(m[:, 2] - o[2], m[:, 0] - o[0]) + np.pi / 4, np.pi / 2) - np.pi / 4) < .16); p.append(r)
    # a table for eight in the shade, sun beds behind it, rafts
    p += [table((-7.2, .75, UPPER), 1.15, 2.9)] + ([chair((-7.2 + d * .95, x, UPPER), 180 if d > 0 else 0) for d in (-1, 1) for x in (-.25, .75, 1.75)] if L3() else []) + [lounger((-11.35, x, UPPER), 180 + t) for x, t in ((-.75, 4), (.55, 4), (1.85, 4))]
    p += [stairs(-8.55, UPPER, -5.75, SUN, -2.62, -1.76, 11, closed=False), *(rail(np.array([(-8.45, x, UPPER + .15), (-5.75, x, SUN + .02)]), .88, wires=2, every=1.0) for x in (-2.60, -1.78))]
    if L2(): p += flowers(np.array((-7.2, .75, UPPER + .74))) + lantern((-7.2, 1.7, UPPER + .74), .65) + [block_((-11.95, 1.2, UPPER + .2), (.36, .36, .40), "wood_varnish", .02)]
    for e in (1, -1):
        for s in (-10.4, -8.9): p.append(raft((s, e * 3.44, 6.98), e)) if L3() else None
    # the name on both sides
    if L3():
        t = words("SEGARA", .34, "paint_navy", .016, track=1.3)
        for e in (1, -1):
            u0 = float(BAND.side(np.array([(-.2, 6.78)]))[0, 0]); q = t.copy(); u, z = u0 + e * q.P[..., 0], 6.76 + q.P[..., 2]; base = BAND.at(u, z) + BAND.normal(u, z) * (q.P[..., 1:2] + .001); base = base * (1, e, 1); q = Piece(base, "paint_navy", smooth=30); c = np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0]); front = t.N[:, 0, 1] > .5; flip = (c[front][:, 1] * e).sum() < 0; p.append(Piece(q.P[:, ::-1] if flip else q.P, "paint_navy", smooth=30))
    return bag(*p)
def raft(o, e):
    """A life raft in its white drum, on a steel cradle outside the rail."""
    p = [turned([(.02, -.52), (.20, -.52), (.255, -.47), (.255, -.05), (.272, -.04), (.272, .04), (.255, .05), (.255, .47), (.20, .52), (0, .52)], "raft_white", 64, .02).aim((0, 0, 0), (1, 0, 0))]
    if L2(): t = np.linspace(0, 2 * np.pi, 26, endpoint=False); p += [sweep(np.stack([0 * t + s, .268 * np.cos(t), .268 * np.sin(t)], -1), .012, "plastic_black", True, up=(1, 0, 0), n=6) for s in (-.3, .3)] + [sweep(np.array([(s, -.24, -.02), (s, -.22, -.20), (s, 0, -.285), (s, .22, -.20), (s, .24, -.02)]), .016, "chrome", n=8) for s in (-.36, .36)]
    return bag(*p).move(*o)

# ================================================================ sun deck, hardtop, mast
SUNBAND = Ring([(8.38, 6.45, -9.05, 2.95, 4.0, 2.3, 1.1, 2.5), (8.42, 6.72, -9.28, 3.14, 4.1, 2.3, 1.15, 2.5), (8.54, 6.98, -9.48, 3.28, 4.2, 2.3, 1.2, 2.5), (8.70, 6.92, -9.54, 3.32, 4.2, 2.3, 1.2, 2.5), (9.05, 6.10, -9.50, 3.30, 4.0, 2.3, 1.2, 2.5), (9.56, 4.75, -9.36, 3.20, 3.4, 2.3, 1.2, 2.5), (9.75, 4.50, -9.30, 3.16, 3.3, 2.3, 1.2, 2.5)], V=np.r_[8.42, 8.47, 8.54, 8.62, 8.70, np.linspace(8.85, 9.6, 7)], ref=9.0)
sun_top = pchip([-9.6, -6.2, -4.0, -1.0, .5, 7], [9.02, 9.06, 9.18, 9.50, 9.55, 9.55])
HOT = (-7.45, .95)
def sun_deck():
    q = SUNBAND.band(SUN - .02, sun_top); w = [SUNBAND.belt(8.38, sun_top, "paint_white"), SUNBAND.belt(SUN - .02, sun_top, "paint_white", off=-.11, back=True)]; n = len(q) // 2; line = q[n:][::-1]; c = SUNBAND.at(line[:, 0], line[:, 1], -.055); w.append(sweep(c, 0, "paint_white", section=rounded2([(-.066, -.028), (.066, -.028), (.066, .03), (-.066, .03)], .026, 4), smooth=50))
    if L3(): w.append(SUNBAND.stroke(SUNBAND.side(np.array([(-8.0, 8.60), (3.0, 8.60)])), .024, "paint_bronze", .004))
    # the dark windscreen on the edge in front
    S = Ring([(9.50, 4.86, -9.36, 3.21, 3.45, 2.3, 1.2, 2.5), (9.98, 4.30, -9.36, 3.12, 3.3, 2.3, 1.2, 2.5)]); e_ = float(S.side(np.array([(.2, 9.7)]))[0, 0]); U = np.linspace(0, e_, pick(70, 40, 16, 8)); hi = 9.96 - .42 * np.clip((U - e_ * .72) / (e_ * .28), 0, 1) ** 1.6; w.append(S.sheet(np.vstack([np.c_[U, np.full(len(U), 9.55)], np.c_[U, hi + .02][::-1]]), "glass_dark", -.055)); w.append(S.rope(np.c_[U, hi + .02], .014, "chrome", -.055, n=8)); p = [bag(*w).both()]
    hole = np.array([(-8.35, -2.70), (-5.72, -2.70), (-5.72, -1.70), (-8.35, -1.70)]); floor = SUNBAND.plan(SUN, -.10); tub = ring_(1.12, 44, HOT); p.append(teak([simpler(floor, .003), hole, tub], SUN, .13)); under = SUNBAND.plan(8.385, .01); p.append(level_([under, hole], 8.445, "ceiling_white", True))
    if L3():
        for a, b in zip(hole, np.roll(hole, -1, 0)): p.append(Piece(quads(np.stack([np.array([(*a, 8.445), (*b, 8.445)]), np.array([(*a, SUN), (*b, SUN)])]))[0], "paint_white", smooth=20))
        p += [lamp((s, x, 8.445), (0, 0, -1)) for s in (-8.4, -6.2) for x in (-.6, .75, 2.1)]; p += [rail(np.array([(-8.35, -1.67, SUN), (-5.9, -1.67, SUN)]), .92, every=1.2), rail(np.array([(-8.38, -2.72, SUN), (-8.38, -1.67, SUN)]), .92, every=1.0)]
    u = np.linspace(SUNBAND.cf + 5.6, SUNBAND.end, pick(80, 42, 16, 8)); s = SUNBAND.place(u, np.full(len(u), 9.0))[:, 0]; z = sun_top(s); q = SUNBAND.at(u, z, -.055); path = np.c_[q[:, :2], z + .028]; p.append(rail(np.vstack([path, (path * (1, -1, 1))[-2::-1]]), .68, wires=2, every=1.25))
    p += [jacuzzi(), helm()]
    # in the shade: an L-shaped sofa with its table, a bar with three stools
    p += [sofa((-1.35, 2.35, SUN), 3.4, .95, -90, seats=4, arms=(0, 1), pillows=((-1.2, "cushion_navy", 8), (.2, "leather_cognac", -8), (1.2, "cushion_navy", 5))), sofa((-3.28, 1.60, SUN), 1.55, .92, 0, arms=(0, 0), seats=2), table((-1.55, 1.15, SUN), 1.7, .85, .66)]
    p += [block_((-1.9, -2.35, SUN + .52), (2.6, .60, 1.04), "paint_white", .04), slab_(round_([(-3.3, -2.75), (-.5, -2.75), (-.5, -1.85), (-3.3, -1.85)], .10), SUN + 1.04, SUN + 1.085, "stone_white", .014)] + ([bag(turned([(.17, 0), (.17, .02), (.028, .04), (.028, .64), (.17, .67), (.185, .74), (0, .75)], "leather_cognac", 22, .004).aim((s, -1.42, SUN), (0, 0, 1))) for s in (-2.8, -1.95, -1.1)] if L3() else [])
    if L2(): p += [block_((-1.0, -2.40, SUN + 1.13), (.66, .42, .09), "chrome", .02), *(turned([(.030, 0), (.034, .01), (.034, .15), (.012, .20), (.012, .26), (0, .262)], m, 14, .002).aim((-2.5 + .13 * i, -2.48 + .05 * (i % 2), SUN + 1.085), (0, 0, 1)) for i, m in enumerate(("glass_clear", "leaf_green", "glass_clear", "paint_bronze")))] + flowers(np.array((-1.55, 1.15, SUN + .66)))
    # the sun bed in front of the skipper's desk
    p += [slab_(round_([(2.5, .62), (3.75, .62), (3.35, 1.75), (2.5, 2.55)], [.05, .15, .3, .05], 5), SUN, SUN + .34, "paint_white", .03), slab_(round_([(2.53, .65), (3.71, .65), (3.32, 1.72), (2.53, 2.49)], [.05, .15, .3, .05], 5), SUN + .34, SUN + .47, "cushion_cream", .045, 60)]
    return bag(*p)
def jacuzzi():
    """The round whirlpool: a white tub in varnished wood, two steps, water with its foam."""
    s, x = HOT; z = SUN; at = lambda q: q.aim((s, x, z), (0, 0, 1)); p = [at(turned([(1.14, -.02), (1.14, .60)], "paint_white", 130, 0)), at(turned([(1.13, .60), (1.19, .605), (1.19, .655), (.93, .665), (.90, .62)], "wood_varnish", 130, .012)), at(turned([(.91, .64), (.88, .30), (.74, .22), (.60, .20), (.56, -.10), (0, -.12)][::-1], "tile_pool", 110, .02)), at(turned([(.895, .515), (0, .515)], "pool_water", 110, 0))]
    p += [stairs(s - 1.72, z, s - 1.12, z + .60, x - .45, x + .45, 3)] if L3() else []
    if L2():
        R = np.random.default_rng(5); p += [turned([(r, 0), (r * .75, r * .35), (0, r * .5)], "stone_white", 8, 0, smooth=80).aim((s + d * math.cos(a), x + d * math.sin(a), z + .513), (0, 0, 1)) for a, d, r in zip(R.uniform(0, 6.3, 70), .78 * np.sqrt(R.random(70)), R.uniform(.008, .030, 70))]
        p += [turned([(.030, 0), (.030, .012), (.012, .016)], "chrome", 12, .001).aim((s + .885 * math.cos(a), x + .885 * math.sin(a), z + .40), (-math.cos(a), -math.sin(a), 0)) for a in np.arange(8) * np.pi / 4] + [sweep(np.array([(s + .95, x - .5, z + .66), (s + .93, x - .5, z + .92), (s + .70, x - .42, z + .95), (s + .58, x - .38, z + .60)]), .017, "chrome", n=10)]
    return bag(*p)
def helm():
    """The upper steering place: a white desk with screens, and two seats."""
    o = np.array((2.75, -.95, SUN)); g = np.array([(.42, 0), (.55, .62), (.42, .98), (.18, 1.10), (-.18, .92), (-.22, .80), (-.10, .74), (-.06, 0)]); p = [plate(rounded2(g, .05, 4), -.95, .95, "paint_white", .03).move(*o)]; t = math.degrees(math.atan2(.18, .36))
    if L3(): p += [block_(o + (-.012, x, 1.018), (.42, .52, .016), "screen_glass", .006, tilt=t) for x in (-.62, 0, .62)] + [helm_chair(o + (-1.15, x, 0)) for x in (-.45, .45)]
    if L2(): p += [bag(turned([(.045, 0), (.045, .02), (.012, .03), (.012, .10), (.022, .12), (0, .13)], "chrome", 14, .002)).aim(o + (-.17, x, .87), (-.45, 0, 1)) for x in (.42, .52)]
    return bag(*p)
TOP = Ring([(11.02, 2.05, -5.15, 2.42, 2.4, 2.5, 1.5, 2.6), (11.05, 2.36, -5.42, 2.66, 2.6, 2.5, 1.7, 2.6), (11.15, 2.50, -5.55, 2.78, 2.7, 2.5, 1.8, 2.6), (11.25, 2.36, -5.42, 2.68, 2.6, 2.5, 1.7, 2.6), (ROOF, 1.95, -5.05, 2.36, 2.4, 2.5, 1.5, 2.6)], V=np.linspace(11.04, 11.29, 6), ref=11.15)
MAST = -2.55
def hardtop():
    p = [TOP.belt(11.02, ROOF, "paint_white").both(), level_([TOP.plan(ROOF)], ROOF, "paint_white"), level_([TOP.plan(11.02)], 11.02, "ceiling_white", True)]; a = pick(1, 1, 0, 0)
    leg = np.vstack([curve_part(np.array([(-6.0, SUN), (-5.55, 9.35), (-4.75, 10.25), (-4.35, 11.10)], float), False, 6), curve_part(np.array([(-1.55, 11.10), (-2.35, 10.62), (-3.35, 9.75), (-3.95, SUN)], float), False, 6)]); hole = round_([(-4.95, 9.20), (-4.05, 9.20), (-2.75, 10.55), (-3.95, 10.55)], [.12, .10, .16, .20], 5)
    for e in (1, -1): q = plate([leg, hole] if L3() else leg, 2.52, 2.74, "paint_white", .035); q.P[..., 1] -= (q.P[..., 2] - SUN) * .045 - .10; p += [q if e > 0 else q.mirror(), bar_((1.35, e * 2.10, 11.05), (1.75, e * 2.42, SUN + .02), .032, "chrome", 14)]
    if L2(): p += [lamp((s, x, 11.02), (0, 0, -1), .05) for s in (-4, -2.4, -.8, .8) for x in (-1.6, 0, 1.6)] + [block_((-1.4, e * 2.05, 11.012), (4.6, .03, .02), "lamp_warm", .004) for e in (1, -1)]
    # the mast: a wing that stands upright and leans back, with two arms for antennas and lamps
    M = Ring([(ROOF - .05, 0, -1.75, .26, .7, 2, .8, 2), (ROOF + .25, -.12, -1.62, .18, .6, 2, .8, 2), (12.6, -.62, -1.72, .13, .45, 2, .55, 2), (13.55, -1.02, -1.76, .09, .3, 2, .4, 2)]); mast = [M.belt(ROOF - .05, 13.55, "paint_white").both(), level_([M.plan(13.55)], 13.55, "paint_white")]
    wing = lambda s, z, w, d: slab_(round_([(s + d * .5, -w * .32), (s + d * .5, w * .32), (s - d * .15, w), (s - d * .5, w), (s - d * .5, -w), (s - d * .15, -w)], [.1, .1, .08, .05, .05, .08], 4), z - .035, z + .035, "paint_white", .025); mast += [wing(-1.05, 12.35, 1.35, .72), wing(-1.30, 13.05, .85, .55), slab_(round_([(.55, -.20), (.55, .20), (-.7, .16), (-.7, -.16)], [.14, .14, .02, .02], 4), 12.02, 12.08, "paint_white", .02)]
    if L3():
        mast += [turned([(.12, 0), (.12, .10), (.16, .13), (.16, .26), (.10, .30)], "paint_white", 24, .01).aim((.30, 0, 12.08), (0, 0, 1)), dome((-1.12, 1.02, 12.385), .15, .30), dome((-1.12, -1.02, 12.385), .15, .30), bar_((-1.4, 0, 13.5), (-1.46, 0, 14.35), .018, "paint_white"), turned([(.05, 0), (.05, .02), (.035, .03), (.035, .09), (.05, .10), (0, .12)], "lamp_white", 14, .002).aim((-1.46, 0, 14.35), (0, 0, 1))]
        for e, m in ((1, "lamp_red"), (-1, "lamp_green")): mast += [turned([(.04, 0), (.04, .02), (.032, .025), (.032, .085), (.04, .09), (0, .11)], m, 14, .002).aim((-1.42, e * .78, 13.085), (0, 0, 1))]
        for x, h in ((.55, .7), (-.55, .9)): mast.append(bar_((-1.42, x, 13.08), (-1.44, x, 13.08 + h), .008, "paint_white", 6))
    if L2(): mast += [turned([(.035, 0), (.03, .30), (.055, .36), (.075, .38)], "chrome", 16, .002).aim((.15 - .9, e * .45, 12.42), (1, 0, .05)) for e in (.7, 1.)] + [turned([(.06, -.09), (.085, -.06), (.085, .06), (.06, .09), (0, .09)], "chrome", 20, .004).aim((-.70, -.62, 12.52), (1, 0, 0)), sweep(np.array([(-1.44, -.55, 13.92), (-1.34, -.55, 13.98), (-1.60, -.55, 13.98)]), .006, "plastic_black", n=6)]
    p.append(bag(*mast).move(MAST, 0, 0)); p += [dome((-4.45, e * 1.35, ROOF - .01), .43, .98) for e in (1, -1)]
    if L3(): p += [sweep(np.array([(s, e * 2.35, 11.2), (s - .02, e * 2.36, 12.6), (s - .10, e * 2.37, 14.2)]), .011, "paint_white", n=6) for s, e in ((-1.2, 1), (-1.2, -1))]
    if L2(): p += [block_((1.0, x, ROOF + .02), (.62, .62, .05), "glass_dark", .02) for x in (-.8, .8)] + [bag(turned([(.09, 0), (.09, .10), (.05, .14)], "chrome", 18, .004).aim((1.75, 0, ROOF - .02), (0, 0, 1)), turned([(.10, -.09), (.13, -.07), (.13, .08), (.115, .09)], "chrome", 24, .004).aim((1.75, 0, ROOF + .22), (1, 0, .06)), turned([(.112, .078), (0, .082)], "lamp_white", 20, 0).aim((1.75, 0, ROOF + .22), (1, 0, .06)))]
    return bag(*p)
def fins():
    """The sweeping wings that tie the decks together: from the bulwark up to the upper deck, and from there to the sun deck."""
    def fin(points, x0, x1, lean, z0, sharp=()): q = curve_part(np.array([(*p, 0) for p in points], float), True, pick(10, 6, 3, 1), sharp)[:, :2]; p = plate(simpler(q, pick(.0005, .002, .01, .04)), x0, x1, "paint_white", .045); p.P[..., 1] += (p.P[..., 2] - z0) * lean; return Piece(p.P, "paint_white", smooth=50).both()
    a = fin([(-13.2, 4.93), (-11.5, 5.10), (-10.0, 5.52), (-8.9, 6.02), (-6.0, 6.02), (-7.4, 5.62), (-8.7, 5.16), (-9.6, 4.93)], 3.60, 3.78, -.02, 4.9, (0, 3, 4, 7)); b = fin([(-9.3, 6.62), (-7.9, 6.86), (-6.6, 7.45), (-5.4, 8.45), (-2.4, 8.45), (-4.0, 7.72), (-5.2, 7.02), (-6.0, 6.64)], 3.60, 3.76, -.27, 6.62, (0, 3, 4, 7)); return bag(a, b)

# ================================================================ what moves
def radar(): return bag(block_((0, 0, .06), (.10, 1.95, .12), "paint_white", .03), turned([(.07, -.06), (.07, .01)], "steel_dark", 18, 0).aim((0, 0, 0), (0, 0, 1)), *([block_((.052, 0, .06), (.004, 1.80, .03), "paint_navy", 0)] if L2() else []))
def flag():
    """Red over white on a leaning staff, in a light wind."""
    d = unit(np.array((-.42, 0, 1.))); p = [bar_((0, 0, 0), d * 1.95, .020, "wood_varnish", 12), turned([(0, -.01), (.032, .02), (0, .05)], "bronze", 14, 0).aim(d * 1.95, d), turned([(.034, -.02), (.034, .16)], "chrome", 16, .002).aim((0, 0, 0), d)]; n = pick(40, 22, 10, 5); u = np.linspace(0, 1, n); wave = .10 * np.sin(u * 7.2) * u ** .7
    for a, b, m in ((1.86, 1.46, "flag_cloth_red"), (1.46, 1.06, "flag_cloth_white")):
        rows = [d * h + np.stack([-u * 1.18, wave * (1 + .25 * (1.86 - h)) + .03 * u, -.10 * u ** 2 - .02 * np.sin(u * 5)], -1) for h in np.linspace(a, b, pick(8, 5, 3, 2))]; P = quads(np.array(rows))[0]; p.append(Piece(P, m, smooth=80))
    return bag(*p)
def sliding(w, h):
    """One pane of a sliding door in its thin black frame; zero = its lower corner towards the middle of the boat."""
    p = [plate(np.array([(.02, .02), (w - .02, .02), (w - .02, h - .02), (.02, h - .02)]), -.008, .008, "glass_dark", 0)] + [plate(np.array(g), -.022, .022, "trim_black", .004) for g in ([(0, 0), (w, 0), (w, .06), (0, .06)], [(0, h - .05), (w, h - .05), (w, h), (0, h)], [(0, .06), (.05, .06), (.05, h - .05), (0, h - .05)], [(w - .05, .06), (w, .06), (w, h - .05), (w - .05, h - .05)])]
    if L2(): p += [bar_((.085, .045, .85), (.085, .045, 1.25), .012, "chrome")] + [bar_((.085, .02, z), (.085, .045, z), .008, "chrome", 6) for z in (.88, 1.22)]
    return bag(*p)
def propeller(way):
    """Five twisted blades of bronze on their hub; the axis is s."""
    p = [turned([(.10, .16), (.115, .05), (.105, -.10), (.075, -.22), (.02, -.28), (0, -.28)][::-1], "bronze", 28, .006).aim((0, 0, 0), (1, 0, 0))]; n, m = pick(14, 8, 4, 2), pick(12, 7, 3, 2); r = np.linspace(.09, .54, n); c = .36 * np.sin(np.linspace(.42, np.pi - .10, n)) ** .7; pitch = np.arctan2(.62, 2 * np.pi * r * 1.0); skew = .30 * ((r - .09) / .45) ** 2; v = np.linspace(-.5, .5, m); g = []
    for ri, ci, a, k in zip(r, c, pitch, skew): t = way * (v * ci * np.cos(a) / ri + k); g.append(np.stack([v * ci * np.sin(a) + .02, ri * np.cos(t), ri * np.sin(t)], -1))
    g = np.array(g); N = unit(np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1))); thick = (.020 * (1 - ((r - .09) / .47) ** 1.2))[:, None, None] * (1 - (2 * v) ** 2)[None, :, None] + .0015; blade = bag(Piece(quads(g + N * thick / 2)[0], "bronze", smooth=60), Piece(quads(g - N * thick / 2)[0][:, ::-1], "bronze", smooth=60)); return bag(*p, blade.ring(5, (1, 0, 0)))
def rudder(): k = Ring([(0, .34, -.52, .035, .3, 2, .8, 1.6), (.92, .40, -.62, .055, .3, 2, .8, 1.6)]); return bag(k.belt(0, .92, "antifouling_paint").both(), level_([k.plan(0)], 0, "antifouling_paint", True), level_([k.plan(.92)], .92, "antifouling_paint"), bar_((0, 0, .9), (0, 0, 1.35), .045, "steel_dark", 14)).move(0, 0, -.46)
def gear():
    """Shafts, their brackets, and the fin along the keel."""
    p = [plate(rounded2([(-13.6, .75), (-12.2, .10), (-4, .02), (-1.5, .10), (-1.5, .5), (-13.6, 1.1)], .12, 4), -.07, .07, "antifouling_paint", .04)]
    for e in (1, -1): p += [bar_((-9.6, e * 1.45, 1.05), (-14.35, e * 1.45, .70), .05, "steel_dark", 14), turned([(.09, -.18), (.10, 0), (.09, .18)], "bronze", 20, .01).aim((-13.75, e * 1.45, .745), (1, 0, .074)), *(sweep(np.array([(-13.75, e * 1.45, .745), (-13.70, e * (1.45 + d), 1.20)]), .03, "bronze", section=rounded2([(-.018, -.09), (.018, -.09), (.018, .09), (-.018, .09)], .016, 3), up=(1, 0, 0)) for d in (-.30, .30))]
    return bag(*p)
def anchor():
    """An anchor that sits in its pocket: shank, crown, and two flukes. Zero = the ring at its upper end; it hangs down and looks along x."""
    p = [plate(rounded2([(-.045, -.05), (.045, -.05), (.06, -.62), (-.06, -.62)], .02, 3), -.03, .03, "steel_satin", .010), sweep(np.stack([.055 * np.cos(np.linspace(0, 6.28, 18, endpoint=False)), 0 * np.arange(18), -.02 + .055 * np.sin(np.linspace(0, 6.28, 18, endpoint=False))], -1), .012, "steel_satin", True, up=(0, 1, 0), n=8), block_((0, 0, -.62), (.50, .13, .12), "steel_satin", .03)]
    for e in (1, -1): f = plate(rounded2([(e * .06, -.60), (e * .25, -.60), (e * .24, -.30), (e * .16, -.12), (e * .10, -.32)], [.02, .03, .05, .01, .03], 3), -.018, .018, "steel_satin", .008); p.append(f.move(0, .055, 0).turn(-8, (1, 0, 0), (0, 0, -.6)))
    return bag(*p)
def build():
    """Rows for release(): part, parent, piece, and the point around which it turns, in millimetres."""
    row = lambda name, on_, p, at=(0, 0, 0): (name, on_, p.move(*at), tuple(1000 * np.asarray(at, float))); D = SUN + .98
    out = [row("hull", None, bag(hull_part(), stern_part(), main_deck(), saloon(), foredeck(), gear())), row("decks", "hull", bag(upper_deck(), lounge(), fins())), row("sundeck", "decks", bag(sun_deck(), hardtop())), row("radar", "sundeck", radar(), (MAST + .30, 0, 12.40)), row("flag", "decks", flag(), (-13.22, 0, 6.66))]
    wheel = helm_wheel(); out += [("wheel_flybridge", "sundeck", wheel.turn(-24, (0, 1, 0)).move(2.44, -.95, D - .02), (2440, -950, (D - .02) * 1000)), ("wheel_bridge", "decks", wheel.turn(-24, (0, 1, 0)).move(5.28, 0, UPPER + .98), (5280, 0, (UPPER + .98) * 1000))]
    for name, on_, s, z, w, h in (("saloon", "hull", -8.62, 3.89, .80, 2.05), ("lounge", "decks", -5.10, 6.34, .70, 1.98)):
        for e, side in ((1, "left"), (-1, "right")): d = sliding(w, h).to(a=(0, e, 0), b=(-1, 0, 0)); out.append(row(f"{name}_door_{side}", on_, d, (s, 0, z))); k = out[0 if on_ == "hull" else 1]; fixed = sliding(w + .02, h).to(a=(0, e, 0), b=(-1, 0, 0)).move(s + .06, e * w, z); out[0 if on_ == "hull" else 1] = (k[0], k[1], bag(k[2], fixed), k[3])
    for e, side in ((1, "left"), (-1, "right")):
        out += [row(f"propeller_{side}", "hull", propeller(e), (-14.45, e * 1.45, .695)), row(f"rudder_{side}", "hull", rudder(), (-15.55, e * 1.45, .80))]
        if L3(): z = 4.66; s = 14.58; x = float(hull(s, z)); b = np.array((0, .92, -.38)); b = b / np.linalg.norm(b); n = unit(np.array((.42, 1., -.30))); a = unit(np.cross(n, (0, 0, 1.))); a = a if a[0] > 0 else -a; c = np.cross(a, n) if np.cross(a, n)[2] > 0 else np.cross(n, a); q = anchor().to((0, 0, 0), a, n, c); out.append(row(f"anchor_{side}", "hull", q if e > 0 else q.mirror(), (s, e * (x - .10), z)))
    return out

# ================================================================ pictures: the boat lies in calm water
SHOTS = ((38, 13), (142, 24), (90, 3), (38, 24, dict(at=(12.4, .4, 5.7), far=18)), (152, 22, dict(at=(-14.0, 0, 4.4), far=21)), (150, 38, dict(at=(-8.4, 0, 7.4), far=24)),
         (36, 34, dict(at=(.6, 0, 9.6), far=21)), (150, -5, dict(at=(-13.2, 0, 1.2), far=17, dry=True)))  # (degrees around, degrees up, and for a close look its place and distance)
def sea():
    """The studio floor becomes water at the height of the water line."""
    o = bpy.data.objects["_floor"]; o.location.z = WL; m = bpy.data.materials.new("_sea"); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.012, .085, .115, 1); b.inputs["Roughness"].default_value = .07; b.inputs["IOR"].default_value = 1.33; t = N.nodes.new("ShaderNodeTexCoord"); w = [N.nodes.new("ShaderNodeTexNoise") for _ in range(2)]; add = N.nodes.new("ShaderNodeMath"); bump = N.nodes.new("ShaderNodeBump")
    for n, k, d in zip(w, (.35, 1.6), (4, 5)): n.inputs["Scale"].default_value = k; n.inputs["Detail"].default_value = d; N.links.new(t.outputs["Object"], n.inputs["Vector"])
    add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = .35; N.links.new(w[1].outputs[0], add.inputs[0]); N.links.new(w[0].outputs[0], add.inputs[2]); bump.inputs["Strength"].default_value = .55; bump.inputs["Distance"].default_value = .35; N.links.new(add.outputs[0], bump.inputs["Height"]); N.links.new(bump.outputs[0], b.inputs["Normal"]); o.data.materials.clear(); o.data.materials.append(m)
def afloat(size, res=(1200, 800)):
    """The camera, the sun, the sky, and the sea for a boat that lies in the water. Also the place for the pictures of the hero version (tools/hero/photo.py)."""
    cam = scenery.outdoors(size, res); cam.data.lens = 70; bpy.data.objects["_sun"].rotation_euler = (math.radians(50), 0, math.radians(76)); sea()
    sky = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements; sky[0].color, sky[-1].color = (.66, .79, .90, 1), (.13, .32, .62, 1); return cam
VIEWS, STAGE = ((38, 13, -1.34, -1.88, 6.36, 54.91),), afloat; CLOSE = (150, 24, -1.2, 12.9, 4.1, 9.)
def pictures(folder):
    obs = [o for o in bpy.data.objects if o.type == "MESH"]; q = places(obs); lo, hi = q.min(0), q.max(0); cam = afloat(float(np.linalg.norm(hi - lo)) * .88); wet = q[q[:, 2] > WL]; which = [int(k) for k in os.environ.get("SHOW", "").split(",") if k] or range(1 if FAST else len(SHOTS)); floor = bpy.data.objects["_floor"]
    for i in which if not os.environ.get("LOOK") else ():
        a, e, *more = SHOTS[i]; k = more[0] if more else {}; floor.hide_render = bool(k.get("dry")); bpy.data.objects["_sun"].rotation_euler = (math.radians(108 if k.get("dry") else 50), 0, math.radians(a + 38 if a < 120 else a - 38))
        if "at" in k: s, x, z = k["at"]; look, far = np.array((x, -s, z)), k["far"]
        else: look, far = seen(wet[::7], (a, e), .90, (1200, 800))
        photo(cam, f"{folder}/preview{f'_{i}' if i else ''}.png", (a, e), look, far)
def look_at(folder):
    """LOOK="around,up,s,x,z,distance ..." takes other close pictures instead, for the work on the model."""
    for i, v in enumerate(os.environ.get("LOOK", "").split()): a, e, s, x, z, far = map(float, v.split(",")); bpy.data.objects["_floor"].location.z = -40 if e < 0 else WL; bpy.data.objects["_sun"].rotation_euler = (math.radians(50), 0, math.radians(a + 38)); photo(bpy.data.objects["_kam"], f"{folder}/look_{i}.png", (a, e), np.array((x, -s, z)), far)
if __name__ == "__main__":
    photos = not os.environ.get("NOPHOTO"); os.environ["NOPHOTO"] = "1"; release(NAME, "Motor yacht", "37 m, three decks, teak, invented design and name, water line 2.00 m above the keel", build, SHOTS, teak_materials, category="vehicles")
    if photos: [f(f"{sys.argv[sys.argv.index('--') + 1]}/vehicles/{NAME}") for f in (pictures, look_at)]
