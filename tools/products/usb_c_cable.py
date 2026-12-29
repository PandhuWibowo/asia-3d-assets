"""USB-C cable of the invented brand REKALA, coiled and held together by a woven tie. The inner end lies inside the coil, the outer one beside it, so no two turns touch.
One part, one mesh.
    blender -b -P tools/products/usb_c_cable.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "usb_c_cable"
MATERIALS.update(tie_teal=("#0f8f84", 0, .86, {}))
CORD, LONG_, BROAD, GAP = 1.75, 43., 25., 3.95           # radius of the cable, half axes of the coil, and the distance from turn to turn at the tie
FIRST, LAST = 35, 1004                                   # degrees at which the coil begins and ends; the tie sits at 270
def turn_(d):
    """A point of the coil (s, x) in millimetres. The turns lie close together at the tie and spread on the other side."""
    k = (d - 270) / 360; t = math.radians(d); o = k * GAP * (1 + .42 * (1 - math.cos(t - 1.5 * math.pi)) / 2) + .5 * math.sin(2.3 * t + .7) * (1 - math.cos(t - 1.5 * math.pi)) / 2; return -(BROAD + o) * math.sin(t), (LONG_ + o) * math.cos(t)
ENDS = ((8.0, -23.5), (.06, -1.)), ((40.5, 60.), (.16, 1.))    # where the grips of the two plugs begin (s, x), and the way they look
def plug(place, way):
    """A plug: a grip with eight sides, a ribbed sleeve behind it, and the steel mouth with its contacts. Drawn along x."""
    fine = LEVEL[0] < 2; w, h, c = 5.9, 3.15, 1.7; G = rounded2(mm([(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]), .0006, 5); out = [loft(G, [(1.5, 0), (.4, .9), (0, 2.2), (0, 18.6), (.35, 19.4), (1.1, 19.8)], "anodized_graphite", low=True)]
    out += [plate([pill(8.3, 2.5), pill(7.6, 1.85)], .0197, .0266, "steel_bright", .00018), plate(pill(8.0, 2.2), .0197, .0200, "plastic_black", 0)]
    if fine: out += [plate(rect(6.6, .72, .16), .0199, .0259, "plastic_black", .0001), *(plate(rect(.26, .80, .02, (x, 0)), .0215, .0254, "gold_contact", 0) for x in np.arange(-5, 6) * .52), on(bag(mark(3.5)), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0).move(0, .0112, .00001 + h * .001)]
    ribs = [(1.9, -9.6)] + ([q for i in range(5) for q in ((2.15 + i * .13, -9.4 + i * 1.75), (2.35 + i * .13, -9.0 + i * 1.75), (2.35 + i * .13, -8.2 + i * 1.75), (1.95 + i * .13, -7.95 + i * 1.75))] if fine else [(2.2, -9.4), (2.9, -.5)]) + [(2.9, .3)]; out.append(turned(mm(ribs), "grip_rubber", pick(60, 28), .00012))
    d = unit(np.array(way, float)); return bag(*out).to(mm(*place, h + .04), (-d[1], d[0], 0), (d[0], d[1], 0), (0, 0, 1))
def way():
    """The cable from sleeve to sleeve."""
    (a, da), (b, db) = ENDS; da, db = unit(np.array(da, float)), unit(np.array(db, float)); up = lambda p, z: (*p, z); low = CORD + .18; coil_ = [up(turn_(d), low + .10 * math.sin(d * .031)) for d in np.arange(FIRST, LAST + 1, 9)]; back = lambda p, d, k: np.array(p) - d * k
    Q = [up(back(a, da, 9), 3.15), up(back(a, da, 14), 2.75), (7.6, 13.5, low), (2.5, 27., low), (-6.5, 33.8, low)] + coil_ + [(35.6, 27, low), (38.0, 40, low), up(back(b, db, 14), 2.75), up(back(b, db, 9), 3.15)]; q = curve_part(np.array(Q, float), False, 10); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, at[-1], int(at[-1] / .35)); return np.stack([np.interp(t, at, q[:, i]) for i in range(3)], 1) * .001
def tie():
    """A woven strap once around the three turns, with its tail on the ground. The strap of the hero has the threads of a real one, 26 side by side, and they go around its rims."""
    s0, s1 = turn_(270)[0] - CORD - .75, turn_(990)[0] + CORD + .75; top, low = 2 * CORD + 1.15, .55; e = 1.7; Q = [(s1 - 3.5, low + .95), (s0 + e, low + .95), (s0 - .1, low + .95 + e * .7), (s0 - .1, top - e), (s0 + e, top + .1), (s1 - e, top + .1), (s1 + .3, top - e * .8), (s1 + .9, low + 1.2), (s1 + 3.4, low + .1), (s1 + 9, low), (s1 + 17, low)]
    q = curve_part(np.array(Q, float), False, 6); section = [(-.42, -5.2), (.42, -5.2), (.42, 5.2), (-.42, 5.2)]; body = hose([mm(s, 0, z) for s, z in q], .001, "tie_teal", section=rounded2(np.array(section), .3, 2), up=(0, 1, 0), exact=True, smooth=40, threads=pick(51, 0))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; T = unit(np.gradient(q, axis=0)); n = np.c_[-T[:, 1], T[:, 0]]; a = d[np.argmin(np.abs(q[:, 0] - (s0 + 1.2)) + 9 * (q[:, 1] < top - .4))]; N = pick(26, 7); R = int((d[-1] - .8 - a) / pick(.44, 1.42))
    if LEVEL[0] > 1: return [body]
    def around(u, h):
        """The place across the strap and above its middle: flat on top, around the rim, and down its side."""
        c = (u / N - .5) * 11.44; w = np.abs(c) - 4.9; f = np.clip(w / .3, 0, np.pi / 2); side = np.maximum(w - .3 * np.pi / 2, 0); return np.sign(c) * (np.minimum(np.abs(c), 4.9) + (.3 + h) * np.sin(f)), .10 + (.3 + h) * np.cos(f) - side
    def put(u, v, h): t = a + v / R * (d[-1] - .8 - a); g = [np.interp(t, d, x) for x in (*q.T, *n.T)]; y, k = around(u, h * .13) if LEVEL[0] == 0 else ((u / N - .5) * 9.6, .40 + h * .30); k = np.where(g[3] < 0, -k, k); return np.stack([g[0] + g[2] * k, y, g[1] + g[3] * k], -1) * .001
    P, U = bamboo(N, R, put, cell=(pick(.01144, .0096) / N, (d[-1] - .8 - a) * .001 / R), lean=True); U = U if LEVEL[0] == 0 else None; up = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2].sum() > 0; return [body, Piece(P if up else P[:, ::-1], "tie_teal", None, U if up or U is None else U[:, ::-1], smooth=70)]
def cable(): return bag(braid(way(), CORD, "cord_black", 6, .95, .22), *strays(way(), CORD + .12, "cord_black", 70), *(plug(*e) for e in ENDS), *tie())
def build(): return [("cable", None, cable(), (0, 0, 0))]
VIEWS_ = ((-26, 34), (34, 26), (160, 34), (0, 74))
if __name__ == "__main__": release(NAME, "USB-C cable", "braided cable in a coil, woven tie, plugs with eight sides", build, VIEWS_)
