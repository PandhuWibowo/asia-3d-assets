"""An Indonesian pony in harness. Same coordinates as animals.py: it looks towards -Y, the ground is z = 0, and y = 0 is the
middle of the back. The skin is one distance field; straps, mane, and tail are laid on it by marching out to the surface."""
from animals import *
from foodcart import part
PLAIN.update(horse_hair=("#17110e", 0, .75, {}), horse_hoof=("#3a322c", 0, .55, {}), leather_black=("#1c1614", 0, .5, {}), strap_red=("#b3231d", 0, .55, {}), strap_yellow=("#e5ab22", 0, .5, {}), brass=("#c9992f", 1, .28, {}), pompom_red=("#c81e1c", 0, .95, {}), rein=("#3a2417", 0, .6, {}), nostril=("#120c0a", 0, .7, {}))
HEAD = np.array([-.955, 1.625]), np.array([-.60, -.80]), np.array([-.80, .60])  # top of the forehead line, direction to the nose, outward from the face, all in (y, z)
def face(u, d=0.0, x=0.0): o, a, b = HEAD; q = o + a * u + b * d; return (x, float(q[0]), float(q[1]))  # u metres down the face, d metres outward from its front line
class Body(Flesh):
    """Like Flesh, but the two sides may differ, so the legs can stand unevenly."""
    def field(self, x, y, z):
        d = None
        for a, b, ra, rb, k, wide in self.items:
            px, py, pz = (x - a[0]) / wide, y - a[1], z - a[2]; e = b - a; e = np.array([e[0] / wide, e[1], e[2]]); l = e @ e; t = np.clip((px * e[0] + py * e[1] + pz * e[2]) / l, 0, 1) if l > 1e-9 else 0; q = (np.sqrt((px - t * e[0]) ** 2 + (py - t * e[1]) ** 2 + (pz - t * e[2]) ** 2) - (ra + (rb - ra) * t)) * min(1, wide); d = q if d is None else smin(d, q, k)
        for (y0, z0), (y1, z1), w, h in GROOVES: t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1); d = d + h * np.exp(-((y - y0 - t * (y1 - y0)) ** 2 + (z - z0 - t * (z1 - z0)) ** 2) / w ** 2)
        return d
