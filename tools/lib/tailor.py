"""Coats and jackets: two fronts that hang open or are held by a button, a back, two sleeves, lapels, and a collar that lies folded around the neck.
A coat is cut like a shirt (wardrobe.py), only wider, and falls over the clothes that are already worn. Lapels and collar are laid on the draped cloth, like the shoulder straps in kit.py."""
import hashlib, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from body import Room, bent, triangles, unit
from garb import Garment, Piece, bow, line
from ground import F32, ss
from kit import Cloth, fine, rest
from shoes import outwards
from solid import LEVEL
from trims import grid
from wardrobe import around_all, filled, four, freed, kept, mark, pressed, shirt, tag
UP = np.array((0, 0, 1.))
def _spread(g, D, rounds, keep=None):
    """Lets a push fade out over the cloth around the places that were pushed."""
    I, J = g.edge; c = np.maximum(np.bincount(np.r_[I, J], minlength=g.n), 1)[:, None]
    for _ in range(rounds): m = np.stack([np.bincount(np.r_[I, J], np.r_[D[J, k], D[I, k]], g.n) for k in range(3)], 1) / c; m = m if keep is None else m * keep[:, None]; D = np.where((np.linalg.norm(m, axis=1) > np.linalg.norm(D, axis=1))[:, None], m, D)
    return D
def ironed(g, f, gap=.0022, turns=6):
    """Small pleats that lie across the shoulders after the fall are ironed out: there the cloth rests on the body and is smooth."""
    b = f.b; tree = BVHTree.FromPolygons(b.S.tolist(), triangles(b.Q).tolist()); names = [p.name for p in g.pieces]; flat_ = np.zeros(g.n, bool); flat_[g.who[np.isin(g.piece, [k for k, n in enumerate(names) if n.startswith(("front", "back", "sleeve"))])]] = True; flat_[g.who[np.isin(g.piece, [k for k, n in enumerate(names) if n.startswith(("collar", "fall"))])]] = False; j = b.j; high = min(j[f.at["upperarm_l"], 2], j[f.at["upperarm_r"], 2]) - .035; I, J = g.edge; count = []
    for _ in range(turns):
        N = g.normals(); i = np.flatnonzero(flat_ & (g.X[:, 2] > high)); near = [tree.find_nearest(Vector(x)) for x in g.X[i].tolist()]; n = np.array([q[1] for q in near]); k = ss(n[:, 2], .35, .6); bad = np.zeros(g.n); bad[i] = ((N[i] * n).sum(1) < .80) * (k > .5); count.append(int(bad.sum()))
        if not bad.any(): break
        for _ in range(7): bad = np.maximum(bad, .86 * (np.bincount(np.r_[I, J], np.r_[bad[J], bad[I]], g.n) > 0) * (bad < .1))
        g.smooth(60, .6, bad * flat_); i = i[bad[i] > 0]
        for q in i: x, m, _, _ = tree.find_nearest(Vector(g.X[q].tolist())); x, m = np.array(x), np.array(m); d = float((g.X[q] - x) @ m); g.X[q] += (m * (max(gap - d, 0) - max(d - .012, 0) * .5)).astype(F32)
        g.smooth(3, .5, bad * flat_)
    # what still stands up as a small peak is pressed down to the height of the cloth around it
    i = np.flatnonzero(flat_ & (g.X[:, 2] > high)); near = [tree.find_nearest(Vector(x)) for x in g.X[i].tolist()]; x, m = (np.array([np.array(q[c]) for q in near]) for c in (0, 1)); nape = float(j[f.at["neck_01"]][2]); soft = np.zeros(g.n); soft[i] = np.maximum(ss(m[:, 2], .30, .55), ss(g.X[i, 2], nape - .060, nape - .035)); D = np.zeros(g.n); D[i] = ((g.X[i] - x) * m).sum(1); on = np.zeros(g.n); on[i] = 1; E = D.copy(); c = np.maximum(np.bincount(np.r_[I, J], np.r_[on[J], on[I]], g.n), 1)
    for _ in range(max(8, round(70 * (.007 / g.step) ** 2))): E = np.where(on > 0, .4 * E + .6 * np.bincount(np.r_[I, J], np.r_[(E * on)[J], (E * on)[I]], g.n) / c, E)
    high_ = np.maximum(D - E - .0005, 0) * soft; g.X[i] -= (m * high_[i][:, None]).astype(F32); g.smooth(5, .5, soft * flat_); print("FOLK peaks on the shoulders pressed down, millimetres:", round(float(high_.max() * 1000), 1), int((high_ > .001).sum()), flush=True)
    print("FOLK pleats on the shoulders:", count, flush=True); return g
