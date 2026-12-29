"""Hero version of the angkot, step 1: the shape. Runs tools/vehicles/angkot.py with a finer body and adds the parts a
close camera looks for: lamp bowls, window seals, a drip rail, door handles, a real steel wheel. Units are the design units
of angkot.py (1 unit = 0.6 m); the front faces -Y and the door side is +X."""
import sys, os
REPO = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../..")
sys.path.insert(0, f"{REPO}/tools/lib")
import bus, labels
from bus import *

SHARP = int(os.environ.get("SHARP", 8))  # the livery is drawn this much larger than in angkot.py: 8 = 1600 pixels per metre
MORE = SHARP // labels.SHARP  # labels.py draws larger by itself once SHARP is set
class SharpCanvas(Canvas):
    def __init__(self, w, h, top, bottom=None): super().__init__(w * MORE, h * MORE, top, bottom); self.w, self.h = w, h
    def triangles(self, T, c): return super().triangles(np.asarray(T, float) * MORE, c)
    def oval(self, x, y, a, b, c, turn=0): t = np.linspace(0, 2 * np.pi, 96, endpoint=False); q = math.radians(turn); X, Y = a * np.cos(t), b * np.sin(t); return self.fan(np.c_[x + X * math.cos(q) - Y * math.sin(q), y + X * math.sin(q) + Y * math.cos(q)], c)
    def text(self, s, x, y, size, c, bold=.02, outline=None, edge=.05, shear=0, fit=None, font=None, turn=0):
        """Like Canvas.text, with rounder letters."""
        make = bpy.data.curves.new
        def shapes(offset):
            k = make("t", "FONT"); k.body = s; k.align_x = "CENTER"; k.align_y = "CENTER"; k.shear = shear; k.offset = offset; k.resolution_u = 14
            if font: k.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
            o = bpy.data.objects.new("t", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]).reshape(-1, 2); T = np.array([t.vertices for t in me.loop_triangles]).reshape(-1, 3); bpy.data.objects.remove(o); return V, T
        V, T = shapes(bold); lo, hi = V.min(0), V.max(0); k = size / .73; k = min(k, fit / (hi[0] - lo[0])) if fit else k; m = (lo + hi) / 2; q = math.radians(turn); R = np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]])
        if outline: W, U = shapes(bold + edge); self.triangles(((W - m) * k @ R + (x, y))[U], outline)
        return self.triangles(((V - m) * k @ R + (x, y))[T], c)

rng = np.random.default_rng(11)
WAVES = [(int(rng.integers(7, 42)), rng.uniform(-3, 3), rng.uniform(0, 6.28), rng.uniform(.4, 1)) for _ in range(26)]
HITS = [(1.02, .82, .030, .22, .13), (-.62, .70, .022, .13, .10), (.36, .62, .016, .20, .07)]  # (place, z, depth, width, height), place = share of the half outline from the rear

