"""Mini tripod for the pocket camera REKALA Saku and its battery handle, of the same invented brand. Folded, its three legs close to a round grip.
Nodes: hub > leg_1, leg_2, leg_3. Each leg turns around its own pin: turned 64 degrees around its X axis it hangs straight down, and the tripod is folded.
    blender -b -P tools/products/camera_mini_tripod.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_mini_tripod"
R, LOW, WALL, LONG = 14.6, 12.8, 2.1, 86.   # radius of the folded grip at the top and at the bottom, thickness of a leg, and its length from the pin
PIN, OPEN, HIGH = 9.4, 64., 39.            # how far the pins are from the middle, how far a leg opens in degrees, and how high the pins stand
LUG = 12.5                                 # radius of the lugs that hold the pins
SPREAD = math.radians(59.1)                # half of the third of the circle that a leg fills
def radius(z): return (R + (LOW - R) * np.clip(-z / (LONG * .001), 0, 1)) * .001
def leg():
    """A leg as it hangs when the tripod is folded: the middle of the tripod is at s = 0, the pin at z = 0. Hollow, with ribs inside, a woven panel outside, and a rubber end."""
    fine = LEVEL[0] < 2; sides = [half((0, 0, 0), (-math.sin(SPREAD), x * math.cos(SPREAD), 0)) for x in (1, -1)]; top, end = mm(0, 0, 0), mm(0, 0, -LONG); full = rod(top, end, .001 * R, .001 * LOW)
    shell = within(.0007, cut(0, full, rod(top + (0, 0, .01), end - (0, 0, .01), .001 * (R - WALL + .2), .001 * (LOW - WALL - .2))), *sides, half(mm(0, 0, -4.6), (0, 0, 1)), half(mm(0, 0, -LONG + 7), (0, 0, -1)))
    if fine:
        shell = cut(.0002, shell, window(83, 56.6, -43.3, 1.0)); zig = mm([(-9.6 if i % 2 else 9.6, -13.5 - i * 10.7) for i in range(7)])
        ribs = [slab(bar(zig, .0006), .0084, .014, 0, "s"), *(slab(bar(mm([(-10, z), (10, z)]), .0006), .0084, .014, 0, "s") for z in (-13.5, -77.7))]; shell = join(.0006, shell, within(0, join(.0004, *ribs), full.grow(-.0010), *sides))
    knuckle = rod(mm(PIN, -4.7, 0), mm(PIN, 4.7, 0), .0037, edge=.0004); web = within(0, block(mm(PIN + .4, 0, -6.6), mm(3.2, 4.7, 6.2), .0008), full); body = solid_(join(.0009, shell, knuckle, web), .00042, "anodized_graphite", 26000)
    t = math.radians(OPEN); ground = half(mm(PIN - HIGH * math.sin(t), 0, -HIGH * math.cos(t)), (-math.sin(t), 0, -math.cos(t)))
    tip = within(.0003, within(.0011, rod(top, end, .001 * (R + .25), .001 * (LOW + .25)), *(half((0, 0, 0), (-math.sin(SPREAD), x * math.cos(SPREAD), 0)) for x in (1, -1)), half(mm(7.2, 0, 0), (-1, 0, 0)), half(mm(0, 0, -LONG + 8), (0, 0, 1))), ground)
    out = [body, solid_(tip, .00042, "grip_rubber", 5000), panel()]; return bag(*out).turn(-OPEN, (0, 1, 0), mm(PIN, 0, 0)).move(*mm(-PIN, 0, 0))
def window(wide, high, z, deep):
    """A shallow bed in the outside of a leg: so many degrees wide, so many millimetres high."""
    f = box_(math.radians(wide) * R, high, 1.2); return Field(lambda s, x, h: np.maximum(f(np.arctan2(x, s) * R * .001, h - z * .001), radius(h) - deep * .001 - np.hypot(s, x)), mm(0, -R, z - high / 2), mm(R + 1, R, z + high / 2))
def panel():
    wide, low, high = math.radians(82), -71.3, -15.3; N, M = 10, 27
    def put(u, v, h): f = (u / N - .5) * wide; z = (low + v / M * (high - low)) * .001; r = radius(z) - .00052 + h * .00046; return np.stack([r * np.cos(f), r * np.sin(f), z], -1)
    P = bamboo(N, M, put) if LEVEL[0] < 2 else quads(put(*np.meshgrid(np.linspace(0, N, pick(9, 9, 7, 4)), np.array((0., M)), indexing="ij"), .6))[0]; c = P.mean(1); P = P if (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * c * (1, 1, 0)).sum() > 0 else P[:, ::-1]; return Piece(P, "grip_rubber", smooth=70)
def hub():
    """The head: between three lugs the legs hang on steel pins; on top a rubber plate and the stud."""
    fine = LEVEL[0] < 2; ways = (60, 180, 300); lugs = rod(mm(0, 0, -4), mm(0, 0, 5), .001 * LUG, edge=.0007)
    if fine: lugs = cut(.0003, lugs, *(block(mm(14.6, 0, -2), mm(10, 5.05, 6.05), .0003).to((0, 0, 0), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)) for a in map(math.radians, ways)))
    out = [solid_(lugs, .00040, "anodized_graphite", 11000), *(pin().turn(a, (0, 0, 1)) for a in ways)]
    up = lambda line, mat, n=72, e=.1: on(lathe(line, mat, n, e), TOP, 0, 0, 0); out += [up([(R - 3.4, 4.0), (R - .9, 4.0), (R, 4.9), (R, 5.9), (R - .32, 6.1), (R - .32, 6.5), (R, 6.7), (R, 12.7)] if fine else [(R - 3.4, 4.0), (R - .7, 4.0), (R, 4.7), (R, 12.7)], "anodized_graphite", 96), up([(R, 12.7), (R + .22, 12.8), (R + .22, 13.8), (R, 13.9)], "steel_bright", 96, .05), up([(R, 13.9), (R, 15.7), (R - .9, 16.6), (R - 2, 16.6)], "anodized_graphite", 96)]
    ribs = [q for i in range(5) for q in ((12.4 - i * 1.5, 17.25), (12.0 - i * 1.5, 17.0), (11.3 - i * 1.5, 17.0), (10.9 - i * 1.5, 17.25))] if fine else [(5, 17.25)]
    out += [up([(13.2, 16.4), (13.2, 17.05), (12.9, 17.25), *ribs, (4.9, 17.25)], "grip_rubber"), up([(4.9, 16.6), (4.9, 17.3), (4.6, 17.5), (3.4, 17.5), (3.3, 16.6)], "ring_teal", 48), on(stud(16.2, 21.7), TOP, 0, 0, 0)]
    if fine: out += [bent(bag(mark(4.4).move(*mm(-7.6, 0, 0)), letters("REKALA", 2.3, track=1.3, thick=.12).move(*mm(2.6, 0, 0))), R).move(*mm(0, 0, 9.2)), screw(mm(0, 0, -4), (0, 0, -1), .0062, .0012, "steel_bright", .5, .6, "dome")]
    return bag(*out).move(*mm(0, 0, HIGH))
def pin():
    """Both ends of the pin of a leg. They follow the round of the lugs and stand out by a hair."""
    n = seg(28, 8); t = np.linspace(0, 2 * np.pi, n + 1); out = []
    for side in (-1, 1):
        g = np.stack([np.stack([PIN + r * np.cos(t), side * (np.sqrt(LUG ** 2 - (PIN + r * np.cos(t)) ** 2) + up), r * np.sin(t)], -1) for r, up in ((0, .16), (.7, .16), (1.3, .14), (1.5, .02), (1.5, -.5))]) * .001; P = quads(g)[0]; out.append(Piece(P if (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1] * side).sum() > 0 else P[:, ::-1], "steel_bright", smooth=50))
    return bag(*out)
def build(): one = leg(); return [("hub", None, hub(), (0, 0, 0)), *((f"leg_{i + 1}", "hub", one, (PIN * math.cos(math.radians(a)), PIN * math.sin(math.radians(a)), HIGH), a) for i, a in enumerate((-60, 60, 180)))]
VIEWS_ = ((-24, 22), (28, 48), (180, 12), (75, 8))
if __name__ == "__main__": release(NAME, "Mini tripod for a pocket camera", "three folding legs that close to a round grip, woven panels, steel pins", build, VIEWS_)
