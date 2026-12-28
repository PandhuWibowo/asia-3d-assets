"""A tuft of tall wild grass: hundreds of blades of every age from one root, with a few stalks in flower."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from rice import *
from plants import garden
def paint(): blade_skin(WILD); stem_skin(root=("#7f6b40", "#c4ad74"), middle=("#7d8c38", "#bcc06a"), top=("#96844a", "#cdb678"), dry=.5); grain_skin(tones=("#8a5f42", "#cfab80"), green=.10)
def build():
    q = np.random.default_rng(61); n = pick(420, 150, 65, 28); d = np.sqrt((np.arange(n) + .5) / n); a = np.arange(n) * 2.39996 + q.normal(0, .5, n); at = flat(a) * (d * .17 + q.normal(0, .008, n))[:, None]; yaw = a + q.normal(0, .55, n); lean = .06 + .52 * d ** 1.4 * q.uniform(.6, 1.35, n); long = q.uniform(.40, .84, n) * (1.05 - .22 * d); kind = q.choice(8, n, p=[.21, .19, .18, .15, .13, .07, .04, .03]); out = [ribbons(at, yaw, lean, q.uniform(.35, 1.55, n) * (.7 + .5 * d), long, q.uniform(.0075, .0135, n), kind, seed=62, twist=.8, seg=pick(13, 5, 3, 2))]
    m = pick(130, 40, 12, 0)  # the old ones lie around the foot
    if m: a = q.uniform(0, 6.283, m); out.append(ribbons(flat(a) * q.uniform(.03, .19, m)[:, None] + UP * q.uniform(.0, .05, m)[:, None], a + q.normal(0, .6, m), q.uniform(.7, 1.25, m), q.uniform(.35, .75, m), q.uniform(.18, .46, m), q.uniform(.006, .010, m), q.choice([5, 6, 7], m), seed=63, twist=1.1))
    m = pick(9, 6, 3, 0)
    if m: a = q.uniform(0, 6.283, m); P, D = bow(flat(a) * q.uniform(.02, .12, m)[:, None], a, q.uniform(.05, .22, m), q.uniform(.1, .30, m), q.uniform(.52, .64, m), pick(9, 5, 3, 2), 1.2); out += [rods(P, np.linspace(.0019, .0010, P.shape[1])[None] + np.zeros((m, 1)), a), *ears(P[:, -1], a, np.arccos(np.clip(D[:, -1, 2], -1, 1)), q.uniform(.4, 1.0, m), q.uniform(.12, .17, m), 64, .9, size=.0044)]
    o = bag(*out); o.P[..., 2] = np.maximum(o.P[..., 2], .002); return o
VIEWS, STAGE = ((32, 10), (0, 25)), garden
CLOSE = (28, 12, .02, -.10, .30, .62)
if __name__ == "__main__": release("grass_clump", "nature", "Tall grass", paint, build, VIEWS)
