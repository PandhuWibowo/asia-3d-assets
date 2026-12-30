"""The shape of the electric SUV as one formula, and the outlines of what is cut out of it. The car (vehicles/electric_suv.py) and its spare parts (cardoor.py) share it, so that a door fits its opening.
s = forward, x = left, z = up, in metres."""
import numpy as np
SF, SR, R = 1.35, -1.27, .358  # the axles, and how high they lie
def step(a, lo, hi): return np.clip((a - lo) / (hi - lo), 0, None)
def outer(a, b, r): return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))  # both, with a rounded edge
def either(a, b, r): return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))  # one or the other, with a hollow corner
def roof(s, x): return 1.612 - .040 * step(s, -.35, .45) ** 2 - .050 * step(-s, .35, 1.85) ** 2 - .035 * (x / .6) ** 2
def body(s, x, z):
    """Negative inside the car."""
    x = np.abs(x); W = .912 - .030 * np.minimum(step(-z, -.45, -.20), 1.2) ** 2 - .024 * np.minimum(step(z, .78, 1.03), 1.3) ** 2
    W = W - .011 * np.exp(-((z - .50) / .10) ** 2) * np.exp(-(((s - .04) / .80) ** 4)) - .035 * np.minimum(step(s, 1.35, 2.15), 1.3) ** 2 - .045 * np.minimum(step(-s, 1.2, 2.1), 1.3) ** 2
    for c in (SF, SR): W = W + .013 * np.exp(-((np.hypot(s - c, z - R) - .435) / .055) ** 2)
    front = s - (2.185 - .085 * (x / .9) ** 2 - .045 * np.minimum(step(z, .62, .97), 1.3) ** 2 - .10 * np.minimum(step(-z, -.36, -.16), 1) ** 2)
    rear = -s - (2.195 - .075 * (x / .9) ** 2 - .045 * np.minimum(step(z, .88, 1.07), 1.4) ** 2 - .10 * np.minimum(step(-z, -.42, -.20), 1) ** 2)
    t = np.clip((s - .95) / 1.15, 0, 1); k = np.clip((s - .70) / .25, 0, 1); k = k * k * (3 - 2 * k)
    top = z - ((1.064 - .068 * t ** 1.6 - .012 * t ** 6) * k + (1.025 + .035 * np.clip((.9 - s) / 3, 0, 1)) * (1 - k) - .026 * (x / .85) ** 2 + .009 * np.exp(-((x - .72) / .07) ** 2) * k)
    low = outer(outer(outer(outer(x - W, front, .20), rear, .17), top, .045), .20 - z, .04)
    Wg = .862 - .30 * (z - 1.02) - .10 * np.clip(z - 1.02, 0, 1) ** 2 - .035 * np.minimum(step(-s, .6, 2.0), 1.2) ** 2 - .030 * np.minimum(step(s, .2, 1.0), 1.2) ** 2
    glass = .576 * s + .817 * z - 1.428 + .070 * (x / .7) ** 2; back = -.837 * s + .547 * z - 2.344 + .045 * (x / .7) ** 2
    high = np.maximum(outer(outer(outer(x - Wg, glass, .055), back, .05), z - roof(s, x), .07), .95 - z); return either(low, high, .018)
GLASS = dict(front=[(.650, 1.066), (.243, 1.394), (.118, 1.488), (.020, 1.522), (-.128, 1.532), (-.142, 1.066)], rear=[(-.238, 1.066), (-.232, 1.533), (-.80, 1.530), (-.955, 1.505), (-1.050, 1.300), (-1.075, 1.069)], back=[(-1.150, 1.071), (-1.120, 1.300), (-1.035, 1.517), (-1.49, 1.500), (-1.575, 1.466), (-1.900, 1.100), (-1.875, 1.078)])
DOORS = dict(front=([(.752, 1.040), (.268, 1.425), (.150, 1.516), (.030, 1.546), (-.182, 1.556), (-.196, 1.03), (-.196, .335), (.775, .335), (.800, .420), (.806, .85), (.792, .97)], (.80, .858)), rear=([(-.204, 1.03), (-.190, 1.556), (-.82, 1.553), (-1.010, 1.533), (-1.095, 1.300), (-1.112, 1.03), (-1.105, .955), (-1.005, .840), (-.865, .690), (-.795, .520), (-.770, .335), (-.204, .335)], (-.215, .858)))
