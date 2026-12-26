"""Farm animals. The body is one distance field of rounded cones, turned into a mesh and painted in 3D.
Same coordinates as scenery.py: the animal looks towards -Y; every shape is mirrored in x."""
from interior import *
import openvdb
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
class Flesh:
    """Shapes are joined smoothly in the order they are added. wide = scale of the cross-section in x."""
    def __init__(self): self.items = []
    def cone(self, a, b, ra, rb, k=.05, wide=1.0): self.items.append((np.array(a, float), np.array(b, float), ra, rb, k, wide)); return self
    def ball(self, a, r, k=.05, wide=1.0): return self.cone(a, a, r, r, k, wide)
    def path(self, pts, k=.04, wide=1.0):
        for (*a, ra), (*b, rb) in zip(pts, pts[1:]): self.cone(a, b, ra, rb, k, wide)
        return self
    def field(self, x, y, z):
        x = np.abs(x); d = None
        for a, b, ra, rb, k, wide in self.items:
            px, py, pz = (x - a[0]) / wide, y - a[1], z - a[2]; e = b - a; e = np.array([e[0] / wide, e[1], e[2]]); l = e @ e; t = np.clip((px * e[0] + py * e[1] + pz * e[2]) / l, 0, 1) if l > 1e-9 else 0; q = (np.sqrt((px - t * e[0]) ** 2 + (py - t * e[1]) ** 2 + (pz - t * e[2]) ** 2) - (ra + (rb - ra) * t)) * min(1, wide); d = q if d is None else smin(d, q, k)
        return d
def skin(name, flesh, box, voxel, colour, keep=(1, .32, .09), size=1024, rough=.75, bump=None):
    """Returns draw(m): the finished body with its own unwrapped, painted texture in every level of detail."""
    lo, hi = np.array(box, float); n = np.ceil((hi - lo) / voxel).astype(int); X, Y, Z = np.meshgrid(*[lo[i] + np.arange(n[i]) * voxel for i in range(3)], indexing="ij", sparse=True); f = (flesh.field(X, Y, Z) + (bump(np.abs(X), Y, Z) if bump else 0)).astype(np.float32); g = openvdb.FloatGrid(9.0); g.copyFromArray(f); V, F = g.convertToQuads(0.0); V = V * voxel + lo; F = np.array(F)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.update(); c = np.mean([v for v in V[F[0]]], 0); nn = np.array(me.polygons[0].normal)
    if flesh.field(*(c + nn * voxel)) < flesh.field(*(c - nn * voxel)): me.flip_normals()
    bpy.context.view_layer.objects.active = o; o.select_set(True); s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = 3; bpy.ops.object.modifier_apply(modifier="s"); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, 15000 / (2 * len(me.polygons))); bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.006); bpy.ops.object.mode_set(mode="OBJECT"); levels = []
    for r in keep:
        q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q)
        if r < 1: d = q.modifiers.new("d", "DECIMATE"); d.ratio = r; bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier="d")
        a = q.data; a.calc_loop_triangles(); tri = np.array([t.loops for t in a.loop_triangles]).ravel(); co = np.array([a.vertices[a.loops[i].vertex_index].co for i in tri]); uv = np.array([a.uv_layers.active.data[i].uv for i in tri]); e = voxel; N = np.stack([flesh.field(*(co + np.eye(3)[k] * e).T) - flesh.field(*(co - np.eye(3)[k] * e).T) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); levels.append((co, uv, N)); bpy.data.objects.remove(q)
    bpy.data.objects.remove(o); co, uv, N = levels[0]; pos = np.zeros((size, size, 3), np.float32); nor = np.zeros_like(pos); hit = np.zeros((size, size), bool)
    for p, w, q in zip(uv.reshape(-1, 3, 2) * size - .5, co.reshape(-1, 3, 3), N.reshape(-1, 3, 3)):  # write the 3D position into the texture
        x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 2, size); yy, xx = np.mgrid[y0:y1, x0:x1]; (ax, ay), (bx, by), (cx, cy) = p; det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-9: continue
        a = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / det; b = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / det; k = (a > -.02) & (b > -.02) & (a + b < 1.02); B = np.stack([a, b, 1 - a - b], -1)[k]; pos[y0:y1, x0:x1][k] = B @ w; nor[y0:y1, x0:x1][k] = B @ q; hit[y0:y1, x0:x1] |= k
    rgb = np.zeros((size, size, 3), np.float32); rgb[hit] = np.clip(colour(pos[hit], nor[hit]), 0, 1); filled = hit.copy()
    for _ in range(10):  # bleed past the seams
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(filled, s, ax) & ~filled; rgb[q] = np.roll(rgb, s, ax)[q]; filled |= q
    rgb[~filled] = rgb[hit].mean(0); FOLIAGE[name] = (lambda: rgb, "#ffffff", None, rough); import scenery; scenery.TWO_LAYERS += (name,)
    def draw(m): co, uv, N = levels[min(m.level, len(levels) - 1)]; m.mesh(name, co, np.arange(len(co)).reshape(-1, 3), uv, 0, N, True)
    return draw
