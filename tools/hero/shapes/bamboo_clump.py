"""A clump of tall bamboo: green poles with a pale ring at every joint, thin branches from the joints, and sprays of narrow leaves that hang."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
def leaves():
    """Four twigs, each with some twenty narrow leaves in two rows, and a few that turned yellow."""
    q = np.random.default_rng(12); out = []; shape = lambda u: np.clip(ss(u, -.01, .10) ** .7 * (1 - np.clip(u, 0, 1) ** 1.9) ** .95, 0, 1); looks = [vein_leaf(shape, t, 3, .1, .055, .42, .0003, r, .03, 20 + i, .30) for i, (t, r) in enumerate(((("#456f22", "#8fb24a"), "#b9c67c"), (("#3c651f", "#7fa540"), "#a9b96c"), (("#5d8428", "#a9bf52"), "#c6cc83"), (("#8a8035", "#c2ab55"), "#d2be78")))]
    for k in range(4):
        s = Spray(.60, .60, 1024 * FINER / 2 / .60); main = np.array([(.03 * math.sin(t * 4 + k), t) for t in np.linspace(0, .40, 12)]); s.stem(main, .0021, .0010, "#8b8a45"); items = []
        for j in range(5):
            side = 1 if (j + k) % 2 else -1; b = main[2 + 2 * j] if j < 4 else main[-1]; a = side * q.uniform(.45, .85) * (1 - .1 * j) if j < 4 else q.uniform(-.2, .2); L = q.uniform(.12, .20); tw = np.array([b + np.array([math.sin(a + side * t * .3), math.cos(a + side * t * .3)]) * L * t for t in np.linspace(0, 1, 6)]); s.stem(tw, .0011, .0006, "#8f8f4a")
            for i in range(6): sd = 1 if i % 2 else -1; items.append((tw[min(i, 5)], a + side * .15 + (sd * q.uniform(.45, .85) if i < 5 else q.uniform(-.15, .15)), q.uniform(.105, .185) * (1 - .04 * i)))
        for i, (at, a, l) in enumerate(items): s.leaf(at + np.array([math.sin(a), math.cos(a)]) * .006, a, l, l * q.uniform(.115, .150), looks[int(q.choice(4, p=(.34, .32, .26, .08)))], q.normal(0, .22), (q.normal(0, .22), q.normal(0, .15)), q.normal(0, .07), .42, i)
        out.append(s)
    return out
JOINT = .40  # metres between two rings in the picture
def pole():
    """Two joints high and once around: a groove, a ridge, a white bloom below it, and thin dark specks."""
    p = Plan(.25, JOINT * 4); p.tile = True
    def f(w):
        n = w.noise; a, b, c_, e = n(.05, 1, 4, .6, 6.), n(.0028, 2, 3, .6, 50.), n(.25, 3, 4, .6, 2.), n(.008, 4, 3, .6); y = ((w.Y / (JOINT * 4) + .5) * 4) % 1 * JOINT; d = np.minimum(y, JOINT - y); below = np.where(y > JOINT / 2, JOINT - y, 9.); ridge = np.exp(-(d / .0042) ** 2); groove = np.exp(-((y - .0085) / .0030) ** 2); bloom = ss(below, .050, .004) * (.75 + .25 * b.clip(-1, 1)); kind = np.floor((w.Y / (JOINT * 4) + .5) * 4) % 4; c = mix(hexa("#557527"), hexa("#9dac48"), np.clip(.42 + .22 * a + .14 * b + .20 * c_ + .06 * (kind - 1.5), 0, 1)); c = mix(c, hexa("#c9b45c"), ss(c_ + .5 * a, .7, 1.7) * .7); c = mix(c, hexa("#d9ddc6"), bloom * .55); c = mix(c, hexa("#7d6a3c"), ridge * .55); c = mix(c, hexa("#3a3018"), groove * .65); c = mix(c, hexa("#2f3417"), ss(e + .4 * a, 1.0, 1.6) * .45)
        h = .0022 * ridge - .0011 * groove + .00010 * b + .00025 * a; return c[ring], lit(h, w.px), np.dstack([1 - .35 * groove, .34 + .05 * b + .30 * bloom + .14 * ss(c_, .7, 1.7), 0 * a])[ring]
    c, n, o = p.paint(1024 * FINER / (JOINT * 4), f); skin("bamboo_green", c.astype(F32), n.astype(F32), o.astype(F32))
    s = Plan(.25, .5); s.tile = True
    def husk(w): n = w.noise; a, b = n(.05, 1, 4, .6, 4.), n(.0030, 2, 3, .6, 40.); c = mix(hexa("#6b5232"), hexa("#c9ab77"), np.clip(.48 + .22 * a + .20 * b, 0, 1)); return c[ring], lit(.0006 * b + .0004 * a, w.px), np.dstack([1 + 0 * a, .84 + .03 * b, 0 * a])[ring]
    c, n, o = s.paint(512 * FINER / .5, husk); skin("bamboo_husk", c.astype(F32), n.astype(F32), o.astype(F32))
def paint(): atlas("leaf_bamboo", leaves(), 1.14); pole()
def build():
    q = np.random.default_rng(7); body, at, al = [], [], []; rings_ = pick(2, 0, 0, 0)
    for i in range(38):
        a = i * 2.4 + q.normal(0, .2); s = .150 * math.sqrt(i) * q.uniform(.9, 1.1); x, y = s * math.cos(a), s * math.sin(a); H = q.uniform(6.6, 9.6) * (1 - .10 * (i > 26)); lean = np.array([x, y]) * .95 + q.normal(0, .24, 2); R = q.uniform(.030, .047); n = int(H / JOINT); z = np.arange(n + 1) * JOINT; t = z / H; spot = lambda t: np.stack([x + lean[0] * t ** 2.3 * 2.0, y + lean[1] * t ** 2.3 * 2.0, H * t * (1 - .13 * t ** 2.4) - .02], -1); thin = lambda t: R * (1 - .86 * t ** 1.15)
        if i >= pick(38, 38, 30, 22): continue
        if rings_: d = np.array([-.010, -.0045, 0, .0045, .010]); T = (z[1:-1, None] + d).ravel() / H; T = np.r_[0, T, t[-1]]; f = np.r_[1, np.tile([1., 1.05, 1.13, 1.04, .97], n - 1), 1]
        else: T = t[:: pick(1, 2, 3, 5)]; T = T if T[-1] == t[-1] else np.r_[T, t[-1]]; f = np.ones(len(T))
        P = spot(T); r = thin(T) * f; cut = max(2, int(len(P) * .5)); long = lambda k: float(np.linalg.norm(np.diff(P[:k + 1], axis=0), axis=1).sum())
        for k0, k1, sides in ((0, cut, pick(18, 9, 5, 4)), (cut, len(P) - 1, pick(12, 6, 4, 3))):
            l = limb(P[k0:k1 + 1], r[k0:k1 + 1], "bamboo_green", sides, (.25, JOINT * 4), None, 0); l.U = None if False else l.U; U = np.array(l.U); U[..., 1] = U[..., 1] * 0 + (np.repeat(T[k0:k1 + 1], sides + 1).reshape(-1)[_tri(len(P[k0:k1 + 1]), sides)] * H / (JOINT * 4)) + (i % 4) * .25; l.U = U.astype(np.float32); body.append(l)
        for m in range(pick(3, 2, 0, 0)):  # dry sheaths at the lower joints
            j = 1 + m + int(q.integers(2)); b = q.uniform(0, 6.28); o = np.array([math.cos(b), math.sin(b), 0]); c = spot(np.array(j * JOINT / H)); rr = float(thin(j * JOINT / H)); body.append(limb(np.array([c + o * rr * .55, c + o * rr * 1.0 + UP * .10, c + o * rr * 1.9 + UP * .22]), (rr * .95, rr * .75, .002), "bamboo_husk", pick(8, 5, 3, 3), (.25, .5), lambda k, l_: 1 + .45 * np.cos(2 * k)))
        for j in range(int(n * .30), n + 1):  # branches at the joints, longer in the middle
            tt = min(j * JOINT / H, 1.); c = spot(np.array(tt)); m_ = pick(3, 2, 1, 1); go = 1.25 * math.sin(math.pi * min(tt * .92 + .06, 1)) ** .8
            for m in range(m_):
                b = (j % 2) * math.pi + q.normal(0, .75) + math.atan2(lean[1], lean[0]) * .3; o = np.array([math.cos(b), math.sin(b), 0]); L = go * q.uniform(.55, 1.1); s3 = np.linspace(0, 1, pick(6, 4, 3, 2)); B = c + o * (L * .80 * s3)[:, None] + UP * (L * (.62 * s3 - .72 * s3 ** 2.2))[:, None]
                if LEVEL[0] < 2: body.append(limb(B, np.linspace(.0050, .0014, len(B)), "bamboo_green", pick(5, 3, 3, 3), (.25, JOINT * 4)))
                for s4 in pick((.35, .55, .75, .92, 1.), (.45, .75, 1.), (.55, 1.), (.8,)): p = np.array([np.interp(s4, s3, B[:, v]) for v in range(3)]); g = o * .8 + q.normal(0, .42, 3) - UP * (.10 + .55 * s4); at.append(p); al.append(g)
    size = pick(.56, .66, .98, 1.55); at, al = np.array(at), np.array(al); print("grown", len(at), "sprays"); body.append(cards(at - smooth_unit(al) * .03, al, (size, size), "leaf_bamboo", 4, 6, .42, (0, 0, 3.4), .62, odds=(.27, .27, .23, .23))); return bag(*body)
def _tri(rows, sides): """Which point every corner of limb() belongs to."""; I = np.arange(rows * (sides + 1)).reshape(rows, sides + 1); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); return np.r_[f[:, :3], f[:, [0, 2, 3]]]
VIEWS, STAGE = ((35, 5, 0, 0, 4.1, 19.5),), garden
CLOSE = (24, 4, 0, 0, 1.7, 4.2)
if __name__ == "__main__": release("bamboo_clump", "nature", "Bamboo clump", paint, build, VIEWS, 1.)
