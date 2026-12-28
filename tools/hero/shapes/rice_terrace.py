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
    rice.KINDS.update(old); green, ripe = V[kind == 2], V[kind == 1]; out += [standing(green, q.uniform(.66, .80, len(green)), (0, 1, 2), 11, pick(4, 3, 2, 2)), standing(ripe, q.uniform(.74, .88, len(ripe)), (3, 4, 5), 12, pick(4, 3, 2, 2)), standing(V[kind == 0], q.uniform(.28, .38, int((kind == 0).sum())), (6, 7), 14, pick(3, 2, 2, 2))]
    n = pick(330000, 40000, 6000, 1200); E = np.stack([q.uniform(-W / 2 + .06, W / 2 - .06, n), q.uniform(-D / 2 + .06, D / 2 - .06, n)], 1); f = steps(*E.T); t = f - np.floor(f); on = ((t > .765) & (t < .995)) | (t < .10); E, t = E[on], t[on]; e = .05; dx, dy = ((G.at(E + d) - G.at(E - d)) / (2 * e) for d in ((e, 0), (0, e))); steep = np.hypot(dx, dy); thick = look(Window(G.plan, 12, pad=0).noise(.6, 31, 3), 12, G.plan, E)
    i = np.repeat(np.arange(len(E)), np.clip(np.round(np.sqrt(1 + steep ** 2) * (1 + .5 * thick) + q.uniform(-.5, .5, len(E))), 0, 5).astype(int)); m = len(i); E = E[i] + q.normal(0, .03, (m, 2)); E = np.clip(E, (-W / 2 + .03, -D / 2 + .03), (W / 2 - .03, D / 2 - .03)); hang = ss(steep[i], .25, 1.2); a = np.arctan2(-dy[i], -dx[i]); a = np.where(q.random(m) < .25 + .65 * hang, a + q.normal(0, .75, m), q.uniform(0, 6.283, m))  # steep places have more ground than the map shows, and their grass hangs down
    out.append(ribbons(np.c_[E, G.at(E) - .006], a, q.uniform(.05, .55, m) + .35 * hang, q.uniform(.25, .95, m) + .35 * hang, q.uniform(.08, .27, m) * (1 + .25 * thick[i]) * pick(1, 1.15, 1.5, 2.2), q.uniform(.0050, .0085, m) * pick(1, 2., 3.6, 7.), q.choice(8, m, p=[.30, .26, .24, .05, .05, .04, .03, .03]), 8, seed=9, twist=.8, seg=pick(2, 2, 1, 1), cross=2)); return bag(*out)
VIEWS, STAGE = ((25, 24), (0, 14)), garden
CLOSE = (22, 14, .5, -3.2, 2.7, 6.5)
if __name__ == "__main__": release("rice_terrace", "nature", "Rice terrace", paint, build, VIEWS, 1.15)
