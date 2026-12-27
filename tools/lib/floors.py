"""Hero floors: tiles, boards, and carpet squares are pieces of their own, a little uneven, with soft edges and real joints between them.
One picture covers the whole slab, so no two tiles are alike, and it repeats without a visible join. Used by tools/hero/shapes/floor_*.py."""
from release import *
from ground import *
class Slab(Plan): tile = True
def tone(c, f): """Darker (f < 0) or lighter."""; return c * (1 + f) if f < 0 else c + (1 - c) * f
def shaded(c, k): return np.clip(np.multiply.outer(k, c) if np.ndim(c) == 1 else c * k[..., None], 0, 1).astype(F32)
def chance(n, seed): return np.random.default_rng(seed).random((n, 6))
def specks(w, size, seed, share=.5, r=(.08, .3)):
    """Scattered round dots: how much of the pixel is dot, and a number for each."""
    x, y, d, (a, b, c) = w.cells(size, seed, 3, .8); q = size * (r[0] + (r[1] - r[0]) * b * b); return ss(d, q, q * .55 - .5 / w.px) * (a < share), c
def lines(w, wide, seed, thin, share=0., bend=.35, octaves=5):
    """Fine lines that wander over the floor, like cracks and veins: 1 in the middle of a line."""
    q = 2 * w.noise(wide, seed, octaves, .52); slope = np.hypot(*np.gradient(q, 1 / w.px)); return ss(np.abs(q) / np.maximum(slope, .6 / wide), max(thin, .9 / w.px), max(thin, .9 / w.px) * .25) * ss(2 * w.noise(wide * 1.7, seed + 40, 2), share, share + bend)
