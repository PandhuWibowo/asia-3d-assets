"""Furniture, floors, and rooms. Same coordinates as scenery.py: x = right, y = back, z = up; fronts face -Y."""
from shops import *
PLAIN.update({
    "laminate_oak": ("#b48a5e", 0, .45, {}), "laminate_white": ("#e6e5e0", 0, .4, {}), "powder_black": ("#1d1e20", .3, .5, {}), "powder_grey": ("#b9bcbe", .2, .45, {}), "chrome_leg": ("#cfd2d5", 1, .18, {}), "aluminium": ("#b4b7ba", 1, .35, {}),
    "plastic_red": ("#b3201f", 0, .38, {}), "plastic_blue": ("#2057a5", 0, .38, {}), "plastic_black": ("#17181a", 0, .5, {}), "plastic_grey": ("#7d8084", 0, .5, {}), "key_cap": ("#2b2d30", 0, .55, {}),
    "seat_fabric": ("#32465a", 0, .92, {}), "mesh_black": ("#202225", 0, .85, {}), "mirror_glass": ("#e9edef", 1, .02, {}), "glass_clear": ("#dceae8", 0, .03, dict(alpha=.10)), "glass_frosted": ("#eef3f2", 0, .5, dict(alpha=.72)), "glass_edge": ("#5f9688", 0, .1, dict(alpha=.7)),
    "wall_paint": ("#e7e4dc", 0, .8, {}), "ceiling_white": ("#eceae5", 0, .9, {}), "skirting": ("#c9c5bb", 0, .6, {}), "lamp_panel": ("#fff6e6", 0, .4, dict(glow=4)), "paper": ("#f1efe8", 0, .85, {}), "folder_red": ("#a63a31", 0, .7, {}), "folder_blue": ("#2f5f93", 0, .7, {}), "folder_green": ("#3d7a56", 0, .7, {}), "pot_clay": ("#a65f3f", 0, .8, {}), "soil": ("#33261c", 0, 1, {}),
    "phone_frame": ("#8f949a", 1, .25, {}), "phone_back": ("#26394a", .1, .16, dict(coat=1)), "lens": ("#07090c", 0, .03, dict(coat=1)), "led_red": ("#ff3a2a", 0, .3, dict(glow=2)), "led_blue": ("#4aa8ff", 0, .3, dict(glow=2)), "phone_navy": ("#24324a", 0, .4, {}), "phone_key": ("#c9ced4", 0, .45, {}),
})
CYCLE = ((1, 2), (2, 0), (0, 1))
def rbox(m, mat, c, size, r=.01, detail=0, along="z", seg=3, sub=0, warp=None):
    """Box with rounded edges. sub = extra cuts, needed when warp(points) bends it."""
    if m.level == 2 and warp is None: return m.box(mat, c, size, detail, along)
    h = np.array(size, float) / 2; r = min(r, h.min() * .98); n = max(1, seg - m.level); sub = sub >> m.level; o = r * np.tan(np.linspace(0, math.pi / 4, n + 1)); k = h - r; V, F, UV, NO = [], [], [], []; g = "xyz".index(along)
    for a in range(3):
        i, j = CYCLE[a]; ax = lambda q: np.r_[-(k[q] + o[::-1]), np.linspace(-k[q], k[q], (sub if k[q] > .05 else 0) + 2)[1:-1], k[q] + o]; A, B = ax(i), ax(j)
        for s in (-1, 1):
            p = np.zeros((len(A), len(B), 3)); p[..., a] = s * h[a]; p[..., i] = A[:, None]; p[..., j] = B[None]; q = np.clip(p, -k, k); d = p - q; d /= np.linalg.norm(d, axis=2, keepdims=True); p = (q + d * r).reshape(-1, 3); b = sum(map(len, V)); w = len(B); v = g if g != a else j; u = i if v == j else j
            V.append(p); NO.append(d.reshape(-1, 3)); UV.append(p[:, [u, v]] + np.array(c)[[u, v]])
            for x in range(len(A) - 1):
                for y in range(w - 1): f = (b + x * w + y, b + (x + 1) * w + y, b + (x + 1) * w + y + 1, b + x * w + y + 1); F.append(f if s > 0 else f[::-1])
    V, NO, UV = map(np.concatenate, (V, NO, UV))
    if warp:
        t = np.cross(NO, np.where(np.abs(NO[:, 2:]) < .8, [[0, 0, 1.]], [[1., 0, 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); e = 1e-4; W = warp(V); n1 = np.cross(warp(V + t * e) - W, warp(V + np.cross(NO, t) * e) - W); NO = n1 / np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12); V = W
    m.mesh(mat, V + np.array(c), F, UV, detail, NO, True)
def rbar(m, mat, a, b, w, h=None, r=.006, detail=0):
    """Rounded bar from a to b."""
    a, b = Vector(a), Vector(b); d = b - a; old = m.M; m.M = old @ Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); rbox(m, mat, (0, 0, 0), (w, h or w, d.length), r, detail, seg=2); m.M = old
def sheet(m, mat, f, nu, nv, thick=.004, detail=0):
    """Thin moulded sheet over f(u, v) -> (x, y, z); the front looks along du x dv."""
    nu, nv = max(1, nu >> m.level), max(1, nv >> m.level); U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); U, W = U.ravel(), W.ravel(); g = lambda u, v: np.stack(np.broadcast_arrays(*f(u, v)), -1).astype(float); e = 1e-4; p = g(U, W); n = np.cross(g(U + e, W) - g(U - e, W), g(U, W + e) - g(U, W - e)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-14); k = nv + 1
    F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nu) for j in range(nv)]; uv = np.c_[U, W]; back = p - n * thick; m.mesh(mat, p, F, uv, detail, n, True); m.mesh(mat, back, [q[::-1] for q in F], uv, detail, -n, True)
    rim = [i * k for i in range(nu)] + [nu * k + j for j in range(nv)] + [i * k + nv for i in range(nu, 0, -1)] + [j for j in range(nv, 0, -1)]
    V = np.concatenate([[back[a], back[b], p[b], p[a]] for a, b in zip(rim, rim[1:] + rim[:1])]); m.mesh(mat, V, [tuple(range(i, i + 4)) for i in range(0, len(V), 4)], np.zeros((len(V), 2)), max(detail, 1))
