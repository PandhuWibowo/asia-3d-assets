"""Cabin suitcase of the invented brand RANTARA: RANTARA Cakrawala. Its ribs are waves that grow narrower towards the horizon, where a metal sun goes down and leaves its light on the crests.
Nodes: body > front, which opens around the left edge (Z axis), 0 to -170 degrees; > pull_middle > pull_grip, which slide up (Z axis), 0.2 m each; > dial_1 to dial_3; > the casters, which turn around Z, > their wheels, which turn around X.
    blender -b -P tools/gear/suitcase_horizon.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SHELL = "suitcase_horizon", "shell_black"
MATERIALS.update({SHELL: ("#141618", 0, .44, {}), "lining_cloth": ("#a9502c", 0, .95, {})})
B = Box(356., 488., 222., (34., 54., 54.))
WAVES = 46. * .86 ** np.arange(15); TALL = 3.7 * (WAVES / 46.) ** .62; LOW = -208.; SEA = LOW + WAVES.sum(); SUN = 46.
def sun():
    """Half a disc of brushed metal on the horizon with the sign of the brand, and its light on the waves below."""
    t = np.linspace(0, np.pi, seg(120, 10) + 1); G = mm(np.r_[np.c_[43 * np.cos(t), 43 * np.sin(t)], [(-43, -1.), (43, -1.)]]); out = [loft(G, [(0, -1), (0, 1.), (.3, 1.8), (1.1, 2.4), (3., 2.8)], "aluminium_tube")]
    if LEVEL[0] < 3: out.append(on_flat(mark(27., "button_dark"), 0, 2.8, 14.5))
    top = SEA
    for i, w in enumerate((84, 66, 74, 48, 56, 30, 36, 14)):
        if LEVEL[0] > 1: break
        k = len(WAVES) - 1 - i; e = min(4.6, WAVES[k] * .30); out.append(plate(rect(w, WAVES[k] - 2 * e, min(1.2, (WAVES[k] - 2 * e) / 2.2), ((-3, 5, 1, 7, -4, 3, -2, 2)[i], top - WAVES[k] / 2 - SEA)), (TALL[k] - .5) * .001, (TALL[k] + .35) * .001, "aluminium_tube", .0002)); top -= WAVES[k]
    return on(bag(*out), FRONT, B.h[0], SUN, B.z + SEA)
def build():
    o, dials, flat = grips(B, B.z + 108); z, high = across(LOW, WAVES, TALL); rows = np.unique(np.round(np.r_[[k for k in B.rise(pick(6., 14., 60., 500.), pick(10, 5, 3, 1)) if k < LOW - 1.5 or k > SEA + 1.5], z], 4)); waves = lambda c, q, k: np.interp(q, z, high, 0, 0) + 0 * c
    c = plain(B, pick(12., 40., 90., 400.)); d = plain(B, pick(12., 40., 90., 400.), borders(B, flat)); deep = B.h[0] - 26; front = shell(B, 1, SHELL, c, 0 * c, rows=rows, relief=waves); back = shell(B, -1, SHELL, d, 0 * d, flat=flat, rows=rows, relief=waves)
    return case(B, [front, sun(), *usual(B, 1, B.h[0] - 3.4, False), *([divider(B)] if LEVEL[0] < 3 else [])], [back, *o, *usual(B, -1, deep, False), *([straps(B, deep)] if LEVEL[0] < 3 else [])], dials, (-22, 41, 12, 163))
OUT_ = {"pull_middle": (0, (0, 0, 1), (0, 0, 180)), "pull_grip": (0, (0, 0, 1), (0, 0, 185))}
VIEWS_ = ((-30, 12), (146, 16, OUT_), (24, 24, {"front": (-112, (0, 0, 1), (0, 0, 0))}), (58, 10))
if __name__ == "__main__": release(NAME, "Cabin suitcase", "hard shell with ribs like waves below a setting sun, invented brand", build, VIEWS_)
