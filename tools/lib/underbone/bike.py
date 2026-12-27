"""Puts the underbone motorcycle together. The handlebar with the fork and both wheels are objects of their own that turn around their axes."""
from solid import *
from underbone.plan import *
from underbone import wheels, front, engine, rear, body, cockpit
STEER = np.array((.44, 0, .66))  # a point on the steering axis
def static(): return dict(shields=body.shields, nose=body.nose, inner=body.inner, tunnel=body.tunnel, side=lambda: bag(body.side(1), body.side(-1)), tail=body.tail, seat=body.seat, guard=body.mudguard_rear)
def moving():
    grip_, hose_end = cockpit.switches(); return dict(fork=front.fork_all, fender=body.mudguard_front, hoses=lambda: front.hoses(hose_end, (.330, .030, 1.02)), cowl=cockpit.cowl, dial=cockpit.dial, grips=cockpit.grips, switches=lambda: grip_, mirrors=cockpit.mirrors, cables=cockpit.cables)
def build():
    """[(name, surface, origin)]"""
    make = lambda d: bag(*(f() for f in d.values())); return [("bodywork", make(static()), np.zeros(3)), ("engine", bag(engine.engine(), engine.exhaust(), rear.rear(), wheels.panel().move(*flat(RW))), np.zeros(3)), ("steering", make(moving()), STEER), ("wheel_front", bag(wheels.front(), wheels.tyre_front(), wheels.valve(), wheels.speedo()).move(*flat(FW)), flat(FW)), ("wheel_rear", bag(wheels.rear(), wheels.tyre_rear(), wheels.valve()).move(*flat(RW)), flat(RW))]
def objects(parts): return [to_object(name, p, at=at) for name, p, at in parts]