def speck(p, scale, seed=0):
    """Smooth-ish noise from a few turned waves, -1..1, fast enough for a whole texture."""
    r = np.random.default_rng(seed); out = 0
    for i in range(7): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); out = out + np.sin(p @ d * scale * r.uniform(.7, 2.2) + r.uniform(0, 6) + 1.5 * np.sin(p @ r.normal(0, 1, 3) * scale * .6))
    return out / 4
def fur(p, n, seed=3): r = np.random.default_rng(seed); return (1 + .035 * speck(p * (1, .25, .5), 520, seed) + .05 * r.normal(0, 1, len(p)))[:, None]
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t))[:, None]
PLAIN.update(eye_dark=("#120c08", 0, .08, dict(coat=1)), horn=("#4a4238", 0, .45, {}), horn_tip=("#1e1a17", 0, .4, {}), hoof=("#2b2623", 0, .6, {}), hair_dark=("#1d1815", 0, .9, {}), comb=("#b3231d", 0, .6, {}), beak=("#c89238", 0, .5, {}), chick_leg=("#c9a23f", 0, .6, {}))
def cattle(belly=.37, hump=0.0, dewlap=.05, leg=1.0, neck=1.0, bulk=1.0, ear=0.0):
    f = Flesh(); b = bulk
    f.cone((0, -.46, .97), (0, .10, .93), .285 * b, belly * b, .10, .84).cone((0, .10, .93), (0, .56, 1.01), belly * b, .265 * b, .10, .84); f.cone((0, -.55, 1.12), (0, .62, 1.15), .15, .15, .12, .9)
    f.cone((.09, .56, 1.13), (.10, .74, 1.02), .11, .13, .08)  # hips
    if hump: f.cone((0, -.50, 1.24), (0, -.40, 1.26 + hump * .5), .13, .06 + hump * .3, .10, .75)
    f.cone((0, -.58, 1.05), (0, -.96, 1.05 + .24 * neck), .235 * b, .145, .10, .72); f.path([(0, -.52, .70, .10), (0, -.74, .78 - dewlap * .5, .07 + dewlap), (0, -.95, 1.05, .06)], .09, .38)
    top = 1.05 + .27 * neck; f.cone((0, -.99, top), (0, -1.13, top - .06), .125, .125, .06, .92); f.cone((0, -1.10, top - .07), (0, -1.38, top - .26), .108, .078, .05, .86); f.ball((0, -1.405, top - .275), .088, .04, 1.0); f.cone((0, -1.06, top - .17), (0, -1.36, top - .315), .085, .058, .05, .85)
    f.ball((.078, -1.13, top - .015), .038, .03)  # brow
    f.cone((.105, -1.0, top + .02), (.235, -.985, top - .01 - ear), .035, .030, .02).ball((.235, -.985, top - .01 - ear), .052, .03, .9); f.cone((.235, -.985, top - .01 - ear), (.325, -.98, top - .04 - ear * 1.6), .045, .012, .03)
    L = leg; f.cone((.13, -.44, .98), (.150, -.465, .70 * L), .155, .088, .11); f.path([(.150, -.465, .70 * L, .088), (.145, -.46, .42 * L, .054), (.145, -.47, .37 * L, .050), (.140, -.455, .15, .034), (.140, -.47, .10, .048), (.140, -.495, .035, .055)], .05)
    f.cone((.13, .54, 1.0), (.170, .47, .77), .19, .135, .12); f.path([(.170, .47, .77, .135), (.160, .60, .53 * L, .068), (.155, .675, .46 * L, .053), (.150, .64, .17, .036), (.150, .635, .11, .049), (.150, .605, .035, .055)], .06); return f, top
