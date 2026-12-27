"""Cloth, thread, yarn, and rope. Cloth is folded and wound the way hands do it: a flat piece goes through one fold after the other, so every edge shows its layers and the pattern runs on around the folds.
Design coordinates as in solid.py: s = towards the viewer, x = left, z = up, in metres. Texture coordinates of cloth are the places on the flat piece.
DETAIL=0 is the hero model, 1 the normal one, 2 and 3 are the lighter versions. SHARP paints every picture that many times larger."""
import json, math, os, sys
from exporter import *
from solid import *
import labels as T
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "characters")); import fabrics as W
SHARP, TAU = T.SHARP, 2 * math.pi; PICTURES = {}  # material: (colour picture, metres that it covers, roughness, metal picture or None, height picture in metres or None)
ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def soft(size, scale, seed=0, octaves=3):
    """A smooth random field over places in metres: soft(...)(P) lies around 0, within about -1..1, and changes over `scale` metres."""
    r = np.random.default_rng(seed); waves = [(r.normal(size=(9, 3)) / scale * 2.2 * 1.9 ** o, r.uniform(0, TAU, 9), .55 ** o) for o in range(octaves)]
    def f(P): return size * sum(k * np.sin(np.asarray(P, float) @ D.T + p).sum(-1) for D, p, k in waves) / 5.5
    return f

