"""Cloth that is sewn, filled, and left to gravity. Blender's cloth simulation drapes a flat pattern over what is inside, and the pictures are painted on the flat pattern, so the weave follows every fold.
The simulation works in Blender coordinates in metres: x = right, y = back, z = up; the front faces -Y. piece() and the like turn them into the design coordinates of solid.py. Texture coordinates are places on the pattern: u = around, v = up.
SEWN=folder keeps the simulated shapes there, so that a second run only paints."""
import time
from textiles import *
from ground import F32, Plan, hexa, lit, mix, skin, ss
from surfaces import dots, shaded, specks, tone
turn_back = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1)  # Blender coordinates -> s, x, z

# ---------------------------------------------------------------- simulation
def body(name, V, F): me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def hard(o, thick=.003, friction=12.): """Something the cloth cannot pass."""; o.modifiers.new("c", "COLLISION"); s = o.collision; s.thickness_outer, s.thickness_inner, s.cloth_friction, s.damping = thick, .05, friction, .6; return o
def barrel(a, b, h, power=2.6, n=72, m=40, seed=0, low=.012):
    """Loose goods that have settled in a sack: a rounded box, widest below the middle."""
    V = []
    for k in np.linspace(0, 1, m + 1):
        s = (1 - abs(2 * (k - .42)) ** 5 * .22) * (1 - max(0, (k - .86) / .14) ** 2 * .55) * (1 - max(0, (.06 - k) / .06) ** 2 * .10)
        for i in range(n): q = 2 * math.pi * i / n; c, d = math.cos(q), math.sin(q); f = (abs(c) ** power + abs(d) ** power) ** (-1 / power) * (1 + .022 * math.sin(3 * q + 4 * k + seed) + .018 * math.sin(2 * q - 5 * k + 2 * seed)); V.append((a * s * f * c, b * s * f * d, low + h * k))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; V += [(0, 0, low), (0, 0, low + h)]; return np.array(V), F + [((i + 1) % n, i, len(V) - 2) for i in range(n)] + [(m * n + i, m * n + (i + 1) % n, len(V) - 1) for i in range(n)]
