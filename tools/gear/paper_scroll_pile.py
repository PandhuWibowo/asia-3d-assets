"""Seven old scrolls in a pile, each tied with thin twine."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paper import *
#        length, inner radius, gap, turns, tone, knot, bow, where the twine sits, turned by, moved along
LOW = ((300, 9.5, 2.3, 6, "honey", 150, 0, 20, 1.2, 0), (285, 11, 2.1, 6.4, "brown", 90, 0, -24, -1., 6), (305, 8.5, 2.2, 6, "tan", 90, 0, 14, .7, -4), (290, 10, 2.3, 6.2, "brown", 32, 24, 8, -1.4, 5)); TOP = ((275, 10, 2.2, 6, "cream", 84, 27, 26, -1.2, 9), (292, 12, 2.0, 6.6, "tan", 98, 0, -6, .8, -6), (270, 8, 2.4, 6, "pale", 80, 25, 18, 1.8, 12)); R = 1.15
def scroll(k, d):
    """One scroll: its leaf and how it is rolled."""
    wide, r0, gap, turns, tone, *_, x, _, _ = d; r1 = r0 + gap * turns; long = (r1 * r1 - r0 * r0) / (2 * gap) * TAU; l = Leaf(wide, long, seed=41 + k, tear=.85, crumple=(.75, .5, .9, .55, 1.0, .7, 1.1)[k], tone=tone, painted=(long - TAU * r1 - 26, long), bites=6, one=True, stains=.9); return l, Roll(l, r0, gap, flap=30, tied=x, opens=(20, 130), most=.34, tele=(7, -9, 5, 10, -8, 6, 9)[k], seed=50 + k, start=(0, 2.1, -1.2, .9, 2.6, 1.7, -.8)[k], dents=1.25)
ALL = [scroll(k, d) for k, d in enumerate(LOW + TOP)]; BOOK = Album([l for l, _ in ALL])
def spots():
    """The lower ones lie side by side, the upper ones in the valleys between them: (towards the front, up) of every axis."""
    r = [w.outer * 1.03 + .8 for _, w in ALL]; s = [0.]
    for i in range(1, 4): d = r[i - 1] + r[i] + 1.4; s.append(s[-1] - math.sqrt(d * d - (r[i] - r[i - 1]) ** 2))
    at = [(s[i], r[i] + 1.) for i in range(4)]
    for i in range(3): a, b = np.array(at[i]), np.array(at[i + 1]); q, u = r[i] + r[4 + i] + 1.5, r[i + 1] + r[4 + i] + 1.5; d = np.linalg.norm(b - a); e = (b - a) / d; k = (q * q - u * u + d * d) / (2 * d); at.append(tuple(a + e * k + np.array((e[1], -e[0])) * math.sqrt(max(q * q - k * k, 0)) * (1 if -e[0] > 0 else -1)))
    m = np.mean([p[0] for p in at[:4]]); return [(a - m, b) for a, b in at]
def build():
    out = []
    for k, ((l, w), (s, z), d) in enumerate(zip(ALL, spots(), LOW + TOP)):
        knot, bow, x, yaw, move = d[5:]; side = 1 if k % 2 else -1; ends, other = (((4, 6, -2), (10, 15, -9), (12, 26, -17), (9, 36, -22)), ((-4, -7, -2), (-9, -15, -7), (-9, -25, -12))) if bow else (((3, 5, 0), (5, 10, -2), (6, 15, -5)), ((-3, -5, 0), (-5, -10, -2), (-6, -16, -4)))
        if knot == 150: ends, other = ((-4, 6, -3), (-6, 14, -12), (-6, 20, -24)), ((-3, -6, 2), (-7, -12, -2), (-9, -20, -10))
        line = smooth(bound(w, x, R, 2, knot, ends, other, bow, seed=k + 1), .7); p = bag(leaf(l, w, BOOK), cord(line, R, fluff=.55, frayed=(4, 5), seed=k)); p = p.turn(yaw, (0, 0, 1)); out.append(p.move(s * .001, move * .001, z * .001))
    return grounded(bag(*out).turn(90, (0, 0, 1)))
release("paper_scroll_pile", "gear", "Pile of old scrolls", lambda: (BOOK.paint(), jute("jute", "#a97a4c", "#7d5230", "#38210f")), build, ((-24, 34, 0, 0, .045, .62), (24, 18, 0, 0, .05, .58), (-14, 24, 0, -.14, .05, .30), (160, 30, 0, 0, .045, .60)), style="seven scrolls, each tied with twine")
