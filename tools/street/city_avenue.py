"""An avenue in a garden city: three lanes with their names and arrows painted on the road, yellow and black kerb stones, a low planting on the left, a mown lawn and a white guard rail on the right."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
from broken_road import box
KERB, L0, R1, LONG = 5.50, -7.45, 7.25, 24.
road = lambda P: -.015 * np.abs(P[:, 0])
Z = -.015 * KERB + .150  # top of the kerb
left = lambda P: Z - .030 + .05 * np.sin(np.clip((-P[:, 0] - KERB - .15) / 2.25, 0, 1) * np.pi)
right = lambda P: Z - .020 + .035 * np.maximum(P[:, 0] - KERB - .15, 0)
K = dict(wear=.34, show=.42, dust=.20, tar=("#434240", "#66635d"), film="#53514e", light=1.05, sizes=((.0130, .16), (.0092, .42), (.0064, .68), (.0043, .85)), seed=61)
JOINTS = (-10.4, -2.3, 7.1)
def paint():
    lay("asphalt", **K); stripe("road_white", "#e6e6e2", .20, .0020, .35, **K); stripe("road_yellow", "#e8b21e", .20, .0018, .40, **K); cast("kerb_yellow", 1., 2., "#e3ad14", flake=.36, scrape=.55, old=.7, seed=3); cast("kerb_black", 1., 2., "#262627", flake=.30, scrape=.5, old=.55, seed=5); cast("mortar", 1., 1., tones=("#4b4740", "#6c665c"), worn=.1, dirt=.5, seed=7)
    metal("rail_white", "#dedfdc", rust=.12, dirt=.34, seed=4); hedge_skins(("#4c6f22", "#6d8f34", "#86a548", "#a3813c"), ("#2a3d14", "#3e5a1f", "#56762c", "#6f8a3a"), .05); turf("verge", green=1.35, dry=.16, stones=0., seed=12); surface("tar", .5, 2., lambda w: asphalt(w, .02, .05, .05, tar=("#1d1d1e", "#2c2b2b"), film="#232323", seed=9), 1024 * SHARP / 4); cut_skin(); earth(("#4e3723", "#8f6c46")); grass(); leaf_skins(("#8f6a2c", "#a8934c", "#7a5a2c", "#6d8a35"))
    a = traffic((-3.45, 0., 3.45), 2 * KERB, LONG, 71, .10, .14); m, n = patches(18., LONG, 1.1, 75, 4), patches(18., LONG, .16, 76, 3); near = lambda P: ss(np.abs(P[:, 0]), KERB - .55, KERB)
    SHADE.update(asphalt=lambda P: a(P) * np.clip(1 - .16 * ss(m(P), .1, 1.1) - .20 * near(P) - .04 * n(P), .3, 1)[:, None] * (1, .995, .985), verge=lambda P: np.clip(.92 - .16 * m(P) - .07 * n(P), .3, 1)[:, None] * np.ones(3))
def rail(x, y0, y1, height, step=2., high=.78):
    """A guard rail of three round pipes on square posts."""
    n = round((y1 - y0) / step); y = y0 + (np.arange(n) + .5) * step; z = float(height(np.array([(x, 0.)]))[0]); out = [box((x + .055, v, z - .10), (.075, .075, high + .12), 0, "rail_white", .004) for v in y] + [box((x + .055, v, z - .012), (.17, .17, .022), 0, "rail_white", .003) for v in y]; h = np.array((.24, .47, .70)); E = np.array([[(x, y0, z + k), (x, y1, z + k)] for k in h]); cut = pick(24, 6, 1, 1); E = np.concatenate([np.linspace(E[:, 0], E[:, 1], cut + 1)[:-1].reshape(-1, 1, 3), np.linspace(E[:, 0], E[:, 1], cut + 1)[1:].reshape(-1, 1, 3)], 1); return bag(*out, bars_(E, .030, "rail_white", 12))
def build():
    y = LONG / 2; d = Deck(box2(-KERB - .01, -y, KERB + .01, y), "asphalt", road, (M, M), pick(.16, .4, 1., 3.), (KERB + .01, y)); d.mark(dashes(-1.72, LONG, 2., 4., .11) + dashes(1.72, LONG, 2., 4., .11), "road_white", (1., M)); d.mark(line(-5.16, LONG, .10) + line(-4.93, LONG, .10), "road_yellow", (1., M))
    d.mark(words("PASAR", (-3.32, 2.2), 2.3, 2.35) + words("KOTA", (0., -1.2), 2.3, 2.15) + words("KOTA", (3.42, 2.2), 2.3, 2.15) + arrow((-3.32, -8.3), 4.2, "left") + arrow((0., -8.3), 4.2, "straight") + arrow((3.42, -8.3), 4.2, "straight right"), "road_white", (1., M))
    q = np.random.default_rng(4); t = np.linspace(-KERB - .01, KERB + .01, 90); [d.mark([[np.r_[np.c_[t, v + .010 + w], np.c_[t, v - .010 + w][::-1]]]], "tar", (.5, 2.), .0007, .0016) for v in JOINTS for w in [soft_(q, 90) * .012]]; out = [d.build()]
    out += [kerb(-KERB, -1, -y, y, ("kerb_yellow", "kerb_black"), z=Z - .150, high=.150, seed=1), kerb(KERB, 1, -y, y, ("kerb_yellow", "kerb_black"), z=Z - .150, high=.150, seed=2)]
    out += [verge(L0, -KERB - .145, -y, y, left, 1, tall=(.03, .06), dense=620, lump=.014, keep=lambda P: (P[:, 0] < -6.95) * 1., bend=1, step=.10), verge(KERB + .145, R1, -y, y, right, 2, tall=(.028, .055), dense=1150, lump=.012, bend=1, step=.09), rail(6.25, -y, y, right)]
    grow = lambda v: 1 + .16 * np.sin(v / LONG * 2 * np.pi * 3 + 1) + .10 * np.sin(v / LONG * 2 * np.pi * 7 + 2); out += [hedge(-6.95, -KERB - .22, -y, y, lambda P: left(P) - .02, .40, 5, 560, .055, (.050, .085), shape=grow, thin=.05)]
    n = pick(260, 110, 24, 6); X = np.r_[q.uniform(KERB + .2, R1 - .05, int(n * .5)), q.uniform(KERB - .45, KERB - .03, int(n * .25)), -q.uniform(KERB - .45, KERB - .03, int(n * .25))]; F = np.c_[X, q.uniform(-y + .05, y - .05, len(X))]; out.append(fallen(np.c_[F, np.where(F[:, 0] > KERB, right(F) + .035, road(F))], 4, (.03, .065)))
    flat = lambda P: 0 * P[:, 0] + Z - .249; return bag(*out, sides([(L0, -KERB - .15, left, "soil_cut"), (-KERB - .15, -KERB, flat, "road_cut"), (-KERB, KERB, road, "road_cut"), (KERB, KERB + .15, flat, "road_cut"), (KERB + .15, R1, right, "soil_cut")], LONG, -.55))
def soft_(q, n): a = np.convolve(q.normal(0, 1, n + 20), np.ones(9) / 9, "same")[10:-10]; return a / (np.abs(a).max() + 1e-9)
VIEWS, STAGE = ((-9, 15, .6, 0, .2, 13.5), (28, 24)), lambda size, wh: horizon(size, wh, far=16, step=24., land=("#4d6b2c", "#6f8a42"), clouds=.66)
CLOSE = (20, 24, 3.2, -6., 0, 4.6)
if __name__ == "__main__":
    from release import release
    release("city_avenue", "street", "City avenue with lane names (jalan protokol)", paint, build, ((24, 26, 0, 0, 0, 40), (0, 22, 0, 0, 0, 38), (0, 48, 0, 0, 0, 42), (16, 24, 2.2, -4., 0, 9)), style="yellow and black kerb stones, lane names, arrows, a guard rail, and a planted edge")