def sleeve(C, H, a, b, nu, nv, fold=0., low=.004):
    """A tube of cloth, C around and H high, standing around a filling with the half axes a and b. Its lower end is sewn flat, so the corners stick out as ears; fold = how much of the upper end is turned over outside, one number or a function of the angle."""
    u, s = (x.ravel() for x in np.meshgrid(np.arange(nu) / nu, np.linspace(0, 1, nv + 1) * H)); q = 2 * np.pi * u; k = np.clip(s / .25, 0, 1); flat = np.where(u < .5, 1 - 4 * u, 4 * u - 3) * C / 4 * .98; X, Y, z = flat * (1 - k) + a * np.cos(q) * k, .012 * np.sin(q) * (1 - k) + b * np.sin(q) * k, low + .035 * k ** 3 + np.maximum(s - .25, 0)
    if fold: fold = fold(q) if callable(fold) else fold; over = np.maximum(s - (H - fold), 0); o = 1 + np.minimum(over / .02, 1) * .055; z = np.where(over > 0, low + .035 + H - fold - .25 - over + .012 * np.sin(np.minimum(over / .024, 1) * np.pi), z); X, Y = X * o, Y * o
    return np.stack([X, Y, z], 1), [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
def drape(name, V, F, solids, frames, pins=None, target=None, stiff=(18., 18., 6., .9), mass=.0012, quality=14, pressure=0., smooth=3):
    """Where the cloth lies in the end. pins move to `target` during the first part of the time; solids = [(points, faces, friction)]."""
    keep = os.environ.get("SEWN"); path = f"{keep}/{name}.npy" if keep else ""
    if path and os.path.exists(path): return np.load(path)
    t0 = time.time(); things = [hard(body("_solid", *q[:2]), friction=q[2]) for q in solids]; o = body("_cloth", V, F); m = o.modifiers.new("cloth", "CLOTH"); s, c = m.settings, m.collision_settings; s.quality, s.mass, s.air_damping, s.bending_damping = quality, mass, 2., .6; s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = stiff; s.tension_damping = s.compression_damping = s.shear_damping = 8.; c.collision_quality, c.distance_min, c.use_self_collision, c.self_distance_min, c.self_friction = 4, .003, True, .0022, 6.
    if pressure: s.use_pressure, s.uniform_pressure_force = True, pressure
    if pins is not None: g = o.vertex_groups.new(name="pin"); g.add([int(i) for i in pins], 1., "REPLACE"); s.vertex_group_mass, s.pin_stiffness = "pin", 1.
    if target is not None:
        o.shape_key_add(name="Basis"); k = o.shape_key_add(name="to"); k.data.foreach_set("co", np.asarray(target, np.float32).ravel())
        for value, at in ((0, 8), (1, int(frames * .6))): k.value = value; k.keyframe_insert("value", frame=at)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames; m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); sc.frame_set(1)
    for x in (*things, o): me = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me)
    near = [set() for _ in v]
    for f in F: [(near[a].add(b), near[b].add(a)) for a, b in zip(f, f[1:] + f[:1])]
    pad, free = np.array([[*n, *[i] * (4 - len(n))][:4] for i, n in enumerate(near)]), np.array([len(n) == 4 for n in near])[:, None]
    for k in (.5, -.53) * smooth: v = v + (v[pad].mean(1) - v) * k * free  # takes away what is as small as the mesh
    print("HERO", name, "draped", len(v), v.min(0).round(3), v.max(0).round(3), f"{time.time() - t0:.0f} s", flush=True)
    if path: os.makedirs(keep, exist_ok=True); np.save(path, v)
    return v

# ---------------------------------------------------------------- the shape
class Cloth:
    """A draped sleeve: rows of points from below to above, closed around. at(u, s) gives places on it, u = 0..1 around, s = metres from the lower seam along the cloth."""
    def __init__(c, P, nu, C, H): c.P, c.C, c.H = np.asarray(P, float).reshape(-1, nu, 3), C, H; c.N = c.normals(c.P)
    @staticmethod
    def normals(P): a, b = np.gradient(P, axis=0), np.roll(P, -1, 1) - np.roll(P, 1, 1); n = np.cross(b, a); return unit(n + 1e-12)
    def finer(c, k):
        """The points between the points, on a smooth surface; k = how many times as many."""
        nv, nu = c.P.shape[:2]; n, m = round(nu * k), round((nv - 1) * k) + 1; return c.sample(np.arange(n + 1) / n, np.linspace(0, c.H, m))
    def sample(c, u, s, of=None):
        A = c.P if of is None else of; nv, nu = A.shape[:2]; w = lambda t: (((-t + 2) * t - 1) * t / 2, ((3 * t - 5) * t * t + 2) / 2, ((-3 * t + 4) * t + 1) * t / 2, (t - 1) * t * t / 2); a = np.asarray(u, float) * nu; i = np.floor(a).astype(int); A = sum(A[:, (i + j - 1) % nu] * k[None, :, None] for j, k in enumerate(w(a - i))); b = np.asarray(s, float) / c.H * (nv - 1); i = np.clip(np.floor(b).astype(int), 0, nv - 2); return sum(A[np.clip(i + j - 1, 0, nv - 1)] * k[:, None, None] for j, k in enumerate(w(b - i)))
    def at(c, u, s, lift=0.): """One place, or as many as u and s have, `lift` metres above the cloth."""; u, s = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(s, float)); u, s = np.broadcast_arrays(u, s); return np.array([c.sample([a], [b])[0, 0] + lift * unit(c.sample([a], [b], c.N)[0, 0]) for a, b in zip(u, s)])
    def hollow(c, reach=5):
        """How deep every place lies compared to what is around it: 1 = in a fold, -1 = on a crest."""
        A = c.P.copy()
        for _ in range(reach): B = np.concatenate([A[:1], A, A[-1:]]); A = (np.roll(A, 1, 1) + np.roll(A, -1, 1) + B[:-2] + B[2:] + A) / 5
        return np.clip(((A - c.P) * c.N).sum(-1) / .006, -1, 1)