class Floor:
    """wide x long metres. gap = width of the joints, soft = radius of the edges, deep = how far the joint lies below the tiles, uneven = how much the corners of the tiles differ in height. turn = True lays the floor the other way round."""
    gap, soft, deep, thick, uneven, turn, name = .003, .0012, .0016, .02, .00025, False, "floor"
    def __init__(f, wide, long, seed=1): f.plan, f.seed = Slab(wide, long), seed; f.pieces = np.asarray(f.lay(), float); f.lift = (chance(len(f.pieces), seed + 5)[:, :5] - .5) * (2, 2, 2, 2, 1) * f.uneven
    def grid(f, cols, rows):
        """All pieces of a floor with straight joints: x0, x1, y0, y1."""
        a, b = f.plan.wide / cols, f.plan.long / rows; J, I = np.mgrid[0:rows, 0:cols]; x, y = -f.plan.wide / 2 + a * I.ravel(), -f.plan.long / 2 + b * J.ravel(); return np.c_[x, x + a, y, y + b]
    def shape(f):
        """Every piece with rounded edges. What sticks out on one side of the slab comes back on the other side, cut straight, so that slabs join."""
        W, L, P = f.plan.wide / 2, f.plan.long / 2, []
        for i, (x0, x1, y0, y1) in enumerate(f.pieces):
            for dx in (-2 * W, 0, 2 * W):
                for dy in (-2 * L, 0, 2 * L):
                    a, b, c, d = max(x0 + dx, -W), min(x1 + dx, W), max(y0 + dy, -L), min(y1 + dy, L)
                    if b - a > 1e-5 and d - c > 1e-5: P.append((a, b, c, d, i, dx, dy, a <= x0 + dx + 1e-9, b >= x1 + dx - 1e-9, c <= y0 + dy + 1e-9, d >= y1 + dy - 1e-9))
        P = np.array(P, float); n = pick(4, 2, 1, 1); g = f.gap / 2; i = P[:, 4].astype(int); x0, x1, y0, y1 = f.pieces[i].T + np.array([P[:, 5], P[:, 5], P[:, 6], P[:, 6]]); lift = f.lift[i]; free = P[:, 7:11]; sub = pick(4, 1, 1, 1) if f.uneven else 1; rows, out = [], []
        def height(x, y): u, v = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0); a, b, c, d, e = lift.T; return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v + e
        for d, z in [(g, -f.deep - .0004)] + [(g + f.soft * (1 - math.cos(a)), -f.soft * (1 - math.sin(a))) for a in np.linspace(0, np.pi / 2, n + 1)]:
            a, b, c, e = P[:, 0] + d * free[:, 0], P[:, 1] - d * free[:, 1], P[:, 2] + d * free[:, 2], P[:, 3] - d * free[:, 3]; corner = [(a, c), (b, c), (b, e), (a, e)]; ring = []
            for k in range(4):
                for s in range(sub): (px, py), (qx, qy) = corner[k], corner[(k + 1) % 4]; x, y = px + (qx - px) * s / sub, py + (qy - py) * s / sub; ring.append(np.stack([x, y, height(x, y) + z], 1))
            rows.append(ring)
        m = 4 * sub
        for a, b in zip(rows, rows[1:]):
            for k in range(m): j = (k + 1) % m; out += [np.stack([a[k], a[j], b[j]], 1), np.stack([a[k], b[j], b[k]], 1)]
        x, y = (P[:, 0] + P[:, 1]) / 2, (P[:, 2] + P[:, 3]) / 2; mid = np.stack([x, y, height(x, y)], 1); out += [np.stack([rows[-1][k], rows[-1][(k + 1) % m], mid], 1) for k in range(m)]; return np.concatenate(out)
    def build(f):
        a, b, z0, z1 = f.plan.wide / 2, f.plan.long / 2, -f.thick, -f.deep; s = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1); c = np.array([(-a, -b), (a, -b), (a, b), (-a, b)]); lay = lambda P, N: np.stack([(P[..., 1] + a) / (2 * a), (b - P[..., 0]) / (2 * b)], -1)  # Blender's x, y, z to forward, right, up
        bed = np.array([[(*c[0], z1), (*c[1], z1), (*c[2], z1)], [(*c[0], z1), (*c[2], z1), (*c[3], z1)]]); side = [[(*c[0], z0), (*c[2], z0), (*c[1], z0)], [(*c[0], z0), (*c[3], z0), (*c[2], z0)]]
        for i in range(4): p, q = c[i], c[(i + 1) % 4]; side += [[(*p, z0), (*q, z0), (*q, z1)], [(*p, z0), (*q, z1), (*p, z1)]]
        e = Piece(s(np.array(side)), "screed", smooth=20).uv(lambda P, N: np.where((np.abs(N[..., 2]) > .5)[..., None], P[..., [1, 0]], np.stack([P[..., 0] + P[..., 1], P[..., 2]], -1)) / .4); q = bag(Piece(s(f.shape()), f.name, smooth=50).uv(lay), *([Piece(s(bed), f.name).uv(lay)] if f.deep else []), e).move(0, 0, f.thick); return q.turn(90, (0, 0, 1)) if f.turn else q
    def where(f, w):
        """Number of the piece under every pixel, the place in it from 0 to 1, and the distance to its edge in metres."""
        n, u, v, e = np.zeros(w.X.shape, np.int32), np.zeros(w.X.shape, F32), np.zeros(w.X.shape, F32), np.zeros(w.X.shape, F32); W, L = f.plan.wide, f.plan.long; lo, hi = w.y[0], w.y[-1]
        for i, (x0, x1, y0, y1) in enumerate(f.pieces):
            for dy in (-L, 0, L):
                j0, j1 = np.searchsorted(w.y, (y0 + dy, y1 + dy))
                if j1 <= j0: continue
                for dx in (-W, 0, W):
                    i0, i1 = np.searchsorted(w.x, (x0 + dx, x1 + dx))
                    if i1 <= i0: continue
                    b = slice(j0, j1), slice(i0, i1); x, y = w.x[i0:i1][None] - x0 - dx, w.y[j0:j1][:, None] - y0 - dy; n[b] = i; u[b] = x / (x1 - x0); v[b] = y / (y1 - y0); e[b] = np.minimum(np.minimum(x, x1 - x0 - x), np.minimum(y, y1 - y0 - y))
        return n, u, v, e
    def paint(f):
        px = 1024 * SHARP / f.plan.wide
        def strip(w): c, h, ro, ao = f.look(w); n = lit(h.astype(F32), w.px); i = (slice(w.pad, -w.pad),) * 2; return c[i], n if n.shape[0] == c[i].shape[0] else n[i], np.stack([ao, np.clip(ro, .03, 1), 0 * ro], -1)[i]
        c, n, o = f.plan.paint(px, strip); skin(f.name, c, n, o); q = Slab(.4, .4)
        def bed(w): a, b = 2 * w.noise(.05, 5, 5, .62), 2 * w.noise(.004, 6, 3, .7); s, _ = specks(w, .008, 7, .4); h = .0004 * a + .00025 * b - .0009 * s; return shaded(hexa("#8f8b84"), 1 + .07 * a + .06 * b - .35 * s)[1:-1, 1:-1], lit(h.astype(F32), w.px), np.stack([1 - .4 * s, .9 + 0 * a, 0 * a], -1)[1:-1, 1:-1]
        c, n, o = q.paint(1024 * FINER / .4, bed); skin("screed", c, n, o)
