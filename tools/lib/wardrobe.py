"""Patterns for clothes, drawn from the measures of a body (body.py), and the way they are put on (garb.py).
Every pattern is what a tailor would cut: front, back, sleeves, collar. A longer or wider body gets a longer or wider piece."""
import hashlib, math, os, time
import numpy as np
from body import Room, bent, spread, triangles, unit
from garb import F32, Garment, Piece, away, bow, length, line
from solid import LEVEL
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def hull(P):
    """The rope around the points P (x, y)."""
    P = sorted(map(tuple, P)); out = []
    for Q in (P, P[::-1]):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return np.array(out)
def round_(P): h = hull(P); return float(np.linalg.norm(np.roll(h, -1, 0) - h, axis=1).sum())
class Figure:
    """A body with what a tailor and the simulation want to know about it."""
    def __init__(f, body):
        f.b = body; r = body.rig; f.at = r.at; main = np.zeros((len(body.V), len(r.names))); np.add.at(main, (np.repeat(np.arange(len(body.V)), 4), body.bone.ravel()), body.share.ravel()); f.main = main; pick = lambda *n: main[:, [i for k, i in r.at.items() if k.startswith(n)]].sum(1); f.arm = pick("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"); f.head = pick("head"); f.leg = pick("thigh", "calf", "foot", "ball"); V, J = body.V, body.J
        f.J = lambda n: J[f.at[n]]; f.trunk = (f.arm < .5) & (f.head < .5); T = V[f.trunk]; f.slices = {}
        zs = np.arange(0, J[f.at["neck_01"], 2] + .02, .01); box = []
        for z in zs:
            P = T[np.abs(T[:, 2] - z) < .012]; P = P[f.leg[f.trunk][np.abs(T[:, 2] - z) < .012] < 2]; box.append((*P[:, :2].min(0), *P[:, :2].max(0), round_(P[:, :2])) if len(P) > 6 else (np.nan,) * 5)
        f.zs, f.box = zs, np.array(box); ok = ~np.isnan(f.box[:, 0]); f.box = np.stack([np.interp(zs, zs[ok], f.box[ok, k]) for k in range(5)], 1); near = V[(np.abs(np.abs(V[:, 0]) - .075) < .012) & (f.head < .2)]; f.top = float(near[:, 2].max()); a = f.J("upperarm_l"); f.wide = float(a[0]); P = V[(f.arm > .3) & (f.arm < .7) & (V[:, 0] > 0)]; f.pit = float(P[:, 2].min()); tip = V[(np.abs(V[:, 0] - f.wide - .012) < .012) & (V[:, 2] > a[2])]; f.tip = float(tip[:, 2].max())
        i = (zs > f.pit - .08) & (zs < f.pit + .02); f.chest = float(f.box[i, 4].max()); i = (zs > f.J("pelvis")[2] + .02) & (zs < f.pit - .08); f.waist = float(f.box[i, 4].min()); f.waist_at = float(zs[i][f.box[i, 4].argmin()]); i = (zs > f.J("pelvis")[2] - .10) & (zs < f.J("pelvis")[2] + .08); f.hips = float(f.box[i, 4].max()); f.long_arm = float(np.linalg.norm(f.J("lowerarm_l") - a) + np.linalg.norm(f.J("hand_l") - f.J("lowerarm_l")))
    def girth(f, z): return np.interp(z, f.zs, f.box[:, 4])
    def around(f, z): return [np.interp(z, f.zs, v) for v in ((f.box[:, 0] + f.box[:, 2]) / 2, (f.box[:, 1] + f.box[:, 3]) / 2, (f.box[:, 2] - f.box[:, 0]) / 2, (f.box[:, 3] - f.box[:, 1]) / 2)]  # middle x, y and half width, half depth
    def posed(f, t):
        """The body on its way from the rest pose (0) to the pose it stands in (1)."""
        D, J = f.b.D, f.b.J; c = np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1); w = np.arccos(c) * t; a = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1); a = unit(a); K = np.zeros_like(D); K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -a[:, 2], a[:, 1], -a[:, 0]; K = K - np.swapaxes(K, 1, 2); s, k = np.sin(w)[:, None, None], (1 - np.cos(w))[:, None, None]; E = np.eye(3) + s * K + k * K @ K; way = f.b.j[f.at["pelvis"]] - J[f.at["pelvis"]]; return E, spread(E, J, f.b.frame.up, way * t)
    def rooms(f, t, step=.006):
        """(trunk with legs, arms) in that pose as solids for the cloth."""
        E, j = f.posed(t); V = bent(f.b.V, f.b.bone, f.b.share, E, f.b.J, j); Q = f.b.Q; a = f.arm[Q].mean(1); h = f.head[Q].mean(1); lo, hi = V[f.head < .5].min(0) - .06, V[f.head < .5].max(0) + .06; hi[2] = max(hi[2], f.top + .10); out = []
        for k in (a < .55, a > .30): q = Q[k]; out.append(Room(V, q, step, box=(lo, hi)))
        return out, (E, j)
    def shares(f, X, parts=None, rounds=40, edges=None, standing=False):
        """How much of every bone a place on the cloth follows: like the nearest skin, evened out along the cloth. parts = vertices of the body to look at, standing = the cloth hangs on the standing person."""
        from mathutils.bvhtree import BVHTree
        T = triangles(f.b.Q); T = T if parts is None else T[parts[T].all(1)]; B = f.b.S if standing else f.b.V; tree = BVHTree.FromPolygons(B.tolist(), T.tolist()); W = np.zeros((len(X), len(f.at)))
        for i, p in enumerate(X.tolist()):
            q, _, k, _ = tree.find_nearest(p); a, b, c = B[T[k]]; v0, v1, v2 = b - a, c - a, np.array(q) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; d = d00 * d11 - d01 * d01; v = (d11 * d20 - d01 * d21) / d if d > 1e-18 else 0; w = (d00 * d21 - d01 * d20) / d if d > 1e-18 else 0; W[i] = f.main[T[k]].T @ (1 - v - w, v, w)
        return evened(W, edges, rounds)
def evened(W, edges, rounds):
    I, J = edges; c = np.bincount(np.r_[I, J], minlength=len(W))[:, None]
    for _ in range(rounds): m = np.stack([np.bincount(np.r_[I, J], np.r_[W[J, k], W[I, k]], len(W)) if W[:, k].any() else W[:, k] for k in range(W.shape[1])], 1); W = W * .5 + m / np.maximum(c, 1) * .5
    return W / W.sum(1, keepdims=True)
