"""White office building of the 1910s on a street corner: rusticated walls, a round corner with tall windows, a drum with an orange dome, and shrubs in the ledges."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from heritage import *
clear_scene()
R, WING, DEEP, BAY = 3.3, 15.2, 9.0, 3.8  # radius of the corner, length and depth of a wing, width of a bay
F1, F2, F3 = 4.9, 4.3, 4.0; TOP = F1 + F2 + F3
def rustic(seed, metres=8):
    """Plaster with deep level joints, like courses of stone."""
    c, h = plaster("#dedcd3", seed, metres, damp=.5, peel=.12, streaks=.62, top=8, second="#c3bfb0", mould="#4a4d47"); z = (np.mgrid[0:PX, 0:PX][0] + .5) / PX * metres; n = round(metres / .42); g = np.abs(z / metres * n % 1 - .5) * 2; k = ramp(g, .86, .97); remark(courses=metres / n); return blend(c, rgb("#6f6f68"), k * .72), h - .02 * k
aged("rustic_wall", 8, .9, lambda: rustic(61)); aged("smooth_white", 8, .9, lambda: plaster("#e2e0d8", 62, damp=.3, peel=.1, streaks=.6, top=8, second="#c6c2b4", mould="#4f524c")); aged("court_wall", 8, .92, lambda: plaster("#cfccc0", 63, damp=.8, peel=.32, streaks=.6, top=8, second="#b1ac9b"))
aged("dome_tiles", 3, .6, lambda: bricks(3, .16, .16, "#c05a2a", "#7a3a20", 64, .012, spread=.28)); aged("roof_felt", 6, .95, lambda: plaster("#77756e", 65, 6, damp=0, peel=0, streaks=.1)); aged("door_wood", 2, .75, lambda: boards("#4d3a2c", "#4a3a2e", 66, 2, .2, .1))
CORNICE = [(0, 0), (.10, .02), (.12, .20), (.28, .30), (.55, .36), (.60, .40), (.60, .56), (.68, .66), (.68, .74), (0, .80)]; STRING = [(0, 0), (.10, .03), (.16, .12), (.16, .24), (0, .30)]
def tall(m, x, z, w, h): sash(m, x - w / 2, z, x + w / 2, z + h, 2, 4, "paint_white_old", "old_glass", .16, .07, .035); m.box("paint_white_old", (x, .13, z + h * .70), (w - .03, .10, .10), 1)
def railing(m, x0, x1, z, bend=None):
    n = round((x1 - x0) / .30); put = lambda x, y, zz: bend.place(x, y, zz) if bend else (x, y, zz); band(m, "smooth_white", x0, x1, [(-.30, z), (.02, z), (.02, z + .16), (-.30, z + .16)], bend, caps=False); band(m, "smooth_white", x0, x1, [(-.32, z + .84), (.05, z + .84), (.05, z + 1.0), (-.32, z + 1.0)], bend, caps=False)
    if m.level: band(m, "smooth_white", x0, x1, [(-.10, z + .16), (-.10, z + .84)], bend, caps=False); return
    for i in range(n): p = put(x0 + (x1 - x0) * (i + .5) / n, .14, z); m.tube("smooth_white", [(p[0], p[1], z + q) for q in (.16, .24, .40, .62, .84)], [.05, .05, .085, .045, .06], 6, 2, caps=False)
def wing(m, side):
    """One wing in its own frame: x runs from left to right, the street is on the -y side. side -1 is the left wing, 1 the right one."""
    c = lambda i: BAY * (i + .5) if side > 0 else WING - BAY * (i + .5); n = 4; order = range(n) if side > 0 else range(n - 1, -1, -1)
    ground = [(c(i) - 1.35, 0, c(i) + 1.35, 2.3, 1.35) if i % 2 else (c(i) - 1.15, 1.5, c(i) + 1.15, 3.4) for i in order]; facade(m, "rustic_wall", WING, F1, ground, .45, 0 if side > 0 else 3)
    for i, h in zip(order, ground):
        x = c(i)
        if i % 2: surround(m, "smooth_white", h, .3, .07); m.box("smooth_white", (x, -.1, 3.75), (.42, .2, .62), 1); fan(m, h[0], h[2], 2.3, 1.35, .3, "iron_black", 8, (.35, .68)); (plank_door(m, h[0], 0, h[2], 2.24, "door_wood", 2, .36) if i == 1 else [m.quad("dark_room", (h[0], .5, 0), (h[2], .5, 0), (h[2], .5, 2.3), (h[0], .5, 2.3))] + [m.tube("iron_black", [(q, .3, 0), (q, .3, 2.3)], .018, 5, 1) for q in np.arange(h[0] + .12, h[2], .17)])
        else: [sash(m, x + s * .6 - .53, 1.5, x + s * .6 + .53, 3.4, 2, 2, "paint_white_old", "old_glass", .16, .07, .035) for s in (-1, 1)]; m.box("rustic_wall", (x, .06, 2.45), (.16, .2, 1.9)); m.box("smooth_white", (x, -.05, 1.443), (2.6, .2, .12), 1)
    band(m, "smooth_white", -.1 if side < 0 else 0, WING + (.1 if side > 0 else 0), [(o, z + F1 - .15) for o, z in STRING])
    for z, h, t in ((F1, F2, 2.75), (F1 + F2, F3, 2.55)):
        holes = [(c(i) + s * .62 - .52, .85, c(i) + s * .62 + .52, .85 + t) for i in order for s in (-1, 1)]
        with m.at(0, 0, z):
            facade(m, "rustic_wall", WING, h, holes, .4, 1.1, floor=3.4 if z < F1 + 1 else .2 + 3.6)
            for q in holes: tall(m, (q[0] + q[2]) / 2, q[1], q[2] - q[0], q[3] - q[1])
            for i in order: m.box("smooth_white", (c(i), -.06, .803), (2.6, .22, .12), 1); m.box("smooth_white", (c(i), -.04, .85 + t + .1), (2.5, .1, .2), 1)
    band(m, "smooth_white", 0 if side > 0 else -.68, WING + (.68 if side > 0 else 0), [(o, z + TOP) for o, z in CORNICE])
    if m.level < 2: [m.box("smooth_white", (x, -.36, TOP + .3), (.14, .3, .14), 2) for x in np.arange(.2, WING, .42)]
    railing(m, 0, WING, TOP + .8)
    for x in ([WING - .3] if side > 0 else [.3]) + [WING / 2]: m.box("smooth_white", (x, .14, TOP + 1.32), (.5, .42, 1.05), 0)
    m.tube("iron_rust", [(c(1.5) + .02, -.08, .2), (c(1.5) + .02, -.08, TOP)], .06, 8, 1)
def make(m):
    s = math.sin(math.pi / 4); court = DEEP - R; H = TOP + .8
    for side in (-1, 1):
        x, y = (R * s, -R * s) if side > 0 else (-R * s - WING * s, -R * s + WING * s)
        with m.at(x, y, 0, turn=45 * side): wing(m, side)
        ex, ey = side * (R + WING) * s, -R * s + WING * s  # the far end of the wing
        with m.at(*((ex, ey) if side > 0 else (ex + DEEP * s, ey + DEEP * s)), 0, turn=135 * side):
            for z, h in ((0, F1), (F1, F2), (F1 + F2, F3 + .8)):
                with m.at(0, 0, z): q = [(3.8, 1.1, 5.2, 3.0)]; facade(m, "court_wall", DEEP, h, q, .35, floor=min(z, 3.5)); sash(m, *q[0], 3, 3, y=.14)
            band(m, "smooth_white", -.6, DEEP + .02, [(o * .9, z + TOP) for o, z in CORNICE])
        # walls around the courtyard
        ln = WING - court; q = [(1.2, 1.0, 2.6, 3.0), (5.2, 1.0, 6.6, 3.0)]; ix, iy = ex - side * DEEP * s, ey + DEEP * s
        with m.at(*((ix, iy) if side > 0 else (0, (DEEP + court - R) * s)), 0, turn=225 if side > 0 else 135):
            for z in (0, F1, F1 + F2): e = m.at(0, 0, z); e.__enter__(); facade(m, "court_wall", ln, F1 if z == 0 else F2 if z == F1 else F3 + .8, q, .35, z, floor=min(z, 3.5)); [sash(m, *h, 3, 3, y=.14) for h in q]; e.__exit__(None, None, None)
    # the round corner
    bend = Round(R); arc = R * math.pi / 4; deg = lambda x: math.degrees(x / R)
    def turned(x, z): return m.at(0, 0, z, turn=deg(x))
    low = [(-1.55, 1.5, -.45, 3.3), (.45, 1.5, 1.55, 3.3)]; X = (-1.42, 0, 1.42)
    e = m.at(0, 0, 0); e.__enter__()
    def shifted(z, h, holes, fl):  # facade() runs from 0, so the bend is turned back by half the arc
        class Half(Round):
            place = lambda self, x, y, zz: Round.place(self, x - arc, y, zz); out = lambda self, x: Round.out(self, x - arc)
        with m.at(0, 0, z): facade(m, "rustic_wall", 2 * arc, h, [(a + arc, b, c + arc, d) for a, b, c, d in holes], .4, .6, Half(R), floor=fl)
    shifted(0, F1, low, 0); shifted(F1, F2, [(x - .42, .5, x + .42, 3.75) for x in X], 3.4); shifted(F1 + F2, F3, [(x - .42, .45, x + .42, 3.45) for x in X], 3.8)
    for a, b, c, d in low:
        with turned((a + c) / 2, 0), m.at(0, -R + .02, 0): sash(m, -.55, b, .55, d, 2, 2, "paint_white_old", "old_glass", .16, .07, .035); m.box("smooth_white", (0, -.05, b - .057), (1.3, .2, .12), 1)
    for x in X:
        with turned(x, 0), m.at(0, -R + .02, 0): tall(m, 0, F1 + .5, .84, 3.25); tall(m, 0, F1 + F2 + .45, .84, 3.0); m.box("smooth_white", (0, -.03, F1 + F2 + .16), (.9, .1, .5), 1)
    for x in (-2.13, -.71, .71, 2.13):
        with turned(x, 0), m.at(0, -R + .02, 0): m.tube("smooth_white", [(0, 0, F1 + .45), (0, 0, TOP - .35)], [.2, .17], 14); m.box("smooth_white", (0, -.02, F1 + .3), (.5, .44, .34)); m.box("smooth_white", (0, -.02, TOP - .22), (.48, .44, .28))
    band(m, "smooth_white", -arc, arc, [(o, z + F1 - .15) for o, z in STRING], bend); band(m, "smooth_white", -arc, arc, [(o, z + TOP) for o, z in CORNICE], bend); e.__exit__(None, None, None)
    # roof, drum, and dome
    P_ = [(R * math.sin(a), -R * math.cos(a)) for a in np.linspace(-math.pi / 4, math.pi / 4, 9)] + [((R + WING) * s, -R * s + WING * s), ((R + WING - DEEP) * s, -R * s + (WING + DEEP) * s), (0, (DEEP + court - R) * s), (-(R + WING - DEEP) * s, -R * s + (WING + DEEP) * s), (-(R + WING) * s, -R * s + WING * s)]; m.mesh("roof_felt", [(*p, H - .02) for p in P_], [range(len(P_))], P_)
    r = R - .35
    with m.at(0, 0, H - .02):
        m.lathe("smooth_white", [(r + .22, 0), (r + .22, .5), (r + .05, .56), (r, .6), (r, 3.0), (r + .1, 3.05), (r + .16, 3.2), (r + .5, 3.32), (r + .5, 3.48), (r + .1, 3.6)], 40)
        for k in range(12):
            with m.at(turn=30 * k), m.at(0, -r + .01, 0): m.tube("smooth_white", [(0, -.06, .6), (0, -.06, 3.0)], .13, 10)
            with m.at(turn=30 * k + 15), m.at(0, -r * .985, 0): m.box("old_glass", (0, -.03, 1.85), (.62, .06, 1.5)); [m.box("paint_white_old", p, q, 1) for p, q in (((0, -.07, 1.85), (.05, .05, 1.506)), ((0, -.07, 2.15), (.6, .045, .05)), ((-.31, -.06, 1.85), (.07, .09, 1.6)), ((.31, -.06, 1.85), (.07, .09, 1.6)), ((0, -.07, 1.08), (.76, .14, .08)))]
        q = r + .02; dome = [(q * math.cos(a), 3.6 + 2.35 * math.sin(a)) for a in np.linspace(0, 1.36, 12)]; m.lathe("dome_tiles", dome, 40)
        for k in range(8): m.tube("dome_tiles", [(x * math.cos(math.pi / 4 * k + .39), x * math.sin(math.pi / 4 * k + .39), z + .02) for x, z in dome], .06, 6, 1)
        m.lathe("lead", [(.62, 5.86), (.66, 5.95), (.5, 6.0), (.46, 6.6), (.6, 6.66), (.62, 6.74), (.42, 6.95), (.16, 7.25), (.09, 7.4), (.14, 7.52), (.02, 7.7)], 16)
    # shrubs that nobody pulled out
    def on(side, x, z, size, hang=0, seed=0):
        o = (R * s, -R * s) if side > 0 else (-(R + WING) * s, -R * s + WING * s)
        with m.at(*o, 0, turn=45 * side): clump(m, (x, -.35, z), size, 34, "leaf_round" if seed % 2 else "leaf_fine", .34, hang, seed)
    for side, x, z, size, hang, seed in ((1, .4, TOP + .75, .5, .5, 1), (1, 4.4, TOP + .7, .45, .9, 2), (1, 9.6, TOP + .75, .55, .4, 3), (-1, WING - .6, TOP + .75, .55, .4, 4), (-1, 5.2, TOP - .2, .3, .5, 5), (-1, WING - 2.2, F1 + F2 + .8, .38, .9, 6), (1, 1.9, F1 + F2 + .7, .32, .8, 7), (-1, WING - 5.6, F1 + F2 + .9, .3, .5, 8), (1, 6.1, F1 + .25, .28, .3, 9), (-1, 7.7, F1 + .3, .3, .4, 10)): on(side, x, z, size, hang, seed)
    for a, z, size, hang, seed in ((-33, F1 + F2 + .2, .42, 1.3, 11), (24, F1 + F2 + .2, .5, 1.5, 12), (38, F1 + F2 - .6, .35, 1.0, 13), (-12, F1 + .3, .25, .5, 14)):
        with m.at(turn=a): clump(m, (0, -R - .12, z), size, 36, "leaf_round", .32, hang, seed)
export_scenery("colonial_corner_building", make, dict(category="buildings", title="White corner building with a dome", style="Jakarta, 1910s office building"), views=((0, 2), (180, 24), (34, 6), (-20, 26)), zoom=1.15)
