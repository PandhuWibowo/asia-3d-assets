"""Boats: smooth skins with real openings for windows, planked decks, rails, stairs, and cushions.
Design coordinates as in solid.py: s = towards the bow, x = to the left (port), z = up from the keel, in metres.
A skin is a function (u, v) -> place. Its sheets are cut in the plane (u, v) and then bent, so every window has a clean edge and the reflections stay calm: the shading comes from the function, not from the triangles."""
from millimetres import *
from shapes import line_distance, is_inside
import textiles
V3 = lambda *a: np.stack(np.broadcast_arrays(*[np.asarray(k, float) for k in a]), -1)
none = lambda: bag()
def pchip(x, Y):
    """A smooth curve through the values Y at the places x that never swings past them. Returns a function; columns stay columns."""
    x = np.asarray(x, float); Y = np.asarray(Y, float); flat = Y.ndim == 1; Y = Y.reshape(len(x), -1); h = np.diff(x)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); m[0], m[-1] = d[0], d[-1]
    if len(x) > 2: a, b = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; same = d[:-1] * d[1:] > 0; m[1:-1] = np.where(same, (a + b) / (a / np.where(same, d[:-1], 1) + b / np.where(same, d[1:], 1)), 0)
    def f(q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2); H = h[i, 0]; t = (q - x[i]) / H; low, high = t < 0, t > 1; T = np.clip(t, 0, 1)[..., None]; H = H[..., None]
        y = Y[i] * (1 + 2 * T) * (1 - T) ** 2 + H * m[i] * T * (1 - T) ** 2 + Y[i + 1] * T * T * (3 - 2 * T) + H * m[i + 1] * T * T * (T - 1)
        y = np.where(low[..., None], Y[0] + m[0] * (q - x[0])[..., None], np.where(high[..., None], Y[-1] + m[-1] * (q - x[-1])[..., None], y)); return y[..., 0] if flat else y
    return f

# ---------------------------------------------------------------- flat webs
def dense(G, step, closed=True):
    """Extra points on the long sides of an outline."""
    G = np.asarray(G, float); B = np.roll(G, -1, 0) if closed else G[1:]; A = G if closed else G[:-1]; out = [a + (b - a) * np.arange(k)[:, None] / k for a, b, k in zip(A, B, np.maximum(1, np.ceil(np.linalg.norm(B - A, axis=1) / step - 1e-6)).astype(int))]
    return np.concatenate(out + ([] if closed else [G[-1:]]))
def round_(G, r, n=6): return rounded2(np.asarray(G, float), r if LEVEL[0] < 3 else 0, n)
def web(loops, inner=None):
    """Triangles between an outline and its holes that also use the points `inner`."""
    P = np.vstack([*loops] + ([inner] if inner is not None and len(inner) else [])); E, k = [], 0
    for g in loops: E += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]; k += len(g)
    c = P.mean(0); size = np.abs(P - c).max(); v, _, F, back, *_ = delaunay_2d_cdt([Vector(p) for p in (P - c) / size], E, [], 0, 1e-7); V = np.array([tuple(p) for p in v]) * size + c; T = np.array([f for f in F if len(f) == 3], int); m = V[T].mean(1); inside = np.zeros(len(T), bool)
    for g in loops: inside ^= is_inside(m, g)
    T = T[inside]; near = np.array([b[0] if b else -1 for b in back]); new = near < 0; near[new] = len(P) + np.arange(new.sum()); A = np.vstack([P, V[new]]); T = near[T]; w = A[T]; e, f = w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]; turn = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; T[turn < 0] = T[turn < 0][:, ::-1]; return A, T[np.abs(turn) > 1e-12]
def faced(P, N):
    """Turns triangles so that they look the way of their normals."""
    bad = dot(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), N.mean(1)) < 0; P, N = P.copy(), N.copy(); P[bad], N[bad] = P[bad][:, ::-1], N[bad][:, ::-1]; return P, N

