"""Where everything sits on the 125 cc underbone motorcycle. s = forward, x = left, z = up, in metres; both wheels stand on z = 0. Invented shape and brand."""
from solid import *
from shapes import MATERIALS
FW, RW, FR, RR = np.array((.620, .283)), np.array((-.620, .288)), .283, .288  # axles and tyres (70/90-17 and 80/90-17)
RIM = .2159  # where the tyre sits: 17 inches
UP_ = np.array((-.4472, 0, .8944)); AHEAD = np.array((.8944, 0, .4472)); LEG = .084  # direction of the fork, across it, and how far its legs are apart
CRANK, SHAFT = np.array((.010, .300)), np.array((-.112, .292)); CYL = np.array((.985, .173)); PIVOT = np.array((-.172, .312)); DRIVE = np.array((-.112, .292))
STEM = .030  # the steering axis runs this far behind the fork legs
def fork(t, x=0., ahead=0.): """A place t metres above the front axle, measured along the fork."""; return np.array((FW[0], x, FW[1])) + UP_ * t + AHEAD * ahead
flat = lambda c, x=0.: np.array((c[0], x, c[1]))
def finish(colour, metal, rough, **k): return colour, metal, rough, k
MATERIALS.update({"paint": finish("#b0121b", .1, .20, coat=1), "paint_black": finish("#121316", 0, .24), "paint_silver": finish("#c9cccf", .5, .28), "meter_black": finish("#0e0f11", 0, .55), "meter_white": finish("#e9ebec", 0, .5), "glass_meter": finish("#eef2f4", 0, .05, alpha=.06), "lamp_green": finish("#1d8f4a", 0, .3, glow=.1), "lamp_blue": finish("#1f58b5", 0, .3, glow=.1), "button_yellow": finish("#c99a1e", 0, .5), "button_grey": finish("#77797c", 0, .5), "plate_white": finish("#e6e6e2", 0, .34), "plate_black": finish("#17181a", 0, .36), "plastic": finish("#1c1d1f", 0, .62), "plastic_grain": finish("#1b1c1e", 0, .70), "wheel_alloy": finish("#8b8e92", .8, .40), "cast_silver": finish("#8d9094", .75, .46), "cast_dark": finish("#4b4e52", .7, .52), "engine_fin": finish("#74777b", .8, .5),
    "chrome": finish("#d5d7da", 1, .12), "steel": finish("#8d9094", 1, .38), "steel_black": finish("#1b1c1e", .3, .42), "zinc": finish("#a7a698", 1, .42), "bolt": finish("#9a9c9e", 1, .36), "exhaust_black": finish("#19191a", .4, .58), "disc": finish("#a9abac", 1, .30), "chain": finish("#6f6b63", 1, .42),
    "tyre": finish("#1b1b1c", 0, .84), "rubber": finish("#17171a", 0, .84), "rubber_grip": finish("#161617", 0, .80), "hose_rubber": finish("#101011", 0, .46), "cable_black": finish("#121213", 0, .5), "vinyl_seat": finish("#1b1b1d", 0, .62), "vinyl_seam": finish("#2a2a2c", 0, .6),
    "glass_lamp": finish("#f4f7f9", 0, .04, alpha=.12), "red": finish("#a5100e", 0, .12, glow=.2), "orange": finish("#e07712", 0, .15, glow=.12), "lamp_chrome": finish("#dfe2e5", 1, .07), "mirror": finish("#dfe4e8", 1, .03), "copper": finish("#a5683b", 1, .4)})
def folded(s, z, n, start=0.):
    """The same place in the first of n equal slices of a wheel: (outwards, around)."""
    a, r = np.arctan2(z, s) - start, np.hypot(s, z); w = 2 * np.pi / n; a = (a + w / 2) % w - w / 2; return r * np.cos(a), r * np.sin(a)
def polar(line, curve=0, r=0., sharp=()):
    """A body turned around x: line = closed outline [(radius, x)]."""
    f = poly(line, r, curve, sharp); return Field(lambda s, x, z: f(np.hypot(s, z), x), (-f.hi[0], f.lo[1], -f.hi[0]), (f.hi[0], f.hi[1], f.hi[0]))
def cyl(c, r, x0, x1, edge=.001): """A round body across the motorcycle."""; return slab(round_(c, r), x0, x1, edge)
def hexnut(o, axis, d, h, mat="bolt", hole=0.):
    """A nut: d = across the flats."""
    G = hexagon(d / math.sqrt(3)); loops = [G] + ([ring2(hole, 20)] if hole else []); return plate(loops, 0, h, mat, min(.0006, h * .2)).aim(o, axis)
def bolt(o, axis, d=.006, h=None, flange=True):
    """A hexagon bolt with a round flange below its head, as on every engine cover."""
    h = h or d * .62; k = d * 1.62; body = [hexnut(np.asarray(o, float) + unit(np.asarray(axis, float)) * (d * .16 if flange else 0), axis, k * .92, h)]
    if flange and LEVEL[0] < 2: body.append(turned([(d * 1.02, 0), (d * 1.05, d * .10), (d * .70, d * .24), (0, d * .24)], "bolt", 24, 0).aim(o, axis))
    return bag(*body)
