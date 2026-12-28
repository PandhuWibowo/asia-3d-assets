"""A road along the bay: a yellow and two white lines, granite slabs of many sizes in front, and a long concrete planter with a trimmed hedge behind."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
PAVE, A, B, C, LONG = -6.65, -4.25, 4.1, 5.30, 8.  # the slabs begin, the asphalt begins, the planter begins and ends
road = lambda P: -.014 * np.abs(P[:, 0])
walk = lambda P: -.014 * 4.25 + .012 + .010 * (A - P[:, 0])
ZB = -.014 * B; WALL, SOIL, GREEN = .46, .38, .30
K = dict(wear=.60, show=.78, dust=.12, gap=.0019, tar=("#3b3a39", "#605e5a"), film="#4b4a47", light=1.12, sizes=((.0150, .22), (.0105, .46), (.0070, .70), (.0045, .86)), seed=23)
_e = np.cumsum([.9, 1.2, 1., 1.3, .9, 1.2, 1.5]) - LONG / 2; _e = np.r_[-LONG / 2, _e[:-1], LONG / 2]
CELLS = [(A - .40, A, _e[i], _e[i + 1]) for i in range(7)] + ashlar(PAVE, A - .40, -LONG / 2, LONG / 2, .4, seed=5)
def paint():
    lay("asphalt", **K); stripe("road_white", "#e4e4e0", .22, .0018, .4, **K); stripe("road_yellow", "#efb70c", .16, .0020, .35, **K); surface("granite", 2., 2., granite); cast("mortar", 1., 1., tones=("#45423c", "#625d54"), worn=.1, dirt=.5, seed=7); cast("planter", 2., 2., tones=("#b9b5ab", "#d6d2c8"), worn=.12, dirt=.34, stain="#7c776b", pore=.8, seed=11); hedge_skins(); turf("verge", green=-.8, stones=.2, seed=4, tones=("#3a2c1e", "#6b543c")); cut_skin(); earth(); leaf_skins(("#8f7a3a", "#a8934c", "#7a6230", "#6d8a35"))
    a = traffic((-1.95, 2.0), 9., LONG, 51, .09, .10); m = patches(14., LONG, .8, 55, 4); SHADE.update(asphalt=a, granite=each(CELLS, .17, 3), planter=lambda P: np.clip(1 - .30 * ss(P[:, 2], ZB + .13, ZB) - .16 * ss(P[:, 2], ZB + WALL - .13, ZB + WALL) * ss(m(P), -.3, .9), .3, 1)[:, None] * (1, .99, .96), verge=lambda P: np.full((len(P), 3), .7))
def wall(x, way, seed):
    """One side of the planter, cast in pieces of two metres: a sloping face, rounded edges, and a level top."""
    r = .022; arc = np.linspace(0, np.pi / 2, pick(8, 4, 2, 2)); lean = .045; foot = np.linspace(-.04, WALL - r, pick(16, 4, 2, 2)); front = np.stack([lean * np.clip(foot / WALL, 0, 1), foot], 1); P = np.r_[front, np.stack([lean + r - r * np.cos(arc), WALL - r + r * np.sin(arc)], 1)[1:], np.stack([.20 - r + r * np.sin(arc), WALL - r + r * np.cos(arc)], 1), [(.20, -.04)]]; P = P * (way, 1) + (x, ZB); P = P if way > 0 else P[::-1]; g = .005; return bag(*(swept(P, (-LONG / 2 + i * 2 + g / 2 * (i > 0), -LONG / 2 + (i + 1) * 2 - g / 2 * (i < 3)), "planter", seed + i, bevel=.006, uneven=.0009, off=i * .37, chips_=2) for i in range(4)))
def build():
    y = LONG / 2; d = Deck(box2(A + .005, -y, B, y), "asphalt", road, (M, M), ends=(9., y)); d.mark(line(-3.72, LONG, .17), "road_yellow", (1., M)); d.mark([[box2(.55, -2.6, .68, 2.6)]] + line(3.45, LONG, .11), "road_white", (1., M)); out = [d.build(), paving(CELLS, "granite", walk, .010, seed=2), bed(PAVE, A + .02, -y, y, lambda P: walk(P) - .009, "mortar", 1.), wall(B, 1, 10), wall(C, -1, 20)]
    top = lambda P: 0 * P[:, 0] + ZB + SOIL; out += [bed(B + .19, C - .19, -y, y, top, "verge", 2.), hedge(B + .20, C - .20, -y, y, ZB + SOIL, GREEN, 3)]
    q = np.random.default_rng(8); n = pick(34, 18, 5, 2); X = np.r_[q.uniform(B - .5, B - .03, n), q.uniform(PAVE + .1, A - .1, n // 2)]; F = np.c_[X, q.uniform(-y + .05, y - .05, len(X))]; out.append(fallen(np.c_[F, np.where(F[:, 0] > 0, road(F), walk(F) + .001)], 5, (.022, .05)))
    flat = lambda z: (lambda P: 0 * P[:, 0] + z); return bag(*out, sides([(PAVE, A, lambda P: walk(P) - .006, "soil_cut"), (A, B, road, "road_cut"), (B, B + .20, flat(ZB - .04), "road_cut"), (B + .20, C - .20, flat(ZB + SOIL), "soil_cut"), (C - .20, C, flat(ZB - .04), "road_cut")], LONG, -.45))
VIEWS, STAGE = ((58, 9, -.4, .6, .35, 8.6), (28, 24)), lambda size, wh: horizon(size, wh, sea=True, drop=2.5, land=("#3f6474", "#547f8e"), left=("#a9a69e", "#bdbab2"), clouds=.50, light=.38)
CLOSE = (-30, 28, -4.05, -.8, 0, 1.6)
if __name__ == "__main__":
    from release import release
    release("waterfront_road", "street", "Waterfront road (jalan tepi teluk)", paint, build, ((28, 24, -.6, 0, 0, 18), (40, 14, -.6, 0, .1, 16), (0, 42, -.6, 0, 0, 19), (-30, 26, -3.9, -.6, 0, 2.8)), style="granite slabs of many sizes, a concrete planter with a trimmed hedge")