def loft(m, mat, rings, detail=0, caps=True):
    """Flat-shaded skin through outlines with equal point counts, counter-clockwise from above, listed upwards."""
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); m.quad(mat, a[i], a[j], b[j], b[i], detail)
    if caps:
        for q in (rings[0][::-1], rings[-1]): m.mesh(mat, q, [range(len(q))], [(p[0], p[1]) for p in q], detail)

# ---------- Painted surfaces with relief ----------
def clouds(size, power, seed, stretch=(1, 1)):
    """Smooth noise that tiles, scaled to -1..1; stretch = (rows, columns)."""
    r = np.random.default_rng(seed); y, x = np.meshgrid(np.fft.fftfreq(size) * stretch[0], np.fft.fftfreq(size) * stretch[1], indexing="ij"); f = np.hypot(x, y); f[0, 0] = 1; q = np.fft.ifft2(np.fft.fft2(r.standard_normal((size, size))) / f ** power).real; q -= q.mean(); return (q / (np.abs(q).max() + 1e-9)).astype(np.float32)
def painted(name, metres, rgb, height, rough, depth, alpha=None):
    """Material from arrays: colour, relief (metres x depth), and roughness; one repeat covers `metres`."""
    if bpy.data.materials.get(name): return
    size = len(rgb); SURFACES[name] = (None, metres, "#ffffff", {}); m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; k = depth * size / metres
    gx, gy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * k / 2, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * k / 2; n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); o = np.ones((size, size, 3), np.float32); o[..., 1] = rough; o[..., 2] = 0
    C, R, H = (N.nodes.new("ShaderNodeTexImage") for _ in range(3)); C.image, R.image, H.image = picture(name + "_color", rgb), picture(name + "_arm", o, data=True), picture(name + "_normal", n * .5 + .5, data=True); s, q = N.nodes.new("ShaderNodeSeparateColor"), N.nodes.new("ShaderNodeNormalMap")
    for a, c in ((C.outputs[0], b.inputs["Base Color"]), (R.outputs[0], s.inputs[0]), (s.outputs[1], b.inputs["Roughness"]), (s.outputs[2], b.inputs["Metallic"]), (H.outputs[0], q.inputs[1]), (q.outputs[0], b.inputs["Normal"])): N.links.new(a, c)
    if alpha: b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
