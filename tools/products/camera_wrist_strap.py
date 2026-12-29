"""Wrist strap for the pocket camera REKALA Saku, of the same invented brand: a thin loop for the eye of the camera, a soft tab with the sign, two braided cords, and a metal slide that closes the loop around the wrist.
It lies on the ground as it was put down. One part, one mesh.
    blender -b -P tools/products/camera_wrist_strap.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_wrist_strap"
CORD, SLIDE, TURN = 2.0, 106., 8.6                       # radius of a cord, how far along the way the slide sits, and the radius of the far end of the loop
WAY = np.array([(74, -20), (56, -15), (32, -4), (6, 8), (-24, 14), (-54, 11), (-84, 0)], float)  # the middle between the two cords from the tab to the far end (s, x), as it was put down
def along(P): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def even(P, n): d = along(P); t = np.linspace(0, d[-1], n); return t, np.stack([np.interp(t, d, P[:, i]) for i in range(P.shape[1])], 1)
T_, Q_ = even(curve_part(WAY, False, 40), 600); D_ = unit(np.gradient(Q_, axis=0)); LONG = T_[-1]
def spot(t): return tuple(np.array([np.interp(t, T_, X[:, i]) for i in (0, 1)]) for X in (Q_, D_))
def lay(p, t, z, stand=False, off=0.):
    """Puts a small part on the way, t millimetres along it: lying flat with its top away from the cords, or standing across the way like a ring."""
    q, d = spot(np.clip(t, 0, LONG)); q = q + d * min(t, 0) + np.array((-d[1], d[0])) * off; side, fore, up = (-d[1], d[0], 0), (d[0], d[1], 0), (0, 0, 1); return p.to(mm(*q, z), side, fore, up) if stand else p.to(mm(*q, z), side, up, (-d[0], -d[1], 0))
def cord():
    """One braided cord, there and back: side by side at the tab and in the slide, apart around the wrist."""
    keys = np.array([(-3, 2.2), (6, 2.2), (40, 2.75), (76, 2.7), (SLIDE - 9, 2.25), (SLIDE + 8, 2.25), (SLIDE + 24, 6.6), (LONG - TURN - 6, TURN), (LONG - TURN, TURN)]); t = np.linspace(-3, LONG - TURN, 160); a = curve_part(keys, False, 24); a = np.interp(t, a[:, 0], a[:, 1])
    f = np.linspace(0, np.pi / 2, 24)[1:]; t = np.r_[t, LONG - TURN + TURN * np.sin(f)]; a = np.r_[a, TURN * np.cos(f)]; z = CORD + .25 + np.interp(t, (-3, 0, 14, SLIDE - 22, SLIDE - 6, SLIDE + 6, SLIDE + 22), (.75, .75, 0, 0, 1.0, 1.0, 0))
    side = lambda x: np.array([(*(spot(max(k, 0))[0] + spot(max(k, 0))[1] * min(k, 0) + np.array((-spot(max(k, 0))[1][1], spot(max(k, 0))[1][0])) * w * x), h) for k, w, h in zip(t, a, z)]); P = np.vstack([side(1), side(-1)[::-1][1:]]); _, P = even(P, 900); w = np.hanning(15); w /= w.sum()
    P[7:-7] = np.stack([np.convolve(P[:, i], w, "valid") for i in range(3)], 1); return braid(P * .001, CORD, "cord_black")
def tab():
    """The soft tab with the sign, and a collar of bright steel where the cords go in."""
    w, h, c = 6.3, 13.4, 2.9; G = rounded2(mm([(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]), .0011, 6); line = [(1.5, .05), (.5, .35), (0, 1.2), (0, 3.9), (.35, 4.8), (1.0, 5.3), (1.7, 5.45)] if LEVEL[0] < 2 else [(.6, 0), (0, 1.2), (0, 4), (.8, 5.4)]
    out = [lay(loft(G, line, "grip_rubber", low=True), -16.6, 0), lay(ring(11.6, 5.7, 2.4, 3.4), -2.2, 2.95, True)]
    out.append(lay(mark(6.6), -17.6, 5.42)); return out + [lay(plate(pill(6.4, .8), 0, .00012, "ring_teal", .00003), -26.6, 5.42)] * (LEVEL[0] < 3)
def ring(w, h, r, long, wall=1.05): return plate([rect(w, h, r), rect(w - 2 * wall, h - 2 * wall, max(r - wall, .3))], -long * .0005, long * .0005, "steel_bright", .0003)
def thin():
    """The thin loop that goes through the eye of the camera."""
    P = [(0, .9, 2.7), (7, 1.0, 2.5), (18, 4.1, 1.3), (30, 5.9, .75), (38.5, 3.4, .7), (40.6, -.6, .7), (37, -4.6, .7), (27, -5.6, .8), (15, -2.9, 1.5), (7, -1.0, 2.5), (0, -.9, 2.7)]; q, d = spot(0); n = np.array((-d[1], d[0])); return hose([mm(*(q - d * (29.2 + a) + n * (b - .004 * a * a)), z) for a, b, z in P], .00062, "cord_black", 12, 10)
def strap():
    out = [cord(), *tab(), thin(), lay(ring(12., 7., 3.0, 11.5), SLIDE, 3.52, True)]
    if LEVEL[0] < 2: out.append(lay(letters("REKALA", 1.75, "plastic_black", 1.25, thick=.06).turn(90, (0, 1, 0)), SLIDE, 7.03))
    return bag(*out)
def build(): return [("strap", None, strap(), (0, 0, 0))]
VIEWS_ = ((-32, 36), (30, 30), (140, 40), (0, 72))
if __name__ == "__main__": release(NAME, "Wrist strap for a pocket camera", "two braided cords, soft tab, steel slide", build, VIEWS_)