# ---------------------------------------------------------------- pictures
def material_of(name, picture, wide, high, rough, metal=None, height=None, tint=None):
    """A material from arrays (rows from bottom to top): colour, metal 0..1, and relief in metres. wide and high = what one repeat covers in metres."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]
    def image(kind, a, data=False):
        h, w = a.shape[:2]; im = bpy.data.images.new(f"{name}_{kind}", w, h, alpha=False)
        if data: im.colorspace_settings.name = "Non-Color"
        q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(q.ravel()); im.filepath_raw = f"{T.TMP}/{name}_{kind}.jpg"; im.file_format = "JPEG"; im.save(); t = N.nodes.new("ShaderNodeTexImage"); t.image = im; return t.outputs[0]
    N.links.new(image("color", picture), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough if np.isscalar(rough) else .8; b.inputs["Specular IOR Level"].default_value = .35
    if metal is not None or not np.isscalar(rough):
        h, w = picture.shape[:2]; o = np.ones((h, w, 3), np.float32); o[..., 1] = rough if metal is None or not np.isscalar(rough) else rough + (.36 - rough) * metal; o[..., 2] = 0 if metal is None else metal; s = N.nodes.new("ShaderNodeSeparateColor"); N.links.new(image("arm", o, True), s.inputs[0]); N.links.new(s.outputs[1], b.inputs["Roughness"]); N.links.new(s.outputs[2], b.inputs["Metallic"])
    if height is not None: h, w = height.shape; gx, gy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * w / wide / 2, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * h / high / 2; n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); q = N.nodes.new("ShaderNodeNormalMap"); N.links.new(image("normal", n * .5 + .5, True), q.inputs[1]); N.links.new(q.outputs[0], b.inputs["Normal"])
    return m
def woven(name, make, wide, high, rough=.86):
    """Cloth with a pattern from fabrics.py. make(px) returns (colour, metal)."""
    def paint_(): c, k = make(1024 * min(SHARP, 4)); return material_of(name, c, wide, high, rough, k if k.max() > .05 else None)
    PICTURES[name] = paint_, wide, high
def plain(name, colour, rough=.88): MATERIALS[name] = (colour, 0, rough, {})
def ready(p):
    """Makes the pictures of the materials that a piece uses."""
    for i in np.unique(p.M):
        n = NAMES[i]
        if n in PICTURES and not bpy.data.materials.get(n): PICTURES[n][0]()
def flat_uv(name, U): _, w, h = PICTURES[name] if name in PICTURES else (0, 1., 1.); return U / (w, h)

# ---------------------------------------------------------------- surfaces from grids
def grid(P, U, mat, flip=False, keep=None, N=None):
    """Triangles of a grid of points (rows x columns x 3) with smooth normals. keep = which cells stay."""
    P = np.asarray(P, float); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); n = unit(np.cross(a, b)) if N is None else N; n = -n if flip else n; I = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1); q = q[keep] if keep is not None else q.reshape(-1, 4); q = q[:, ::-1] if flip else q
    F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]) if len(q) else np.zeros((0, 3), int); return Piece(P.reshape(-1, 3)[F], mat, n.reshape(-1, 3)[F], np.asarray(U, float).reshape(-1, 2)[F])
def strip(A, B, U, V, mat, N): """A band between two lines of points."""; return grid(np.stack([A, B]), np.stack([U, V]), mat, N=np.broadcast_to(N, (2,) + np.shape(N)) if np.ndim(N) == 2 else None)

# ---------------------------------------------------------------- folding
def bend(x, h, at, high):
    """Folds everything beyond x = at over what lies before it. high = thickness of the stack so far; the lowest layer becomes the outside of the fold."""
    L = math.pi * high * .62; t = np.clip((x - at) / L, 0, 1) * math.pi; past = np.maximum(x - at - L, 0); r = high - h; return np.where(x <= at, x, at + r * np.sin(t) * .92 - past), high - r * np.cos(t)
def halves(length, times, high, off):
    """Where to fold so that the ends meet every time; off = how far each fold misses that."""
    x = np.linspace(0, length, 6001); h, out = np.zeros_like(x), []
    for i in range(times): out.append((x.max() - math.pi * high * .62) / 2 + off[i]); x, h = bend(x, h, out[-1], high); high *= 2
    return out
def places(length, folds, high, coarse):
    """Where the flat cloth needs points along one direction so that every fold comes out round."""
    x = np.linspace(0, length, 6001); p, h, H = x, np.zeros_like(x), high
    for at in folds: p, h = bend(p, h, at, H); H *= 2
    d = np.stack([np.gradient(p), np.gradient(h)], 1); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); cost = np.r_[0, np.cumsum(np.abs(np.diff(a)) / math.radians(pick(9, 22, 45, 90)) + np.diff(x) / coarse)]; n = max(4, int(math.ceil(cost[-1]))); return np.interp(np.linspace(0, cost[-1], n + 1), cost, x)
def folded(mat, wide, long, across=2, along=3, t=.0011, thick=.55, seed=1, loose=1., origin=(0, 0), rim=None, reach=.007):
    """A piece of cloth, wide x long metres, folded in half `across` times along its width and then `along` times along its length. Returns the piece and its size (s, x, z).
    t = thickness of a layer with its air, thick = share of it that is cloth, loose = how carelessly it was folded. The last fold is the round one that a shop shows to the front.
    origin = which place of the pattern the corner of the cloth shows."""
    r = np.random.default_rng(seed); miss = lambda n: -np.abs(r.normal(0, .0022, n)) * loose; H1 = t * 2 ** across; across = halves(wide, across, t, miss(across)); along = halves(long, along, H1, miss(along)); step = pick(.006, .018, .05, .12); u, v = places(wide, across, t, step), places(long, along, H1, step)
    def lay(u, v, h):
        x, H = u, t
        for a in across: x, h = bend(x, h, a, H); H *= 2
        x, h = x[None, :] * np.ones((len(v), 1)), h[None, :] * np.ones((len(v), 1)); y = v[:, None] * np.ones((1, len(u)))
        for i, a in enumerate(along):
            if i == len(along) - 1: outside = h
            y, h = bend(y, h, a, H); H *= 2
        return np.stack([y, x, h], -1), outside if along else h, H
    A, layer, H = lay(u, v, np.zeros_like(u)); B, _, _ = lay(u, v, np.full_like(u, t * thick)); lo, hi = A.reshape(-1, 3).min(0), A.reshape(-1, 3).max(0)
    wobble, droop, lift = soft(.0016 * loose, .06, seed), soft(.10 * loose, .11, seed + 1), soft(.0011 * loose, .045, seed + 2)
    def shape(P):
        q = P.copy(); z = P[..., 2] / H; f = np.stack([P[..., 0], P[..., 1], P[..., 2] * 3.], -1); q[..., 0] += wobble(f + 3.1) * (.3 + z); q[..., 1] += wobble(f - 1.7) * (.3 + z); e = np.minimum(np.minimum(P[..., 1] - lo[1], hi[1] - P[..., 1]), P[..., 0] - lo[0]); q[..., 2] = P[..., 2] * (1 + droop(np.stack([P[..., 0], P[..., 1], 0 * z], -1)) - .20 * loose * (1 - ease(e, 0, .05))) + lift(f) * z; return q
    A, B = shape(A), shape(B); U = np.stack(np.broadcast_arrays(u[None, :], v[:, None]), -1) + origin; U = flat_uv(mat, U); c = lambda a: (a[:-1, :-1] + a[1:, :-1] + a[1:, 1:] + a[:-1, 1:]) / 4; m = c((A + B) / 2); edge = np.minimum(np.minimum(m[..., 1] - lo[1], hi[1] - m[..., 1]), m[..., 0] - lo[0] - .009 * loose); skin = c(layer) < t * .75; keep = skin | (edge < reach)
    if len(along) > 1 or len(across): keep |= hi[0] - m[..., 0] < reach * (0 if along else 1)
    n = unit(np.cross(np.gradient(A, axis=0), np.gradient(A, axis=1))); up = (((B - A) * n).sum(-1) > 0).mean() > .5; out = [grid(A, U, mat, flip=up, keep=keep), grid(B, U, mat, flip=not up, keep=keep & ~skin | (edge < reach * 1.5))]; rim = rim or mat
    for P, Q, w in ((A[:, 0], B[:, 0], U[:, 0]), (A[:, -1], B[:, -1], U[:, -1]), (A[0], B[0], U[0]), (A[-1], B[-1], U[-1])): g = np.stack([P, Q]); k = Piece(np.zeros((0, 3, 3)), rim) if len(P) < 2 else grid(g, np.stack([w, w]), rim); out += [k, k.over()]
    p = bag(*out); at = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]); p.P -= at; p.P[..., 2] -= p.P[..., 2].min(); return p, np.array([hi[0] - lo[0], hi[1] - lo[1], p.P[..., 2].max()])

# ---------------------------------------------------------------- winding
def around(q, r, a):
    """Place and outside of the point a share q along the outline of a board with half-width a and round ends of radius r (a = 0: a circle). Clockwise, seen with s to the right, starting at the top."""
    L = 2 * a + math.pi * r; w = (q % 1) * 2 * L; out = np.zeros((len(w), 4)); side = w >= L; w = np.where(side, w - L, w); flat = w < a; arc = (w >= a) & (w < a + math.pi * r); t = np.clip((w - a) / r, 0, math.pi); s_ = np.where(flat, w, np.where(arc, a, a - (w - a - math.pi * r))); out[:, 2] = np.sin(t); out[:, 3] = np.cos(t); out[:, 0] = s_ + r * out[:, 2]; out[:, 1] = r * out[:, 3]; out[side] *= -1; return out
def rolled(mat, wide, r0, build, turns, board=0., tail=0., leave=.27, thick=.6, seed=1, loose=1., reach=.010, origin=(0, 0), rim=None, wave=.0035, along=1.):
    """Cloth wound around a tube of radius r0 or a board (half-width board), lying on the ground with its axis along x. build = how thick the cloth is, tail = how much of the end lies on the ground in front of it.
    leave = where the end comes off the roll (0 = top, .25 = front). Returns the piece and the height of the axis."""
    turns = pick(*turns) if isinstance(turns, tuple) else turns; t = build / turns; n = pick(160, 44, 20, 12) + (pick(24, 8, 4, 2) if board else 0); w = np.arange(0, turns + leave + 1e-9, 1 / n); w = np.r_[w[w < turns + leave - .3 / n], turns + leave]; r = r0 + t * w; q = np.concatenate([around(np.array([a]), b, board) for a, b in zip(w, r)]); high = r0 + build + t * .5; line = q[:, :2] + (0, high); inner = len(line)
    if tail:
        p, d = line[-1], line[-1] - line[-2]; d /= np.linalg.norm(d); ground = t * .5; g = np.array([p[0] + .030 + .25 * p[1], ground]); k = np.linspace(0, 1, pick(48, 14, 7, 4))[1:, None]; b1, b2 = p + d * p[1] * .62, g - (.045 + .2 * p[1], 0); curve = (1 - k) ** 3 * p + 3 * (1 - k) ** 2 * k * b1 + 3 * (1 - k) * k * k * b2 + k ** 3 * g
        s_ = np.linspace(0, tail, pick(90, 26, 10, 4))[1:]; flat = np.c_[g[0] + s_, ground + wave * loose * (1 - np.cos(s_ * 38 + np.sin(s_ * 17 + seed))) * ease(s_, 0, .05)]; line = np.r_[line, curve, flat]
    T = unit(np.gradient(line, axis=0)); O = np.c_[-T[:, 1], T[:, 0]]; O[:inner] = np.where(np.arange(inner)[:, None] < inner - 2, q[:, 2:], O[:inner]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; turn = np.r_[w, np.full(len(line) - inner, turns + 9.)]; last = np.flatnonzero(turn >= turns + leave - 1.02)[0]; wander = soft(.0022 * loose, .8, seed + 4, 2); step_ = np.random.default_rng(seed).normal(0, .0006 * loose, turns + 3)[np.minimum(np.floor(turn).astype(int), turns + 2)]; shift = wander(np.c_[turn * .55, turn * .13, 0 * turn]) + step_; dent, hang = soft(.0022 * loose, .13, seed, 3), soft(.006 * loose, .10, seed + 7, 2)
    def place(rows, X, off):
        S = np.asarray(X)[None, :] * np.ones((len(rows), 1)) + shift[rows][:, None]; out = np.stack([line[rows, 0][:, None] + O[rows, 0][:, None] * off + 0 * S, S, line[rows, 1][:, None] + O[rows, 1][:, None] * off + 0 * S], -1); on = turn[rows][:, None] > turns + 5; k = dent(out) * (turn[rows][:, None] > turns - 1.5) * ease(np.minimum(turn[rows][:, None] - turns + 1.5, 1.), 0, 1); k = np.where(on, np.maximum(hang(out * (1, 1, .2)) * ease(l[rows][:, None] - l[inner - 1], 0, .06) + .001, 0) * (O[rows, 1][:, None] > .5), k); out[..., 0] += O[rows, 0][:, None] * k; out[..., 2] = np.maximum(out[..., 2] + O[rows, 1][:, None] * k, 0 if off < 0 else t * thick); return out
    uv = lambda rows, X: flat_uv(mat, np.stack(np.broadcast_arrays(np.asarray(X)[None, :] + wide / 2, l[rows][:, None] * along), -1) + origin); a = t * thick / 2; out = []; rows = np.arange(last, len(line)); X = np.linspace(-wide / 2, wide / 2, max(3, int(round(wide / pick(.012, .045, .12, .3)))) + 1)
    out.append(grid(place(rows, X, a), uv(rows, X), mat)); back = rows if tail and LEVEL[0] < 2 else rows[-2:]; out.append(grid(place(back, X, -a), uv(back, X), mat, flip=True)); rim = rim or mat; every = np.arange(len(line))
    for side in (-1, 1):
        e = side * wide / 2; g = np.stack([place(every, [e], a)[:, 0], place(every, [e], -a)[:, 0]]); u = uv(every, [e])[:, 0]; out.append(grid(g, np.stack([u, u + (0, .0004)]), rim, flip=side < 0, N=np.broadcast_to((0., float(side), 0.), g.shape) * (1 if side > 0 else -1)))
        if LEVEL[0] < 3: rows2 = np.arange(0, last + 1); X2 = [e - side * reach, e]; X2 = X2 if side > 0 else X2[::-1]; out += [grid(place(rows2, X2, a), uv(rows2, X2), mat), grid(place(rows2, X2, -a), uv(rows2, X2), mat, flip=True)]
    if tail: end = np.array([len(line) - 1]); g = np.stack([place(end, X, a)[0], place(end, X, -a)[0]]); u = uv(end, X)[0]; k = grid(g, np.stack([u, u + (0, .0004)]), rim); out += [k, k.over()]
    return bag(*out), high
def tube_core(r0, wall, wide, high, mat="cardboard", more=.012): r1 = r0 - .0004; e = wide / 2 + more; return turned([(r1, -e), (r1, e), (r1 - wall, e), (r1 - wall, -e), (r1, -e)], mat, 72, .0006).move(0, 0, high)

# ---------------------------------------------------------------- yarn and rope
def strand(points, r, mat, strands=3, lay=None, around_=None, step=None, deep=.80, start=0., taper=(0, 0)):
    """Yarn or rope along points: strands twisted around each other, one turn every `lay` metres. deep = how far the valleys between them go down, as a share of r. taper = metres at both ends that get thin."""
    Q = np.asarray(points, float); lay = lay or r * 6.5; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; step = step or lay / pick(11, 4.5, 2.2, 1.); n = max(3, int(l[-1] / step) + 1); L = np.linspace(0, l[-1], n); P = np.stack([np.interp(L, l, Q[:, i]) for i in range(3)], 1); A, B = frames(P)
    k = around_ or strands * pick(6, 3, 2, 1.34); k = int(max(4, round(k))); f = np.linspace(0, TAU, k + 1); twist = TAU * L / lay + start; rs = r * math.sin(math.pi / strands) / (1 + math.sin(math.pi / strands)); d = r - rs; phi = (f[None] - twist[:, None] + math.pi / strands) % (TAU / strands) - math.pi / strands if LEVEL[0] < 3 else 0 * f[None] + 0 * twist[:, None]; R = d * np.cos(phi) + np.sqrt(np.maximum(rs ** 2 - (d * np.sin(phi)) ** 2, 0)); R = np.maximum(R, r * deep)
    for e, c in zip(taper, (L, l[-1] - L)): R = R * (np.clip(c / e, 0, 1) ** .5 * .75 + .25)[:, None] if e else R
    g = P[:, None] + R[..., None] * (np.cos(f)[None, :, None] * A[:, None] + np.sin(f)[None, :, None] * B[:, None]); U = np.stack(np.broadcast_arrays(f[None] / TAU * TAU * r - 0 * twist[:, None], L[:, None]), -1); a, b = np.gradient(g, axis=0), np.concatenate([(g[:, 1:2] - g[:, -2:-1]), g[:, 2:] - g[:, :-2], (g[:, 1:2] - g[:, -2:-1])], 1); N = unit(np.cross(a, b)); out_ = g - P[:, None]; N = np.where(((N * out_).sum(-1) < 0)[..., None], -N, N); q = grid(g, U, mat, N=N); flip = (dot(np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0]), q.N.sum(1)) < 0).mean() > .5
    if flip: q.P, q.N, q.U = q.P[:, ::-1], q.N[:, ::-1], q.U[:, ::-1]
    lids = [Piece(np.stack([np.repeat(g[i].mean(0)[None], k, 0), g[i][:-1][::o], g[i][1:][::o]], 1), mat) for i, o in ((0, 1), (-1, 1))]; caps = [c if dot(np.cross(c.P[0, 1] - c.P[0, 0], c.P[0, 2] - c.P[0, 0]), s_) > 0 else c.over() for c, s_ in zip(lids, (P[0] - P[1], P[-1] - P[-2]))]; return bag(q, *caps)
def piled(P, r, core, near, give=.94):
    """How far from the middle each point of a yarn lies that is wound around a ball or a cone, when it rests on what is already there. P = directions scaled to metres on the surface, near = points along the yarn that are too close to count."""
    n = len(P); h = np.full(n, core + r); D = 2 * r * give; order = np.arange(n); chunk = 64
    for i in range(0, n, chunk):
        a = P[i:i + chunk]; b = P[:i + chunk]; d2 = np.maximum((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T, 0); ok = (d2 < D * D) & (order[None, :i + chunk] < order[i:i + chunk][:, None] - near)
        for j in range(len(a)):
            k = np.flatnonzero(ok[j]);
            if len(k): h[i + j] = max(h[i + j], (h[k] + np.sqrt(D * D - d2[j, k])).max())
    return h
def smooth_line(h, k):
    w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); wide_ = np.maximum.reduce([np.roll(h, s_) for s_ in range(-(k // 2), k // 2 + 1)]) if k > 1 else h; return np.convolve(np.pad(wide_, k, mode="edge"), w, "valid")
def ball_path(R, r, groups=15, side=8, seed=3, step=.0022):
    """The way of the yarn around a ball that somebody wound by hand: some turns next to each other, then a new direction. Returns the points of the part that can be seen, as a list of lines."""
    rng = np.random.default_rng(seed); pitch = 2.08 * r; lines = []; i = np.arange(groups); axes = []
    for g in range(groups):  # each new direction differs from the last ones
        c = unit(rng.normal(size=(200, 3))); score = sum((.62 ** (len(axes) - 1 - j)) * np.abs(c @ a) for j, a in enumerate(axes)) if axes else np.zeros(200); axes.append(c[np.argmin(score)])
    for a in axes:
        u = unit(np.cross(a, (.3, .5, .81))); v = np.cross(a, u); turns = side + rng.integers(-1, 2); n = int(turns * TAU * R / step); t = np.linspace(0, turns * TAU, n) + rng.uniform(0, TAU); y = (np.linspace(-.5, .5, n)) * turns * pitch + rng.normal(0, .25) * pitch * 3; y = y + .0004 * np.sin(t * 2.3 + rng.uniform(0, 9)); lat = y / R; lines.append(R * (np.cos(lat)[:, None] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v) + np.sin(lat)[:, None] * a))
    P = np.concatenate(lines); core = R - 4.6 * r; h = piled(P, r, core, int(TAU * R / step * .5)); m = max(2, int(r * 1.6 / step)); cut = np.cumsum([0] + [len(l) for l in lines]); h = np.concatenate([smooth_line(h[a:b], m) for a, b in zip(cut, cut[1:])]); Q = P / R * h[:, None]
    seen = np.ones(len(P), bool); top = np.arange(len(P))  # hidden where newer yarn covers it from both sides
    for i in range(0, len(P), 256):
        a = P[i:i + 256]; d2 = np.maximum((a ** 2).sum(1)[:, None] + (P ** 2).sum(1)[None] - 2 * a @ P.T, 0); over_ = (d2 < (.9 * r) ** 2) & (h[None] > h[i:i + 256][:, None] + 1.5 * r) & (top[None] > top[i:i + 256][:, None]); seen[i:i + 256] = ~(over_.sum(1) >= 2)
    keep = np.convolve(seen, np.ones(2 * m + 5), "same") > 0; out = []
    for a, b in zip(cut, cut[1:]):
        k = np.flatnonzero(keep[a:b]) + a
        for part in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1):
            if len(part) > 6: out.append(Q[part])
    return out, core, h
