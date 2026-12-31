"""Doors of the electric SUV as spare parts: outer panel, inner shell with its stepped edge, window frame, glass, seals, hinges, lock, trim, handle, and mirror.
The outside follows suvshape.py, so a door fits the opening of the car. The left side is built: s = forward, x = left (outside), z = up, in metres, where the car has them."""
from panels import *
from panels import lay as laid
from underbone.plan import MATERIALS, bolt, finish
from suvshape import DOORS, GLASS, body
MATERIALS.update(door_paint=finish("#e9e9e6", 0, .22, coat=1), frame_black=finish("#101113", 0, .17), door_glass=finish("#dfe7e8", 0, .03, alpha=.14), door_glass_dark=finish("#0c0e10", 0, .04, alpha=.70), seal_rubber=finish("#141415", 0, .78), trim_dark=finish("#232528", 0, .66), trim_soft=finish("#2b2d31", 0, .74), trim_leather=finish("#1d1e21", 0, .50),
    trim_silver=finish("#b9bdc1", .9, .28), trim_line=finish("#3a8dff", 0, .4, glow=1.2), grille_black=finish("#17181a", .3, .5), hinge_steel=finish("#8b8e91", 1, .40), latch_dark=finish("#1a1b1d", .2, .5), switch_black=finish("#0f1012", 0, .34), switch_mark=finish("#dfe3e6", 0, .5), reflector_red=finish("#a80f12", 0, .14))
BELT = 1.043  # up to here the door is painted, above it the window frame begins
def smooth(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def side(s, z):
    """How far to the left the car reaches there."""
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); lo, hi = np.full(s.shape, .36), np.full(s.shape, 1.02)
    for _ in range(36): m = (lo + hi) / 2; inn = body(s, m, z) < 0; lo, hi = np.where(inn, m, lo), np.where(inn, hi, m)
    return lo
class Skin:
    """The side of the car as a table with smooth values in between: how far to the left it reaches, and how much it leans there. room = the side as the trim sees it, which does not follow the shoulder below the window."""
    S0, Z0, DS, DZ = -1.24, .280, .0100, .0040
    def __init__(k, room=False):
        s, z = k.S0 + np.arange(224) * k.DS, k.Z0 + np.arange(335) * k.DZ; k.X = side(s[:, None], np.minimum(z, .940 + .020 * np.tanh(np.maximum(z - .940, 0) / .020))[None] if room else z[None]); a, b = np.gradient(k.X, k.DS, k.DZ); k.C = 1 / np.maximum(1 / np.sqrt(1 + a * a + b * b), .62)
    @staticmethod
    def near(v, n): i = np.clip(np.floor(v).astype(int), 1, n - 3); t = np.clip(v - i, 0, 1); return i, ((-t + 2 * t * t - t ** 3) / 2, (2 - 5 * t * t + 3 * t ** 3) / 2, (t + 4 * t * t - 3 * t ** 3) / 2, (t ** 3 - t * t) / 2)
    def __call__(k, s, z, deep=0.):
        i, p = k.near((np.asarray(s, float) - k.S0) / k.DS, 224); j, q = k.near((np.asarray(z, float) - k.Z0) / k.DZ, 335); x = sum(p[a] * sum(q[b] * k.X[i + a - 1, j + b - 1] for b in range(4)) for a in range(4)); return x - deep * sum(p[a] * sum(q[b] * k.C[i + a - 1, j + b - 1] for b in range(4)) for a in range(4)) if deep else x
OUTSIDE, ROOM = Skin(), Skin(True)
def below(z): return Flat(lambda s, y: y - z, (-9, -9), (9, z))
def above(z): return Flat(lambda s, y: z - y, (-9, z), (9, 9))
def sheet(flat, a, b, r=.002, out=OUTSIDE, room=OUTSIDE):
    """A layer of the door: everything inside this outline that lies between a metres below the side `out` and b metres below the side `room`."""
    return Field(lambda s, x, z: rim(flat(s, z), np.maximum(x - out(s, z, a), room(s, z, b) - x) * .92, r), (max(flat.lo[0], -1.2), .50, max(flat.lo[1], .3)), (min(flat.hi[0], .9), .94 - a * .8, min(flat.hi[1], 1.6)))
