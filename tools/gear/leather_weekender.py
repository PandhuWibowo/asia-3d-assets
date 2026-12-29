"""Leather travel bag of the invented brand RANTARA: RANTARA Pengembara, a soft bag for a few days with two rolled handles, a shoulder strap, and a pocket whose flap has the shape of a gunungan, the mountain of the shadow play.
Nodes: body > handle_front and handle_rear, which fall to the sides (X axis), about 70 degrees; > flap, which opens upwards (X axis), 0 to -120 degrees; > wrap, the piece of leather that holds the handles together; > shoulder_strap.
    blender -b -P tools/gear/leather_weekender.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SKIN, BELT = "leather_weekender", "leather_brown", "leather_dark"
MATERIALS.update({SKIN: ("#6f3c1d", 0, .52, {}), BELT: ("#3f2212", 0, .58, {})})
LONG, SIDE = 232., 96.                                   # half the length between the end panels, and where the straps lie
RIGHT_ = [(0, 0), (62, 0), (100, 9), (120, 40), (129, 92), (124, 146), (104, 200), (72, 243), (38, 266), (16, 273), (0, 274)]
def outline():
    """The cross-section, once around from the middle of the bottom over the front and back again: places (s, z), the way outwards, and the distance along it, in steps of one millimetre."""
    p = np.array(RIGHT_ + [(-s, z) for s, z in RIGHT_[-2:0:-1]], float); q = curve_part(p, True, 24); q = np.vstack([q, q[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(d[-1]) + 1); q = np.stack([np.interp(u, d, q[:, i]) for i in (0, 1)], 1); t = unit(np.roll(q[:-1], -1, 0) - np.roll(q[:-1], 1, 0)); t = np.vstack([t, t[:1]]); return q, np.c_[t[:, 1], -t[:, 0]], u
Q, OUT, AT = outline(); ROUND_ = AT[-1]; UP = lambda z: float(np.interp(z, Q[:len(Q) // 2, 1], AT[:len(Q) // 2]))  # the distance along the front at which a height is reached
def soft(x, a):
    """How far the leather stands out: it bulges between the ends, hangs a little where the straps pull, and has folds."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); z = np.interp(a % ROUND_, AT, Q[:, 1]); up, k = (z / 274).clip(0, 1), (1 - (x / LONG) ** 2).clip(0, 1); side = np.sin(np.pi * up.clip(.02, .98)); near = np.exp(-((np.abs(x) - SIDE) / 34) ** 2)
    fold = np.sin(x / 13.1 + 2.2 * np.sin(z / 47. + x / 90.) + a / 210.) * np.exp(-((z - 236) / 30) ** 2) * 2.1 + np.sin(z / 11.3 + 1.7 * np.sin(x / 41.) + x / 60.) * np.exp(-((np.abs(x) - LONG + 20) / 20) ** 2) * side * 2. + np.sin(x / 57. + z / 31. + .8) * side * 1.6
    return side * (6.5 * k ** .7 - 3. * near) + fold * side ** .6 * (1 - .75 * near)