def surface(c, mat, k=1.6, t=.0012, inside=None, off=(0., 0.)):
    """The cloth as triangles: its outside, and from the height inside (metres along the cloth) on also its inside, with a rim between them."""
    P = c.finer(k); nv, nu = P.shape[:2]; N = np.concatenate([c.normals(P[:, :-1])] * 2, 1)[:, :nu]; u, s = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U = np.stack(np.meshgrid(u + off[0], s + off[1]), -1); place = lambda A, M, V, flip: grid(turn_back(A), V, mat, flip, N=turn_back(M)); out = [place(P + N * t / 2, N, U, False)]
    if inside is not None: j = int(inside / c.H * (nv - 1)); out.append(place(P[j:] - N[j:] * t / 2, N[j:], U[j:], True)); e = np.stack([P[-1] + N[-1] * t / 2, P[-1] - N[-1] * t / 2]); way = unit(P[-1] - P[-2]); out.append(Piece(np.concatenate([np.stack([e[0, :-1], e[0, 1:], e[1, 1:]], 1), np.stack([e[0, :-1], e[1, 1:], e[1, :-1]], 1)]) @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]), mat, U=np.concatenate([np.stack([U[-1, :-1], U[-1, 1:], U[-1, 1:]], 1), np.stack([U[-1, :-1], U[-1, 1:], U[-1, :-1]], 1)])))
    return upright(bag(*out))
def upright(p):
    """Triangles whose corners run the wrong way round for their normals are turned."""
    bad = (np.cross(p.P[:, 1] - p.P[:, 0], p.P[:, 2] - p.P[:, 0]) * p.N.sum(1)).sum(1) < 0; p.P[bad], p.N[bad], p.U[bad] = p.P[bad][:, ::-1], p.N[bad][:, ::-1], p.U[bad][:, ::-1]; return p
def fuzz(c, many, mat, seed=0, part=(0., None), side=1, long=(.004, .020), wide=.00015, t=.0012, parts=4):
    """Fibres that stand out of coarse cloth, for the hero: most rise in a bow and lie down again, some end in the air. Each is a narrow ribbon that ends in a point, turned any way round, so its material has to show both sides. part = between which heights along the cloth, side = -1 for its inside."""
    if LEVEL[0]: return []
    R = np.random.default_rng(seed); P = c.finer(4)[:, :-1]; N = c.normals(P) * side; nv, nu = P.shape[:2]; low, high = part[0], c.H if part[1] is None else part[1]; a, b = R.random(many) * nu, (low + (high - low) * R.random(many)) / c.H * (nv - 1.001); i, j = a.astype(int), b.astype(int); f, g = (a - i)[:, None], (b - j)[:, None]
    on = lambda A: (A[j, i] * (1 - f) + A[j, (i + 1) % nu] * f) * (1 - g) + (A[j + 1, i] * (1 - f) + A[j + 1, (i + 1) % nu] * f) * g
    p, n = on(P), unit(on(N)); free = (n[:, 2] > -.35) | (p[:, 2] > .05); p, n = p[free], n[free]; k = len(p); d = R.normal(size=(k, 3)); d = unit(d - n * (d * n).sum(1)[:, None]); x = np.cross(n, d); few = lambda lo, hi: R.uniform(lo, hi, (k, 1, 1)); L = few(0, 1) ** 2 * (long[1] - long[0]) + long[0]
    w = np.linspace(0, 1, parts)[None, :, None]; bow = np.sin(np.pi * w * few(.35, 1.02)) * few(.15, .60); curl = np.sin(TAU * (w * few(.3, .9) + few(0, 1))); at = p[:, None] + n[:, None] * (t / 2 - .0002) + (d[:, None] * w + n[:, None] * bow + x[:, None] * (curl - curl[:, :1]) * few(.03, .18)) * L; at[..., 2] = np.maximum(at[..., 2], .0004)
    way = unit(np.gradient(at, axis=1)); up = unit(n[:, None] - way * (way * n[:, None]).sum(-1, keepdims=True) + 1e-9); q = few(0, math.pi); by = np.cross(way, up); out = by * np.cos(q) + up * np.sin(q); face = np.cross(out, way); half = wide / 2 * few(.6, 1.5) * (1 - w ** 3); A, B = at + out * half, at - out * half
    tri = [(X[:, :-1], Y[:, u:parts - 1 + u], Z[:, 1:]) for X, Y, Z, u in ((B, A, A, 0), (B, A, B, 1))]; T = np.concatenate([np.stack([a_[:, :parts - 1 - e], b_[:, :parts - 1 - e], c_[:, :parts - 1 - e]], 2).reshape(-1, 3, 3) for e, (a_, b_, c_) in enumerate(tri)]); M = np.concatenate([np.stack([face[:, :parts - 1 - e], face[:, e:parts - 1], face[:, 1:parts - e]], 2).reshape(-1, 3, 3) for e in (0, 1)])
    return [upright(Piece(turn_back(T), mat, turn_back(M), np.zeros((len(T), 3, 2))))]
