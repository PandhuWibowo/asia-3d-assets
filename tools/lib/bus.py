"""Buses. The body is one skin: s runs along the outline (counter-clockwise from above, starting at the middle of
the rear), z runs up. Traffic keeps left, so the doors are on the left (+x). The front faces -Y."""
from interior import *
PLAIN.update({"bus_roof": ("#e8e6df", 0, .3, dict(coat=1)), "bus_black": ("#0d0f11", 0, .15, {}), "bus_glass": ("#141c20", 0, .04, dict(alpha=.60)), "bus_inner": ("#b9b6ac", 0, .7, {}), "bus_floor": ("#4c4f52", 0, .8, {}), "bus_seat": ("#27476b", 0, .9, {}), "bus_seat_top": ("#c8662f", 0, .9, {}), "tyre": ("#17171a", 0, .9, {}),
    "bus_rim": ("#c3c6c9", 1, .3, {}), "lamp_lens": ("#f3f6f8", 0, .05, dict(glow=.9)), "lamp_chrome": ("#cfd3d6", 1, .15, {}), "lamp_red_bus": ("#b4120e", 0, .12, dict(glow=.5)), "lamp_amber_bus": ("#e8821a", 0, .15, dict(glow=.4)), "rail_yellow": ("#d9b02a", .2, .4, {}), "arch_dark": ("#141416", 0, .95, {})})
