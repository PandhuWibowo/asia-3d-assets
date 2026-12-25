"""Rice in every stage, and water. Metres; z = 0 is the soil or the water line."""
from interior import *
FOLIAGE.update(rice_seedling=(lambda: rice_young(26, .016, (.40, .47, .17)), "#ffffff", .4, .6), rice_growing=(lambda: rice_young(64, .013, (.30, .38, .13)), "#ffffff", .4, .6), straw=(lambda: strip((.60, .52, .32), (.68, .60, .38), 3, 0), "#ffffff", None, .9), panicle=(lambda: panicle(), "#ffffff", .4, .7))
import scenery; scenery.TWO_LAYERS += ("rice_seedling", "rice_growing", "panicle")
def rice_young(n, w, colour):
    r = np.random.default_rng(12); L = []
    for i in range(n): x = .5 + r.normal(0, .035); a = np.pi / 2 + (x - .5) * 4 + r.normal(0, .17); l = r.uniform(.5, .93); l = min(l, .44 / max(1e-3, abs(math.cos(a)))); L.append((x, 0, a, l, w, np.array(colour) * r.uniform(.72, 1.25)))
    return paint_leaves(L, 512, tuple(np.array(colour) * .9))
def panicle():
    r = np.random.default_rng(3); L = []
    for i in range(9):
        x = .5 + (i - 4) * .055; L.append((x, 0, np.pi / 2 + (i - 4) * .07, .75, .010, np.array([.62, .52, .24])))
        for k in range(26): t = k / 25; L.append((x + (i - 4) * .055 * t + r.normal(0, .008), .42 + .5 * t, np.pi / 2 + r.normal(0, .5), .055, .012, np.array([.70, .55, .26]) * r.uniform(.8, 1.2)))
    return paint_leaves(L, 512, (.62, .5, .24))
def tufts(m, mat, spots, height, width, blades=(3, 2, 2)):
    r = m.rng; V, F, UV, NO = [], [], [], []; n = blades[m.level]
    for x, y, z in spots:
        a = r.uniform(0, 3.14); h = height * r.uniform(.85, 1.1); w = width * r.uniform(.85, 1.1)
        for k in range(n): t = a + k * math.pi / n; d = np.array([math.cos(t), math.sin(t), 0]) * w / 2; b = len(V); o = np.array([x, y, z]); V += [o - d, o + d, o + d + (0, 0, h), o - d + (0, 0, h)]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; F.append((b, b + 1, b + 2, b + 3)); NO += [(0, -.25, .97)] * 4
    m.blades(mat, V, F, UV, NO)
def rows(m, w, d, step, jitter=.012, z=0):
    r = m.rng; nx, ny = round(w / step), round(d / step); return [((i + .5) / nx * w - w / 2 + r.normal(0, jitter), (j + .5) / ny * d - d / 2 + r.normal(0, jitter), z) for i in range(nx) for j in range(ny)]
def ground(m, mat, f, w, d, n, detail=0):
    """Height field z = f(x, y)."""
    sheet_ = np.linspace(0, 1, n + 1); X, Y = np.meshgrid((sheet_ - .5) * w, (sheet_ - .5) * d, indexing="ij"); X, Y = X.ravel(), Y.ravel(); e = .01; Z = f(X, Y); N = np.c_[-(f(X + e, Y) - f(X - e, Y)) / (2 * e), -(f(X, Y + e) - f(X, Y - e)) / (2 * e), np.ones_like(X)]; N /= np.linalg.norm(N, axis=1, keepdims=True); k = n + 1
    m.mesh(mat, np.c_[X, Y, Z], [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(n)], np.c_[X, Y], detail, N, True)
def skirt(m, w, d, f, z):
    """Sides that hide the edge when the ground around is uneven."""
    n = 12 >> m.level; C = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    for a, b in zip(C, C[1:] + C[:1]):
        P_ = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, n + 1)]
        for p, q in zip(P_, P_[1:]): m.quad("mud", (*p, z), (*q, z), (*q, float(f(*map(np.array, q)))), (*p, float(f(*map(np.array, p)))))
