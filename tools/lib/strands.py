"""How hair grows, falls, and is cut. Only numbers, no Blender: guide hairs leave the scalp the way they are combed, follow gravity, lie on the head, on the shoulders, and on each other, and stop where the scissors cross them. The rest of the hair follows its nearest guides.
Metres and axes as in person.py: seen from between the eyes, the face looks to -y, its left side is +x."""
import numpy as np
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def table(t, a): k = np.array(t, float); return np.interp(a, k[:, 0], k[:, 1])

class Field:
    """How far every place is from a head, positive outside, and which way leads away from it."""
    def __init__(f, nearest, low=(-.152, -.112, -.20), high=(.152, .260, .200), step=.004, more=None):
        """nearest(places) gives the closest places on the surface and the directions away from it there. more(places) = how far they are from anything else, like the shoulders."""
        f.low, f.step, f.more = np.array(low), step, more; f.n = np.ceil((np.array(high) - f.low) / step).astype(int) + 1; g = np.stack(np.meshgrid(*[f.low[i] + step * np.arange(f.n[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3); p, n = nearest(g); d = g - p; far = np.linalg.norm(d, axis=1); side = np.where((d * n).sum(1) >= 0, 1., -1.); f.d = (far * side).reshape(f.n).astype(np.float32); f.g = unit(np.stack(np.gradient(f.d, step), -1)).astype(np.float32)
    def _at(f, A, P):
        q = np.clip((P - f.low) / f.step, 0, f.n - 1.001); i = q.astype(int); w = q - i; out = 0.
        for k in range(8): c = np.array(((k >> 2) & 1, (k >> 1) & 1, k & 1)); j = i + c; m = np.prod(np.where(c, w, 1 - w), -1); v = A[j[..., 0], j[..., 1], j[..., 2]]; out = out + v * (m[..., None] if v.ndim > m.ndim else m)
        return out
    def _head(f, P): return f._at(f.d, P) + np.linalg.norm(P - np.clip(P, f.low, f.low + (f.n - 1) * f.step), axis=-1)
    def far(f, P): d = f._head(P); return np.minimum(d, f.more(P)) if f.more else d
    def away(f, P):
        g = unit(f._at(f.g, P))
        if not f.more: return g
        e = 1e-3; b = f.more(P); s = np.stack([f.more(P + e * a) - f.more(P - e * a) for a in np.eye(3)], -1); return np.where((b < f._head(P))[..., None], unit(s), g)
def shoulders(P):
    """How far places are from the neck, the shoulders, and the chest of an average woman (tools/people/bodies.npz) in a shirt."""
    def rod(a, b, r): a, b = np.array(a), np.array(b); t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - t[..., None] * (b - a), axis=-1) - r
    Q = P * (1, 1, 1); Q[..., 0] = np.abs(Q[..., 0]); P = Q; x = P - (0, .086, -.345); x = x / np.stack([.158 + 0 * x[..., 0], .108 + 0 * x[..., 0], np.where(x[..., 2] < 0, .42, .150)], -1); k = np.linalg.norm(x, axis=-1); chest = (k - 1) * .108; d = [rod((0, .066, -.09), (0, .112, -.20), .053), rod((0, .116, -.238), (.10, .115, -.245), .054), rod((.10, .115, -.245), (.172, .106, -.268), .054), rod((.172, .106, -.268), (.236, .098, -.62), .046), rod((.026, .100, -.166), (.165, .107, -.262), .044), chest]; s = 90.; return -np.log(sum(np.exp(-s * np.clip(q, -.2, .5)) for q in d)) / s

class Style:
    """One hairstyle. comb: how the hair leaves the scalp ("part", "crown", "swept", "up", "tie"). part: where the parting is. top: from how many degrees above the hairline the long hair grows, by the direction round the head. cut: height of the scissors in the same way. The rest says how it lies: lift, volume, gravity, clump (how much hairs gather in locks), lock (how much locks gather in bigger ones), messy, curl (radius, turns per metre), grade (share of the length that is left at the sides), ramp (from how many degrees above the hairline the length grows, and where it is full), short (locks shorter than this are only single hairs), blend (over how many degrees the long hair thins out into the short hair below)."""
    def __init__(s, **k): s.__dict__.update(dict(part=0., top=[(0, 0), (180, 0)], cut=None, length=.2, lift=.4, volume=.015, gravity=.4, clump=.5, lock=0., messy=.04, jitter=.006, curl=None, guides=1100, steps=44, bangs=None, tail=None, bun=None, tie=None, tuck=0., wide=.0042, wisps=3000, loose=7000, rows=16, layered=0., tip=.45, edge=0, grade=None, ramp=(2, 26), short=0., blend=1.2), **k); s.falls = s.cut is not None and min(z for _, z in s.cut) < -.15  # reaches the shoulders

def spread(P, n, r):
    """n of the places P, evenly spread."""
    keep = [int(r.integers(len(P)))]; d = np.linalg.norm(P - P[keep[0]], axis=1)
    for _ in range(min(n, len(P)) - 1): i = int(d.argmax()); keep.append(i); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
    return np.array(keep)
def combing(S, P, N):
    """The way the hair is combed at the scalp."""
    n = len(P)
    if S.comb == "part": back = ss(P[:, 1], .065, .125); s = np.where(P[:, 0] >= S.part, 1., -1.) * (1 - back) + np.tanh(P[:, 0] / .03) * back; flow = np.stack([s * (1 - .70 * back), .10 + .5 * back, -.2 - .8 * back], -1)
    elif S.comb == "crown": flow = P - np.array((.008, .145, .10)); flow[:, 2] *= .3; whirl = 1.15 * (1 - ss(np.linalg.norm(flow, axis=1), .006, .055)); c, s = np.cos(whirl), np.sin(whirl); flow = np.stack([flow[:, 0] * c - flow[:, 1] * s, flow[:, 0] * s + flow[:, 1] * c, flow[:, 2]], -1)  # hair turns round the crown
    elif S.comb == "swept": k = ss(P[:, 0], S.part - .004, S.part + .004); flow = np.stack([1.55 * k - .55, .42 + 0 * k, .85 * k - .75], -1)
    elif S.comb == "neat":  # a side parting on top; behind the crown and at the sides the hair falls from the crown
        k = ss(P[:, 0], S.part - .004, S.part + .004); x = P[:, 0]; near = 1 - ss(P[:, 1], .005, .050); top = np.stack([1.55 * k - .55, .62 - .27 * (1 - k) + .75 * near, -.75 * (1 - k) - 1.6 * k * ss(x, .046, .072)], -1); flow = P - np.array((.010, .138, .10)); flow[:, 2] = flow[:, 2] * .5 - .035; whirl = .9 * (1 - ss(np.hypot(flow[:, 0], flow[:, 1]), .006, .040)); c, s = np.cos(whirl), np.sin(whirl); flow = unit(np.stack([flow[:, 0] * c - flow[:, 1] * s, flow[:, 0] * s + flow[:, 1] * c, flow[:, 2]], -1)); back = ss(P[:, 1], .070, .128)[:, None]; flow = unit(top) * (1 - back) + flow * back
    elif S.comb == "up": flow = np.stack([P[:, 0] * 3, np.full(n, -.55), np.full(n, .35)], -1)
    elif S.comb == "front": flow = np.stack([P[:, 0] * 4, np.full(n, -1.), np.full(n, -.3)], -1)
    else: flow = np.array(S.tie) - P
    flow = unit(flow); return unit(flow - (flow * N).sum(-1, keepdims=True) * N)
def grown(S, P, field, above, a, r, lift=None):
    """Guide hairs from the places P on the scalp: hairs x steps x 3. above = how many degrees each root is above the hairline, a = the direction round the head."""
    n, steps = len(P), S.steps; N = field.away(P); lift = S.lift if lift is None else lift; layer = r.random(n); high = above.argsort().argsort() / max(n - 1, 1); centres = P[r.choice(n, max(n // 9, 1), replace=False)]; lock = np.linalg.norm(P[:, None] - centres[None], axis=-1).argmin(1); wild = unit(r.normal(size=(len(centres), 3)))[lock] * S.clump * .20 + r.normal(size=(n, 3)) * S.messy * .5; flow = combing(S, P, N); top = ss(above, 4, 50) if S.comb != "up" else np.ones(n); top = top * (1 - .75 * ss(P[:, 1], .070, .140)) * (1 - .6 * ss(np.abs(P[:, 0]), .045, .070)) if S.comb == "neat" else top
    away = unit(N + (0, -.25, .8)) if S.comb == "up" else N; d = unit(flow * (1 - lift * top)[:, None] + away * (lift * top)[:, None] + wild); L = S.length * (1 + .08 * r.normal(size=n)); L = L * (S.grade + (1 - S.grade) * np.maximum(ss(above - table(S.top, a), *S.ramp), ss(-a, -62, -40))) if S.grade else L; h = L / steps; path = [P + N * .0008]; gap = .0012 + S.volume * (.10 + .82 * high + .08 * layer) * (.35 + .65 * top); front = a + 9 * r.normal(size=len(centres))[lock] < 84; rise = max(2., .016 / S.length * steps)  # hair from further up lies on hair from below
    for k in range(steps):
        q = path[-1]
        if S.comb == "tie": f = np.array(S.tie) - q; left = np.linalg.norm(f, axis=1); d = unit(d * .5 + unit(f) * .6); s = np.minimum(h, left)
        else:
            d = unit(d + np.array((0, 0, -1.)) * S.gravity * (.25 + 1.2 * k / steps) * (44 / steps) + wild * .10); s = h
            if S.falls: goal = np.where(front, .004 - .016 * layer, .184 + .014 * layer); d = unit(d + np.stack([0 * h, np.where(front, .55, 1.0) * np.clip((goal - q[:, 1]) / .045, -1, 1) * np.where(front, ss(-q[:, 2], .085, .155), ss(-q[:, 2], .0, .10)), 0 * h], -1))
        q = q + d * s[:, None]; far, m = field.far(q), field.away(q); need = .0018 + gap * min(1, (k + 1) / rise); low = q[:, 2] < -.12; push = np.where(far < need, need - far, 0); push = np.where(low & (field.more is None), 0, push); q = q + m * push[:, None]; hug = np.clip(far - gap * 1.25, 0, .02) * (far < .07) * ss(q[:, 2], -.085, -.045) * .55 * (S.comb != "up"); q = q - m * hug[:, None]; d = unit(q - path[-1])
        if S.falls: rest = low & (push > 0) & (m[:, 2] > .2); down = np.stack([0 * h, np.where(front, -.8, .8), 0 * h - 1.], -1); down = unit(down - (down * m).sum(1, keepdims=True) * m); d = np.where(rest[:, None], down, d)  # what lands on a shoulder slides off it, forwards or backwards
        path.append(q)
    G = np.stack(path, 1)
    if S.falls: half = P[:, 0] >= S.part; K = np.argsort(np.linalg.norm(P[:, None] - P[None], axis=-1) + (front[:, None] != front[None]) + (half[:, None] != half[None]), 1)[:, 1:10]; usual = np.median(G[K] - G[K][:, :, :1], 1) + G[:, :1]; odd = np.linalg.norm(G - usual, axis=-1).max(1) > .065; G[odd] = usual[odd]  # a hair that went its own way follows its neighbours
    if S.lock:  # locks gather in bigger ones towards the tips
        big = centres[r.choice(len(centres), max(len(centres) // 4, 1), replace=False)]; own = (np.linalg.norm(P[:, None] - big[None], axis=-1) + .5 * (beside(S, P)[:, None] != beside(S, big)[None])).argmin(1); lead = np.array([np.flatnonzero(own == i)[np.linalg.norm(P[own == i] - b, axis=1).argmin()] if (own == i).any() else 0 for i, b in enumerate(big)]); t = np.linspace(0, 1, steps + 1); G = G + (G[lead[own]] + .35 * (P - P[lead[own]])[:, None] - G) * (S.lock * ss(t, .15, .9) * r.uniform(.6, 1., n)[:, None])[..., None]
    for _ in range(10): G[:, 1:-1] += .5 * ((G[:, :-2] + G[:, 2:]) / 2 - G[:, 1:-1])
    return G
def trimmed(S, G, cut, skull, r, rows, jitter=None):
    """The scissors: every hair stops where it crosses the line. Gives `rows` places along what is left of each."""
    n, m = G.shape[:2]; t = np.linspace(0, 1, rows) ** (1.25 if S.length > .25 else 1.)
    if cut is None: end = np.full(n, m - 1.)
    else:
        a = np.degrees(np.arctan2(np.abs(G[..., 0] - skull[0]), -(G[..., 1] - skull[1]))); line = table(cut, a) + (r.normal(size=n) * (S.jitter if jitter is None else jitter))[:, None] + (S.layered * r.random(n) ** 2)[:, None]; below = (G[..., 2] < line) & (np.arange(m) > 2); end = np.where(below.any(1), below.argmax(1), m - 1).astype(float)
        i = np.maximum(end.astype(int), 1); j = np.arange(n); z0, z1 = G[j, i - 1, 2] - line[j, i - 1], G[j, i, 2] - line[j, i]; end = np.where(below.any(1), i - 1 + np.clip(z0 / np.maximum(z0 - z1, 1e-9), 0, 1), end)
    x = t[None] * end[:, None]; i = np.minimum(x.astype(int), m - 2); w = (x - i)[..., None]; j = np.arange(n)[:, None]; return G[j, i] * (1 - w) + G[j, i + 1] * w
def beside(S, X):
    """Which side of the parting places are on, in front of the crown: hair does not mix across it."""
    return np.where(X[:, 0] >= S.part, 1., -1.) * (X[:, 1] < .095) if S.comb in ("part", "swept", "neat") else np.zeros(len(X))
def followed(S, G, R, P, r, field=None, gather=None, near=3):
    """Hairs from the places P that follow the guides G (with the roots R): shaped like their nearest guides and drawn together in locks towards the tips."""
    D = np.concatenate([np.linalg.norm(P[i:i + 1500, None] - R[None], axis=2) + .25 * np.abs(beside(S, P[i:i + 1500])[:, None] - beside(S, R)[None]) for i in range(0, len(P), 1500)])
    if S.falls: fork = np.where(G[:, -1, 1] < .09, 1., -1.); first = D.argmin(1); D = D + .5 * (fork[first][:, None] != fork[None])  # nothing hangs between the hair in front of a shoulder and the hair behind it
    k = np.argpartition(D, near, axis=1)[:, :near]; d = np.take_along_axis(D, k, 1); w = 1 / (d + .0015) ** 2; w /= w.sum(1, keepdims=True); move = G - G[:, :1]; C = (move[k] * w[..., None, None]).sum(1) + P[:, None]; first = k[np.arange(len(P)), d.argmin(1)]; t = np.linspace(0, 1, G.shape[1]); gather = S.clump if gather is None else gather; pull = (gather * r.uniform(.55, 1.05, len(P)))[:, None] * ss(t, .04, .85)[None]; off = unit(r.normal(0, 1, (len(P), 3))) * (.0030 * r.random(len(P)) ** .5)[:, None]; C = C + (G[first] + off[:, None] - C) * pull[..., None]
    if field is not None:  # nothing goes through the skin
        for _ in range(3): far = field.far(C); C = C + field.away(C) * (np.clip(.0016 - far, 0, .02) * (far > -.03) * (np.arange(C.shape[1]) > 0))[..., None]
    return C
def over_ears(C, field):
    """Hair that is drawn back from the temples goes over the ears and lies behind them, never through them. field.ears = [(y, height of the upper edge of the ear there)] from the front to the back."""
    E = getattr(field, "ears", None)
    if E is None: return C
    y0, y1 = E[0, 0], E[-1, 0]; t = np.linspace(0, 1, C.shape[1])[None]; y = C[..., 1]; root = C[:, :1]; before = (root[..., 1] < y0 + .012) | (root[..., 2] > np.interp(root[..., 1], E[:, 0], E[:, 1])); near = (np.abs(C[..., 0]) > .050) & before; top = np.interp(y, E[:, 0], E[:, 1]) + .0030 + .010 * np.clip(root[..., 2] + .01, 0, .05); need = np.clip(top - C[..., 2], 0, .040) * near * ss(y, y0 - .022, y0 - .001) * ss(-y, -(y1 + .030), -(y1 - .004)); up = need.copy()
    for _ in range(5): up[:, 1:-1] = np.maximum(up[:, 1:-1], (up[:, :-2] + up[:, 2:]) / 2 * .96)
    for _ in range(3): up[:, 1:-1] = .5 * up[:, 1:-1] + .25 * (up[:, :-2] + up[:, 2:])
    up = np.maximum(up, need) * ss(t, 0, .06); was = field.far(C); C = C + up[..., None] * np.array((0, 0, 1.)); on = ss(up, .0005, .004)
    for _ in range(3): far = field.far(C); C = C - field.away(C) * (np.clip(far - np.minimum(was, .010), -.004, .02) * on)[..., None]
    return C
def on_ears(C, field, kind):
    """Which hairs still cross an ear: strands from the temples that did not get over it, and short hairs that would grow on it."""
    E = getattr(field, "ears", None)
    if E is None: return np.zeros(len(C), bool)
    y, z, x = C[..., 1], C[..., 2], np.abs(C[..., 0]); hit = ((y > E[0, 0] - .001) & (y < E[-1, 0] + .003) & (z < np.interp(y, E[:, 0], E[:, 1]) + .0012) & (z > -.055) & (x > (.062 if kind == 3 else .066))).any(1); return hit if kind == 3 else hit & (C[:, 0, 1] < E[-1, 0] - .006)
def waves(S, C, out, r, much=1.):
    """Curls, and the small unrest that every hair has."""
    n, m = C.shape[:2]; tan = unit(np.gradient(C, axis=1)); side = unit(np.cross(tan, out)); arc = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=-1), 1)], 1); t = np.linspace(0, 1, m)[None]
    if S.curl: radius, turns = S.curl; ph = arc * turns * 2 * np.pi * r.uniform(.88, 1.12, (n, 1)) + r.random((n, 1)) * 2 * np.pi * .30 + 54. * C[:, :1, 0] + 30. * C[:, :1, 1]; a = radius * ss(t, .06, .5) * r.uniform(.7, 1.3, (n, 1)); C = C + side * (a * np.sin(ph))[..., None] + out * (a * .8 * (1 + np.cos(ph)))[..., None]
    for turns, a in (9., .0011), (23., .00045): ph = r.uniform(0, 6.283, (n, 2, 1)); C = C + much * a * ss(t, .05, .5)[..., None] * (side * np.sin(arc * turns * 6.283 + ph[:, 0])[..., None] + out * .6 * np.sin(arc * turns * 5.1 + ph[:, 1])[..., None])
    return C
def outward(C, field, skull):
    """The directions the hair is lit by: those of the head where it lies close, those of a smooth body around it further away."""
    far = field.far(C)[..., None]; c = np.array(skull) * (1, 1, 0) + np.stack([0 * C[..., 0], 0 * C[..., 0], np.minimum(C[..., 2], skull[2])], -1); k = np.exp(-(np.clip(far, 0, 1) / .03) ** 2); return unit(field.away(C) * k + unit(C - c) * (1 - k))

def alone(C, cell=.006):
    """Which locks lie on the forehead all by themselves. In reality only single hairs do."""
    k = C.shape[1] // 5; P = C[:, k:].reshape(-1, 3); q = np.floor(P / cell).astype(np.int64) + 512; step = np.array((1, 1024, 1048576)); u, inv, c = np.unique(q @ step, return_inverse=True, return_counts=True); inv = inv.ravel(); many = np.zeros(len(u))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1): x = u + np.array((a, b, d)) @ step; i = np.searchsorted(u, x).clip(0, len(u) - 1); many += np.where(u[i] == x, c[i], 0)
    many = many[inv]; bare = (P[:, 1] < .025) & (P[:, 2] > .012) & (many < .33 * np.median(many)); return bare.reshape(len(C), -1).mean(1) > .25
def bun_place(S, field):
    """Where a bun sits: on the hair of the head below the place where all hair comes together, so that it swallows the knot. Gives (middle of its base, the direction away from the head, and two directions across)."""
    tie = np.array(S.tie, float); axis = unit(field.away(tie[None])[0] * (1, 1, .55) + (0, .5, 0)); e1 = unit(np.cross(axis, (1., 0, 0))); return tie - field.away(tie[None])[0] * max(float(field.far(tie[None])[0]) - S.volume - .003, 0), axis, e1, np.cross(axis, e1)
def head_of_hair(S, scalp, field, skull, r, amount=1.):
    """All hairs of a style. scalp(n) gives n random places on the hairy skin with the degrees above the hairline and the direction round the head. Gives a list of (hairs x rows x 3, kind): kind 0 = wisps close to the skin, 1 = wisps outside, 2 = single hairs, 3 = the short fine hairs along the hairline."""
    sets = []
    def layer(S, lift=None, only=None, cut=S.cut, size=1., gather=None, jitter=None):
        P, above, a = scalp(max(S.guides * 14, 12000)); ok = above > table(S.top, a) + np.where(table(S.top, a) > 9, S.blend, 1.2) * r.normal(0, 1, len(P)); ok = ok & only(P, a) if only else ok; P, above, a = P[ok], above[ok], a[ok]
        if len(P) < 12: return
        i = spread(P, S.guides, r); R = P[i]; G = trimmed(S, grown(S, R, field, above[i], a[i], r, lift), cut, skull, r, S.rows, jitter)
        n = int(S.wisps * size * amount); k = r.choice(len(P), n); C = over_ears(followed(S, G, R, P[k] + r.normal(0, .0011, (n, 3)), r, field, gather), field); C = waves(S, C, outward(C, field, skull), r); tiny = np.linalg.norm(np.diff(C, axis=1), axis=-1).sum(1) < S.short; lost = alone(C) | tiny; few = C[lost]; seen = (tiny | (above[k] > 3.5))[lost]; C = C[~lost]; n = len(C)  # a long hair that lies on the forehead by itself starts inside the hair, not in front of it
        if len(few): few = np.repeat(few, 5, 0); few = few + (unit(r.normal(0, 1, (len(few), 3))) * (.0022 * r.random(len(few)) ** .5)[:, None])[:, None] * np.linspace(.3, 1.6, few.shape[1])[None, :, None]; far = field.far(few); few = few + field.away(few) * (np.clip(.0012 - far, 0, .02) * (np.arange(few.shape[1]) > 0))[..., None]; sets.append((few[np.repeat(seen, 5)], 2))
        far = field.far(C[:, C.shape[1] // 3:]).max(1); deep = far.argsort().argsort() / max(n - 1, 1); sets.append((C[deep < .45], 0)); sets.append((C[deep >= .45], 1))
        n = int(S.loose * size * amount); k = r.choice(len(P), n); C = followed(S, G, R, P[k], r, field, (S.clump if gather is None else gather) * .55); C = over_ears(C, field); C = waves(S, C, outward(C, field, skull), r, 2.2); t = np.linspace(0, 1, S.rows)[None, :, None]; stray = unit(r.normal(0, 1, (n, 3)) + (0, 0, .25)) * (r.gamma(1.6, .0026, n) * (.4 + S.messy * 6))[:, None]; C = C + stray[:, None] * t ** 1.6
        for _ in range(2): far = field.far(C); C = C + field.away(C) * (np.clip(.0014 - far, 0, .02) * (far > -.03) * (np.arange(C.shape[1]) > 0))[..., None]
        down = ((C[..., 1] < .025) & (C[..., 2] > .012) & (C[..., 2] < C[:, :1, 2] - .006)).mean(1) > .08; sets.append((C[~(down & (above[k] < 1 + 2.5 * np.random.default_rng(3).random(n)))], 2))
    if S.bangs: wide, z = S.bangs; front = lambda P, a: (a + r.normal(0, 3.2, len(a)) < wide) & (P[:, 1] + np.abs(r.normal(0, .003, len(a))) < .045); layer(S, only=lambda P, a: ~front(P, a)); B = Style(**{**S.__dict__, "comb": "front", "length": .13, "guides": S.guides // 4, "rows": 14, "clump": S.clump * .8, "gravity": .5}); layer(B, lift=.10, only=front, cut=[(0, z), (wide * .62, z - .002), (wide * .88, z - .012), (wide + 6, z - .034), (180, -.1)], size=.30, jitter=.0025)
    else: layer(S)
    if S.edge:  # the short fine hairs along the hairline
        P, above, a = scalp(9000); ok = np.flatnonzero((above > table(S.top, a) - 2.5) & (above < table(S.top, a) + 3.5) & (table(S.top, a) < 9)); k = r.choice(ok, int(S.edge * amount)) if len(ok) > 20 else []
        if len(k): P = P[k]; N = field.away(P); f = combing(S, P, N); m = 7; L = r.uniform(.004, .020, len(P)) * (1.4 if S.length > .25 else 1.); d = unit(f + N * r.uniform(.0, .22, (len(P), 1)) + r.normal(0, .28, (len(P), 3))); t = np.linspace(0, 1, m)[None, :, None]; C = P[:, None] + d[:, None] * L[:, None, None] * t + (f * .5 + (0, 0, -.45))[:, None] * L[:, None, None] * t ** 2 * .5; far = field.far(C); C = C + field.away(C) * (np.clip(.0008 - far, 0, .02) * (np.arange(m) > 0))[..., None]; sets.append((C, 3))
    if S.tail:
        n, L = int(S.tail[0] * amount), S.tail[1]; tie = np.array(S.tie); t = np.linspace(0, 1, S.rows)[None]; q = np.sqrt(r.random(n)); a = r.random(n) * 2 * np.pi; sx, sy = .0105 * q * np.cos(a), .0105 * q * np.sin(a); fat = 1 + 1.5 * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** .8 * (1 - .35 * t); l = L * (1 + .07 * r.normal(size=n) - .10 * r.random(n) ** 3)[:, None]; X = sx[:, None] * fat; Y = tie[1] - .004 + .115 * L * np.sin(np.clip(t * 2.2, 0, np.pi / 2)) + sy[:, None] * fat * .8 - .022 * t ** 2; Z = tie[2] + .006 * np.sin(np.clip(t * 6, 0, np.pi)) - l * np.clip(t - .04, 0, 1) ** 1.25 + sy[:, None] * .5; C = np.stack([X, Y, Z], -1); locks = C[r.choice(n, max(n // 40, 1))]; own = np.linalg.norm(C[:, None, S.rows // 3] - locks[None, :, S.rows // 3], axis=2).argmin(1); C = C + (locks[own] - C) * (.45 * ss(t, .25, 1.)[..., None]) * r.uniform(.4, 1., (n, 1, 1)); C = waves(S, C, unit(np.stack([X, Y - tie[1], 0 * X], -1) + 1e-6), r); k = q > .72; sets += [(C[~k], 0), (C[k], 1)]; m = n; F = C[r.choice(n, m)] + (unit(r.normal(0, 1, (m, 3))) * r.gamma(1.6, .003, m)[:, None])[:, None] * t[..., None] ** 1.4; sets.append((F, 2))
    if S.bun:  # the hair is twisted to a rope and wound around itself at the back of the head. bun = (radius, how far it stands out, how many hairs, turns)
        R, high, n, turns = S.bun; n = int(n * amount); m = max(S.rows * 3, 40); t = np.linspace(0, 1, m)[None]; tie, axis, e1, e2 = bun_place(S, field); fat = R * .36; q = np.sqrt(r.random(n))[:, None]; a = (r.random(n) * 2 * np.pi)[:, None]; one = min(.95 / turns, .5); way = 1 - np.clip((t - one) / (.97 - one), 0, 1) ** .9; ring = (R - fat) * (.10 + .90 * way); turn = 2 * np.pi * turns * t + r.normal(0, .05, (n, 1)); lay = high * (.04 + .50 * (1 - way) ** .75); twist = a + 5.5 * turn * .42; thin = fat * (1 - .30 * (1 - way)) * (1 + .05 * r.normal(size=(n, 1))); u = q * thin * np.cos(twist); v = q * thin * np.sin(twist); out = np.cos(turn)[..., None] * e1 + np.sin(turn)[..., None] * e2; C = tie + axis * (lay + v)[..., None] + out * (ring + u)[..., None]; C = C + r.normal(0, .0005, (n, 1, 3)); far = field.far(C); C = C + field.away(C) * np.clip(.0016 - far, 0, .03)[..., None]; k = q[:, 0] > .70; sets += [(C[~k], 0), (C[k], 1)]; F = C[r.choice(n, n // 2)] + (unit(r.normal(0, 1, (n // 2, 3))) * r.gamma(1.5, .0011, n // 2)[:, None])[:, None] * np.sin(np.pi * t[..., None]); sets.append((F, 2))
    if S.tuck: sets = [(C - outward(C, field, skull) * (S.tuck * .03 * ss(np.linspace(0, 1, C.shape[1]), .7, 1.))[None, :, None], k) for C, k in sets]
    return [(C[~on_ears(C, field, k)], k) for C, k in sets]