def grains(places, normals, mat, size=(.0068, .0022), seed=0, sink=.35, sides=6, tilt=.35):
    """Grains of rice or the like, lying as they fell. places in Blender coordinates."""
    R = np.random.default_rng(seed); n = len(places); L, W = size; x = np.array((-.5, -.34, 0., .34, .5)) * L; r = np.array((.0, .72, 1., .80, .0)) * W / 2; a = np.arange(sides) * TAU / sides; ring_ = np.stack([np.stack([np.full(sides, p), q * np.cos(a), q * np.sin(a) * .86], 1) for p, q in zip(x, r)]); T = []
    for i in range(4):
        for j in range(sides): k = (j + 1) % sides; p, q, r_, t = ring_[i, j], ring_[i, k], ring_[i + 1, k], ring_[i + 1, j]; T += [[p, q, r_]] * (i > 0) + [[p, r_, t]] * (i < 3)
    T = np.array(T); nor = unit(T * np.array([(W / L) ** 2 * 1.5, 1, 1.35])); N = unit(np.asarray(normals, float) + R.normal(0, tilt * .3, (n, 3))); g = R.normal(size=(n, 3)); A = unit(g - N * (g * N).sum(1)[:, None] + N * R.normal(0, tilt, n)[:, None]); B = unit(np.cross(N, A)); C_ = np.cross(A, B); M = np.stack([A, B, C_], 1); k = R.uniform(.84, 1.10, (n, 1, 1)); P = np.einsum("tki,nij->ntkj", T, M) * k[..., None] + (np.asarray(places) + N * W * (.5 - sink))[:, None, None]; O = np.einsum("tki,nij->ntkj", nor, M); U = np.broadcast_to(np.stack([T[..., 0] / L * .8 + .5, np.arctan2(T[..., 2], T[..., 1]) / TAU * .12], -1)[None], (n, len(T), 3, 2)) + np.stack([np.zeros(n), R.integers(0, 8, n) / 8 + 1 / 16], 1)[:, None, None]
    return upright(Piece(turn_back(P).reshape(-1, 3, 3), mat, turn_back(O).reshape(-1, 3, 3), U.reshape(-1, 3, 2)))