# shallow hollows between the muscles, as lines in (y, z): behind the shoulder, before the haunch, thigh, neck above the shoulder, cheek, mouth
GROOVES = [((-.215, 1.12), (-.245, .84), .035, .010), ((.245, 1.12), (.250, .86), .040, .009), ((.50, .98), (.47, .76), .030, .006), ((-.50, 1.14), (-.62, 1.02), .035, .009), ((-1.03, 1.375), (-1.085, 1.355), .020, .006), ((-1.125, 1.252), (-1.215, 1.150), .012, .007)]
FEET = {}  # (side, 'fore' or 'hind') -> middle of the hoof
def pony_shape():
    f = Body(); both = lambda go: [go(s) for s in (-1, 1)]
    f.path([(0, -.34, .965, .295), (0, .08, .945, .275), (0, .40, .995, .240)], .10, .80)  # ribs, belly, loins
    f.cone((0, -.44, 1.17), (0, -.12, 1.13), .090, .070, .12, .70)  # withers
    f.cone((0, .36, 1.065), (0, .60, 1.035), .170, .110, .10, .85)  # croup, sloping to the tail
    f.cone((0, -.42, .965), (0, -.525, .955), .210, .118, .09, .95)  # breast
    f.path([(0, -.42, 1.10, .205), (0, -.62, 1.265, .160), (0, -.80, 1.430, .118), (0, -.90, 1.525, .088)], .09, .54)  # neck
    for s in (-1, 1):
        f.cone((s * .085, -.36, 1.13), (s * .120, -.515, .925), .098, .080, .07)  # shoulder blade to the point of the shoulder
        f.cone((s * .125, -.53, .925), (s * .125, -.37, .80), .085, .090, .07); f.cone((s * .085, .43, 1.04), (s * .110, .58, .955), .165, .125, .09); f.cone((s * .110, .59, .95), (s * .120, .56, .74), .115, .075, .08)  # upper arm; rump; back of the thigh
        # a foreleg and a hind leg each stand a little ahead of the other
        q = -.045 if s > 0 else .035; h = .055 if s > 0 else -.055; x = s * .118; g = lambda y, z, top, by: y + by * np.clip((top - z) / top, 0, 1)
        f.path([(x, g(yy, zz, .80, q), zz, r) for yy, zz, r in ((-.365, .80, .088), (-.372, .66, .068), (-.380, .50, .047), (-.386, .425, .047), (-.380, .375, .041), (-.375, .34, .033), (-.373, .20, .029), (-.376, .150, .037), (-.392, .110, .029), (-.408, .070, .034))], .035)
        x = s * .125; f.path([(s * .110, .42, .97, .165), (s * .135, .385 + h * .2, .82, .125)], .09); f.path([(x, g(yy, zz, .85, h), zz, r) for yy, zz, r in ((.40, .82, .118), (.50, .69, .080), (.595, .575, .053), (.640, .510, .048), (.642, .455, .042), (.636, .40, .035), (.630, .22, .031), (.628, .155, .039), (.610, .110, .031), (.592, .070, .035))], .040); f.cone((x, g(.665, .545, .85, h), .555), (x, g(.660, .50, .85, h), .50), .024, .026, .03)  # stifle, gaskin, hock, cannon, pastern
        FEET[s, "fore"] = (s * .118, float(g(-.418, .0, .80, q))); FEET[s, "hind"] = (x, float(g(.582, .0, .85, h)))
    # head: poll, forehead, cheeks, nose, muzzle, lower jaw
    f.path([(*face(.015, -.075), .070), (*face(.14, -.082), .083)], .05, .92); f.path([(*face(.14, -.082), .083), (*face(.30, -.070), .068), (*face(.425, -.062), .056)], .04, .78); f.path([(*face(.425, -.060), .058), (*face(.488, -.060), .055)], .03, .92); f.path([(*face(.165, -.158), .097), (*face(.255, -.140), .062), (*face(.44, -.108), .040)], .035, .64); f.ball(face(.480, -.110), .033, .025, 1.0)
    for s in (-1, 1): f.ball(face(.140, -.044, s * .064), .026, .025); f.cone(face(.17, -.150, s * .036), face(.21, -.150, s * .036), .052, .045, .03); f.ball(face(.475, -.032, s * .030), .020, .02); f.path([(s * .046, -.905, 1.600, .026), (s * .058, -.912, 1.665, .027), (s * .060, -.925, 1.725, .008)], .02, .85)
    return f
def pony_skin():
    f = pony_shape(); bald = Body(); bald.items = [i for i in f.items if i[1][2] < 1.62]  # straps ignore the ears
    def colour(p, n):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; c = hexa("#6c4429") * np.ones((len(p), 1)); c = c * (1 + .10 * speck(p, 7, 1) + .035 * speck(p, 26, 5))[:, None]; c = c * (1 + .12 * step(.2, .9, n[:, 2])); low = step(.25, .95, -n[:, 2]) * step(.55, .75, z); c = c + (hexa("#8d6644") - c) * low * .45
        def lay(k, tone): nonlocal c; c = c * (1 - k) + hexa(tone) * k
        w = .018 * speck(p, 40, 4); fore = (y < 0); lay(np.where(fore[:, None], step(.56, .38, z + w), step(.64, .44, z + w)) * .90, "#1d1410")  # black points on the legs
        u = (y - HEAD[0][0]) * HEAD[1][0] + (z - HEAD[0][1]) * HEAD[1][1]; head = step(-.86, -.90, y); lay(head * step(.33, .47, u) * .80, "#241814"); lay(np.exp(-(x / .012) ** 2)[:, None] * step(.5, .8, n[:, 2]) * step(-.35, -.2, y) * .5, "#24160f")
        ear = step(1.625, 1.645, z) * step(-.2, -.6, n[:, 1]); lay(ear * .7, "#2a1b14"); eye = np.exp(-(((u - .155) / .034) ** 2 + (((y - HEAD[0][0]) * HEAD[2][0] + (z - HEAD[0][1]) * HEAD[2][1] + .058) / .026) ** 2))[:, None] * head; lay(eye * .6, "#2a1a12"); d_ = (y - HEAD[0][0]) * HEAD[2][0] + (z - HEAD[0][1]) * HEAD[2][1]; lay(np.exp(-((d_ + .083) / .005) ** 2)[:, None] * step(.40, .42, u) * head * .8, "#0c0807")
        return c * fur(p, n)
    return skin("horse_hide", f, ((-.40, -1.42, .02), (.40, .86, 1.80)), .0105, colour, (.93, .30, .085), rough=.55), bald