class Skin:
    """f(u, v) -> places. out = +1 or -1: on which side of the surface the open air is. U, V = lines on which the sheets get their points."""
    def __init__(k, f, U, V, out=1): k.f, k.U, k.V, k.out = f, np.asarray(U, float), np.asarray(V, float), out
    def normal(k, u, v, e=.002): return unit(np.cross(k.f(u + e, v) - k.f(u - e, v), k.f(u, v + e) - k.f(u, v - e))) * k.out
    def at(k, u, v, off=0.): u, v = np.asarray(u, float), np.asarray(v, float); p = k.f(u, v); return p + k.normal(u, v) * off if off else p
    def fit(k, g): d = pick(.16, .30, .8, 1.8); return dense(g, d)
    def sheet(k, loops, mat, off=0., back=False, uv=None):
        """The part of the skin inside loops[0] and outside the others. off = how far above the skin; back = seen from inside."""
        loops = [np.asarray(g, float) for g in (loops if isinstance(loops, (list, tuple)) else [loops])]; loops = [k.fit(g) for g in loops]; a, b = loops[0].min(0), loops[0].max(0); U, V = k.U[(k.U > a[0]) & (k.U < b[0])], k.V[(k.V > a[1]) & (k.V < b[1])]
        q = np.stack(np.meshgrid(U, V, indexing="ij"), -1).reshape(-1, 2); near = pick(.05, .09, .22, .5)
        if len(q): q = q[is_inside(q, loops[0])]
        for g in loops[1:]: q = q[~is_inside(q, g)] if len(q) else q
        for g in loops: q = q[line_distance(q, g) > near] if len(q) else q
        A, T = web(loops, q); p, n = k.at(A[:, 0], A[:, 1], off), k.normal(A[:, 0], A[:, 1]); n = -n if back else n; P, N = p[T], n[T]; W = None if uv is None else np.asarray(uv(A, p), float)[T]
        if W is None: P, N = faced(P, N); return Piece(P, mat, N)
        bad = dot(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), N.mean(1)) < 0; P[bad], N[bad], W[bad] = P[bad][:, ::-1], N[bad][:, ::-1], W[bad][:, ::-1]; return Piece(P, mat, N, W)
    def reveal(k, g, a, b, mat):
        """The edge of an opening, from `a` to `b` above the skin."""
        g = k.fit(np.asarray(g, float)); g = np.vstack([g, g[:1]]); A, B = k.at(g[:, 0], g[:, 1], a), k.at(g[:, 0], g[:, 1], b); P = quads(np.stack([A, B]))[0]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = (n * (A[:-1].mean(0) - P.mean(1))).sum(); return Piece(P if s > 0 else P[:, ::-1], mat, smooth=50)
    def stroke(k, path, w, mat, off=.003, closed=False):
        """A ribbon that lies on the skin."""
        q = dense(path, pick(.12, .25, .7, 1.6), closed); q = np.vstack([q, q[:1]]) if closed else q; c, n = k.at(q[:, 0], q[:, 1], off), k.normal(q[:, 0], q[:, 1]); T = np.gradient(c, axis=0)
        if closed: T[0] = T[-1] = c[1] - c[-2]
        d = unit(np.cross(n, T)) * w / 2; P = quads(np.stack([c - d, c + d]))[0]; N = quads(np.stack([n, n]))[0]; return Piece(*faced(P, N)[:1], mat, faced(P, N)[1])
    def rope(k, path, r, mat, off=0., closed=False, n=10): q = dense(path, pick(.10, .22, .6, 1.5), closed); return sweep(k.at(q[:, 0], q[:, 1], off), r, mat, closed, up=k.normal(q[:, 0], q[:, 1]), n=n)
    def window(k, g, glass="glass_dark", deep=.022, frame=.0, inner="trim_black", bars=()):
        """A pane set a little below the skin, with the edge of the opening, a frame of `frame` metres, and bars = [(line, width)] in front of the glass. The hole itself belongs into the sheet around it."""
        out = [k.sheet(g, glass, -deep)]
        if LEVEL[0] < 3: out.append(k.reveal(g, 0., -deep - .02, inner))
        if frame and LEVEL[0] < 2: out.append(k.rope(g, frame, "chrome", .001, True, 6))
        return bag(*out, *(k.stroke(b, w, inner, -deep + .005) for b, w in bars))

