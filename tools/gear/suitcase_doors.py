"""Large suitcase of the invented brand RANTARA: RANTARA Lawang. Twelve arched doors stand on its red shell like on the old railway offices of Semarang; an aluminium frame with two latches closes it, and somebody tied a ribbon to its handle.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.23 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_doors.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SHELL = "suitcase_doors", "shell_red"
MATERIALS.update({SHELL: ("#86161c", 0, .38, {}), "lining_cloth": ("#3d3a40", 0, .95, {}), "satin_cloth": ("#e2b33a", 0, .55, {})})
B = Box(460., 650., 280., (38., 58., 58.)); WIDE, GAP, TALL, PITCH, ARCH, HIGH = 101., 15., 108., 133., 15., 5.2  # a door, the wall between two doors, its height at the side, the distance to the next row, its arch, and how far it stands out
ROWS, COLS = 4, 3; LOW = -PITCH * ROWS / 2 + (PITCH - TALL - ARCH) / 2
column = lambda c: (np.arange(COLS) - (COLS - 1) / 2) * (WIDE + GAP)
def local(c, z):
    """Where a place lies: how far from the middle line of the next door, from the sill of its row, and whether there is a door at all."""
    c, z = np.broadcast_arrays(np.asarray(c, float), np.asarray(z, float)); m = column(c); u = c - m[np.abs(c[..., None] - m).argmin(-1)]; j = np.floor((z - LOW) / PITCH).clip(0, ROWS - 1); return u, z - LOW - j * PITCH, (np.abs(c) < m[-1] + WIDE / 2 + 1) & (z > LOW - 1) & (z < LOW + PITCH * ROWS)
def arch(c, z):
    """The rows bend: they are straight at the sill and follow the arch above."""
    u, v, there = local(c, z); up = np.interp(v, (0, TALL, PITCH), (0, 1, 0)); return ARCH * (1 - (np.abs(u) / (WIDE / 2)).clip(0, 1) ** 2) * up * there
def doors(c, z, k):
    """A cushion for every door with a smaller one on it, as if two wings were let into a frame."""
    u, v, there = local(c, z); e = np.minimum(WIDE / 2 - np.abs(u), np.minimum(v, TALL - v)); soft = lambda q, w: np.sqrt(1 - (1 - (q / w).clip(0, 1)) ** 2); return there * HIGH * (.62 * soft(e, 5.) + .38 * soft(e - 13, 7.) - .16 * (ease((e - 9.5) / 1.5) - ease((e - 12) / 1.5)))
def lines():
    """Columns and rows that the doors need."""
    e = np.array(pick((0, .4, 1.2, 2.6, 5., 9.5, 10.2, 11, 12, 12.8, 13.5, 14.4, 16.2, 20), (0, .8, 2.4, 5., 10.2, 11.4, 13., 15., 20.), (0, 5., 13., 20.), ())); c = np.unique(np.r_[[[m - WIDE / 2 + e, m + WIDE / 2 - e] for m in column(0)]].ravel()) if len(e) else e; z = np.unique(np.concatenate([np.r_[e, TALL - e, TALL + (PITCH - TALL) / 2] + LOW + j * PITCH for j in range(ROWS)])) if len(e) else e; return c, z
def build():
    o, dials, flat = grips(B, B.z + 40, False); c, z = lines(); deep = B.h[0] - 26; rows = B.rise(pick(7., 34., 90., 500.), pick(10, 5, 3, 1), z); front = shell(B, 1, SHELL, *(lambda q: (q, 0 * q))(plain(B, pick(7., 26., 90., 400.), c)), rows=rows, relief=doors, drift=arch, rim=20.)
    back = shell(B, -1, SHELL, *(lambda q: (q, 0 * q))(plain(B, pick(7., 26., 90., 400.), [*c, *borders(B, flat)])), flat=flat, rows=rows, relief=doors, drift=arch, rim=20.); near, far = zip(*(latch(B, B.z + q) for q in (-196, 214))); h = hinges(B)
    tied = on(bow("satin_cloth"), TOP, B.behind, 34, B.lift + B.size[1]) if LEVEL[0] < 3 else bag(); sign = on(bag(loft(rect(74, 9.5, 4.7), [(0, -2), (0, 1.0), (.4, 1.7), (1.3, 2.1)], "aluminium_tube"), *([on_flat(letters("RANTARA", 5., "print_dark", track=1.35, thick=.12), 0, 2.1, 0)] if LEVEL[0] < 3 else [])), FRONT, B.h[0], 0, B.z + LOW + 3 * PITCH + TALL + ARCH + 11.5)
    return case(B, [front, sign, *far, *h[1], *usual(B, 1, B.h[0] - 3.4, seam=frame), *([divider(B)] if LEVEL[0] < 3 else [])], [back, *o, *near, *h[0], tied, *usual(B, -1, deep, seam=frame), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials, (-28, 66, 140, 24))
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 220)), "pull_grip": (0, (0, 0, 1), (0, 0, 230))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Large suitcase with a frame", "hard shell with twelve arched doors, aluminium frame, and a ribbon on the handle, invented brand", build, VIEWS_)
