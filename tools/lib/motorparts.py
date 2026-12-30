"""Spare parts of the underbone motorcycle, each one an asset of its own. They come from the builders of the 8K motorcycle (underbone/), so they fit together at their real size.
Pose, levels of detail, and photos: make() in downhill/spares.py. `mounts` in info.json says where a part sits on the motorcycle: position and rotation (x, y, z, w) along the axes of the GLB."""
import numpy as np
from downhill import spares
from downhill.spares import UP, FRONT, LEFT, RIGHT
from underbone.plan import *
from underbone import wheels as W, front as F, engine as E, rear as R, body as B, cockpit as C
from underbone.bike import STEER
ON = "underbone_motorcycle"; O = (0, 0, 0)
def here(*spots): return [(spot, np.eye(3), np.asarray(at, float), ON) for spot, at in (spots or (("", O),))]
def one(name, *pieces, at=O): return lambda: [(name, None, bag(*(p() for p in pieces)), np.asarray(at, float))]
def several(*named):
    """Several objects that share one origin: [(name, how to build it, origin)]."""
    return lambda: [(name, None, f(), np.asarray(at, float)) for name, f, at in named]
def engine(): return [("engine", None, bag(E.crankcase(), E.cover_left(), E.cover_right(), E.cylinder(), E.intake(), E.starter()), flat(CRANK)), ("kick_starter", "engine", E.kick(), np.array((-.112, -.1060, .254))), ("gear_lever", "engine", E.gear_lever(), np.array((.052, .0850, .2480)))]
def wheel(rim, tyre, at): return lambda: [("wheel", None, bag(*(f() for f in rim)).move(*flat(at)), flat(at)), ("tyre", "wheel", tyre().move(*flat(at)), flat(at))]
def shocks():
    """The right one is the left one, turned around its own length."""
    a, b = np.array((-.585, 0, .332)), np.array((-.442, 0, .624)); d = unit(b - a); turn = 2 * np.outer(d, d) - np.eye(3); return [*here(("left", O)), ("right", turn, a - turn @ a, ON)]