class Ring(Skin):
    """A house or a band around a deck: rows = (z, front, rear, half the width, length and power of the front corner, length and power of the rear corner). u runs in metres from the middle of the front along the side to the middle of the rear."""
    def __init__(k, rows, warp=None, V=None, out=1, ref=None):
        R = np.asarray(rows, float); k.R = pchip(R[:, 0], R[:, 1:]); k.warp = warp; z = float(np.median(R[:, 0]) if ref is None else ref); a, b, W, Lf, pf, Lb, pb = k.R(z); arc = lambda L, p: float(np.linalg.norm(np.diff(k.corner(np.linspace(0, np.pi / 2, 60), L, W, p), axis=0), axis=1).sum()); k.cf, k.cr = arc(Lf, pf), arc(Lb, pb); k.ls = (a - Lf) - (b + Lb); k.end = k.cf + k.ls + k.cr
        U = np.r_[np.linspace(0, k.cf, pick(30, 17, 9, 5)), k.cf + np.linspace(0, k.ls, max(2, int(k.ls / pick(.4, .8, 1.8, 4)) + 1))[1:], k.cf + k.ls + np.linspace(0, k.cr, pick(20, 11, 6, 4))[1:]]; lo, hi = R[0, 0], R[-1, 0]; super().__init__(k.place, U, np.linspace(lo, hi, max(3, int((hi - lo) / pick(.07, .13, .3, .6)) + 1)) if V is None else V, out)
    @staticmethod
    def corner(t, L, W, p): c, s = np.cos(t), np.sin(t); r = (np.abs(c) ** p + np.abs(s) ** p + 1e-12) ** (-1 / p); return np.stack([L * r * c, W * r * s], -1)
    def place(k, u, z):
        u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); a, b, W, Lf, pf, Lb, pb = np.moveaxis(k.R(z), -1, 0); h = np.pi / 2; f = k.corner(np.minimum(u / k.cf * h, h), Lf, W, pf); r = k.corner(np.clip(h - (u - k.cf - k.ls) / k.cr * h, -h, h), Lb, W, pb); r = np.stack([r[..., 0], r[..., 1]], -1); t = (u - k.cf) / k.ls
        # the rear corner is the front corner turned round: at its start x = W, at its end x = 0
        q = np.clip((u - k.cf - k.ls) / k.cr, 0, 2) * h; e = k.corner(q, W, Lb, pb); s = np.where(t < 0, a - Lf + f[..., 0], np.where(t > 1, b + Lb - e[..., 1], (a - Lf) + ((b + Lb) - (a - Lf)) * t)); x = np.where(t < 0, f[..., 1], np.where(t > 1, e[..., 0], W))
        if k.warp: x = x * k.warp(s)
        return V3(s, x, z)
    def _table(k, z): u = np.linspace(0, k.end, 700); return u, k.place(u[None], np.asarray(z, float)[:, None])
    def side(k, G):
        """An outline drawn from the side, (s, z), becomes one on the skin."""
        G = dense(G, .12); u, q = k._table(G[:, 1]); return np.stack([[np.interp(-s, -r[:, 0], u) for s, r in zip(G[:, 0], q)], G[:, 1]], -1)
    def front(k, G):
        """An outline drawn from the front, (x, z)."""
        G = dense(G, .10); u, q = k._table(G[:, 1]); m = u <= k.cf + k.ls * .3; return np.stack([[np.interp(x, r[m, 1], u[m]) for x, r in zip(G[:, 0], q)], G[:, 1]], -1)
    def rear(k, G):
        """An outline drawn from behind, (x, z)."""
        G = dense(G, .10); u, q = k._table(G[:, 1]); m = u >= k.cf + k.ls; return np.stack([[np.interp(-x, -r[m, 1], u[m]) for x, r in zip(G[:, 0], q)], G[:, 1]], -1)
    def band(k, low, top, a=0., b=None):
        """The outline between two heights; low and top may be functions of s."""
        b = k.end if b is None else b; U = np.unique(np.r_[a, k.U[(k.U > a) & (k.U < b)], np.linspace(a, b, pick(120, 60, 24, 10)), b])
        def line(h):
            if not callable(h): return np.full(len(U), float(h))
            z = np.full(len(U), 0.) + h(k.place(U, np.full(len(U), k.V.mean()))[:, 0])
            for _ in range(4): z = h(k.place(U, z)[:, 0])
            return z
        return np.vstack([np.c_[U, line(low)], np.c_[U, line(top)][::-1]])
    def belt(k, low, top, mat, a=0., b=None, off=0., back=False):
        """A band without openings between a height and another one that may follow the boat, top(s): rows and columns, so both edges stay clean."""
        b = k.end if b is None else b; U = np.unique(np.round(np.r_[a, k.U[(k.U > a) & (k.U < b)], b], 6)); z = np.full(len(U), float(top) if not callable(top) else 0.)
        if callable(top):
            z += k.V.mean()
            for _ in range(5): z = top(k.place(U, z)[:, 0])
        least = z.min(); fixed = k.V[(k.V > low + .012) & (k.V < least - .012)]; fixed = fixed[:: pick(1, 1, 2, 4)]; n = max(1, int(np.ceil((z.max() - least) / pick(.08, .16, .4, 1.)))) if callable(top) else 0; Z = np.array([np.full(len(U), v) for v in np.r_[low, fixed, least]] + [least + (z - least) * i / n for i in range(1, n + 1)]); G = np.broadcast_to(U, Z.shape); p, m = k.at(G, Z, off), k.normal(G, Z) * (-1 if back else 1)
        return Piece(*faced(quads(p)[0], quads(m)[0])[:1], mat, faced(quads(p)[0], quads(m)[0])[1])
    def plan(k, z, off=0., n=None):
        """The outline at one height, once around, seen from above: (s, x)."""
        u = np.unique(np.r_[k.U, np.linspace(0, k.cf, pick(48, 28, 12, 6)), np.linspace(k.cf + k.ls, k.end, pick(30, 16, 8, 4))]); q = k.at(u, np.full(len(u), float(z)), off)[:, :2]; q[0, 1] = q[-1, 1] = 0; return np.vstack([q, (q * (1, -1))[-2:0:-1]])