def four(W): b = np.argsort(-W, 1)[:, :4]; s = np.take_along_axis(W, b, 1); return b, s / s.sum(1, keepdims=True)
# ---------------------------------------------------------------- patterns
def shirt(f, ease=.17, long=.70, sleeve=1., cuff=0., grip=.05, stand=.036, fold=0., wide=.205, drop=.018, neck=0., vee=0., fit=0., tuck=None, blouse=.022, point=.017, open_=0., name="shirt"):
    """A shirt with a stand-up collar. ease = how much wider than the chest, long = from the collar to the hem, sleeve = share of the arm, wide = opening of the sleeve, drop = how far the shoulder seam hangs over the shoulder.
    cuff = height of a cuff, grip = how much wider than the wrist it is, fold = height of a collar that is folded over the stand, neck = how much wider the opening for the neck is, vee = 1 for a pointed one, fit = how closely it follows the waist (0..1), tuck = height of the waistband it is tucked into, blouse = how much cloth hangs over that, point = how far the points of the collar stay away from the middle of the front, open_ = how much deeper the neck is cut in front."""
    if tuck: long = f.top + .006 - tuck + blouse + .095
    W, L = (f.chest + ease) / 4, long; N = f.box[-1, 4] / 5.2 + .004 + neck; S = f.wide + drop; low = f.top - f.tip + .004; AH = f.top - f.pit + .032; yc = f.J("upperarm_l")[1]; bend = min(1, (AH - low) / .17)  # a small body has a short armhole
    def torso(name, deep, side):
        q = side * 1.; at_waist = L - (f.top + .006 - f.waist_at); hem_ = (max(f.girth(max(f.top + .006 - L, f.J("pelvis")[2] - .06)), f.waist) + ease * .9) / 4; Wb = W + (hem_ - W) * fit; Ww = W + ((f.waist + ease * .8) / 4 - W) * fit; shape = bow((Wb, 0), (Ww, at_waist), (W - .15 * (W - Ww), (at_waist + L - AH) / 2 + .02), (W, L - AH)) if fit and .06 < at_waist < L - AH - .06 else bow((Wb, 0), (W, L - AH)); edges = [("hem", line((-Wb, 0), (Wb, 0))), ("side_a", shape), ("arm_a", bow((W, L - AH), (S - .012 + .012 * (side < 0), L - AH + .075 * bend), (S - .010, L - low - .07 * bend), (S, L - low))), ("shoulder_a", line((S, L - low), (N, L)))]
        c = [(N, L), (N * (.86 - .12 * vee), L - deep * (.62 - .26 * vee)), (N * (.42 - .05 * vee), L - deep * (.95 - .26 * vee)), (0, L - deep)]; edges += [("neck_a", bow(*c)), ("neck_b", bow(*[(-x, y) for x, y in c[::-1]])), ("shoulder_b", line((-N, L), (-S, L - low))), ("arm_b", bow((-S, L - low), (-S + .010, L - low - .07 * bend), (-S + .012 - .012 * (side < 0), L - AH + .075 * bend), (-W, L - AH))), ("side_b", shape[::-1] * (-1, 1))]
        def place(x, y):
            t = L - y; z = f.top + .006 - t; cx, cy, a, d = f.around(np.minimum(z, f.pit)); a, d = np.minimum(a + .014, f.wide - .005), d + .016; phi = np.clip(x / np.interp(y, shape[:, 1], shape[:, 0]), -1, 1) * math.pi / 2; k = ss(t, AH * .55, AH); X = a * np.sin(phi) * k + x * (1 - k); round_top = np.sqrt(np.clip(t / .10, 0, 1)); Y = -d * (np.cos(phi) * k + np.sqrt(np.clip(1 - (x / (S + .02)) ** 2, .05, 1)) * round_top * (1 - k)); return np.stack([X * q, (cy * ss(t, 0, .1) + yc * (1 - ss(t, 0, .1))) + Y * q, z], 1)
        return Piece(name, edges, place)
    front, back = torso("front", .078 + neck + open_, 1), torso("back", .020 + neck * .5, -1); arm = sum(length(e)[-1] for e in (front.edges[2], back.edges[2])); wb = arm / 2 * .855; cap = math.sqrt(max((arm / 2 * .99) ** 2 - wb ** 2 * .97, .004)); SL = f.long_arm * sleeve + .02 - drop - cap - cuff; w2 = max(wide / 2, .05); pieces, seams = [front, back], [(("front", "side_a"), ("back", "side_b")), (("front", "side_b"), ("back", "side_a")), (("front", "shoulder_a"), ("back", "shoulder_b")), (("front", "shoulder_b"), ("back", "shoulder_a"))]
    for s, m in (("l", 1), ("r", -1)):
        A, E, H = f.J(f"upperarm_{s}"), f.J(f"lowerarm_{s}"), f.J(f"hand_{s}"); bone = np.array([A, E, H + (H - E) * .5]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(bone, axis=0), axis=1))]
        def place(x, y, bone=bone, far=far):
            s_ = SL + cap - y + drop - .004; P = np.stack([np.interp(s_, far, bone[:, k]) for k in range(3)], 1); P += np.minimum(s_, 0)[:, None] * unit(bone[1] - bone[0]); d = unit(np.where((s_ < far[1])[:, None], bone[1] - bone[0], bone[2] - bone[1])); up = unit(np.array((0, 0, 1.)) - d * d[:, 2:]); e = np.cross(-d, up); w = np.interp(y, (0, SL), (w2, wb)); r = w / math.pi; phi = x / r; return P + (up * np.cos(phi)[:, None] + e * np.sin(phi)[:, None]) * r[:, None]
        n = f"sleeve_{s}"; c = [(wb, SL), (wb * .62, SL + cap * .30), (wb * .30, SL + cap * .82), (0, SL + cap)]; pieces.append(Piece(n, [("hem", line((-w2, 0), (w2, 0))), ("under_a", line((w2, 0), (wb, SL))), ("cap_a", bow(*c)), ("cap_b", bow(*[(-x, y) for x, y in c[::-1]])), ("under_b", line((-wb, SL), (-w2, 0)))], place)); seams.append(((n, "under_a"), (n, "under_b")))
        if cuff:
            wrist = f.b.V[(f.main[:, f.at[f"lowerarm_{s}"]] > .5)]; d = unit(H - E); far_ = (wrist - H) @ d; ring = wrist[np.abs(far_ + .012) < .010] - H; ring = ring - (ring @ d)[:, None] * d; c1 = unit(np.cross(d, (0, 0, 1.))); c2 = np.cross(d, c1); Cu = round_(np.stack([ring @ c1, ring @ c2], 1)) + grip
            def around(x, y, bone=bone, far=far):
                s_ = SL + cap + cuff - y + drop - .004; P = np.stack([np.interp(s_, far, bone[:, k]) for k in range(3)], 1); d = np.broadcast_to(unit(bone[2] - bone[1]), P.shape); up = unit(np.array((0, 0, 1.)) - d * d[:, 2:]); e = np.cross(-d, up); r = Cu / (2 * math.pi); return P + (up * np.cos(x / r)[:, None] + e * np.sin(x / r)[:, None]) * r
            pieces.append(Piece(f"cuff_{s}", [("low", line((-Cu / 2, 0), (Cu / 2, 0))), ("end_a", line((Cu / 2, 0), (Cu / 2, cuff))), ("top", line((Cu / 2, cuff), (-Cu / 2, cuff))), ("end_b", line((-Cu / 2, cuff), (-Cu / 2, 0)))], around)); pieces[-1].C = Cu; seams += [((f"cuff_{s}", "top"), (n, "hem")), ((f"cuff_{s}", "end_a"), (f"cuff_{s}", "end_b"))]
        seams += [((n, "cap_a"), ("back", "arm_b")), ((n, "cap_b"), ("front", "arm_a"))] if s == "l" else [((n, "cap_a"), ("front", "arm_b")), ((n, "cap_b"), ("back", "arm_a"))]
    if stand:
        a, b = length(front.edges[4])[-1], length(back.edges[4])[-1] * 2; at = np.cumsum([0, a, b, a]); C = at[-1]; c = f.J("neck_01"); cx, cy, ha, hd = f.around(f.zs[-1])
        foot = [front.edges[4][::-1], np.vstack([back.edges[4], back.edges[5][1:]])[::-1], front.edges[5][::-1]]; at_ = np.concatenate([length(e) + s for e, s in zip(foot, at[:3])]); foot = np.concatenate([p_.place(*e.T) for p_, e in zip((front, back, front), foot)])
        def place(x, y): P = np.stack([np.interp(x, at_, foot[:, k]) for k in range(3)], 1); d = P[:, :2] - (cx, cy); P[:, :2] -= d * (.10 * y / stand)[:, None]; P[:, 2] += y; return P  # the collar stands on the edge it is sewn to
        pieces.append(Piece("collar", [("low_a", line((0, 0), (at[1], 0))), ("low_b", line((at[1], 0), (at[2], 0))), ("low_c", line((at[2], 0), (C, 0))), ("end_a", line((C, 0), (C - .006, stand))), ("top", line((C - .006, stand), (.006, stand))), ("end_b", line((.006, stand), (0, 0)))], place))
        back.names[back.names.index("neck_a")], back.names[back.names.index("neck_b")] = "neck_a", "neck_b"; whole = np.vstack([back.edges[4], back.edges[5][1:]]); i = back.names.index("neck_a"); back.names[i:i + 2], back.edges[i:i + 2] = ["neck"], [whole]; seams += [(("collar", "low_a"), ("front", "neck_a")), (("collar", "low_b"), ("back", "neck")), (("collar", "low_c"), ("front", "neck_b")), (("collar", "end_a"), ("collar", "end_b"))]
        if fold:  # the part that is folded over: seen from outside it hangs from the upper edge of the stand
            def fallen(x, y): P = place(np.clip(x, 0, C), np.full(len(np.atleast_1d(x)), stand)); o = unit(P[:, :2] - (cx, cy)); P[:, :2] += o * (.003 + .34 * -y)[:, None]; P[:, 2] += .94 * y; return P
            pieces.append(Piece("fall", [("low", bow((point, -fold - .016), (.066, -fold - .003), (C / 2, -fold + .004), (C - .066, -fold - .003), (C - point, -fold - .016))), ("end_a", line((C - point, -fold - .016), (C - .006, 0))), ("top", line((C - .006, 0), (.006, 0))), ("end_b", line((.006, 0), (point, -fold - .016)))], fallen)); seams.append((("fall", "top"), ("collar", "top"), True))
    front.tuck = tuck; front.L = L; front.top_ = f.top + .006; return pieces, seams