def out(f, o, d, far=.6):
    """Surface point when walking from o, inside the body, in direction d."""
    o, d = np.array(o, float), np.array(d, float); d /= np.linalg.norm(d); t = np.linspace(0, far, 241); v = f.field(*(o + t[:, None] * d).T); k = int(np.argmax(v > 0)) if (v > 0).any() else 240
    a, b = t[max(k - 1, 0)], t[k]
    for _ in range(12): c = (a + b) / 2; a, b = (c, b) if f.field(*(o + c * d)) < 0 else (a, c)
    return o + d * a
def ribbon(m, mat, P_, W, N, thick=.006, detail=0, closed=False):
    """Flat strap along points P_, with half-width vectors W and outward normals N."""
    P_, W, N = (np.array(q, float) for q in (P_, W, N)); N = N / np.linalg.norm(N, axis=1, keepdims=True); n = len(P_); up = N * thick; a, b = P_ - W + up, P_ + W + up; c, d = P_ + W - up * .4, P_ - W - up * .4; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; idx = range(n if closed else n - 1); ok = np.cross(P_[1] - P_[0], W[0]) @ N[0] > 0
    for A, B, NN in ((a, b, N), (b, c, W), (d, a, -W), (c, d, -N)):
        V = np.r_[A, B]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in idx]; F = F if ok else [q[::-1] for q in F]; m.mesh(mat, V, F, np.r_[np.c_[l, l * 0], np.c_[l, l * 0 + .05]], detail, np.r_[NN, NN] / np.linalg.norm(NN, axis=1).mean(), True)