class HeroBus(Bus):
    """The same outline with a fine skin, hand-beaten sheet metal, and proper posts between the windows."""
    def __init__(self, **k): super().__init__(**k); self.dents = True
    def dent(self, s, z):
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); d = np.zeros(s.shape)
        for n, kz, ph, a in WAVES: d = d + a * np.sin(2 * np.pi * n * s / self.S + kz * z + ph)
        d = d * .00085 * (1 - .8 * np.clip((z - 1.45) / .2, 0, 1))
        for c, zc, depth, ws, wz in HITS: c = (c * self.S / 2) % self.S; q = (s - c + self.S / 2) % self.S - self.S / 2; d = d - depth * np.exp(-(q / ws) ** 2 - ((z - zc) / wz) ** 2)
        return d
    def point(self, s, z):
        p = super().point(s, z)
        if not self.dents: return p
        b = np.stack([p[..., 0] / self.width * 2, p[..., 1] / self.length * 2], -1); w = np.stack([np.sign(b[..., 0]) * np.abs(b[..., 0]) ** 8, np.sign(b[..., 1]) * np.abs(b[..., 1]) ** 8], -1); w = w / np.maximum(np.linalg.norm(w, axis=-1, keepdims=True), 1e-9); d = self.dent(s, z)
        p = p.copy(); p[..., 0] += w[..., 0] * d; p[..., 1] += w[..., 1] * d; return p
    def posts(self):
        """[(s0, s1, material)] of everything between the panes, from the rear middle around the van."""
        S, M = self.S, self.mid; c = self.width / 2 - self.corner; q = math.pi / 2 * self.corner; P_ = [(c + .10, c + q + .10, "bus_livery"), (M - c - q - .05, M - c - .42, "bus_livery")]; P_ += [(S - b, S - a, m) for a, b, m in P_]
        for x, w, _ in self.doors: P_ += [(x - w / 2 - .10, x - w / 2, "bus_livery"), (x + w / 2, x + w / 2 + .10, "bus_livery")]
        for x in (self.right(-.98), self.left(-.98), self.right(.75), self.right(1.75), self.left(1.75)): P_.append((x - .05, x + .05, "bus_black"))
        return sorted(P_)
    def panes(self):
        """[(s0, s1, z0, z1, kind)]; the rear pane has a negative s0."""
        P_ = self.posts(); out = [(P_[-1][1] - self.S, P_[0][0], *self.zone(0)[1:], "rear")]
        for (_, a, _), (b, _, _) in zip(P_, P_[1:]):
            kind, z0, z1 = self.zone((a + b) / 2)
            if kind != "door" and b - a > .08: out.append((a, b, z0, z1, kind))
        return out
    def patch(self, m, mat, s0, s1, z0, z1, *a, **k):
        """The black plate behind the headlights gives way to four strips around them, because the bowls go through the skin there."""
        lo, hi = sorted((abs(s0 - self.mid), abs(s1 - self.mid))); y = self.sill + .28
        if mat != "bus_black" or abs(lo - .72) + abs(hi - 1.42) + abs(z0 - y) + abs(z1 - y - .27) > 1e-6: return super().patch(m, mat, s0, s1, z0, z1, *a, **k)
        for u0, u1, a0, a1 in ((.72, .752, 0, .27), (1.243, 1.42, 0, .27), (.752, 1.243, 0, .027), (.752, 1.243, .253, .27)): super().patch(m, mat, *sorted((self.mid + (u0 if s1 > self.mid else -u0), self.mid + (u1 if s1 > self.mid else -u1))), y + a0, y + a1, .010, .02, (6, 4))
    def loop(self, s0, s1, z0, z1, out, r=.07, n=24):
        """Closed line on the skin around a pane, with round corners."""
        c = []; add = lambda s, z: c.append((s, z)); arc = lambda cx, cz, t0: [add(cx + r * math.cos(t), cz + r * math.sin(t)) for t in np.radians(t0 + np.linspace(0, 90, 10))]
        side = lambda a, b: [add(*(np.array(a) + (np.array(b) - a) * t)) for t in np.linspace(0, 1, n)[1:-1]]
        side((s0 + r, z0), (s1 - r, z0)); arc(s1 - r, z0 + r, -90); side((s1, z0 + r), (s1, z1 - r)); arc(s1 - r, z1 - r, 0); side((s1 - r, z1), (s0 + r, z1)); arc(s0 + r, z1 - r, 90); side((s0, z1 - r), (s0, z0 + r)); arc(s0 + r, z0 + r, 180)
        c.append(c[0]); s, z = np.array(c).T; s = s % self.S; return self.point(s, z) + self.normal(s, z) * out
    def body(self, m):
        plain = Model(0); plain.M = m.M; self.dents = False; super().body(plain); self.dents = True
        for k in ("bus_inner", "arch_dark"): m.parts[k] = dict(plain.parts[k], c=[False] * len(plain.parts[k]["f"]))
        S = self.S; H = self.height; P_ = self.posts(); panes = self.panes(); E = [0, S] + list(np.arange(0, S, .05))
        for a, b, _ in P_: E += [a, b]
        for x, w, _ in self.doors: E += [x - w / 2, x + w / 2]
        HOLE = .757, 1.238, self.sill + .31, self.sill + .53; E += [self.mid + k * u for k in (-1, 1) for u in HOLE[:2]]  # the skin is cut out behind the headlights
        for y in self.axles:
            for c in (self.right(y), self.left(y)): E += list(c - (self.R + .085) * np.cos(np.linspace(0, np.pi, 57)))
        fixed = {round(v, 4) for a, b, _ in P_ for v in (a, b)} | {0.0, round(S, 4)} | {round(self.mid + k * u, 4) for k in (-1, 1) for u in HOLE[:2]}; E = np.unique(np.round(E, 4)); keep = [E[0]]
        for e in E[1:]:
            if e - keep[-1] > .012: keep.append(e)
            elif e in fixed: keep[-1] = e
        E = np.array(keep); E[-1] = S; mids = (E[1:] + E[:-1]) / 2; zone = [self.zone(s) for s in np.clip(E, 1e-6, S - 1e-6)]; low = self.low(E)
        # The windscreen is lower than the side windows; both share one line of vertices, so blend the step behind the front post.
        b0 = np.maximum([z[1] if z[0] != "door" else self.belt for z in zone], low + .02); b1 = np.array([z[2] for z in zone]); nb, ng, nt, nr = 18, 8, 3, 12; roof = H - .30 + .30 * np.sin(np.linspace(0, np.pi / 2, nr + 1))
        R = [low + (b0 - low) * t for t in np.linspace(0, 1, nb + 1)] + [b0 + (b1 - b0) * t for t in np.linspace(0, 1, ng + 1)[1:]] + [b1 + (roof[0] - b1) * t for t in np.linspace(0, 1, nt + 1)[1:]] + [np.full(len(E), z) for z in roof[1:]]; R = np.array(R); front = np.abs(E - self.mid) < 1.5; i0, i1 = (int(np.abs(R[:nb, front].mean(1) - z).argmin()) for z in HOLE[2:]); R[:nb + 1, front] = np.array([np.interp(np.arange(nb + 1), (0, i0, i1, nb), (r[0], *HOLE[2:], r[nb])) for r in R[:, front].T]).T; Q = self.point(E[None], R); N = self.normal(E[None], R); k = len(E); cells = {}
        for i in range(len(R) - 1):
            for j, s in enumerate(mids):
                door = any(abs(s - c) < w / 2 for c, w, _ in self.doors); post = next((q[2] for q in P_ if q[0] - 1e-6 < s < q[1] + 1e-6), None)
                if door and i < nb + ng or i0 <= i < i1 and HOLE[0] < abs(s - self.mid) < HOLE[1]: continue
                if i < nb: mat = "bus_livery"
                elif i < nb + ng: mat = post or "bus_glass"
                elif i < nb + ng + nt: mat = "bus_black" if abs(s - self.mid) < self.width / 2 - self.corner + .42 else "bus_livery"
                else: mat = "bus_livery" if R[i][j] < H - .12 else "bus_roof"
                cells.setdefault(mat, []).append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
        V, NO = Q.reshape(-1, 3), N.reshape(-1, 3); UV = np.stack([np.broadcast_to(E / S, R.shape), R / H], -1).reshape(-1, 2)
        for mat, F in cells.items():
            use = np.unique(np.array(F)); back = np.full(len(V), -1); back[use] = np.arange(len(use)); v = V[use] - NO[use] * (.014 if mat == "bus_glass" else 0); m.mesh(mat, v, [tuple(back[list(f)]) for f in F], UV[use], 0, NO[use], True)
        top = Q[-1][:-1]; m.mesh("bus_roof", top, [range(len(top))], top[:, :2])
        # Edge of the sheet metal along the sill and around the wheel arches, and at the door opening.
        run, line = [], []
        for e, z in zip(E, low):
            if any(abs(e - c) < w / 2 - 1e-6 for c, w, _ in self.doors): run.append(line); line = []
            else: line.append((e, z))
        run.append(line)
        for line in run:
            if len(line) > 3: s, z = np.array(line).T; m.tube("paint_green", self.point(s, z) + self.normal(s, z) * -.004, .011, 8, uv=.1)

