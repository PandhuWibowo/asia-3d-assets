"""Motorway lanes with fine grooves along the road, so that rain runs off: saw cuts across them, a dashed and a solid line, a brown shoulder, dry grass, and white marker posts."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
# from left to right: grass, narrow shoulder, two lanes with grooves, wide shoulder, grass
A, B, C, D, E, F, LONG = -6.7, -5.3, -4.5, 2.9, 5.3, 6.9, 8.
road = lambda P: -.016 * (P[:, 0] + 1.)
bank = lambda P: road(P) - .03 * np.maximum(ss(P[:, 0], E, E + .3), ss(-P[:, 0], -B, -B + .3)) - .05 * np.maximum(np.maximum(P[:, 0] - E, B - P[:, 0]), 0)
K = dict(wear=.55, show=.62, dust=.26, tar=("#4a4845", "#6d6963"), film="#5a5753", sizes=((.0150, .16), (.0100, .40), (.0068, .66), (.0045, .84)), seed=12)
SIDE = dict(wear=.50, show=.6, dust=.55, tar=("#4f483e", "#786d5e"), film="#645b4f", seed=15)
def paint():
    lay("asphalt", groove=(.019, .0036, .0045), **K); lay("shoulder", **SIDE); stripe("road_white", "#e2e2de", .22, .0018, .45, **K); surface("tar_seal", .5, 2., lambda w: asphalt(w, wear=0, show=0, dust=.06, tar=("#131211", "#242220"), film="#1b1a19", sizes=(), seed=3)); turf("verge", green=.70, dry=.95, seed=7, tones=("#5f4c35", "#93795a"), thatch=("#77713a", "#a89a58", "#c2ab74")); cut_skin(); earth(); grass(rice.RIPE); cast("post_white", .5, 1.2, "#e4e2da", flake=.10, scrape=.05, seed=4); surface("reflector", .1, .2, lambda w: (np.ones((*w.X.shape, 3), F32) * hexa("#d98a1c"), (.0006 * np.maximum(np.sin(w.X * 1570), np.sin(w.Y * 1570))).astype(F32), 0 * w.X + .18, 0 * w.X + 1)); surface("post_black", .25, .5, lambda w: (hexa("#1d1d1f") * (1 + .10 * w.noise(.01, 3, 3))[..., None], .0002 * w.noise(.01, 4, 3), .55 + 0 * w.X, 1 + 0 * w.X))
    t = traffic((-2.65, 1.05), 14., LONG, 31, .12, .16); SHADE.update(asphalt=t, shoulder=lambda P: (.86 + .10 * patches(14., LONG, 1.2, 35)(P))[:, None] * np.ones(3))
def post(x, y):
    """A marker post: rounded in front, a black band, and a reflector."""
    z = float(bank(np.array([(x, y)]))[0]); w, t, h = .115, .045, 1.02; a = np.linspace(-np.pi / 2, np.pi / 2, pick(14, 7, 3, 2)); g = np.r_[np.c_[np.sin(a) * w / 2, -np.cos(a) * t], [(w / 2, .012), (-w / 2, .012)]]; n = len(g); hs = np.array([-.06, h - .30, h - .14, h - .035, h]); out = []; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[g, g[:1]], axis=0), axis=1))]
    ring_ = lambda k, z_: np.c_[g * k + (x, y), np.full(n, z + z_)]
    for i, (a0, a1, mat) in enumerate(((-.06, h - .30, "post_white"), (h - .30, h - .14, "post_black"), (h - .14, h - .02, "post_white"))): V = np.r_[np.c_[np.r_[g, g[:1]] + (x, y), np.full(n + 1, z + a0)], np.c_[np.r_[g, g[:1]] + (x, y), np.full(n + 1, z + a1)]]; k = np.arange(n); out.append(piece(V, np.r_[np.c_[k, k + 1, k + n + 2], np.c_[k, k + n + 2, k + n + 1]], mat, None, np.c_[np.r_[l, l] / .5, V[:, 2] / 1.2], 50))
    c = np.array([(x, y - .010, z + h - .004)]); top, k = ring_(1, h - .02), np.arange(n); low = ring_(.86, h - .004); out += [piece(np.r_[top, low], np.r_[np.c_[k, (k + 1) % n, (k + 1) % n + n], np.c_[k, (k + 1) % n + n, k + n]], "post_white", None, np.r_[top, low][:, :2] / .5, 50), piece(np.r_[low, c], np.c_[k, (k + 1) % n, 0 * k + n], "post_white", UP, np.r_[low, c][:, :2] / .5)]
    r = box2(-.042, h - .275, .042, h - .165); V = np.c_[r[:, 0] + x, np.full(4, y - t - .003), r[:, 1] + z]; W = V + (0, .012, 0); out.append(piece(np.r_[V, W], np.array([(0, 1, 2), (0, 2, 3), *(q for i in range(4) for q in ((i, i + 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, (i + 1) % 4)))]), "reflector", None, np.r_[r, r] / (.1, .2), 20)); return bag(*out)
def build():
    y = LONG / 2; q = np.random.default_rng(4); d = Deck(box2(C, -y, D, y), "asphalt", road, (M, M), ends=(9., y)); d.mark(dashes(-.80, LONG, 3., 5., .13) + line(2.62, LONG, .15), "road_white", (1., M)); cuts = []
    for yy, x0, x1 in ((-2.62, C, -.95), (-2.61, -.60, 2.50), (1.42, C, -1.6), (1.40, -.2, 1.35), (3.05, -4.1, -3.2)):
        n = max(2, int((x1 - x0) / .06)); u = np.linspace(x0, x1, n); w = .006 + .005 * np.abs(np.convolve(q.normal(0, 1, n), np.ones(5) / 5, "same")); m = yy + np.convolve(np.cumsum(q.normal(0, .0016, n)), np.ones(3) / 3, "same"); cuts.append([np.r_[np.c_[u, m - w], np.c_[u, m + w][::-1]]])
    d.mark(cuts, "tar_seal", (.5, 2.), .0006, 0); L = Deck(box2(B, -y, C, y), "shoulder", road, (M, M), ends=(9., y)); R = Deck(box2(D, -y, E, y), "shoulder", road, (M, M), ends=(9., y)); out = [d.build(), L.build(), R.build(), verge(A, B, -y, y, bank, 1, tall=(.08, .24), dense=560, edge=.02), verge(E, F, -y, y, bank, 2, tall=(.08, .24), dense=560, edge=.02), post(-5.75, 0.), post(5.85, 0.)]
    return bag(*out, sides([(A, B, bank, "soil_cut"), (B, E, road, "road_cut"), (E, F, bank, "soil_cut")], LONG, -.50))
VIEWS, STAGE = ((3, 5.5, .55, 2.6, .1, 6.8), (28, 24)), lambda size, wh: horizon(size, wh, land=("#7d7444", "#a8955f"), clouds=.70)
CLOSE = (3, 22, -.75, -1.1, 0, 1.5)
if __name__ == "__main__":
    from release import release
    release("grooved_highway", "street", "Grooved highway (jalan tol)", paint, build, ((28, 24, 0, 0, -.1, 21), (0, 13, 0, 0, -.1, 20), (0, 40, 0, 0, -.1, 21), (8, 24, -.6, -1., 0, 2.4)), style="grooves along the lanes, dashed and solid lines, dry grass, marker posts")