# ---------------------------------------------------------------- the place for the photos
def room(size, wh=None):
    """An empty room by day: a tall window behind the floor, so that every polished tile shows it a little differently, and white walls."""
    import scenery; k = scenery.outdoors(size, wh) if wh else scenery.outdoors(size); sc = bpy.context.scene
    for n in ("_sun",): bpy.data.objects[n].rotation_euler = (math.radians(58), 0, math.radians(-128)); bpy.data.objects[n].data.energy = 2.2; bpy.data.objects[n].data.angle = math.radians(1.2)
    bpy.data.objects["_floor"].location.z = -.002; sc.view_settings.exposure = .55
    for n in sc.world.node_tree.nodes:
        if n.type == "VALTORGB": n.color_ramp.elements[0].color, n.color_ramp.elements[1].color = (.80, .77, .72, 1), (.74, .72, .69, 1)
        if n.type == "BACKGROUND": n.inputs[1].default_value = .62
    def flat(name, colour, glow=0.): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = .9; b.inputs["Emission Color"].default_value = (1., .97, .91, 1); b.inputs["Emission Strength"].default_value = glow; return m
    def box(name, c, s, m): import bmesh; me = bpy.data.meshes.new(name); g = bmesh.new(); bmesh.ops.create_cube(g, size=1); g.to_mesh(me); g.free(); o = bpy.data.objects.new(name, me); o.location, o.scale = c, s; me.materials.append(m); sc.collection.objects.link(o); return o
    wall, frame, pane = flat("_wall", (.78, .76, .72)), flat("_frame", (.70, .69, .66)), flat("_pane", (.9, .9, .9), 1.55); y = size * .62; H = size * .62
    box("_wall", (0, y, H * .5 + size * .02), (size * 4, .04, H * 3), wall)
    for i in range(-3, 4):
        x = i * size * .30; box(f"_pane{i}", (x, y - .03, H * .56), (size * .24, .02, H * .86), pane)
        for d in (-1, 0, 1): box(f"_bar{i}{d}", (x + d * size * .12, y - .05, H * .56), (size * .008, .03, H * .88), frame)
        for z in (.13, .42, .71, .99): box(f"_rail{i}{z}", (x, y - .056, H * z), (size * .25, .03, size * .008), frame)
    return k