def water_sheet(m, mat, w, d, z=0): m.mesh(mat, [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)], [(0, 1, 2, 3)], [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)])
def wobble(x, y, s=1.0, seed=0): return np.sin(x * 1.7 * s + seed) * np.cos(y * 1.3 * s + seed * 2) * .5 + np.sin(x * 4.1 * s + y * 3.3 * s + seed) * .25 + np.sin(y * 7.3 * s - x * 5.1 * s) * .12
def paddy_field(m, W=6.0, D=6.0):
    """Flooded plot inside its earth bunds; copies tile when the bunds overlap."""
    paint_water("paddy_water", 4, "#6a6450", .70, .008); b = .42
    def f(x, y): q = np.minimum(W / 2 - np.abs(x), D / 2 - np.abs(y)); s = np.clip(1 - q / b, 0, 1); s = s * s * (3 - 2 * s); return -.10 + .30 * s + .018 * wobble(x, y, 1.6) * (.4 + s)
    skirt(m, W, D, f, -.35); n = (64, 32, 14)[m.level]; ground(m, "mud", f, W, D, n); water_sheet(m, "paddy_water", W - .3, D - .3, 0); S = rows(m, W - 1.2, D - 1.2, (.25, .30, .42)[m.level], .018, -.07); tufts(m, "rice_growing", S, .62, .60, (2, 2, 1)); r = m.rng; E = [(s * (W / 2 - r.uniform(.02, .22)), r.uniform(-D / 2, D / 2), .16) for s in (-1, 1) for _ in range((60, 30, 12)[m.level])]; E += [(y, x, z) for x, y, z in E]; tufts(m, "rice_seedling", E, .16, .22, (2, 1, 1))
def rice_sheaf(m):
    """Harvested stalks tied in a bundle and set upright."""
    r = np.random.default_rng(5); N = (110, 60, 26)[m.level]; V, F, UV, NO = [], [], [], []; T = []
    for i in range(N):
        a = i * 2.39996; q = math.sqrt((i + .5) / N); w = .0045 * (1, 1.4, 2.2)[m.level]; b0 = len(V); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); lean = r.uniform(.9, 1.1); K = ((.085, 0), (.048, .34), (.075, .56), (.15 * lean, .74 + r.uniform(-.04, .04)))
        for k, (rad, z) in enumerate(K): p = d * rad * q + np.array([0, 0, z]); V += [p - s * w, p + s * w]; UV += [(0, k / 3), (1, k / 3)]; NO += [tuple(d * .8 + np.array([0, 0, .5]))] * 2
        F += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(3)]; T.append((d, q, lean))
    m.blades("straw", V, F, UV, NO); V, F, UV, NO = [], [], [], []
    for i, (d, q, l) in enumerate(T[::(3, 3, 2)[m.level]]):
        s = np.array([-d[1], d[0], 0]); p = d * .085 * q + np.array([0, 0, .54]); u = np.array([0, 0, 1.]) + d * (.25 + .55 * q); u /= np.linalg.norm(u); w = .12; b0 = len(V)
        for k in range(4): t = k / 3; c = p + u * .40 * t + d * .10 * q * t * t - np.array([0, 0, .15 * q * t * t]); V += [c - s * w, c + s * w]; UV += [(0, t), (1, t)]; NO += [tuple(d * .7 + np.array([0, 0, .7]))] * 2
        F += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(3)]
    m.blades("panicle", V, F, UV, NO); [m.lathe("rope", [(.047, z - .008), (.056, z), (.047, z + .008)], 20) for z in (.33, .345, .36)]
PLAIN["rope"] = ("#a98a55", 0, .95, {})
def puddle(m, R=1.1):
    paint_water("puddle_water", 3, "#4a463d", .55, .004); n = (56, 32, 16)[m.level]; t = np.linspace(0, 2 * np.pi, n, endpoint=False); q = R * (1 + .16 * np.sin(2 * t + 1) + .10 * np.sin(3 * t + 2) + .05 * np.sin(7 * t)); V = np.c_[q * np.cos(t), .68 * q * np.sin(t), np.full(n, .006)]
    if m.level < 2 or True: m.mesh("puddle_water", V, [range(n)], V[:, :2])
    O = np.c_[V[:, 0] * 1.12, V[:, 1] * 1.14, np.full(n, .001)]; A = np.r_[O, V - (0, 0, .001)]; m.mesh("wet_mud", A, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], A[:, :2])
