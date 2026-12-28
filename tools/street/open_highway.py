"""A worn highway through dry country: coarse asphalt with bright stones, a solid and a dashed white line, yellow edge lines, sand on both sides."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
HALF, EDGE, LONG, THICK = 4.9, 6.6, 8., .035
_l, _r = wander(LONG, 13, ((1.8, .10), (.35, .035), (.07, .010))), wander(LONG, 14, ((1.8, .10), (.35, .035), (.07, .010))); left, right = lambda y: -HALF + _l(y), lambda y: HALF + _r(y)
road = lambda P: -.016 * np.abs(P[:, 0])
bank = lambda P: -.016 * HALF - THICK - .055 * np.maximum(np.abs(P[:, 0]) - HALF, 0)
grown = lambda P: ss(np.abs(P[:, 0]), HALF + .45, HALF + 1.3)
K = dict(wear=.46, show=.92, dust=.12, gap=.0024, tar=("#302f2e", "#53514e"), film="#444340", light=1.16, sizes=((.0170, .22), (.0115, .42), (.0074, .68), (.0046, .87)), seed=9, polish=.22)
def paint():
    lay("asphalt", **K); stripe("road_white", "#dcdcd8", .46, .0018, .75, **K); stripe("road_yellow", "#d59a1a", .52, .0016, .70, **K); turf("verge", green=-.8, stones=.55, seed=6, tones=("#80643f", "#c4a473")); cut_skin(); earth(("#5a4128", "#a98556")); grass(rice.WILD); stone_tiles("gravel", ["#9a8a70", "#b3a288", "#857762", "#c4b59b", "#73675a", "#a58f6c"]); stone_tiles("crumb", ["#454340", "#57544f", "#3a3836", "#6b6862"], seed=6)
    a = traffic((-1.95, 1.95), 2 * HALF, LONG, 21, .16, .14); sand = patches(2 * HALF + 1, LONG, .8, 25, 4); SHADE.update(asphalt=lambda P: np.clip(a(P) * (1 + .10 * ss(np.abs(P[:, 0]) + .25 * sand(P), 3.7, 4.8))[:, None] * (1, .985, .955), 0, 1))
def build():
    y = LONG / 2; d = Deck(strip(left, right, LONG), "asphalt", road, (M, M), ends=(9., y)); d.mark(line(.13, LONG, .15) + dashes(-.13, LONG, 3., 5., .15), "road_white", (1., M)); d.mark(line(-3.85, LONG, .14) + line(3.85, LONG, .14), "road_yellow", (1., M)); out = [d.build(), crumbled(left, -1, road, bank, LONG, .06, seed=1, bits=360), crumbled(right, 1, road, bank, LONG, .06, seed=2, bits=360)]
    out += [verge(-EDGE, -HALF + .16, -y, y, bank, 1, tall=(.10, .34), dense=70, keep=grown, lump=.045), verge(HALF - .16, EDGE, -y, y, bank, 2, tall=(.10, .34), dense=70, keep=grown, lump=.045)]
    for x0, x1, s in ((-EDGE + .04, -HALF - .12, 1), (HALF + .12, EDGE - .04, 2)): G = scatter(2600, (x0, -y + .03, x1, y - .03), 10 + s); out.append(stones(np.c_[G, bank(G) + .018], sizes_of(len(G), .009, .075, s), "gravel", s))
    G = scatter(420, (-HALF, -y + .03, HALF, y - .03), 31, lambda P: ss(np.abs(P[:, 0]), 3.6, 4.9)); out.append(stones(np.c_[G, road(G)], sizes_of(len(G), .006, .020, 9), "gravel", 5, .15))
    return bag(*out, sides([(-EDGE, -HALF, bank, "soil_cut"), (-HALF, HALF, road, "road_cut"), (HALF, EDGE, bank, "soil_cut")], LONG, -.42))
VIEWS, STAGE = ((-9, 4.5, -.55, 3.2, .25, 8.5), (28, 24)), lambda size, wh: horizon(size, wh, land=("#8a7a4c", "#b39a68"), clouds=.60, sun=(68, 38), light=.38)
CLOSE = (-12, 25, .1, -.6, 0, 1.5)
if __name__ == "__main__":
    from release import release
    release("open_highway", "street", "Open highway (jalan lintas)", paint, build, ((28, 24, 0, 0, -.1, 21), (0, 13, 0, 0, -.1, 19), (0, 40, 0, 0, -.1, 21), (-22, 24, .1, -.6, 0, 2.8)), style="worn asphalt with bright stones, white and yellow lines, sand beside it")