def twine(Q, r, mat, **k): """Yarn or rope along points in Blender coordinates."""; return strand(turn_back(np.asarray(Q, float)), r, mat, **k)
def repeated(p, size):
    """Texture coordinates for a picture that covers `size` metres and repeats; parts without any get them from the side they face."""
    q = p.copy(); no = np.isnan(q.U[:, 0, 0]); ax = np.abs(np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0])).argmax(1); flat = np.where((ax == 0)[:, None, None], q.P[..., [1, 2]], np.where((ax == 1)[:, None, None], q.P[..., [0, 2]], q.P[..., [1, 0]])); q.U[no] = flat[no]; q.U = q.U / size; return q
def smooth3(Q, n): """More points on a smooth line through the points."""; return curve_part(np.asarray(Q, float), False, n)

# ---------------------------------------------------------------- pictures
def hessian(w, warp=.00205, weft=.00228, colour="#b28e58", hole="#2b1f12", seed=1, loose=1.):
    """Jute cloth, thread by thread: warp and weft over and under each other, thick and thin, twisted, with fibres that stand out. Gives colour, height in metres, open sky, and roughness."""
    n = lambda size, i, o=3, r=.6, along=1.: w.noise(size, seed * 100 + i, o, r, along); X = w.X + loose * (.0016 * n(.10, 1) + .0005 * n(.018, 2, 2)); Y = w.Y + loose * (.0016 * n(.11, 3) + .0005 * n(.018, 4, 2)); nx, ny = round(w.plan.wide / warp / 2) * 2, round(w.plan.long / weft / 2) * 2; a, b = (X / w.plan.wide + .5) * nx, (Y / w.plan.long + .5) * ny; i, j = np.floor(a), np.floor(b); x, y = a - i - .5, b - j - .5; pw, ph = w.plan.wide / nx, w.plan.long / ny
    Rw, Rf = w.plan.random(("warp", seed), (4, nx), True), w.plan.random(("weft", seed), (4, ny), True); iw, jf = i.astype(int) % nx, j.astype(int) % ny; tw = .385 + .085 * (Rw[0][iw] - .5) + .070 * n(warp * .9, 5, 3, .7, 30.); tf = .400 + .10 * (Rf[0][jf] - .5) + .075 * n(weft * 30, 6, 6, .8, .034); cw, cf = np.sqrt(np.clip(1 - (x / np.clip(tw, .2, .6)) ** 2, 0, 1)), np.sqrt(np.clip(1 - (y / np.clip(tf, .2, .6)) ** 2, 0, 1)); s = np.where(i % 2 > 0, -1, 1); lw = np.sin(np.pi * b) * s; lf = -np.sin(np.pi * a) * np.where(j % 2 > 0, -1, 1); amp = .00033
    hw, hf = np.where(cw > 0, amp * lw + .00062 * cw, -.0012), np.where(cf > 0, amp * lf + .00066 * cf, -.0012); up = hw > hf; h = np.maximum(hw, hf); open_ = np.maximum(cw, cf) <= .02; twist = np.where(up, np.sin(TAU * (x * 1.05 + Y / (pw * 2.3) + .12 * n(.004, 7, 2))), np.sin(TAU * (y * 1.05 - X / (ph * 2.3) + .12 * n(.004, 7, 2)))); fibre = np.where(up, n(.00045, 8, 2, .7, 9.), n(.0040, 9, 4, .85, .11)); c = np.where(up, cw, cf)
    t = np.where(up, Rw[1][iw], Rf[1][jf]); t2 = np.where(up, Rw[2][iw], Rf[2][jf]); base = shaded(hexa(colour), .84 + .30 * t + .10 * n(.05, 10, 4) + .10 * fibre + .055 * twist); base = mix(base, hexa("#d9c08c"), ss(t2 + .25 * fibre, .80, 1.15) * .50); base = mix(base, hexa("#7d5c33"), ss(t2 - .20 * fibre, .20, -.10) * .45); bark, z = specks(w, .012, seed * 100 + 11, .22, (.03, .09)); base = mix(base, hexa("#4e371f"), bark * .75); base = base * (.52 + .48 * c)[..., None]; hair = ss(np.abs(n(.0062, 12, 3, .55)), .060, .012) * ss(n(.012, 13, 2), -.2, .9); base = mix(base, hexa("#cdb07a"), hair * .40)
    b_ = mix(base, hexa(hole), np.where(open_, .93, 0.)); sky = np.clip(.34 + .66 * ss(h, -.0004, .00075), 0, 1); return b_, h + .000035 * twist * c + .00003 * fibre + .00016 * hair, sky, .93 - .04 * hair, c * ~open_