# ---------------------------------------------------------------- lines and bodies
def sweep(points, r, mat, closed=False, up=(0, 0, 1), n=10, section=None, smooth=50, ends=True):
    """A bar along points that does not roll: its section keeps standing on `up`, one direction or one for every point. section = (across, up) in metres, otherwise a circle of radius r."""
    q = np.asarray(points, float); T = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if closed else unit(np.gradient(q, axis=0)); w = np.broadcast_to(np.asarray(up, float), q.shape); A = np.cross(T, w); bad = np.linalg.norm(A, axis=1) < .05; A[bad] = np.cross(T[bad], (1., .02, 0)); A = unit(A); B = np.cross(A, T)
    if section is None: t = np.linspace(0, 2 * np.pi, seg(n, pick(8, 6, 4, 3)), endpoint=False); S = np.c_[np.cos(t), np.sin(t)] * np.reshape(r, (-1, 1, 1)) if np.ndim(r) else np.c_[np.cos(t), np.sin(t)] * r
    else: S = np.asarray(section, float); S = S if area(S) > 0 else S[::-1]
    S = np.broadcast_to(S, (len(q),) + S.shape[-2:]); g = q[:, None] + A[:, None] * S[..., :1] + B[:, None] * S[..., 1:]; g = np.concatenate([g, g[:, :1]], 1); g = np.concatenate([g, g[:1]]) if closed else g; P = quads(g)[0]; m = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); mid = np.repeat(q if closed else (q[:-1]), S.shape[1], 0); mid = np.concatenate([mid, mid]) if len(mid) * 2 == len(P) else P.mean(1) * 0 + q.mean(0)
    P = P if (m * (P.mean(1) - mid)).sum() > 0 else P[:, ::-1]; out = [P]
    if ends and not closed:
        _, F = filled([S[0]])
        for i, t in ((0, -T[0]), (-1, T[-1])): e = g[i, :-1][F]; out.append(e if np.cross(e[0, 1] - e[0, 0], e[0, 2] - e[0, 0]) @ t > 0 else e[:, ::-1])
    return Piece(np.concatenate(out), mat, smooth=smooth)
def bar_(a, b, r, mat, n=10): return sweep(np.array([a, b], float), r, mat, n=n)
def slab_(G, z0, z1, mat, edge=.01, smooth=40):
    """A flat body seen from above: loops of (s, x)."""
    return plate(G, z0, z1, mat, edge, smooth).to(a=(1, 0, 0), b=(0, 0, 1), c=(0, 1, 0))
def level_(loops, z, mat, down=False, uv=None):
    """A flat face, seen from above, or from below with down."""
    A, T = web([np.asarray(g, float) for g in loops]); p = np.c_[A, np.full(len(A), float(z))][T]; n = np.zeros_like(p); n[..., 2] = -1 if down else 1; U = None if uv is None else uv(A)[T]; bad = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 2] * n[:, 0, 2] < 0; p[bad] = p[bad][:, ::-1]
    if U is not None: U[bad] = U[bad][:, ::-1]
    return Piece(p, mat, n, U)
def block_(c, size, mat, r=.01, puff=0., sub=None, turn=0., tilt=0.):
    """A box with round edges, centre c and size (s, x, z); puff = how far its faces swell, as cushions do; turn = degrees around the upright, tilt = degrees around the x direction (front up)."""
    h = np.asarray(size, float) / 2; r = min(r, h.min() * .98); n = pick(4, 2 if r > .028 else 1, 1, 1); sub = (pick(8, 3, 2, 1) if puff else 1) if sub is None else sub; o = r * np.tan(np.linspace(0, np.pi / 4, n + 1)); k = h - r; P, N = [], []
    if LEVEL[0] == 3: o, k = np.zeros(1), h
    for a in range(3):
        i, j = ((1, 2), (2, 0), (0, 1))[a]; line = lambda q: np.unique(np.round(np.r_[-(k[q] + o[::-1]), np.linspace(-k[q], k[q], sub + 1), k[q] + o], 7)); A, B = line(i), line(j)
        for s in (-1, 1):
            p = np.zeros((len(A), len(B), 3)); p[..., a], p[..., i], p[..., j] = s * h[a], A[:, None], B[None]; q = np.clip(p, -k, k); d = p - q; L = np.linalg.norm(d, axis=-1, keepdims=True); flat = np.zeros(3); flat[a] = s; d = np.where(L > 1e-9, d / np.maximum(L, 1e-9), flat); w = q + d * (r if LEVEL[0] < 3 else 0)
            if puff: t = (1 - (p[..., i] / h[i]) ** 2) * (1 - (p[..., j] / h[j]) ** 2); w[..., a] += s * puff * t.clip(0) ** .6 * min(1, 2.5 * h[a] / max(h[i], h[j]) + (.6 if h[a] == h.min() else 0))
            t = quads(w)[0]; P.append(t if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, a] * s).sum() > 0 else t[:, ::-1])
    p = Piece(np.concatenate(P), mat, smooth=80 if puff else 46); p = p.turn(tilt, (0, -1, 0)) if tilt else p; p = p.turn(turn, (0, 0, 1)) if turn else p; return p.move(*c)
def pile(c, size, mat, piping=None, r=.05, puff=.02, **k):
    """A seat cushion; piping = material of the cord around its upper edge."""
    out = [block_(c, size, mat, r, puff, **k)]
    if piping and LEVEL[0] < 2:
        h = np.asarray(size, float) / 2; g = rounded2([(-h[0], -h[1]), (h[0], -h[1]), (h[0], h[1]), (-h[0], h[1])], r * 1.05, 4); g = dense(g, .3); q = np.c_[g, np.full(len(g), h[2] - r * .55)]; p = sweep(q, .007, piping, True, n=8); p = p.turn(k.get("tilt", 0), (0, -1, 0)).turn(k.get("turn", 0), (0, 0, 1)); out.append(p.move(*c))
    return bag(*out)