def head_parts(m, top, horns=None, eye=(.099, -1.155, -.045)):
    for s in (-1, 1):
        with m.at(s * eye[0], eye[1], top + eye[2]): m.lathe("eye_dark", [(.024 * math.sin(t), -.024 * math.cos(t)) for t in np.linspace(.01, math.pi - .01, 9)], 16)
        with m.at(s * .042, -1.466, top - .262): m.lathe("eye_dark", [(.0145 * math.sin(t), -.0145 * math.cos(t)) for t in np.linspace(.01, math.pi - .01, 6)], 10, 1)
        if horns: P_, r0 = horns; P_ = [(s * x, y, top + z) for x, y, z in P_]; T = np.linspace(0, 1, 13 >> m.level); C = np.array([catmull(P_, t) for t in T]); r = r0 * (1 - T ** 1.6 * .90) * (1 + (.05 * np.sin(T * 60) * (1 - T) if m.level == 0 else 0)); k = max(2, int(len(T) * .75)); m.tube("horn", C[:k + 1], r[:k + 1], 12); m.tube("horn_tip", C[k:], r[k:], 12)
def catmull(P_, t): P_ = np.array(P_, float); n = len(P_) - 1; i = min(int(t * n), n - 1); u = t * n - i; a, b, c, d = P_[max(i - 1, 0)], P_[i], P_[i + 1], P_[min(i + 2, n)]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
def tail(m, mat, z=1.13, l=.72):
    m.tube(mat, [(0, .78, z), (0, .87, z - .06), (.01, .90, z - .30), (.02, .885, z - l)], [.036, .028, .020, .014], 10, uv=.01); r = m.rng
    for i in range((14, 7, 3)[m.level]): a = r.uniform(0, 6.28); o = np.array([math.cos(a), math.sin(a), 0]) * r.uniform(.01, .035); e = np.array([.02, .885, z - l + .04]); m.tube("hair_dark", [e, e + o + (0, 0, -.12), e + o * 1.3 + (0, 0, -.22), e + o * .5 + (0, 0, -.31)], [.012, .014, .010, .001], 5, 0, False)
HIDE = {}
def once(name, make):
    if name not in HIDE: HIDE[name] = make()
    return HIDE[name]
def buffalo_skin():
    f, top = cattle(.375, 0, .0, .90, .72, 1.10, .05)
    def colour(p, n):
        z = p[:, 2]; base = hexa("#4b4743") * np.ones((len(p), 1)); base = base * (1 - .30 * step(.0, .7, -n[:, 2])); base = base * (1 + .16 * speck(p, 9, 1) + .07 * speck(p, 50, 2))[:, None]
        chev = np.exp(-((z - .78 + .25 * np.abs(p[:, 0])) / .035) ** 2) * (p[:, 1] < -.62) * (p[:, 1] > -.92); base = base + (hexa("#a69a8c") - base) * (chev * .55)[:, None]  # pale throat band
        sock = step(.40, .30, z) * step(.08, .12, z); base = base * (1 - sock * .55) + hexa("#857a6d") * sock * .55; mud = np.clip(speck(p, 14, 6) * .8 + (.62 - z) * 1.1, 0, 1)[:, None] * .42; base = base * (1 - mud) + hexa("#7d6b54") * mud
        nose = step(-1.40, -1.47, p[:, 1]); base = base * (1 - nose * .6); hoof = step(.075, .065, z); return (base * (1 - hoof) + hexa("#26211e") * hoof) * fur(p, n)
    return skin("buffalo_hide", f, ((-.52, -1.62, -.03), (.52, .98, 1.55)), .0125, colour, rough=.62), top
