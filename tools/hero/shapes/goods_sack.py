"""Burlap sacks: one open and full of rice, with its rim turned over, and one tied with rope. Both are sewn, filled, and draped by a cloth simulation (tools/lib/sewn.py)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lib"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from sewn import *
from release import SIZE, release
C, NU, NECK = 1.68, 170, .705; FOLD = lambda q: .155 + .020 * np.sin(2 * q + 1.1) + .012 * np.sin(3 * q + 4.) + .007 * np.sin(7 * q)  # nobody turns a rim over evenly
GROUND = [(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [(0, 1, 2, 3)], 25.
def open_sack(): H = 1.00; P, F = sleeve(C, H, .325, .245, NU, 100, FOLD); return Cloth(drape("sack_open", P, F, [GROUND, (*barrel(.262, .218, .46, seed=1), 12.)], 70), NU, C, H)
def tied_sack():
    H, nv = 1.22, 122; P, F = sleeve(C, H, .325, .245, NU, nv); ring_, u = np.arange(nv + 1).repeat(NU), np.tile(np.arange(NU) / NU, nv + 1); j = round(nv * 1.035 / H); pin = np.flatnonzero(np.abs(ring_ - j) <= 1); q = TAU * u[pin]; r = .034 + .024 * np.cos(q * 17); to = P.copy(); to[pin] = np.stack([r * np.cos(q) * 1.05, r * np.sin(q) * .92, NECK + (ring_[pin] - j) * H / nv], 1)
    return Cloth(drape("sack_tied", P, F, [GROUND, (*barrel(.258, .214, .53, seed=3), 12.)], 110, pin, to), NU, C, H)
SACKS = {}
def sacks():
    if not SACKS: SACKS.update(open=open_sack(), tied=tied_sack())
    return SACKS

# ---------------------------------------------------------------- pictures
def stamp(c):
    ink = "#000000"; c.text("BERAS", 230, 262, 78, ink, .01, fit=400); c.text("50 KG", 230, 60, 50, ink, .01, fit=210); c.rect(40, 200, 420, 206, ink); c.rect(40, 112, 420, 118, ink); c.text("PANEN PILIHAN", 230, 159, 30, ink, .0, fit=360)
    for side in (-1, 1):  # an ear of rice on either side of the weight
        for i in range(7): t = i / 6; x, y = 230 + side * (138 + 34 * t), 34 + 62 * t; c.oval(x + side * 7, y, 9, 4, ink, 40 * side); c.oval(x - side * 5, y + 5, 9, 4, ink, 100 if side > 0 else 80)
        c.line([(230 + side * (130 + 48 * t), 22 + 80 * t) for t in np.linspace(0, 1, 8)], 3, ink)
def run_of_stitches(across, along, pitch, long, r=.0010):
    """Sewing thread along a line: 1 on the thread, and its height."""
    p = (along / pitch % 1 - .5) * pitch; d = np.hypot(np.maximum(np.abs(p) - long / 2, 0), across + .0004 * np.sin(np.floor(along / pitch) * 2.4)); return ss(d, r, r * .72), np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * r * 1.4 * (1 + .12 * np.sin(TAU * (p / .0011 + across / .0016)))
def on_cloth(w, A):
    """A number for every point of the draped cloth, at the pixels of this window."""
    nv, nu = A.shape; a, b = (w.x / w.plan.wide + .5) * nu, np.clip((w.y / w.plan.long + .5) * (nv - 1), 0, nv - 1.001); i, j = np.floor(a).astype(int), np.floor(b).astype(int); f, g = (a - i).astype(F32)[None], (b - j).astype(F32)[:, None]; r = lambda k: A[j + k][:, i % nu] * (1 - f) + A[j + k][:, (i + 1) % nu] * f; return (r(0) * (1 - g) + r(1) * g).astype(F32)
def burlap(name, c, seed, middle, turned_over=None):
    plan = Plan(C, c.H); plan.tile = True; deep = c.hollow(); wide_ = c.hollow(16); low = ss(c.P[..., 2], .16, .0); mask, mp = stencil(.46, .32, stamp)
    def f(w):
        n = lambda size, i, o=4, r=.6, along=1.: w.noise(size, seed * 1000 + i, o, r, along); b, h, sky, ro, thread = hessian(w, seed=seed); s = w.Y + c.H / 2; x = w.X; crease, fold, foot = on_cloth(w, deep), on_cloth(w, wide_), on_cloth(w, low)
        ink = printed(w, mask, mp, C / 4, middle - c.H / 2) * ss(h, .0000, .00055) * ss(n(.10, 1) + .6 * n(.012, 2, 3) + .75, -.9, .3); b = mix(b, shaded(hexa("#22406b"), .80 + .35 * thread), ink * .82)
        side = np.minimum(x + C / 2, C / 2 - x); lap = ss(side, .0145, .0135); t1, z1 = run_of_stitches(side - .010, s, .0105, .0062); hem = ss(s, c.H - .0290, c.H - .0280); t2, z2 = run_of_stitches(s - c.H + .0235, x, .0090, .0060); over = np.maximum(lap, hem); step = np.maximum(ss(np.abs(side - .0140), .0016, .0) * .7, ss(np.abs(s - c.H + .0285), .0016, .0) * .7); h = h + .0011 * over; b = b * (1 - .38 * step)[..., None]; thread_ = np.maximum(t1, t2); b = mix(b, shaded(hexa("#e4dcc6"), .86 + .2 * n(.02, 3)), thread_ * .94); h = np.where(thread_ > .3, h + np.maximum(z1, z2), h - .0004 * np.exp(-(np.minimum(np.abs(side - .010), np.abs(s - c.H + .0235)) / .0025) ** 2)); ro = ro * (1 - .15 * thread_)
        cloud = n(.42, 4, 4, .62); dust = ss(foot + .35 * cloud, .25, 1.1); b = mix(b, hexa("#7d6c54"), dust * .42); damp = ss(n(.30, 5, 5, .60) + .7 * foot, .95, 1.5); rim_ = ss(np.abs(n(.30, 5, 5, .60) + .7 * foot - 1.0), .07, .01); b = b * (1 - .20 * damp - .13 * rim_)[..., None]; hand = ss(n(.13, 6, 4) + (.9 if turned_over else .4) * ss(s, c.H - .40, c.H - .05), .9, 2.) * .22; b = mix(b, hexa("#54402a"), hand)
        b = b * (1 - .30 * np.clip(crease, 0, 1) - .16 * np.clip(fold, 0, 1) + .10 * np.clip(-crease, 0, 1))[..., None]; b = b * (1 + .05 * cloud)[..., None]; h = h + .00075 * n(.030, 7, 3, .55) + .0011 * n(.085, 8, 2)
        return b, h, sky * (1 - .30 * np.clip(crease, 0, 1)), ro
    return finish(name, plan, SIZE / C, f, .93)
def twine_picture(w):
    n = w.noise; a = np.sin(TAU * (w.X / w.plan.wide * 34 + w.Y / w.plan.long * 18 + .5 * n(.004, 1, 3))); f = n(.0011, 2, 3, .7, 6.); b = shaded(hexa("#b8945c"), 1 + .10 * a + .16 * f + .10 * n(.02, 3)); b = mix(b, hexa("#6b4d2a"), ss(f + .5 * n(.008, 4), .9, 1.8) * .5); return b, .00012 * a + .00007 * f, .82 + .18 * ss(a, -1, .4), .92
def kernel(w): n = w.noise; r = np.floor((w.Y / w.plan.long + .5) * 8); k = .93 + .05 * np.sin(r * 2.6); u = np.abs(w.X / w.plan.wide) * 2; b = shaded(hexa("#efe8d8"), k + .03 * n(.0010, 1, 3, .6)); b = mix(b, hexa("#fdfbf4"), ss(np.sin(r * 4.1), .3, .9) * ss(u, .8, .1) * .6); b = mix(b, hexa("#cdb68a"), ss(u, .80, 1.) * .35); return b, .00002 * n(.0008, 2, 2), 1., .42
def paint():
    MATERIALS["jute_fibre"] = ("#cfae7c", 0, .75, {}); material("jute_fibre").use_backface_culling = False
    s = sacks(); burlap("burlap_open", s["open"], 1, .44, True); burlap("burlap_tied", s["tied"], 2, .47); bed = Plan(.62, .52); finish("rice_bed", bed, SIZE / 2 / .62, grain_bed, .5); T_ = Plan(.06, .06); T_.tile = True; finish("twine", T_, min(2048, SIZE / 4) / .06, twine_picture, .92); K = Plan(.0136, .0136); K.tile = True; finish("rice_grain", K, 512 / .0136, kernel, .42)

# ---------------------------------------------------------------- shape
def rice(c, level=.532):
    """The heap in the open sack, up to where it touches the cloth, with a hollow from the last scoop, and loose grains on it."""
    top = round((c.H - .175) / c.H * (len(c.P) - 1)) - 1; R = np.random.default_rng(5); edge = []
    for i in range(NU): z = c.P[:top, i, 2]; j = min(int(np.argmax(z > level)) or top - 1, top - 1); t = np.clip((level - z[j - 1]) / max(z[j] - z[j - 1], 1e-6), 0, 1); edge.append(c.P[j - 1, i] * (1 - t) + c.P[j, i] * t)
    edge = np.array(edge)[::2]; m = edge.mean(0); edge = m + (edge - m) * .994; bump = soft(.006, .09, 4); X = lambda t, a: m[None, :2] + (a[:, :2] - m[:2]) * t[:, None]
    def high(p, t): return level + .066 * (1 - t ** 2.0) - .040 * np.exp(-((p[:, 0] - m[0] - .085) ** 2 + (p[:, 1] - m[1] + .055) ** 2) / .066 ** 2) + bump(np.c_[p, 0 * t]) * (1 - .5 * t)
    n = len(edge); ts = np.linspace(1, 0, 34); P = np.stack([np.c_[X(np.full(n, t), edge), high(X(np.full(n, t), edge), np.full(n, t))] for t in ts]); P = np.concatenate([P, P[:, :1]], 1); U = P[..., :2] - m[:2]; out = [upright(grid(turn_back(P), U / (.62, .52) + .5, "rice_bed", True))]; out[0].N *= np.where(out[0].N[..., 2:].mean((1, 2), keepdims=True) < 0, -1, 1); out[0] = upright(out[0])
    k = 2100; t = np.sqrt(R.random(k)) * .985; e = edge[R.integers(0, n, k)]; p = X(t, e); z = high(p, t); d = .002; nx, ny = [(high(p + np.array(v) * d, t) - z) / d for v in ((1, 0), (0, 1))]; out.append(grains(np.c_[p, z], unit(np.c_[-nx, -ny, np.ones(k)]), "rice_grain", seed=6)); return out
def fringe(c, places, seed, long=(.008, .030)):
    """Threads that have worked loose at the edge of the cloth."""
    R = np.random.default_rng(seed); out = []
    for u, s in places: p = c.at(u, s)[0]; d = unit(c.at(u, min(s + .01, c.H))[0] - c.at(u, max(s - .01, 0))[0]) * (1 if s > .5 else -1); L = R.uniform(*long); g = R.normal(0, .6, 3); Q = np.array([p + (d + g * t) * L * t + np.array((0, 0, -.9)) * L * t * t for t in np.linspace(0, 1, 6)]); Q[:, 2] = np.maximum(Q[:, 2], .0006); out.append(hose(turn_back(Q), np.linspace(.00042, .00018, 6), "twine", 5, 2, ends=False))
    return out
def overcast(c):
    """The seam at the lower end, sewn over its edge, where it sticks out at the corners."""
    out = []
    for corner in (0., .5):
        for k in range(11):
            e = .007 + .0115 * k; a, b = (corner + e / C) % 1, (corner - (e + .0045) / C) % 1; A, B = c.at(a, .0095, .0010)[0], c.at(b, .0095, .0010)[0]; E = (c.at(a, 0.)[0] + c.at(b, 0.)[0]) / 2; E = E + unit(E - (A + B) / 2) * .0016; Q = np.array([A, A * .45 + E * .55 + unit(A - B) * .0006, E, B * .45 + E * .55 + unit(B - A) * .0006, B]); Q[:, 2] = np.maximum(Q[:, 2], .0008); out.append(hose(turn_back(Q), .0009, "twine", 6, 3))
    return out
def neck(c, a):
    """The same at the tied neck, from the rows of cloth that the rope holds."""
    j = round(1.035 / c.H * (len(c.P) - 1)); p = c.P[j - 1:j + 2].reshape(-1, 3); return max(p[:, 0] * math.cos(a) + p[:, 1] * math.sin(a))
def reach(c, z, a, high=.007, wide=.30):
    """How far the cloth reaches out from the axis at the height z in the direction a (radians)."""
    p = c.P.reshape(-1, 3); q = p[np.abs(p[:, 2] - z) < high]; t = np.arctan2(q[:, 1], q[:, 0]); near = np.abs((t - a + math.pi) % TAU - math.pi) < wide; return np.hypot(*q[near, :2].T).max() if near.any() else .05
def rope(c, r=.0043):
    """Three turns around the neck, a knot in front, and two ends that lie on the sack."""
    out = []; front = -math.pi / 2; a = np.linspace(0, 3.15 * TAU, 120); R = np.array([neck(c, x) for x in front + np.linspace(0, TAU, 40, endpoint=False)]); far = np.interp(a % TAU, np.linspace(0, TAU, 41), np.r_[R, R[:1]]) + r * .35; Q = np.stack([far * np.cos(front + a), far * np.sin(front + a), NECK + (a / TAU - 1.57) * 1.96 * r + .0008 * np.sin(a * 3.1)], 1); out.append(twine(Q, r, "twine", around_=13, step=.0040)); f = R[0] + r * 1.7; t = np.linspace(0, TAU, 60); k = .0046
    out.append(twine(np.stack([k * (np.sin(t) + 2 * np.sin(2 * t)), -f - k * .9 + k * np.sin(3 * t), NECK + k * (np.cos(t) - 2 * np.cos(2 * t))], 1), r, "twine", start=1., around_=13, step=.0035))
    for side, long in ((-1, .125), (1, .085)):
        zs = np.linspace(0, long, 9); q = [(side * .004, -f - .004, NECK - .006)]
        for z in zs[1:]: an = front + side * (.10 + 1.1 * z) + .06 * math.sin(z * 60); far_ = reach(c, NECK - .008 - z, an) + r * 1.02; q.append((far_ * math.cos(an), far_ * math.sin(an), NECK - .008 - z))
        q = np.array(q); q[1:-1] = q[1:-1] * .5 + (q[:-2] + q[2:]) * .25; Q = smooth3(q, 6); out.append(twine(Q, r, "twine", taper=(0, .010), start=side, around_=13, step=.0040)); d = unit(Q[-1] - Q[-4]); R_ = np.random.default_rng(7 + side)
        for _ in range(9): g = unit(d + R_.normal(0, .35, 3)); L = R_.uniform(.008, .020); out.append(hose(turn_back(np.array([Q[-3] + g * .001, Q[-1] + g * L * .5, Q[-1] + g * L + np.array((0, 0, -.004))])), np.array((.0007, .0005, .0002)), "twine", 5, 3, ends=False))
    return out
def build():
    s = sacks(); a, b = s["open"], s["tied"]; R = np.random.default_rng(9); k = pick(1.25, 1.); spilled = np.c_[R.normal(-.02, .10, 26), -.262 - np.abs(R.normal(0, .018, 26)), np.full(26, .0002)]
    left = bag(surface(a, "burlap_open", k, inside=.60), *fuzz(a, 9000, "jute_fibre", 11, (0, a.H - .17)), *fuzz(a, 5500, "jute_fibre", 12, (.62, None), -1), *rice(a), *(repeated(p, .06) for p in overcast(a) + fringe(a, [(R.random(), a.H) for _ in range(30)] + [(q + R.uniform(-.03, .03), 0.) for q in (0, .5) for _ in range(6)], 1)), grains(spilled, np.tile((0, 0, 1.), (26, 1)), "rice_grain", seed=8, sink=.0, tilt=.05))
    right = bag(surface(b, "burlap_tied", k, inside=1.0), *fuzz(b, 13500, "jute_fibre", 13), *fuzz(b, 1500, "jute_fibre", 14, (1.06, None), -1), *(repeated(p, .06) for p in rope(b) + overcast(b) + fringe(b, [(R.random(), b.H) for _ in range(24)] + [(q + R.uniform(-.03, .03), 0.) for q in (0, .5) for _ in range(6)], 2))).turn(20, (0, 0, 1)); return bag(left.move(-.05, -.36, 0), right.move(-.02, .36, 0))
release("goods_sack", "market", "Burlap sacks", paint, build, ((32, 14), (205, 12)))