def lay(x, a, off=0.):
    """A place on the bag, in millimetres: x from its middle, a = the distance along the cross-section, off = how far above the leather."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); k = a % ROUND_; o = np.asarray(off) + soft(x, a); s, z = (np.interp(k, AT, Q[:, i]) for i in (0, 1)); ns, nz = (np.interp(k, AT, OUT[:, i]) for i in (0, 1)); return np.stack([s + ns * o, x, np.maximum(z + nz * o, .4 - 9 * (z < 8) * 0)], -1)
def way(x, a): k = np.asarray(a, float) % ROUND_; return np.stack(np.broadcast_arrays(np.interp(k, AT, OUT[:, 0]), 0. * np.asarray(x, float), np.interp(k, AT, OUT[:, 1])), -1)
def skin():
    """The leather between the ends, and the two end panels with the cord in their seams."""
    m, n = pick(int(ROUND_ / 5), 74, 26, 12), pick(98, 34, 9, 4); a = np.linspace(0, ROUND_, m + 1); x = np.linspace(-LONG, LONG, n + 1); mid = (0, 0, 130.); out = [faces(lay(x[:, None], a[None]) * .001, SKIN, mid, 70)]
    for e in (-1, 1):
        k = np.array(pick((1, .985, .95, .88, .76, .6, .4, .2, .0015), (1, .97, .88, .7, .4, .0015), (1, .8, .0015), (1, .0015))); g = lay(e * LONG, a); c = np.array((0, e * LONG, 122.)); G = c + (g[None] - c) * k[:, None, None]; r = 1 - k[:, None]; G[..., 1] += e * (15 * np.sin(np.pi / 2 * r) ** .8 + 2.2 * np.sin(a[None] / 31. + 2 * r) * np.sin(np.pi * r) * (1 - r) ** 2); out.append(faces(G * .001, SKIN, mid, 70))
        c = lay(e * LONG, a[::pick(2, 2, 1, 1)], .9); out.append(hose(np.vstack([c, c[:1]])[: len(c)] * .001, .0024, BELT, n=pick(12, 7, 4, 3), exact=True, ends=False, smooth=60))
    return bag(*out)
def belts():
    """Two straps around the bag that carry it, from ring to ring underneath, with their seams and rivets."""
    top = UP(206); a = np.linspace(-top, top, pick(90, 44, 16, 8)); out = []
    for x in (-SIDE, SIDE):
        out.append(band(lay(x, a, 2.1), (0, 1, 0), 34, 3.4, BELT, 1))
        if LEVEL[0] > 1: continue
        for d in (-13.6, 13.6): out.append(stitched(lay(x + d, a[abs(a) > 90], 3.9) * .001, way(x, a[abs(a) > 90]), "thread_cream", 4.4, 3.2, .42))
        for f in (-1, 1): b = f * (top - 26); w = way(x, b); up = np.cross(w, (0, 1, 0)) * f; out.append(stud(5.5).to(lay(x, b, 3.6) * .001, tuple(np.cross(up, w)), tuple(w), tuple(up)))
    return bag(*out)
def loop_(f):
    """What a handle hangs in: a ring in a folded tab at the end of every belt. f = 1 in front, -1 behind."""
    a = f * UP(214); out = []
    for x in (-SIDE, SIDE): w = way(x, a); up = np.cross(w, (0, 1, 0)) * f; out.append(ring(41, 21, 2.3).to((lay(x, a, 5.)) * .001, (0, 1, 0), tuple(w), tuple(up))); q = np.array([lay(x, a - f * 34, 5.2), lay(x, a - f * 16, 5.8), lay(x, a - f * 7, 8.2), lay(x, a + f * .5, 5.4), lay(x, a - f * 5, 1.6), lay(x, a - f * 16, 2.)]); out.append(band(q, (0, 1, 0), 30, 2.6, BELT, 6))
    return bag(*out)
def handle_(f):
    """A rolled handle with flat ends that go through the rings, and the seam along it."""
    p = lay(SIDE, f * UP(214), 5.); s, z = abs(p[0]), p[2] + 9; q = np.array([(s, -SIDE, z), (s + 3, -SIDE + 1, z + 20), (s - 4, -SIDE + 7, z + 60), (s - 34, -SIDE + 28, z + 112), (40, -44, 377), (13, -17, 393), (10, 0, 395)], float); q = np.vstack([q, q[-2::-1] * (1, -1, 1)]) * (f, 1, 1); r = np.array([4.2, 5.4, 6.6, 6.8, 6.8, 6.8, 6.8]); r = np.r_[r, r[-2::-1]]
    out = [hose(q * .001, r * .001, BELT, n=pick(22, 14, 6, 4), steps=16, smooth=70)]
    for e in (-1, 1): x = e * SIDE; out.append(band([(f * (s + 4.4), x, z + 30), (f * (s + 4.6), x, z + 12), (f * (s + 3), x, z - 6), (f * s, x, z - 11.5), (f * (s - 3.6), x, z - 6), (f * (s - 3.), x, z + 12), (f * (s - 1.2), x, z + 28)], (0, 1, 0), 25, 2.4, BELT, 5)); out += [stud(4.2, 2.2).to(mm(f * (s + 5.8), x, z + 16), (0, f, 0), (f, 0, 0), (0, 0, 1))] if LEVEL[0] < 2 else []
    return bag(*out), (f * s, 0, z - 9)
def wrap():
    """The leather that is closed around both handles, with its button."""
    G = rect(35, 24, 10); p = loft(G, [(0, -36), (0, 38), (1, 40)], BELT, smooth=60).to(mm(0, 0, 395), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = loft(G, [(0, 0), (0, 1), (1, 3)], BELT).to(mm(0, -36, 395), (-1, 0, 0), (0, -1, 0), (0, 0, 1)); return bag(p, q, *([stud(5.).to(mm(17.4, 0, 395), (0, 1, 0), (1, 0, 0), (0, 0, 1))] if LEVEL[0] < 2 else []))
PW, PH, PD = 142., 118., 20.                             # the pocket: width, height, depth
def pocket_():
    """The pocket in front: a cushion of leather that follows the bag, drawn in rings from its rim to its middle, so that its corners are round."""
    G = rect(PW, PH, 22., n=pick(18, 14, 10, 4)); G = divided(G if area(G) > 0 else G[::-1], pick(.004, .011, .04, .2)); a = UP(100); g = []
    for d in pick((0, .12, .5, 1.2, 2.2, 3.6, 5.4, 7.8, 11, 15, 20, 27, 35, 43, 51, 58.8), (0, .5, 2.2, 5.4, 11, 20, 35, 58.8), (0, 2.2, 11, 58.8), (0, 11, 58.8)): q = smaller(G, d * .001) * 1000; q = np.vstack([q, q[:1]]); k = min(d / 20, 1); g.append(lay(q[:, 0], a + q[:, 1], PD * math.sqrt(1 - (1 - k) ** 2) - 2.5 * (d == 0) + .8 * np.sin(q[:, 0] / 17. + q[:, 1] / 29.) * k))
    return faces(np.array(g) * .001, SKIN, (60, 0, 100), 65)
def gunungan():
    """Outline of the flap: a gunungan that stands on its head, with its waist and its tip."""
    h = [(0, -61), (3.5, -52), (13, -41), (32, -28), (49, -12), (56, 4), (52, 15), (41, 20.5), (42, 28), (52, 33), (55, 40)]; q = curve_part(np.array(h + [(-x, z) for x, z in h[:0:-1]], float), False, pick(8, 5, 3, 1)); return simpler(q * .001, solid.LOOSE[LEVEL[0]])
def flap():
    """The flap with the pressed sign, its seam, and the lock, under which the seam starts and ends. Zero = its fold."""
    G = gunungan(); up = [plate(G, 0, .0034, BELT, .0009)]
    if LEVEL[0] < 2:
        line = shrink(G if area(G) > 0 else G[::-1], .0042); line = np.roll(line, -line[:, 1].argmin(), 0); line = line[line[:, 1] > -.045]; up += [stitched(np.insert(line, 1, .0034, axis=1), np.tile((0., 1., 0.), (len(line), 1)), "thread_cream", 4.4, 3.2, .42), on_flat(mark(34., "gold_foil", .25), 0, 3.35, 4), on_flat(loft(rect(17, 21, 4), [(0, -1), (0, 2.4), (.6, 3.4), (2, 4)], "brass_bright"), 0, 2.4, -39), on_flat(stud(4., 3.4), 0, 6.2, -39)]
    return bag(*up).move(*mm(0, 0, -40))
def build():
    zip_ = [on(closure(372), TOP, 0, 0, 275.2)] + ([band([(0, -LONG + e, 276.5), (0, -LONG + e + 34, 277)], (1, 0, 0), 25, 2.4, BELT, 1) for e in (6, 2 * LONG - 40)] if LEVEL[0] < 3 else []); ends = []
    for e, F in ((-1, LEFT), (1, RIGHT)): x = e * (LONG + 15.5); ends += [on(bag(loft(rect(31, 62, 7), [(0, -3), (0, 1.8), (.4, 2.6)], BELT), *([on_flat(stud(4.6), 0, 2.4, -20)] if LEVEL[0] < 2 else [])), F, 0, x - e * 1.2, 180), ring(36, 25, 2.3).to(mm(0, x + e * 5, 216), (1, 0, 0), (0, e, 0), (0, 0, 1)), band([(0, x + e * 2.6, 186), (0, x + e * 5.4, 201), (0, x + e * 8.2, 205.5), (0, x + e * 5.4, 209), (0, x + e * 1.6, 203), (0, x + e * .8, 188)], (1, 0, 0), 27, 2.4, BELT, 5)]
    feet = [on(stud(8., 5.), BOTTOM, s, x, 3.6) for s in (-58, 58) for x in (-168, 168)] if LEVEL[0] < 3 else []; a = UP(100) + PH / 2 - 17; at = lay(0, a, PD + 1.4); w = way(0, a); up = np.cross(w, (0, 1, 0)); half = LONG + 21.
    q = [(0, half, 211), (7, half + 14, 176), (30, half + 32, 118), (82, half + 38, 52), (150, half + 4, 8), (206, 170, 3.2), (226, 60, 2.6), (228, -60, 2.6), (208, -170, 3.2), (150, -half - 4, 8), (82, -half - 38, 52), (30, -half - 32, 118), (7, -half - 14, 176), (0, -half, 211)]; o = [(1, 0, 0), (1, 0, 0), (1, .25, .1), (.9, .55, .2), (.75, .8, 0), (1, .35, 0), (1, .1, 0), (1, -.1, 0), (1, -.35, 0), (.75, -.8, 0), (.9, -.55, .2), (1, -.25, .1), (1, 0, 0), (1, 0, 0)]
    pad = [(214, 128, 6.2), (227, 60, 6.0), (229, 0, 6.0), (228, -60, 6.0), (215, -128, 6.2)]; strap = [band(q, o, 34, 2.8, BELT, 9), band(pad, [(1, .25, 0), (1, .1, 0), (1, 0, 0), (1, -.1, 0), (1, -.25, 0)], 58, 4.6, SKIN, 8, taper=(.62, .9, 1, 1, 1, .9, .62))]; (hf, pf), (hr, pr) = handle_(1), handle_(-1); f = flap().to(at * .001, (0, 1, 0), tuple(w), tuple(up))
    body = bag(skin(), belts(), loop_(1), loop_(-1), pocket_(), *zip_, *ends, *feet); lift = 3.2; rows = [("body", None, body, (0, 0, 0)), ("handle_front", "body", hf, pf), ("handle_rear", "body", hr, pr), ("wrap", "handle_front", wrap(), (0, 0, 395)), ("flap", "body", f, tuple(at)), ("shoulder_strap", "body", bag(*strap), (0, 0, 0))]; return [(n, p, piece.move(0, 0, lift * .001 if n != "shoulder_strap" else 0), tuple(np.asarray(o_, float) + (0, 0, lift if n not in ("body", "shoulder_strap") else 0))) for n, p, piece, o_ in rows]
VIEWS_ = ((-28, 14), (150, 16), (4, 9), (62, 24))
if __name__ == "__main__": release(NAME, "Leather travel bag", "two rolled handles, shoulder strap, and a flap shaped like a gunungan, invented brand", build, VIEWS_)