# ---------------------------------------------------------------- the floors
class Ceramic(Floor):
    """Polished porcelain tiles of 60 cm with soft veins, one of them chipped, and sandy grout."""
    name, gap, soft, deep, uneven = "ceramic", .0030, .0009, .0014, .00022
    def lay(f): return f.grid(round(f.plan.wide / .6), round(f.plan.long / .6))
    def look(f, w):
        n, u, v, e = f.where(w); r = chance(len(f.pieces), 11).astype(F32)[n]; N = lambda s, i, o=4, q=.6, along=1.: 2 * w.noise(s, i, o, q, along); base = hexa("#e4ddcf"); big, mid, fine = N(.55, 1), N(.06, 2), N(.004, 3, 3, .7)
        c = shaded(base, 1 + (r[..., 0] - .5) * .045 + .020 * big + .012 * mid + .008 * fine)
        for apart, seed, colour, k, thin, lean in ((.62, 4, "#b7a487", .62, .013, 0.), (.40, 5, "#a39683", .46, .0040, .35), (.23, 6, "#c4ad87", .40, .0022, -.55), (.31, 16, "#9b8f7e", .34, .0011, .9)):
            t = (np.floor(r[..., 1] * 4) * .5 + .32) * np.pi + lean + .3 * (r[..., 2] - .5); q = (w.X * np.sin(t) - w.Y * np.cos(t)) / apart + r[..., 3] * 7 + .30 * N(.55, seed, 3, .42) + .040 * N(.11, seed + 30, 4, .50) + .004 * fine; s = np.abs(q - np.floor(q) - .5) * apart; thick = thin * (.35 + 1.1 * ss(N(.22, seed + 20, 3), -1., 1.3)); c = mix(c, hexa(colour), (ss(s, thick * 3.4, 0) * .45 + ss(s, thick, thick * .2) * .55) * k * ss(N(.38, seed + 50, 2), -.9, .8))
        c = mix(c, tone(base, .45), ss(N(.30, 7, 5, .62) + (r[..., 4] - .5) * 2, .3, 1.8) * .35); haze = ss(N(.42, 8, 5, .62) + .3 * mid, -.2, 1.6); walk = lines(w, .16, 9, .00028, .5, .5, 4); c = mix(c, hexa("#8e8371"), haze * .035 + ss(e, .012, 0) * .10 * ss(mid, -1.2, 1.))
        g = f.gap / 2; corner = np.hypot(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * .6; chip = ss(.011 * (r[..., 5] > .80) * ss(N(.09, 10, 3), .35, 1.2) - corner * .72 - (e - g) * .35 + .0012 * mid + .0005 * fine, -.0002, .0004); body = shaded(hexa("#c8b596"), 1 + .10 * fine); c = mix(c, body, chip); on = ss(e, g - .3 / w.px, g + .3 / w.px); grit = N(.0016, 12, 2, .7); grout = shaded(hexa("#8a8172"), 1 + .16 * grit + .14 * N(.09, 13, 4) + .08 * fine); c = mix(grout, c, on)
        h = (.000016 * N(.045, 14, 2) + .0000035 * N(.012, 15, 2)) * on - .0012 * chip * on + (.00016 * grit + .00009 * fine) * (1 - on) - .0014 * (1 - on); ro = mix(.86 + 0 * u, .085 + .10 * haze + .10 * walk + .012 * mid + .45 * chip, on); return c, h, ro, 1 - .55 * (1 - ss(e, 0, .004))
class Cement(Floor):
    """Hydraulic cement tiles of 20 cm with a flower on every four. Their colours are clouded pigment, worn by feet, with hair cracks and thin joints."""
    name, gap, soft, deep, uneven = "cement_tile", .0016, .0006, .0008, .00018
    def lay(f): return f.grid(round(f.plan.wide / .2), round(f.plan.long / .2))
    def look(f, w):
        n, u, v, e = f.where(w); r = chance(len(f.pieces), 21).astype(F32)[n]; N = lambda s, i, o=4, q=.6: 2 * w.noise(s, i, o, q); big, mid, fine, grit = N(.6, 1), N(.05, 2), N(.007, 3, 4, .66), N(.0016, 4, 2, .7); sh = (r[..., :2] - .5) * .0011  # the stencils were never set down in quite the same place
        x, y = [((a + f.plan.wide / 2 + d + .00032 * N(.012, 5 + i, 3) + .00013 * grit) % .4) / .4 for i, (a, d) in enumerate(((w.X, sh[..., 0]), (w.Y, sh[..., 1])))]; X, Y = np.abs(x - .5) * 2, np.abs(y - .5) * 2; rad, a = np.hypot(X, Y), np.arctan2(Y, X); cream, red, green, gold = (hexa(q) for q in ("#dccfb0", "#7f2f27", "#3d5a4c", "#bd8a37")); k = max(.0022, .8 / (w.px * .2)); on = lambda d: ss(d, k, -k); c = np.broadcast_to(cream, (*x.shape, 3)).astype(F32); wear = [.8 + .4 * r[..., 2], .8 + .4 * r[..., 3], .8 + .4 * r[..., 4]]
        def put(d, colour, q=0): nonlocal c; c = mix(c, tone(colour, 0) * (1 + (wear[q] - 1) * .20)[..., None], on(d))
        diag = np.abs(X + Y - 1) * .7071; put(diag - .0707, green, 1); put(diag - .0247, cream, 2); petal = .50 * np.abs(np.cos(2 * a)) ** .55 + .06; put((rad - petal) * .55, red); put((rad - petal * .72) * .6, gold, 1); put((rad - petal * .45) * .7, cream, 2); put(rad - .11, green, 1)
        C = np.hypot(1 - X, 1 - Y); b = np.arctan2(1 - Y, 1 - X); q = .40 * np.abs(np.sin(2 * b)) ** .7 + .05; put((C - q) * .6, green, 1); put((C - q * .62) * .7, gold, 2); put(C - .09, red)
        for t in (np.hypot(1 - X, Y), np.hypot(X, 1 - Y)): put(np.abs(t - .1175) - .0325, red)
        c = c * (1 + .04 * big + .038 * mid + .040 * fine + .03 * grit + (r[..., 5] - .5) * .08)[..., None]; pale = ss(mid + .8 * big + .5 * fine, .5, 2.4); c = mix(c, hexa("#cfc4ab"), pale * .30); dirt = ss(e, .016, 0) * .5 + ss(-mid - .5 * big, .8, 2.2) * .5; c = mix(c, hexa("#5b4c39"), dirt * .13)
        pit, _ = specks(w, .007, 8, .30, (.03, .10)); hair = lines(w, .26, 9, .00022, .55, .5) * (r[..., 3] > .35); c = mix(c, hexa("#4c4032"), np.clip(pit * .5 + hair * .55, 0, 1)); g = f.gap / 2; chip = ss(.0042 * (r[..., 0] > .55) * ss(N(.03, 10, 4, .65), .6, 1.4) - (e - g) + .0005 * fine, -.0002, .0004); c = mix(c, shaded(hexa("#a59d8e"), 1 + .1 * grit), chip); open_ = ss(e, g - .3 / w.px, g + .3 / w.px); c = mix(shaded(hexa("#5d5548"), 1 + .15 * grit + .10 * mid), c, open_)
        h = (.00005 * fine + .000025 * grit + .00004 * mid - .00035 * pit - .00018 * hair - .0009 * chip) * open_ - .0008 * (1 - open_) + .00010 * grit * (1 - open_); ro = mix(.92 + 0 * u, .40 + .06 * mid + .16 * pale + .10 * dirt + .05 * fine + .25 * chip, open_); return c, h, ro, (1 - .5 * (1 - ss(e, 0, .0028))) * (1 - .3 * pit)
class Parquet(Floor):
    """Oak boards of 14 cm with their own grain, a silky varnish, and joints that opened a little."""
    name, gap, soft, deep, uneven, turn = "parquet", .0008, .0011, .0026, .00022, True
    def lay(f):
        n = round(f.plan.wide / .14); a = f.plan.wide / n; r = np.random.default_rng(f.seed + 40); out = []
        for i in range(n):
            k = r.integers(2, 4); q = r.uniform(.7, 1.3, k); y = np.r_[0, np.cumsum(q) / q.sum()] * f.plan.long + r.uniform(0, f.plan.long) - f.plan.long / 2
            for p, s in zip(y, y[1:]): t = math.floor((p + f.plan.long / 2) / f.plan.long) * f.plan.long; out.append((-f.plan.wide / 2 + a * i, -f.plan.wide / 2 + a * (i + 1), p - t, s - t))
        return out
    def look(f, w):
        import sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); from surfaces import grain
        n, u, v, e = f.where(w); r = chance(len(f.pieces), 31).astype(F32)[n]; N = lambda s, i, o=4, q=.6, along=1.: 2 * w.noise(s, i, o, q, along); base = hexa("#b07c48"); x = (u - .5) * .14; s = (w.Y / f.plan.long + .5) * 6.2832; arch = .008 + .075 * r[..., 3] * (.5 + .5 * np.sin(s * (1 + np.floor(2.99 * r[..., 1])) + 6.2832 * r[..., 0])); c, h, ao, ro, _ = grain(w, base, x + (r[..., 1] - .5) * .15 * (.35 + .65 * (r[..., 2] > .5)), 50, arch, .0078, .42, .7)
        c = mix(shaded(base, 1 + .05 * N(.03, 68, 4, .6, 9.) + .035 * N(.004, 69, 3, .6, 30.)), c, .58); pore = ss(N(.00066, 70, 1, .5, 13.), .75, 1.7) * ss(N(.011, 71, 3, .55, 12.) + .5 * N(.0045, 72, 2, .5, 20.), -.35, .9); c = mix(c, tone(base, -.60), pore * .42); c = c * (.80 + .36 * r[..., 0])[..., None]; c = mix(c, c * hexa("#ffd9b8") * 1.06, (r[..., 2] > .7) * .55); c = mix(c, c * hexa("#d9cdb8"), (r[..., 2] < .2) * .5); ray = ss(N(.010, 61, 3, .55, .35) + .4 * N(.03, 62, 2, .5, 2.), 1.15, 1.9) * ss(r[..., 4], .72, .8); c = mix(c, tone(base, .30), ray * .13); worn = ss(N(.5, 63, 5, .6, 1.6), .1, 1.7); c = mix(c, tone(base, .18), worn * .10); scratch = lines(w, .22, 64, .00022, .35, .6, 3); rub = lines(w, .09, 65, .00016, .7, .6, 3); c = mix(c, tone(base, .30), scratch * .16)
        g = f.gap / 2; end = np.minimum(v, 1 - v); seam = ss(e, .0028, .0002); c = mix(c, hexa("#2a1a0d"), seam * .50); on = ss(e, g - .25 / w.px, g + .35 / w.px); c = mix(np.broadcast_to(hexa("#120b06"), c.shape), c, .12 + .88 * on); cup = (np.abs(u - .5) * 2) ** 2; h = .55 * h * .25 + .00001 * N(.03, 66, 2) - .00005 * pore - .00012 * cup - .0024 * (1 - on) - .00004 * scratch; ro = .23 + .11 * worn + .05 * N(.09, 67) * .5 + .16 * scratch + .10 * rub + .05 * (ro - .42) + .4 * seam; return c, h, ro, 1 - .6 * ss(e, .003, 0)
