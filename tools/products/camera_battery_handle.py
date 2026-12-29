"""Battery handle for the pocket camera REKALA Saku, of the same invented brand: it stands under the camera, so that a whole hand has room.
A wheel turns the stud in the middle. It looks out of the housing at the front and at the back, so the thumb screws the handle on while the camera stays as it is, and its four contacts always meet.
Nodes: handle > wheel, which turns around its own upright axis.
    blender -b -P tools/products/camera_battery_handle.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_battery_handle"
RING, SEAT, TALL = 50.6, 51.8, 74.0   # lower and upper side of the bright ring, and where the camera stands
WHEEL, GAUGE = 65.4, 55.9             # heights of the wheel and of the lights
def handle():
    fine = LEVEL[0] < 2; tall = column(); body = within(.0009, within(.0003, tall, half(mm(0, 0, SEAT), (0, 0, -1))), half(mm(0, 0, TALL), (0, 0, 1)))
    if fine:
        body = cut(.0009, body, *(slab(box_(27., 12.4, 5.6), -.0017, .02).to(mm(s, 0, WHEEL), *side) for s, side in ((DEEP, FRONT), (-DEEP, BACK))))
        body = cut(.0003, body, within(0, rod(mm(0, 0, WHEEL - 3.2), mm(0, 0, WHEEL + 3.2), .0172), slab(box_(20.4, 6.4, 1.7), -.03, .03).to(mm(0, 0, WHEEL), *FRONT)), rod(mm(0, 0, WHEEL), mm(0, 0, TALL + 9), .0037), slab(slot(16.4, 3.0), -.0004, .01).to(mm(DEEP, 0, GAUGE), *FRONT), slab(slot(13.2, 3.4), -.0006, .01).to(mm(9.3, 0, TALL), *TOP))
    out = [solid_(body, .00042, "anodized_graphite", 52000), weave(FOOT + .25, RING - .15), band(RING, SEAT)]; base, parts = foot(contacts=False); out += [base, on(loft(outline(.7, 5), [(0, FOOT - .4), (0, FOOT + .3)], "plastic_black", top=False), TOP, 0, 0, 0)]
    out += [on(mark(6.2), LEFT, 0, -WIDE, 62.9), on(plate(pill(16., 2.6), -.0005, -.0002, "plastic_black", .00005), FRONT, DEEP, 0, GAUGE)]
    out += [on(plate(pill(1.5, 1.0, (x, 0)), -.0003, .00006, "led_teal" if x < 5 else "ring_teal", .00004), FRONT, DEEP, 0, GAUGE) for x in (-.9, 1.3, 3.5, 5.7)]
    out += [on(plate(pill(12.8, 3.0), -.0007, .0003, "plastic_black", .00008), TOP, 9.3, 0, TALL), *(on(lathe([(.8, 0), (.8, .45), (.62, .8), (0, .92)], "gold_contact", 20, .05), TOP, 9.3, x, TALL) for x in (-4.5, -1.5, 1.5, 4.5))]
    if fine:
        out += [on(loft(pill(4.6, 1.9), [(0, -.4), (0, .12), (.10, .28), (.3, .34)], "button_dark"), FRONT, DEEP, -4.6, GAUGE), on(letters("Daya", 4.2, track=1.04).turn(90, (0, 1, 0)), RIGHT, 0, WIDE, 62.9), on(letters("REKALA", 1.9, track=1.32, thick=.12), BACK, -DEEP, 0, GAUGE)]
        out += [on(lathe([(1.6, -.1), (1.6, .5), (1.2, .95), (0, 1.05)], "steel_bright", 28, .08), TOP, -1, x, TALL) for x in (-13.8, 13.8)]  # they stand in the two screw holes of the camera
        out.append(on(loft(outline(), [(2.1, 0), (2.2, .22), (3.2, .22), (3.3, 0)], "grip_rubber", top=False), TOP, 0, 0, TALL)); out += parts  # a seal keeps water away from the contacts
    return bag(*out)
def wheel():
    """The knurled wheel with the stud on it."""
    n = 76; t = np.arange(n * 4) * 2 * np.pi / (n * 4); r = np.tile((16.6, 16.6, 16.16, 16.16), n); G = mm(np.c_[r * np.cos(t), r * np.sin(t)]) if LEVEL[0] < 2 else ring2(.0165, 64)
    rim = [loft(G, [(.55, -2.6), (0, -2.05), (0, 2.05), (.55, 2.6)], "steel_bright", low=True, smooth=30)]
    return on(bag(*rim, *([stud(TALL - WHEEL - 3.4, TALL - WHEEL + 4.4)] if LEVEL[0] < 3 else [])), TOP, 0, 0, WHEEL)
def build(): return [("handle", None, handle(), (0, 0, 0)), ("wheel", "handle", wheel(), (0, 0, WHEEL))]
VIEWS_ = ((-30, 24), (32, 12), (155, 26), (-8, 50))
if __name__ == "__main__": release(NAME, "Battery handle for a pocket camera", "stands under the camera, woven grip, a wheel turns the stud", build, VIEWS_)