def padded(flat, a, b, r=.002):
    """The same for the trim."""
    return sheet(flat, a, b, r, ROOM, ROOM)
def surface(line, z0, z1, deep=0., out=1, skin=side):
    """The skin of the car as a patch between two heights; the shoulder below the window bends tightly and gets more rows, and so does the post beside the windscreen, which runs across them at a slant."""
    high = z0 > 1.; s = np.arange(min(p[0] for p in line) - .02, max(p[0] for p in line) + .045, .010 if high else .03); z = np.unique(np.round(np.concatenate([np.arange(z0, .94, .03), np.arange(.94, 1.10, .008), np.arange(1.10, 1.49, .010 if high else .03), np.arange(1.49, 1.572, .008)]), 4)); z = z[(z >= z0 - 1e-9) & (z <= z1 + 1e-9)]; z[0], z[-1] = z0, z1
    S, Z = np.meshgrid(s, z, indexing="ij"); return Patch(np.stack([S, skin(S, Z, deep) if deep else skin(S, Z), Z], -1), (0, out, 0))
def pressed(line, flat, z0, z1, deep, mat, turn, holes=(), room=False, h=.0200, out=-1, thick=.0012):
    """A pressed sheet `deep` metres below the side of the car whose rim is folded back; out = -1: it looks into the cabin."""
    g = lambda P: flat(P[:, 0], P[:, 2]); return panel(surface(line, z0, z1, deep, out, ROOM if room else OUTSIDE), mat, g, [lambda P, q=q: q(P[:, 0], P[:, 2]) for q in holes], thick=thick, turn=turn, h=np.array(h) * pick(1, 1.0, .8, .7), fine=pick(.0060, .0140, .0140, .0140), back=False)
def tucked(p, gap=.0035):
    """The same piece, but nothing of it comes nearer to the outside of the car than this: at the shoulder below the window the folded rims would stick out through the paint."""
    p = p.move(0, 0, 0); q = p.P.reshape(-1, 3).copy(); q[:, 1] = np.minimum(q[:, 1], OUTSIDE(q[:, 0], q[:, 2], gap)); p.P = q.reshape(p.P.shape); return p
def softened(line, r=.45):
    """The outline with its shallow corners drawn as one bend; the sharp ones stay where they are."""
    G = np.array(line, float); a, b = unit(G - np.roll(G, 1, 0)), unit(np.roll(G, -1, 0) - G); turn = np.degrees(np.arccos(np.clip(dot(a, b), -1, 1))); return rounded2(G, np.where(turn < 42, r, 0.), 8)