class Bus:
    def __init__(self, length=12.0, width=2.5, height=3.55, belt=1.75, top=2.85, sill=.36, front=(1.15, 2.95), axles=(-3.35, 2.75), R=.50, doors=(), lean=.34, floor=1.25, pitch=1.45, city=False, corner=.42, scale=1.0, open_doors=False, coach=True):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"}); a, b, c = length / 2, width / 2, corner; pts = []; add = lambda *p: pts.append(p)
        arc = lambda cx, cy, t0: [add(cx + c * math.cos(t), cy + c * math.sin(t)) for t in np.radians(t0 + np.linspace(0, 90, 13))]
        add(0, a); arc(-b + c, a - c, 90); arc(-b + c, -a + c, 180); arc(b - c, -a + c, 270); arc(b - c, a - c, 0); add(0, a); P_ = np.array(pts); q = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; self.P, self.q, self.S = P_, q, q[-1]
        self.right = lambda y: float(b - c + math.pi / 2 * c + (a - c - y)); self.left = lambda y: self.S - self.right(y); self.mid = self.S / 2
    def point(self, s, z):
        """Point on the skin."""
        s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); s = np.clip(s, 0, self.S); x, y = np.interp(s, self.q, self.P[:, 0]), np.interp(s, self.q, self.P[:, 1]); a, b, H = self.length / 2, self.width / 2, self.height
        r = .30; k = np.clip((z - (H - r)) / r, 0, 1); inset = .55 * (1 - np.sqrt(np.maximum(1 - k ** 2, 0))) + .035 * np.clip((z - self.belt) / 1.5, 0, 1) + .03 * np.clip((.75 - z) / .4, 0, 1) ** 2; x = x * (1 - inset / b); y = y * (1 - inset / a)
        w = np.clip((-y - (a - 1.3)) / 1.3, 0, 1); bow = .16 * (1 - np.clip(np.abs(x) / b, 0, 1) ** 2) * w; t = np.clip((z - 1.0) / (H - 1.0), 0, 1); y = y - bow + self.lean * t ** 1.5 * w; v = np.clip((y - (a - 1)) / 1, 0, 1); y = y + .05 * (1 - (x / b) ** 2) * v - .10 * t ** 2 * v; return np.stack([x, y, z], -1)
    def normal(self, s, z):
        e = .004; n = np.cross(self.point(np.asarray(s) + e, z) - self.point(np.asarray(s) - e, z), self.point(s, np.asarray(z) + e) - self.point(s, np.asarray(z) - e)); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
    def patch(self, m, mat, s0, s1, z0, z1, out=.008, thick=.02, n=(8, 3), detail=0, slant=0.0):
        """Raised plate that follows the skin; slant shifts the upper edge along s."""
        def f(u, v): s, z = s0 + (s1 - s0) * u + slant * v, z0 + (z1 - z0) * v; return tuple(np.moveaxis(self.point(s, z) + self.normal(s, z) * out, -1, 0))
        sheet(m, mat, f, *n, thick, detail)
    def low(self, s):
        """Lower edge of the skin, with the wheel arches cut in."""
        s = np.asarray(s, float); z = np.full(s.shape, self.sill); r = self.R + .085
        for y in self.axles:
            for c in (self.right(y), self.left(y)): d = np.abs(s - c); z = np.where(d < r, np.maximum(z, self.R + np.sqrt(np.maximum(r * r - d * d, 0))), z)
        return z
    def zone(self, s):
        """(kind, lower edge of the glass, upper edge) at s."""
        for c, w, z in self.doors:
            if abs(s - c) < w / 2: return "door", self.sill + .10, self.top
        if abs(s - self.mid) < self.width / 2 - self.corner + .52: return "front", *self.front
        if min(s, self.S - s) < self.width / 2 - self.corner + .12: return "rear", 2.05 if self.coach else self.belt, self.top - .12
        return "side", self.belt, self.top
    def body(self, m):
        S = self.S; lev = m.level; step = (.30, .6, 1.2)[lev]; E = [0, S]; front = self.width / 2 - self.corner + .52; rear = self.width / 2 - self.corner + .12; edge = [self.mid - front, self.mid + front, rear, S - rear]
        for c, w, _ in self.doors: edge += [c - w / 2, c + w / 2, c - .02, c + .02]
        for e in edge: E += [e - .012, e + .012]
        pillars = []; lo, hi = self.right(self.length / 2 - .95), self.right(-self.length / 2 + 1.25)
        for c in np.arange(lo, hi, self.pitch):
            for q in (c, S - c):
                if self.zone(q)[0] == "side": pillars.append(q); E += [q - .035, q + .035]
        for y in self.axles:
            for c in (self.right(y), self.left(y)): E += list(c - (self.R + .085) * np.cos(np.linspace(0, np.pi, (25, 13, 7)[lev])))
        E += list(np.arange(0, S, step)); c = self.width / 2 - self.corner; k = math.pi / 2 * self.corner
        for a in (c, self.mid - c - k, self.mid + c, S - c - k): E += list(a + np.linspace(0, k, (9, 5, 3)[lev]))
        E += list(self.mid + np.linspace(-c, c, (9, 5, 3)[lev])); E = np.unique(np.round(E, 4)); keep = [0]
        for i in range(1, len(E)):
            if E[i] - E[keep[-1]] > .004: keep.append(i)
        E = E[keep]; E[-1] = S; Z = np.array([self.zone(s)[1:] for s in E]); low = self.low(E); b0 = np.maximum(Z[:, 0], low + .02); b1 = Z[:, 1]; H = self.height; roof = H - .30 + .30 * np.sin(np.linspace(0, np.pi / 2, (8, 5, 3)[lev] + 1)); nb, ng = (5, 3, 2)[lev], (4, 2, 1)[lev]
        R = [low + (b0 - low) * t for t in np.linspace(0, 1, nb + 1)] + [b0 + (b1 - b0) * t for t in np.linspace(0, 1, ng + 1)[1:]] + [np.full(len(E), z) for z in roof]; R = np.array(R); Q = self.point(E[None], R); N = self.normal(E[None], R); k = len(E); cells = {}
        for i in range(len(R) - 1):
            for j in range(k - 1):
                if self.open_doors and i < nb + ng and self.zone((E[j] + E[j + 1]) / 2)[0] == "door": continue
                s = (E[j] + E[j + 1]) / 2; kind = self.zone(s)[0]; near = any(abs(s - p) < .036 for p in pillars) or any(abs(s - e) < .0125 for e in edge) or any(abs(s - c) < .021 for c, _, _ in self.doors)
                if i < nb: mat = "bus_livery"
                elif i < nb + ng: mat = "bus_black" if near else "bus_glass"
                elif i == nb + ng: mat = "bus_black" if kind == "front" or (kind != "rear" and self.city) else "bus_livery"
                else: mat = "bus_livery" if R[i][j] < H - .12 else "bus_roof"
                cells.setdefault(mat, []).append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
        V, NO = Q.reshape(-1, 3), N.reshape(-1, 3); UV = np.stack([np.broadcast_to(E / S, R.shape), R / H], -1).reshape(-1, 2)
        for mat, F in cells.items():
            use = np.unique(np.array(F)); back = np.full(len(V), -1); back[use] = np.arange(len(use)); m.mesh(mat, V[use], [tuple(back[list(f)]) for f in F], UV[use], 0, NO[use], True)
            if mat not in ("bus_glass",) and lev < 2: m.mesh("bus_inner", V[use] - NO[use] * .045, [tuple(back[list(f)])[::-1] for f in F], UV[use] * 10, 0, -NO[use], True)
        top = Q[-1][:-1]; m.mesh("bus_roof", top, [range(len(top))], top[:, :2]); top = top - (0, 0, .05); m.mesh("bus_inner", top[::-1], [range(len(top))], top[::-1, :2], 1)
        b = self.width / 2; seg = (16, 9, 5)[lev]
        for y in self.axles:  # wheel arches
            r = self.R + .085; T = np.linspace(0, np.pi, seg); O = [(y - r * math.cos(t), self.R + r * math.sin(t)) for t in T]; O = [(p, max(q, self.sill)) for p, q in [(y - r, self.sill)] + O + [(y + r, self.sill)]]
            for s in (-1, 1):
                x0, x1 = s * (b - .035), s * (b - .72)
                for (p, q), (u, v) in zip(O, O[1:]): f = [(x0, p, q), (x0, u, v), (x1, u, v), (x1, p, q)]; m.quad("arch_dark", *(f if s < 0 else f[::-1]))
                f = [(x1, p, q) for p, q in O]; m.mesh("arch_dark", f if s > 0 else f[::-1], [range(len(f))], [(q[1], q[2]) for q in f])
        self.underbody(m)
    def underbody(self, m):
        ys = [-self.length / 2 + .35] + [v for y in self.axles for v in (y - self.R - .1, y + self.R + .1)] + [self.length / 2 - .2]
        for a, c in zip(ys[::2], ys[1::2]): m.box("arch_dark", (0, (a + c) / 2, self.sill + .12), (self.width - .12, c - a, .2))
        m.box("arch_dark", (0, (self.axles[0] + self.axles[1]) / 2, self.sill + .3), (1.05, self.length - 1.2, .2))
    def cabin(self, m):
        if m.level == 2: return
        a = self.length / 2; F = self.floor; m.box("bus_floor", (0, .1, F - .03), (self.width - .12, self.length - .9, .06)); y0 = -a + 2.55; rows_ = int((a - .75 - y0) / .80) + 1
        def seat(x, y, turn=0):
            with m.at(x, y, F, turn=turn):
                rbox(m, "bus_seat", (0, 0, .42), (.44, .44, .12), .04, seg=1); [rbox(m, "bus_seat", (0, .235, .78), (.44, .10, .64), .04, seg=1)]; rbox(m, "bus_seat_top", (0, .245, 1.10), (.40, .095, .17), .04, 1, seg=1); m.box("powder_black", (0, .02, .18), (.34, .06, .36), 1)
        for i in range(rows_):
            y = y0 + i * .80
            for x in (-.98, -.52, .52, .98):
                if self.city and x > 0 and any(abs(self.point(c, 1.0)[1] - y) < w / 2 + .35 for c, w, _ in self.doors): continue
                seat(x, y)
        seat(-.62, -a + 1.35); rbox(m, "plastic_black", (0, -a + .62, F + .32 if not self.city else F + .5), (self.width - .5, .42, .36), .08); w = m.at(-.62, -a + .93, F + .72, tilt=-58 + 90); w.__enter__(); w2 = m.at(tilt=-60); w2.__enter__(); t = np.linspace(0, 2 * np.pi, 25); m.tube("plastic_black", [(.22 * math.cos(q), .22 * math.sin(q), 0) for q in t], .014, 8, caps=False); [m.tube("plastic_black", [(0, 0, 0), (.22 * math.cos(q), .22 * math.sin(q), 0)], .012, 6, 1) for q in (0, 2.2, 4.1)]; w2.__exit__(None, None, None); w.__exit__(None, None, None)
        for s in (-1, 1): m.tube("rail_yellow" if self.city else "aluminium", [(s * .34, y0, 2.02 if self.city else F + 1.75), (s * .34, a - .8, 2.02 if self.city else F + 1.75)], .016, 8, 1); m.box("bus_inner", (s * .98, .6, F + 1.72), (.40, self.length - 3.2, .10), 1) if not self.city else [m.tube("rail_yellow", [(s * .34, y, F), (s * .34, y, self.height - .2)], .016, 8, 1) for y in np.arange(y0 - .3, a - 1, 2.4)]
    def wheel(self, m, dual=False):
        """Wheel around the origin, outside facing +x."""
        R = self.R; w = .275
        with m.at(roll=90):
            def one(z0): m.lathe("tyre", [(R * .60, z0 - w / 2 + .02), (R * .72, z0 - w / 2), (R * .93, z0 - w / 2 + .012), (R * .985, z0 - w / 2 + .045), (R, z0 - w / 4), (R, z0 + w / 4), (R * .985, z0 + w / 2 - .045), (R * .93, z0 + w / 2 - .012), (R * .72, z0 + w / 2), (R * .60, z0 + w / 2 - .02)], 48)
            one(0); dual and one(-.33); q = -.04 if dual else .02
            m.mesh("bus_rim", *lathe_up([(0, q + .108), (.06, q + .105), (.095, q + .085), (.10, q + .02), (R * .34, q + .015), (R * .36, q), (R * .55, q + .02), (R * .58, w / 2 - .03), (R * .615, w / 2 - .012)], 48 >> m.level))
            for i in range(10): t = i * math.pi / 5; m.tube("powder_grey", [(.17 * math.cos(t), .17 * math.sin(t), q + .012), (.17 * math.cos(t), .17 * math.sin(t), q + .045)], .014, 6, 1)
            for i in range(10): t = i * math.pi / 5; c, s = math.cos(t + .31), math.sin(t + .31); r = R * .455; n = 10 >> m.level; V = [(c * r + .030 * math.cos(u), s * r + .030 * math.sin(u), q + .0125) for u in np.linspace(0, 2 * np.pi, max(5, n), endpoint=False)]; m.mesh("arch_dark", V, [range(len(V))], [(v[0], v[1]) for v in V], 1)
            m.mesh("arch_dark", *disc_down(R * .62, -w / 2 + .03, 24 >> m.level))
