"""A narrow village road with fresh asphalt: white edge lines painted by hand, patches of dust, a gravel edge, and low weeds."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
HALF, EDGE, LONG, THICK = 1.95, 3.6, 8., .055
_l, _r = wander(LONG, 3), wander(LONG, 4); left, right = lambda y: -HALF + _l(y), lambda y: HALF + _r(y)
road = lambda P: -.014 * np.abs(P[:, 0])
bank = lambda P: -.014 * HALF - THICK - .045 * np.maximum(np.abs(P[:, 0]) - HALF, 0) + .02 * ss(np.abs(P[:, 0]), HALF + .5, HALF + 1.)
green = lambda P: ss(P[:, 0], -HALF - .38, -HALF - .85) + ss(P[:, 0], HALF + .22, HALF + .60)
K = dict(wear=.42, show=.50, dust=.22, tar=("#3b3936", "#5f5c57"), film="#514e49", light=1.2, sizes=((.0130, .24), (.0092, .50), (.0066, .72), (.0045, .86)), seed=5)
def hand(x, seed):
    """An edge line, painted piece by piece: every new piece starts a little beside the old one."""
    q = np.random.default_rng(seed); cuts = np.r_[-LONG / 2, np.cumsum(q.uniform(1.6, 2.4, 4)) - LONG / 2 - .6]; cuts = np.r_[cuts[cuts < LONG / 2 - .7], LONG / 2]; off = q.uniform(-.016, .016, len(cuts) - 1); off[-1] = off[0]; w = q.uniform(.118, .134, len(off)); w[-1] = w[0]; n = len(off); return [[box2(x + off[i] - w[i] / 2, cuts[i] + (.004 if i else 0), x + off[i] + w[i] / 2, cuts[i + 1] - (.004 if i < n - 1 else 0))] for i in range(n)]
def paint():
    lay("asphalt", **K); stripe("road_white", "#e6e3da", .13, .0022, .30, **K); turf("verge", green=-.6, stones=.75, seed=4, tones=("#5a4d3d", "#9a8b74")); cut_skin(); earth(); grass(); weed_skin(); leaf_skins(("#a8743c", "#c08d4a", "#8c5e33", "#cda960")); stone_tiles("gravel", ["#8d877c", "#a39c8f", "#77716a", "#b3aa9a", "#6a655e", "#968a78"]); stone_tiles("crumb", ["#34322f", "#454340", "#2b2a28", "#54514c"], seed=6)
    SHADE.update(asphalt=dusty((.57, .56, .545), .55, 11, .60, 2 * HALF + 1, LONG)); SHADE["crumb"] = lambda P: np.full((len(P), 3), .8)
def build():
    y = LONG / 2; d = Deck(strip(left, right, LONG), "asphalt", road, (M, M), ends=(9., y)); d.mark(hand(-HALF + .20, 1) + hand(HALF - .20, 2), "road_white", (1., M), rough=.0016, slow=.0030); out = [d.build(), crumbled(left, -1, road, bank, LONG, .075, seed=1), crumbled(right, 1, road, bank, LONG, .06, seed=2)]
    out += [verge(-EDGE, -HALF + .10, -y, y, bank, 1, tall=(.05, .13), dense=330, keep=green, lump=.024), verge(HALF - .10, EDGE, -y, y, bank, 2, tall=(.05, .15), dense=420, keep=green, lump=.024)]
    z = lambda P, h=0.: np.c_[P, bank(P) + h]
    for x0, x1, s in ((-EDGE + .04, -HALF - .04, 1), (HALF + .04, EDGE - .04, 2)):
        near = lambda P: np.clip(1.15 - green(P), .06, 1) * ss(np.abs(P[:, 0]), HALF, HALF + .10); G = scatter(3600, (x0, -y + .03, x1, y - .03), 10 + s, near); out.append(stones(z(G, .006), sizes_of(len(G), .008, .045, s), "gravel", s)); W = scatter(2600, (x0, -y + .05, x1, y - .05), 20 + s, lambda P: np.clip(green(P) * 1.1 - .05, 0, 1)); out.append(weeds(z(W, .010), 30 + s))
        edge = left if s == 1 else right; q = np.random.default_rng(40 + s); C = q.uniform(-y + .02, y - .02, pick(900, 160, 30, 6)); w = np.abs(q.normal(0, .075, len(C))) + .03; C = np.c_[edge(C) + (-1 if s == 1 else 1) * w, C]; out.append(stones(z(C, .004), sizes_of(len(C), .006, .024, 50 + s), "crumb", 3 + s))
    q = np.random.default_rng(8); L = np.stack([q.uniform(-HALF, HALF, pick(26, 14, 5, 2)), q.uniform(-y + .1, y - .1, pick(26, 14, 5, 2))], 1); out.append(fallen(np.c_[L, road(L)], 5, (.03, .075)))
    return bag(*out, sides([(-EDGE, -HALF, bank, "soil_cut"), (-HALF, HALF, road, "road_cut"), (HALF, EDGE, bank, "soil_cut")], LONG, -.40))
VIEWS, STAGE = ((-4, 6, -.25, 2.6, .2, 7.5), (28, 24)), horizon
CLOSE = (-16, 26, -1.75, -.6, 0, 1.5)
if __name__ == "__main__":
    from release import release
    release("country_road", "street", "Country road (jalan desa)", paint, build, ((28, 24, 0, 0, -.1, 14), (0, 13, 0, 0, -.1, 13), (0, 40, 0, 0, -.1, 14), (-22, 24, -1.7, -.6, 0, 2.6)), style="fresh asphalt, white edge lines painted by hand, gravel and low weeds beside it")
