"""A sheaf of harvested rice: stalks cut above the root, tied with a rope of straw, their ears hanging over on all sides."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from rice import *
from plants import garden
TIE = .33  # height of the rope
def paint(): blade_skin(RIPE); stem_skin(root=("#94773f", "#d2b678"), middle=("#a8923f", "#dcc873"), top=("#a79a42", "#dccb75"), dry=.3); grain_skin()
def stalks(q):
    """Lines from the cut end through the rope into the crown, wide below, narrow in the rope, wide above."""
    n = pick(210, 120, 60, 30); a = np.arange(n) * 2.39996 + q.normal(0, .1, n); d = np.sqrt((np.arange(n) + .5) / n); z = np.linspace(0, 1, pick(9, 7, 5, 4))[None] * q.uniform(.56, .70, n)[:, None]; low, high = np.maximum(TIE - z, 0) / TIE, np.maximum(z - TIE, 0) / .34; wide = .050 * (1 + .62 * low ** 1.6 + (1.35 + 1.2 * d[:, None] ** 2) * high ** 1.7); r = d[:, None] * wide * (1 + .05 * q.normal(0, 1, (n, 1)) * (low + high)); turn = a[:, None] + (z - TIE) * q.normal(.5, .22, (n, 1)); P = np.stack([np.cos(turn) * r, np.sin(turn) * r, z + q.uniform(-.012, .012, (n, 1)) * low], -1); P[..., 2] = np.maximum(P[..., 2], .001); return P, a, d
def rope(q):
    """Straw twisted into a rope, three times around the sheaf, with its two ends tucked under."""
    out, n = [], pick(260, 90, 30, 12); t = np.linspace(0, 1, n); k = t * 6.2832 * 3.12; core = .062 + .0035 * np.sin(k * 2.3); z = TIE - .018 + .038 * t + .003 * np.sin(k * 1.7)
    for s in range(pick(5, 3, 1, 1)): w = t * 6.2832 * 24 + s * 6.2832 / 5; r = core + .0042 * np.cos(w); out.append(limb(np.stack([np.cos(k) * r, np.sin(k) * r, z + .0042 * np.sin(w)], 1), np.full(n, .0036 if LEVEL[0] < 2 else .008), "rice_stem", pick(6, 4, 4, 3), (.0126, 1.)))
    for s in range(pick(9, 5, 0, 0)): a = -.12 + .02 * s; b = np.array([np.cos(a) * .068, np.sin(a) * .068, TIE + .004 * (s % 4)]); d = np.array([q.uniform(.02, .07), q.uniform(-.06, .02), q.uniform(-.09, .03)]); out.append(limb(np.array([b, b + d * .5 + (0, 0, .012), b + d]), np.array([.0024, .0022, .0014]), "rice_stem", 5, (.0126, 1.)))
    return out
def build():
    q = np.random.default_rng(41); P, a, d = stalks(q); n = len(P); r = np.full(P.shape[:2], .0021) * q.uniform(.8, 1.2, (n, 1)) * np.linspace(1.12, .72, P.shape[1])[None]; end = smooth_unit(P[:, -1] - P[:, -2]); lean = np.arccos(np.clip(end[:, 2], -1, 1)); out = [rods(P, r, a, sides=pick(7, 5, 3, 3), low=.08)]
    out += ears(P[:, -1], a, lean, q.uniform(.9, 2.3, n) * (.55 + .6 * d), q.uniform(.17, .23, n), 45, pick(.92, 1., 1., 1.)); m = pick(260, 110, 40, 16); i = q.integers(0, n, m); f = q.uniform(.15, .95, m) * (P.shape[1] - 1); lo = np.minimum(f.astype(int), P.shape[1] - 2); w = (f - lo)[:, None]; B = P[i, lo] * (1 - w) + P[i, lo + 1] * w; T = smooth_unit(P[i, lo + 1] - P[i, lo]); up = B[:, 2] > TIE + .04
    out.append(ribbons(B, a[i] + q.normal(0, .5, m), np.arccos(np.clip(T[:, 2], -1, 1)) * .8 + q.uniform(.02, .30, m), np.where(up, q.uniform(.6, 2.2, m), q.uniform(.1, .9, m)), q.uniform(.16, .34, m), q.uniform(.007, .0105, m), q.choice(8, m, p=[.12, .16, .18, .18, .02, .16, .10, .08]), seed=47)); return bag(*out, *rope(q))
VIEWS, STAGE = ((32, 10), (120, 25)), garden
CLOSE = (28, 8, 0, -.10, .60, .75)
if __name__ == "__main__": release("rice_sheaf", "nature", "Rice sheaf", paint, build, VIEWS)