def straight(q, tol):
    """Leaves out the points of a line that lie on the way between their neighbours."""
    if tol <= 0 or len(q) < 3: return q
    d = unit(q[-1] - q[0]); e = np.linalg.norm((q - q[0]) - np.outer((q - q[0]) @ d, d), axis=1); i = int(e.argmax()); return np.array([q[0], q[-1]]) if e[i] < tol else np.vstack([straight(q[:i + 1], tol)[:-1], straight(q[i:], tol)])
def rail(path, high, mat="chrome", r=.019, wires=2, every=1.15, posts=True, top=None):
    """A rail along points (s, x, z) on the deck: posts, a round top rail, and thin bars between."""
    q = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; up = np.array((0, 0, 1.)); step = pick(.10, .22, .7, 2.); m = np.linspace(0, L[-1], max(2, int(L[-1] / step) + 1)); near = lambda t: np.stack([np.interp(t, L, q[:, i]) for i in range(3)], -1); f = straight(near(m), pick(0, .003, .015, .06)); out = [sweep(f + up * high, r * (1.25 if top else 1), top or mat, n=12)]
    if LEVEL[0] < 3: out += [sweep(f + up * high * (i + 1) / (wires + 1), r * .42, mat, n=6) for i in range(wires if LEVEL[0] < 2 else min(wires, 1))]
    if posts and LEVEL[0] < 3:
        for t in np.linspace(0, L[-1], max(2, round(L[-1] / every) + 1)):
            p = near(t); out.append(bar_(p, p + up * high, r * .85, mat, 10))
            if LEVEL[0] < 2: out.append(turned([(r * 2.1, 0), (r * 2.1, .006), (r * 1.2, .016), (r * .8, .03)], mat, 14, .001).aim(p, (0, 0, 1)))
    return bag(*out)
def stairs(s0, z0, s1, z1, x0, x1, n, led=True, closed=True):
    """n risers from (s0, z0) up to the deck at (s1, z1), between x0 and x1, with teak on the treads and a line of light under every nose."""
    rise, run = (z1 - z0) / n, (s1 - s0) / (n - 1); g = [(s0, z0)]
    for i in range(1, n): g += [(s0 + run * (i - 1), z0 + rise * i), (s0 + run * i, z0 + rise * i)]
    f = np.sign(run); g += [(s1, z1 - .02), (s1 + f * .02, z1 - .02), (s1 + f * .02, z1 - rise - .10)] + ([(s1 + f * .02, z0)] if closed else [(s0 + run * .55, z0)]); out = [plate(np.array(g), x0, x1, "paint_white", .008)]; mid, w = (x0 + x1) / 2, abs(x1 - x0)
    for i in range(1, n):
        a, b = s0 + run * (i - 1) - f * .018, s0 + run * i - f * .012; z = z0 + rise * i; out.append(teak([np.array([(a, mid - w / 2 + .03), (b, mid - w / 2 + .03), (b, mid + w / 2 - .03), (a, mid + w / 2 - .03)])], z + .016, .05, thick=.018, across=True))
        if led and LEVEL[0] < 2: out.append(block_((a + f * .010, mid, z - .006), (.012, w - .10, .008), "lamp_warm", .002))
    return bag(*out)

# ---------------------------------------------------------------- teak
PLANK, WIDE, LONG = .0555, 24 * .0555, 2.6               # one plank with its joint, and what the picture covers
def noise(h, w, a, b, seed, power=1.):
    """Smooth noise that repeats, about -1..1: it changes over `a` pixels down and `b` pixels across."""
    r = np.random.default_rng(seed); y, x = np.fft.fftfreq(h)[:, None] * a, np.fft.rfftfreq(w)[None] * b; f = np.hypot(y, x); q = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * (1 + f ** 2) ** (-power), s=(h, w)); return ((q - q.mean()) / (q.std() * 2.2)).astype(np.float32)