def lamp(m, b, s0, s1, z0, z1, depth=.031, out=.058, glass="lens_amber", bowl="lamp_reflector", bulb=True):
    """Lamp behind coloured glass: a frame, a mirrored bowl, a bulb, and the lens.
    The bus has a black plate 1 cm proud of its skin behind the lamps, so no bowl may reach deeper than that."""
    e = .012
    for a in ((s0 - .02, s1 + .02, z0 - .02, z0), (s0 - .02, s1 + .02, z1, z1 + .02), (s0 - .02, s0, z0, z1), (s1, s1 + .02, z0, z1)): b.patch(m, "bus_black", *a, out, out, (6, 2))
    def f(u, v): s, z = s0 + (s1 - s0) * u, z0 + (z1 - z0) * v; k = (1 - np.abs(2 * u - 1) ** 2.6) * (1 - np.abs(2 * v - 1) ** 2.6); return tuple(np.moveaxis(b.point(s, z) + b.normal(s, z) * (out - e - depth * np.sqrt(np.clip(k, 0, 1)))[..., None], -1, 0))
    sheet(m, bowl, f, 18, 16, .002); b.patch(m, glass, s0, s1, z0, z1, out - .002, .004, (8, 6))
    if bulb: c = b.point((s0 + s1) / 2, (z0 + z1) / 2) + b.normal((s0 + s1) / 2, (z0 + z1) / 2) * (out - e - depth); n = b.normal((s0 + s1) / 2, (z0 + z1) / 2); m.tube("bulb_frost", [c, c + n * .013, c + n * .023, c + n * .027], [.015, .015, .010, .001], 14);
def headlight(m, b, s0, s1, z0, z1, out=.058, reach=.040):
    """A square headlight as on old vans: a deep mirrored paraboloid cut off by straight walls, a bulb with a shield on its tip, and the glass in front, whose flutes are painted (paint.py).
    reach = how far it goes behind the skin; the lining of the cabin lies at .045."""
    e = .012; hw, hh, cs, cz = (s1 - s0) / 2, (z1 - z0) / 2, (s0 + s1) / 2, (z0 + z1) / 2; deep = out - e + reach
    for a in ((s0 - .02, s1 + .02, z0 - .02, z0), (s0 - .02, s1 + .02, z1, z1 + .02), (s0 - .02, s0, z0, z1), (s1, s1 + .02, z0, z1)): b.patch(m, "bus_black", *a, out, out, (6, 2))
    at = lambda s, z, d: b.point(s, z) + b.normal(s, z) * np.asarray(out - e - d)[..., None]; bend_ = lambda s, z: deep * (1 - ((s - cs) ** 2 + (z - cz) ** 2) / (hw * hw * 1.03)) - .004; hollow = lambda s, z: .004 + .5 * (bend_(s, z) + np.sqrt(bend_(s, z) ** 2 + .010 ** 2)); split = lambda p: tuple(np.moveaxis(p, -1, 0))  # the bowl runs out into the flat corners without a sharp line
    def bowl(u, v): s, z = np.broadcast_arrays(s0 + (s1 - s0) * u, z0 + (z1 - z0) * v); return split(at(s, z, hollow(s, z)))
    sheet(m, "lamp_reflector", bowl, 56, 50, .0015)
    for S_, Z in (((s1, s0), (z0, z0)), ((s0, s1), (z1, z1)), ((s0, s0), (z0, z1)), ((s1, s1), (z1, z0))):  # the walls look inwards
        def wall(u, v, S_=S_, Z=Z): s, z = np.broadcast_arrays(S_[0] + (S_[1] - S_[0]) * u, Z[0] + (Z[1] - Z[0]) * u); return split(at(s, z, hollow(s, z) * (1 - v)))
        sheet(m, "lamp_reflector", wall, 24, 2, .0010)
    b.patch(m, "lamp_glass", s0, s1, z0, z1, out - .002, .004, (12, 10)); n = b.normal(cs, cz); c = b.point(cs, cz) + n * (out - e - deep); line = lambda *d: [c + n * x for x in d]
    m.tube("bus_black", line(0, .004), [.024, .024], 24); m.tube("aluminium", line(.002, .012, .014), [.0165, .0165, .0120], 24); m.tube("bulb_frost", line(.012, .040, .044), [.0088, .0088, .0080], 20); m.tube("aluminium", line(.040, .058, .062, .063), [.0100, .0100, .0072, .001], 20)