def lathe_up(line, seg):
    """Disc-like turned shape seen from +z; the line runs from the centre outwards."""
    L = np.array(line, float); T = np.gradient(L, axis=0); V, NO, UV = [], [], []; k = seg + 1
    for (r, z), (dr, dz) in zip(L, T):
        q = math.hypot(dr, dz) or 1
        for j in range(k): t = 2 * math.pi * j / seg; V.append((r * math.cos(t), r * math.sin(t), z)); NO.append((-dz / q * math.cos(t), -dz / q * math.sin(t), dr / q)); UV.append((r * math.cos(t), r * math.sin(t)))
    return V, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(L) - 1) for j in range(seg)], UV, 0, NO, True
def disc_down(r, z, seg): t = np.linspace(0, 2 * np.pi, max(8, seg), endpoint=False)[::-1]; return np.c_[r * np.cos(t), r * np.sin(t), np.full(len(t), z)], [range(len(t))], np.c_[r * np.cos(t), r * np.sin(t)]
def plate_art():
    c = Canvas(512, 176, "#ece9e0"); c.rect(8, 8, 504, 168, "#1a1a1a"); c.rect(14, 14, 498, 162, "#f0c419"); c.text("XX 7025 YZ", 256, 105, 74, "#141414", .02, fit=450); c.text("12.29", 256, 36, 24, "#141414", .01); return c
