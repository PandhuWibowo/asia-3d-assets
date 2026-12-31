"""A headscarf that is really draped: a cloth cut like a part of a cone, sewn together below the chin, held around the face, and left to fall over head, shoulders, and chest."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import Room, unit
from cloths import even_colour
from garb import Garment, Piece
from solid import LEVEL
from tailor import beneath
from wardrobe import around_all, four, kept, mark, solid, ss, tag
def face_line(W, T, high=.058, wide=.0705, low=.106, n=181, lift=.0030):
    """The line around the face, from below the chin over temple and forehead back to the chin, on the skin of the head (seen from between the eyes): the first and the last point are the same."""
    a = np.linspace(-math.pi, math.pi, n); mid = (high - low) / 2; r = (high + low) / 2; q = np.column_stack([np.sin(a) * wide * (1 + .05 * np.cos(a)), np.zeros(n), mid + r * np.cos(a)]); tree = BVHTree.FromPolygons(W.tolist(), T.tolist()); down = ss(-np.cos(a), .55, .97); q[:, 1] = .030 * (1 - down) + .024 * down; out = []
    for p in q.tolist(): x, m, _, _ = tree.find_nearest(Vector(p)); out.append(np.array(x) + np.array(m) * lift)
    P = np.array(out); P[-1] = P[0]
    for _ in range(12): c = np.vstack([P[-2:-1], P, P[1:2]]); P = .5 * P + .25 * (c[:-2] + c[2:])
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, far[-1], n), far, P[:, k]) for k in range(3)], 1), float(far[-1])
def capped(V, Q):
    """Closes the body where the head was taken off, so that it has an inside there too."""
    E = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); E = E[E[:, 0] != E[:, 1]]; _, i, times = np.unique(np.sort(E, 1), axis=0, return_index=True, return_counts=True); E = E[i[times == 1]]; n = np.full(len(E), len(V)); return np.vstack([V, V[E[:, 0]].mean(0)]), np.vstack([Q, np.column_stack([E[:, 1], E[:, 0], n, n])])
def middle(V, neck):
    """The axis that runs through the skull and through the neck."""
    up, low = V[V[:, 2] > neck[2] + .16][:, 1], V[np.abs(V[:, 2] - neck[2] - .05) < .012][:, 1]; return np.array((0., float(np.clip((up.min() + up.max()) / 2, low.min() + .025, low.max() - .025))))
def guard(V, axis, low, turns=112, step=.005):
    """The head as the scarf feels it: closed, round about its axis, and without the hollows below the chin and at the nape, where cloth would be caught. V = its points, low = where it ends in the shoulders."""
    a = np.arange(turns) / turns * 2 * math.pi; q = V[:, :2] - axis; w = (np.arctan2(q[:, 0], -q[:, 1]) % (2 * math.pi)) / (2 * math.pi) * turns; far = np.hypot(*q.T); top = float(V[:, 2].max()); crown = top - .055; zs = np.arange(top - .003, low, -step); R = np.zeros((len(zs), turns)); most = np.interp(np.cos(a), (-1, -.3, .1, .5, 1), (.16, .22, .55, 1.4, 2.6))
    for i, z in enumerate(zs):
        k = np.abs(V[:, 2] - z) < .004; r = np.zeros(turns); j = np.round(w[k]).astype(int) % turns; np.maximum.at(r, j, far[k] - (.0035 if z > crown else 0)); ok = r > 0
        if ok.sum() > 6: r = np.interp(np.arange(turns), np.flatnonzero(ok), r[ok], period=turns)
        R[i] = np.maximum(r, R[i - 1] - step * most if i else 0)
    for _ in range(3): R = .5 * R + .25 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)); R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    P = np.stack([axis[0] + np.sin(a) * R, axis[1] - np.cos(a) * R, np.broadcast_to(zs[:, None], R.shape)], -1).reshape(-1, 3); n = len(P); i = np.arange(turns); j = (i + 1) % turns; T = [np.stack([o + i, o + turns + i, o + turns + j, o + j], 1) for o in range(0, n - turns, turns)]; e = n - turns; T += [np.stack([i, j, np.full(turns, n), np.full(turns, n)], 1), np.stack([e + i, np.full(turns, n + 1), np.full(turns, n + 1), e + j], 1)]; V2 = np.vstack([P, [(*axis, top + .0005)], [(*axis, zs[-1])]]); T = np.vstack(T); return V2, T
def headscarf(p, worn, colour="#c08a2a", opening=165., front=.36, side=.40, back=.54, pattern=None, size=.020, soft=.017, stiff=(3.5, 2., 1.), slow=(.90, .95, .985), rub=(.04, .06, .25), out=.30, gap=.0030, name="headscarf"):
    """Drapes the scarf over the person p and what is worn. opening = degrees of the cone: more gives more folds; front, side, back = how long the cloth is from the face to the hem."""
    f = p.f; head, T, there = p.upright(); F, around = face_line(*p.skin_of_head); F = there(F); half = math.radians(opening) / 2; r0 = around / (2 * half); b = p.b; neck = b.j[p.at["neck_01"]]; solids = [capped(head, np.column_stack([T[:, :3], T[:, 2]])), guard(head[head[:, 2] > neck[2] - .03], middle(head, neck), float(neck[2]) - .03), capped(b.S, b.Q[f.head[b.Q].mean(1) < .6])] + [solid(c["g"].X.astype(float), c["g"].who[c["g"].T]) for c in worn]
    deep = lambda u: np.interp(np.abs(u), (0, .30, .62, .90, 1.), (back, back * .5 + side * .5, side, front * .97, front)); us = np.linspace(-1, 1, 141); arc = lambda r, u: np.column_stack([r * np.sin(u * half), r * np.cos(u * half)]); L = max(front, side, back) + .02; low = float(neck[2]) - L; V = np.concatenate([x[0] for x in solids]); lo, hi = np.r_[V[:, :2].min(0) - .10, max(low, .4)], np.r_[V[:, :2].max(0) + .10, head[:, 2].max() + .08]; R = around_all(solids, .008, (lo, hi))
    # where every line of the cloth goes at the beginning: over the head and then down, spread evenly around the body, never inwards
    m = 121; u = np.linspace(-1, 1, m); k = np.abs(u); P = np.stack([np.interp((u + 1) / 2, np.linspace(0, 1, len(F)), F[:, i]) for i in range(3)], 1); axis = middle(head, neck); t = math.pi * np.sign(u) * (1 - k) ** .92; aim = axis + out * np.column_stack([np.sin(t), -np.cos(t)]); ds = .008; way = [P]; reach = np.zeros(m)
    for i in range(int(L / ds) + 2):
        q = way[-1]; d = i * ds; h = unit(np.column_stack([aim - q[:, :2], np.zeros(m)])); on = np.interp(k, (0, .35, .60), (.20, .12, .0)); fall = np.interp(k, (0, .5, .8, 1.), (.10, .55, 1.3, 2.2)) + 2.2 * ss(d, on, on + .10); q = q + unit(h + np.array((0, 0, -1.)) * fall[:, None]) * ds; e, g = R(q); q = q + g * np.maximum(.012 - e, 0)[:, None]
        for _ in range(3): q[1:-1] = .6 * q[1:-1] + .2 * (q[:-2] + q[2:])
        q[0] = q[-1] = (q[0] + q[-1]) / 2; v = q[:, :2] - axis; r = np.linalg.norm(v, axis=1); down = d > on + .06; q[:, :2] += v / np.maximum(r, 1e-6)[:, None] * (np.maximum(reach - r, 0) * down)[:, None]; reach = np.where(down, np.maximum(reach, r), 0); way.append(q)
    way = np.stack(way, 1)
    def place(x, y): r, a = np.hypot(x, y), np.arctan2(x, y) / half; s = np.clip((a + 1) / 2 * (m - 1), 0, m - 1.001); t = np.clip((r - r0) / ds, 0, way.shape[1] - 1.001); i, j = s.astype(int), t.astype(int); s, t = (s - i)[:, None], (t - j)[:, None]; return (way[i, j] * (1 - t) + way[i, j + 1] * t) * (1 - s) + (way[i + 1, j] * (1 - t) + way[i + 1, j + 1] * t) * s
    outer = arc(r0 + deep(us[::-1]), us[::-1]); inner = arc(np.full(141, r0), us); line = lambda a, b_: np.linspace(a, b_, 12); cut = Piece("scarf", [("hem", outer), ("seam_b", line(outer[-1], inner[0])), ("face", inner), ("seam_a", line(inner[-1], outer[0]))], place); steps = (240, 200, 140)[:3 if LEVEL[0] == 0 else 2]
    def hang(g):
        room = R
        for i, n in enumerate(steps):
            if i: g.finer()
            r = np.full(g.n, 9.); np.minimum.at(r, g.who, np.hypot(*g.flat.T)); a = np.zeros(g.n); a[g.who] = np.arctan2(g.flat[:, 0], g.flat[:, 1]) / half; edge = np.flatnonzero(r < r0 + .012); s = (a[edge] + 1) / 2; goal = np.stack([np.interp(s, np.linspace(0, 1, len(F)), F[:, k]) for k in range(3)], 1); e, m_ = R(goal); goal = goal + m_ * np.maximum(gap - e, 0)[:, None]; g.settle([(room, gap, None)], n, 2, start=.02 if i == 0 else .004, calm=slow[i], pull=.010 if i == 0 else .005, soft=soft * stiff[i], rub=rub[i], aim=(edge, goal.astype("f4"), .30))
            if i == 0: room = around_all(solids, .006, (lo, hi))
            print("FOLK scarf", g.n, "points, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True)
        return g
    g = kept(b.name + "_scarf" + tag(opening, front, side, back, soft, *stiff, *slow, *rub, out, *steps) + mark(f, solids), lambda: Garment([cut], [(("scarf", "seam_a"), ("scarf", "seam_b"))], size), hang)
    c = p.wear(g, name, turned=[("scarf", "hem", .010), ("scarf", "face", .012)], hem=.010, thick=.0007); w = c["W"].copy(); arms = [i for n, i in p.at.items() if n.startswith(("upperarm", "lowerarm", "hand"))]; w[:, arms] *= .45; w /= w.sum(1, keepdims=True); up = ss(g.X[:, 2], float(neck[2]) + .005, float(neck[2]) + .085)[:, None]; H = np.zeros_like(w); H[:, p.at["head"]] = 1; H[:, p.at["neck_01"]] = 0; w = w * (1 - up) + H * up; c["W"] = w; bone, share = four(w); c["bone"], c["share"] = bone[c["who"]], share[c["who"]]
    [beneath(x, c) for x in worn]; c["paint"] = dict(pattern=pattern or even_colour(colour), thread=.30, slub=.2, crumple=.16, rough=.84, seed=12); oval = lambda P: ((P[:, 0] / .064) ** 2 + ((P[:, 2] + .024) / .076) ** 2 > 1) | (P[:, 1] > .034); p.look["under"] = oval; return c