def details(m, b):
    S, M, H, a, w = b.S, b.mid, b.height, b.length / 2, b.width / 2; p = lambda *q, **k: b.patch(m, *q, **k)
    for k in ("lamp_lens", "lamp_chrome", "lamp_amber_bus", "lamp_red_bus"): m.parts.pop(k, None)
    for s in (-1, 1):
        q = lambda u0, u1: tuple(sorted((M + s * u0, M + s * u1))); z = b.sill + .28
        for u in (.77, 1.01): headlight(m, b, *q(u, u + .215), z + .045, z + .235)
        lamp(m, b, *q(1.26, 1.40), z + .045, z + .235, .031, glass="lens_amber")
        r = lambda u0, u1: tuple(sorted(((u0, u1) if s > 0 else (S - u1, S - u0)))); zr = b.sill + .55
        for mat, z0 in (("lens_red", 0), ("lens_amber", .25), ("lens_red", .50)): lamp(m, b, *r(1.02, 1.22), zr + z0, zr + z0 + .205, .024, .05, glass=mat)
        side = b.left if s > 0 else b.right
        for y in (-1.15, .3 if s < 0 else 2.75): lamp(m, b, side(y) - .05, side(y) + .05, b.sill + .60, b.sill + .65, .008, .022, glass="lens_amber", bulb=False)
        # door handle with its keyhole, drip rail, mud flaps
        with m.at(s * (w + .012), -1.20, 1.46): rbox(m, "bus_black", (0, 0, 0), (.030, .19, .050), .010); rbox(m, "bus_black", (s * .016, 0, .004), (.018, .15, .026), .007);
        with m.at(s * (w + .002), -1.05, 1.46, roll=90 * s): m.lathe("aluminium", [(.0, .008), (.012, .008), (.014, .0)][::-1], 20)
        p("paint_green", *sorted((side(-2.2), side(2.85))), 2.705, 2.735, .034, .034, (70, 1)); p("rubber_seal", *sorted((side(-2.2), side(2.85))), 2.688, 2.706, .020, .02, (70, 1))
        for y in b.axles: rbox(m, "rubber_seal", (s * (w - .20), y + .60, .33), (.30, .016, .34), .006); m.box("aluminium", (s * (w - .20), y + .61, .47), (.30, .012, .03))
        [m.tube("aluminium", [(s * (w - .20) + x, y + .620, .47), (s * (w - .20) + x, y + .626, .47)], .009, 8) for y in b.axles for x in (-.1, .1)]
    for s0, s1, z0, z1, kind in b.panes():
        m.tube("rubber_seal", b.loop(s0, s1, z0, z1, .004), .021, 10, uv=.1)
        if kind == "side": m.tube("aluminium", b.loop(s0 + .035, s1 - .035, z0 + .035, z1 - .035, -.002, .05), .010, 8, uv=.1)
        if kind == "side" and s1 - s0 > .75: c = (s0 + s1) / 2; p("aluminium", c - .016, c + .016, z0 + .03, z1 - .03, .010, .02, (1, 8)); p("bus_black", c + .05, c + .075, (z0 + z1) / 2 - .05, (z0 + z1) / 2 + .05, .014, .02, (1, 1))
    # The sheet metal has square openings and the rubber has round corners, so close what is left between the two.
    P_ = b.posts(); near = lambda x, y: abs((x - y + S / 2) % S - S / 2) < .03; t = np.radians(np.linspace(0, 90, 9))
    for s0, s1, z0, z1, kind in b.panes():
        for cs, cz, ds, dz in ((s0, z0, 1, 1), (s1, z0, -1, 1), (s0, z1, 1, -1), (s1, z1, -1, -1)):
            mat = next((k for u, v, k in P_ if near(v if ds > 0 else u, cs)), "bus_livery"); s_, z_ = np.r_[cs, cs + ds * .074 * (1 - np.sin(t))], np.r_[cz, cz + dz * .074 * (1 - np.cos(t))]; F_ = [(0, i, i + 1) for i in range(1, len(t))]; m.mesh(mat, b.point(s_ % S, z_), F_ if ds * dz < 0 else [f[::-1] for f in F_], np.c_[s_ / S, z_ / H], 0, b.normal(s_ % S, z_), True)
    # grille surround and slats, front bumper bolts, number plate frames, step, rail of the sliding door
    m.tube("aluminium", b.loop(M - .57, M + .57, b.sill + .225, b.sill + .455, .020, .03), .011, 8, uv=.1)
    for i in range(6): p("plastic_black", M - .55, M + .55, b.sill + .250 + i * .033, b.sill + .262 + i * .033, .034, .030, (14, 1))
    for u in (-1.22, -.62, .62, 1.22):
        c, n = b.point(M + u, b.sill + .11), b.normal(M + u, b.sill + .11); m.tube("aluminium", [c + n * .020, c + n * .030, c + n * .034], [.020, .019, .012], 14)
    p("aluminium", b.left(.05) - .66, b.left(.05) + .66, b.sill + .052, b.sill + .066, .036, .30, (6, 1)); [p("rubber_seal", b.left(.05) - .62, b.left(.05) + .62, b.sill + .004 + i * .015, b.sill + .010 + i * .015, .037, .01, (6, 1)) for i in range(3)]
    p("aluminium", *sorted((b.left(.80), b.left(2.78))), 1.500, 1.512, .030, .030, (20, 1)); p("aluminium", *sorted((b.left(.80), b.left(2.78))), 1.545, 1.557, .030, .030, (20, 1)); p("rubber_seal", *sorted((b.left(.80), b.left(2.78))), 1.512, 1.545, .010, .01, (20, 1))
    for s0, s1, z0, z1, o in ((M - .235, M + .235, b.sill + .015, b.sill + .185, .036), (.015, .485, b.sill + .195, b.sill + .365, .018)): m.tube("aluminium", b.loop(s0, s1, z0, z1, o, .02, 8), .006, 6, uv=.1)
    # roof ribs, exhaust, aerial
    for x in (-.52, -.26, 0, .26, .52):  # pressed into the sheet metal: round across, and they fade out at both ends
        def rib(u, v, x=x): u, v = np.broadcast_arrays(u, v); c = np.clip(1 - np.abs(2 * u - 1), 0, 1); w = np.clip(np.minimum(v, 1 - v) * 4.1 / .11, 0, 1); return x + (u - .5) * .085, .55 + (v - .5) * 4.1, H - .001 + .017 * c * c * (3 - 2 * c) * w * w * (3 - 2 * w)
        sheet(m, "bus_roof", rib, 10, 150, .002)
    e = np.array([(-.55, 2.2, .30), (-.55, 2.9, .30), (-.56, 3.05, .28), (-.58, 3.24, .24)]); m.tube("steel_rusty", e, .032, 18); m.tube("arch_dark", [e[-1] + (0, .001, 0), e[-1] + (0, -.10, .03)], [.027, .026], 18)
    r = b.point(M + 1.30, 2.30) + b.normal(M + 1.30, 2.30) * .03; m.tube("aluminium", [r, r + (.02, .03, .05), r + (.05, .16, .52), r + (.09, .36, 1.05)], [.010, .008, .005, .003], 8); m.tube("bus_black", [r + (0, 0, -.02), r + (.01, .015, .03)], .020, 12)