class Terrazzo(Floor):
    """Marble chips of many sizes in cream cement, ground flat and polished, with a few pits."""
    name, gap, soft, deep, uneven = "terrazzo", 0., 0., .0, 0.
    def lay(f): return f.grid(1, 1)
    def shape(f): a, b = f.plan.wide / 2, f.plan.long / 2; return np.array([[(-a, -b, 0), (a, -b, 0), (a, b, 0)], [(-a, -b, 0), (a, b, 0), (-a, b, 0)]])
    def chips(f, w, size, seed, share, small=.55):
        """Broken stone, flat on top: how much of the pixel is stone, how deep inside, and random numbers. Six straight breaks for each, none of them alike."""
        x, y, d, R = w.cells(size, seed, 10, .75); r = size * (small + (1 - small) * R[0]) * .56; far = np.full(x.shape, -9., F32); t = R[1] * 6.2832
        for i in range(6): a = t + i * 1.0472 + (R[2 + i % 4] - .5) * .55; far = np.maximum(far, -(x * np.cos(a) + y * np.sin(a)) - r * (.55 + .45 * R[4 + i]) if i < 6 else far)
        far = far + .035 * size * w.noise(size * .35, seed + 3, 3); return ss(far, .55 / w.px, -.55 / w.px) * (R[8] < share), np.clip(-far / size, 0, 1), R
    def look(f, w):
        N = lambda s, i, o=4, q=.6: 2 * w.noise(s, i, o, q); big, mid, fine, grit = N(.7, 1), N(.08, 2), N(.006, 3, 4, .66), N(.0015, 4, 2, .7); c = shaded(hexa("#cfcac0"), 1 + .022 * big + .022 * mid + .035 * fine + .05 * grit); C = np.array([hexa(q) for q in ("#8b8880", "#efeae0", "#5f5b55", "#b88d6a", "#9a5b46", "#e0d2b8", "#a7a49b", "#d8c3a6")]); any_ = 0 * big; edge = 0 * big
        dust, tint = specks(w, .0032, 5, .75, (.16, .40)); c = mix(c, C[(tint * 7.99).astype(int)] * (.9 + .2 * tint)[..., None], dust * .75)
        for size, seed, share in ((.0075, 11, .55), (.0125, 12, .50), (.021, 13, .42), (.034, 14, .24)):
            k, deep, R = f.chips(w, size, seed, share); col = C[(R[9] * 7.99).astype(int)] * (.88 + .22 * R[0])[..., None]; vein = ss(np.abs(N(size * .9, seed + 30, 4, .6) + (R[1] - .5) * 2), .16, .02) * (R[2] > .45); glint = N(.0022, seed + 40, 3, .7); col = col * (1 + .07 * glint + .05 * N(size * .5, seed + 50, 3))[..., None]; col = mix(col, tone(hexa("#f4efe6"), 0), vein * .42 * (R[3] > .4)); col = mix(col, col * .45, vein * .5 * (R[3] <= .4)); rim_ = k * ss(deep, .035, 0); c = mix(c, col, k); c = mix(c, c * .80, rim_ * .5); any_ = np.maximum(any_, k); edge = np.maximum(edge, rim_)
        pit, _ = specks(w, .019, 21, .22, (.012, .040)); c = mix(c, hexa("#5e574c"), pit * .75); walk = ss(big + .4 * mid, .0, 2.); hair = lines(w, .9, 22, .00024, .75, .5); c = mix(c, hexa("#6d6457"), hair * .35 * (1 - any_)); h = .000004 * N(.05, 23, 2) - .00055 * pit - .00001 * edge + .000004 * grit * (1 - any_); ro = .15 + .05 * (1 - any_) + .10 * walk + .02 * mid + .45 * pit + .10 * lines(w, .12, 24, .0002, .7, .5, 3); return c, h, ro, 1 - .5 * pit