label("bus_plate", plate_art, .5)
def export_bus(name, b, extra, info, views=((38, 8), (-142, 12), (0, 5), (90, 4)), zoom=1.0):
    folder = f"{sys_assets()}/vehicles/{name}"; os.makedirs(folder, exist_ok=True); half = b.width / 2 - .19; P_ = [("bodywork", lambda m: (b.body(m), extra(m)), (0, 0, 0)), ("cabin", b.cabin, (0, 0, 0))]
    for part, loc in getattr(b, "wheel_places", ()): P_.append((part, b.wheel, loc))
    for w, y in () if hasattr(b, "wheel_places") else zip(("front", "rear"), getattr(b, "wheel_axles", b.axles)):
        for side, s in (("left", 1), ("right", -1)):
            def make(m, s=s, dual=w == "rear" and b.coach):
                with m.at(turn=0 if s > 0 else 180): b.wheel(m, dual)
            P_.append((f"wheel_{side}_{w}", make, (s * half, y, b.R)))
    counts = []
    for level in ((0,) if FAST else (2, 1, 0)):
        root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); obs = []
        for part, make, loc in P_:
            m = Model(level); m.M = Matrix.Scale(b.scale, 4); make(m)
            if m.parts: o = m.finish(part); o.name = part; o.location = Vector(loc) * b.scale; o.parent = root; obs.append(o)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs + [root]]; bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{'_lod%d' % level if level else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_vertex_color="NONE"); counts.insert(0, sum(map(triangles, obs))); names = [o.name for o in obs]
        if level: [bpy.data.objects.remove(o) for o in obs + [root]]
    bpy.context.view_layer.update(); v = np.array([tuple(o.matrix_world @ q.co) for o in obs for q in o.data.vertices]); lo, hi = v.min(0), v.max(0); d = hi - lo; info = dict(name=name, **info, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[0], **{f"triangles_lod{i}": c for i, c in enumerate(counts) if i}, parts=names, material=sorted({x.name for o in obs for x in o.data.materials}))
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); B = float(np.linalg.norm(d)); k = outdoors(B)
    for i, f in enumerate(views): photo(k, f"{folder}/preview{'_%d' % i if i else ''}.png", f, (lo + hi) / 2, B * (1.05 if f[0] == 0 else 1.48) / zoom)
    print("ASSETS", name, counts, info["size_m"])