class Door:
    """w = front or rear. a, e = where the trim begins in front and ends behind; grip = where the handle sits; lock = near which place of the rim the lock is."""
    def __init__(d, w):
        d.w, (line, (hs, hx)) = w, DOORS[w]; d.line = softened(line); d.hinge = np.array((hs, hx, .70)); d.glass_line = softened(GLASS[w]); d.front = w == "front"; d.a, d.e = (.70, -.135) if d.front else (-.30, -.985); d.grip = -.07 if d.front else -.90; d.lock = (-.196, .80) if d.front else (-.925, .755); d.D = poly(d.line, .010); d.G = poly(d.glass_line, .013); d.nose = max(p[0] for p in d.line)
    def round_the_rim(d, inset, deep, high=None, r=.030):
        """A path along the rim of the door, this far inside its outline and below the skin; high = how far below it around the window."""
        q = rounded2(shrink(np.array(d.line, float), inset), r, 8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; t = np.linspace(0, L[-1], pick(420, 170, 80, 44)); Q = np.vstack([q, q[:1]]); s, z = np.interp(t, L, Q[:, 0]), np.interp(t, L, Q[:, 1]); k = smooth(z, .990, 1.046) if high else 0.; low = ROOM(s, z, deep) if high else OUTSIDE(s, z, deep); return np.c_[s, low * (1 - k) + OUTSIDE(s, z, high or deep) * k, z]
    def rim_at(d, near, inset=.005, deep=.030):
        """The place on the rim next to a point, and the direction in which the rim looks there."""
        q = shrink(np.array(d.line, float), inset); A, B = q, np.roll(q, -1, 0); t = np.clip(((np.asarray(near) - A) * (B - A)).sum(1) / ((B - A) ** 2).sum(1), 0, 1); P = A + (B - A) * t[:, None]; i = int(np.linalg.norm(P - near, axis=1).argmin()); g = unit(B[i] - A[i]); n = np.array((g[1], -g[0])); n = n if d.D(*(P[i] + n * .02)) > 0 else -n; return np.array((P[i][0], float(OUTSIDE(P[i][0], P[i][1], deep)), P[i][1])), np.array((n[0], 0, n[1])), np.array((-n[1], 0, n[0]))
    # --- steel ---
    def skin(d):
        """The painted sheet with the hollow behind the handle. Its rim is folded back."""
        c = np.array((d.grip, .905)); q = lambda P: np.hypot((P[:, 0] - c[0]) / .086, (P[:, 2] - c[1]) / .044); p = surface(d.line, .325, 1.052); p.relief = lambda P: -.0155 * (1 - smooth(q(P), .52, 1.)); keep = d.D.grow(-.0016) & below(BELT); return panel(p, "door_paint", lambda P: keep(P[:, 0], P[:, 2]), thick=.0012, turn=(.0024, .010), h=pick(.0062, .0150, .0140, .0130), fine=pick(.0045, .0100, .0140, .0140), inside="door_paint", back=False)
    def shell(d):
        """The inner side with the step on which the rubber lies."""
        return tucked(bag(pressed(d.line, d.D.grow(-.0055) & below(1.052), .325, 1.056, .0300, "door_paint", (.0030, .0250), [d.D.grow(-.0480) & below(.990)]), pressed(d.line, d.D.grow(-.0260) & below(1.046), .325, 1.050, .0600, "door_paint", (.0050, .0270), [d.D.grow(-.0900) & below(.920)], True)))
    def frame(d):
        """Around the window: glossy black outside, with a step inside for the rubber."""
        up = d.D.grow(-.0016) & above(BELT - .004); ring = up - d.G.grow(.0010); inner = (d.D.grow(-.0170) & above(BELT - .004)) - d.G.grow(-.0020)
        if not d.front: bar_ = poly([(-.842, 1.03), (-.834, 1.56), (-.856, 1.56), (-.864, 1.03)]) & up; ring, inner = ring | bar_, inner | (bar_ & d.D.grow(-.0180))
        look = dict(h=pick((.0180, .0100), (.0180, .0100), (.0046, .0050), (.0040, .0043)), thick=.0015); return bag(pressed(d.line, ring, 1.036, 1.562, .0002, "frame_black", (.0020, .0210), out=1, **look), pressed(d.line, inner, 1.036, 1.550, .0420, "frame_black", (.0040, .0220), **look))
    def seals(d):
        lip = sheet(d.G.grow(.0024) - d.G.grow(-.0055), .0022, .0125, .0010); out = [solid(lip, .0022, "seal_rubber", 26000, 40), hose(d.round_the_rim(.0135, .0345), .0056, "seal_rubber", 14, exact=True), hose(d.round_the_rim(.0330, .0605, .0430), .0040, "seal_rubber", 12, exact=True)]
        s = np.linspace(min(p[0] for p in d.glass_line) - .030, max(p[0] for p in d.glass_line) + .030, pick(90, 40, 18, 9)); flat = [(math.cos(t) * .55, math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
        for deep, z in ((-.0010, 1.0560), (.0150, 1.0520)): out.append(hose(np.c_[s, OUTSIDE(s, z, deep), np.full(len(s), z)], .0068, "seal_rubber", 12, section=flat, exact=True))
        return bag(*out)
    def fittings(d):
        """Two hinges, the strap that stops the door, the sleeve for the cables, and the lock."""
        out = []; x = float(d.hinge[1]) - .014; one = lambda z: d.rim_at((d.nose, z), .0260, .045)[0]
        for z in (.470, .865):
            p = one(z); leaf = join(.004, block((p[0] + .003, x, z), (.006, .021, .036), .002), rod((p[0] + .020, x + .010, z - .026), (p[0] + .020, x + .010, z + .026), .0105, edge=.001), block((p[0] + .012, x + .006, z), (.010, .0060, .024), .002)); out += [solid(leaf, .0022, "hinge_steel", 14000, 36, crisp=True), turned([(.0058, -.034), (.0058, .030), (.0085, .030), (.0085, .036), (0, .038)], "bolt", 20).aim((p[0] + .020, x + .010, z), (0, 0, 1))]
            out += [bolt((p[0] + .009, x - .010, z + k), (1, 0, 0), .009) for k in (-.022, .022)]
        p = one(.660); out += [solid(join(.002, block((p[0] + .002, x, .660), (.004, .016, .020), .002), block((p[0] + .045, x, .660), (.046, .0040, .0095), .0015), block((p[0] + .086, x, .660), (.0050, .0085, .0130), .002)), .0020, "hinge_steel", 8000, 36, crisp=True)]
        p = one(.965); ribs = [(.0170, 0), (.0170, .004)] + [(r, .006 + .0042 * i) for i, r in enumerate((.0125, .0150) * 5)] + [(.0118, .050), (.0118, .056), (.0070, .057), (.0070, .110), (0, .110)]; ribs = ribs if LEVEL[0] < 2 else [(.0170, 0), (.0140, .006), (.0118, .056), (.0070, .057), (.0070, .110), (0, .110)]; out.append(turned(ribs, "seal_rubber", 28, .0004).aim((p[0], x, .965), (1, 0, 0)))
        o, n, t = d.rim_at(d.lock, .0260, .0455); at = o; face = np.array([(-.0135, -.041), (.0135, -.041), (.0135, .041), (-.0135, .041)]); slot = np.array([(-.0125, -.008), (.0060, -.008), (.0060, .008), (-.0125, .008)]); to = lambda p: p.to(at, (0, 1, 0), n, t); out += [to(plate([rounded2(face, .005), rounded2(slot, .003)], -.0010, .0034, "hinge_steel", .0005)), to(plate([rounded2(slot * 1.1, .003)], -.0005, .0004, "latch_dark", .0001)), to(plate([rounded2(np.array([(-.012, -.0075), (.004, -.0075), (.004, -.0025), (-.004, -.0025), (-.004, .0030), (-.012, .0030)]), .0012)], .0003, .0026, "trim_silver", .0006)), *(to(screw((x_, .0034, z_), (0, 1, 0), .0095, .0024, "bolt", .45, .7, "dome")) for x_, z_ in ((.0055, .030), (-.0055, .021), (.0030, -.030)))]
        return bag(*out)
    def handle(d):
        """The bar over the hollow, and on the front door the lock cylinder at its end."""
        s0, z0 = d.grip, .9095; x0 = float(OUTSIDE(s0, z0)); long = .083; bend = lambda s: x0 - .0135 + .0255 * np.sqrt(np.clip(1 - np.abs((s - s0) / long) ** 4.2, 0, 1)); tall = lambda s: .0118 - .0022 * np.abs((s - s0) / long) ** 2
        grip = Field(lambda s, x, z: rim(rim(np.abs(z - z0) - tall(s), np.abs(x - bend(s)) - .0056, .0050), np.abs(s - s0) - long, .003), (s0 - long, x0 - .022, z0 - .013), (s0 + long, x0 + .020, z0 + .013)); out = [solid(grip, .0016, "door_paint", 26000, 40, exact=True)]
        if d.front: out += [turned([(.0098, 0), (.0098, .0016), (.0086, .0026), (.0060, .0026), (.0056, .0020), (0, .0020)], "trim_silver", 30, .0003).aim((s0 - .064, bend(s0 - .064) + .0040, z0), (0, 1, 0)), block_(s0 - .064, bend(s0 - .064) + .0062, z0, .0009, .0004, .0038, "latch_dark")]
        return bag(*out)
    # --- glass ---
    def pane(d):
        p = surface(d.line, 1.035, 1.560); p.relief = lambda P: np.full(len(P), -.0060); keep = d.G.grow(.0045); return panel(p, "door_glass" if d.front else "door_glass_dark", lambda P: keep(P[:, 0], P[:, 2]), thick=.0038, h=pick(.0160, .0260, .0120, .0080), fine=pick(.0080, .0200, .0200, .0200))
    # --- inside ---
    def trim(d):
        """Soft top, dark strip with a line of light, padded middle, armrest with the pull, pocket, loudspeaker, and lever."""
        a, e, fr = d.a, d.e, d.front; mid = (a + e) / 2; T = poly(shrink(np.array(d.line, float), .034), .030); inner = surface(d.line, .345, 1.020, .0750, -1, ROOM); out = []; add = lambda f, h, mat, n, **k: out.append(solid(f, h, mat, n, **({"smooth": 40, "exact": True} | k)))
        strip = poly([(a + .06, .972), (mid, .957), (e - .09, .930), (e - .09, .893), (mid, .902), (a + .06, .915)], 0., 6, (0, 2, 3, 5)); pad = poly([(a - .020, .880), (mid, .868), (e + .035, .860), (e + .035, .640), (mid, .625), (a - .020, .640)], .030) & T.grow(-.022); k = e + (.055 if fr else .200); rest = poly([(a - .10, .772), (mid, .764), (k, .768), (k, .718), (mid, .702), (a - .06, .735)], .016); pocket = poly([(a - .285 if fr else a - .08, .560), (e + (.080 if fr else .305), .560), (e + (.095 if fr else .315), .430 if not fr else .420), (a - (.265 if fr else .07), .420)], .022)
        round_hole = [round_((a - .135, .500), .0700)] if fr else []; out.append(pressed(d.line, T & below(1.0400), .345, 1.050, .0750, "trim_dark", (.0085, .0100), [*round_hole, pad.grow(-.02)], True)); out.append(pressed(d.line, T.grow(.004) & below(1.0520) & above(.984), .960, 1.058, .0860, "trim_soft", (.0125, .0180), (), True, (.0100, .0060)))
        out.append(pressed(d.line, strip & T.grow(-.004), .880, .985, .0772, "frame_black", (.0016, .0080), (), True, (.0200, .0100))); out.append(pressed(d.line, pad, .620, .900, .0815, "trim_leather", (.0070, .0080), (), True))
        s = np.linspace(e - (.012 if fr else .040), a + (.030 if fr else -.020), pick(70, 30, 12, 6)); z = np.interp(s, [e - .09, mid, a + .06], [.893, .902, .915]) - .0030; out.append(hose(np.c_[s, ROOM(s, z, .0770), z], .0021, "trim_line", 8, exact=True))
        cup = Field(lambda s, x, z: rim(rim(np.abs(s - (a - .335)) - .070, np.abs(x - ROOM(a - .335, .77, .098)) - .0125, .012), .738 - z, .006), (a - .41, .70, .738), (a - .26, .90, .81)); add(cut(.004, padded(rest, .0700, .1260, .0160), cup), .0028, "trim_leather", 60000)
        hollow = padded(poly([(pocket.lo[0] + .008, .428), (pocket.hi[0] - .008, .428), (pocket.hi[0] - .008, .62), (pocket.lo[0] + .008, .62)], .016), .0770, .1130, .006); box_ = padded(pocket, .0700, .1170, .0090); add(cut(.0014, box_, hollow) if LEVEL[0] < 2 else box_, .0026, "trim_dark", 46000)
        q = [(a - .125, .955, .0730), (a - .150, .935, .1020), (a - .200, .912, .1120), (a - .255, .888, .1030), (a - .285, .872, .0750)]; out.append(hose([(u, float(ROOM(u, v, k)), v) for u, v, k in q], .0092, "trim_silver", 16, 12, section=[(math.cos(t) * .72, math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]))
        lever = (a - .040, .944); add(cut(.0015, padded(poly([(lever[0] - .048, .927), (lever[0] + .040, .931), (lever[0] + .040, .962), (lever[0] - .048, .958)], .010), .0700, .0785, .002), padded(poly([(lever[0] - .042, .932), (lever[0] + .034, .936), (lever[0] + .034, .957), (lever[0] - .042, .953)], .008), .0730, .2, .001)), .0018, "trim_dark", 9000, crisp=True)
        q = [(lever[0] + .028, .947, .0745), (lever[0] + .010, .9455, .0815), (lever[0] - .022, .9425, .0835), (lever[0] - .037, .9415, .0815)]; out.append(hose([(u, float(ROOM(u, v, k)), v) for u, v, k in q], [.0050, .0070, .0078, .0056], "trim_silver", 14, 8, section=[(math.cos(t) * .42, math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]))
        out.append(d.switches(a - .185, 2 if fr else 1))
        if fr: out.append(d.speaker(inner, (a - .135, .500)))
        at = (e + .075, .400) if fr else (-.688, .396); out.append(laid(inner, plate([rounded2(np.array([(-.030, -.009), (.030, -.009), (.030, .009), (-.030, .009)]), .004)], -.004, .0026, "reflector_red", .0010), at)); return bag(*out)
    def switches(d, s, n):
        """The window switches on the armrest: n pairs of rockers in a glossy plate."""
        z = float(np.interp(s, [(d.a + d.e) / 2, d.a - .10], [.764, .772])) + .0004; x = float(ROOM(s, .77, .098)); half_ = .026 * n + .006; out = [block_(s, x, z, half_, .021, .0016, "frame_black", .0012)]
        for i in range(n):
            for k in (-1, 1): u, v = s + (i - (n - 1) / 2) * .050, x + k * .0095; out.append(solid(Field(lambda p, q, r, u=u, v=v: rim(rim(np.abs(p - u) - .0165, np.abs(q - v) - .0072, .0025), r - (z + .0052 + 9 * (p - u) ** 2 + .05 * (p - u)), .0012), (u - .0165, v - .0072, z - .002), (u + .0165, v + .0072, z + .010)), .0010, "switch_black", 5000, 40)); LEVEL[0] < 2 and out.append(block_(u - .010, v, z + .0060, .0030, .0006, .0003, "switch_mark", 0))
        return bag(*[p for p in out if p is not False])
    def speaker(d, inner, at):
        """A ring, and behind it a grille with real holes."""
        ring = turned([(.0660, 0), (.0660, .0040), (.0690, .0066), (.0760, .0066), (.0785, .0040), (.0785, 0)], "trim_dark", 72, .0006); r, p = .0665, pick(.0052, .0110, 1, 1); k = np.arange(-20, 21); I, J = np.meshgrid(k, k); H = np.c_[((I + J * .5) * p).ravel(), (J * p * .866).ravel()]; H = H[np.hypot(*H.T) < r - .0042]; H = H if LEVEL[0] < 2 else H[:0]; dots = [np.c_[c[0] + p * .33 * np.cos(t), c[1] + p * .33 * np.sin(t)] for c in H for t in (np.arange(pick(8, 5)) * 2 * math.pi / pick(8, 5),)]; out = [ring, plate([ring2(r, 72), *dots], -.0004, .0010, "grille_black", 0), plate([ring2(r, 40)], -.0075, -.0065, "latch_dark", 0)]; return laid(inner, bag(*out), at)
    # --- mirror ---
    def mirror(d):
        """Painted cap, black lower half with the lamp of the indicator, glass, and the arm to the door."""
        c = np.array((.660, .990, 1.140)); W, H, F = .118, .073, .078; p_ = 2.7; tilt = 8.
        def egg(k=1.): return lambda s, x, z: (lambda b, u, f: ((np.power(np.abs(b), p_) + np.power(np.abs(u), p_)) ** (2 / p_) + f * f) ** .5 - 1)(x / (W * k), (z + .10 * x) / (H * k), np.maximum(s, 0) / (F * k)) * H * k * .82
        box = ((-.026, -W - .004, -H - .02), (F + .004, W + .004, H + .02)); outer = egg(); wall = Field(lambda s, x, z: rim(np.maximum(outer(s, x, z), -.024 - s), -np.maximum(egg(.93)(s, x, z), s + .004), .0022), *box); line = lambda x: -.020 - .10 * x + .10 * x * x; gap = .0007
        up = Field(lambda s, x, z: rim(wall(s, x, z), line(x) + gap - z, .0008), *box); low = Field(lambda s, x, z: rim(wall(s, x, z), z - line(x) + gap, .0008), *box); lamp = Field(lambda s, x, z: rim(np.maximum(outer(s, x, z) - .0011, -.004 - outer(s, x, z)), np.maximum(np.maximum(np.abs(z - line(x) + .0085) - .0036, -x - .020), .012 - s), .0010), *box); fill = Field(lambda s, x, z: np.maximum(np.maximum(outer(s, x, z) + .0020, np.abs(z - line(x)) - .003), .006 - s), *box)
        out = [solid(up, .0024, "door_paint", 42000, 40, exact=True, crisp=True), solid(low, .0024, "frame_black", 30000, 40, exact=True, crisp=True), solid(lamp, .0016, "orange", 9000, 40), solid(fill, .0026, "latch_dark", 6000, 40)]
        t = np.linspace(0, 2 * math.pi, pick(72, 40, 24, 14), endpoint=False); pw = lambda v: np.sign(v) * np.abs(v) ** (2 / p_); O = np.c_[pw(np.cos(t)) * W * .895, pw(np.sin(t)) * H * .885]; O[:, 1] -= .10 * O[:, 0]; out += [plate([O], .0135, .0160, "mirror", .0008, back="latch_dark").to((0, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1))]; head = bag(*out).turn(-tilt, (0, 0, 1)).move(*c)
        arm = Field(lambda s, x, z: rim(_oval(s - .668 - .020 * smooth(x, .860, .935), z - (1.0560 + .030 * smooth(x, .865, .955)), .050 - .027 * smooth(x, .85, .93), .0150), np.maximum(x - .985, .838 - x), .003), (.60, .838, 1.03), (.74, .985, 1.115)); return bag(head, solid(arm, .0022, "frame_black", 16000, 40, exact=True))
def _oval(a, b, p, q): k = np.sqrt((a / p) ** 2 + (b / q) ** 2); return (k - 1) * np.minimum(p, q)
def block_(s, x, z, a, b, c, mat, edge=.0003): return plate([rounded2(np.array([(-a, -b), (a, -b), (a, b), (-a, b)]), min(a, b) * .3, 4)], -c, c, mat, min(edge, c * .8)).to((s, x, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
def door(w):
    d = Door(w); more = [("mirror", "door", d.mirror(), np.array((.665, .860, 1.052)))] if d.front else []
    return [("door", None, bag(d.skin(), d.shell(), d.frame(), d.seals(), d.fittings(), d.handle()), d.hinge), ("glass", "door", d.pane(), d.hinge), ("trim", "door", d.trim(), d.hinge), *more]
# --- the opening in the body ---
def _ring(d, steps, mat, turned_=1):
    """A sheet folded along the rim of the opening: steps = (inside the outline of the door, below the side of the car, the same around the window)."""
    q = rounded2(np.array(d.line, float), .045, 8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; Q = np.vstack([q, q[:1]]); t = np.linspace(0, L[-1], pick(520, 240, 110, 60)); c = np.stack([np.interp(t, L, Q[:, i]) for i in (0, 1)], 1); w = .006
    at = lambda v: np.stack([np.interp(v % L[-1], L, Q[:, i]) for i in (0, 1)], 1); g = unit(at(t + w) - at(t - w)); n = np.stack([-g[:, 1], g[:, 0]], 1); n = n if d.D(*(c[0] + n[0] * .01)) < 0 else -n; hinge = smooth(-n[:, 0], .75, .97) if d.front else smooth(-n[:, 0], .75, .97) * smooth(-c[:, 1], -1.02, -.98); k = smooth(c[:, 1], .990, 1.046); rows = []
    for inn, deep, high, *free in steps:
        i = inn * (1 - hinge) + (free[0] if free else inn) * hinge; s, z = (c + n * i[:, None]).T; low = ROOM(s, z, deep) if deep > .05 else OUTSIDE(s, z, deep); rows.append(np.c_[s, low * (1 - k) + OUTSIDE(s, z, high) * k, z])
    G = np.stack(rows); e = eased_rows(G); return Piece(quads(e)[0], mat, smooth=32)
def eased_rows(G, r=.0022):
    """Two rows instead of one at every fold, so that it has a small round edge."""
    if LEVEL[0] > 1: return G
    out = [G[0]]
    for a, b, c in zip(G, G[1:], G[2:]):
        for o in (a, c) if pick(0, 1) else (a, None, c): out.append(b * .5 + .25 * (out[-1] * 0 + _toward(b, a, r) + _toward(b, c, r)) if o is None else _toward(b, o, r))
    return np.stack([*out, G[-1]])
def _toward(b, o, r): v = o - b; l = np.linalg.norm(v, axis=1, keepdims=True); return b + v / np.maximum(l, 1e-9) * np.minimum(r, l * .45)
def opening(w):
    """What the body has where a door closes: the folded steel around the hole, on which the seals of the door lie, the rubber on its edge, the lower halves of the hinges, and the bolt for the lock."""
    d = Door(w); steel = _ring(d, [(-.0040, .0040, .0040), (-.0010, .0160, .0160), (-.0010, .0370, .0370), (.0150, .0385, .0385, .0020), (.0162, .0640, .0480, .0032), (.0320, .0655, .0495), (.0330, .0800, .0640)], "door_paint")
    lining = _ring(d, [(.0322, .0700, .0540), (.0330, .0860, .0700), (-.0035, .0900, .0740)], "trim_dark"); out = [steel, lining, hose(_loop(d, .0318, .0672, .0512), .0052, "seal_rubber", 12, exact=True)]
    x = float(d.hinge[1]) - .014; one = lambda z: d.rim_at((d.nose, z), .0032, .056)[0]
    for z in (.470, .865):
        s = one(z)[0]
        for k in (-1, 1): out.append(solid(join(.003, block((s - .004, x + .004, z + k * .0400), (.0050, .0200, .0110), .002), rod((s - .006, x + .010, z + k * .0290), (s - .006, x + .010, z + k * .0510), .0100, edge=.001)), .0022, "hinge_steel", 9000, 36, crisp=True)); out.append(bolt((s - .009, x - .008, z + k * .0400), (-1, 0, 0), .009))
    o, n, t = d.rim_at(d.lock, .0162, .0520); to = lambda p: p.to(o, (0, 1, 0), n, t); u = [(-.012, 0, -.009), (-.012, -.016, -.009), (-.012, -.016, .009), (-.012, 0, .009)]
    out += [to(plate([rounded2(np.array([(-.017, -.030), (.006, -.030), (.006, .030), (-.017, .030)]), .004)], -.0030, .0004, "hinge_steel", .0006)), to(hose(eased(np.array(u), .004), .0038, "hinge_steel", 14, exact=True)), *(to(bolt((-.006, -.0030, k), (0, -1, 0), .007)) for k in (-.021, .021))]
    return bag(*out)
def _loop(d, inset, deep, high): Q = d.round_the_rim(inset, deep, high); return Q
def openings():
    """Both openings of the left side with the post between them, and the same for the right side."""
    u = np.array((-.1615, -.1615, -.1640, -.1720, -.2280, -.2360, -.2385, -.2385)); lie = np.array((.0720, .0850, .0890, .0910, .0910, .0890, .0850, .0720)); z = np.linspace(.330, 1.548, pick(90, 44, 22, 12)); S, Z = np.meshgrid(u, z, indexing="ij"); k = smooth(Z, .990, 1.046); S = S + .0140 * np.clip((Z - 1.03) / .526, 0, 1); x = np.stack([ROOM(a, b, d) * (1 - q) + OUTSIDE(a, b, d - .0160) * q for a, b, d, q in zip(S, Z, lie, k)]); post = Piece(quads(np.stack([S, x, Z], -1))[0], "trim_soft", smooth=40); s = np.linspace(.345, 1.545, pick(60, 30, 14, 8)); gap = hose(np.c_[np.interp(s, [.345, 1.03, 1.55], [-.200, -.200, -.186]), OUTSIDE(np.full(len(s), -.200), s, .0190), s], .0062, "seal_rubber", 10, exact=True)
    return bag(opening("front"), opening("rear"), post, gap).both()
def front_door(): return door("front")
def rear_door(): return door("rear")