def smooth_normals(V, F):
    """Soft normals for a mesh whose seams share the same places."""
    V = np.asarray(V, float); _, back = np.unique(np.round(V, 5), axis=0, return_inverse=True); back = back.ravel(); N = np.zeros((back.max() + 1, 3))
    for f in F:
        for j in range(1, len(f) - 1): a, b_, c = V[f[0]], V[f[j]], V[f[j + 1]]; n = np.cross(b_ - a, c - a); [np.add.at(N, back[i], n) for i in (f[0], f[j], f[j + 1])]
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-14); return N[back]
def mirror_line(k): r = .055; return [(k * (cx + r * math.cos(a)), k * (cz + r * math.sin(a))) for cx, cz, a0 in ((.058, .177, 0), (-.058, .177, 90), (-.058, -.177, 180), (.058, -.177, 270)) for a in np.radians(a0 + np.linspace(0, 90, 10))]
def mirror_shell(m):
    """Moulded housing with a bulging back and a lip around the glass, which looks along +y."""
    rings = [(.0005, -.068), (.02, -.068), (.28, -.0665), (.52, -.062), (.72, -.053), (.86, -.040), (.95, -.021), (.992, .002), (1., .026), (.998, .042), (.984, .0500), (.962, .0520), (.944, .0500), (.936, .0460), (.02, .0460)]; V, F = [], []
    for k, y in rings: q = mirror_line(k); V += [(x, y, z) for x, z in q + q[:1]]
    n = len(V) // len(rings); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(rings) - 1) for j in range(n - 1)]; m.mesh("bus_black", V, F, [(v[0], v[2]) for v in V], 0, smooth_normals(V, F), True)
