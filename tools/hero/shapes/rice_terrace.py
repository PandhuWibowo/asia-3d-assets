"""A 24 x 18 m piece of terraced hillside: banks of earth and grass along the slope, flooded young fields, green rice, and rice that is ready for the harvest."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from paddy import *
from rice import *
from plants import garden
W, D, H = 24., 18., .85  # width, depth, height of a step
def steps(x, y): return (y + D / 2) / D * 5.2 + .75 * np.sin(x * .27 + 1) + .35 * np.sin(x * .55 + y * .3) + .2 * np.sin(x * 1.1 - y * .4) + 1.3
def shape(w):
    """Each step: a wall that leans back, a bank along its edge, and a level field behind it."""
    n = w.noise; f = steps(w.X, w.Y) + .030 * n(1.6, 1, 3) + .012 * n(.35, 2, 3); k = np.floor(f); t = f - k; wall = ss(t, .79, .985); near = np.mod(t - .045 + .5, 1) - .5; bank = np.exp(-(near / .036) ** 2); soft = n(.9, 3, 3); z = (k + wall) * H + bank * (.150 + .022 * n(1.1, 4, 3) + .010 * n(.18, 5, 3)) - .055 * ss(t, .06, .16) * ss(t, .84, .74) + .018 * n(.9, 6, 3) * ss(t, .1, .2) + (.045 * soft + .030 * n(.22, 7, 4, .62)) * wall * (1 - wall) * 4 + .006 * n(.07, 8, 3); wet = (np.mod(k, 3) == 0) & (t > .03) & (t < .93); return z, np.where(wet, k * H + .012, -9.)
G = Wet(W, D, shape, low=-.3, seed=4, green=1.0, weed=.15, px=(150 if SHARP >= 8 else 90) if HERO else 80, tol=4.4, open_=(.1, .5, 1.4))
def turf(w): t = np.mod(steps(w.X, w.Y), 1); return np.maximum(ss(t, .745, .80) * ss(t, 1.01, .985), ss(t, .125, .09)).astype(F32)
G.turf = turf(Window(G.plan, G.px, pad=0))
def paint(): G.paint(); card_skin(); blade_skin(ALL, light=1.10); stem_skin(root=("#86754a", "#c6ba8c"), middle=("#8b963c", "#c9c874"), top=("#83903a", "#c0c25f"), dry=.3); grain_skin()
#    young green, green, and ripe in one picture, so that one material is enough
ALL = (GREEN[0], GREEN[3], GREEN[5], RIPE[0], RIPE[1], RIPE[3], RIPE[5], RIPE[6])
def build():
    q = np.random.default_rng(3); out = [*G.ground(), *G.pool()]; s = pick(.29, .40, .62, 1.); gx, gy = np.meshgrid(np.arange(-W / 2 + .2, W / 2 - .1, s), np.arange(-D / 2 + .2, D / 2 - .1, s)); P = np.stack([gx.ravel(), gy.ravel()], 1) + q.normal(0, .022, (gx.size, 2)); f = steps(*P.T); k = np.floor(f); t = f - k; ok = (t > .135) & (t < .755); P, k = P[ok], k[ok]; V = np.c_[P, G.at(P) - .012]; kind = np.mod(k, 3); big = pick(1, 1.25, 1.7, 2.4)
    import rice; old = {n: rice.KINDS.get(n) for n in rice.KINDS}; rice.KINDS.update(young=[.30, .34, .30, .04, .02, 0, 0, 0], green=[.32, .30, .26, .06, .03, .01, .01, .01], ripe=[.03, .04, .03, .24, .24, .20, .14, .08])
    with coarse(2):
        out += hills(V[kind == 0], "young", 5, 1.5, stems=pick(7, 4, 3, 2), leaves=pick(3, 2, 2, 2), seg=pick(4, 3, 2, 1), cross=2, wide=big * 1.35); out += hills(V[kind == 2], "green", 6, 1.08, stems=pick(6, 3, 2, 2), leaves=pick(3, 3, 2, 2), seg=pick(4, 3, 2, 1), cross=2, wide=big); out += hills(V[kind == 1], "ripe", 7, .92, stems=pick(4, 3, 2, 2), leaves=pick(3, 2, 2, 2), seg=pick(4, 3, 2, 1), cross=2, wide=big, many=pick(1.4, 1., .6, .6))
    rice.KINDS.update(old); green, ripe = V[kind == 2], V[kind == 1]; out += [standing(green, q.uniform(.66, .80, len(green)), (0, 1, 2), 11, pick(4, 3, 2, 2)), standing(ripe, q.uniform(.74, .88, len(ripe)), (3, 4, 5), 12, pick(4, 3, 2, 2))]
    n = pick(44000, 9000, 2600, 700); E = np.stack([q.uniform(-W / 2 + .08, W / 2 - .08, n), q.uniform(-D / 2 + .08, D / 2 - .08, n)], 1); f = steps(*E.T); t = f - np.floor(f); on = ((t > .775) & (t < .995)) | (t < .095); E, t = E[on], t[on]; e = .05; dx, dy = ((G.at(E + d) - G.at(E - d)) / (2 * e) for d in ((e, 0), (0, e))); slope = smooth_unit(np.stack([-dx, -dy, np.ones_like(dx)], 1)); more = 1 + (slope[:, 2] < .80).astype(int) + (slope[:, 2] < .55); i = np.repeat(np.arange(len(E)), more); E, slope = E[i] + q.normal(0, .035, (len(i), 2)), slope[i]; E = np.clip(E, (-W / 2 + .05, -D / 2 + .05), (W / 2 - .05, D / 2 - .05))  # steep places have more ground than the map shows
    with coarse(1): out.append(standing(np.c_[E, G.at(E) - .012], q.uniform(.13, .32, len(E)) * pick(1, 1.25, 1.8, 2.8), (6, 7), 13, pick(2, 2, 1, 1), .22, smooth_unit(slope * .6 + UP * .75), soft=.80))
    n = pick(9000, 2600, 700, 150); E = np.stack([q.uniform(-W / 2 + .03, W / 2 - .03, n), q.uniform(-D / 2 + .03, D / 2 - .03, n)], 1); f = steps(*E.T); t = f - np.floor(f); on = (t > .80) | (t < .085); E = E[on]; tall = q.uniform(.09, .30, len(E)) * (1 + .3 * (t[on] > .8)); out.append(tufts(np.c_[E, G.at(E) - .01], tall, 8, pick(9, 6, 4, 3), pick(3, 2, 1, 1))); return bag(*out)
VIEWS, STAGE = ((25, 24), (0, 14)), garden
CLOSE = (22, 14, .5, -3.2, 2.7, 6.5)
if __name__ == "__main__": release("rice_terrace", "nature", "Rice terrace", paint, build, VIEWS, 1.15)
