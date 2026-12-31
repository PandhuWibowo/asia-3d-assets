"""The city bus as a smooth surface, and the outlines of everything that is cut into it. The skin is the one of bus.py with the measures of tools/vehicles/city_bus.py, so every spare part fits the whole bus.
Places and directions as in angkotshape.py: (u, z) on the skin, u = metres along the outline from the middle of the front over the left side to the rear; s = forward, x = left, z = up."""
from downhill.spares import *
import angkotshape as skin
from angkotshape import *
from angkotbody import cord_, lip, slab_, words
MATERIALS.update(bus_white=finish("#eceee8", 0, .26, coat=1), bus_green=finish("#1d6b52", 0, .26, coat=1), bus_yellow=finish("#f2c230", 0, .26, coat=1), bus_orange=finish("#d8512f", 0, .26, coat=1), bus_black=finish("#0f1113", 0, .20, coat=1), bus_dark=finish("#17191b", 0, .52), bus_glass=finish("#1a2428", 0, .03, alpha=.46), bus_print=finish("#0b0c0d", 0, .12), bus_rail=finish("#e0b322", 0, .34), bus_lining=finish("#c3c2bb", 0, .60), bus_floor=finish("#3d4145", 0, .82), bus_under=finish("#1a1a1b", 0, .74), bus_grey=finish("#6d7276", 0, .50))
SILL, FLOOR, R, AXLES, HIGH, GUTTER = .30, .42, .50, (3.2, -2.9), 3.10, 2.80
def city():
    """Every builder of the bus begins with this: from now on the functions of angkotshape.py describe the city bus."""
    skin.measures(1., 6., 1.25, 3.1, .30, 1.22, .12, (5.70, -5.70))
city(); HALF = skin.HALF
SCREEN, SIGN = box(-1.455, 1.455, .985, 2.500), box(-.880, .880, 2.565, 2.765)
ENTRY, MIDDLE = box(U(5.575), U(4.425), .338, 2.530), box(U(.775), U(-.575), .338, 2.530)  # the doors of the left side
LOW, TOP = 1.225, 2.548; POSTS = (3.70, 1.95, .20, -1.55, -3.30, -5.05)  # height of the glass, and where one window ends and the next one begins
FIXED = [(1, 4.375, 3.704), (1, 1.946, .825), (1, -.625, -1.546)]  # panes that stay with the body, next to the doors: side, from, to
LAMP, GRILLE = box(.722, 1.418, .582, .848), box(-.555, .555, .545, .735)
TAIL, HATCH, REAR = box(.980, 1.262, .840, 1.600), box(-.925, .925, .640, 1.860), box(-1.035, 1.035, 2.055, 2.425)  # counted from the middle of the rear
DOORS, BAYS = (ENTRY, MIDDLE), []  # BAYS: the openings of a luggage hold, which only the coach has
CORNER = [(U(-5.054), LOW), (HALF - 1.074, LOW), (HALF - 1.074, TOP), (U(-5.054), TOP)]
def glass(s0, s1, k=1):
    """The outline of a glued window from s0 back to s1; k = 1 left, -1 right."""
    g = box(U(s0), U(s1), LOW, TOP); return g if k > 0 else mirror_points(g)
REAR_PAINT, SIGN_TEXT, MIRROR_AT, DESK, DROP = ("bus_white", (.62, .70)), "01 PASAR-TERMINAL", ((1.16, 2.600), (6.02, 1.545, 1.985)), 1.030, 0.  # paint of the engine door and its yellow band, where the mirror hangs, how high the desk of the driver is, and how much further down its front goes
def opening(g, d=.042): return shrink(np.array(g), d)
def sides():
    """All openings of the sides as (outline, radius)."""
    std = [glass(a - .004, b + .004, k) for k in (1, -1) for a, b in zip(POSTS, POSTS[1:]) if k < 0 or (a, b) not in ((1.95, .20), (.20, -1.55))]
    return [(opening(g), .060) for g in (*std, *(glass(a, b, k) for k, a, b in FIXED), DRIVER, CORNER, mirror_points(CORNER))]
DRIVER = mirror_points([(1.476, LOW), (U(3.704), LOW), (U(3.704), TOP), (1.476, TOP)])
def arch(a, r=.585): return on_side(poly([(a + r * math.cos(t), R + r * math.sin(t)) for t in np.radians(np.linspace(0, 360, 72, endpoint=False))]))
def cuts(d=0.):
    """Everything that is cut out of the outer skin; d = how much larger."""
    f = lambda g, r: poly(g, r).grow(d); return [f(SCREEN, .10), f(SIGN, .025), *(f(g, .035) for g in DOORS), *(f(g, .030) for g in BAYS), *(f(g, r) for g, r in sides()), rear(f(HATCH, .040)), rear(f(REAR, .060)), both(f(LAMP, .030)), f(GRILLE, .020)]
def wider(g, a, b=None):
    """A box grown by a along u and by b along z."""
    b = a if b is None else b; return box(g[0][0] - a, g[2][0] + a, g[0][1] - b, g[2][1] + b)
def on(piece, u, z, deep=0., out=1):
    """Puts a piece that was made flat (s along u, x outwards, z up) onto the skin; out = -1: it looks into the cabin."""
    n = leaning(u, z) * out; o = under([(u, z)], deep)[0]; e = unit(place(u + .002, z) - place(u - .002, z)); k = unit(np.cross(e, n)); return piece.to(o, e, n, k if k[2] > 0 else -k)
NAME_AT = U(1.70)  # where the name stands on the sides
skin.measures()  # the angkot again, for its own parts