def teak_picture(board=False):
    """Colour, relief, and roughness of the deck: planks sawn along the grain, scrubbed a little grey, with black joints. board = the wider board along the edge. The hero version paints its own (teak in tools/hero/surfaces.py), so this one never gets larger."""
    px = 1024; h, w = px * 2 if board else px * 2, px // 4 if board else px; wide = .125 if board else WIDE; X = (np.arange(w) + .5) / w * wide; n = 1 if board else 24; pitch = wide / n; i = np.minimum((X / pitch).astype(int), n - 1); e = np.minimum(X - i * pitch, (i + 1) * pitch - X); R = np.random.default_rng(7 + board); k = w / wide; ky = h / LONG
    grain_ = noise(h, w, ky * .55, k * .0022, 1) * .6 + noise(h, w, ky * .22, k * .0008, 2) * .55; big = noise(h, w, ky * .5, k * .03, 3); fine = noise(h, w, ky * .05, k * .0005, 4)
    for j in range(n): cols = i == j; grain_[:, cols] = np.roll(grain_[:, cols], int(R.integers(h)), 0); big[:, cols] = np.roll(big[:, cols], int(R.integers(h)), 0)
    tone = R.normal(0, 1, (n, 3)); a, b, c = (np.array(hexa_(q)) for q in ("#a87a4c", "#7d5430", "#b9a185")); t = np.clip(.42 + .40 * grain_ + .12 * tone[i, 0], 0, 1)[..., None]; col = a * (1 - t) + b * t; grey = np.clip(.20 + .22 * big + .07 * tone[i, 1], 0, .6)[..., None]; col = col * (1 - grey) + c * grey; col = col * (1 + .055 * tone[i, 2] + .05 * fine + .03 * big)[..., None]
    joint = np.clip((.0026 - e) / .0009 + .5, 0, 1); joint = np.broadcast_to(joint, (h, w)).copy()
    if not board:  # the ends of the planks: one joint in every plank, never next to each other
        Y = (np.arange(h) + .5) / h * LONG
        for j in range(n): y = ((j * 7 % 24) / 24 * LONG + R.uniform(0, .06)) % LONG; d = np.abs((Y - y + LONG / 2) % LONG - LONG / 2); joint[:, i == j] = np.maximum(joint[:, i == j], np.clip((.0021 - d) / .0009 + .5, 0, 1)[:, None])
    black = np.array(hexa_("#17171a")) * (1 + .15 * fine[..., None]); col = col * (1 - joint[..., None]) + black * joint[..., None]; rough = (.62 + .06 * grain_ + .05 * big) * (1 - joint) + .72 * joint; return np.clip(col, 0, 1), -.0007 * joint - .00012 * np.clip(grain_, -1, 1) * (1 - joint), np.clip(rough, .3, .95), wide
def hexa_(c): return [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def teak_materials():
    for name, board in (("teak_deck", False), ("teak_margin", True)):
        if not bpy.data.materials.get(name): col, high, rough, wide = teak_picture(board); textiles.material_of(name, col, wide, LONG, rough, height=high)
def teak(loops, z, margin=.125, thick=0., across=False):
    """A planked deck: planks along the boat, and one board along every edge, as a shipwright lays it. across = the planks run from side to side."""
    loops = [np.asarray(g, float) for g in loops]; loops = [g if (area(g) > 0) == (i == 0) else g[::-1] for i, g in enumerate(loops)]; k = pick(.0, .0, .02, .10); loops = [simpler(g, k) if k else g for g in loops]; cut = [smaller(g, margin) if i == 0 else shrink(g, -margin) for i, g in enumerate(loops)]; out = []; uv = (lambda A: np.stack([A[:, 0] / WIDE, A[:, 1] / LONG], -1)) if across else (lambda A: np.stack([A[:, 1] / WIDE, A[:, 0] / LONG], -1))
    if LEVEL[0] == 3: out.append(level_(loops, z, "teak_deck", uv=uv))
    else:
        out.append(level_(cut, z, "teak_deck", uv=uv))
        for g, c in zip(loops, cut):
            a, b = np.vstack([g, g[:1]]), np.vstack([c, c[:1]]); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff((a + b) / 2, axis=0), axis=1))] / LONG; G = np.stack([np.c_[a, np.full(len(a), z)], np.c_[b, np.full(len(b), z)]]); W = np.stack([np.c_[np.zeros(len(at)), at], np.c_[np.ones(len(at)), at]]); P, U = quads(G, W); ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-9; P, U = P[ok], U[ok]; bad = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[bad], U[bad] = P[bad][:, ::-1], U[bad][:, ::-1]; N = np.zeros_like(P); N[..., 2] = 1; out.append(Piece(P, "teak_margin", N, U))
    if thick and LEVEL[0] < 3:
        for g in loops: a = np.vstack([g, g[:1]]); P = quads(np.stack([np.c_[a, np.full(len(a), z)], np.c_[a, np.full(len(a), z - thick)]]))[0]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P if (n * (P.mean(1) - np.r_[loops[0].mean(0), z])).sum() > 0 else P[:, ::-1]; out.append(Piece(P, "wood_varnish", smooth=30))
    return bag(*out)

# ---------------------------------------------------------------- things on deck
def cleat(o, turn=0.):
    """A mooring cleat: two feet and two horns."""
    q = [(-.17, 0, .075), (-.10, 0, .084), (0, 0, .088), (.10, 0, .084), (.17, 0, .075)]; p = [hose(q, [.008, .017, .020, .017, .008], "chrome", n=10, steps=4)] + [turned([(.034, 0), (.030, .008), (.017, .03), (.017, .075)], "chrome", 14, .002).aim((s, 0, 0), (0, 0, 1)) for s in (-.055, .055)]; return bag(*p).turn(turn, (0, 0, 1)).move(*o) if LEVEL[0] < 3 else none()
