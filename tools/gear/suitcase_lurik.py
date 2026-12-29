"""Soft suitcase of the invented brand RANTARA: RANTARA Lurik, covered with the striped cloth that is woven around Yogyakarta and Klaten, with leather corners, two pockets, and a name tag.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.21 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_lurik.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME = "suitcase_lurik"; A, C, R, O = ("lurik_cloth_" + k for k in ("indigo", "cream", "rust", "ochre"))
MATERIALS.update({A: ("#1d2a3c", 0, .92, {}), C: ("#d8c9a4", 0, .92, {}), R: ("#7c3322", 0, .92, {}), O: ("#b27c2e", 0, .92, {}), "canvas_cloth": ("#19212c", 0, .90, {}), "lining_cloth": ("#8f8468", 0, .95, {})})
B = Box(406., 556., 252., (34., 50., 50.), seam=62., behind=-16.)
WOVEN = [(A, 22.), (C, 1.8), (A, 3.2), (C, 1.8), (A, 15.), (R, 7.), (A, 2.), (O, 2.4), (A, 2.), (R, 7.), (A, 15.), (C, 1.8), (A, 3.2), (C, 1.8)]
def full(high):
    """The cloth stands out a little in the middle of the large faces, as it does when a case is packed."""
    return lambda c, z, k: high * (1 - (np.asarray(c, float) / (B.a + 12)) ** 2).clip(0) * (1 - (np.asarray(z, float) / (B.h[2] - B.r[2] + 12)) ** 2).clip(0)
def build():
    o, dials, flat = grips(B, B.z + 92, mat="leather_tan"); rows = B.rise(pick(14., 42., 130., 500.), pick(10, 5, 3, 1)); own = B.rise(pick(14., 42., 130., 500.), pick(10, 5, 3, 1)); c, m = stripes(B, 1, WOVEN); d, n = stripes(B, -1, WOVEN); front = shell(B, 1, m, c, 0 * c, rows=rows, relief=full(5.)); back = shell(B, -1, n, d, 0 * d, flat=flat, rows=own, relief=full(3.)); s = B.h[0] + 3.2
    low, high = B.z - 84., B.z + 104.; bags = [on(pocket(306, 236, 24., "canvas_cloth"), FRONT, s, 0, low), on(pocket(306, 116, 17., "canvas_cloth"), FRONT, s, 0, high)]
    if LEVEL[0] < 3: bags += [on(closure(262), FRONT, s + 24.9, 0, low + 82), on(closure(262, -1), FRONT, s + 17.6, 0, high + 27), on(patch(104, 30, "RANTARA"), FRONT, s + 17.4, 0, high - 18)]
    deep = B.h[0] - 26; corners = [guard(B, e, k, 44., "leather_tan", 2.7) for e in (-1, 1) for k in (-1, 1)]; hung = on(tag(), TOP, B.behind, 0, B.lift + B.size[1]) if LEVEL[0] < 3 else ()
    return case(B, [front, piping(B, 1, "leather_tan"), *bags, *corners[1::2], *usual(B, 1, B.h[0] - 3.4, False), *([divider(B)] if LEVEL[0] < 3 else [])], [back, piping(B, -1, "leather_tan"), *o, hung, *corners[::2], *usual(B, -1, deep, False), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials, (22, -48, 170, 12))
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 190)), "pull_grip": (0, (0, 0, 1), (0, 0, 200))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Soft suitcase, striped cloth", "covered with lurik cloth, leather corners, two pockets, and a name tag, invented brand", build, VIEWS_)