def righted(g, f, gap=.0022, turns=8):
    """Where a sleeve or the trunk was caught in itself, the cloth shows its inside: such places are drawn smooth until they look outwards again. The best of the turns stays."""
    b = f.b; j = b.j; tree = BVHTree.FromPolygons(b.S.tolist(), triangles(b.Q).tolist()); names = [p.name for p in g.pieces]; of = lambda *n: np.unique(g.who[np.isin(g.piece, [k for k, q in enumerate(names) if q.startswith(n)])]); I, J = g.edge; count = []; way = np.zeros((g.n, 3)); on = np.zeros(g.n, bool); free = np.ones(g.n, bool); free[of("collar", "fall", "cuff")] = False; armpit = min(j[f.at["upperarm_l"], 2], j[f.at["upperarm_r"], 2]) - .09; best = g.X.copy()
    for turn in range(turns):
        X = g.X.astype(float); on[:] = False; i = of("front", "back"); way[i] = unit((X[i] - (0, float(j[f.at["pelvis"]][1]), 0)) * (1, 1, 0)); on[i] = X[i, 2] < armpit
        for q in "lr":
            i = of("sleeve_" + q); A, B, C = (j[f.at[n + q]] for n in ("upperarm_", "lowerarm_", "hand_")); near = []
            for a, e in ((A, B), (B, C)): t = np.clip(((X[i] - a) @ (e - a)) / ((e - a) @ (e - a)), 0, 1); near.append(a + t[:, None] * (e - a))
            far = [np.linalg.norm(X[i] - c, axis=1) for c in near]; c = np.where((far[0] < far[1])[:, None], *near); way[i] = unit(X[i] - c); on[i] = (X[i] - A) @ unit((B - A)[None])[0] > .045
        bad = ((g.normals() * way).sum(1) < -.30) & on & free; count.append(int(bad.sum()))
        if count[-1] <= min(count): best = g.X.copy()
        if not count[-1] or turn == turns - 1 or (len(count) > 3 and count[-1] > 1.5 * min(count)): break
        bad = bad.astype(float)
        for _ in range(9 + 3 * turn): bad = np.maximum(bad, .88 * (np.bincount(np.r_[I, J], np.r_[bad[J], bad[I]], g.n) > 0) * (bad < .1))  # what does not open is taken in a wider ring
        g.smooth(90 + 60 * turn, .6, bad * free)
        for q in np.flatnonzero(bad * free > 0): x, m, _, _ = tree.find_nearest(Vector(g.X[q].tolist())); x, m = np.array(x), np.array(m); d = float((g.X[q] - x) @ m); g.X[q] += (m * max(gap - d, 0)).astype(F32)
        g.smooth(2, .5, bad * free)
    g.X = best; print("FOLK cloth inside out:", count, flush=True); return g
def cleared(g, f, parts, gap=.0024, steps=120, top=.34, hold=()):
    """The hems of trousers fall once more, over the true shape of the shoes with their laces and heels, so that nothing looks through the cloth. Laces are thinner than the threads of the cloth lie apart, so they count as thicker than they are. parts = [(points, triangles)] of the standing person; hold = points that stay where they are, because the leg hides them."""
    stout = .0024 * np.vstack([np.zeros((1, 3)), np.eye(3), -np.eye(3)]); solids = [(f.b.S, f.b.Q)]; side = [float(v[:, 0].mean()) > 0 for v, _ in parts]
    for q in (True, False):
        P = np.concatenate([np.vstack([v, v[t].mean(1)]) if len(v) > 400 else np.concatenate([v + o for o in stout]) for (v, t), s in zip(parts, side) if s == q]); c = f.b.j[f.at["foot_l" if q else "foot_r"]][:2]; solids.append(filled(P, c, 200, .004))
    X = g.X[g.X[:, 2] < top]; R = around_all(solids, .004, (np.r_[X[:, :2].min(0) - .05, X[:, 2].min() - .05], np.r_[X[:, :2].max(0) + .05, top + .03]), .025); fixed = np.union1d(np.flatnonzero(g.X[:, 2] > top - .02), np.asarray(hold, int)); inside = int((R(g.X[g.X[:, 2] < top - .02])[0] < 0).sum()); pressed(g, fixed, lambda: g.settle([(R, gap, None)], steps, 2, soft=.022, start=.004, calm=.97)); g.V[:] = 0
    print("FOLK hems in the shoes, before and after:", inside, int((R(g.X[g.X[:, 2] < top - .02])[0] < 0).sum()), flush=True); return g
def even_edge(g, edges, reach=.022, rounds=60, hold=(), closed=True):
    """Draws the edge of an opening smooth: the edges follow each other as one line, hold = numbers of edges whose first point stays where it is (the tip of a V). The cloth beside the line follows it."""
    line = np.concatenate([g.rim[e][:-1] for e in edges]); who = g.who[line]; n = len(who); P = g.X[who].astype(float); Q = P.copy(); keep = np.ones(n); first = np.cumsum([0] + [len(g.rim[e]) - 1 for e in edges])
    for k in hold: far = np.abs(np.arange(n) - first[k]); keep = np.minimum(keep, np.clip(np.minimum(far, n - far) / 3., 0, 1))
    for _ in range(rounds): M = .5 * Q + .25 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)); Q = Q + (M - Q) * keep[:, None]
    t = _tree(P); D = Q - P
    for i in range(g.n):
        _, k, far = t.find(g.X[i].tolist())
        if far < reach: g.X[i] = g.X[i] + D[k] * (1 - far / reach) ** 2 * (1 + 2 * far / reach)
    return g