def hoop(m, f, mat, o, e0, e1, a0, a1, half, off=.004, n=40, thick=.006, detail=0, tight=True, over=()):
    """Strap around the body: it leaves the middle o in the directions cos(a) e0 + sin(a) e1 and is 2 * half wide.
    over: (material, shift, half) of narrower straps stitched on top, side by side."""
    o, e0, e1 = (np.array(q, float) for q in (o, e0, e1)); axis = np.cross(e0, e1); closed = abs(a1 - a0) >= 359.9; n = max(8, n >> m.level); T = np.radians(np.linspace(a0, a1, n, endpoint=not closed)); D = [e0 * math.cos(t) + e1 * math.sin(t) for t in T]; L, R = (np.array([out(f, o + s * axis * half, d) for d in D]) for s in (-1, 1))
    if tight:  # a pulled strap bridges the hollows
        for S in (L, R):
            r = np.linalg.norm(S - S.mean(0), axis=1); g = r.copy()
            for _ in range(6): g = np.maximum(g, (np.roll(g, 1) + np.roll(g, -1)) / 2 if closed else np.r_[g[0], (g[2:] + g[:-2]) / 2, g[-1]])
            S[:] = S.mean(0) + (S - S.mean(0)) * (g / r)[:, None]
    P_ = (L + R) / 2; N = np.cross(np.gradient(P_, axis=0), R - L); N *= np.sign(np.sum(N * np.array(D), 1))[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    if closed: N[0] = N[-1] = (N[1] + N[-2]) / 2
    P_ = P_ + N * off; W = (R - L) / 2; ribbon(m, mat, P_, W, N, thick, detail, closed); [ribbon(m, c, P_ + W * (q / half) + N * thick, W * (h / half), N, .004, 0, closed) for c, q, h in over]; return P_, N
def strap(m, mat, pts, half, side, thick=.004, detail=0):
    """Free strap through points; side = the direction of its width."""
    P_ = np.array(pts, float); W = np.repeat(np.array(side, float)[None] * half, len(P_), 0); T = np.gradient(P_, axis=0); ribbon(m, mat, P_, W, np.cross(T, W), thick, detail)
def smooth(pts, n): return np.array([catmull(pts, min(t, .99999)) for t in np.linspace(0, 1, n)])
def pompom(m, c, r, mat="pompom_red", seed=1):
    """Woollen ball: a core with short tufts."""
    g = np.random.default_rng(seed); c = np.array(c, float)
    with m.at(*c): m.lathe(mat, [(r * .92 * math.cos(t), r * .92 * math.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, 9 if m.level == 0 else 6)], 16)
    for i in range((170 if r > .04 else 70, 30, 0)[m.level]): d = g.normal(0, 1, 3); d /= np.linalg.norm(d); m.tube(mat, [c + d * r * .8, c + (d + g.normal(0, .06, 3)) * r * g.uniform(1.02, 1.12)], [r * .13, r * .06], 4, 1, False)
def tassel(m, c, l=.12, r=.018, mat="pompom_red"):
    x, y, z = c
    with m.at(x, y, z - l): m.lathe(mat, [(0, .002), (r * 1.15, 0), (r, l * .55), (r * .55, l * .76), (r * .85, l * .86), (r * .5, l * .97), (0, l)], 10)
    m.tube("strap_yellow", [(x, y, z - l * .27), (x, y, z - l * .20)], r * .72, 10, 1)
def locks(m, roots, make, count, mat="horse_hair", r=(.010, .015, .011, .001)):
    for i in range(count >> m.level): m.tube(mat, make(i, count >> m.level), np.array(r) * (1, 1.35, 1.9)[m.level], 5, 0, False)
@part("horse_body")
def hide(m, draw, f):
    draw(m)
    for s in (-1, 1):
        o = np.array(face(.155, -.060)); e = out(f, o, (s, -.12, .02)); d = np.array([s, -.25, .05]); d /= np.linalg.norm(d)
        with m.at(*(e - d * .0165)): m.lathe("eye_dark", [(.0215 * math.sin(t), -.0215 * math.cos(t)) for t in np.linspace(.01, math.pi - .01, 9)], 16)
        e = out(f, np.array(face(.480, -.040)), (s * .8, *(HEAD[1] * .55 + HEAD[2] * .25))); b = np.array([0, *HEAD[1]]); k = Vector((s * .8, *(HEAD[1] * .55 + HEAD[2] * .25))).normalized(); old = m.M; m.M = old @ Matrix.Translation(e) @ k.to_track_quat("Z", "Y").to_matrix().to_4x4(); m.lathe("nostril", [(.0165, -.004), (.013, .0012), (0, .0018)], 14, 1); m.M = old
        for kind in ("fore", "hind"):  # hooves: a slanted wall that widens to the ground
            x, y = FEET[s, kind]; n = max(8, 24 >> m.level); T = np.linspace(0, 2 * np.pi, n + 1); rings = [(.044, .046, .020, .080), (.047, .051, .011, .055), (.054, .061, -.003, .004), (.053, .060, -.003, 0)]; V = [(x + a * math.cos(t), y + dy + b * math.sin(t) * (1 if math.sin(t) < 0 else .82), z) for a, b, dy, z in rings for t in T]; N = [(math.cos(t), math.sin(t), .3) for _ in rings for t in T]; k = n + 1
            m.mesh("horse_hoof", V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)[::-1] for i in range(3) for j in range(n)], [(v[0], v[2]) for v in V], 0, N, True); m.mesh("horse_hoof", V[:n], [range(n)], [(0, 0)] * n)
