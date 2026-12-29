"""Cover for the pocket camera REKALA Saku, of the same invented brand: a shell that guards the screen, the buttons, and the head on their way in a bag. The camera is pushed in from behind.
Put the camera at the same place, 2.7 mm higher, and turn its screen upright: the woven part and the steel ring of the cover then lie over those of the camera, and its socket stays free.
    blender -b -P tools/products/camera_cover.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_cover"
MATERIALS.update(shell_graphite=("#2f3338", 0, .48, {}), felt_black=("#26282b", 0, .97, {}))
SIDE, WALL, LIFT, ROOM = 23.8, 2.2, 2.7, 141.6           # half the width, and as far to the front; thickness; how far the camera stands above the ground; height of the room inside
FLOOR = SIDE - WALL - .5                                 # the lining in front of the screen
RIM = curve_part(np.array([(-9, 2.4), (20, 2.4), (30, 2.0), (38, .2), (46, -2.8), (56, -4.9), (68, -5.4), (82, -5.8), (91, -8.4), (99, -13.4), (107, -16.8), (116, -17.6), (126, -17.2), (133, -15.4), (138.5, -11.6), (142, -6), (144, -1), (150, 9)], float), False, 24)  # how far the walls reach back: (height, s)
def corners(less=0.):
    """The outline from the left wall over the front to the right one, open behind; (s, x)."""
    d = SIDE - less; c = 7 - less * .586; return [(-60, -d), (d - c, -d), (d, -d + c), (d, d - c), (d - c, d), (-60, d)]
def section(less=0.): return poly(mm(corners(less)), max(3.2 - less, .8) * .001)
def in_front(back=0.):
    """What lies in front of the edge of the walls."""
    z, s_ = RIM[:, 0] * .001, (RIM[:, 1] + back) * .001; k = 1 / np.hypot(1, np.gradient(s_, z)); return Field(lambda s, x, h: (np.interp(h, z, s_) - s) * np.interp(h, z, k), mm(-30, -60, -20), mm(60, 60, 170))
def around(less, end):
    """The same outline with its round corners as a line that ends at s = end."""
    G = rounded2(mm(corners(less)), (3.2 - less) * .001, 8) * 1000; G = G[G[:, 0] > end]; G = G[np.argsort(np.arctan2(G[:, 1], G[:, 0] + 40))]; return np.vstack([(end, G[0, 1]), G, (end, G[-1, 1])])
def shell():
    fine = LEVEL[0] < 2; room = slab(section(WALL), -.0005, .001 * ROOM, .0012, "z"); body = cut(.0004, slab(section(), -.001 * LIFT, .001 * (ROOM + WALL), .0032, "z"), room)
    if fine: body = cut(.0003, body, slab(box_(15., 6.4, 2.2), -.01, .01).to(mm(2.4, 0, ROOM), *TOP)); inner = section(.95); bed = Field(lambda s, x, z: np.maximum(np.maximum(-inner(s, x), np.abs(z - .02555) - .01595), .0042 - s), mm(4, -30, 9), mm(30, 30, 42)); body = cut(.0002, body, bed)
    out = [solid_(within(.0008, body, in_front()), .00042, "shell_graphite", 62000), woven(around(.52, 4.4), 9.8, 41.3)] if fine else [solid_(within(0, body, in_front()), .0005, "shell_graphite", 62000), woven(around(-.05, 4.4), 9.8, 41.3)]
    lining = within(0, cut(0, room, slab(section(WALL + .5), 0, .001 * (ROOM - .5), .001, "z")), in_front(3.4)); out.append(solid_(lining, .00042, "felt_black", 15000)); out.append(strip(around(0, 3.4), [(-.1, 41.2), (.24, 41.4), (.24, 42.4), (-.1, 42.6)], "steel_bright"))
    out += [on(plate(pill(9., .75), -.0002, .00012, "ring_teal", .00005), FRONT, SIDE, 0, 45.4), on(mark(7.6), FRONT, SIDE, 0, 82.5), on(letters("REKALA", 3.1, track=1.32), FRONT, SIDE, 0, 73.0)]; return out
def ribs():
    """What holds the camera inside: two rails under its chamfers, a fork for its neck, and rubber pads at its sides."""
    bars = [block(mm(17.25, x, 52), mm(4.6, .8, 47), .0004) for x in (-17.9, 17.9)] + [block(mm(18.7, 0, z), mm(2.9, 17.6, .8), .0004) for z in (5.6, 98.4)]; fork = cut(.0006, slab(section(WALL + .1), .1040, .1070, .0004, "z"), rod(mm(0, 0, 100), mm(0, 0, 112), .0141), block(mm(-20, 0, 105), mm(20, 14.1, 8)))
    return [solid_(within(0, join(.0006, *bars), in_front(1.5)), .00042, "plastic_black", 7000), solid_(within(.0004, fork, in_front(1.2)), .00042, "plastic_black", 6000), *(on(plate(rect(9, 15, 2.2), 0, .0008, "grip_rubber", .0003), side, 11.5, x, 25) for side, x in ((LEFT, FLOOR), (RIGHT, -FLOOR)) if LEVEL[0] < 3)]
def pocket(z, name):
    """A place for a lens filter: an eight-sided frame with four magnets, and what belongs there as a small picture."""
    h, c = 11.6, 4.6; G = lambda d: rounded2(mm([(-h + c + d * .414, -h + d), (h - c - d * .414, -h + d), (h - d, -h + c + d * .414), (h - d, h - c - d * .414), (h - c - d * .414, h - d), (-h + c + d * .414, h - d), (-h + d, h - c - d * .414), (-h + d, -h + c + d * .414)]), .0009, 4)
    out = [plate([G(0), G(1.7)], -.0002, .0017, "plastic_black", .0003)]
    if LEVEL[0] < 2:
        out += [on_flat(lathe([(1.15, 0), (1.15, .3), (.95, .42), (0, .42)], "steel_bright", 20, .05), a, 0, b) for a in (-7.6, 7.6) for b in (-7.6, 7.6)]; ring_ = lambda r, w=.45: plate([ring2(r * .001, 40, (0, .0008)), ring2((r - w) * .001, 40, (0, .0008))], 0, .00012, "print_white", 0); out.append(on_flat(letters(name, 1.5, track=1.3, thick=.12), 0, 0, -7.2))
        if name == "WIDE": out += [ring_(3.9), ring_(2.0), *(plate(mm([(x * 4.9, -.6), (x * 6.5, .8), (x * 4.9, 2.2)]), 0, .00012, "print_white", 0) for x in (-1, 1))]
        else: out += [ring_(3.9), *(plate(ring2(.0004, 12, (a * .001, (b + .8) * .001)), 0, .00012, "print_white", 0) for a in (-1.6, 0, 1.6) for b in (-1.6, 0, 1.6))]
    return on(bag(*out), BACK, FLOOR, 0, z)
def cover(): return bag(*shell(), *ribs(), pocket(125, "WIDE"), pocket(24, "MIST")).move(*mm(0, 0, LIFT))
def build(): return [("cover", None, cover(), (0, 0, 0))]
VIEWS_ = ((-30, 14), (150, 22), (205, 12), (62, 10))
if __name__ == "__main__": release(NAME, "Cover for a pocket camera", "open shell with a felt lining, rails, and places for two filters", build, VIEWS_)
