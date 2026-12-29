"""Large suitcase of the invented brand RANTARA: RANTARA Anyam. Its shell is pressed in the pattern of a woven bamboo mat: strips that go over two and under two.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.23 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_anyaman.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SHELL = "suitcase_anyaman", "shell_graphite"
MATERIALS.update({SHELL: ("#4a4541", 0, .50, {}), "lining_cloth": ("#8a6a3c", 0, .95, {})})
B = Box(436., 606., 268., (36., 58., 58.)); STRIP, HIGH = 26., 3.2  # the width of a strip, and how far it stands out
FIELD = 6.5 * STRIP, 9.5 * STRIP                         # half of the mat
def woven(c, z, k):
    """Height of the mat on the two large faces: every strip runs over two others and under the next two, one step further in every row. A groove goes around it."""
    c, z = np.broadcast_arrays(np.asarray(c, float), np.asarray(z, float)); u, v = c / STRIP + .5, z / STRIP + .5; i, j = np.floor(u), np.floor(v); fu, fv = u - i, v - j; m = (i + j) % 4; over = m < 2; dome = lambda q: 1 - (np.abs(q - .5) / .47).clip(0, 1) ** 5
    up, on_ = np.where(over, dome(fu), dome(fv)), np.where(over, m + fv, m - 2 + fu) / 2; far = np.maximum(np.abs(c) - FIELD[0], np.abs(z) - FIELD[1]); return HIGH * up * (.4 + .6 * np.sin(np.pi * on_.clip(0, 1)).clip(0, 1) ** .6) * (far < 0) - 1.5 * (ease((far + .1) / 2.6) - ease((far - 7) / 2.6))
def lines(half):
    """Places of the rows or columns: a few on every strip, close together at its edges, and the groove around the mat."""
    f = np.array(pick((-.5, -.47, -.42, -.33, -.2, 0, .2, .33, .42, .47), (-.5, -.46, -.36, 0, .36, .46), (-.5, 0), (0,))); n = int(half / STRIP); q = (np.arange(-n, n + 1)[:, None] + f[None]).ravel() * STRIP; g = half + np.array(pick((0, 1.3, 2.6, 7, 8.3, 9.6), (0, 2.6, 7, 9.6), (0,), ())); return np.unique(np.round(np.r_[q, g, -g], 3))
def build():
    o, dials, flat = grips(B, B.z + 112); deep = B.h[0] - 26; mat = lines(FIELD[0]), lines(FIELD[1]); c = plain(B, pick(14., 60., 120., 400.), mat[0] if LEVEL[0] < 3 else ()); d = plain(B, pick(14., 60., 120., 400.), [*(mat[0] if LEVEL[0] < 3 else ()), *borders(B, flat)]); z = B.rise(pick(14., 60., 120., 500.), pick(10, 6, 3, 1), mat[1] if LEVEL[0] < 3 else ())
    front, back = shell(B, 1, SHELL, c, 0 * c, rows=z, relief=woven), shell(B, -1, SHELL, d, 0 * d, flat=flat, rows=z, relief=woven)
    plate_ = on(bag(loft(rect(88, 30, 6), [(0, -2), (0, 2.6), (.5, 3.8), (1.6, 4.4)], "trim_dark"), *([on_flat(bag(mark(17.).move(*mm(-29, 0, 0)), letters("RANTARA", 7.2, "aluminium_tube", track=1.2, thick=.5).move(*mm(10, 0, 0))), 0, 4.3, 0)] if LEVEL[0] < 3 else [])), FRONT, B.h[0], 0, B.z + 5 * STRIP)
    return case(B, [front, plate_, *usual(B, 1, B.h[0] - 3.4), *([divider(B)] if LEVEL[0] < 3 else [])], [back, *o, *usual(B, -1, deep), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials, (35, 150, -20, 84))
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 210)), "pull_grip": (0, (0, 0, 1), (0, 0, 220))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Large suitcase, woven relief", "hard shell pressed like a woven bamboo mat, invented brand", build, VIEWS_)
