"""Mango tree: a dense round crown of long dark leaves in rosettes, some of them young and copper red, with fruit on long stalks."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
def leaves():
    """Four rosettes at the end of a twig, the last one with young leaves."""
    q = np.random.default_rng(8); out = []; old = vein_leaf(lance, ("#3a6120", "#83a848"), 17, .6, .07, .34, .0011, "#a9ac62", .06, 3, .24); mid = vein_leaf(lance, ("#4d7a2c", "#9cbd55"), 17, .6, .07, .36, .0011, "#bcbb72", .05, 4, .24); young = vein_leaf(lance, ("#8a5a30", "#bd8a4e"), 15, .6, .07, .40, .0009, "#c98d5a", .02, 5, .20)
    for k in range(4):
        s = Spray(.60, .60, 1024 * FINER / 2 / .60); top = np.array([.006 * math.sin(k), .300]); twig = np.array([(.008 * math.sin(t * 9 + k), t) for t in np.linspace(0, .30, 10)]); s.stem(twig, .0060, .0040, "#6b6144"); n = 17; side = 1 if k % 2 else -1; L_ = [(q.uniform(.10, .80), q.uniform(-1.9, 1.9), q.uniform(.11, .17), 1) for _ in range(5)]
        for i in range(n): t = i / (n - 1); side = -side; L_.append((t, side * (2.0 - 1.72 * t ** .9) + q.normal(0, .15), q.uniform(.165, .250) * (1 - .16 * abs(t - .6)), 0))
        for i, (t, a, L, behind) in enumerate(sorted(L_, key=lambda v: (-v[3], v[0]))):  # in a spiral along the last hand of the twig, each on a stalk of its own
            look = young if k == 3 and t > .55 else mid if q.random() < .35 or behind else old; foot = top - (0, .175 * (1 - t) ** 1.15); d = np.array([math.sin(a), math.cos(a)]); up = np.array([math.sin(a * .72), math.cos(a * .72)]); stalk = q.uniform(.026, .046); b = foot + up * stalk; s.stem([foot, foot + up * stalk * .6, b + d * .006], .0017, .0011, "#8f9150" if look is not young else "#8a4a32"); s.leaf(b, a, L, L * q.uniform(.185, .235), look, math.copysign(q.uniform(.10, .55), a), (q.normal(0, .24), q.normal(0, .14)), q.normal(0, .10), .50, i)
        out.append(s)
    return out
def fruit_skin():
    def f(w): a, b, c = w.noise(.05, 1, 3, .6), w.noise(.006, 2, 2), w.noise(.0022, 3, 1); v = w.Y / .12 + .5; k = mix(hexa("#5f7a26"), hexa("#c08a2c"), ss(v + .35 * a, .55, 1.25)); k = mix(k, hexa("#a5482a"), ss(v + .4 * w.noise(.07, 5, 2), 1.0, 1.4) * .6); dots = ss(w.noise(.0045, 7, 1), .95, 1.35); return mix(k * (1 + .05 * b)[..., None], hexa("#d9cf8a"), dots * .45)[ring], lit(a * .0006 + c * .00004, w.px), (.36 + .10 * b)[ring]
    p = Plan(.12, .12); p.tile = True; c, n, ro = p.paint(256 * FINER / .12, f); skin("mango_fruit", c, n, np.dstack([np.ones_like(ro), ro, 0 * ro]))
def paint(): bark("bark", ("#3a322a", "#85796a"), 1024, .7, 1.4, .006, .019, 5., .26, "#b0a894", seed=12); atlas("leaf_round", leaves(), 1.36); fruit_skin()
def mango(at, r, turn):
    """A fruit that hangs from `at`: fatter at the stalk, with a small beak."""
    a, b = pick(24, 10, 6, 4), pick(16, 8, 4, 3); t = np.linspace(0, np.pi, b + 1)[:, None]; k = np.linspace(0, 2 * np.pi, a + 1)[None]; x = np.sin(t) * (1 + .14 * np.cos(t)); G = np.stack(np.broadcast_arrays(x * np.cos(k) * .82 + .16 * (1 - np.cos(t)) ** 2 * .5, x * np.sin(k) * .74, np.cos(t) * 1.25 - 1.25), -1) * r; c, s = math.cos(turn), math.sin(turn); G = G @ np.array([(c, s, 0), (-s, c, 0), (0, 0, 1)]) + at; I = np.arange((b + 1) * (a + 1)).reshape(b + 1, a + 1); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); U = np.stack(np.broadcast_arrays(k / 6.2832, 1 - t / np.pi), -1); return piece(G.reshape(-1, 3), np.r_[q[:, :3], q[:, [0, 2, 3]]], "mango_fruit", None, U.reshape(-1, 2), 60)
def build():
    q = np.random.default_rng(21); w = Wood([(0, 0, -.12)], [-1]); T = w.line([(0, 0, .05)] + [(.09 * math.sin(z * 2.2) * ss(z, .1, .8), .06 * math.sin(z * 2.9) * ss(z, .1, .8), z) for z in np.linspace(.22, 1.75, 9)], 0); R = 3.25
    for i in range(5): a = i * 1.2566 + q.uniform(-.3, .3); d = np.array([math.cos(a), math.sin(a), 0]); L = q.uniform(1.0, 1.6); s = T[-1 - i % 3]; w.line([w.P[s] + d * L * t ** .9 + UP * (1.75 * t) + q.normal(0, .03, 3) for t in np.linspace(.14, 1, 8)], s)
    g = []
    for i in range(26): z = 1 - 1.55 * (i + .5) / 26; a = i * 2.4; f = math.sqrt(max(1 - z * z, 0)); c = np.array([f * math.cos(a) * R * .74, f * math.sin(a) * R * .74, 4.55 + z * 1.85]) + q.normal(0, .15, 3); s = q.uniform(.85, 1.25); d = smooth_unit(q.normal(0, 1, (120, 3)) + smooth_unit(c - (0, 0, 4.2)) * .7); g.append(c + d * s * q.uniform(.80, 1.02, (120, 1)))
    g = np.concatenate(g); g = g[g[:, 2] > 2.0]; w.grow(g, .19, .25, 1.6, .05, .16, 5); w.thick(.25, .0050).soften(); P, R_ = np.array(w.P), w.R; tip = np.flatnonzero((R_ < .0105) & ~w.dead & (np.linalg.norm((P - (0, 0, 4.5)) / (R, R, 2.4), axis=1) > .52)); d = smooth_unit(P[tip] - P[np.array(w.parent)[tip]]); print("grown", len(P), "ends", len(tip)); q = np.random.default_rng(9)
    k = np.random.default_rng(1).permutation(len(tip))[:int(len(tip) * pick(1., 1., .40, .18))]; m = pick(3, 1, 1, 1); at = np.repeat(P[tip][k], m, 0); out_ = smooth_unit(at - (0, 0, 3.9)); al = np.repeat(d[k], m, 0) * .5 + out_ * .65 + smooth_unit(q.normal(0, 1, (len(at), 3))) * .55 + UP * .05; size = pick(.56, .74, 1.10, 1.62); body = [branches(w, "bark", (.7, 1.4), trunk=flare(4, 6, .45, .55, .05)), cards(at - smooth_unit(al) * size * .42, al, (size, size), "leaf_round", 4, 6, .28, (0, 0, 3.7), .74, odds=(.31, .31, .31, .07))]
    low = [t for t in tip if P[t][2] < 4.4 and np.hypot(*P[t][:2]) > 2.3]; q = np.random.default_rng(5)
    for t in q.permutation(low)[:pick(26, 18, 9, 0)]: L = q.uniform(.18, .42); e = P[t] + (*q.normal(0, .02, 2), -L); body += [limb(np.array([P[t], P[t] + (0, 0, -L * .5) + q.normal(0, .012, 3), e]), (.003, .0022, .003), "bark", pick(6, 4, 3, 3)), mango(e, q.uniform(.040, .052), q.uniform(0, 6.3))]
    return bag(*body)
VIEWS, STAGE = ((30, 5, 0, 0, 3.6, 17),), garden
CLOSE = (26, 3, 1.5, -2.6, 3.6, 4.2)
if __name__ == "__main__": release("mango_tree", "nature", "Mango tree", paint, build, VIEWS, 1.)
