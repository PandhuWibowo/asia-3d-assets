"""Medium suitcase of the invented brand RANTARA: RANTARA Sawah. The steps of its shell are rice terraces on a hillside, and a small metal field hut stands on one of them.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.22 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_terrace.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SHELL = "suitcase_terrace", "shell_mint"
MATERIALS.update({SHELL: ("#93cbb2", 0, .44, {}), "trim_dark": ("#27433c", 0, .50, {}), "lining_cloth": ("#c9b67f", 0, .95, {}), "strap_cloth": ("#3c5a50", 0, .88, {})})
B = Box(420., 580., 246., (36., 56., 56.)); STEP, HIGH, COUNT_ = 24., 4.2, 18  # the height of a terrace, how far its edge stands out, and how many there are
LOW = -STEP * COUNT_ / 2; HILLS = ((-78, -70, 50, 92, 150), (92, 84, -44, 84, 140), (70, -150, 18, 60, 80))
hill = lambda c, z: sum(a * np.exp(-((c - u) / w) ** 2 - ((z - v) / h) ** 2) for u, v, a, w, h in HILLS)
def steps():
    """The rows of the terraces and how far each of them stands out: a round edge below, then the field that slopes back to the wall of the next one."""
    f = pick(((0, 0), (.6, .10), (1.1, .42), (1.7, .78), (2.6, .95), (3.8, 1), (5.4, .96), (9, .80), (15, .50), (21, .20)), ((0, 0), (1.1, .5), (2.4, .94), (4.4, 1), (12, .64), (21, .20)), ((0, 0), (2.2, 1), (12, .6)), ((0, 0),)); q = [(LOW + i * STEP + a, HIGH * k) for i in range(COUNT_) for a, k in f] + [(LOW + COUNT_ * STEP, 0)]; return np.array(q).T
def hut():
    """A field hut of bent metal strip: a roof, a floor, a rail, a ladder, and two posts. Zero = the ground under it."""
    m, k = "aluminium_tube", .0016; bar_ = lambda *p, w=1.5, up=0.: plate(ribbon2(mm(p), w * .001, .0004), -.001 - abs(up) * .0004, k + up * .001, m, .0004); return bag(plate(rounded2(mm([(-27, 27), (0, 43), (27, 27), (23.2, 24.6), (0, 38.2), (-23.2, 24.6)]), .0008, 3), -.0014, .0026, m, .0005), *(bar_((x, -1), (x, 29.5)) for x in (-16.5, 16.5)), bar_((-21, 11.5), (21, 11.5), w=2.1, up=.5), bar_((-16.5, 19.5), (16.5, 19.5), w=1.1, up=-.3), bar_((21, 11.5), (27.5, -1), w=1.3, up=.2))
def ribbon2(line, w, r):
    """Outline of a straight bar between two places."""
    a, b = line; d = unit(b - a); n = np.array((-d[1], d[0])) * w; return rounded2(np.array([a - n, b - n, b + n, a + n]), r, 2)
def build():
    o, dials, flat = grips(B, B.z + 96); z, high = steps(); rows = np.unique(np.round(np.r_[[k for k in B.rise(pick(8., 20., 80., 500.), pick(10, 5, 3, 1)) if abs(k) > -LOW + 1.5], z], 4)); fields = lambda c, q, k: np.interp(q, z, high, 0, 0) + 0 * c
    c = plain(B, pick(5., 13., 40., 400.)); d = plain(B, pick(14., 60., 120., 400.), borders(B, flat)); deep = B.h[0] - 26; front = shell(B, 1, SHELL, c, 0 * c, rows=rows, relief=fields, drift=hill); back = shell(B, -1, SHELL, d, 0 * d, flat=flat, rows=rows, relief=fields)
    ledge = LOW + 12 * STEP; x = -76.; home = on(hut(), FRONT, B.h[0] + HIGH - .6, x, B.z + ledge + hill(x, ledge) + 3.6); sign = on(bag(loft(rect(30, 30, 15), [(0, -2), (0, HIGH + 2.2), (.5, HIGH + 3.3), (2, HIGH + 3.8)], "trim_dark"), *([on_flat(mark(20.), 0, HIGH + 3.7, 0)] if LEVEL[0] < 3 else [])), FRONT, B.h[0], 104, B.z - 150)
    return case(B, [front, sign, *([home] if LEVEL[0] < 3 else []), *usual(B, 1, B.h[0] - 3.4, False), *([divider(B)] if LEVEL[0] < 3 else [])], [back, *o, *usual(B, -1, deep, False), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials, (-150, 20, 95, 30))
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 200)), "pull_grip": (0, (0, 0, 1), (0, 0, 210))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Medium suitcase", "hard shell with steps like rice terraces, invented brand", build, VIEWS_)
