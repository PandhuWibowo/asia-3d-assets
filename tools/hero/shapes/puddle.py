"""A rain puddle on a village path: brown water in a shallow hollow of soft mud. The wet rim breaks up into crumbs, so that it lies on any ground; leaves swim on it, and the last drops still draw their rings."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from paddy import *
from plants import garden, cut
WIDE, LONG, LEVEL_, RIM = 3.2, 2.2, .0085, .27  # the piece, the water above the ground, and how far the mud reaches around it
def inner(w):
    """About how far a place lies inside the edge of the water, in metres."""
    x, y = w.X, w.Y / .68; t = np.arctan2(y, x); q = 1.03 * (1 + .16 * np.sin(2 * t + 1) + .10 * np.sin(3 * t + 2) + .05 * np.sin(7 * t)); return ((q - np.hypot(x, y)) * .80 + .045 * w.noise(.40, 1, 4, .6) + .014 * w.noise(.07, 2, 3)).astype(F32)
def shape(w):
    n = w.noise; d = inner(w); bank = (.0095 + .0050 * np.clip(.6 + n(.30, 3, 3), 0, 2)) * np.where(d > -.04, 1, ss(d, -.185, -.035) ** 1.5) * ss(d, .060, -.035); h = .0024 + .0014 * n(.22, 4, 3) * ss(d, .0, .1) + bank * (1 + .16 * n(.028, 5, 3)) - .0021 * ss(d, -.10, -.18)
    a, b, _, _ = w.stones(.060, 6, .20 * ss(d, -.24, -.12) * ss(d, .16, -.02), .55, True); return np.maximum(h + a * .32, .0004), np.where(d > -.045, LEVEL_, -9.)
class Puddle(Wet):
    def __init__(g):
        super().__init__(WIDE, LONG, shape, mud=("#4a3a28", "#8f7755"), water="#6a5a43", green=0., seed=6, weed=-3., straw=.7, scum=.10, px=420 if HERO else 200, open_=(.012, .04, .12)); g.inner = inner(Window(g.plan, g.px, pad=0)); g.real = g.deep; g.wet = np.where(g.inner > -.045, g.real, 0) + np.minimum(g.inner + .045, 0) * .34
    def ground(g):
        f = np.clip(g.inner + RIM, -.05, .05); loops = outlines(f, g.px, g.plan, pick(.003, .01, .03, .08), .05); P = relief(g.h, g.px, g.plan, pick(.0005, .002, .006, .02), pick(5, 6, 6, 7)); P = P[look(f, g.px, g.plan, P) > .012]; P, F = triangles_of(loops, P); return [piece(np.c_[P, g.at(P)], F, "wet_mud", UP, flat_uv(P, g.plan))]
    def pool(g): g.deep = g.real; return super().pool()
    def paint(g):
        g.deep = g.wet; c, n, o = g.paint_mud(); crumbs = lambda w: ((lambda d: np.clip(.5 + 1.7 * ss(d, -RIM + .02, -.15) - .85 + .46 * w.noise(.014, 71, 3, .65) + .20 * w.noise(.10, 72, 3), 0, 1))(w.at(g.inner, g.px))[ring],); a, = g.plan.paint(g.dense, crumbs); cut(skin("wet_mud", np.dstack([c, a]).astype(F32), n.astype(F32), o.astype(F32), True)); del c, n, o, a
        g.deep = g.real * (1 + 2.2 * ss(g.inner, .08, .5)); c, n, o = g.paint_water(); g.deep = g.real
        def on_top(w):
            """Leaves on the water, and the rings of a few drops: (where, colour, height as slopes, rings)."""
            d = w.at(g.inner, g.px); leaf, tone, lie = adrift(w, .42, 73, .40 * ss(d, .02, .10)); sx, sy = np.zeros_like(d), np.zeros_like(d)
            for x, y, r, s in ((-.52, .10, .155, .10), (.38, -.22, .085, .13), (.62, .16, .21, .07), (-.05, .28, .045, .15), (-.20, -.30, .115, .10)): dx, dy = w.X - x, w.Y - y; q = np.hypot(dx, dy) + 1e-6; k = s * np.sin((q - r) * 330) * np.exp(-((q - r) / (.012 + .12 * r)) ** 2); sx, sy = sx + k * dx / q, sy + k * dy / q
            z = lit(lie * leaf, w.px); q = ring; return leaf[q], tone[q].astype(np.float16), z.astype(np.float16), np.dstack([sx, sy])[q].astype(np.float16)
        leaf, tone, z, rings = g.plan.paint(g.dense, on_top); c[..., :3] = mix(c[..., :3].astype(F32), tone.astype(F32), leaf); c[..., 3] = np.maximum(c[..., 3], leaf); n = n.astype(F32); n[..., :2] = (n[..., :2] - rings) * (1 - leaf[..., None]) + z[..., :2]; n /= np.linalg.norm(n, axis=-1, keepdims=True); o[..., 1] = mix(o[..., 1].astype(F32), .45, leaf); skin("field_water", c.astype(F32), n, o.astype(F32), True)
G = Puddle()
def paint(): G.paint()
def build(): return bag(*G.ground(), *G.pool())
VIEWS, STAGE = ((32, 22), (0, 50)), garden
CLOSE = (24, 24, .34, -.42, .01, 1.15)
if __name__ == "__main__": release("puddle", "nature", "Puddle", paint, build, VIEWS)