def hexa(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def grid(size, rows, cols, joint, shift=0.0):
    """Row and column of every pixel, and how far it is from the nearest joint (0 in the joint, 1 on the tile)."""
    y, x = np.mgrid[0:size, 0:size]; h, w = size / rows, size / cols; r = (y / h).astype(int) % rows; x2 = (x + (r % 2) * shift * w) % size; c = (x2 / w).astype(int) % cols; d = np.minimum(np.minimum(y % h, h - y % h), np.minimum(x2 % w, w - x2 % w)); return r, c, np.clip(d / joint, 0, 1)
def paint_ceramic():
    s = 1024; r, c, d = grid(s, 2, 2, 5); R = np.random.default_rng(4); tone = R.uniform(.97, 1.02, (2, 2))[r, c]; v = clouds(s, 1.7, 8); vein = np.exp(-np.abs(clouds(s, 1.6, 21)) * 26) * .10; k = (tone + v * .05 - vein)[..., None] * hexa("#e4ddcf"); on = (d > .6)[..., None]; painted("ceramic", 1.2, np.where(on, k, hexa("#7b7468") * (1 + .1 * v[..., None])), d, np.where(d > .7, .14 + .05 * np.abs(v), .8), .0015)
def paint_parquet():
    s = 1024; r, _, _ = grid(s, 14, 1, 2); R = np.random.default_rng(2); y, x = np.mgrid[0:s, 0:s]; off = R.integers(0, s, 14)[r]; x2 = (x + off) % s; e = np.minimum(x2, s - x2); h = s / 14; dy = np.minimum(y % h, h - y % h); d = np.clip(np.minimum(dy, e) / 2.2, 0, 1); g = clouds(s, 1.15, 5, (1, 14)); fine = clouds(s, .55, 6, (1, 30)); roll = R.integers(0, s, 14)
    g = g[y, (x + roll[r]) % s]; g = g - np.array([g[r == i].mean() for i in range(14)])[r]; tone = R.uniform(.80, 1.16, 14)[r]; k = (tone * (1 + .55 * g + .20 * fine))[..., None] * hexa("#a5713f") * np.array([1, 1, 1]); painted("parquet", 1.96, k * (.35 + .65 * d[..., None]), d + fine * .05, .38 + .14 * np.abs(g) + (1 - d) * .3, .0018)
def paint_pattern():
    """Cement tiles with a flower-and-lattice motif drawn for this pack; four 20 cm tiles make one figure."""
    s = 1024; y, x = np.mgrid[0:s, 0:s] / s; X, Y = np.abs(x - .5) * 2, np.abs(y - .5) * 2; rad = np.hypot(X, Y); a = np.arctan2(Y, X); cream, red, green, gold = map(hexa, ("#dccfb0", "#7f2f27", "#3d5a4c", "#bd8a37")); k = np.ones((s, s, 3)) * cream
    def lay(on, c): k[on] = c
    lay(np.abs(X + Y - 1) < .10, green); lay(np.abs(X + Y - 1) < .035, cream); petal = .50 * np.abs(np.cos(2 * a)) ** .55 + .06; lay(rad < petal, red); lay(rad < petal * .72, gold); lay(rad < petal * .45, cream); lay(rad < .11, green); c = np.hypot(1 - X, 1 - Y); b = np.arctan2(1 - Y, 1 - X); q = .40 * np.abs(np.sin(2 * b)) ** .7 + .05; lay(c < q, green); lay(c < q * .62, gold); lay(c < .09, red); e = np.hypot(1 - X, Y), np.hypot(X, 1 - Y); [lay((t < .15) & (t > .085), red) for t in e]
    _, _, d = grid(s, 2, 2, 2.5); r, c_, _ = grid(s, 2, 2, 2); v = clouds(s, 1.4, 12); f = clouds(s, .5, 13); k = k * (1 + .10 * v + .07 * f)[..., None] * np.array([[1, .95], [.96, 1.02]])[r, c_][..., None]; painted("cement_tile", .4, np.where((d > .6)[..., None], k, hexa("#8b8273")), d + f * .05, .42 + .1 * np.abs(v), .0007)
def paint_terrazzo():
    s = 1024; R = np.random.default_rng(6); k = np.ones((s, s, 3)) * hexa("#cfcac0") * (1 + .05 * clouds(s, 1.2, 3))[..., None]; C = [hexa(c) for c in ("#8b8880", "#efeae0", "#5f5b55", "#b88d6a", "#9a5b46", "#e0d2b8")]; Y, X = np.mgrid[-22:23, -22:23]
    for i in range(3600):
        size = R.uniform(2.2, 5) if i < 2400 else R.uniform(5, 15); a = np.sort(R.uniform(0, 2 * np.pi, 6)); on = np.ones(X.shape, bool)
        for t in np.linspace(0, 2 * np.pi, 6)[:-1] + R.uniform(-.4, .4, 5): on &= X * np.cos(t) + Y * np.sin(t) < size * R.uniform(.55, 1)
        cx, cy = R.integers(0, s, 2); k[(Y[on] + cy) % s, (X[on] + cx) % s] = C[R.integers(len(C))] * R.uniform(.88, 1.08)
    painted("terrazzo", 1.0, k, clouds(s, .8, 9) * .1, .2 + .06 * np.abs(clouds(s, 1.2, 10)), .0006)
def paint_carpet():
    s = 1024; r, c, d = grid(s, 2, 2, 2); y, x = np.mgrid[0:s, 0:s]; turn = (r + c) % 2; f = clouds(s, .15, 1); a, b = clouds(s, .5, 2, (8, 1)), clouds(s, .5, 3, (1, 8)); w = np.where(turn, a, b); loop = np.sin(np.where(turn, x, y) * 2 * np.pi / 8); k = (1 + .30 * w + .22 * f + .10 * loop)[..., None] * np.where((turn == 1)[..., None], hexa("#74777b"), hexa("#686b6f")); stripe = (np.where(turn, x, y) % 256 < 10)[..., None]; k = np.where(stripe, k * np.array([.95, 1.18, 1.32]), k); painted("carpet", 1.0, k * (.8 + .2 * d[..., None]), loop * .5 + f * .6 + d, np.full((s, s), .95, np.float32), .0016)
def paint_water(name="water_ripples", metres=5, colour="#46523f", alpha=.86, depth=.05):
    s = 1024; h = clouds(s, 2.1, 31) * .8 + clouds(s, 1.7, 32) * .25; painted(name, metres, np.ones((s, s, 3)) * hexa(colour) * (1 + .12 * clouds(s, 2, 33))[..., None], h, np.full((s, s), .05, np.float32), depth, alpha)
def floor_slab(m, mat, w=3.0, d=3.0, t=.02, base="concrete"):
    m.box(mat, (0, 0, -t / 2 + t), (w, d, t), skip="xXyYz"); m.box(base, (0, 0, t / 2), (w, d, t), skip="Zz")

# ---------- Furniture ----------
def wooden_table(m, w=1.4, d=.8, h=.75):
    n = 5
    for i in range(n): rbox(m, "planks_warm", (0, -d / 2 + d * (i + .5) / n, h - .018), (w, d / n - .003, .036), .006, along="x", seg=2)
    for s in (-1, 1): rbar(m, "timber", (s * (w / 2 - .1), -d / 2 + .09, h - .078), (s * (w / 2 - .1), d / 2 - .09, h - .078), .025, .09); rbar(m, "timber", (-w / 2 + .1, s * (d / 2 - .09), h - .078), (w / 2 - .1, s * (d / 2 - .09), h - .078), .025, .09)
    for x in (-1, 1):
        for y in (-1, 1): rbar(m, "timber", (x * (w / 2 - .08), y * (d / 2 - .07), 0), (x * (w / 2 - .08), y * (d / 2 - .07), h - .036), .062, r=.008)
    for s in (-1, 1): rbar(m, "timber", (s * (w / 2 - .08), -d / 2 + .09, .16), (s * (w / 2 - .08), d / 2 - .09, .16), .03, .045, detail=1)
    rbar(m, "timber", (-w / 2 + .1, 0, .16), (w / 2 - .1, 0, .16), .045, .03, detail=1)
def wooden_chair(m):
    W, D, H = .42, .42, .45
    for i in range(4): rbox(m, "planks_warm", (0, -D / 2 + D * (i + .5) / 4, H - .012), (W, D / 4 - .004, .024), .005, along="x", seg=2)
    for s in (-1, 1):
        rbar(m, "timber", (s * .185, -.18, 0), (s * .185, -.18, H - .024), .04, r=.006); rbar(m, "timber", (s * .185, .20, 0), (s * .185, .19, H), .04, r=.006); rbar(m, "timber", (s * .185, .19, H - .01), (s * .185, .265, .92), .04, .032)
        rbar(m, "timber", (s * .185, -.17, H - .044), (s * .185, .18, H - .044), .022, .05); rbar(m, "timber", (s * .185, -.17, .2), (s * .185, .19, .2), .02, .03, detail=1)
    for y, z in ((-.18, H - .044), (.19, H - .044), (.0, .2)): rbar(m, "timber", (-.18, y, z), (.18, y, z), .022, .045 if z > .3 else .03, detail=0 if z > .3 else 1)
    for z, h in ((.88, .075), (.70, .05), (.56, .05)): rbar(m, "timber", (-.18, .19 + (z - H) * .16, z), (.18, .19 + (z - H) * .16, z), .02, h)
def plastic_chair(m, mat="plastic_red"):
    """Moulded one-piece chair, seen at every food stall."""
    def seat(u, v): x = (u - .5) * (.43 - .03 * v); lip = np.clip(.10 - v, 0, 1) / .10; return x, -.215 + .42 * v - .008 * lip, .435 - .014 * np.sin(np.pi * u) * np.sin(np.pi * np.clip(v, 0, 1)) - .024 * lip ** 2 - .012 * np.abs(2 * u - 1) ** 8
    sheet(m, mat, seat, 16, 14, .005); wide = lambda z: .395 + .05 * np.sin((z - .43) * 5); at = lambda u, z: ((u - .5) * wide(z), .200 + (z - .43) * .24 - .055 * (2 * u - 1) ** 2 * (z - .40) * 2.2, z)
    sheet(m, mat, lambda u, v: at(u, .43 + .08 * v), 16, 3, .006); sheet(m, mat, lambda u, v: at(u, .74 + v * (.085 + .035 * np.cos((u - .5) * np.pi))), 16, 5, .006)
    for a, b in ((0, .13), (.21, .33), (.42, .58), (.67, .79), (.87, 1)): sheet(m, mat, lambda u, v, a=a, b=b: at(a + (b - a) * u, .51 + .23 * v), 3, 5, .005)
    for s in (-1, 1): sheet(m, mat, lambda u, v, s=s: (np.full_like(u * v, s * .205), (-.2 + .4 * u) * s, .372 + .055 * v), 8, 2, .004)
    sheet(m, mat, lambda u, v: (-.2 + .4 * u, np.full_like(u * v, -.212), .372 + .05 * v), 8, 2, .004); sheet(m, mat, lambda u, v: (.19 - .38 * u, np.full_like(u * v, .197), .372 + .06 * v), 8, 2, .004)
    for x in (-1, 1):
        for y in (-1, 1):
            rings = []
            for z, a, q in ((0, .034, 1), (.2, .042, .55), (.40, .062, 0)):
                X, Y = x * (.208 + .026 * q), y * (.205 + .022 * q) + (0 if y < 0 else .012 * q); t = .006; L = [(0, 0), (-a, 0), (-a, -t), (-t, -t), (-t, -a), (0, -a)]; L = [(X + x * p, Y + y * r, z) for p, r in L]; rings.append(L[::-1] if x * y > 0 else L)
            rings = [r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0 else r[::-1] for r in rings]; loft(m, mat, rings)
def round_square(t, s, r):
    """Point at t (0..1) on a square with half size s and corner radius r."""
    t = np.asarray(t) % 1 * 4; k = np.floor(t).astype(int) % 4; f = t - np.floor(t); a, b = 2 * (s - r), r * np.pi / 2; q = f * (a + b); arc = np.clip((q - a) / b, 0, 1) * np.pi / 2; X = np.where(q < a, s, s - r + r * np.cos(arc)); Y = np.where(q < a, -(s - r) + q, s - r + r * np.sin(arc)); c, d = np.array([1, 0, -1, 0])[k], np.array([0, 1, 0, -1])[k]; return X * c - Y * d, X * d + Y * c
def plastic_stool(m, mat="plastic_blue"):
    H = .46; half = lambda z: .185 - .045 * z / H
    def top(u, v): a = 2 * np.pi * u - np.pi / 4; x, y = round_square(u, .142, .045); return (.018 * np.cos(a)) * (1 - v) + x * v, (.018 * np.sin(a)) * (1 - v) + y * v, H - .006 * np.sin(np.pi * np.clip(v, 0, 1)) - .010 * np.clip(v - .85, 0, 1) ** 2 / .0225 * .6
    sheet(m, mat, lambda u, v: top(-u, v), 48, 8, .005)
    def side(u, v): z = H - .008 - .10 * (1 - v); x, y = round_square(u, half(z), .045); return x, y, z
    sheet(m, mat, side, 48, 3, .004)
    for k in range(4):
        def leg(u, v, k=k): z = (H - .10) * v; w = .085 + .055 * np.clip(v, 0, 1) ** 2; x, y = round_square((k + .86 + (u - .5) * 2 * w) / 4, half(z), .045); return x, y, z
        sheet(m, mat, leg, 10, 4, .005)
    for z in (.14,):
        for k in range(4):
            with m.at(turn=90 * k): rbar(m, mat, (-half(z) + .02, -half(z) + .004, z), (half(z) - .02, -half(z) + .004, z), .006, .022, .002, 1)
def office_desk(m, w=1.4, d=.7, h=.74):
    rbox(m, "laminate_oak", (0, 0, h - .0125), (w, d, .025), .003, along="x"); rbox(m, "laminate_white", (0, d / 2 - .12, h - .22), (w - .16, .018, .36), .002)
    for s in (-1, 1):
        x = s * (w / 2 - .05); [rbar(m, "powder_black", (x, y, .02), (x, y, h - .025), .05, .03) for y in (-d / 2 + .06, d / 2 - .06)]; rbar(m, "powder_black", (x, -d / 2 + .04, .02), (x, d / 2 - .04, .02), .05, .03); rbar(m, "powder_black", (x, -d / 2 + .04, h - .04), (x, d / 2 - .04, h - .04), .05, .03, detail=1)
    with m.at(w / 2 - .30, .02):
        rbox(m, "laminate_white", (0, 0, .33), (.4, .52, .56), .004)
        for z, q in ((.52, .15), (.36, .15), (.165, .22)): rbox(m, "laminate_white", (0, -.268, z), (.392, .018, q - .006), .003, 1); rbox(m, "aluminium", (0, -.285, z + q / 2 - .03), (.13, .014, .012), .004, 2)
    m.tube("plastic_black", [(-w / 2 + .18, d / 2 - .1, h - .026), (-w / 2 + .18, d / 2 - .1, h + .002)], .03, 20, 2)
def meeting_table(m, w=2.6, d=1.2, h=.74):
    rbox(m, "laminate_oak", (0, 0, h - .018), (w, d, .036), .008, along="x"); rbox(m, "powder_black", (0, 0, h - .001), (.42, .14, .006), .002, 1); [m.box("plastic_grey", (x, 0, h + .003), (.08, .09, .003), 2) for x in (-.13, 0, .13)]
    for s in (-1, 1):
        x = s * (w / 2 - .45); rbar(m, "powder_black", (x, -.42, h - .055), (x, .42, h - .055), .08, .04); rbar(m, "powder_black", (x, -.40, .02), (x, .40, .02), .08, .04); [rbar(m, "powder_black", (x, y * .40, .02), (x, y * .22, h - .05), .08, .035) for y in (-1, 1)]
    rbar(m, "powder_black", (-w / 2 + .45, 0, h - .055), (w / 2 - .45, 0, h - .055), .06, .03)
def office_chair(m, seat="seat_fabric"):
    for i in range(5):
        with m.at(turn=72 * i + 18):
            rbar(m, "powder_black", (.02, 0, .105), (.29, 0, .075), .045, .03, .01)
            with m.at(.30, 0, 0, turn=35): m.tube("plastic_black", [(0, 0, .085), (0, 0, .05)], .011, 8, 1); [m.tube("plastic_grey", [(-.012, y - .011, .03), (-.012, y + .011, .03)], .03, 18) for y in (-.016, .016)]; rbox(m, "plastic_black", (-.006, 0, .052), (.05, .056, .022), .009, 1)
    m.lathe("powder_black", [(.05, .085), (.05, .125), (.032, .14), (.032, .27), (.028, .275)], 24); m.tube("chrome_leg", [(0, 0, .27), (0, 0, .40)], .016, 16); rbox(m, "plastic_black", (0, 0, .405), (.24, .30, .035), .012, 1); rbar(m, "plastic_black", (.12, .02, .40), (.25, .02, .395), .016, .01, .004, 2)
    def dish(p): q = p.copy(); q[:, 2] += .35 * p[:, 0] ** 2 - np.clip(-p[:, 1] - .16, 0, 1) ** 2 * 5; return q
    rbox(m, seat, (0, -.01, .465), (.50, .49, .08), .034, sub=6, warp=dish)
    def curve(p): q = p.copy(); z = p[:, 2]; q[:, 1] += -.9 * p[:, 0] ** 2 + .16 * z + .05 * np.cos((z + .1) * 7); return q
    rbox(m, "mesh_black", (0, .235, .82), (.45, .022, .56), .010, sub=8, warp=curve); [rbox(m, "plastic_black", (x, .238, .82), (.028, .034, .58), .012, 0, sub=8, warp=lambda p, x=x: curve(p + [x, 0, 0]) - [x, 0, 0]) for x in (-.225, .225)]; [rbox(m, "plastic_black", (0, .238, .82 + z), (.45, .034, .028), .012, 0, sub=8, warp=lambda p, z=z: curve(p + [0, 0, z]) - [0, 0, z]) for z in (-.28, .28)]
    m.tube("plastic_black", [(0, .10, .40), (0, .24, .41), (0, .30, .50), (0, .285, .64), (0, .285, .76)], [.024, .026, .026, .022, .016], 12); rbox(m, seat, (0, .222, .69), (.36, .03, .12), .014, 1, sub=6, warp=lambda p: curve(p + [0, 0, -.13]) - [0, 0, -.13])
    for s in (-1, 1): m.tube("plastic_black", [(s * .14, .0, .405), (s * .275, .0, .41), (s * .292, .0, .46), (s * .292, .01, .64)], .014, 10); rbox(m, "plastic_black", (s * .285, -.02, .655), (.075, .25, .028), .012)
def filing_cabinet(m, n=4):
    h = .06 + n * .315; rbox(m, "powder_grey", (0, 0, h / 2), (.46, .60, h), .006)
    for i in range(n): z = .05 + .315 * (i + .5); rbox(m, "powder_grey", (0, -.308, z), (.44, .022, .303), .005); rbox(m, "aluminium", (0, -.332, z + .06), (.15, .026, .016), .006, 1); m.box("powder_black", (0, -.3195, z + .06), (.16, .004, .034), 1); m.box("paper", (0, -.320, z + .012), (.075, .003, .032), 2)
    m.tube("chrome_leg", [(.18, -.318, h - .045), (.18, -.326, h - .045)], .009, 12, 2)
def screen_art():
    """Invented spreadsheet on a desktop screen."""
    c = Canvas(960, 540, "#f4f5f6"); c.rect(0, 500, 960, 540, "#1f6b4c"); c.text("Laporan Penjualan Pasar", 190, 520, 17, "#ffffff"); c.rect(0, 462, 960, 500, "#e3e7e6"); [c.rect(20 + i * 44, 472, 48 + i * 44, 490, "#9fb0ab") for i in range(11)]; r = np.random.default_rng(3)
    for i in range(18): c.rect(0, 440 - i * 24, 560, 441 - i * 24, "#cfd5d4"); [c.rect(16 + j * 92, 446 - i * 24, 16 + j * 92 + (60 if j == 0 else r.uniform(24, 62)), 455 - i * 24, "#5b6468" if i else "#1f6b4c") for j in range(6)] if i < 17 else None
    [c.rect(6 + j * 92, 20, 7 + j * 92, 462, "#cfd5d4") for j in range(7)]; c.rect(590, 250, 940, 445, "#ffffff"); [c.rect(615 + i * 40, 265, 641 + i * 40, 265 + h, "#2f8f68" if i % 2 else "#e2a23b") for i, h in enumerate((60, 84, 72, 110, 96, 140, 128, 160))]; c.rect(590, 40, 940, 230, "#ffffff"); c.line([(610, 70), (660, 110), (715, 95), (770, 150), (830, 135), (915, 205)], 5, "#c2453a"); c.rect(0, 0, 960, 16, "#1b2126"); return c
FOLIAGE["screen_sheet"] = (lambda: screen_art().done(), "#ffffff", None, .2)
def lit(name, strength):
    """Let a picture material glow, for screens and displays."""
    m = surface(name); N = m.node_tree; b = N.nodes["Principled BSDF"]
    if not b.inputs["Emission Color"].links: N.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
def desktop_computer(m):
    lit("screen_sheet", .5); rbox(m, "plastic_black", (0, .10, .36), (.62, .028, .365), .008); rbox(m, "plastic_black", (0, .122, .35), (.34, .03, .22), .012, 1); board(m, "screen_sheet", 0, .366, .596, .335, .0855); m.box("plastic_grey", (0, .0853, .187), (.03, .002, .006), 2); rbar(m, "plastic_black", (0, .13, .01), (0, .135, .34), .06, .02); rbox(m, "plastic_black", (0, .11, .006), (.24, .19, .012), .005)
    rbox(m, "plastic_black", (-.04, -.14, .010), (.43, .135, .018), .006)
    for r, n in enumerate((14, 14, 13, 12)):
        w = .405 / n; [m.box("key_cap", (-.2425 + w * (i + .5), -.092 - r * .0235, .0215), (w - .003, .0195, .006), 2, skip="z") for i in range(n)]
    [m.box("key_cap", (-.2425 + x + w / 2, -.092 - 4 * .0235, .0215), (w - .003, .0195, .006), 2, skip="z") for x, w in ((0, .035), (.035, .035), (.07, .035), (.105, .16), (.265, .035), (.30, .035), (.335, .035), (.37, .035))]
    def mouse(p): q = p.copy(); q[:, 2] -= 3.2 * p[:, 1] ** 2 * (p[:, 2] > 0); return q
    rbox(m, "plastic_black", (.255, -.14, .017), (.062, .108, .032), .015, 0, sub=4, warp=mouse); rbox(m, "plastic_grey", (.255, -.172, .032), (.007, .018, .008), .003, 2)
def standing_mirror(m, w=.6, h=1.65):
    with m.at(0, 0, .02, tilt=-6):
        rbox(m, "timber", (-w / 2 + .025, 0, h / 2), (.05, .032, h), .007); rbox(m, "timber", (w / 2 - .025, 0, h / 2), (.05, .032, h), .007); [rbox(m, "timber", (0, 0, z), (w - .1, .032, .05), .007, along="x") for z in (.025, h - .025)]; board(m, "mirror_glass", 0, h / 2, w - .1, h - .1, -.006); m.quad("planks_warm", (w / 2 - .05, .01, .05), (-w / 2 + .05, .01, .05), (-w / 2 + .05, .01, h - .05), (w / 2 - .05, .01, h - .05))
    [rbar(m, "timber", (s * .2, .16, h * .8), (s * .24, .56, 0), .03, .022) for s in (-1, 1)]; rbar(m, "timber", (-.225, .40, h * .32), (.225, .40, h * .32), .03, .018, detail=1)
def glass_panel(m, w=1.2, h=2.6, door=False):
    """Office partition; copies fit side by side."""
    t = .05; [m.box("aluminium", (s * (w / 2 - .0125), 0, h / 2), (.025, t, h)) for s in (-1, 1)]; m.box("aluminium", (0, 0, h - .02), (w - .05, t, .04), along="x"); top = 2.15 if door else h - .04
    if door: m.box("aluminium", (0, 0, 2.17), (w - .05, t, .04), along="x")
    else: m.box("aluminium", (0, 0, .03), (w - .05, t, .06), along="x")
    z0 = .012 if door else .06; W = w - .05 - (.012 if door else 0); pane = lambda mat, a, b: m.box(mat, (0, 0, (a + b) / 2), (W, .010, b - a), skip="zZ"); pane("glass_clear", z0, .92); pane("glass_frosted", .92, 1.12); pane("glass_clear", 1.12, 1.18); pane("glass_frosted", 1.18, 1.30); pane("glass_clear", 1.30, top)
    if door: m.box("glass_clear", (0, 0, (2.19 + h - .04) / 2), (W, .01, h - .04 - 2.19), skip="zZ"); [m.tube("chrome_leg", [(w / 2 - .12, y * .045, .80), (w / 2 - .12, y * .045, 1.35)], .013, 14) for y in (-1, 1)]; [m.tube("chrome_leg", [(w / 2 - .12, -.045, z), (w / 2 - .12, .045, z)], .008, 10, 1) for z in (.88, 1.27)]; [rbox(m, "chrome_leg", (-w / 2 + .09, 0, z), (.12, .034, .05), .006, 1) for z in (.045, 2.12)]
def water_dispenser(m):
    rbox(m, "white_plastic", (0, 0, .46), (.31, .33, .92), .022); rbox(m, "plastic_grey", (0, -.150, .70), (.25, .05, .30), .012, 1); m.box("plastic_black", (0, -.1765, .70), (.21, .002, .24), 1)
    for x, c in ((-.055, "plastic_red"), (.055, "plastic_blue")): m.tube("white_plastic", [(x, -.17, .775), (x, -.20, .775), (x, -.205, .745)], .011, 10, 1); rbox(m, c, (x, -.205, .79), (.032, .028, .012), .004, 1)
    rbox(m, "plastic_grey", (0, -.20, .575), (.22, .09, .016), .005, 1); [m.box("plastic_black", (0, -.23 + i * .013, .5845), (.19, .005, .003), 2) for i in range(6)]; m.box("led_red", (-.03, -.166, .875), (.008, .003, .008), 2); m.box("led_blue", (.03, -.166, .875), (.008, .003, .008), 2); m.lathe("white_plastic", [(.12, .92), (.12, .945), (.075, .95)], 28); g = m.at(0, 0, .925 + .50, tilt=180); g.__enter__(); water_gallon(m); g.__exit__(None, None, None)
def pot_plant(m, h=1.1):
    m.lathe("pot_clay", [(.11, 0), (.15, .28), (.165, .28), (.165, .32), (.145, .32), (.14, .28), (0, .28)], 24); m.lathe("soil", [(.14, .285), (0, .29)], 16); r = np.random.default_rng(4)
    V, F, UV, NO = [], [], [], []
    for i in range((22, 14, 8)[m.level]):
        a = i * 2.4 + r.uniform(-.2, .2); t = r.uniform(.25, .9); L = h * r.uniform(.55, .85); n = 6; b = len(V); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0])
        for k in range(n + 1): u = k / n; p = d * (.02 + L * t * u ** 1.4 * .62) + np.array([0, 0, .28 + L * (u - .42 * t * u * u)]); w = .045 * math.sin(math.pi * min(1, .12 + u * .88)) + .003; V += [p - s * w, p + s * w]; UV += [(0, u), (1, u)]; q = np.array([0, 0, .8]) + d * .4; NO += [q / np.linalg.norm(q)] * 2
        F += [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for k in range(n)]
    m.blades("leaf_palm", V, F, UV, NO)
