"""The skin of the angkot as smooth surfaces, and the outlines of everything that is cut into it. The skin is the one of bus.py with the measures of tools/vehicles/angkot.py, so every spare part fits the whole vehicle.
A place on the skin is (u, z): u = metres along the outline of the van, 0 in the middle of the front, growing over the left side to the rear; z = height. Coordinates as in solid.py: s = forward, x = left, z = up, in metres."""
from panels import *
from panels import lay as laid
from underbone.plan import MATERIALS, bolt, finish, hexnut
MATERIALS.update(van_green=finish("#1f7f63", 0, .26, coat=1), van_yellow=finish("#f2c230", 0, .26, coat=1), van_cream=finish("#f3ead2", 0, .28, coat=1), van_ink=finish("#1b2a26", 0, .36), van_black=finish("#101214", 0, .34), van_rubber=finish("#161617", 0, .78), van_glass=finish("#aebbb8", 0, .03, alpha=.20), van_lining=finish("#b9b6ac", 0, .62), van_mat=finish("#232426", 0, .84), van_vinyl=finish("#3a2f2b", 0, .46), van_piping=finish("#1d1816", 0, .44), van_under=finish("#1a1a1b", 0, .74), van_alloy=finish("#b4b8bb", 1, .34), van_steel=finish("#8d9094", 1, .40), van_plastic=finish("#1b1c1e", 0, .58))
SILL, BELT, TOP, FLOOR, R, AXLES, HIGH = .204, .972, 1.572, .372, .282, (1.23, -1.17), 1.86
def measures(unit_=.6, length=3.15, width=1.25, height=3.1, corner=.34, belt=1.62, lean=.95, straight=(1.60, -1.70)):
    """Which body the functions of this file describe: half the length, half the width, height, and radius of the corners in units of `unit_` metres, as bus.py counts them. Without anything it is the angkot; busshape.py asks for the buses."""
    global K, L_, W_, H_, C_, BELT_, LEAN_, STRAIGHT, Q1, Q2, Q3, Q4, HALF
    K, L_, W_, H_, C_, BELT_, LEAN_, STRAIGHT = unit_, length, width, height, corner, belt, lean, straight
    Q1, Q2 = W_ - C_, W_ - C_ + math.pi / 2 * C_; Q3 = Q2 + 2 * (L_ - C_); Q4 = Q3 + math.pi / 2 * C_; HALF = (Q4 + Q1) * K  # where the straight front, the front corner, the side, and the rear corner end; half the way around the body
measures()
def U(s): """Where on the left side a place s metres in front of the middle lies."""; return (Q2 + L_ - C_) * K - s
def place(u, z):
    """The point on the skin."""
    u, z = np.broadcast_arrays(np.asarray(u, float) / K, np.asarray(z, float) / K); S = 2 * HALF / K; v = (u + S / 2) % S - S / 2; k = np.where(v < 0, -1., 1.); v = np.abs(v); a = np.clip((v - Q1) / C_, 0, math.pi / 2); b = np.clip((v - Q3) / C_, 0, math.pi / 2)
    x = np.where(v < Q1, v, np.where(v < Q3, Q1 + C_ * np.sin(a), np.where(v < Q4, Q1 + C_ * np.cos(b), Q1 - (v - Q4)))); y = np.where(v < Q2, C_ - L_ - C_ * np.cos(a), np.where(v < Q3, C_ - L_ + v - Q2, L_ - C_ + C_ * np.sin(b)))
    q = np.clip((z - (H_ - .30)) / .30, 0, 1); inset = .55 * (1 - np.sqrt(np.maximum(1 - q * q, 0))) + .035 * np.clip((z - BELT_) / 1.5, 0, 1) + .03 * np.clip((.75 - z) / .4, 0, 1) ** 2; x = x * (1 - inset / W_); y = y * (1 - inset / L_); w = np.clip((1.3 - L_ - y) / 1.3, 0, 1); bow = .16 * (1 - np.clip(x / W_, 0, 1) ** 2) * w; t = np.clip((z - 1) / (H_ - 1), 0, 1); y = y - bow + LEAN_ * t ** 1.5 * w; r = np.clip(y - L_ + 1, 0, 1); y = y + .05 * (1 - (x / W_) ** 2) * r - .10 * t * t * r
    return np.stack([-y, x * k, z], -1) * K
