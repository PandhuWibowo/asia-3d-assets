"""Water poured from a glass bottle into a full tumbler: the twisted stream, the splash on the far wall, and the air it drags down."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
from ground import ss
TURN = 106; MOUTH = np.array((0., -.0190, .1890)); LIP = .245; W = .262  # degrees from upright, middle of the mouth, length of the bottle, and metres that a picture of the glass covers
TUMBLER = [(0, .0016), (.022, .0016), (.0255, .0006), (.0300, 0), (.0332, .0012), (.0344, .0040), (.0352, .0100), (.0412, .1440), (.0416, .1468), (.0410, .1480), (.0402, .1470), (.0398, .1440), (.0334, .0160), (.0318, .0126), (.0280, .0112), (0, .0108)]
BOTTLE = [(0, .0060), (.016, .0045), (.0265, .0008), (.0300, 0), (.0345, .0018), (.0368, .0060), (.0370, .0120), (.0370, .1180), (.0360, .1320), (.0318, .1500), (.0240, .1690), (.0172, .1860), (.0138, .2030), (.0129, .2160), (.0129, .2215), (.0150, .2232), (.0150, .2250), (.0126, .2268), (.0122, .2290), (.0122, .2400), (.0134, .2412), (.0135, .2438), (.0127, .2450), (.0113, .2446), (.0106, .2425), (.0102, .2300), (.0102, .2160), (.0112, .2030), (.0146, .1860), (.0212, .1690), (.0288, .1500), (.0330, .1320), (.0340, .1180), (.0340, .0140), (.0325, .0100), (.0280, .0085), (.016, .0095), (0, .0110)]
def turned_glass(points, mat, n, ridge=None, finer=1):
    """The skin of a tumbler or a bottle: outside with its own texture coordinates, u around and v upwards, the rest in the calm strip."""
    q = np.asarray(points, float); q = curve_part(q, False, pick(7, 4, 2, 1), ()); top = int(q[:, 1].argmax()); m = pick(n, n // 2, n // 3, n // 6); th = np.linspace(0, 2 * np.pi, m + 1); C, S = -np.cos(th), -np.sin(th); C[-1], S[-1] = C[0], S[0]  # the seam stands at the back
    if ridge and LEVEL[0] < 2: k = [np.linspace(a, b, max(2, int(np.hypot(*(b - a)) / pick(.0004, .0009)) + 1) if ridge[0] < (a[1] + b[1]) / 2 < ridge[1] else 2)[:-1] for a, b in zip(q[:-1], q[1:])]; q = np.concatenate([*k, q[-1:]]); top = int(q[:, 1].argmax())
    r = np.repeat(q[:, :1], m + 1, 1); z = np.repeat(q[:, 1:], m + 1, 1); r[:top + 1] += (ridge[2](th, z[:top + 1]) if ridge else 0); G = np.stack([r * C, r * S, z], -1); G[:, -1] = G[:, 0]; outer = sheet(G[:top + 1][::-1], mat, np.stack(np.broadcast_arrays(th[None] / (2 * np.pi) * .92, z[:top + 1] / W), -1)[::-1]); return bag(outer, still(sheet(G[top:][::-1], mat), .03).uv(lambda P, N: still(Piece(P, mat, N=N), .035).U + (.93, 0)))
def thread_(th, z):
    """The screw thread of the neck: two turns that fade in and out."""
    out = 0.
    for k in range(4): a = (th / (2 * np.pi) + k); out = out + np.exp(-((z - .2292 - a * .0040) / .00085) ** 2) * ss(a, .05, .35) * ss(a, 2.65, 2.35)
    return .00125 * out
def flutes(th, z): """The tumbler is pressed with shallow flutes below.""" ; return -.00055 * (.5 + .5 * np.cos(22 * th)) * ss(z, .058, .030) * ss(z, .004, .014)
def drops_on_glass(v, low, high, seed, share):
    """Relief of the wet glass: drops of all sizes that sit on it, and the slight waves that every pressed glass has."""
    h = .000010 * v.noise(.035, seed, 2) + .0000012 * v.noise(.006, seed + 1, 2); up = v.Y + v.plan.long / 2; where = ss(up, low, low + .012) * ss(up, high, high - .006)
    for i, (size, part, tall) in enumerate(((.0120, .13, .28), (.0064, .22, .32), (.0032, .40, .35), (.0016, .46, .36))): x, y, d, (a, b, c) = v.cells(size, seed + 5 + i, 3, .74); r = size * (.13 + .22 * a ** 2); q = 1 - (x * x + (y * np.where(y > 0, .78, 1.0)) ** 2) / (r * r); h = h + np.where((q > 0) & (b < part * share), np.sqrt(np.maximum(q, 0) * .55 + .45 * np.maximum(q, 0) ** 2) * r * tall, 0) * where
    return h
def paint():
    clear("water", thick=.03, tint=(.66, .88, .96), far=.40); px = SHARP * 1024 / W
    for name, low, high, seed, share in (("glass", .098, .146, 3, 1.), ("bottle", .012, .205, 21, .35)): p = Plan(W, W); clear(name, 1.5, (.74, .93, .87), .16, p.paint(px, lambda v: (lit(drops_on_glass(v, low, high, seed, share) * ss(v.X, W * .418, W * .405) * ss(v.X, -W * .5, -W * .487), v.px).astype(np.float32),), 128)[0], thick=.004, color=(.97, .99, .985))
R = np.random.default_rng(4); n1, n2, n3 = murmur(3, 5, 1.), murmur(9, 7, 1.), murmur(15, 9, 1.); HIT = np.array((.002, .0165))
def level(s, x):
    """Height of the water in the tumbler: it leans away from the stream, boils around it, and climbs the wall behind."""
    r, th = np.hypot(s, x), np.arctan2(x, s); a, b = s - HIT[0], x - HIT[1]; q = np.hypot(a, b); t = np.arctan2(b, a); wall = .0402 - r; boil = np.exp(-(q / .015) ** 2); h = .1010 - .105 * x - .030 * s + .0013 * np.sin(x * 150 + 40 * s + .6) + .0009 * np.sin(s * 210 - x * 70); h = h + boil * (.0030 * n1(t, q * .5) + .0022 * n2(t, q)) - .0068 * np.exp(-(q / .0062) ** 2) + .0050 * np.exp(-((q - .0098) / .0036) ** 2) * (1 + .55 * n3(t, .1)); h = h + .0150 * np.exp(-((x - .0345) / .0085) ** 2 - (s / .0155) ** 2) * (1 + .35 * n2(s * 150, .2)); return h + .0016 * np.exp(-np.maximum(wall, 0) / .0012)
def build():
    inside = spun([(0, .0108), (.0282, .0112), (.0319, .0126), (.0335, .0160), (.0399, .1440), (0, .1440)], .00035); d = math.radians(-TURN); axis = np.array((0, -math.sin(d), math.cos(d))); a, b, c = np.array((1., 0, 0)), np.array((0, math.cos(d), math.sin(d))), axis; o = MOUTH - axis * LIP
    full = Field(lambda s, x, z: rim(inside.fn(s, x, z), (z - level(s, x)) * .80, .0005), inside.lo, (inside.hi[0], inside.hi[1], .1330)); top = MOUTH[2] + .0008; k = [(r + .0003, z) for r, z in BOTTLE[23:]]; k = [(0, .2452), (.0106, .2452)] + k[2:]; hold = spun(k).to(o, a, b, c); flow = Field(lambda s, x, z: rim(hold.fn(s, x, z), z - top - .0010 * np.sin(x * 160 + 1) - .0006 * np.sin(s * 400 + x * 90), .0015), hold.lo, (hold.hi[0], hold.hi[1], min(hold.hi[2], top + .003)))
    start = MOUTH + (0, -.0040, -.0056); t = np.linspace(0, .140, 9); path = np.stack([.0010 * np.sin(t * 40), start[1] + .272 * t, start[2] - .12 * t - 4.905 * t * t], 1); path = np.concatenate([[start + (0, -.012, .0026)], path]); fall = stream(path, (.0098, .0040), (.0036, .0029), 1.62, .02); body = join(.0028, full, flow, fall); p = free(body, .00062, "water", 620000)
    B, r = [], []  # the air under the stream
    for n, small, large, wide, deep in ((9, .0026, .0052, .010, .050), (46, .0009, .0024, .015, .070), (150, .0003, .0009, .022, .082)):
        for _ in range(n):
            for _ in range(40):
                z = R.random(); q = small * (large / small) ** R.random(); c_ = np.array((HIT[0] + R.normal(0, wide * (.35 + .5 * z)), HIT[1] + .004 - .016 * z + R.normal(0, wide * (.35 + .5 * z)), .0925 - deep * z))
                if np.hypot(*c_[:2]) + q < .0372 - (.1010 - c_[2]) * .047 and c_[2] + q * 1.3 < level(c_[0], c_[1]) - .001 and c_[2] - q > .0125 and (not B or (np.linalg.norm(np.array(B) - c_, axis=1) > (np.array(r) + q) * 1.08).all()): B.append(c_); r.append(q); break
    for _ in range(70): z, f = R.uniform(.016, .088), R.uniform(0, 6.283); q = .00028 + .00055 * R.random() ** 2; w = .0334 + (z - .016) * .0498 - q * 1.15; B.append(np.array((w * math.cos(f), w * math.sin(f), z))); r.append(q)  # small ones that hold on to the wall
    F, w = [], []
    for _ in range(34): f, q = R.normal(1.5, .9), R.random(); d_ = .008 + .021 * R.random() ** .7; F.append((HIT[0] + d_ * math.cos(f) * .8, min(HIT[1] + d_ * math.sin(f) * .72, .0345), .1085 + .030 * q * (1 - q * .3))); w.append(.0004 + .0014 * R.random() ** 2.4)
    keep = [i for i, c_ in enumerate(F) if np.hypot(c_[0], c_[1]) < .037 and c_[2] > level(c_[0], c_[1]) + w[i] * 1.5]; spray_ = balls([F[i] for i in keep], [w[i] for i in keep], wobble=.6, flat=.2, seed=6, fine=.00030); air = balls(B, r, inside=True, wobble=1.3, flat=.30, seed=7, fine=.00042, most=4)
    return bag(p, air, spray_, turned_glass(TUMBLER, "glass", 180, (-1, .060, flutes)), turned_glass(BOTTLE, "bottle", 180, (.224, .242, thread_)).to(o, a, b, c))
VIEWS, STAGE = ((0, 5, -.030, 0, .118, .46), (0, 6, -.108, 0, .146, .80)), studio
if __name__ == "__main__": release("water_pour", "water", "Water poured into a glass", paint, build, VIEWS, stage=STAGE)