@part("horse_mane")
def mane(m, f):
    c = np.array([(-.40, 1.10), (-.62, 1.265), (-.80, 1.430), (-.915, 1.540)]); up = np.array([.55, .83]); n = 26 >> m.level; K = smooth(np.c_[np.zeros(4), c], n); top = np.array([out(f, p, (0, *up)) for p in K]); m.tube("horse_hair", top + np.array([0, 0, .002]), np.r_[.004, np.full(n - 2, .017), .012], 7); g = np.random.default_rng(12); at = lambda t: np.array([np.interp(t, np.linspace(0, 1, n), top[:, i]) for i in range(3)]); mid = lambda t: np.array([np.interp(t, np.linspace(0, 1, n), K[:, i]) for i in range(3)])
    def fall(i, k):  # hair falls to the left side of the neck and follows it
        t = np.clip((i + g.uniform(0, 1)) / k, .03, 1); a = at(t); q = mid(t); l = g.uniform(.12, .24) * (1 if t > .15 else .6); lean = g.uniform(-.03, .05); P_ = [a + (0, 0, .004)]
        for j, h in enumerate((.35, .70, 1.0)): z = a[2] + .012 - l * h; y = a[1] + lean * h + .10 * l * h; o = np.array([0, y, min(z, a[2] - .02)]); w = out(f, o, (1, 0, 0)) if f.field(*o) < 0 else np.array([.05, y, z]); P_.append(w + (g.uniform(.008, .020), 0, 0))
        return P_
    locks(m, None, fall, 150, r=(.007, .011, .009, .002))
    def stand(i, k): t = np.clip((i + g.uniform(0, 1)) / k, .02, 1); a = at(t); h = g.uniform(.008, .017); return [a - (0, 0, .01), a + (g.uniform(-.006, .012), h * .3, h * .6), a + (g.uniform(-.01, .03), h * .8, h * .95), a + (g.uniform(-.01, .05), h * 1.4, h * .9)]
    locks(m, None, stand, 80, r=(.008, .008, .006, .001))
    def forelock(i, k): x = g.uniform(-.030, .030); l = g.uniform(.09, .17); return [(x * .5, -.915, 1.625), face(.01, .018, x * .8), face(l * .55, .012, x * 1.1), face(l, .004, x * 1.3)]
    locks(m, None, forelock, 34, r=(.007, .009, .006, .001))
@part("horse_tail")
def horse_tail(m):
    C = smooth([(0, .655, 1.130), (0, .735, 1.115), (0, .790, .980), (0, .795, .760), (0, .775, .520), (0, .765, .330)], 14 >> min(m.level, 1)); R = np.interp(np.linspace(0, 1, len(C)), (0, .12, .35, .65, 1), (.030, .032, .045, .050, .012)); m.tube("horse_hair", C, R, 12); g = np.random.default_rng(8)
    def lock(i, k): a = 2.4 * i; b = g.uniform(0, .45); e = g.uniform(.80, 1.10); q = lambda t, w: catmull(C, min(t, .999)) + np.array([math.cos(a) * w, math.sin(a) * w * .85, -.05 * max(0, t - .95) / .1]); return [q(b, .016), q(b + (e - b) * .35, .040), q(b + (e - b) * .7, .050), q(e, .030 + g.uniform(0, .02))]
    locks(m, None, lock, 70, r=(.012, .018, .015, .002))
