"""Greenery of the hero models. A hedge, a clipped bush, or a small lawn is a green box in the normal model; here it gets real twigs and blades, and the leaf pictures of climbing plants are drawn again, sharper.
The box stays, a little smaller, as the dark inside of the hedge."""
import math, re, numpy as np
import large
from bake import say
from plants import LEVEL, Spray, UP, atlas, bag, blade_, cards, egg, lance, smooth_unit, to_object, vein_leaf
from ground import FINER
INSIDE, LAWN = .045, 60.  # metres the box shrinks; larger lawns keep their picture
def twigs():
    """Clipped privet: short twigs with small leaves in pairs, the youngest ones pale, some with a red tip."""
    q = np.random.default_rng(31); out = []; tones = ((("#2f5a1c", "#6d9a37"), "#a9c06a"), (("#3a6a20", "#84ad42"), "#b8cc78"), (("#578a2a", "#a9c955"), "#cfdc8f"), (("#6d5a26", "#a9793f"), "#c9a873")); looks = [vein_leaf(egg, t, 5, .5, .10, .30, .0004, r, .10, 60 + i, .30) for i, (t, r) in enumerate(tones)]
    for k in range(4):
        s = Spray(.13, .13, 1024 * FINER / 4 / .13); bend = q.uniform(-.10, .10); stem = np.array([(bend * t * t, .004 + t * .105) for t in np.linspace(0, 1, 9)]); s.stem(stem, .0013, .0006, "#6b6a34"); items = []
        for j in range(6): p = stem[min(1 + j + j // 3, 8)]; items += [(p, sd * q.uniform(.75, 1.15) * (1 - .06 * j), q.uniform(.032, .045) * (1 - .05 * j), 0 if j < 3 else 1) for sd in (-1, 1)]
        items += [(stem[-1], q.uniform(-.3, .3), .030, 2), (stem[-1], q.uniform(.4, .8), .024, 2 if k else 3), (stem[-1], -q.uniform(.4, .8), .024, 2)]
        for i, (at, a, l, kind) in enumerate(items): s.leaf(at + np.array([math.sin(a), math.cos(a)]) * .002, a, l, l * q.uniform(.50, .60), looks[kind], q.normal(0, .12), (q.normal(0, .18), q.normal(0, .14)), q.normal(0, .06), .35, i)
        out.append(s)
    return out
def blades():
    """Tufts of lawn grass."""
    q = np.random.default_rng(32); out = []; shape = lambda u: np.clip((1 - np.clip(u, 0, 1) ** 2.2) * np.clip(u * 9 + .5, 0, 1), 0, 1); looks = [vein_leaf(shape, t, 3, .1, .10, .45, .0001, r, .04, 80 + i, .22) for i, (t, r) in enumerate(((("#3b6b1f", "#8ab443"), "#a9c266"), (("#4c7f26", "#a2c552"), "#c0d27c"), (("#8b8440", "#c9b871"), "#d8cc92")))]
    for k in range(4):
        s = Spray(.12, .08, 1024 * FINER / 4 / .12)
        for i in range(15): x, l = q.uniform(-.036, .036), q.uniform(.034, .072); s.leaf((x, .001), x * 7 + q.normal(0, .20), l, q.uniform(.0030, .0046), looks[int(q.choice(3, p=(.5, .42, .08)))], q.normal(0, .30), (0, q.normal(0, .15)), q.normal(0, .08), .30, i)
        out.append(s)
    return out
def round_twig():
    """The picture of leaf_round and leaf_fine: one twig that fills the whole square."""
    q = np.random.default_rng(33); look = [vein_leaf(egg, t, 6, .5, .09, .34, .0006, r, .12, 90 + i, .34) for i, (t, r) in enumerate(((("#35611e", "#7ba23c"), "#b2c572"), (("#4a7a26", "#98b84c"), "#c4d284"), (("#7d7a30", "#b3a24e"), "#cdbf7c")))]; s = Spray(1., 1., 1024 * FINER / 2); main = np.array([(.10 * math.sin(t * 3), .02 + t * .86) for t in np.linspace(0, 1, 14)]); s.stem(main, .009, .003, "#6f6338"); items = []
    for j in range(9):
        b, side = main[2 + j], 1 if j % 2 else -1; a = side * q.uniform(.8, 1.15); L = .34 * (1 - .06 * j) * q.uniform(.85, 1.1); tw = np.array([b + np.array([math.sin(a - side * t * .35), math.cos(a - side * t * .35)]) * L * t for t in np.linspace(0, 1, 7)]); s.stem(tw, .005, .002, "#7a7340")
        for i in range(7): sd = 1 if i % 2 else -1; items.append((tw[min(i, 6)], a + (sd * q.uniform(.6, 1.0) if i < 6 else 0), q.uniform(.11, .16)))
    items += [(main[-1], x, .15) for x in (-.7, 0, .7)]
    for i, (at, a, l) in enumerate(items): s.leaf(at + np.array([math.sin(a), math.cos(a)]) * .008, a, l, l * q.uniform(.52, .64), look[int(q.choice(3, p=(.5, .42, .08)))], q.normal(0, .15), (q.normal(0, .2), q.normal(0, .15)), q.normal(0, .07), .40, i)
    return [s]
def sort(name): return "hedge" if re.match(r"hedge|bush|shrub", name) else "lawn" if re.match(r"grass|lawn", name) else None
def leafy(A):
    """The materials that get real leaves: {number: "hedge" or "lawn"}."""
    out = {}
    for i, l in enumerate(A.looks):
        k = sort(l.name)
        if k and not l.name.startswith("leaf") and (k == "hedge" or sum(large.flats(q)[2][(q["M"] == i) & (q["N"][:, :, 2].mean(1) > .5)].sum() for q in A.parts.values()) < LAWN): out[i] = k
    return out
def shrink(A):
    """Makes room for the leaves: every hedge gets smaller on all sides, and only then is it laid out and painted."""
    A.green = leafy(A); A.beds = []
    for i, k in A.green.items():
        if k == "hedge": A.looks[i].factor = [v * .22 for v in A.looks[i].factor[:3]] + [1.]  # hardly any light gets between the leaves
    for me, q in A.parts.items():
        for i, k in A.green.items():
            on = np.flatnonzero(q["M"] == i)
            if not len(on): continue
            P = q["P"][on].astype(float); F, area = large.flats({"P": P})[1:]; A.beds.append((k, P, F, area))
            if k == "lawn": continue
            part = large.pieces({"P": q["P"][on]})[0]; new = P.copy()
            for p in np.unique(part): r = part == p; lo, hi = P[r].reshape(-1, 3).min(0), P[r].reshape(-1, 3).max(0); size = np.maximum(hi - lo, 1e-6); new[r] = (lo + hi) / 2 + (P[r] - (lo + hi) / 2) * np.maximum(size - 2 * INSIDE, size * .4) / size - (0, 0, 0)
            new[..., 2] = np.minimum(new[..., 2], P[..., 2]); q["P"] = q["P"].copy(); q["P"][on] = new.astype(np.float32)
def grown(A):
    """The leaves as one more object, or None."""
    if not A.beds: return None
    LEVEL[0] = 0; q = np.random.default_rng(5); out, made = [], {}
    for k, P, F, area in A.beds:
        use = F[:, 2] > (.5 if k == "lawn" else -.92); P, F, area = P[use], F[use], area[use]; n = int(area.sum() * (620 if k == "lawn" else 560 if area.sum() > 3 else 900)); n = min(n, 16000)
        if not n: continue
        if k not in made: made[k] = atlas("leaf_" + k, blades() if k == "lawn" else twigs())
        t = q.choice(len(P), n, p=area / area.sum()); a, b = q.random(n), q.random(n); s = a + b > 1; a, b = np.where(s, 1 - a, a), np.where(s, 1 - b, b); at = P[t, 0] + (P[t, 1] - P[t, 0]) * a[:, None] + (P[t, 2] - P[t, 0]) * b[:, None]; N = F[t]
        if k == "lawn": out.append(cards(at - UP * .004, UP + q.normal(0, .22, (n, 3)) * (1, 1, 0), (.12, .08), "leaf_lawn", 4, 7, .25, None, .85, (1, 1), 3.))
        else: way = smooth_unit(N * .8 + UP * .40 + q.normal(0, .60, (n, 3))); out.append(cards(at - N * (INSIDE + .040 + .02 * q.random(n)[:, None]), way, (.13, .13), "leaf_hedge", 4, 8, .20, P.reshape(-1, 3).mean(0) - (0, 0, .4), .55, (2, 1), .9))
    if not out: return None
    o = to_object(A.name + "_plants", bag(*out)); say("greenery:", sum(len(p.P) for p in out), "triangles of leaves"); return o
def redraw(A):
    """Leaf pictures of climbing plants, with the same layout as before."""
    for l in A.looks:
        if l.group == "leaf" and re.match(r"leaf_(round|fine)$", l.name): old = bpy.data.materials.get(l.name); old.name = l.name + "_before"; atlas(l.name, round_twig())
import bpy