def off_skin(g, f, throat, low, gap=.0024, rounds=5):
    """Lifts the cloth above the height `low` out of the skin: of the body, and of the neck as it is joined to it (Folk.throat). What was pushed takes the cloth beside it along."""
    trees = [BVHTree.FromPolygons(V.tolist(), np.asarray(T).tolist()) for V, T in ((f.b.S, triangles(f.b.Q)), throat[:2])]; who = np.flatnonzero(g.X[:, 2] > low); count = []
    for _ in range(rounds):
        D = np.zeros((g.n, 3))
        for t in trees:
            for i in who:
                x, m, _, far = t.find_nearest(Vector((g.X[i] + D[i]).tolist()), .03)
                if x is None: continue
                m = np.array(m); d = float((g.X[i] + D[i] - np.array(x)) @ m)
                if d < gap and (d > .5 * far or d < -.8 * far): D[i] += m * (gap - d)
        count.append(int((np.linalg.norm(D, axis=1) > .0002).sum())); g.X = (g.X + _spread(g, D, 3)).astype(F32)
        if not count[-1]: break
    print("FOLK cloth lifted out of the skin at the neck:", count, flush=True); return g
def hidden(c, over, keep=.040):
    """The part of a worn garment that lies under another one is left out, down to `keep` metres above the hem of the upper one: its edge would press through."""
    g = over["g"]; body = ~np.isin(np.array([p.name for p in g.pieces])[g.piece], [p.name for p in g.pieces if p.name.startswith(("sleeve", "cuff"))]); low = float(g.X[g.who[np.flatnonzero(body)]][:, 2].min()); k = c["S"][c["T"]][..., 2].min(1) < low + keep; c["T"], c["uv"] = c["T"][k], c["uv"][k]; return c
def beneath(c, over, margin=.022, gap=.0014, reach=.020):
    """What a garment that is worn below another one shows: all that is seen between the edges of the upper one, and `margin` metres more. The rest is left out, and what would look through the upper one is laid below it. Sleeves that the upper one hides are left out as a whole (without_sleeves)."""
    g = c["g"]; X = g.X.astype(float); N = g.normals(); top = np.zeros(g.n); np.maximum.at(top, c["who"], ((c["S"] - X[c["who"]]) * N[c["who"]]).sum(1)); tree = BVHTree.FromPolygons(over["S"].tolist(), over["T"].tolist()); side = [np.zeros(3), *(.45 * np.array(q, float) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]; low, high = over["S"].min(0) - .02, over["S"].max(0) + .02; near = ((X > low) & (X < high)).all(1); under = np.zeros(g.n, bool); deep = np.zeros(g.n)
    for i in np.flatnonzero(near):
        n = Vector(N[i]); o = Vector(X[i] + N[i] * top[i]); h = tree.ray_cast(o + n * .0004, -n, reach)
        if h[0] is not None: deep[i] = h[3] + gap; continue
        under[i] = sum(tree.ray_cast(o, Vector(unit(N[i] + d)), .08)[0] is not None for d in side) >= 6
    for _ in range(3): I, J = g.edge; deep = np.maximum(deep, .7 * np.bincount(np.r_[I, J], np.r_[deep[J], deep[I]], g.n) / np.maximum(np.bincount(np.r_[I, J], np.r_[deep[J] > 0, deep[I] > 0].astype(float), g.n), 1) * (under | (deep > 0)))
    c["S"] = c["S"] - (N * deep[:, None])[c["who"]]; seen = ~under & (deep == 0); keep = np.ones(g.n, bool); lost = _islands(g, seen & near, over["g"]); seen &= ~lost
    if seen.any(): t = _tree(X[seen]); keep = np.array([t.find(x)[2] for x in X.tolist()]) < margin
    k = keep[c["who"]][c["T"]].any(1)
    if c.get("bare_arms"): arm = np.zeros(g.n, bool); arm[g.who[np.array([p.name.startswith(("sleeve", "cuff")) for p in g.pieces])[g.piece]]] = True; k &= ~arm[c["who"]][c["T"]].any(1)
    print("FOLK", c["name"], "below", over["name"] + ":", int((deep > 0).sum()), "points laid deeper,", int(lost.sum()), "in patches that only poke through,", int((~k).sum()), "of", len(k), "triangles left out", flush=True); c["T"], c["uv"] = c["T"][k], c["uv"][k]; return c
def _islands(g, seen, over, far=.035):
    """Which of the points `seen` belong to a patch that lies nowhere near an edge of the garment above: there the lower one only pokes through a fold."""
    T = over.who[over.T]; E, times = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True); rim = _tree(over.X[np.unique(E[times == 1])]); I, J = g.edge; k = seen[I] & seen[J]; I, J = I[k], J[k]; name = np.arange(g.n)
    while True:
        new = name.copy(); np.minimum.at(new, I, name[J]); np.minimum.at(new, J, name[I]); new = new[new]
        if (new == name).all(): break
        name = new
    who = np.flatnonzero(seen); fine_ = np.zeros(g.n, bool); fine_[name[who[np.array([rim.find(x)[2] for x in g.X[who].tolist()]) < far]]] = True; out = np.zeros(g.n, bool); out[who] = ~fine_[name[who]]; return out
def _tree(P):
    t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); return t
def _seam(g):
    """The points where the sleeves are sewn on."""
    arm = np.array([p.name.startswith("sleeve") for p in g.pieces])[g.piece[g.T[:, 0]]]; a, b = np.zeros(g.n, bool), np.zeros(g.n, bool); a[g.who[g.T[arm]]] = True; b[g.who[g.T[~arm]]] = True; return a & b