X, Y, Z = np.eye(3)
@part("horse_harness")
def harness(m, f, shaft):
    """shaft(y) -> (x, z) of the left shaft, to hang the straps on."""
    # saddle: felt pad, leather flaps, girth, and two brass rings for the reins
    o = (0, -.13, .96); hoop(m, f, "strap_red", o, Z, X, -66, 66, .125, .004, 36, .010); hoop(m, f, "strap_yellow", o, Z, X, -67, 67, .134, .001, 36, .008, 1); hoop(m, f, "leather_black", o, Z, X, -58, 58, .085, .016, 36, .012); hoop(m, f, "leather_black", o, Z, X, 0, 360, .027, .008, 60, .007)
    top = out(f, o, Z)
    with m.at(0, top[1], top[2] + .030): rbox(m, "leather_black", (0, 0, .006), (.15, .10, .04), .018)
    for s in (-1, 1):
        p = out(f, o, Z + X * s * .32) + np.array([s * .012, 0, .045]); m.tube("brass", [p + .022 * np.array([0, math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * np.pi, 15)], .004, 6, 1, False)
        x, z = shaft(o[1]); a = out(f, o, Z * .55 + X * s) + np.array([s * .014, 0, 0]); strap(m, "leather_black", [a + (0, 0, .10), a, (s * (x + .010), o[1], z + .055), (s * (x + .034), o[1], z), (s * x, o[1], z - .034), (s * (x - .034), o[1], z), (s * (x - .012), o[1], z + .05)], .020, Y, .004); m.box("brass", (s * (x + .016), o[1], z + .075), (.008, .05, .035), 1)
    # breast collar in red and yellow, with little tabs along its lower edge
    o = np.array([0, -.30, 1.0]); fwd = np.array([0, -1, -.10]); fwd /= np.linalg.norm(fwd); P_, N = hoop(m, f, "strap_yellow", o, fwd, X, -96, 96, .046, .006, 44, .009, over=(("strap_red", -.017, .012), ("strap_red", .017, .012)))
    for i in np.linspace(3, len(P_) - 4, 13 if m.level == 0 else 7).astype(int):
        p, n = P_[i], N[i]; t = np.cross(n, Z); t /= np.linalg.norm(t); c = p - Z * .046 + n * .003; V = [c - t * .021, c + t * .021, c + t * .021 - Z * .035, c - Z * .062, c - t * .021 - Z * .035]
        for q, h in ((V, .004), ([c + (v - c) * .62 - Z * .006 for v in V], .008)): mat = "strap_red" if h < .005 else "strap_yellow"; W = [v + n * h for v in q]; m.mesh(mat, W, [range(5)[::-1]], [(0, 0)] * 5, 1); m.mesh(mat, [v - n * .004 for v in W], [range(5)], [(0, 0)] * 5, 1)
    neck = np.array([0, -.50, 1.16]); ax = np.array([0, -.77, .64]); e1 = np.cross(ax, X); hoop(m, f, "strap_yellow", neck, e1, X, 0, 360, .030, .005, 56, .008, over=(("strap_red", 0, .015),))
    for a in (-62, -38, 38, 62) if m.level < 2 else (): d = -Y * math.cos(math.radians(a)) * .9 - Z * .25 + X * math.sin(math.radians(a)); p = out(f, neck, d); pompom(m, p + d / np.linalg.norm(d) * .028, .022, seed=int(a + 90))
    p = out(f, (0, -.50, 1.0), -Y)
    with m.at(p[0], p[1] - .030, p[2] - .085): m.lathe("brass", [(.030, 0), (.027, .010), (.022, .034), (.012, .046), (0, .050)], 18); m.lathe("nostril", [(0, .012), (.027, .010)][::-1], 12, 1)
    # traces, breeching around the hindquarters, hip strap, and crupper
    o = np.array([0, .30, .93]); P_, N = hoop(m, f, "leather_black", o, Y, X, -98, 98, .030, .006, 44, .008, over=(("strap_red", 0, .011),)); hoop(m, f, "leather_black", (0, .42, 1.0), Z, X, -98, 98, .015, .005, 32, .006)
    line = [out(f, (0, y, 1.02), Z) + Z * .006 for y in np.linspace(-.04, .60, 14 >> min(m.level, 1))] + [np.array([0, .665, 1.150])]; strap(m, "leather_black", line, .013, X, .004)
    for s in (-1, 1):
        e = P_[0] if P_[0][0] * s > 0 else P_[-1]; x, z = shaft(.02); strap(m, "leather_black", [e, (s * (e[0] * s + x) / 2, .10, (e[2] + z) / 2), (s * (x + .030), .02, z)], .013, Z, .004); m.tube("brass", [(e[0] + s * .010, e[1] + .020 * math.cos(t), e[2] + .020 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)], .004, 6, 1, False)
        t0 = out(f, (0, -.30, 1.0), X * s) + X * s * .012; x, z = shaft(.50); strap(m, "leather_black", smooth([t0, (s * .30, -.05, .93), (s * .315, .28, .87), (s * (x - .01), .56, z - .01)], 14 >> min(m.level, 1)), .014, Z, .004)
@part("horse_bridle")
def bridle(m, f):
    a, b = np.array([0, *HEAD[1]]), np.array([0, *HEAD[2]])
    for u, d, w in ((.345, -.080, .013), (.085, -.085, .012)): hoop(m, f, "leather_black", face(u, d), b, X, 0, 360 if u > .2 else 360, w, .003, 36, .005) if u > .2 else hoop(m, f, "strap_red", face(u, d), b, X, -80, 80, w, .004, 24, .006)
    hoop(m, f, "leather_black", (0, -.862, 1.47), Z + Y * .05, X, 0, 360, .011, .004, 40, .005)  # behind the ears and under the throat
    for s in (-1, 1):
        L = [out(f, face(u, d), X * s) + X * s * .005 for u, d in ((.0, -.112), (.10, -.105), (.20, -.110), (.30, -.098), (.395, -.092), (.430, -.090))]; strap(m, "leather_black", L, .011, b, .004); r = L[-1] + X * s * .008; m.tube("brass", [r + .024 * (a * math.cos(t) + b * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 17)], .0042, 7, 0, False)
        # blinker: a rounded leather cup beside the eye, with a studded border
        c = out(f, face(.150, -.075), X * s); n = 24 >> min(m.level, 1); T = np.linspace(0, 2 * np.pi, n, endpoint=False); sq = lambda t, k: (np.sign(math.cos(t)) * abs(math.cos(t)) ** .6 * .056 * k, np.sign(math.sin(t)) * abs(math.sin(t)) ** .6 * .050 * k); at = lambda p, q, k, h: c + a * p + b * (q + .006) + X * s * (.016 + .022 * np.clip((q + .05) / .10, 0, 1) + h)
        for h, flip in ((.004, s < 0), (-.004, s > 0)): V = [at(*sq(t, 1), 1, h) for t in T]; mid = at(0, 0, 1, h * 2); m.mesh("leather_black", V + [mid], [((i + 1) % n, i, n) if flip else (i, (i + 1) % n, n) for i in range(n)], [(0, 0)] * (n + 1))
        E = [at(*sq(t, 1), 1, 0) for t in T]; m.tube("leather_black", E + E[:1], .005, 6, 0, False); m.tube("brass", [at(*sq(t, .74), 1, .009) for t in np.r_[T, T[0]]], .0022, 5, 1, False)
        with m.at(*(at(0, 0, 1, .004)), roll=90 * s): m.lathe("brass", [(.014, 0), (.011, .005), (0, .007)], 12, 1)
        pompom(m, out(f, face(.055, -.10), X * s) + X * s * .024, .026, seed=5 + s)
    p = np.array(face(-.035, .025)); m.tube("brass", [face(.02, .004), p, p + Z * .05], .005, 7); pompom(m, p + Z * .10, .058, seed=9); pompom(m, np.array(face(.115, .016)), .022, "strap_yellow", 4); tassel(m, face(.12, .020), .07, .012)
@part("reins")
def reins(m, f, hands):
    """From the bit through the rings on the saddle to the point `hands`, which is given for the left side."""
    top = (0, -.13, .96)
    for s in (-1, 1): bit = out(f, face(.430, -.090), X * s) + X * s * .016; ring = out(f, top, Z + X * s * .32) + np.array([s * .012, 0, .045]); n = out(f, (0, -.62, 1.24), X * s) + X * s * .022; h = np.array(hands) * (s, 1, 1); m.tube("rein", smooth([bit, (bit + n) / 2 + (s * .025, 0, -.02), n, ring, (ring + h) / 2 - Z * .045, h], (26, 14, 8)[m.level]), .0062, 6, 0)
def pony(m, shaft=None, hands=None):
    draw, f = once("pony", pony_skin); hide(m, draw, f); mane(m, f); horse_tail(m)
    if shaft: harness(m, f, shaft); bridle(m, f)
    if hands: reins(m, f, hands)