def chain(points, long=.115, wire=.0095, mat="chrome"):
    """Links along a line, every second one turned."""
    if LEVEL[0] > 1: return sweep(points, wire * 1.7, mat, n=6) if LEVEL[0] == 2 else none()
    q = np.asarray(points, float); q = curve_part(q, False, 12) if len(q) > 2 else q; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; step = long - 2.3 * wire; n = int(L[-1] / step); near = lambda t: np.stack([np.interp(t, L, q[:, i]) for i in range(3)], -1); out = []; a, b = long / 2 - long * .29, long * .29; t = np.linspace(0, np.pi, pick(10, 5)); g = np.vstack([np.c_[a + b * np.sin(t), b * np.cos(t)], np.c_[-a - b * np.sin(t), -b * np.cos(t)]]); one = sweep(np.c_[g, np.zeros(len(g))], wire, mat, True, n=9)
    for i in range(n): p, d = near((i + .5) * step), unit(near((i + .5) * step + .01) - near((i + .5) * step - .01)); w = unit(np.cross((0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0), d)); v = np.cross(d, w); w, v = (w, v) if i % 2 else (v, -w); out.append(one.to(p, d, w, v))
    return bag(*out)
def windlass(o, way=1):
    """The machine that lifts the anchor, seen on every bow: a polished foot, the wheel that grips the chain, a drum for ropes, and the brake lever."""
    foot = round_([(-.24, -.20), (.34, -.20), (.34, .20), (-.24, .20)], .16); p = [slab_(foot, 0, .035, "chrome", .012), turned([(.165, .03), (.165, .075), (.135, .095), (.135, .125), (.170, .150), (.178, .165), (.160, .178), (.10, .185), (.092, .20), (.088, .31), (.10, .335), (.165, .352), (.168, .366), (.150, .378), (.040, .388), (.034, .380), (0, .378)], "chrome", 44, .003, smooth=44).aim((0, 0, 0), (0, 0, 1)), turned([(.142, .092), (.142, .128)], "steel_dark", 30, 0).aim((0, 0, 0), (0, 0, 1))]
    if LEVEL[0] < 2: p += [block_((-.17, way * .13, .11), (.10, .09, .14), "plastic_black", .018), bar_((-.17, way * .13, .16), (-.10, way * .33, .21), .011, "chrome"), turned([(.021, 0), (.021, .09), (.012, .10)], "chrome", 16, .003).aim((-.112, way * .295, .203), (.35, way, .25))]
    return bag(*p).move(*o)
def coiled(o, r=.24, turns=4, layers=2, mat="rope_cream"):
    """A mooring line, coiled flat on the deck."""
    if LEVEL[0] > 2: return none()
    t = np.linspace(0, 2 * np.pi * turns, int(turns * pick(48, 22, 10))); out = [sweep(np.stack([o[0] + (r - .031 * t / 6.283) * np.cos(t + k), o[1] + (r - .031 * t / 6.283) * np.sin(t + k), np.full(len(t), o[2] + .015 + .028 * k)], -1), .0155, mat, n=8) for k in range(layers if LEVEL[0] < 2 else 1)]; return bag(*out)