SURFACES["wet_mud"] = ("brown_mud_03", 2, "#8a7a68", {})
def pond(m, R=3.6):
    paint_water("pond_water", 5, "#46503a", .80, .02); w = 2 * R + 3
    shape = lambda x, y: np.hypot(x, y * 1.22) / (1 + .13 * np.sin(2 * np.arctan2(y, x) + .6) + .07 * np.sin(3 * np.arctan2(y, x)))
    def f(x, y): q = shape(x, y); s = np.clip((q - (R - .9)) / 1.3, 0, 1); s = s * s * (3 - 2 * s); far = np.clip((q - R - .1) / 1.2, 0, 1); edge = np.clip((w / 2 - np.maximum(np.abs(x), np.abs(y))) / .5, 0, 1); return -.75 + 1.0 * s - .23 * far * far + .02 * wobble(x, y) * edge
    skirt(m, w, w, f, -.9); ground(m, "mud", f, w, w, (56, 28, 14)[m.level]); n = (56, 32, 16)[m.level]; t = np.linspace(0, 2 * np.pi, n, endpoint=False); q = R * (1 + .13 * np.sin(2 * t + .6) + .07 * np.sin(3 * t)); x, y = q * np.cos(t), q * np.sin(t) / 1.22; m.mesh("pond_water", np.c_[x, y, np.zeros(n)], [range(n)], np.c_[x, y]); r = m.rng
    E = [(R * 1.06 * math.cos(a) * k, R * 1.06 * math.sin(a) / 1.22 * k, .10) for a, k in zip(r.uniform(0, 6.28, (150, 80, 34)[m.level]), r.uniform(.96, 1.16, 150))]; tufts(m, "rice_growing", [e for i, e in enumerate(E) if i % 3], .30, .34, (2, 2, 1))
    for i in range(9):  # lily pads
        a, k = i * 2.4, R * (.25 + .055 * i); p, z = (12, 9, 6)[m.level], r.uniform(.13, .22); T = np.linspace(.25, 2 * np.pi - .05, p); c = np.array([k * math.cos(a), k * math.sin(a) / 1.3, .012]); L = np.r_[[c], c + np.c_[z * np.cos(T + a), z * np.sin(T + a), np.zeros(p)]]; m.mesh("lily", L, [(0, j, j + 1) for j in range(1, p)], L[:, :2])
PLAIN["lily"] = ("#4d7a33", 0, .4, {})
def irrigation_canal(m, L=4.0, W=.8, H=.7):
    """Concrete channel, water flowing along x; copies join end to end."""
    paint_water("canal_water", 2, "#4b5b4c", .82, .02); t = .12; prof = [(-W / 2 - t, 0), (-W / 2 - t, H), (-W / 2, H), (-W / 2 + .12, .1), (W / 2 - .12, .1), (W / 2, H), (W / 2 + t, H), (W / 2 + t, 0)]
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]): m.quad("concrete", (L / 2, y0, z0), (-L / 2, y0, z0), (-L / 2, y1, z1), (L / 2, y1, z1))
    for s in (-1, 1): L_ = [(s * L / 2, y, z) for y, z in prof[:4] + prof[4:]]; [m.mesh("concrete", q if s < 0 else q[::-1], [(0, 1, 2, 3)], [(p[1], p[2]) for p in (q if s < 0 else q[::-1])]) for q in ((L_[0], L_[1], L_[2], L_[3]), (L_[4], L_[5], L_[6], L_[7]), (L_[0], L_[3], L_[4], L_[7]))]
    k = .42; w = W - .24 + (k - .1) / (H - .1) * .24; m.mesh("canal_water", [(-L / 2, -w / 2, k), (L / 2, -w / 2, k), (L / 2, w / 2, k), (-L / 2, w / 2, k)], [(0, 1, 2, 3)], [(-L / 2, -w / 2), (L / 2, -w / 2), (L / 2, w / 2), (-L / 2, w / 2)])
    [m.box("concrete", (x, 0, H - .05), (.1, W, .1), 1, along="y") for x in (-L / 4, L / 4)]