def _armless(g, far=.05):
    """The points of a garment that stay when its sleeves and the cloth around the armholes are taken away."""
    t = _tree(g.X[_seam(g)]); arm = np.zeros(g.n, bool); arm[g.who[np.array([p.name.startswith("sleeve") for p in g.pieces])[g.piece]]] = True; return ~arm & (np.array([t.find(x)[2] for x in g.X.tolist()]) > far)
def sleeveless(c):
    """The triangles of a worn garment without its sleeves, as numbers of the points of its cloth."""
    g = c["g"]; T = g.who[g.T]; return T[_armless(g)[T].all(1)] if c.get("bare_arms") else T
def without_sleeves(c):
    """Short sleeves that a coat hides are left out, with the cloth around the armholes: their wide hems would hold up the sleeves of the coat, and nobody sees them."""
    c["bare_arms"] = True
def unpinched(g, f, inside, gap=.004, reach=.115):
    """Cloth that was pinched behind the armpits while the arms came down is laid out anew. A pinch is where the cloth looks elsewhere than its surroundings do: it is taken out, the cloth closes over the body like a skin, and the way over to the calm cloth is made soft. inside = [(points, triangles)] that it lies on."""
    I, J = g.edge; T = g.who[g.T]; E, times = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True); free = np.ones(g.n); free[E[times == 1]] = 0; t = _tree(g.X[_seam(g)]); far = np.array([t.find(x)[2] for x in g.X.tolist()]); P, M = [], []; count = []
    for V, F in inside: F = np.asarray(F)[:, :3]; m = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); P.append(V[F].mean(1)); M.append(m)
    P, M = np.concatenate(P), np.concatenate(M); below = _tree(P)
    def off(who):
        i = np.flatnonzero(who > .05); near = [below.find_n(x, 3) for x in g.X[i].tolist()]; q = np.array([[a[1] for a in n] for n in near]); d = np.array([n[0][2] for n in near]); N = g.normals()[i]; h = ((g.X[i][:, None] - P[q]) * M[q]).sum(-1).mean(1); g.X[i] += (N * (np.clip(gap - h, 0, .012) * (d < .03) * ((M[q].mean(1) * N).sum(1) > .3))[:, None]).astype(F32)
    for _ in range(2):
        N, X = g.normals(), g.X.copy(); g.smooth(60, .6, free); bad = ((g.normals() * N).sum(1) < .55) & (far < reach + .005) & (free > 0); g.X = X; count.append(int(bad.sum()))
        if count[-1] < 5: break
        ring = np.where(bad, 0, 99)
        for k in range(24): ring = np.where((ring == 99) & (np.bincount(np.r_[I, J], np.r_[ring[J] <= k, ring[I] <= k], g.n) > 0), k + 1, ring)
        core = np.clip((11 - ring) / 4, 0, 1) * free * np.clip((reach - far) / .03, 0, 1); wide = np.clip((24 - ring) / 14, 0, 1) * free * np.clip((reach - far) / .05, 0, 1)
        for _ in range(6): g.smooth(40, .7, core); off(core)
        for _ in range(4): g.smooth(12, .6, wide); off(wide)
        g.smooth(3, .5, wide)
    print("FOLK points in pinched cloth:", count, flush=True); return g
def coat(f, ease=.24, long=.80, sleeve=1.03, wide=.29, fit=.35, deep=.30, lap=.018, away=.0, neck=.012, drop=.016, room=.014):
    """The pieces of a coat. deep = from the shoulder down to where the lapels break and the first button sits, lap = how far a front reaches over the middle, away = how far the fronts are cut back at the hem, room = how far from the body it begins to fall."""
    pieces, seams = shirt(f, ease=ease, long=long, sleeve=sleeve, wide=wide, fit=fit, stand=0, neck=neck, drop=drop); front, back = pieces[:2]; E = dict(zip(front.names, front.edges)); L = front.L; N = float(E["shoulder_a"][-1, 0]); W = float(E["hem"][-1, 0]); yb = L - deep; cx, cy = f.J("neck_01")[:2]
    def further(place, more):
        def go(x, y): P = place(x, y); d = P[:, :2] - (0, cy); P[:, :2] += unit(np.column_stack([d, np.zeros(len(d))]))[:, :2] * ((room + more) * ss(L - y, .02, .16))[:, None]; return P
        return go
    roll = bow((-lap, yb), (-lap + (N + lap) * .40, yb + deep * .46), (N * .80, L - deep * .20), (N, L)); hem = lambda s: line((-lap + away, 0), (W, 0)) if s > 0 else line((-W, 0), (lap - away, 0)); m = np.array((-1, 1))
    left = Piece("front_l", [("hem", hem(1)), ("side_a", E["side_a"]), ("arm_a", E["arm_a"]), ("shoulder_a", E["shoulder_a"]), ("vee", roll[::-1]), ("open", bow((-lap, yb), (-lap, yb * .55), (-lap + away * .25, yb * .22), (-lap + away, 0)))], further(front.place, .004))
    right = Piece("front_r", [("hem", hem(-1)), ("open", bow((lap - away, 0), (lap - away * .25, yb * .22), (lap, yb * .55), (lap, yb))), ("vee", roll * m), ("shoulder_b", E["shoulder_b"]), ("arm_b", E["arm_b"]), ("side_b", E["side_b"])], further(front.place, 0.)); back.place = further(back.place, 0.)
    swap = {("front", "side_a"): "front_l", ("front", "shoulder_a"): "front_l", ("front", "arm_a"): "front_l", ("front", "side_b"): "front_r", ("front", "shoulder_b"): "front_r", ("front", "arm_b"): "front_r"}; seams = [tuple((swap.get(tuple(e), e[0]), e[1]) for e in s[:2]) for s in seams]; pieces = [left, right, *pieces[1:]]
    for q, sg in ((left, 1), (right, -1)): q.roll = roll if sg > 0 else roll * m; q.side = sg; q.L = L; q.yb = yb; q.lap = lap
    return pieces, seams
