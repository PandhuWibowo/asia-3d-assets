"""What people wear besides cloth: caps, sandals, shoes. Made around the head and the feet of the person who wears them.
Every maker gives a list of (name of the material, points, triangles, corners in the picture, bone of every point) in the rest pose of the body, and the pictures of its materials."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import Room, triangles, unit
from complexion import noise3, srgb
from ground import F32, SHARP, hexa, mix, ss
from solid import LEVEL
bell = lambda t: np.exp(-np.asarray(t) ** 2); lin = lambda c: np.where(hexa(c) <= .04045, hexa(c) / 12.92, ((hexa(c) + .055) / 1.055) ** 2.4).astype(F32)
def grid(rows, turns, closed=True, flip=False):
    """Triangles of a net of rows x turns points."""
    n = turns if closed else turns - 1; a = np.arange(n); b = (a + 1) % turns; T = np.concatenate([np.concatenate([np.stack([k * turns + a, k * turns + b, (k + 1) * turns + b], 1), np.stack([k * turns + a, (k + 1) * turns + b, (k + 1) * turns + a], 1)]) for k in range(rows - 1)]); return T[:, ::-1] if flip else T
def corners(rows, turns, u, v, closed=True, flip=False):
    """The place in the picture for every corner of grid(): u across (turns + 1 values if closed), v for every row."""
    n = turns if closed else turns - 1; a = np.arange(n); out = []
    for k in range(rows - 1): q = lambda r, i: np.stack([u[i], np.full(n, v[r])], 1); out += [np.stack([q(k, a), q(k, a + 1), q(k + 1, a + 1)], 1), np.stack([q(k, a), q(k + 1, a + 1), q(k + 1, a)], 1)]
    U = np.concatenate(out); return U[:, ::-1] if flip else U
def normals_from(h, step):
    """Directions from a picture of heights, step = millimetres of a pixel."""
    gx, gy = np.gradient(h, axis=1) / step, np.gradient(h, axis=0) / step; k = 1 / np.sqrt(1 + gx * gx + gy * gy); return np.dstack([-gx * k, -gy * k, k]).astype(F32)

# ---------------------------------------------------------------- caps
class Songkok:
    """The black velvet cap. It sits on the skull of the face model; places are seen from between the eyes."""
    def __init__(s, V, T, front=.047, back=.012, high=.079, colour="#121116"):
        s.colour = colour; s.front, s.back = front, back; tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); s.mid = np.array((0, .068, 0.)); n = s.n = 128 if LEVEL[0] == 0 else 80; a = np.arange(n) / n * 2 * math.pi; s.a = a; d = np.stack([np.sin(a), -np.cos(a), np.zeros(n)], 1); s.rim = lambda y: front + (back - front) * np.clip((y + .03) / .19, 0, 1); r = np.empty(n)
        for i in range(n):
            o = .16
            for _ in range(4): p = s.mid + d[i] * o; p[2] = s.rim(p[1]); hit = tree.ray_cast(Vector(s.mid + d[i] * .30 + (0, 0, p[2])), Vector(-d[i]), .30)[0]; o = float(np.linalg.norm(np.array(hit)[:2] - s.mid[:2])) if hit is not None else o
            r[i] = o
        k = np.fft.rfft(r); k[7:] = 0; r = np.fft.irfft(k, n); r = np.maximum(r, r) + .0035; s.r, s.d, s.high = r, d, high
    def under(s, P):
        """Which places lie inside the cap."""
        return P[:, 2] > s.rim(P[:, 1]) + .003
    def parts(s, origin, bone):
        n, d, r = s.n, s.d, s.r; fine = LEVEL[0] == 0; ring = lambda R, z: np.column_stack([(s.mid + d * R[:, None])[:, :2], z]); base = ring(r, np.zeros(n)); z0 = s.rim(base[:, 1]); top = z0 * .35 + s.front * .65 + s.high - .006 * np.cos(s.a) ** 2 * -1; rows, v = [], []
        for t, q in ((.0, .9965), (.004, 1.0), (.02, 1.001), (.25, 1.), (.5, .995), (.75, .985), (.94, .972), (.975, .968), (.992, .962), (1., .953)): rows.append(ring(r * q, z0 + (top - z0) * t)); v.append(.02 + .55 * t)
        V = np.concatenate(rows); u = np.r_[np.arange(n), n] / n; out = [("songkok", V, grid(len(rows), n), corners(len(rows), n, u, v), bone)]
        edge = ring(r * .953, top)[:, 1]; b, a = np.polyfit(edge, top, 1); lies = lambda q: a + b * ring(r * q, top)[:, 1] + (top - a - b * edge) * (q / .953) ** 2  # the height follows the place and not the direction, or the middle is torn
        crown = [ring(r * q, lies(q) - dz) for q, dz in ((.953, 0.), (.935, .0016), (.90, .0030), (.83, .0043), (.75, .0052), (.5, .0070), (.25, .0078), (.13, .0079), (.06, .0080), (.022, .0080))]; ridge = lambda P, w=1.: P + np.column_stack([0 * P[:, 0], 0 * P[:, 0], w * (.0042 * bell(P[:, 0] / .0045) - .0010 * bell((np.abs(P[:, 0]) - .012) / .006))]); V = np.concatenate([ridge(p, (0, .02, .14, .45, .80, 1, 1, 1, 1, 1)[k]) for k, p in enumerate(crown)] + [ridge(np.array([[*s.mid[:2], float(a + b * s.mid[1] - .0080)]]))]); T = grid(len(crown), n); m = (len(crown) - 1) * n; T = np.vstack([T, np.stack([m + np.arange(n), m + (np.arange(n) + 1) % n, np.full(n, len(V) - 1)], 1)]); U = np.column_stack([.5 + (V[:, 0] - s.mid[0]) / .24 * .40, .79 + (V[:, 1] - s.mid[1]) / .24 * .40]); out.append(("songkok", V, T, U[T], bone))
        inner = [ring(r * .9965, z0), ring(r * .985, z0 + .0006), ring(r * .978, z0 + .004), ring(r * .972, z0 + .035)]; V = np.concatenate(inner); out.append(("songkok", V, grid(len(inner), n, flip=True), corners(len(inner), n, u, (.575, .58, .583, .586), flip=True), bone)); return [(a, V + origin, T, U, b) for a, V, T, U, b in out]
    def picture(s, size):
        """Velvet: short threads that lie a little to and fro, seams along the upper edge and the middle of the crown."""
        y, x = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size, indexing="ij"); x, y = x.astype(F32), y.astype(F32); mm = 600 / size; wall = y < .573; X = (np.where(wall, x * 600, x * 600), np.where(wall, y * 150, y * 600), np.where(wall, F32(0), F32(50))); lay = noise3(X, 26., 3, 3); hair = (X[0] * F32(2.6), X[1] * F32(.9) + F32(.5) * lay, X[2]); pile = noise3(hair, .75, 5, 2); fine = noise3(hair, .34, 6, 1); c = lin(s.colour) * (1 + .20 * lay + .22 * pile + .2 * fine)[..., None]; dust = ss(noise3(X, 5., 9, 3), .28, .6) * .003; c = c + F32(1) * dust[..., None]; stitch = bell((y - .555) / .0016) * wall; top = bell((x - .5) / .0014) * ~wall; c = c * (1 - .5 * stitch - .5 * top)[..., None]; h = .013 * pile + .008 * fine + .10 * lay - .30 * stitch - .22 * top; return srgb(np.clip(c, 0, 1)).astype(F32), normals_from(h, mm * .6), np.dstack([np.where(y > .574, np.where(y < .59, .35, 1.), 1.), np.clip(.92 + .05 * pile, 0, 1), np.zeros_like(x)]).astype(F32), {"Sheen Weight": .13, "Sheen Roughness": .35, "Sheen Tint": (.62, .62, .70, 1)}  # the light on the tips of the threads

# ---------------------------------------------------------------- sandals
def rope(R, A, B, gap, n=33, rounds=900, out=None):
    """The shortest way from A to B over a solid (a Room)."""
    t = np.linspace(0, 1, n)[:, None]; P = A + (B - A) * t; P += (np.zeros(3) if out is None else np.asarray(out)) * (4 * t * (1 - t))
    for _ in range(rounds):
        P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:]); d, m = R(P); P[1:-1] += (m * np.maximum(gap - d, 0)[:, None])[1:-1]
    return P, R(P)[1]
def flowing(P, rounds, n):
    """The same way without its small corners, in n steps. Both ends stay."""
    P = P.copy()
    for _ in range(rounds): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
    K = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; g = 1 - f
    return (g ** 3 * K[i] + (3 * f ** 3 - 6 * f * f + 4) * K[i + 1] + (3 * g ** 3 - 6 * g * g + 4) * K[i + 2] + f ** 3 * K[i + 3]) / 6
class Sandals:
    """Rubber sandals with a strap between the toes, cut around the feet of this body."""
    def __init__(s, body, limbs_map, thick=.014, sole="#e8e6dd", under="#2f6fa8", strap="#2f6fa8"):
        s.b, s.m, s.thick, s.colours = body, limbs_map, thick, (sole, under, strap)
    def parts(s):
        from wardrobe import hull
        b, m = s.b, s.m; at = b.rig.at; out = []; own = np.zeros(len(b.V)); [np.add.at(own, np.arange(len(b.V)), b.share[:, k] * np.isin(b.bone[:, k], [at["foot_l"], at["ball_l"]])) for k in range(4)]; V = b.V; F_, fx, fy = m.F / 1000, m.fx, m.fy; k = (own > .5) & (V[:, 2] < s.thick + .022); P = V[k]; q = np.stack([(P - F_) @ fx, (P - F_) @ fy], 1); H = hull(q); mid = H.mean(0); n = 144 if LEVEL[0] == 0 else 40; a = np.arange(n) / n * 2 * math.pi; far = lambda c, sn: max((H - mid) @ np.array((c, sn))); D = np.stack([np.cos(a), np.sin(a)], 1); sup = np.array([far(*d) for d in D]) + .0055; y_ = q[:, 1]; low, high = y_.min(), y_.max(); heel, toe = (q[np.abs(y_ - low - .035) < .012, 0], q[np.abs(y_ - high + .040) < .012, 0]); sup = np.maximum(sup, np.maximum(D @ (np.array(((heel.min() + heel.max()) / 2, low + .0290)) - mid) + .0355, D @ (np.array(((toe.min() + toe.max()) / 2, high - .0360)) - mid) + .0430)); F = np.fft.rfft(sup); F *= np.exp(-(np.arange(len(F)) / 9.) ** 2); sup = np.maximum(np.fft.irfft(F, n), 0) + .0010; ds = (np.roll(sup, -1) - np.roll(sup, 1)) / (2 * 2 * math.pi / n); O = mid + D * sup[:, None] + np.stack([-D[:, 1], D[:, 0]], 1) * ds[:, None]; y = (O[:, 1] - O[:, 1].min()) / np.ptp(O[:, 1]); waist = bell((y - .40) / .17) * (O[:, 0] > mid[0]); O[:, 0] -= .010 * waist; O[:, 0] += .004 * bell((y - .42) / .16) * (O[:, 0] < mid[0])
        for _ in range(3): O = .5 * O + .25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
        tangent = np.roll(O, -1, 0) - np.roll(O, 1, 0); nn = np.stack([tangent[:, 1], -tangent[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); y0, L = O[:, 1].min(), np.ptp(O[:, 1]); spring = lambda y_: .006 * np.clip((y_ - y0) / L - .78, 0, 1) ** 2 / .22 ** 2 + .0015 * np.clip(.12 - (y_ - y0) / L, 0, 1) / .12; h = s.thick; put = lambda Q, z: F_ + Q[:, :1] * fx + Q[:, 1:2] * fy + np.column_stack([np.zeros((len(Q), 2)), z + spring(Q[:, 1])]); prof = [(-.0030, 0.), (-.0008, .0006), (0., .0022), (.0002, .0040), (.0002, h * .55), (0, h - .0022), (-.0010, h - .0006), (-.0032, h)]; rows = [put(O + nn * d, np.full(n, z)) for d, z in prof]; V_ = np.concatenate(rows); T = grid(len(rows), n); ln = np.r_[0, np.cumsum(np.linalg.norm(np.roll(O, -1, 0) - O, axis=1))]; U = corners(len(rows), n, ln / ln[-1], [.02 + .10 * z / h for _, z in prof]); way = np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]]).mean(0); c = V_.mean(0); face = (np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]]) * (V_[T].mean(1) - c)).sum(); flip = face < 0; mesh_ = [(V_, T[:, ::-1] if flip else T, U[:, ::-1] if flip else U)]
        for z, d, up in ((h, -.0032, True), (0., -.0030, False)):  # the sole for the foot, and the tread
            R_ = [O + nn * d]; inner = (O + nn * d - mid); R_ += [mid + inner * q for q in (.93, .84, .70, .52, .30)]; Q = np.concatenate(R_ + [mid[None]]); zz = np.full(len(Q), z); V2 = put(Q, zz); T2 = grid(len(R_), n); e = (len(R_) - 1) * n; T2 = np.vstack([T2, np.stack([e + np.arange(n), e + (np.arange(n) + 1) % n, np.full(n, len(Q) - 1)], 1)]); g = np.cross(V2[T2[:, 1]] - V2[T2[:, 0]], V2[T2[:, 2]] - V2[T2[:, 0]])[:, 2].sum(); T2 = T2 if (g > 0) == up else T2[:, ::-1]; U2 = np.column_stack([(.25 if up else .75) + Q[:, 0] / .30, .16 + (Q[:, 1] - y0) / .30 * .82]); mesh_.append((V2, T2, U2[T2]))
        s.y0, s.L = y0, L; foot = own > .3; Q_ = b.Q[foot[b.Q].all(1)]; box = (V[foot].min(0) - .03, V[foot].max(0) + .03); R = Room(V, Q_, .0035, .02, box=box); N = m.nails; tip = lambda k: (N[k][0] - F_) @ fx; x0 = (tip(5) - .5 * N[5][4] + tip(6) + .5 * N[6][4]) / 2; big = (N[5][0] - F_) @ fy; post = np.array((x0, big - .036)); base = F_ + fx * post[0] + fy * post[1]; z = h + .030
        while z > h + .008 and R((base + (0, 0, z))[None])[0][0] > .0045: z -= .001
        A = base + np.array((0, 0, z + .001)); strap = []
        for side in (1, -1): yb = y0 + L * .47; i = np.argmin(np.abs(O[:, 1] - yb) + 9 * ((O[:, 0] - mid[0]) * side < 0)); B = put(O[i:i + 1] - np.array(((side * .0085, 0),)), np.array([h - .006]))[0]; P, M = rope(R, A, B, .0026, out=(0, 0, .035)); strap.append((P, M))
        for P, M in strap:
            n_ = 97 if LEVEL[0] == 0 else len(P); P, M = flowing(P, 14, n_), unit(flowing(M, 14, n_)); P += unit(M) * (max(0., float((.0024 - R(P)[0][n_ // 8:-n_ // 8]).max())) * np.sin(np.linspace(0, math.pi, n_)) ** .7)[:, None]; t = np.gradient(P, axis=0); t = unit(t); M = unit(M - t * (M * t).sum(1, keepdims=True)); 
            for _ in range(4): M[1:-1] = .5 * M[1:-1] + .25 * (M[:-2] + M[2:]); M = unit(M - t * (M * t).sum(1, keepdims=True))
            w = np.cross(t, M); k = np.linspace(0, 1, len(P)); wide = .0036 + .0034 * ss(k, 0, .35); high = .0026 - .0004 * ss(k, 0, .4); m_ = 14 if LEVEL[0] == 0 else 8; c = np.arange(m_) / m_ * 2 * math.pi; sq = lambda v: np.sign(v) * np.abs(v) ** .75; ring = P[:, None] + w[:, None] * (sq(np.cos(c))[None, :, None] * wide[:, None, None]) + M[:, None] * (sq(np.sin(c))[None, :, None] * high[:, None, None]); V3 = ring.reshape(-1, 3); T3 = grid(len(P), m_); g = (np.cross(V3[T3[:, 1]] - V3[T3[:, 0]], V3[T3[:, 2]] - V3[T3[:, 0]]) * (V3[T3].mean(1) - np.repeat(P, m_, 0)[T3[:, 0]])).sum(); U3 = corners(len(P), m_, np.r_[c, 2 * math.pi] / 2 / math.pi, k); mesh_.append((V3, T3 if g > 0 else T3[:, ::-1], U3 if g > 0 else U3[:, ::-1]))
        # The knob on the post holds the ends of both straps.
        m_ = 24 if LEVEL[0] == 0 else 12; c = np.arange(m_) / m_ * 2 * math.pi; knob = ((.0030, h - .001), (.0028, h + .004), (.0028, z - .003), (.0035, z - .0012), (.0042, z + .0010), (.0041, z + .0030), (.0032, z + .0044), (.0016, z + .0052), (.0001, z + .0054)); ring = np.concatenate([np.column_stack([base[0] + r_ * np.cos(c), base[1] + r_ * np.sin(c), np.full(m_, zz)]) for r_, zz in knob]); mesh_.append((ring, grid(len(knob), m_), None)); names = ["sandal", "sandal", "sandal", "sandal_strap", "sandal_strap", "sandal_strap"]; ball = float((b.J[at["ball_l"]] - F_) @ fy)
        for s_ in (1, -1):
            for name, (V4, T4, U4) in zip(names, mesh_):
                k = ss((V4 - F_) @ fy, ball - .012, ball + .012); X = V4 * (s_, 1, 1) if s_ < 0 else V4; q = "l" if s_ > 0 else "r"
                if s_ < 0: X = X + (b.J[at["foot_r"]] * (1, 1, 0) - b.J[at["foot_l"]] * (-1, 1, 0))
                U4 = np.stack([np.stack([V4[T4[:, i], 0] * 0 + .5, V4[T4[:, i], 1] * 0 + .5], 1) for i in range(3)], 1) if U4 is None else U4; out.append((name, X, T4 if s_ > 0 else T4[:, ::-1], U4 if s_ > 0 else U4[:, ::-1], (at[f"foot_{q}"], at[f"ball_{q}"], k)))
        return out
    def strap_picture(s, size):
        """Moulded rubber: a groove along either edge of the strap, fine pores, and the dust of the road. Around the strap and along it."""
        h_, w_ = size, max(64, size // 4); y, x = np.meshgrid((np.arange(h_, dtype=F32) + F32(.5)) / h_, (np.arange(w_, dtype=F32) + F32(.5)) / w_, indexing="ij"); mm = 34. / w_; X = (np.cos(x * F32(2 * math.pi)) * F32(5.4), np.sin(x * F32(2 * math.pi)) * F32(5.4), y * 140); mid, small = noise3(X, 9., 3, 3), noise3(X, .7, 4, 2); up = np.abs((x - F32(.25) + F32(.5)) % 1 - F32(.5)); groove = bell((up - F32(.135)) / F32(.014)); dust = np.clip(.22 + .5 * mid + .5 * groove, 0, 1); C = mix(lin(s.colours[2]) * (1 + .05 * small)[..., None], lin("#7a6a55"), (.24 * dust).astype(F32)); return srgb(np.clip(C, 0, 1)).astype(F32), normals_from((-.22 * groove + .010 * small + .02 * mid).astype(F32), mm), np.dstack([np.ones_like(x), np.clip(.44 + .16 * dust, .2, 1), np.zeros_like(x)]).astype(F32)
    def picture(s, size):
        """The sole: pale foam on a coloured layer, with small bumps where the foot stands, worn and dusty."""
        y, x = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size, indexing="ij"); x, y = x.astype(F32), y.astype(F32); mm = 300 / size; edge = y < .14; top = ~edge & (x < .5); a, b = lin(s.colours[0]), lin(s.colours[1]); X = (x * 300, y * 300, x * 0); big, mid, small = noise3(X, 34., 1, 3), noise3(X, 8., 2, 2), noise3(X, 1.6, 3, 2); layer = ss(y, .058, .062); C = np.where(edge[..., None], mix(b, a, layer), np.where(top[..., None], a, b)); px, py = x * 300 / 5., y * 300 / 5.; row = np.floor(py); q = np.hypot((px + .5 * (row % 2)) % 1 - .5, py % 1 - .5); bump = ss(q, .36, .20) * top; diamond = np.maximum(np.abs(((x + y) * 300 / 9.) % 1 - .5), np.abs(((x - y) * 300 / 9.) % 1 - .5)); tread = ss(diamond, .46, .38) * (~edge & (x >= .5)); wear = np.where(top, bell((x - .25) / .11) * (bell((y - .30) / .10) + bell((y - .72) / .12)), 0); dirt = np.clip(.30 + .5 * big + .35 * mid + .45 * wear, 0, 1); C = mix(C, lin("#6b5a46"), (.42 * dirt * (1 - .5 * bump)).astype(F32)) * (1 + .06 * small)[..., None]; h = .55 * bump * (1 - .7 * wear) + 1.1 * tread + .05 * small + .030 * edge * noise3((x * F32(650), (y - F32(.02)) * F32(140), X[2]), .7, 4, 3) - .35 * bell((y - .060) / .0022) * edge; return srgb(np.clip(C, 0, 1)).astype(F32), normals_from(h, mm), np.dstack([np.ones_like(x), np.clip(.80 - .12 * wear + .08 * mid, .3, 1), np.zeros_like(x)]).astype(F32)