def water_buffalo(m): draw, top = once("buffalo", buffalo_skin); draw(m); head_parts(m, top, ([(.085, -1.01, .075), (.24, -.98, .115), (.42, -.86, .13), (.50, -.66, .17), (.46, -.50, .23)], .050)); tail(m, "hoof", 1.12, .66)
def cow_skin(kind):
    f, top = cattle(.325, .16 if kind == "ongole" else .03, .09 if kind == "ongole" else .04, 1.0, 1.0, .95 if kind == "ongole" else .97, .06 if kind == "ongole" else 0); f.ball((0, .36, .72), .13, .06, .9); [f.cone((.045, y, .62), (.05, y, .55), .018, .013, .012) for y in (.31, .42)]
    def bali(p, n):
        z, y, x = p[:, 2], p[:, 1], np.abs(p[:, 0]); c = hexa("#80482a") * np.ones((len(p), 1)); c = c * (1 + .10 * speck(p, 7, 1))[:, None]; c = c * (1 - .22 * step(.2, .9, -n[:, 2])); w = .012 * speck(p, 60, 4)
        back = np.exp(-(x / .016) ** 2) * (n[:, 2] > .3) * (y > -.6); c = c * (1 - .65 * back[:, None])  # dark line along the spine
        sock = step(.47, .44, z + w) * step(-.62, -.60, y + 0 * z); rump = step(.045, -.02, np.hypot((y - .86) / 1.0, (z - .92) / 1.35) - .16 + w); white = np.maximum(sock, rump); c = c * (1 - white) + hexa("#e6dac6") * white
        muzzle = step(-1.41, -1.45, y); c = c * (1 - muzzle) + hexa("#2d2320") * muzzle; lip = step(-1.33, -1.38, y) * step(top - .30, top - .33, z); c = c * (1 - lip) + hexa("#cdbba6") * lip; hoof = step(.075, .065, z); return (c * (1 - hoof) + hexa("#2a2320") * hoof) * fur(p, n)
    def ongole(p, n):
        z, y = p[:, 2], p[:, 1]; c = hexa("#d9d3c7") * np.ones((len(p), 1)); c = c * (1 + .05 * speck(p, 7, 1))[:, None]; grey = np.clip(step(-.30, -.62, y) * step(1.0, 1.25, z) * .55 + step(1.30, 1.42, z) * .3, 0, .6); c = c * (1 - grey) + hexa("#8d867d") * grey; c = c * (1 - .15 * step(.2, .9, -n[:, 2])); dirt = np.clip((.5 - z) * .7 + .25 * speck(p, 12, 6), 0, .35)[:, None]; c = c * (1 - dirt) + hexa("#a08a6a") * dirt
        muzzle = step(-1.41, -1.45, y); c = c * (1 - muzzle) + hexa("#2b2522") * muzzle; knee = np.exp(-((z - .40) / .05) ** 2)[:, None] * .5; c = c * (1 - knee) + hexa("#6d655c") * knee; hoof = step(.075, .065, z); return (c * (1 - hoof) + hexa("#2a2320") * hoof) * fur(p, n)
    return skin(f"{kind}_hide", f, ((-.48, -1.62, -.03), (.48, .98, 1.72)), .0125, bali if kind == "bali" else ongole), top
def cow(m, kind="bali"):
    draw, top = once(kind, lambda: cow_skin(kind)); draw(m); head_parts(m, top, ([(.075, -1.02, .095), (.125, -1.02, .165), (.165, -1.04, .235), (.155, -1.07, .30)], .027)); PLAIN.update(bali_tail=("#734024", 0, .8, {}), ongole_tail=("#cfc8bb", 0, .8, {})); tail(m, f"{kind}_tail")
def chicken_skin(kind):
    f = Flesh(); f.cone((0, -.05, .235), (0, .07, .245), .078, .066, .04, .86).cone((0, .07, .26), (0, .165, .315), .055, .026, .04, .7); f.cone((0, -.085, .27), (0, -.125, .365), .052, .028, .035, .9).ball((0, -.137, .392), .030, .015, .85); f.cone((.074, -.03, .262), (.052, .082, .246), .044, .020, .008, .40); f.cone((.036, .01, .19), (.036, .005, .125), .034, .013, .02)
    def colour(p, n):
        z, y, x = p[:, 2], p[:, 1], np.abs(p[:, 0]); tone = {"hen": ("#8e5a2c", "#c98d4a", "#3b2414"), "white": ("#dcd6c8", "#ece7da", "#c2b9a6"), "rooster": ("#6d2413", "#d0791f", "#122019")}[kind]; body, neck, tail_ = map(hexa, tone); c = body * np.ones((len(p), 1)); a = step(.30, .34, z) * step(-.03, -.08, y); c = c * (1 - a) + neck * a; b = step(.10, .15, y + .3 * (z - .28)); c = c * (1 - b) + tail_ * b
        w = np.sin(y * 330 + 3 * np.sin(z * 160)) * np.sin(z * 260 + y * 90); c = c * (1 + .07 * w * (z > .14) * (z < .36))[:, None]; c = c * (1 + .12 * speck(p, 60, 2))[:, None]; face = step(-.150, -.156, y) * step(.375, .38, z); return c * (1 - face) + hexa("#b3352a") * face
    return skin(f"chicken_{kind}", f, ((-.12, -.20, .10), (.12, .27, .45)), .0036, colour, (.36, .12, .035), 512, .8)