def drape_coat(f, pieces, seams, worn, size=.020, soft=.026, gap=.0022, closed=(), say=0):
    """Lets a coat fall over the clothes `worn` (what Folk.wear gives). closed = the heights of the buttons that hold the fronts together."""
    inner = [(c["g"].X.astype(float), sleeveless(c)) for c in worn]; own = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:6]; cut = [float(np.linalg.norm(np.diff(np.vstack(p.edges), axis=0), axis=1).sum()) for p in pieces]
    return kept(f.b.name + "_coat" + tag(*cut, soft, *closed) + "_" + own + mark(f, inner), lambda: Garment(pieces, seams, size), lambda g: _drop_coat(f, g, worn, soft, gap, closed, say))
def _drop_coat(f, g, worn, soft, gap, closed, say):
    b = f.b; low = float(g.X[:, 2].min()) - .10; below = []
    for c in worn: bone, share = four(c["W"]); below.append((b.back(c["g"].X.astype(float), bone, share), sleeveless(c), bone, share))
    def room(t, h):
        E, j = f.posed(t); V = bent(b.V, b.bone, b.share, E, b.J, j); k = f.head[b.Q].mean(1) < .6; lo, hi = V[f.head < .5].min(0) - .08, V[f.head < .5].max(0) + .08; lo[2] = max(lo[2], low); hi[2] = f.top + .12; return around_all([(V, b.Q[k]), *((bent(X, bone, share, E, b.J, j), T) for X, T, bone, share in below)], h, (lo, hi)), (E, j)
    names = [p.name for p in g.pieces]; outer = g.points("front_l"); L_ = names.index("front_l"); wide = np.full(g.n, gap, F32)
    def over(i, state={}):
        """The left front lies on the right one."""
        if i % 30 == 10:
            T = g.who[g.T[g.piece[g.T[:, 0]] == names.index("front_r")]]; X = g.X[T].reshape(-1, 3); k = X[:, 0] > -.10; T = T[k.reshape(-1, 3).all(1)]
            if len(T): q = g.X[T].reshape(-1, 3); rooms[1:] = [(Room(g.X.astype(float), np.column_stack([T, T[:, 2]]), .008, reach=.03, box=(q.min(0) - .035, q.max(0) + .035)), .0026, near_)]
    def points():
        x = np.full(g.n, 9.); k = g.piece == L_; np.minimum.at(x, g.who[k], g.flat[k, 0]); i = np.flatnonzero(x < .06); aim = None
        if closed:
            I, P = [], []
            for y in closed:
                both = [np.flatnonzero((g.piece == names.index(n)) & (np.hypot(g.flat[:, 0], g.flat[:, 1] - y) < g.step * 1.3)) for n in ("front_r", "front_l")]; mid = np.mean([g.X[g.who[q]].mean(0) for q in both], 0); d, n = rooms[0][0](mid[None].astype(F32)); mid = mid + n[0] * max(0., gap + .003 - float(d[0]))
                for q, more in zip(both, (0., .0034)): w = g.who[q]; I.append(w); P.append(g.X[w] + (mid + n[0] * more - g.X[w].mean(0)))
            aim = (np.concatenate(I), np.concatenate(P).astype(F32), .20)
        return i, aim
    R, (E0, j0) = room(0., .008); rooms = [(R, wide, None)]; g.settle(rooms, 140, 2, start=.03, calm=.97, pull=.010, soft=soft, say=say); bone, share = four(f.shares(g.X, rounds=14, edges=g.edge))
    for t in (.3, .6, .85, 1.):
        R, (E, j) = room(t, .008); at = np.linalg.solve(np.einsum("nk,nkij->nij", share, E0[bone]), (g.X - np.einsum("nk,nki->ni", share, j0[bone] - np.einsum("nkij,nkj->nki", E0[bone], b.J[bone])))[..., None])[..., 0]; g.X = bent(at, bone, share, E, b.J, j).astype(F32); g.V[:] = 0; E0, j0 = E, j; rooms = [(R, gap, None)]
        for _ in range(1 if t < 1 else 4): near_, aim = points(); g.settle(rooms, 70, 2, start=.01, calm=.98, pull=.008, soft=soft, aim=aim, after=lambda g, i: over(i) if closed else None, say=say)
    R, _ = room(1., .006); own = f.rooms(1., .006)[0]; caught = []
    for n in (260, 140)[:2 if LEVEL[0] == 0 else 1]:
        g.finer(); caught.append(freed(f, g, own)); rooms = [(R, gap, None)]
        for part in (n // 3, n // 3, n - 2 * (n // 3)): near_, aim = points(); g.settle(rooms, part, 2, soft=soft, aim=aim, after=lambda g, i: over(i) if closed else None, say=say)
    E, j = f.posed(1.); unpinched(g, f, [(bent(b.V, b.bone, b.share, E, b.J, j), triangles(b.Q)), *((bent(X, bone, share, E, b.J, j), T) for X, T, bone, share in below)]); g.smooth(2, .4); print("FOLK coat", g.n, "points, caught in folds:", caught, "threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True); return g
# ---------------------------------------------------------------- lapels and collar
def _on(c, piece, P):
    """The places on the draped cloth of points of a piece: (points, outwards, shares of the bones)."""
    g = c["g"]; k = [p.name for p in g.pieces].index(piece); t = g.T[g.piece[g.T[:, 0]] == k]; a, u, v = g.flat[t[:, 0]], g.flat[t[:, 1]] - g.flat[t[:, 0]], g.flat[t[:, 2]] - g.flat[t[:, 0]]; det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; X, N, W = [], [], []
    for p in P: d = p - a; r = (d[:, 0] * v[:, 1] - d[:, 1] * v[:, 0]) / det; s = (u[:, 0] * d[:, 1] - u[:, 1] * d[:, 0]) / det; i = int(np.argmax(np.minimum(np.minimum(r, s), 1 - r - s))); w = np.clip((1 - r[i] - s[i], r[i], s[i]), 0, 1); w /= w.sum(); q = g.who[t[i]]; X.append(w @ g.X[q]); N.append(w @ c["N"][q]); W.append(w @ c["W"][q])
    return np.array(X, float), unit(np.array(N)), np.array(W)
def _calm(H, times, rows=True):
    """Evens out a net of points (along, across, 3) without moving its edges."""
    for _ in range(times):
        H[1:-1] = .5 * H[1:-1] + .25 * (H[:-2] + H[2:])
        if rows: H[:, 1:-1] = .5 * H[:, 1:-1] + .25 * (H[:, :-2] + H[:, 2:])
    return H
def _skin(H, mid):
    """Triangles of a net of points, all looking away from mid (a function of the points)."""
    n, m = H.shape[:2]; T = grid(n, m, closed=False); V = H.reshape(-1, 3); q = V[T]; good = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * mid.reshape(-1, 3)[T[:, 0]]).sum(); return V, T if good > 0 else T[:, ::-1]
def lapels(p, c, inside, wide=.078, gorge=(.90, .78), stand=.027, fall=.050, notch=35., trim="coat_trim", thick=.0022):
    """The two lapels and the collar of the coat c. inside = what is worn below it, wide = width of a lapel, gorge = where the seam between lapel and collar begins at the fold and where it ends at the tip (shares of the fold)."""
    g = c["g"]; out = []; s = Cloth(c); under = Cloth(*inside); nu, nv = fine(52, 16), fine(14, 6); ends = {}
    for q in g.pieces[:2]:
        E = q.roll; far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at = lambda x, E=E, far=far: np.stack([np.interp(np.asarray(x) * far[-1], far, E[:, i]) for i in (0, 1)], -1); t = unit(np.r_[E[-1] - E[0], 0.])[:2]; n = np.array((t[1], -t[0])) * (1 if q.side > 0 else -1); u = np.linspace(0, 1, nu) ** .9; v = np.r_[0, np.linspace(.03, 1, nv - 1)]; h = u ** .74 * (1 + .10 * np.sin(np.pi * u)); S = gorge[0] - (gorge[0] - gorge[1]) * v
        flat = at(u[:, None] * S[None]) + n * (v[None] * wide * h[:, None])[..., None]; X, N, W = (a.reshape(nu, nv, -1) for a in _on(c, q.name, flat.reshape(-1, 2))); d = v[None] * wide * h[:, None]; X = _calm(X, fine(6, 2)); N = unit(_calm(N, fine(10, 4)).reshape(-1, 3)).reshape(nu, nv, 3); lift = thick + (.0024 * np.exp(-(d / .012) ** 2)); lift = lift * ss(u, 0, .05)[:, None]; inn = unit(np.repeat((X[:, 2] - X[:, 0])[:, None], 1, 1).reshape(-1, 3) + 1e-9).reshape(nu, 3); inn = _calm(inn[:, None], 8, False)[:, 0]; k = ss(u, 0, .05)[:, None]; body = X + N * lift[..., None]; X0, N0 = X[:, 0], N[:, 0]
        H = np.stack([X0 - N0 * .0010, X0 - (inn * .0016 - N0 * .0004) * k, X0 - (inn * .0020 - N0 * .0020) * k, X0 - (inn * .0008 - N0 * .0038) * k, *(body[:, i] for i in range(1, nv)), X[:, -1] + (N[:, -1] * .0004)], 1); Z = np.stack([-N0, -inn, -inn, N0, *(N[:, i] for i in range(1, nv)), unit(X[:, -1] - X[:, -2] + 1e-9)], 1); w = np.stack([W[:, 0]] * 4 + [W[:, i] for i in range(1, nv)] + [W[:, -1]], 1); H = np.concatenate([H, H[-1:] - np.stack([N[-1, 0]] * 4 + [N[-1, i] for i in range(1, nv)] + [N[-1, -1] * .1], 0)[None] * (thick * .9)]); Z = np.concatenate([Z, Z[-1:]]); w = np.concatenate([w, w[-1:]]); V, T = _skin(H, Z); x = np.r_[0, .01, .02, .03, .04 + .92 * v[1:], .98]; y = np.r_[u, 1.01] * .62 + .02; U = np.stack(np.broadcast_arrays(x[None], y[:, None]), -1).reshape(-1, 2); out.append(rest(p, trim, V, T, U[T].clip(.002, .998), w.reshape(len(V), -1))); a = at(np.array([gorge[0]]))[0]; z = at(np.array([gorge[1]]))[0] + n * wide; way = _on(c, q.name, np.stack([a, a + (z - a) * .35]))[0]; ends[q.name] = (_on(c, q.name, at(np.linspace(gorge[0], 1, 9)))[0], unit(way[1] - way[0]))
    # the way of the collar: up the fold of one front, around the neck, and down the other one
    back = g.X[g.who[np.concatenate([g.rim[("back", "neck_a")], g.rim[("back", "neck_b")][1:]])]].astype(float); (Pl, Dl), (Pr, Dr) = ends["front_l"], ends["front_r"]; back = back if np.linalg.norm(back[0] - Pl[-1]) < np.linalg.norm(back[-1] - Pl[-1]) else back[::-1]; path = np.vstack([Pl[:-1], back, Pr[::-1][1:]]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; keep = np.r_[True, np.diff(far) > 1e-6]; path, far = path[keep], far[keep]; n = fine(120, 40); s_ = np.linspace(0, far[-1], n); Q = np.stack([np.interp(s_, far, path[:, i]) for i in range(3)], 1); Q = _calm(Q[:, None], fine(16, 4), False)[:, 0]; end = np.minimum(s_, far[-1] - s_); J = p.b.j; axis = unit(unit(J[p.at["head"]] - J[p.at["neck_01"]]) + UP); mid = J[p.at["neck_01"]]; O = Q - mid; O = unit(O - axis * (O @ axis)[:, None]); k = ss(end, .005, .085)[:, None]; D = np.where((np.arange(n) < n / 2)[:, None], Dl, Dr) * (1 - k) + O * k; D = _calm(unit(D)[:, None], 6, False)[:, 0]; up = unit(np.gradient(Q, axis=0)); up *= np.where(np.arange(n) < n / 2, 1, -1)[:, None]
    m = fine(20, 9); step = fall / m; M, NN, WW = [Q], [], []; X, N, w = s.near(Q); NN.append(N); WW.append(w); turn = math.radians(notch) * ss(end, .040, .0)
    for i in range(m):
        D = unit(D - N * (D * N).sum(1, keepdims=True)); a = turn / (m * .5) * ((i + 1) / m > .5); T_ = unit(up - N * (up * N).sum(1, keepdims=True)); D = unit(D * np.cos(a)[:, None] + T_ * np.sin(a)[:, None]); X, N, w = s.near(M[-1] + D * step); X = _calm(X[:, None], 1, False)[:, 0]; N = unit(_calm(N[:, None], 4, False)[:, 0]); D = unit(X - M[-1] + 1e-9); M.append(X); NN.append(N); WW.append(w)
    M, NN, WW = np.stack(M, 1), np.stack(NN, 1), np.stack(WW, 1); es = np.arange(m + 1) * step; h = stand * ss(end, .012, .095); r = .0024; a_ = np.arange(n); wide_ = fall - 0.006 * ss(end, .05, .15); per = (s_[1] / .00375); mild = lambda metres: max(1, round(2 * (metres / s_[1]) ** 2)); free = ss(end, .015, .060)
    def even(P, metres):
        """A line around the neck drawn even: how far out it runs and how high. Its places around the neck stay."""
        R_ = P - mid; hgt = R_ @ axis; flat_ = R_ - axis * hgt[:, None]; rad = np.linalg.norm(flat_, axis=1); o = flat_ / rad[:, None]; k = mild(metres); G = np.stack([rad, hgt], 1)[:, None]; G = _calm(G.copy(), k, False)[:, 0]; new = mid + o * G[:, :1] + axis * G[:, 1:]; return P + (new - P) * free[:, None]
    def on(e):
        """The place e metres down the cloth from the neck: (point, outwards, shares of the bones)."""
        i = np.clip(e, 0, es[-1] - 1e-6) / step; j = i.astype(int); q = (i - j)[:, None]; return M[a_, j] * (1 - q) + M[a_, j + 1] * q, unit(NN[a_, j] * (1 - q) + NN[a_, j + 1] * q), WW[a_, j] * (1 - q) + WW[a_, j + 1] * q
    # the collar is stiffer than the coat: its fold and its edge are even lines around the neck, and the leaf spans the hollows between them
    fold = even(Q, 0.034) + axis * h[:, None]; gap = np.linalg.norm(M - fold[:, None], axis=2); far_ = np.empty(n)
    for i in range(n): j = int(np.argmax(gap[i] >= wide_[i])) if (gap[i] >= wide_[i]).any() else m; j = max(j, 1); far_[i] = es[j - 1] + step * np.clip((wide_[i] - gap[i, j - 1]) / max(gap[i, j] - gap[i, j - 1], 1e-6), 0, 1)
    far_ = _calm(far_[:, None, None].copy(), mild(.012), False)[:, 0, 0]; L_, NL, _ = on(far_); L_ = even(L_ + NL * thick, 0.034 * .7)
    for _ in range(4): X, N, _ = s.near(L_); d = ((L_ - X) * N).sum(1); L_ = even(L_ + N * np.maximum(thick * .9 - d, 0)[:, None], .008)
    w = (1 - ss(h, 0, .012))[:, None]; N0 = NN[:, 0]; A = unit(axis * (1 - w) + N0 * w); down = L_ - fold; look = np.cross(np.gradient(L_ + fold, axis=0), down); look = unit(look * np.sign((look * (N0 + O)).sum(1, keepdims=True))); rows, looks, share = [], [], []
    def put(P, N, w): rows.append(P); looks.append(N); share.append(w)
    for q in np.linspace(0, 1, fine(6, 3)): put(Q * (1 - q) + fold * q - O * .0012 * q + A * .0002, -O, WW[:, 0])
    for a in np.linspace(math.pi, 0, fine(7, 4))[1:]: put(fold + O * (r * (1 + math.cos(a)) - .0012 * (a > 3)) + A * (thick * .5 + r * math.sin(a)), O * math.cos(a) + A * math.sin(a), WW[:, 0])
    top = rows[-1]; bend = (.0060 * ss(end, .03, .09))[:, None]
    for q in np.linspace(0, 1, fine(16, 7))[1:]: e = 2 * r + np.maximum(far_ - 2 * r, 0) * q; P0, N, W0 = on(e); lying = P0 + N * thick * (1 + .6 * (1 - q)); P = top * (1 - q) + L_ * q + look * bend * math.sin(math.pi * q ** .75); k = ss(end, .020, .075)[:, None]; put(lying * (1 - k) + P * k, unit(N * (1 - k) + look * k), W0)
    P0, N, W0 = on(far_ + .0002); put(rows[-1] - looks[-1] * (thick - .0003), O, W0); H, Z, w = np.stack(rows, 1), np.stack(looks, 1), np.stack(share, 1); first = fine(6, 3) + fine(7, 4) - 1; reach = max(1, round(.022 / s_[1])); shifts = [(k, (1 - (k / (reach + 1)) ** 2) ** 2) for k in range(-reach, reach + 1)]
    for turn_ in range(6):  # out of the coat and of the collar below it: what is pushed takes its surroundings along
        flat_ = H.reshape(-1, 3); push = np.zeros((len(flat_), 3)); row = np.tile(np.arange(H.shape[1]), n)
        for c_, least, near_ in ((s, thick * .8, .018), (under, .0014, .020)): X, N, _ = c_.near(flat_); d = ((flat_ - X) * N).sum(1); far = np.linalg.norm(flat_ - X, axis=1); push = (np.maximum(least - d, 0) * ((np.abs(d) < near_) & ((np.abs(d) > .85 * far) | (far < .0012)) & (row >= first) & (row < H.shape[1] - 1)))[:, None] * N + push  # beyond the edge of the cloth is not inside it
        push = push.reshape(H.shape); size = np.linalg.norm(push, axis=2); best = push.copy(); most = size.copy()
        if size.max() < 2e-5: break
        if turn_ < 5:
            for k, f_ in shifts: j = np.clip(a_ + k, 0, n - 1); c2 = size[j] * f_; more = c2 > most; best[more] = (push[j] * f_)[more]; most = np.maximum(most, c2)
            for _ in range(fine(3, 1)): side = np.maximum(np.pad(most, ((0, 0), (1, 1)))[:, :-2], np.pad(most, ((0, 0), (1, 1)))[:, 2:]) * .85; up_ = np.where((np.pad(most, ((0, 0), (1, 1)))[:, :-2] > np.pad(most, ((0, 0), (1, 1)))[:, 2:])[..., None], np.roll(best, 1, 1), np.roll(best, -1, 1)) * .85; more = side > most; best[more] = up_[more]; most = np.maximum(most, side)
            best = _calm(best, fine(6, 2)); best[:, :first] = 0
        H = H + best; H[:, -1] = H[:, -2] - Z[:, -2] * (thick - .0003)
    print("FOLK collar: pushed out of the coat, millimetres:", round(float(size.max() * 1000), 2), flush=True)
    H[1:-1, first + 1:-2] = _calm(H.copy(), 1)[1:-1, first + 1:-2]
    V, T = _skin(H, Z); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H[n // 2], axis=0), axis=1))]; U = np.stack(np.broadcast_arrays((x / x[-1] * .96 + .02)[None], (np.linspace(.03, .97, n))[:, None]), -1).reshape(-1, 2); out.append(rest(p, trim, V, T, U[T].clip(.002, .998), w.reshape(len(V), -1)))
    for j in (0, n - 1):  # the narrow ends of the collar
        a = H[j]; X, N, _ = s.near(a); b_ = X + N * .0003; V = np.vstack([a, b_]); T = grid(2, len(a), closed=False); T = outwards(V, T, np.tile(H[abs(j - 3)].mean(0), (len(V), 1))); U = np.column_stack([np.tile(x / x[-1] * .96 + .02, 2), np.full(len(V), .03 if j == 0 else .97)]); out.append(rest(p, trim, V, T, U[T].clip(.002, .998), np.tile(w[j], (2, 1))))
    return out