def cushion(m, mat, c, size, r):
    """Stuffed seat with stitched channels every 9 cm, worn a little unevenly."""
    h = np.array(size, float) / 2; thin = int(np.argmin(h)); run = 0 if size[0] == .86 else int(np.argmax(h)); wide = 3 - thin - run; r = min(h[thin] * .94, .075); k = h - r; n = max(3, round(2 * h[run] / .15)); pitch = 2 * h[run] / n; o = r * np.tan(np.linspace(0, math.pi / 4, 6)); rng_ = np.random.default_rng(int(abs(c[0]) * 100 + h[run] * 1000)); fat = rng_.uniform(.8, 1.2, n + 2); V, NO, F = [], [], []
    seams = np.array([(i + w) * pitch - h[run] for i in range(n) for w in (0, .08, .26, .5, .74, .92)]); inside = {run: seams[np.abs(seams) < k[run] - .004], wide: np.linspace(-k[wide], k[wide], 8)[1:-1], thin: np.linspace(-k[thin], k[thin], 3)[1:-1] if k[thin] > .02 else np.zeros(0)}
    def puff(p):
        q = p - np.clip(p, -k, k); d = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); x = (p[:, run] + h[run]) / pitch; i = np.clip(np.floor(x).astype(int), 0, n); w = np.sin(np.pi * (x - np.floor(x))) ** 2; w = w / (w + .10) * 1.1; side = np.sqrt(np.clip(1 - d[:, run] ** 2, 0, 1)); u = np.clip(p[:, wide] / h[wide], -1, 1)
        a = (w * fat[i] - 1) * .013 * side + .020 * (1 - u ** 2) * np.abs(d[:, thin]) + .004 * np.sin(p[:, run] * 3.1 + c[0] * 7) * side; return p + d * a[:, None]
    for a in range(3):
        i, j = CYCLE[a]; ax = lambda q: np.r_[-(k[q] + o[::-1]), inside[q], k[q] + o]; A, B = ax(i), ax(j)
        for s in (-1, 1):
            p = np.zeros((len(A), len(B), 3)); p[..., a] = s * h[a]; p[..., i] = A[:, None]; p[..., j] = B[None]; q = np.clip(p, -k, k); d = p - q; d /= np.linalg.norm(d, axis=2, keepdims=True); b0 = sum(map(len, V)); w = len(B); V.append((q + d * r).reshape(-1, 3)); NO.append(d.reshape(-1, 3))
            for x in range(len(A) - 1):
                for y in range(w - 1): f = (b0 + x * w + y, b0 + (x + 1) * w + y, b0 + (x + 1) * w + y + 1, b0 + x * w + y + 1); F.append(f if s > 0 else f[::-1])
    V, NO = np.concatenate(V), np.concatenate(NO); t = np.cross(NO, np.where(np.abs(NO[:, 2:]) < .8, [[0, 0, 1.]], [[1., 0, 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); b2 = np.cross(NO, t); e = 2e-4; N = np.cross(puff(V + t * e) - puff(V - t * e), puff(V + b2 * e) - puff(V - b2 * e)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-14); W = puff(V) + np.array(c); m.mesh(mat, W, F, W[:, [run, wide]], 0, N, True)
plain_box = bus.rbox
def hero_box(m, mat, c, size, r=.01, detail=0, along="z", seg=3, sub=0, warp=None):
    if mat == "bench_vinyl": return cushion(m, mat, c, size, r)
    if mat == "bus_black" and tuple(size) == (.22, .10, .46): return mirror_shell(m)
    return plain_box(m, mat, c, size, r, detail, along, max(seg, 5), sub, warp)
def bend(P_, r, limit=14, reach=.12, n=8):
    """Rounds the corners of a line the way a pipe bender does; a coarse ring gets three times the steps."""
    P_ = np.array([tuple(p) for p in P_], float); r = np.full(len(P_), float(r)) if np.isscalar(r) else np.array(r, float)
    if len(P_) < 3: return P_, r
    if np.linalg.norm(P_[0] - P_[-1]) < 1e-6:
        if len(P_) > 30: return P_, r
        q = P_[:-1]; a, c, d = np.roll(q, 1, 0), np.roll(q, -1, 0), np.roll(q, -2, 0); Q = np.stack([.5 * (2 * q + (c - a) * t + (2 * a - 5 * q + 4 * c - d) * t * t + (3 * q - a - 3 * c + d) * t ** 3) for t in (0, 1 / 3, 2 / 3)], 1).reshape(-1, 3); Q = np.concatenate([Q, Q[:1]]); return Q, np.full(len(Q), r[0])
    Q, R_ = [P_[0]], [r[0]]
    for i in range(1, len(P_) - 1):
        u, v = P_[i] - P_[i - 1], P_[i + 1] - P_[i]; a, c = np.linalg.norm(u), np.linalg.norm(v)
        if min(a, c) < 1e-6 or math.degrees(math.acos(max(-1, min(1, u @ v / a / c)))) < limit: Q.append(P_[i]); R_.append(r[i]); continue
        l = min(.46 * a, .46 * c, reach); p, q = P_[i] - u / a * l, P_[i] + v / c * l
        for t in np.linspace(0, 1, n): Q.append((1 - t) ** 2 * p + 2 * t * (1 - t) * P_[i] + t * t * q); R_.append(r[i])
    return np.array(Q + [P_[-1]]), np.array(R_ + [r[-1]])
def wheel(self, m, dual=False):
    """Steel wheel with ten real holes, a brake drum behind them, and a tyre with grooves. The outside faces +x."""
    R = self.R; w = .1375
    with m.at(roll=90):
        g = [(.452, -.108), (.4640, -.092), (.4672, -.070), (.4676, -.0660), (.4560, -.0640), (.4560, -.0520), (.4684, -.0500), (.4700, -.0120), (.4580, -.0095)]; g = g + [(r, -z) for r, z in g[::-1]]
        m.lathe("tyre", [(.285, -.100), (.290, -.118), (.303, -.128), (.312, -.1285), (.330, -.1335), (.372, -.1375), (.410, -.1350), (.436, -.1240)] + g + [(r, -z) for r, z in [(.436, -.1240), (.410, -.1350), (.372, -.1375), (.330, -.1335), (.312, -.1285), (.303, -.128), (.290, -.118), (.285, -.100)]], 112)
        rim = [(.2855, -.11), (.2700, -.10), (.2620, -.05), (.2580, .030), (.2590, .070), (.2640, .096), (.2740, .1120), (.2830, .1200), (.2905, .1235), (.2945, .1220), (.2950, .1160), (.2880, .1080)]; m.lathe("bus_rim", rim[::-1], 96)
        # The disc is a solid ring, so that the holes can be cut out of it.
        face = [(.052, .096), (.080, .098), (.098, .094), (.118, .078), (.135, .062), (.160, .056), (.190, .062), (.222, .070), (.240, .068), (.252, .056), (.2610, .034)]; back = [(r, z - .016) for r, z in face[::-1]]; ring = np.array(face + back)
        k = 80; bm = bmesh.new(); L = [[bm.verts.new((r * math.cos(t), r * math.sin(t), z)) for r, z in ring] for t in np.linspace(0, 2 * np.pi, k, endpoint=False)]
        for i in range(k):
            for j in range(len(ring)): A, B = L[i], L[(i + 1) % k]; q = (j + 1) % len(ring); bm.faces.new((A[j], B[j], B[q], A[q]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("_disc"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("_disc", me); bpy.context.scene.collection.objects.link(o); bm = bmesh.new()
        for i in range(10): t = i * math.pi / 5 + .31; bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.0285, radius2=.0285, depth=.3, matrix=Matrix.Translation((.2035 * math.cos(t), .2035 * math.sin(t), .05)))
        me2 = bpy.data.meshes.new("_holes"); bm.to_mesh(me2); bm.free(); o2 = bpy.data.objects.new("_holes", me2); bpy.context.scene.collection.objects.link(o2); x = o.modifiers.new("b", "BOOLEAN"); x.operation = "DIFFERENCE"; x.solver = "EXACT"; x.object = o2; x = o.modifiers.new("v", "BEVEL"); x.width = .0035; x.segments = 2; x.limit_method = "ANGLE"; x.angle_limit = math.radians(50)
        bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.set_sharp_from_angle(angle=math.radians(50)); e.polygons.foreach_set("use_smooth", [True] * len(e.polygons)); e.calc_loop_triangles(); T = np.array([t.vertices for t in e.loop_triangles]); V = np.array([v.co[:] for v in e.vertices]); NO = np.array([t.split_normals for t in e.loop_triangles]).reshape(-1, 3); X = V[T].reshape(-1, 3)
        key = np.round(np.c_[X, NO], 4); _, first, back_ = np.unique(key, axis=0, return_index=True, return_inverse=True); back_ = back_.ravel(); m.mesh("bus_rim", X[first], [tuple(q) for q in back_.reshape(-1, 3)], X[first][:, :2], 0, NO[first], True); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.objects.remove(o2)
        m.lathe("steel_rusty", [(.242, -.09), (.245, -.02), (.236, .006), (.10, .012), (.001, .012)], 64); m.lathe("bus_rim", [(.056, .070), (.055, .108), (.050, .120), (.036, .128), (.016, .132), (.0005, .133)], 40)
        for i in range(5):
            t = i * 2 * math.pi / 5 + .2; c, s = .0775 * math.cos(t), .0775 * math.sin(t)
            with m.at(c, s, .094, turn=17 * i): m.lathe("aluminium", [(.0165, -.004), (.0165, .003), (.0140, .005)], 24); V = [(.0135 * math.cos(q), .0135 * math.sin(q)) for q in np.arange(6) * math.pi / 3]; [m.quad("aluminium", (*V[j], .004), (*V[(j + 1) % 6], .004), (*V[(j + 1) % 6], .019), (*V[j], .019)) for j in range(6)]; m.mesh("aluminium", [(x * .93, y * .93, .0205) for x, y in V], [range(6)], V); [m.quad("aluminium", (*V[j], .019), (*V[(j + 1) % 6], .019), (V[(j + 1) % 6][0] * .93, V[(j + 1) % 6][1] * .93, .0205), (V[j][0] * .93, V[j][1] * .93, .0205)) for j in range(6)]; m.lathe("steel_rusty", [(.0075, .018), (.0075, .031), (.006, .033), (.0004, .033)], 14)
        m.tube("rubber_seal", [(.248, 0, .055), (.243, 0, .085), (.236, 0, .105)], [.008, .007, .006], 12); m.tube("aluminium", [(.236, 0, .105), (.234, 0, .112)], .0055, 10)
        rbox(m, "lead", (.268 * math.cos(2.1), .268 * math.sin(2.1), .092), (.012, .040, .016), .003)  # balancing weight

PLAIN.update({"paint_green": ("#1f7f63", 0, .3, {}), "rubber_seal": ("#17171a", 0, .8, {}), "lamp_glass": ("#e9eef2", 0, .04, dict(alpha=.16)), "lens_amber": ("#e0700f", 0, .06, dict(alpha=.80)), "lens_red": ("#a80f0c", 0, .06, dict(alpha=.84)), "lamp_reflector": ("#d8dcde", 1, .10, {}), "bulb_frost": ("#e6e3da", 0, .25, {}), "steel_rusty": ("#6b4a35", .5, .75, {}), "lead": ("#7c7f83", .8, .6, {})})
GOT = {}
def cabin(b, plain):
    """The cabin of angkot.py; its floor and bench bases ran through the wheels, so both are rebuilt around the arches."""
    def make(m):
        plain(m); F = b.floor; r = b.R + .10; [m.parts.pop(k, None) for k in ("bus_floor", "powder_black")]; cuts = [-2.5] + [v for y in b.axles for v in (y - r, y + r)] + [2.9]
        for i, (y0, y1) in enumerate(zip(cuts, cuts[1:])): m.box("bus_floor", (0, (y0 + y1) / 2, F - .03), (1.04 if i % 2 else 2.36, y1 - y0, .06))
        a, c = b.axles[1] - r, b.axles[1] + r
        for s, y0 in ((-1, -.75), (1, .95)):
            for q0, q1, z0 in ((y0 + .05, a, 0), (a, 2.7, .43)): m.box("powder_black", (s * .98, (q0 + q1) / 2, F + (z0 + .5) / 2), (.34, q1 - q0, .5 - z0))
        # Boxes over the wheels: without them the road shows through the cabin.
        r2 = b.R + .099; t = np.linspace(math.asin((F - .01 - b.R) / r2), math.pi - math.asin((F - .01 - b.R) / r2), 44); k = len(t)
        for y in b.axles:
            for s in (-1, 1):
                x1, x0 = s * (b.width / 2 - .734), s * (b.width / 2 - .05); A = [(y - r2 * math.cos(q), b.R + r2 * math.sin(q)) for q in t]; V = [(x, *q) for x in (x1, x0) for q in A]; f = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]
                m.mesh("powder_black", V, f if s < 0 else [q[::-1] for q in f], [(p[0], p[1]) for p in V], 0, [(0, -math.cos(q), math.sin(q)) for _ in (0, 1) for q in t], True); w_ = [(x1, *q) for q in A]; m.mesh("powder_black", w_ if s < 0 else w_[::-1], [range(k)], [(p[1], p[2]) for p in w_]); m.tube("powder_black", w_, .012, 8)
    return make
def capture(name, b, extra, info, views=(), zoom=1.0): GOT.update(name=name, b=b, extra=extra, info=info)
def load_design():
    bus.Bus, bus.export_bus, bus.Canvas, bus.rbox = HeroBus, capture, SharpCanvas, hero_box; HeroBus.wheel = wheel
    path = f"{REPO}/tools/vehicles/angkot.py"; exec(compile(open(path).read(), path, "exec"), {"__file__": path, "__name__": "angkot"}); return GOT["b"], GOT["extra"], GOT["info"]
class HeroModel(Model):
    """Remembers which faces come with a usable unwrapping: the sides of tubes."""
    chart = False
    def mesh(self, mat, V, F, UV, detail=0, normals=None, smooth=False):
        if mat == "mirror_glass" and len(V) == 4: V = [(x, .0485, z) for x, z in mirror_line(.94)[::-1]]; F = [range(len(V))]; UV = [(x, z) for x, _, z in V]; normals = None
        super().mesh(mat, V, F, UV, detail, normals, smooth); self.parts[mat].setdefault("c", []).extend([self.chart and smooth] * len(F))
    def tube(self, mat, pts, r, seg=10, *a, **k): pts, r = bend(pts, r); self.chart = True; super().tube(mat, pts, r, max(seg, 16) if max(r) > .019 and len(pts) < 90 else seg, *a, **k); self.chart = False
def parts(b, extra):
    """[(name, Model, position)], like export_bus, with one wheel to paint and its place on every corner."""
    def one(make): m = HeroModel(0); m.M = Matrix.Scale(b.scale, 4); make(m); return m
    half = b.width / 2 - .19; return dict(bodywork=one(lambda m: (b.body(m), extra(m), details(m, b))), cabin=one(cabin(b, b.cabin)), wheel=one(lambda m: b.wheel(m))), {f"wheel_{side}_{end}": (s * half * b.scale, y * b.scale, b.R * b.scale) for end, y in zip(("front", "rear"), b.axles) for side, s in (("left", 1), ("right", -1))}