def wrap(f, top, low, over=.30, loose=.02, start=.9, side=1, lean=0., narrow=.93, name="wrap"):
    """A cloth wound around the hips, like a sarong or a long batik. top, low = heights of its edges, over = how far the end lies over the beginning, start = where the beginning lies (radians before the middle of the front, going towards `side`), narrow = how much of the stride of the standing person the cloth is wide."""
    S = f.b.S; k = (f.arm < .3) & (S[:, 2] > low - .02) & (S[:, 2] < top + .02); h = hull(S[k][:, :2]); m = h.mean(0); a = np.arctan2(h[:, 0] - m[0], -(h[:, 1] - m[1])); a = np.unwrap(np.r_[a, a[:1]]); t = np.linspace(0, 2 * math.pi, 721); r = np.array([max(((h - m) @ np.array((math.sin(q), -math.cos(q)))).max(), .05) for q in t]) * narrow + .012 + loose / (2 * math.pi)
    P = m + np.stack([np.sin(t), -np.cos(t)], 1) * r[:, None]; P = hull(P); c = np.arctan2(P[:, 0] - m[0], -(P[:, 1] - m[1])) % (2 * math.pi); o = np.argsort(c); P = P[o]; loop = np.vstack([P, P[:1]]); far = length(loop); C = far[-1]; first = np.interp((-start * side) % (2 * math.pi), np.r_[c[o], c[o][0] + 2 * math.pi], far); L, H = C + over, top - low
    def way(x): return (first + side * np.asarray(x)) % C
    def place(x, y): s_ = way(x); q = np.stack([np.interp(s_, far, loop[:, i]) for i in range(2)], 1); n = unit(q - m); q = q + n * (.004 + .012 * np.clip(x / C, 0, 1.4))[:, None]; return np.column_stack([q, low + y + lean * np.clip((x - C) / over, 0, 1)])
    p = Piece(name, [("hem", line((0, 0), (L, 0))), ("end", line((L, 0), (L, H))), ("top", line((L, H), (0, H))), ("begin", line((0, H), (0, 0)))], place if side > 0 else lambda x, y: place(x, y)); p.C, p.L, p.H, p.over, p.way, p.m, p.side = C, L, H, over, way, m, side; return p
