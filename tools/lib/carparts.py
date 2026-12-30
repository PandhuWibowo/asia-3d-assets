"""Spare parts of the angkot, the pickup, and the buses, each one an asset of its own. Shapes: roadwheel.py; pose, levels of detail, and photos: make() in downhill/spares.py.
`mounts` in info.json says where a part sits on the vehicle: position and rotation (x, y, z, w) along the axes of the GLB."""
import numpy as np
from downhill import spares
import roadwheel as W
OUT, UP = (0, 1, 0), (0, 0, 1)  # the outside of a wheel looks at the camera
TURN = np.diag([-1., -1., 1.])  # a wheel of the left side, turned for the right one
def corners(vehicle, wide, front, rear, R):
    """The places of the wheels: half the distance between them across, how far forward of the middle the axles are (or None), and their height."""
    return [(f"{side}_{end}", np.eye(3) if side == "left" else TURN, np.array((s, wide * (1 if side == "left" else -1), R)), vehicle) for end, s in (("front", front), ("rear", rear)) if s is not None for side in ("left", "right")]
ANGKOT = corners("angkot", .636, 1.23, -1.17, .282)
FRONT, REAR = [[m for v, f, r in (("intercity_bus", 3.35, -2.75), ("city_bus", 3.2, -2.9)) for m in corners(v, 1.06, *((f, None) if end == "front" else (None, r)), .5)] for end in ("front", "rear")]
spares.INSIDE.update(angkot_tyre=["angkot_wheel"], bus_tyre=["bus_wheel_front", "bus_wheel_rear"])
WHEEL = [(28, 12), (62, 14), (0, 4), (205, 16)]
CARPARTS = {
    "angkot_wheel": ("Angkot wheel", "Pressed steel wheel, 13 inch, with a van tyre, invented make", W.angkot_wheel, UP, OUT, False, ANGKOT, WHEEL),
    "angkot_tyre": ("Angkot tyre", "Van tyre, 165 R13, invented make", W.angkot_tyre, UP, OUT, False, ANGKOT, WHEEL),
    "bus_wheel_front": ("Bus front wheel", "Steel wheel, 22.5 inch, with a tubeless tyre, invented make", W.bus_wheel_front, UP, OUT, False, FRONT, WHEEL),
    "bus_wheel_rear": ("Bus rear wheels", "Two steel wheels side by side, 22.5 inch, invented make", W.bus_wheel_rear, UP, OUT, False, REAR, WHEEL),
    "bus_tyre": ("Bus tyre", "Tubeless tyre, 275/70 R22.5, invented make", W.bus_tyre, UP, OUT, False, FRONT, WHEEL),
}
def make(name): spares.make(name, CARPARTS)