def bus_details(m, b):
    """Lamps, bumpers, mirrors, wipers, plates, and the air conditioner."""
    M, S, p, a, H = b.mid, b.S, lambda *q, **k: b.patch(m, *q, **k), b.length / 2, b.height; c = b.width / 2
    p("bus_black", M - c - .18, M + c + .18, b.sill, b.sill + .20, .022, .05, (20, 3)); p("plastic_black", M - .55, M + .55, b.sill + .24, b.sill + .44, .010, .02, (8, 2))
    for i in range(3): p("aluminium", M - .52, M + .52, b.sill + .27 + i * .055, b.sill + .285 + i * .055, .016, .01, (8, 1), 1)
    for s in (-1, 1):
        q = lambda u0, u1: (M + s * u0, M + s * u1)[::s]; z = b.sill + .28
        p("bus_black", *q(.72, 1.42), z, z + .27, .010, .02, (10, 3)); [p("lamp_chrome", *q(u, u + .20), z + .05, z + .22, .014, .01, (4, 3), 1) for u in (.78, 1.01)]; [p("lamp_lens", *q(u + .025, u + .175), z + .07, z + .20, .020, .01, (4, 3)) for u in (.78, 1.01)]; p("lamp_amber_bus", *q(1.25, 1.39), z + .06, z + .21, .016, .01, (4, 2)); p("lamp_lens", *q(.76, 1.22), z + .243, z + .258, .016, .01, (6, 1), 1)
        r = lambda u0, u1: tuple(sorted(((u0, u1) if s > 0 else (S - u1, S - u0)))); zr = b.sill + .55
        p("bus_black", *r(.98, 1.26), zr - .02, zr + .74, .010, .02, (6, 4)); [p(mat, *r(1.01, 1.23), zr + z0, zr + z0 + .20, .018, .01, (4, 3)) for mat, z0 in (("lamp_red_bus", 0), ("lamp_amber_bus", .25), ("lamp_red_bus", .50))]
        side = (lambda y: b.left(y)) if s > 0 else (lambda y: b.right(y)); [p("lamp_amber_bus", side(y) - .05, side(y) + .05, b.sill + .42, b.sill + .46, .012, .01, (1, 1), 2) for y in getattr(b, "side_lamps", {}).get(s, np.arange(-a + 2, a - 1, 1.9)) if all(abs(y - x) > b.R + .3 for x in b.axles)]
        arm = np.array(b.point(M + s * 1.12, H - .55)); t = [arm, arm + (s * .16, -.22, .10), arm + (s * .26, -.40, .02), arm + (s * .27, -.42, -.22)] if not b.city else [arm + (0, 0, -.25), arm + (s * .15, -.14, -.14), arm + (s * .24, -.20, -.22), arm + (s * .25, -.20, -.36)]; m.tube("bus_black", t, .022, 10); e = t[-1]
        with m.at(e[0], e[1], e[2] - .18, turn=-14 * s): rbox(m, "bus_black", (0, 0, 0), (.22, .10, .46), .035); m.mesh("mirror_glass", [(.09, .0505, -.2), (-.09, .0505, -.2), (-.09, .0505, .2), (.09, .0505, .2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 1)
        w0, z0 = M + s * .55, b.front[0] + .02; Q = [tuple(b.point(u, z) + b.normal(u, z) * .035) for u, z in ((w0, z0), (w0 - .45, z0 + .42), (w0 - .52, z0 + .50))]; m.tube("plastic_black", Q[:2], .010, 6, 1); Q = [tuple(b.point(u, z) + b.normal(u, z) * .02) for u, z in ((w0 - .12, z0 + .08), (w0 - .78, z0 + .74))]; m.tube("plastic_black", Q, .008, 6, 1)
    p("bus_plate", M - .23, M + .23, b.sill + .02, b.sill + .18, .034, .006, (4, 1)); p("bus_plate", .02, .48, b.sill + .20, b.sill + .36, .016, .006, (4, 1)); [p("plastic_black", u0, u1, b.sill, b.sill + .16, .025, .05, (12, 2)) for u0, u1 in ((0, c + .2), (S - c - .2, S))]
    for u0, u1 in ((.0, .80), (S - .80, S)) if b.coach else (): p("bus_black", u0, u1, 1.18, 1.75, .006, .01, (4, 3), 1); [p("plastic_grey", u0 + .02, u1 - .02, 1.22 + i * .062, 1.24 + i * .062, .012, .01, (4, 1), 2) for i in range(8)]
    if b.coach: rbox(m, "bus_roof", (0, 1.2 if not b.city else -.6, H + .07), (1.7, 2.9, .22), .08, seg=2)
    for y in (-.75, 0, .75) if b.coach else ():
        with m.at(0, (1.2 if not b.city else -.6) + y, H + .181): m.mesh("plastic_black", *lathe_up([(0, .001), (.27, .001), (.29, .012), (.31, 0)], 28 >> m.level)[:3], 1)
    for k, w, _ in () if b.open_doors else b.doors:
        [p("bus_black", k + e * w / 2 - .025, k + e * w / 2 + .025, b.sill, b.top, .010, .02, (1, 10)) for e in (-1, 1)]; p("bus_black", k - .02, k + .02, b.sill, b.top, .010, .02, (1, 10), 1); p("aluminium", k - w / 2, k + w / 2, b.sill, b.sill + .03, .02, .03, (3, 1), 1); [p("aluminium", k + e * .07 - .012, k + e * .07 + .012, 1.05, 1.55, .035, .02, (1, 4), 1) for e in (-1, 1)]

class Pickup(Bus):
    """Cab-over pickup: the skin covers the cab only, the load bed is separate. axles holds the front axle twice."""
    def underbody(self, m): m.box("arch_dark", (0, 2.0, .62), (.9, 5.0, .22)); m.box("arch_dark", (0, -self.length / 2 + .75, self.sill + .12), (self.width - .5, .5, .2))