def level(S, Q, z, who=None):
    """Where the edges of a body pass the height z. Its rings of points are farther apart than one would think, so counting points near a height finds none now and then."""
    E = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); E = E if who is None else E[who[E].all(1)]; p, q = S[E[:, 0]], S[E[:, 1]]; k = (p[:, 2] - z) * (q[:, 2] - z) < 0; p, q = p[k], q[k]; return p + (q - p) * ((z - p[:, 2]) / (q[:, 2] - p[:, 2]))[:, None]
UNDER = .032  # a gathered lower edge is folded inwards and ends this far above the band
def trousers(f, top=.085, hem=.022, ease=.035, knee=.235, foot=.215, low=.016, shoes=0., slope=.022, gather=None, name="trousers"):
    """Trousers of four pieces, a seam on either side of each leg. top = how far the waistband lies above the hip bone, hem = height of the lower edge above the floor, ease = how much wider than the hips, knee, foot = half of the way around the leg there, low = how far the crotch hangs below the body, shoes = how high above the floor the legs are held at the beginning, so that they fall over the shoes, slope = how much higher the lower edge is in front, where it lies on the shoe, gather = height above the floor where a band draws the lower edge in around a boot: what the legs are longer than that hangs over it."""
    b, at = f.b, f.at; S = b.S; hip = float(b.j[at["pelvis"]][2]); mx = float(b.j[at["pelvis"]][0]); Z1 = hip + top; own = {s: f.main[:, [i for n, i in at.items() if n.startswith(("thigh", "calf", "foot", "ball")) and n.endswith("_" + s)]].sum(1) > .5 for s in "lr"}; body = f.arm < .3; k = body & (np.abs(b.V[:, 0] - float(b.J[at["pelvis"]][0])) < .0016) & (S[:, 2] > hip - .20) & (S[:, 2] < hip); zc = float(S[k][:, 2].min()) - low; I, R = zc - hem, Z1 - zc
    def ring(who, z): q = hull(level(S, b.Q, z, who)[:, :2]); lo, hi = q.min(0), q.max(0); return (*(lo + hi) / 2, *(hi - lo) / 2, round_(q))
    zt = np.linspace(zc + .01, Z1 + .02, 12); trunk = np.array([ring(body, z) for z in zt]); zl = np.linspace(max(hem, .10), zc - .012, 24); legs = {s: np.array([ring(body & own[s], z) for z in zl]) for s in "lr"}; H, W = float(trunk[(zt > zc + .03) & (zt < hip + .05), 4].max()), float(np.interp(Z1, zt, trunk[:, 4])); pieces = []
    for front in (True, False):
        e, w, q = (H * .048, (H + ease) / 4 - .006, (W + .016) / 4) if front else (H * .092, (H + ease) / 4 + .006, (W + .016) / 4 + .004); less = w - q; side = min(.55 * less, .024); mid_ = less - side; x0 = (w - e) / 2 + (.004 if front else 0); hh, hk = (foot + (-.010 if front else .010)) / 2, (knee + (-.010 if front else .010)) / 2; rb = 0. if front else .016
        E = dict(hem=bow((x0 - hh, 0), (x0, slope if front else -.3 * slope), (x0 + hh, 0)), out=bow((x0 + hh, 0), (x0 + hk, I * .54), (.45 * (x0 + hk) + .55 * w, I * .86), (w, I + R * .28), (w - side * .45, I + R * .68), (w - side, I + R)), waist=line((w - side, I + R), (mid_, I + R + rb)), crotch=bow((mid_, I + R + rb), (mid_ * .35, I + R * .62), (0, I + R * .36), (-e * .28, I + .020 + .10 * e), (-e, I)), **{"in": bow((-e, I), (.55 * -e + .45 * (x0 - hk), I * .84), (x0 - hk, I * .54), (x0 - hh, 0))})
        for s, sg in (("l", 1), ("r", -1)):
            h = sg if front else -sg; names = ["hem", "out", "waist", "crotch", "in"]; edges = [(n, E[n]) for n in names] if h > 0 else [(n, (E[n] * (-1, 1))[::-1]) for n in ("hem", "in", "crotch", "waist", "out")]; inner = np.vstack([E["in"][::-1], E["crotch"][::-1][1:]]); outer = E["out"]
            def place(x, y, h=h, sg=sg, inner=inner, outer=outer, front=front, L=legs[s]):
                a, c = np.interp(y, inner[:, 1], inner[:, 0]), np.interp(y, outer[:, 1], outer[:, 0]); u = np.clip((x * h - a) / np.maximum(c - a, 1e-6), 0, 1); z = hem + y; d = -1. if front else 1.; cx, cy, ax, ay = [np.interp(z, zl, L[:, i]) for i in range(4)]; g = .016 if gather is None else .016 + .012 * np.exp(-((y - .07) / .06) ** 2) - .012 * ss(y, UNDER * 1.1, UNDER * .8); X = cx - sg * np.cos(np.pi * u) * (ax + g); Y = cy + d * np.sin(np.pi * u) * (ay + g); X = mx + sg * np.maximum(sg * (X - mx), .003); tx, ty, tw, td = [np.interp(z, zt, trunk[:, i]) for i in range(4)]; X2 = tx + sg * np.sin(np.pi / 2 * u) * (tw + g); Y2 = ty + d * np.cos(np.pi / 2 * u) * (td + g); q = ss(y, I - .015, I + .085); lifted = lambda y: hem + y + max(shoes - hem, 0) * np.clip(1 - y / (.62 * I), 0, 1); z = lifted(y) if gather is None else np.where(y < UNDER, 2 * lifted(UNDER) - lifted(y), lifted(y)) - UNDER * ss(y, .25, 0); return np.stack([X + (X2 - X) * q, Y + (Y2 - Y) * q, z], 1)
            p = Piece(f"{'front' if front else 'back'}_{s}", edges, place); p.side, p.I, p.R, p.hem, p.Z1, p.mx, p.gather = sg, I, R, hem, Z1, mx, gather; pieces.append(p)
    seams = [((f"front_{s}", n), (f"back_{s}", n)) for s in "lr" for n in ("out", "in")] + [((f"{a}_l", "crotch"), (f"{a}_r", "crotch")) for a in ("front", "back")]; return pieces, seams
def solid(V, T): T = np.asarray(T); return np.asarray(V, float), np.column_stack([T, T[:, 2]]) if T.shape[1] == 3 else T
def joined(parts):
    """Several solids as one: [(points, faces of three or four)]."""
    V, Q, n = [], [], 0
    for v, q in (solid(*x) for x in parts): V.append(v); Q.append(q + n); n += len(v)
    return np.concatenate(V), np.concatenate(Q)
