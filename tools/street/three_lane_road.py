"""Three lanes in a green city: a white and a double yellow edge line, black and white kerb stones, gutters with iron grates, a footpath, a green fence, and soil full of leaves."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
ROAD, KERB, L0, P1, R1, LONG = 5.10, 5.50, -7.4, 7.45, 8.7, 8.
road = lambda P: -.017 * np.abs(P[:, 0])
channel = lambda P: -.017 * ROAD - .005 - .055 * (np.abs(P[:, 0]) - ROAD)
Z = -.017 * ROAD - .005 - .055 * (KERB - ROAD) + .155  # top of the kerb
path = lambda P: Z + .012 * (P[:, 0] - KERB - .15)
soil_l = lambda P: Z - .012 + .03 * np.maximum(-P[:, 0] - KERB - .15, 0); soil_r = lambda P: path(np.array([(P1, 0.)]))[0] - .015 + .03 * (P[:, 0] - P1)
K = dict(wear=.38, show=.50, dust=.14, tar=("#373735", "#585754"), film="#454543", sizes=((.0140, .16), (.0098, .42), (.0068, .68), (.0045, .85)), seed=17)
def paint():
    lay("asphalt", **K); stripe("road_white", "#e0e0dc", .24, .0018, .45, **K); stripe("road_yellow", "#e2a71a", .24, .0018, .45, **K); cast("kerb_white", 1., 2., "#dcd9d0", flake=.34, scrape=.55, old=.75, seed=3); cast("kerb_black", 1., 2., "#2a2a2b", flake=.30, scrape=.5, old=.55, seed=5)
    cast("gutter", 1., 2., tones=("#6f6a60", "#a09a8d"), worn=.55, dirt=.60, seed=6); cast("mortar", 1., 1., tones=("#4b4740", "#6c665c"), worn=.1, dirt=.5, seed=7); cast("path", 2., 2., tones=("#79766c", "#a39f93"), worn=.50, dirt=.62, comb=.00045, stain="#474a3e", seed=8); surface("pit", .5, .5, lambda w: cement(w, ("#2b2824", "#45403a"), .1, .8, seed=9), 512 * SHARP / 4); metal("iron", "#4a4643", rust=.45, dirt=.55, metal=.6, seed=2); metal("fence_paint", "#1f5a3f", rust=.22, dirt=.30, seed=3)
    turf("verge", green=.12, dry=.8, stones=.30, seed=9, tones=("#5a3b24", "#97683f")); cut_skin(); earth(("#4e3320", "#9a6a40")); grass(rice.WILD); leaf_skins()
    a = traffic((-3.30, 0., 3.30), 2 * ROAD, LONG, 41, .10, .13); m, n = patches(18., LONG, .7, 45, 4), patches(18., LONG, .12, 46, 3); edge = lambda P, x, w: np.exp(-(np.abs(np.abs(P[:, 0]) - x) / w) ** 2)
    SHADE.update(asphalt=a, gutter=lambda P: np.clip(1 - .45 * ss(np.abs(P[:, 0]), KERB - .16, KERB) - .14 * m(P) - .08 * n(P), .3, 1)[:, None] * (1, .98, .94), path=lambda P: np.clip(.93 - .30 * edge(P, KERB + .15, .16) - .30 * edge(P, P1, .20) - .12 * m(P) - .05 * n(P), .3, 1)[:, None] * (.98, 1, .93))
def build():
    y = LONG / 2; d = Deck(box2(-ROAD, -y, ROAD, y), "asphalt", road, (M, M)); d.mark(line(-4.93, LONG, .16) + dashes(-1.65, LONG, 2., 2., .11) + dashes(1.65, LONG, 2., 2., .11), "road_white", (1., M)); d.mark(line(4.62, LONG, .10) + line(4.84, LONG, .10), "road_yellow", (1., M)); out = [d.build()]
    out += [gutter(-KERB - .01, -ROAD + .02, channel, LONG, seed=1), gutter(ROAD - .02, KERB + .01, channel, LONG, (-2.6, 1.4), at=KERB - .175, seed=2), kerb(-KERB, -1, -y, y, z=Z - .155, high=.155, seed=1), kerb(KERB, 1, -y, y, z=Z - .155, high=.155, seed=2)]
    ys = np.linspace(-y, y, 5); out += [slabs(np.array([KERB + .155, P1]), ys, "path", path, .012, .005, 3, .0016, off=2.), bed(KERB + .10, P1, -y, y, lambda P: path(P) - .020, "mortar", 1.)]
    out += [verge(L0, -KERB - .145, -y, y, soil_l, 1, tall=(.05, .16), dense=230, lump=.020), verge(P1 - .01, R1, -y, y, soil_r, 2, tall=(.05, .16), dense=230, lump=.020), railing(-6.45, -y, y, soil_l)]
    q = np.random.default_rng(6); n = pick(1500, 380, 60, 8); X = np.r_[q.uniform(L0 + .05, -KERB - .2, int(n * .56)), q.uniform(P1 + .02, R1 - .05, int(n * .38)), q.uniform(KERB + .2, P1, int(n * .05))]; F = np.c_[X, q.uniform(-y + .05, y - .05, len(X))]; out.append(fallen(np.c_[F, np.where(F[:, 0] < 0, soil_l(F) + .012, np.where(F[:, 0] > P1, soil_r(F) + .012, path(F)))], 4)); X = np.r_[q.uniform(KERB - .30, KERB - .02, pick(46, 24, 6, 2)), -q.uniform(KERB - .25, KERB - .02, pick(40, 20, 6, 2))]; F = np.c_[X, q.uniform(-y + .05, y - .05, len(X))]; out.append(fallen(np.c_[F, channel(F)], 5))
    return bag(*out, sides([(L0, -KERB - .15, soil_l, "soil_cut"), (-KERB - .15, -KERB, lambda P: 0 * P[:, 0] + Z - .254, "gutter"), (-KERB, -ROAD, channel, "road_cut"), (-ROAD, ROAD, road, "road_cut"), (ROAD, KERB, channel, "road_cut"), (KERB, KERB + .15, lambda P: 0 * P[:, 0] + Z - .254, "gutter"), (KERB + .15, P1, lambda P: path(P) - .006, "soil_cut"), (P1, R1, soil_r, "soil_cut")], LONG, -.55))
VIEWS, STAGE = ((8, 10, .8, 4., .3, 11.5), (28, 24)), lambda size, wh: horizon(size, wh, land=("#5c6a38", "#8a7a4c"), clouds=.62)
CLOSE = (-24, 26, 5.15, -2.4, 0, 1.7)
if __name__ == "__main__":
    from release import release
    release("three_lane_road", "street", "Three-lane city road (jalan kota tiga lajur)", paint, build, ((28, 24, .6, 0, -.1, 25), (0, 13, .6, 0, -.1, 24), (0, 40, .6, 0, -.1, 25), (-24, 26, 5.3, -2.2, 0, 2.8)), style="black and white kerb stones, gutters with iron grates, a footpath, a green fence")