def lounger(o, turn=0., cloth="cushion_navy"):
    """A teak sun bed with a raised back and wheels."""
    p = []
    for x in (-.33, .33): p += [block_((0, x, .27), (1.95, .035, .07), "wood_varnish", .008), *(block_((s, x, .13), (.045, .04, .26), "wood_varnish", .006) for s in (-.82, .62))]
    if LEVEL[0] < 1: p += [block_((s, 0, .285), (.055, .63, .016), "wood_varnish", .004) for s in np.arange(-.90, .30, .085)]
    if LEVEL[0] < 2: p += [turned([(.075, -.012), (.075, .012), (.02, .02)], "wood_varnish", 20, .003).move(.62, x, .075) for x in (-.37, .37)]
    p += [pile((-.32, 0, .345), (1.32, .64, .09), cloth, "cushion_cream", .035, .012), pile((.60, 0, .485), (.68, .64, .085), cloth, "cushion_cream", .035, .012, tilt=34), block_((.76, 0, .635), (.17, .44, .09), "cushion_cream", .04, .02, tilt=34)]; return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def chair(o, turn=0., cloth="cushion_cream"):
    """A deck chair: teak frame, arms, a cushion for the seat and one for the back. It looks along s."""
    p = [block_((s, x, .33 if s > 0 else .43), (.042, .036, .66 if s > 0 else .86), "wood_varnish", .008) for s in (.24, -.24) for x in (-.27, .27)] if LEVEL[0] < 3 else []
    if LEVEL[0] < 3: p += [block_((0, x, .665), (.56, .055, .026), "wood_varnish", .008) for x in (-.27, .27)] + [block_((0, 0, .40), (.52, .52, .035), "wood_varnish", .008)] + [block_((-.255, 0, z), (.022, .52, .05), "wood_varnish", .006) for z in ((.60, .72, .84) if LEVEL[0] < 2 else (.84,))]
    p += [pile((.01, 0, .455), (.50, .49, .085), cloth, "cushion_navy", .035, .014), pile((-.205, 0, .69), (.085, .47, .38), cloth, None, .035, .014, tilt=6)]; return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def table(o, L, W, h=.74, turn=0., mat="wood_varnish"):
    """A varnished top with round corners on two steel feet."""
    top = round_([(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)], min(L, W) * .30); p = [slab_(top, h - .045, h, mat, .014)] + [turned([(.23, 0), (.23, .015), (.07, .04), (.055, .08), (.055, h - .10), (.15, h - .046)], "chrome", 28, .004).aim((s, 0, 0), (0, 0, 1)) for s in ((-L * .26, L * .26) if L > 1.5 else (0,))]; return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def sofa(o, long, deep=.95, turn=0., cloth="cushion_cream", arms=(1, 1), seats=None, pillows=(), seat=.43, back=.42, base="paint_white"):
    """A built-in sofa: a white base, seat and back cushions with a dark cord, loose pillows. It looks along s and is `long` along x."""
    n = seats or max(1, round(long / .85)); w = long / n; p = [block_((0, 0, seat * .33), (deep - .06, long - .03, seat * .66), base, .02)] + [block_((-deep / 2 + .06, 0, (seat + back) * .5), (.12, long - .015, seat + back - .02), base, .03)]; h = seat * .34 + .03; b = .19; side = .16
    a0, a1 = -long / 2 + (side if arms[0] else 0), long / 2 - (side if arms[1] else 0); w = (a1 - a0) / n
    for i in range(n): x = a0 + w * (i + .5); p += [pile((.06, x, seat - h / 2 + .02), (deep - .16, w - .012, h), cloth, "cushion_navy", .045, .018), pile((-deep / 2 + .235, x, seat + back * .5 + .03), (b, w - .02, back), cloth, "cushion_navy", .06, .022, tilt=9)]
    p += [block_((0, e * (long / 2 - side / 2), seat * .5 + .10), (deep, side, seat + .20), base, .04) for e, on_ in zip((-1, 1), arms) if on_]
    if LEVEL[0] < 3: p += [block_((-deep / 2 + .42, x, seat + .21), (.13, .42, .42), c, .055, .035, tilt=20, turn=t) for x, c, t in pillows]
    return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def helm_chair(o, turn=0., cloth="leather_cognac"):
    """The seat of the skipper on its steel foot."""
    p = [turned([(.24, 0), (.24, .02), (.09, .05), (.06, .09), (.06, .44), (.12, .47)], "chrome", 26, .004).aim((0, 0, 0), (0, 0, 1)), pile((.02, 0, .55), (.54, .54, .15), cloth, "cushion_cream", .06, .02), pile((-.25, 0, .92), (.15, .52, .70), cloth, "cushion_cream", .065, .02, tilt=9), block_((-.33, 0, 1.33), (.11, .30, .18), cloth, .05, .015, tilt=9)]
    p += [block_((-.02, x, .74), (.42, .075, .06), cloth, .025) for x in (-.31, .31)] + ([sweep(np.array([(.20, -.18, .14), (.29, -.14, .15), (.31, 0, .15), (.29, .14, .15), (.20, .18, .14)]), .013, "chrome")] if LEVEL[0] < 2 else []); return bag(*p).turn(turn, (0, 0, 1)).move(*o)
def helm_wheel(r=.19):
    """A steering wheel around its own middle; its axis is s."""
    t = np.linspace(0, 2 * np.pi, seg(40, 10), endpoint=False); return bag(sweep(np.stack([0 * t, r * np.cos(t), r * np.sin(t)], -1), .014, "leather_cognac", True, up=(1, 0, 0), n=10), *(bar_((.03, 0, 0), (0, r * math.cos(a), r * math.sin(a)), .010, "chrome", 8) for a in (np.pi / 2, np.pi * 7 / 6, np.pi * 11 / 6)), turned([(.040, -.05), (.040, .01), (.020, .02)], "chrome", 20, .003).aim((.02, 0, 0), (-1, 0, 0)))
def dome(o, r, h):
    """The white cover of an antenna."""
    a = np.linspace(0, np.pi / 2, pick(16, 9, 5, 3)); return bag(turned([(r * .62, 0), (r * .66, .05), (r * .93, .10), (r, .16)] + [(r, h - r)] + [(r * math.cos(t), h - r + r * math.sin(t)) for t in a[1:-1]] + [(0, h)], "paint_white", 90, .004, smooth=50).aim(o, (0, 0, 1)))
def lamp(o, way, r=.045, mat="lamp_warm"):
    """A small round light in a ceiling or a wall."""
    return bag(turned([(r, 0), (r, .006), (r * .74, .008)], "chrome", 18, .001).aim(o, way), turned([(r * .74, .006), (0, .0065)], mat, 14, 0).aim(o, way)) if LEVEL[0] < 2 else none()
def words(text, high, mat, thick=.012, font=None, track=1.15): return letters(text, high * 1000, mat, track, .012, thick * 1000)