def filled(V, axis, turns=112, rise=.012):
    """What hangs around the axis (x, y) as a closed solid: the widest place in every direction at every height. For the clothes that come on top of it."""
    d = V[:, :2] - axis; r = np.hypot(*d.T); a = (np.arctan2(d[:, 0], -d[:, 1]) / (2 * math.pi) * turns).round().astype(int) % turns; z0 = V[:, 2].min(); k = ((V[:, 2] - z0) / rise).round().astype(int); n = k.max() + 1; R = np.zeros((n, turns)); np.maximum.at(R, (k, a), r)
    for _ in range(6): e = R <= 0; m = np.maximum(np.maximum(np.roll(R, 1, 1), np.roll(R, -1, 1)), np.maximum(np.vstack([R[1:], R[-1:]]), np.vstack([R[:1], R[:-1]]))); R = np.where(e, m, R)
    R = np.maximum(R, .6 * R + .2 * (np.roll(R, 1, 1) + np.roll(R, -1, 1))); t = np.arange(turns) / turns * 2 * math.pi; P = np.stack([axis[0] + R * np.sin(t), axis[1] - R * np.cos(t), np.broadcast_to((z0 + np.arange(n) * rise)[:, None], R.shape)], -1).reshape(-1, 3); P = np.vstack([P, (*axis, z0), (*axis, z0 + (n - 1) * rise)]); i = np.arange(turns); j = (i + 1) % turns; Q = np.concatenate([np.stack([a_ * turns + i, a_ * turns + j, (a_ + 1) * turns + j, (a_ + 1) * turns + i], 1) for a_ in range(n - 1)] + [np.stack([np.full(turns, n * turns), j, i, i], 1), np.stack([np.full(turns, n * turns + 1), (n - 1) * turns + i, (n - 1) * turns + j, (n - 1) * turns + j], 1)]); return P, Q
def around_all(parts, step, box, reach=.035):
    """One room around several solids that overlap."""
    R = Room(*solid(*parts[0]), step, reach, box=box)
    for V, Q, *_ in parts[1:]:
        V, Q = solid(V, Q)
        if (V.min(0) < box[1]).all() and (V.max(0) > box[0]).all(): R.also(Room(V, Q, step, reach, box=box))
    return R
def drape_wrap(f, p, inner=(), steps=None, size=.020, soft=.022, gap=.0025, belt=None, say=0):
    """Hangs a wound cloth on the standing person. Its upper edge is drawn tight around the waist."""
    steps = steps or (260, 240, 160)[:3 if LEVEL[0] == 0 else 2]
    return kept(f.b.name + "_" + p.name + tag(p.L, p.H, *steps, soft) + mark(f, inner), lambda: Garment([p], [], size), lambda g: _hang_wrap(f, p, g, inner, steps, soft, gap, say))
def tag(*v): return "_" + "_".join(f"{float(x):.4g}" for x in v)
def mark(f, inner=()):
    """A name for how this person stands, what is worn below, and how cloth is hung, so that a remembered garment is only taken when nothing of that has changed."""
    h = hashlib.md5(np.round(f.b.S, 4).astype(F32).tobytes())
    for x in inner: h.update(np.round(np.asarray(x[0], float), 3).astype(F32).tobytes())
    for n in ("wardrobe.py", "garb.py", "body.py"): h.update(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), "rb").read())
    return "_" + h.hexdigest()[:10]