def leaning(u, z, e=6e-4):
    """The direction in which the skin looks there."""
    return unit(np.cross(place(np.asarray(u) + e, z) - place(np.asarray(u) - e, z), place(u, np.asarray(z) + e) - place(u, np.asarray(z) - e)))
class Skin(Patch):
    """A piece of the skin from u0 to u1 and from z0 to z1. deep = how far below the outside it lies; relief(u, z) = how far it stands out there; rows = heights at which a line of triangles has to begin, for painted bands."""
    near, painted = 3, 4
    def __init__(p, u0, u1, z0, z1, deep=0., relief=None, out=1, rows=()): t = np.array([0., *(z - z0 for z in sorted(rows) if z0 + .004 < z < z1 - .004), z1 - z0]); p.o, p.tu, p.tv, p.su, p.sv, p.flip = np.array((u0, z0)), np.array((0., u1 - u0)), t, (), tuple(range(1, len(t) - 1)), out; p.more = relief; p.around = u1 - u0 > HALF * 1.99; p.relief = (lambda P: 0) if deep or relief else None; p.deep = deep; p.last = None
    def plain(p, uv): u, z = (np.asarray(uv, float) + p.o).T; e = 5e-4; a, b = (place(u + e, z) - place(u - e, z)) / (2 * e), (place(u, z + e) - place(u, z - e)) / (2 * e); return place(u, z), unit(np.cross(a, b)) * p.flip, a, b
    def raw(p, uv):
        P, N, *_ = p.plain(uv); u, z = (np.asarray(uv, float) + p.o).T; p.last = ((u + HALF) % (2 * HALF) - HALF if p.tu[-1] > HALF * 1.99 else u), z; h = -p.deep * np.ones(len(u)) + (p.more(u, z) if p.more else 0); return P + N * p.flip * h[:, None] if p.relief else P
    def inside(p, *flats):
        """These outlines, given as (u, z), as functions for keep, holes, and marks."""
        def one(f):
            g = lambda P: f(*p.last)
            if hasattr(f, "fine"): g.fine = f.fine
            return g
        return [one(f) for f in flats]
def both(f): return Flat(lambda u, z: f(np.abs(u), z), (-f.hi[0], f.lo[1]), f.hi)
def rear(f): return Flat(lambda u, z: f((np.asarray(u) + 2 * HALF) % (2 * HALF) - HALF, z), f.lo, f.hi)  # f counts from the middle of the rear
def on_side(f, k=0):
    """An outline given as (s, z) on the sides; k = 1 only left, -1 only right."""
    return Flat(lambda u, z: np.where((np.asarray(u) * k < 0) if k else False, .5, np.maximum(f(U(np.abs(u)), z), np.maximum(U(STRAIGHT[0]) - np.abs(u), np.abs(u) - U(STRAIGHT[1])))), (-9, f.lo[1]), (9, f.hi[1]))
def box(a, b, c, d): return [(a, c), (b, c), (b, d), (a, d)]
# --- outlines ---
SCREEN = box(-.790, .790, .905, 1.590); DOOR = [(.922, 1.598), (U(.590), 1.598), (U(.590), .240), (U(.874), .240), *[(U(1.23) + .352 * math.cos(t), R + .352 * math.sin(t)) for t in np.radians(np.linspace(6, 114, 25))], (.922, .668)]; DOOR_GLASS = [(.964, 1.556), (U(.628), 1.556), (U(.628), .990), (.964, .990)]
SLIDE = box(U(.375), U(-.435), .236, 1.590); SLIDE_GLASS = box(U(.325), U(-.385), .990, 1.556); QUARTER = box(U(.550), U(.425), .996, 1.556); HATCH = box(-.560, .560, .345, 1.562); HATCH_GLASS = box(-.490, .490, .985, 1.500)
WIDE, LOW, UP = .530, .985, 1.560; SMALL = (-.750, -1.353); LONG = (.060, .970)  # the windows of the sides: height and width, and where their middles are
LAMP = box(.440, .848, .386, .524); GRILLE = box(-.330, .330, .345, .470); TAIL = box(.592, .752, .872, 1.345)
def window(c, wide=WIDE): return box(c - wide / 2, c + wide / 2, LOW, UP)
def arch(s, r=.333): return round_((s, R), r)
def cuts():
    """Everything that is cut out of the outer skin."""
    W = lambda *a: poly(window(*a), .045); return [poly(SCREEN, .070), both(poly(DOOR, .022)), on_side(poly([(U(a), z) for a, z in SLIDE], .030), 1), on_side(poly([(U(a), z) for a, z in QUARTER], .028), 1), on_side(W(SMALL[0])), on_side(W(SMALL[1])), on_side(W(*LONG), -1), rear(poly(HATCH, .050)), on_side(arch(AXLES[0])), on_side(arch(AXLES[1])), both(poly(LAMP, .020)), poly(GRILLE, .018)]