spares.INSIDE.update(motorcycle_carburettor=["motorcycle_engine"], motorcycle_tyre=["motorcycle_wheel_rear"], motorcycle_brake_disc=["motorcycle_wheel_front"], motorcycle_brake_caliper=["motorcycle_fork"])
BIG = [(38, 14), (90, 6), (0, 8), (-140, 18)]; LAID = [(35, 30), (90, 14), (0, 40), (-140, 30)]
MOTORPARTS = {
    "motorcycle_engine": ("Motorcycle engine", "125 cc, horizontal cylinder, with carburettor, kick starter, and gear lever", engine, UP, FRONT, False, here(), [(62, 14), (-62, 14), (0, 8), (118, 24)]),
    "motorcycle_exhaust": ("Motorcycle exhaust", "Bent pipe and silencer with a heat guard", one("exhaust", E.exhaust, at=E.M0), RIGHT, FRONT, True, here(), [(58, 24), (-58, 26), (100, 12), (20, 50)]),
    "motorcycle_carburettor": ("Carburettor", "With its bent pipe, float bowl, and rubber sleeve", one("carburettor", E.intake), UP, LEFT, True, here(), LAID),
    "motorcycle_wheel_front": ("Motorcycle front wheel", "17 inch, five cast spokes, with a brake disc", wheel((W.front, W.valve, W.speedo), W.tyre_front, FW), UP, RIGHT, False, here(), [(28, 12), (62, 12), (0, 4), (205, 14)]),
    "motorcycle_wheel_rear": ("Motorcycle rear wheel", "17 inch, five cast spokes, with a drum brake", wheel((W.rear, W.valve, W.panel), W.tyre_rear, RW), UP, RIGHT, False, here(), [(28, 12), (62, 12), (0, 4), (205, 14)]),
    "motorcycle_tyre": ("Motorcycle tyre", "80/90-17, invented make", one("tyre", W.tyre_rear), UP, RIGHT, False, here(("rear", flat(RW))), [(28, 12), (62, 14), (0, 4), (28, 40)]),
    "motorcycle_brake_disc": ("Motorcycle brake disc", "220 mm, with ventilation holes", one("disc", W.disc), LEFT, FRONT, True, here(("front", flat(FW, W.DISC))), [(30, 40), (0, 14), (0, 76), (-50, 28)]),
    "motorcycle_brake_caliper": ("Motorcycle brake caliper", "One piston, with its pads", one("caliper", lambda: F.caliper()[0]), RIGHT, FRONT, True, here(), LAID),
    "motorcycle_fork": ("Motorcycle fork", "Telescopic, with its lower bridge and the brake caliper", one("fork", F.fork_all, at=STEER), UP, FRONT, True, here(), BIG),
    "motorcycle_shock": ("Motorcycle shock absorber", "Chrome coil spring, one of two", one("shock", R.shock), LEFT, FRONT, True, shocks(), LAID),
    "motorcycle_swingarm": ("Motorcycle swingarm", "With the closed chain case, axle, and nuts", several(("swingarm", R.swingarm, flat(PIVOT)), ("chain_case", R.chain_case, flat(PIVOT)), ("sprocket", R.sprocket, flat(RW))), UP, LEFT, True, here(), [(30, 22), (0, 8), (160, 22), (0, 60)]),
    "motorcycle_handlebar": ("Motorcycle handlebar", "With grips, switches, brake pump, and lever", one("handlebar", C.grips, lambda: C.switches()[0], at=STEER), UP, (-1, 0, 0), True, here(), [(24, 26), (0, 10), (180, 20), (-50, 30)]),
    "motorcycle_mirrors": ("Motorcycle mirrors", "The left and the right one", one("mirrors", C.mirrors), UP, (-1, 0, 0), False, here(), [(20, 10), (0, 4), (180, 10), (-60, 14)]),
    "motorcycle_headlight": ("Motorcycle headlight and dial", "Headlight, turn signals, speedometer, and warning lamps in one cowl", several(("cowl", C.cowl, STEER), ("dial", C.dial, STEER)), UP, FRONT, False, here(), [(32, 14), (0, 6), (180, 34), (90, 10)]),
    "motorcycle_seat": ("Motorcycle seat", "For two, with seams and a strap", one("seat", B.seat), UP, FRONT, True, here(), LAID),
    "motorcycle_fairing": ("Motorcycle fairing", "Leg shields, nose, inner cover, and tunnel as separate objects", several(("shields", B.shields, O), ("nose", B.nose, O), ("inner", B.inner, O), ("tunnel", B.tunnel, O)), UP, FRONT, False, here(), [(38, 12), (90, 6), (0, 6), (205, 18)]),
    "motorcycle_side_covers": ("Motorcycle side covers", "The left and the right one, with stripes and an invented name", several(("cover_left", lambda: B.side(1), O), ("cover_right", lambda: B.side(-1), O)), UP, LEFT, False, here(), [(24, 12), (0, 6), (180, 10), (-60, 20)]),
    "motorcycle_tail_light": ("Motorcycle tail light", "With the turn signals in one lens", one("tail_light", lambda: B.tail(True)), UP, (-1, 0, 0), False, here(), [(30, 18), (0, 8), (90, 12), (180, 24)]),
    "motorcycle_mudguard_front": ("Motorcycle front mudguard", "Painted, with a raised middle", one("mudguard", B.mudguard_front, at=flat(FW)), UP, FRONT, True, here(), [(40, 16), (90, 8), (0, 10), (200, 16)]),
    "motorcycle_mudguard_rear": ("Motorcycle rear mudguard", "With the number plate, its lamp, and a reflector", several(("mudguard", B.mudguard_rear, O), ("number_plate", R.number_plate, tuple(R.PLATE))), UP, (-1, 0, 0), False, here(), [(30, 10), (0, 6), (90, 8), (200, 16)]),
    "motorcycle_frame": ("Motorcycle frame", "Head tube, backbone, rear tubes, grab rail, folding steps, and centre stand", several(("frame", lambda: R.frame(True), O), ("steps_and_stand", R.pillion, O), ("grab_rail", R.grab_rail, O)), UP, FRONT, False, here(), [(42, 18), (90, 8), (0, 10), (215, 22)]),
    "motorcycle_footrests": ("Motorcycle footrests", "One bent tube with the brake pedal, its rod, and the side stand", one("footrests", R.foot_bar), UP, FRONT, True, here(), [(38, 30), (90, 14), (0, 16), (-140, 30)]),
}
def make(name): spares.make(name, MOTORPARTS)
