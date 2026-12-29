"""Large suitcase of the invented brand RANTARA: RANTARA Kali. The ribs of its front are a river that parts around a stone, and the stone carries the sign of the brand.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.26 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_river.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SHELL = "suitcase_river", "shell_grey"
MATERIALS.update({SHELL: ("#868b8f", 0, .42, {})})
B = Box(476., 680., 288.); PITCH, HIGH = 21.5, 3.3       # the size of the shells, and the distance and height of the ribs
STONE, REACH = (3 * PITCH, -128.), 37.                   # where the stone lies, from the middle of the front, and how far it pushes the water aside
def river(c, z):
    """How far a rib strays to the side: the lines of a current that flows around a round stone."""
    u, w = np.broadcast_arrays(c - STONE[0], z - STONE[1]); a = np.abs(u); lo, hi = np.maximum(a, np.sqrt(np.maximum(REACH ** 2 - w * w, 0))), a + REACH
    for _ in range(40): m = (lo + hi) / 2; small = m * (1 - REACH ** 2 / np.maximum(m * m + w * w, 1e-9)) < a; lo, hi = np.where(small, m, lo), np.where(small, hi, m)
    return np.sign(u) * (hi - a) * (a > .3)
def stone():
    """A flat pebble from the river bed with the sign on it."""
    t = np.linspace(0, 2 * np.pi, seg(96, 12), endpoint=False); r = 27.5 * (1 + .035 * np.cos(2 * t + .5) + .02 * np.cos(3 * t + 1.2)); G = mm(np.c_[r * np.cos(t), r * np.sin(t)]); line = pick([(0, -2), (0, .6), (.35, 1.9), (1.3, 3.1), (3., 4.1), (6., 5.0), (11., 5.7), (17., 6.05)], [(0, -2), (0, .8), (1.2, 3.), (4., 4.6), (10., 5.7), (17., 6.05)], [(0, -2), (0, 1), (4, 4.6), (12, 5.8)], [(0, -2), (3, 5)])
    return on(bag(loft(G, line, "trim_dark", smooth=60), *([on_flat(mark(27.), 0, 5.8, 0)] if LEVEL[0] < 3 else [])), FRONT, B.h[0], STONE[0], B.z + STONE[1])
def build():
    o, dials, flat = grips(B, B.z + 118); c, high = ribs(B, PITCH, HIGH); fine = pick(3.5, 7.); near = list(np.arange(STONE[1] - 77, STONE[1] + 78, fine)) if LEVEL[0] < 2 else []
    front = shell(B, 1, SHELL, c, high, wave=river if LEVEL[0] < 3 else None, rows=B.rise(pick(6., 16., 60., 300.), pick(10, 5, 3, 1), near)); back = shell(B, -1, SHELL, c, high, flat=flat, step=(12., 60., 200., 500.)); deep = B.h[0] - 26
    return case(B, [front, stone(), *usual(B, 1, B.h[0] - 3.4), *([divider(B)] if LEVEL[0] < 3 else [])], [back, *o, *usual(B, -1, deep), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials)
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 230)), "pull_grip": (0, (0, 0, 1), (0, 0, 240))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Large suitcase", "hard shell with ribs that flow around a stone, invented brand", build, VIEWS_)