# --- along the outlines ---
def line_of(points, r, step=.012, n=16):
    """The outline with round corners as evenly spaced places (u, z), and the direction out of it at each of them."""
    q = rounded2(points, r, n); q = q if area(q) > 0 else q[::-1]; Q = np.vstack([q, q[:1]]); d = np.linalg.norm(np.diff(Q, axis=0), axis=1); at = np.r_[0, np.cumsum(d)]; w = step * pick(1, 2.2, 4, 7); t = np.unique(np.round(np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b - a) / w))), endpoint=False) for a, b in zip(at, at[1:]) if b - a > 1e-6]), 7)); f = lambda v: np.stack([np.interp(v % at[-1], at, Q[:, i]) for i in (0, 1)], 1); g = unit(f(t + .003) - f(t - .003)); return f(t), np.stack([g[:, 1], -g[:, 0]], 1)
def under(c, deep=0.): """Places on the skin or below it, for a list of (u, z)."""; c = np.asarray(c, float); return place(*c.T) - leaning(*c.T) * np.broadcast_to(deep, (len(c),))[:, None]
def edging(points, r, steps, mat, step=.012, smooth=34):
    """Sheet folded along an outline: steps = (outside the outline, below the skin), one after the other, beginning at the edge of the opening."""
    c, n = line_of(points, r, step); G = np.stack([under(c + n * o, d) for o, d in steps]); G = np.concatenate([G, G[:, :1]], 1); P = quads(G)[0]; m = len(c); f = np.cross(P[:m, 1] - P[:m, 0], P[:m, 2] - P[:m, 0]); a, b = G[0, :-1], under(c + n * (steps[0][0] + .01), steps[0][1]); return Piece(P[:, ::-1] if dot(f, _along(P[:m], a, b)).sum() > 0 else P, mat, smooth=smooth)  # the first strip looks into the opening
def _along(P, a, b): """For every triangle the direction out of the outline at the nearest of its places."""; c = P.mean(1); i = np.concatenate([((q[:, None] - a[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(c, len(c) // 800 + 1)]); return unit(b - a)[i]
def rubber(points, r, out, deep, thick, mat="van_rubber", section=None, n=12):
    """A cord along an outline."""
    c, d = line_of(points, r); Q = under(c + d * out, deep); m = leaning(*(c + d * out).T); T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)); A = unit(np.cross(T, m)); t = np.linspace(0, 2 * np.pi, seg(n, 6), endpoint=False); S = np.c_[np.cos(t), np.sin(t)] * thick if section is None else np.asarray(section, float); S = np.vstack([S, S[:1]]); g = Q[None] + S[:, None, :1] * A[None] + S[:, None, 1:] * m[None]; g = np.concatenate([g, g[:, :1]], 1); g[-1] = g[0]; P = quads(g)[0]; c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[:, ::-1] if dot(c, P.mean(1) - Q[np.arange(len(P)) % len(Q)]).sum() < 0 else P; return Piece(P, mat, smooth=50)
def mirror_points(points): return [(-u, z) for u, z in points][::-1]
def behind(points): """An outline of the rear, counted from its middle, as places (u, z)."""; return [(HALF - a, z) for a, z in points]
