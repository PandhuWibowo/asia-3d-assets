"""Moulded plastic chair in one piece, as it comes out of the mould: a thin skin that runs from the seat over a round edge into the legs, thick rims around every opening, ribs below the seat, and a bent back with framed slots."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lib"))
from shapes import MATERIALS
from solid import *
from release import release
SEAT, WALL = .436, .0031
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def plan(s, x, z):
    """Half sizes and the middle of the chair at the height z: it gets wider towards the floor."""
    k = SEAT - z; front, rear, side = .212 + .055 * k, -.200 - .105 * k, .194 + .084 * k; return (front - rear) / 2, (front + rear) / 2, side
def outline(s, x, z, r=.042): half, mid, side = plan(s, x, z); p, q = np.abs(s - mid) - half + r, np.abs(x) - side + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r
def top(s, x, edge):
    """Height of the seat: hollow in the middle, lower in front, with a panel that lies a little deeper than its frame."""
    a, b = np.clip(np.abs(x) / .19, 0, 1), np.clip(np.abs(s - .004) / .20, 0, 1); return SEAT - .017 * (1 - a ** 2.4) * (1 - b ** 2.6) - .008 * step(s, .06, .21) - .0011 * step(edge, -.027, -.030)
def openings(s, x, z):
    """How far the place is from the arches between the legs; negative inside them."""
    half, mid, side = plan(s, x, z); leg = .043 + .033 * np.clip(z / .37, 0, 1.2) ** 1.8; w1, w2 = side - leg, half - leg; u, v = np.abs(x), np.abs(s - mid); arch = .366; return np.minimum(rim(u - w1, z - arch - .010 * np.sqrt(np.clip(1 - (u / .15) ** 2, 0, 1)), .034), rim(v - w2, z - arch - .010 * np.sqrt(np.clip(1 - (v / .15) ** 2, 0, 1)), .034))
def seat_and_legs(s, x, z):
    e = outline(s, x, z); f = top(s, x, e); o = openings(s, x, z); body = rim(e, z - f, .019); line = np.exp(-((o - .0145) / .0021) ** 2) * step(z, .425, .405); body = body + .0011 * line; wall = WALL + .0030 * step(o, .0075, .0045) * step(z, .41, .39) + .0022 * step(z, .012, .006); skin_ = rim(body, -(body + wall), .0012)
    ribs = np.minimum(np.abs(np.abs(x) - .066), np.abs(np.abs(s - .004) - .072)) - .0011; ribs = np.maximum(np.maximum(ribs, body + .0012), f - .0165 - z); skin_ = fillet(skin_, ribs, .0022); skin_ = np.minimum(skin_, np.maximum(body + .0010, z - .0032)); skin_ = rim(skin_, -o, .0021); hole = np.hypot(np.maximum(np.abs(s + .030) - .015, 0), np.minimum(np.abs(x), np.abs(np.abs(x) - .040))) - .0031; skin_ = rim(skin_, -np.maximum(hole, .38 - z), .0009); return rim(skin_, -z, .0010)
def sheet_(x, z):
    """Where the back runs, and half its width. Below the seat it goes on as the rear face of the hind legs, down to the floor."""
    w = .5 * (.398 + .050 * np.sin((z - .43) * 5)); u = np.clip(x / w, -1.1, 1.1); at = -.2035 - (z - .43) * .24 + .121 * u * u * np.clip(z - .40, 0, 1) + .009 * np.sin(np.clip((z - .45) / .38, 0, 1) * np.pi); low = step(z, .462, .412); return at * (1 - low) + (-.2006 - .105 * (SEAT - z)) * low, w * (1 - low) + (.1965 + .084 * (SEAT - z)) * low
def back(s, x, z):
    at, w = sheet_(x, z); q = (s - at) * .966; e = rim(np.abs(x) - w, z - .826 - .034 * np.cos(np.clip(np.abs(x) / .235, 0, 1) * np.pi / 2), .046); slots = 9.
    for c in (.127, .333): slots = np.minimum(slots, np.hypot(np.abs(x) - 2 * w * c, np.maximum(np.abs(z - .6275 + .010 * (c > .2)) - .100 + .012 * (c > .2), 0)) - .0142)
    d = rim(np.abs(q) - .0018, e, .0008); d = fillet(d, np.hypot(q, e + .0040) - .0046, .0040); d = rim(d, -slots, .0010); d = fillet(d, np.maximum(np.hypot(q, slots - .0022) - .0030, -slots), .0024); return rim(rim(d, -openings(s, x, z), .0021), -z, .0010)
def build():
    lo, hi = (-.33, -.245, -.001), (.250, .245, .872); chair = join(.0165, Field(seat_and_legs, lo, (.250, .245, .455)), Field(back, (-.33, -.245, lo[2]), (-.12, .245, hi[2]))); return [solid(chair, .0014, "plastic_red", 240000, 40, exact=True)]
release("plastic_chair", "furniture", "Plastic chair", lambda: MATERIALS.update(plastic_red=("#b3201f", 0, .38, {})), build, ((30, 14), (210, 14)))