class Carpet(Floor):
    """Carpet squares of 50 cm, each turned by a quarter: rows of small loops in mixed grey yarn, with a line of blue."""
    name, gap, soft, deep, uneven, thick = "carpet", .0002, .0028, .0030, .00035, .02
    def lay(f): return f.grid(round(f.plan.wide / .5), round(f.plan.long / .5))
    def look(f, w):
        n, u, v, e = f.where(w); r = chance(len(f.pieces), 41).astype(F32)[n]; cols = round(f.plan.wide / .5); turned = ((n // cols + n % cols) % 2).astype(bool); N = lambda s, i, o=4, q=.6, along=1.: 2 * w.noise(s, i, o, q, along); wob = .0004 * N(.02, 1, 2), .0004 * N(.02, 2, 2); a, b = np.where(turned, v, u) * .5 + wob[0], np.where(turned, u, v) * .5 + wob[1]  # a runs along the rows of loops, b across
        row = b / .0027; j = np.floor(row).astype(int); fb = row - j - .5; R = w.plan.random(("loops", 3), (401, 389, 5), True); along = a / .0036 + (j % 2) * .5 + R[(j * 7 + n * 31) % 401, 5, 0] * .7; i = np.floor(along).astype(int); fa = along - i - .5; q = R[(i + n * 53) % 401, (j + n * 17) % 389]; low = q[..., 1] * .5 + .5 * ss(N(.012, 3, 2), -.8, .8); crown = np.sqrt(np.clip(1.12 - (fb * 1.95) ** 2 - np.abs(fa * 1.72) ** 2.4, 0, 1)); ply = np.sin((fa * 2.2 + fb * 1.6) * 6.2832 * 1.5 + q[..., 2] * 6); fuzz = N(.0011, 4, 2, .7)
        dark, light, blue = hexa("#5b5e62"), hexa("#85888c"), hexa("#5f7f95"); yarn = R[(np.floor(along / 3.6 + R[(j * 11 + n) % 401, 9, 1]).astype(int) + n * 53) % 401, (j + n * 17) % 389, 4]; c = mix(np.broadcast_to(dark, (*u.shape, 3)).astype(F32), light, ss(.62 * yarn + .38 * q[..., 0], .25, .85)); c = mix(c, hexa("#a3a5a6"), (yarn > .93) * .55); c = mix(c, hexa("#3f4247"), (yarn < .10) * .6); c = c * np.where(turned, 1.05, .94)[..., None]; band = ((b % .125) < .0054); c = mix(c, blue * (.85 + .3 * q[..., 0])[..., None], band * .85); c = c * (1 + (r[..., 0] - .5) * .05 + .05 * N(.35, 5) * .5 + .10 * ply * crown + .07 * fuzz)[..., None]
        flat = ss(N(.45, 6, 4), .3, 1.8); shade_ = .50 + .50 * crown ** .6; c = c * (shade_ * (1 - .22 * ss(e, .004, 0)))[..., None]; lint, _ = specks(w, .05, 7, .5, (.004, .012)); c = mix(c, hexa("#b9b5ab"), lint * .6); stain = ss(N(.28, 8, 5, .6), 1.35, 1.9); c = mix(c, c * hexa("#c9b79c"), stain * .35); h = (.0011 * crown * (.55 + .45 * low) * (1 - .35 * flat) + .00010 * ply * crown + .00006 * fuzz); return c, h * .8, .97 - .06 * crown + 0 * u, .55 + .45 * crown
