"""A swarm of air bubbles that rises under water, from large flat wobbling ones to fine froth. Every bubble brings its own thin skin of water, so it looks right wherever it is put."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
def swarm():
    R = np.random.default_rng(8); P, r = [], []
    for n, a, b, wide in ((15, .013, .030, .13), (74, .005, .012, .16), (270, .0018, .0050, .19), (680, .0008, .0018, .21)):
        for _ in range(n):
            for _ in range(60):
                z = R.random(); q = a * (b / a) ** R.random(); w = wide * (.42 + .58 * z ** .8); t = R.uniform(0, 6.283); d = w * abs(R.normal(0, .46)); c = np.array((d * math.cos(t) + .05 * math.sin(z * 5), d * math.sin(t) + .04 * math.sin(z * 4 + 1), .04 + .62 * z))
                if not P or (np.linalg.norm(np.array(P) - c, axis=1) > (np.array(r) + q) * 1.04).all(): P.append(c); r.append(q); break
    return np.array(P), np.array(r)
P, SIZES = swarm()
def paint():
    p = Plan(.1, .1); p.tile = True; clear("bubble", far=0, thick=.002, bump=p.paint(SHARP * 1024 / .1, lambda v: (lit(.000035 * v.noise(.012, 3, 3, .5), v.px).astype(np.float32),), 128)[0])
def build(): n = pick(len(P), len(P), 359, 89); p = balls(P[:n], SIZES[:n], "bubble", shell=.80, wobble=1., flat=.34, seed=5, fine=.0033); p.U = p.U * 60; return p
VIEWS, STAGE = ((20, -8, 0, 0, .44, .46), (20, -30, 0, 0, .36, .95)), sea
if __name__ == "__main__": release("air_bubbles", "water", "Swarm of air bubbles", paint, build, VIEWS, stage=STAGE)