def chicken(m, kind="hen"):
    once("chicken_" + kind, lambda: chicken_skin(kind))(m); big = 1.5 if kind == "rooster" else 1
    for s in (-1, 1):
        m.tube("chick_leg", [(s * .036, .005, .135), (s * .038, .012, .075), (s * .038, .0, .012)], [.0075, .006, .006], 7)
        for a in (-90, -55, -125, 90): t = math.radians(a); l = .045 if a < 0 else .022; m.tube("chick_leg", [(s * .038, 0, .010), (s * .038 + math.cos(t) * l * .6, math.sin(t) * l * .6, .009), (s * .038 + math.cos(t) * l, math.sin(t) * l, .003)], [.0055, .0045, .001], 6, 1)
        with m.at(s * .0235, -.147, .399): m.lathe("eye_dark", [(.0048 * math.sin(t), -.0048 * math.cos(t)) for t in np.linspace(.01, math.pi - .01, 6)], 10, 1)
        m.tube("comb", [(s * .008, -.158, .383), (s * .009, -.162, .368), (s * .008, -.160, .352 - .008 * big)], [.004, .007, .003], 7, 1)
    m.tube("beak", [(0, -.158, .391), (0, -.175, .388), (0, -.188, .381)], [.0095, .0065, .0008], 8); n = 5; V = [(0, -.158, .405)] + [(0, -.152 + .062 * i / (2 * n), .416 + big * (.021 if i % 2 else .006) * math.sin(math.pi * (i + 1.5) / (2 * n + 3))) for i in range(2 * n + 1)] + [(0, -.098, .398), (0, -.13, .408)]
    for s in (-1, 1): W = [(s * .0035, y, z) for _, y, z in V]; m.mesh("comb", W if s < 0 else W[::-1], [range(len(W))], [(0, 0)] * len(W))
    W = [(s * .0035, y, z) for _, y, z in V for s in (-1, 1)]; k = len(V); m.mesh("comb", W, [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k)], [(0, 0)] * len(W), 1)
    PLAIN.update(rooster_tail=("#14281f", .3, .35, {}), hen_tail=("#3b2414", 0, .8, {}), white_tail=("#d8d1c0", 0, .8, {})); n = {"rooster": 15}.get(kind, 9); V, F, UV, NO = [], [], [], []; K = (8, 5, 3)[m.level]
    for i in range(n):  # tail feathers
        a = (i - (n - 1) / 2) / n; o = np.array([a * .05, .150, .325 - abs(a) * .03])
        if kind == "rooster": P_ = [o, o + (a * .10, .045, .10 - .05 * abs(a)), o + (a * .22, .135, .155 - .015 * (i % 4)), o + (a * .30, .215, .10 - .02 * (i % 4)), o + (a * .34, .255, -.02 * (i % 4))]; w = .013
        else: P_ = [o, o + (a * .05, .035, .035), o + (a * .10, .065, .070), o + (a * .14, .090 - .02 * abs(a), .092 - .03 * abs(a))]; w = .017
        b = len(V)
        for k in range(K + 1): t = k / K; c = catmull(P_, min(t, .999)); q = w * math.sin(math.pi * min(1, .18 + .80 * t)) ** .7; e = np.array([.45, -.55, .70]) * q; V += [c - e, c + e]; UV += [(0, t), (1, t)]; NO += [(a, .3, .9)] * 2
        F += [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for k in range(K)]
    m.blades({"rooster": "rooster_tail", "white": "white_tail"}.get(kind, "hen_tail"), V, F, UV, NO)