def _hang_wrap(f, p, g, inner, steps, soft, gap, say):
    body = [(f.b.S, f.b.Q[(f.arm[f.b.Q].mean(1) < .4)]), *inner]; V = np.concatenate([x[0] for x in body]); low, top = p.place(np.zeros(1), np.zeros(1))[0, 2], p.place(np.zeros(1), np.array([p.H]))[0, 2]; box = (np.r_[V[:, :2].min(0) - .10, low - .05], np.r_[V[:, :2].max(0) + .10, top + .06]); k = np.abs(f.b.S[:, 2] - top) < .02; k &= f.arm < .3; at = [f.b.S[k][:, :2]] + [q[(q[:, 2] < top + .001) & (q[:, 2] > top - .030)][:, :2] for q in (np.asarray(x[0]) for x in inner)]; w = hull(np.concatenate(at)); mid = w.mean(0); R = around_all(body, .008, box); outer = lambda: g.flat[:, 0] > p.C - .02
    def around(P):
        """The place on the waist in the same direction."""
        d = unit(P[:, :2] - mid); r = np.array([((w - mid) @ q).max() for q in d]); return mid + d * r[:, None]
    for k, n in enumerate(steps):
        if k: g.finer()
        if k == 1: R = around_all(body, .006, box)
        x = np.zeros(g.n); np.maximum.at(x, g.who, g.flat[:, 0]); y = np.zeros(g.n); np.maximum.at(y, g.who, g.flat[:, 1]); up = np.flatnonzero(y > p.H - .032); over = np.flatnonzero(x > p.C - .02); far = gap + .002 + .0035 * ss(x[up], p.C * .9, p.C + .02); goal = np.column_stack([around(g.X[up]) + unit(g.X[up, :2] - mid) * far[:, None], low + y[up]]).astype(F32); rooms = [(R, gap + (.0035 * ss(x, p.C * .9, p.C + .02)).astype(F32), None)]
        def layers(g, i, rooms=rooms, over=over, x=x):
            if i % 40 == 20:
                T = g.who[g.T]; T = T[x[T].max(1) < p.over + .10]; q = g.X[T].reshape(-1, 3); rooms[1:] = [(Room(g.X.astype(float), np.column_stack([T, T[:, 2]]), .009 if k < 2 else .007, reach=.03, box=(q.min(0) - .035, q.max(0) + .035)), .003, over)]
        g.settle(rooms, n, 2, start=.02 if k == 0 else .002, calm=.975 if k == 0 else .985, pull=.008 if k == 0 else .004, soft=soft, aim=(up, goal, .25), after=layers, say=say, high=p.H)
        print("FOLK wrap", g.n, "points, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True)
    return g
def drape_shirt(f, pieces, seams, inner=(), size=.018, fine=None, soft=.018, gap=.002, stiff=4.5, low=None, say=0):
    """Sews a shirt around the person in the rest pose, lets the arms sink, and lets the cloth fall."""
    for p in pieces: p.how.setdefault("stiff", stiff if p.name.startswith(("collar", "cuff", "fall")) else 1.)
    fine = (2 if LEVEL[0] == 0 else 1) if fine is None else fine
    return kept(f.b.name + "_shirt" + tag(*(length(np.vstack(p.edges))[-1] for p in pieces), fine, soft) + mark(f, inner), lambda: Garment(pieces, seams, size), lambda g: _drop_shirt(f, g, inner, fine, soft, gap, low, say))
def folded_in(g):
    """The points of trousers over boots that are folded inwards, up to the band that holds them."""
    far = np.full(g.n, 9.)
    for q, p in enumerate(g.pieces): who = np.flatnonzero(g.piece == q); np.minimum.at(far, g.who[who], away(g.flat[who], p.edges[p.names.index("hem")], False))
    return np.flatnonzero(far < UNDER - .002) if g.pieces[0].gather else np.empty(0, int)
def drape_trousers(f, pieces, seams, inner=(), size=.018, fine=None, soft=.020, gap=.002, say=0):
    """Sews trousers around the standing person and lets them fall from the waistband."""
    fine = (2 if LEVEL[0] == 0 else 1) if fine is None else fine
    return kept(f.b.name + "_trousers" + tag(*(length(np.vstack(p.edges))[-1] for p in pieces), fine, soft, *([pieces[0].gather, UNDER, 4] if pieces[0].gather else [])) + mark(f, inner), lambda: Garment(pieces, seams, size), lambda g: _drop_trousers(f, g, inner, fine, soft, gap, say))
def _drop_trousers(f, g, inner, fine, soft, gap, say):
    b, S, p0 = f.b, f.b.S, g.pieces[0]; body = [(S, b.Q[f.arm[b.Q].mean(1) < .4]), *inner]; k = f.arm < .3; box = (np.r_[S[k][:, :2].min(0) - .09, -.02], np.r_[S[k][:, :2].max(0) + .09, p0.Z1 + .08]); w = hull(S[k & (np.abs(S[:, 2] - p0.Z1) < .02)][:, :2])
    if inner: w = hull(np.concatenate([w] + [np.asarray(x[0])[(np.asarray(x[0])[:, 2] < p0.Z1 + .001) & (np.asarray(x[0])[:, 2] > p0.Z1 - .03)][:, :2] for x in inner]))
    mid = (w.min(0) + w.max(0)) / 2; R = around_all(body, .008, box); steps = (260, 260, 160)[:fine + 1]; caught = []; J = b.j; legs = {s: f.main[:, [i for n, i in f.at.items() if n.startswith(("thigh", "calf", "foot")) and n.endswith("_" + s)]].sum(1) > .5 for s in "lr"}; zb = np.arange(.12, p0.hem + p0.I + .01, .02); inner_ = [[level(S, b.Q, z, legs[s])[:, 0] for s in "lr"] for z in zb]; ok = [i for i, (l, r) in enumerate(inner_) if len(l) and len(r)]; xb = np.interp(zb, zb[ok], [(inner_[i][0].min() + inner_[i][1].max()) / 2 for i in ok]); xb[1:-1] = .25 * xb[:-2] + .5 * xb[1:-1] + .25 * xb[2:]; between = lambda z: np.interp(z, zb, xb).astype(F32); axes = {s: np.array([J[f.at[f"{n}_{q}"]] for n in ("foot", "calf", "thigh")]) for s, q in ((1, "l"), (-1, "r"))}
    def outwards(X, s):
        """Away from the middle of the leg."""
        a = axes[s]; c = np.stack([np.interp(X[:, 2], a[:, 2], a[:, i]) for i in range(2)], 1); d = X[:, :2] - c; return np.column_stack([unit(d), np.zeros(len(X))])
    def loosened(rounds):
        """Folds of the legs that lie upside down are pulled smooth, so that they can hang anew."""
        N = g.normals(); bad = np.zeros(g.n); leg = np.zeros(g.n, int); leg[g.who] = np.array([p.side for p in g.pieces])[g.piece]; y = np.zeros(g.n); y[g.who] = g.flat[:, 1]
        for s in (1, -1): k = np.flatnonzero((leg == s) & (y < p0.I - .06) & (y > (.040 if p0.gather else -1.))); bad[k] = (N[k] * outwards(g.X[k].astype(float), s)).sum(1) < -.05
        first = int(bad.sum()); I, K = g.edge
        if first:  # a knot is as wide as a hand: the cloth is pulled smooth from well outside it
            rings = max(4, round(.026 / g.step)); near = bad.copy()
            for r in range(rings): near = np.maximum(near, (1 - r / rings) * (np.bincount(np.r_[I, K], np.r_[near[K] > 0, near[I] > 0], g.n) > 0) * (near == 0))
            g.smooth(rounds + 9 * rings ** 2, .6, near); g.V[near > 0] = 0
        caught.append(first)
    for i, n in enumerate(steps):
        if i: g.finer()
        if i == 1: R = around_all(body, .006, box)
        side = np.array([p.side for p in g.pieces])[g.piece]; y = g.flat[:, 1]; rooms = [(R, gap, None)]
        for s in (1, -1):  # each leg stays on its own side
            on = np.zeros(g.n, bool); on[g.who[(side == s) & (y < p0.I - .03)]] = True; no = np.zeros(g.n, bool); no[g.who[side != s]] = True; rooms.append((lambda X, s=s: (s * (X[:, 0] - between(X[:, 2])), np.tile(np.array((s, 0, 0), F32), (len(X), 1))), .0012, np.flatnonzero(on & ~no)))
        deep = np.full(g.n, 9.)
        for q, p in enumerate(g.pieces): who = np.flatnonzero(g.piece == q); np.minimum.at(deep, g.who[who], away(g.flat[who], p.edges[p.names.index("waist")], False))
        up = np.flatnonzero(deep < .032); P = g.X[up].astype(float); e = unit(P[:, :2] - mid); r = np.array([((w - mid) @ q).max() for q in e]) + gap + .003; goal = np.column_stack([mid + e * r[:, None], p0.Z1 - deep[up]]).astype(F32)
        if p0.gather:  # the band that holds the lower edge, which is folded inwards so that the leg hangs over it
            edge = np.full(g.n, 9.)
            turn = np.zeros((g.n, 2))  # where around the boot every point belongs, so that the narrow end does not crumple
            for q, p in enumerate(g.pieces):
                who = np.flatnonzero(g.piece == q); far = away(g.flat[who], p.edges[p.names.index("hem")], False); np.minimum.at(edge, g.who[who], far); low = who[far < .06]; front = p.name.startswith("front"); h_ = p.side if front else -p.side; x = g.flat[low, 0] * h_; x = (x - x.min()) / np.ptp(x) * math.pi; turn[g.who[low]] = np.stack([-p.side * np.cos(x), (-1 if front else 1) * np.sin(x)], 1)
            for s in (1, -1): on = np.zeros(g.n, bool); on[g.who[side == s]] = True; i_ = np.flatnonzero(on & (edge < UNDER - .004)); A = np.concatenate([np.asarray(v[0])[:, :3] for v in body]); h = hull(A[(np.abs(A[:, 2] - p0.gather) < .012) & (s * (A[:, 0] - p0.mx) > 0)][:, :2]); c = (h.min(0) + h.max(0)) / 2; e = unit(turn[i_]); r = np.array([((h - c) @ q).max() for q in e]) - .0050; up = np.r_[up, i_]; goal = np.vstack([goal, np.column_stack([c + e * r[:, None], p0.gather + UNDER - edge[i_]])]).astype(F32)
            rooms.insert(1, (R, gap + .0065, np.flatnonzero((edge > UNDER + .006) & (edge < .13))))
        run = lambda m, first, rub=.35: g.settle(rooms, m, 2, start=.02 if i == 0 and first else .002, calm=.975 if i == 0 else .985, pull=.008 if i == 0 else .004, soft=soft, aim=(up, goal, .25), say=say, high=.9, rub=rub)
        if i == 0: run(n, True, .02); loosened(40); run(120, False, .05)
        else: loosened(30); run(n * 2 // 3, False, .15); loosened(20); run(n // 3, False)
    for _ in range(3):
        loosened(20)
        if caught[-1] < 12: break
        run(70, False)
    if p0.gather:
        for s in (1, -1):
            on = np.zeros(g.n, bool); on[g.who[side == s]] = True; A = np.concatenate([np.asarray(v[0])[:, :3] for v in body]); h = hull(A[(np.abs(A[:, 2] - p0.gather) < .012) & (s * (A[:, 0] - p0.mx) > 0)][:, :2]); c = (h.min(0) + h.max(0)) / 2; d = g.X[:, :2].astype(float) - c; r, a = np.hypot(*d.T), np.arctan2(d[:, 1], d[:, 0]); leg = np.flatnonzero(on & (edge > UNDER + .004) & (g.X[:, 2] < p0.gather + UNDER + .02)); fold = np.flatnonzero(on & (edge < UNDER))
            near = np.abs((a[fold][:, None] - a[leg][None] + math.pi) % (2 * math.pi) - math.pi) * r[leg][None] + .5 * np.abs(g.X[fold, 2][:, None] - g.X[leg, 2][None]); k = np.argpartition(near, 6, axis=1)[:, :6]; most = np.take_along_axis(np.broadcast_to(r[leg], near.shape), k, 1).min(1) - .0014 * ss(edge[fold], UNDER, UNDER - .010); g.X[fold, :2] = (c + d[fold] * np.minimum(1, most / np.maximum(r[fold], 1e-6))[:, None]).astype(g.X.dtype)
    print("FOLK trousers: points that were caught in folds:", caught); print("FOLK trousers", g.n, "points, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True); return g
def freed(f, g, rooms, rounds=30):
    """Cloth that got caught: folds that lie upside down on the body are pulled smooth, so that they can fall anew. rooms = (trunk, arms): sleeves are compared with the arms, everything else with the trunk. Gives the number of points that were caught."""
    N = g.normals(); arm = np.zeros(g.n, bool); trunk = np.zeros(g.n, bool); on = np.array([p.name.startswith(("sleeve", "cuff")) for p in g.pieces])[g.piece]; arm[g.who[on]] = True; trunk[g.who[~on]] = True; bad = np.zeros(g.n)
    for R, who in zip(rooms, (trunk & ~arm, arm & ~trunk)):
        if who.any(): d, n = R(g.X[who]); bad[who] = ((N[who] * n).sum(1) < -.25) & (d < .03)
    for s in "lr": bad[np.linalg.norm(g.X - f.b.j[f.at[f"upperarm_{s}"]], axis=1) < .085] = 0  # where trunk and arm were cut apart nothing can be said
    first = int(bad.sum()); I, J = g.edge
    for _ in range(3): bad = np.maximum(bad, .8 * (np.bincount(np.r_[I, J], np.r_[bad[J], bad[I]], g.n) > 0) * (bad < .1))  # and a little around them
    if first: g.smooth(rounds, .6, bad); g.V[bad > 0] = 0
    return first
def stand_up(f, g, R, close=.0045):
    """Presses the collar: the stand goes up from the edge it is sewn to, a few millimetres off the neck, and the part that is folded over hangs down outside and rests on the shoulders. Gives the points of the cloth that keep this shape while the shirt falls."""
    names = [p.name for p in g.pieces]
    if "collar" not in names: return np.zeros(0, int)
    def along(A, wide):
        """Evened out along the collar, which is closed in front."""
        n = len(A) - 1; k = np.arange(-n // 3, n // 3 + 1); w = np.exp(-(k * C / n / wide) ** 2); w /= w.sum(); return np.stack([np.roll(A[:-1], q, 0) for q in k], 0).reshape(len(k), -1).T.dot(w).reshape(A[:-1].shape)[np.r_[np.arange(n), 0]]
    def lay(k, G, gx, gy):
        """The points of a piece from a net of places."""
        i = np.flatnonzero(g.piece == k); x, y = g.flat[i].T; a = np.clip(np.interp(x, gx, np.arange(len(gx))), 0, len(gx) - 1.001); b = np.clip(np.interp(y, gy, np.arange(len(gy))), 0, len(gy) - 1.001); p, q = a.astype(int), b.astype(int); u, v = (a - p)[:, None], (b - q)[:, None]; return i, y, (G[p, q] * (1 - u) + G[p + 1, q] * u) * (1 - v) + (G[p, q + 1] * (1 - u) + G[p + 1, q + 1] * u) * v
    k = names.index("collar"); piece = g.pieces[k]; C = piece.edges[2][-1, 0]; high = piece.edges[4][0, 1]; foot = np.concatenate([g.rim[("collar", e)] for e in ("low_a", "low_b", "low_c")]); foot = foot[np.argsort(g.flat[foot, 0])]; Xf, F = g.flat[foot, 0], g.X[g.who[foot]].astype(float); J = f.b.j; axis = unit(J[f.at["head"]] - J[f.at["neck_01"]]); axis = unit(axis + (0, 0, .8)); gx, gy = np.linspace(0, C, 181), np.linspace(0, high, 10); raw = np.stack([np.interp(gx, Xf, F[:, i]) for i in range(3)], 1); fair = along(raw, .014); w = ss(gy, 0, .009)[None, :, None]; P = (raw[:, None] * (1 - w) + fair[:, None] * w) + axis * gy[None, :, None]
    for _ in range(7): d, n = R(P.reshape(-1, 3)); n = unit(n - axis * (n @ axis)[:, None]); go = (n * np.clip(close - d, -.004, .012)[:, None]).reshape(P.shape) * ss(gy, 0, .012)[None, :, None]; P += along(go, .012)
    i, y, X = lay(k, P, gx, gy); up = y > 1e-6; g.X[g.who[i[up]]] = X[up].astype(F32); fixed = [g.who[i[up]]]
    if "fall" in names:
        k = names.index("fall"); low = np.vstack(g.pieces[k].edges)[:, 1].min() - .001; gt = np.r_[0, .0010, .0020, .0032, .0046, np.linspace(.0075, -low, 13)]; T = along(P[:, -1], .006); side = np.gradient(T, axis=0); side[0] = side[-1] = side[1] + side[-2]; o = unit(np.cross(side, axis)); mid = T.mean(0); o *= np.sign((o * (T - mid)).sum()); Q = T[:, None] + o[:, None] * (.0026 * ss(gt, 0, .0045) + .26 * np.maximum(gt - .002, 0))[None, :, None] + axis * (.0013 * ss(gt, 0, .0012) * (gt < .006) - .97 * np.maximum(gt - .0012, 0))[None, :, None]
        for _ in range(10): d, n = R(Q.reshape(-1, 3)); go = (n * np.clip(.0090 - d, 0, .012)[:, None]).reshape(Q.shape) * ss(gt, .004, .016)[None, :, None]; Q += along(go, .010)
        i, y, X = lay(k, Q[:, ::-1], gx, -gt[::-1]); down = y < -1e-6; g.X[g.who[i[down]]] = X[down].astype(F32); fixed.append(g.who[i[down]])
    fixed = np.unique(np.concatenate(fixed)); g.V[fixed] = 0; return fixed
def pressed(g, fixed, go):
    """Runs go() while the points `fixed` stay where they are."""
    keep = g.free.copy(); g.free[fixed] = 0; go(); g.free = keep
def _drop_shirt(f, g, inner, fine, soft, gap, low, say):
    b = f.b; low = low or min(float(g.X[:, 2].min()) - .10, .75)
    def room(t, h):
        E, j = f.posed(t); V = bent(b.V, b.bone, b.share, E, b.J, j); k = f.head[b.Q].mean(1) < .6; lo, hi = V[f.head < .5].min(0) - .06, V[f.head < .5].max(0) + .06; lo[2] = max(lo[2], low); hi[2] = f.top + .12; return around_all([(V, b.Q[k]), *(inner if t == 1 else [x for x in inner if len(x) < 3])], h, (lo, hi)), (E, j), V
    R, (E0, j0), V = room(0., .007); g.settle([(R, gap, None)], 160, 2, start=.03, calm=.97, pull=.012, soft=soft, say=say); bone, share = four(f.shares(g.X, rounds=14, edges=g.edge))
    for t in (.3, .6, .85, 1.):
        R, (E, j), V = room(t, .007); rest = np.linalg.solve(np.einsum("nk,nkij->nij", share, E0[bone]), (g.X - np.einsum("nk,nki->ni", share, j0[bone] - np.einsum("nkij,nkj->nki", E0[bone], b.J[bone])))[..., None])[..., 0]; g.X = bent(rest, bone, share, E, b.J, j).astype(F32); g.V[:] = 0; E0, j0 = E, j; g.settle([(R, gap, None)], 80 if t < 1 else 300, 2, start=.01, calm=.98, pull=.008, soft=soft, say=say)
    R, _, V = room(1., .005); own = f.rooms(1., .006)[0]; caught = [freed(f, g, own)]; names = [p.name for p in g.pieces]; tuck = getattr(g.pieces[0], "tuck", None)
    if tuck: k = (f.arm < .3) & (np.abs(b.S[:, 2] - tuck) < .02); w = hull(b.S[k][:, :2]); mid = (w.min(0) + w.max(0)) / 2; line_ = g.pieces[0].L - (g.pieces[0].top_ - tuck) - .012; W = g.pieces[0].edges[1][-1, 0]
    for i, n in enumerate((300, 150)[:fine] if not tuck else (260, 300, 150)[:fine + 1]):
        if i or not tuck: g.finer(); caught.append(freed(f, g, own))
        rooms, aim = [(R, gap, None)], None
        if tuck:
            # the way from the collar to the belt goes over the shoulder and the chest: it is longer in front than at the sides and at the back
            y = np.full(g.n, 9.); body = np.isin(g.piece, [names.index("front"), names.index("back")]); more = .010 + .020 * (g.piece[body] == names.index("front")) * np.cos(np.clip(g.flat[body, 0] / W, -1, 1) * math.pi / 2); np.minimum.at(y, g.who[body], g.flat[body, 1] + more); low_ = np.flatnonzero(y < line_ + .004); d = unit(g.X[low_, :2] - mid); r = np.array([((w - mid) @ q).max() for q in d]) + .0045; aim = (low_, np.column_stack([mid + d * r[:, None], tuck - (line_ - y[low_])]).astype(F32), .22)
        for part in (n // 3, n // 3, n - 2 * (n // 3)): pressed(g, stand_up(f, g, R), lambda: g.settle(rooms, part, 2, soft=soft, aim=aim, say=say))
    caught.append(freed(f, g, own, 12)); pressed(g, stand_up(f, g, R), lambda: g.settle(rooms, 40, 2, soft=soft, aim=aim, say=say)); stand_up(f, g, R); print("FOLK shirt: points that were caught in folds:", caught, flush=True)
    print("FOLK shirt", g.n, "points, threads longer by", [round(100 * q, 2) for q in g.strain()], "%", flush=True); return g
def kept(name, build, drape):
    """The draped garment; with DRAPES=folder it is remembered there, so that a second look at the same person is quick. build() cuts it, drape() hangs it."""
    f = os.environ.get("DRAPES") and os.path.join(os.environ["DRAPES"], f"{name}_{LEVEL[0]}.npz")
    if f and os.path.exists(f):
        D = np.load(f); g = build()
        for _ in range(int(D["finer"])): g.finer()
        if g.n == len(D["X"]): g.X = D["X"].astype(F32); return g
    g = drape(build())
    if f: os.makedirs(os.path.dirname(f), exist_ok=True); np.savez(f, X=g.X, finer=g.halved)
    return g