def grain_bed(w, colour="#e9e2d0", seed=3, L=.0068, W=.0022):
    """A heap of rice seen from close by: grains lying over each other, polished, some chalky, some broken, dark between them."""
    h = np.full((len(w.y), len(w.x)), -.004, F32); b = np.zeros(h.shape + (3,), F32); b[:] = hexa("#9c8f73"); cloud = w.noise(.06, seed, 3)
    for i in range(9):
        x, y, d, (a, e, f, g_) = dots(w, .0051, seed * 50 + i, 4, 1., 1.); q = a * TAU; p, r = x * np.cos(q) + y * np.sin(q), y * np.cos(q) - x * np.sin(q); half = L / 2 * np.where(f > .93, .55, .88 + .22 * e); u = np.clip(p / half, -1, 1); wide = W / 2 * (1 - np.abs(u) ** 3.2) ** .5; v = r / np.maximum(wide, 1e-6); on = (np.abs(v) < 1) & (np.abs(p) < half); z = np.sqrt(np.clip(1 - v * v, 0, 1)) * wide * .9 + i * .00016 + p * (g_ - .5) * .35 + .0004 * f; top = on & (z > h); k = shaded(hexa(colour), .88 + .16 * e + .04 * cloud); k = mix(k, hexa("#fbf8f0"), ss(np.abs(v - .2), .5, .1) * (g_ > .72) * .55); k = mix(k, hexa("#d3bd8c"), (e < .05) * .6); k = k * (.72 + .28 * np.sqrt(np.clip(1 - v * v, 0, 1)))[..., None]; b = np.where(top[..., None], k, b); h = np.where(top, z, h)
    sky = np.clip(.48 + .52 * ss(h, -.0006, .0016), 0, 1); return b * (.70 + .30 * sky)[..., None], h, sky, .46 + .10 * w.noise(.004, seed + 1, 2)
def finish(name, plan, px, f, rough=.9):
    """Makes the material `name` from f(window) = (colour, height, open sky, roughness)."""
    inner = (slice(1, -1),) * 2
    def paint(w): b, h, sky, ro = f(w); one = np.ones_like(h); return np.clip(b, 0, 1)[inner].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([np.clip(sky * one, 0, 1), np.clip(ro * one, .04, 1), 0 * one])[inner].astype(np.float16)
    c, n, o = plan.paint(px, paint); return skin(name, c.astype(F32), n.astype(F32), o.astype(F32), rough=rough)
def stencil(wide, high, draw):
    """What draw(canvas) paints in black on white, as 0..1, at six dots per millimetre; the canvas counts in millimetres."""
    keep, T.SHARP = T.SHARP, 3; c = T.Canvas(round(wide * 1000), round(high * 1000), "#ffffff"); draw(c); T.SHARP = keep; return 1 - c.done()[..., 0], c.done().shape[1] / wide
def printed(w, mask, px, x, y):
    """The stencil with its middle at (x, y) of the plan, as this window sees it."""
    H, W = mask.shape; i, j = np.round((w.x - x) * px + W / 2).astype(int), np.round((w.y - y) * px + H / 2).astype(int); out = np.zeros((len(w.y), len(w.x)), F32); a, b = (i >= 0) & (i < W), (j >= 0) & (j < H)
    if a.any() and b.any(): out[np.ix_(b, a)] = mask[np.ix_(j[b], i[a])]
    return out
