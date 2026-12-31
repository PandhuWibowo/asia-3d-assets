"""What the riders of motorcycle taxis wear: an open helmet with a visor, and what belongs to a jacket: a zip and bands that shine in the light of a lamp. No brand; the word on it is only OJOL."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import unit
from complexion import noise3, srgb
from ground import F32, mix, ss
from hats import Hat, bolt
from kit import fine, flow, rounded, slab, turned_
from shoes import outwards
from solid import LEVEL
from trims import bell, grid, lin, normals_from
def chin_line(skin, ends, lift=.0016, first=-28, last=208, high=.020, n=(90, 34)):
    """A line from one side of the head to the other below the chin, drawn tight over the skin like a cord. skin = the whole head, ends = its two ends (the left one first), lift = how far above the skin it runs."""
    W, G = skin; m = W[G].mean(1); G = G[(m[:, 2] > -.128) & ~((m[:, 2] < -.072) & (m[:, 1] > .052 + .35 * (m[:, 2] + .072)))]; tree = BVHTree.FromPolygons(W.tolist(), G.tolist()); y = lambda v: .050 - .028 * ss(np.array(v), 0, math.pi / 2); o = np.array((0, 0, -.030)); pts = []
    for f in np.linspace(math.radians(first), math.radians(last), 90):
        d = np.array((math.cos(f), 0, -math.sin(f))); k = o + (0, float(y(abs(math.sin(max(f, 0))) * math.pi / 2)), 0); h = tree.ray_cast(Vector(k + d * .22), Vector(-d), .22)[0]
        if h is not None: pts.append(np.array(h) + d * lift)
    P = np.array(pts); P = np.vstack([ends[0][None], P[P[:, 2] < high], ends[1][None]]); hull = [0]
    while hull[-1] < len(P) - 1: i = hull[-1]; v = P[i + 1:, [0, 2]] - P[i, [0, 2]]; hull.append(i + 1 + int(np.argmax(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))))  # it goes straight where the face is hollow
    P = P[hull]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = flow(np.stack([np.interp(np.linspace(0, d[-1], fine(*n)), d, P[:, i]) for i in range(3)], 1), 3)
    for _ in range(3):
        for i in range(1, len(P) - 1): x, m, _, _ = tree.find_nearest(Vector(P[i])); far = (P[i] - np.array(x)) @ np.array(m); P[i] += np.array(m) * max(0., lift - far) * (far > -.02)
        P = flow(P, 1)
    return P, tree
class OpenHelmet(Hat):
    """An open helmet: a painted shell with bands that reflect light, foam and cloth inside, a rubber edge, a clear visor that is pushed up, and a strap with a clasp. V, T = the skull, skin = the whole head."""
    def __init__(s, V, T, skin, colour="#0a7f38", band="#c9ced2", visor_up=56.):
        super().__init__(V, T, .060, -.070, room=.012); s.colours = colour, band; s.n = n = fine(320, 112); q = V[T].reshape(-1, 3); top = float(q[:, 2].max()); q = q[q[:, 2] > .02]; wide = float(np.abs(q[:, 0]).max()); y0, y1 = float(q[:, 1].min()), float(q[:, 1].max()); s.c = c = np.array((0, (y0 + y1) / 2 + .001, .014)); s.half = np.array((wide + .040, (y1 - y0) / 2 + .042, top + .036 - c[2]))
        # the lower edge: round the face, down in front of the ears, and around the back
        E = np.array([(0, .061), (22, .061), (42, .059), (55, .052), (63, .034), (66.5, .006), (68.5, -.026), (72, -.056), (81, -.077), (98, -.086), (128, -.086), (155, -.079), (180, -.075)], float); k = np.linspace(0, 1, len(E)); d = np.linspace(0, 1, 800); E = np.stack([np.interp(d, k, E[:, i]) for i in (0, 1)], 1); E = flow(E, 1200); E[0, 0], E[-1, 0] = 0, 180
        A, P = np.radians(E[:, 0]), s._phi(E[:, 1]); way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.at(A, P), axis=0), axis=1))]; way /= way[-1]; f = lambda z: float(np.interp(z, A, way)); s1, s2 = f(math.radians(58)), f(math.radians(76)); lead = flow(np.interp(np.linspace(0, 1, 400), (0, s1, s2, 1), (0, math.radians(78), math.radians(124), math.pi))[:, None], 300)[:, 0]
        t = np.arange(n) / n * 2; back = t > 1; h = np.where(back, 2 - t, t); sign = np.where(back, -1, 1); s.start = np.interp(h, np.linspace(0, 1, 400), lead) * sign; s.edge_a, s.edge_p = np.interp(h, way, A) * sign, np.interp(h, way, P); s.start[t == 1], s.edge_a[t == 1] = math.pi, math.pi
        rows = np.r_[1, .985, np.linspace(.955, .03, fine(52, 18))]; s._shell("helmet_shell", [s.at(*s.ray(v)) for v in rows], rows, s.at(np.zeros(1), np.zeros(1)))
        # the foam: as thick as the head leaves room, thicker at the cheeks
        head = BVHTree.FromPolygons(skin[0].tolist(), skin[1].tolist()); inner = []; many = np.r_[1, .97, np.linspace(.92, .04, fine(26, 10))]
        for v in many:
            a, p = s.ray(v); X, N = s.at(a, p), s.out_(a, p); far = np.empty(n)
            for i in range(n): hit = head.ray_cast(Vector(X[i]), Vector(-N[i]), .12); far[i] = hit[3] if hit[0] is not None else .046
            w = np.fft.rfft(np.minimum(np.where(far < .010, .046, far), .046)); w[24:] = 0; inner.append(np.clip(np.fft.irfft(w, n) - .0035, .014, .042))
        inner = np.array(inner)
        for _ in range(4): inner[1:-1] = .5 * inner[1:-1] + .25 * (inner[:-2] + inner[2:])
        s.thick = inner; a, p = s.ray(1.); lip = [s.at(a, p, -.0022), s.at(a, p, -.0050)] + [s.at(*s.ray(1 + .012 * math.sin(math.pi * u) - .02 * u), -(.005 + (inner[0] - .005) * u)) for u in np.linspace(.08, 1, fine(12, 5))]; rows = lip + [s.at(*s.ray(v), -d) for v, d in zip(many[1:], inner[1:])]; vs = np.r_[np.linspace(1, .90, len(lip)), many[1:] * .92]; s._shell("helmet_foam", rows, vs, s.at(np.zeros(1), np.zeros(1), -.034), flip=True)
        s.cord("helmet_rubber", s.at(a, p, -.0004), .0036, 8, closed=True)
        # the visor turns around two caps above the ears
        s.hinge = hx = np.array((float(s.half[0]) - .0015, float(c[1]) - .012, .030)); m, r = fine(97, 37), fine(25, 9); a = np.radians(np.linspace(-84, 84, m)); z = np.linspace(.078, -.052, r); X = np.stack([s.at(a, s._phi(np.full(m, q)) + .035 * np.sin(a) ** 6, .0085 + .003 * np.cos(a)) for q in z]); u = math.radians(visor_up); Y, Z = X[..., 1] - hx[1], X[..., 2] - hx[2]; X = np.stack([X[..., 0], hx[1] + Y * math.cos(u) + Z * math.sin(u), hx[2] - Y * math.sin(u) + Z * math.cos(u)], -1)
        for _ in range(3):  # it clears the shell everywhere
            L = X - c; e = s._level(X); L *= np.maximum(1, (1 + .0075 / .15) / np.maximum(e, .5))[..., None]; X = c + L; X[1:-1, 1:-1] = .5 * X[1:-1, 1:-1] + .125 * (X[2:, 1:-1] + X[:-2, 1:-1] + X[1:-1, 2:] + X[1:-1, :-2])
        N = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))); N *= np.sign((N * (X - c)).sum(-1, keepdims=True)); G = grid(r, m, closed=False); S = X.reshape(-1, 3); D = (X - N * .0019).reshape(-1, 3); g = np.cross(S[G[:, 1]] - S[G[:, 0]], S[G[:, 2]] - S[G[:, 0]]); G = G if (g * (S[G].mean(1) - c)).sum() > 0 else G[:, ::-1]; uv = np.column_stack([np.tile(np.linspace(0, 1, m), r), np.repeat(np.linspace(1, 0, r), m)]); s.out += [("helmet_visor", S, G, uv[G]), ("helmet_visor", D, G[:, ::-1], uv[G[:, ::-1]])]; rim = np.vstack([X[0], X[1:, -1], X[-1, ::-1][1:], X[1:-1, 0][::-1]]) - np.vstack([N[0], N[1:, -1], N[-1, ::-1][1:], N[1:-1, 0][::-1]]) * .00095; s.cord("helmet_edge", flow(rim, 1), .0014, 6, closed=True)
        for k in (-1, 1):
            o = hx * (k, 1, 1); prof = [(0, .0135), (.010, .0133), (.0132, .0125), (.0142, .0108), (.0146, .0085), (.0176, .0080), (.0186, .0068), (.0188, -.004)]; v, t_ = turned_(prof[::-1], o, np.array((k, 0., 0.)), fine(56, 20)); s.out.append(("helmet_plastic", v, t_, np.full((len(t_), 3, 2), .5)))
            v, t_ = slab(rounded(.0135, .0022, .0009), .0011, .0003); s.out.append(("helmet_edge", o + np.array((k, 0, 0)) * (.0134 + v[:, 2:]) + np.array((0, k * .8, .6)) * v[:, :1] + np.array((0, -k * .6, .8)) * v[:, 1:2], t_, np.full((len(t_), 3, 2), .5)))
        s._strap(skin)
    def _phi(s, z): z = np.asarray(z, float) - s.c[2]; H = s.half[2]; return np.where(z >= 0, np.arccos(np.clip(z / H, -1, 1)), math.pi / 2 - z / H)
    def at(s, a, p, d=0.):
        """The place at a = angle around the head (0 in front) and p = angle from the crown, d metres outside the shell."""
        r = np.where(p < math.pi / 2, np.sin(np.minimum(p, math.pi / 2)), 1 - .16 * np.maximum(p - math.pi / 2, 0) ** 2); z = np.where(p < math.pi / 2, np.cos(p), math.pi / 2 - p); X = s.c + np.stack([s.half[0] * np.sin(a) * r, -s.half[1] * np.cos(a) * r, s.half[2] * z], -1); return X + s.out_(a, p) * np.asarray(d, float)[..., None]
    def out_(s, a, p):
        r = np.where(p < math.pi / 2, np.sin(np.minimum(p, math.pi / 2)), 1.); z = np.where(p < math.pi / 2, np.cos(p), -.32 * np.maximum(p - math.pi / 2, 0)); return unit(np.stack([np.sin(a) * r / s.half[0], -np.cos(a) * r / s.half[1], z / s.half[2]], -1))
    def _level(s, X): q = (X - s.c) / s.half; return np.where(q[..., 2] > 0, np.linalg.norm(q, axis=-1), np.hypot(q[..., 0], q[..., 1]))
    def ray(s, v): return s.start + (s.edge_a - s.start) * v * v, s.edge_p * v
    def _shell(s, name, rows, v, pole, flip=False):
        """A closed cap from rings; its picture is seen from above and unrolled, the crown in the middle."""
        n = s.n; X = np.vstack([*rows, pole]); m = (len(rows) - 1) * n; i = np.arange(n); G = np.vstack([grid(len(rows), n), np.stack([m + i, m + (i + 1) % n, np.full(n, len(X) - 1)], 1)]); t = i / n * 2 * math.pi; U = np.vstack([np.stack([np.sin(t), -np.cos(t)], 1) * q * .495 + .5 for q in v] + [np.full((1, 2), .5)]); g = np.cross(X[G[:, 1]] - X[G[:, 0]], X[G[:, 2]] - X[G[:, 0]]); G = G if ((g * (X[G].mean(1) - s.c)).sum() > 0) != flip else G[:, ::-1]; s.out.append((name, X, G, U[G]))
    def _strap(s, skin):
        i, j = int(np.argmin(np.abs(s.edge_a - math.radians(80)))), int(np.argmin(np.abs(s.edge_a + math.radians(80)))); a, p = s.ray(.93); X = s.at(a, p, -.030); P, tree = chin_line(skin, (X[i], X[j]), .0026, 4, 176, -.045, (150, 50)); t = unit(np.gradient(P, axis=0)); o = np.array((0, .035, -.04)); N = unit(P - o); N = unit(N - t * (N * t).sum(1, keepdims=True)); side = np.cross(t, N); c = np.linspace(-1, 1, fine(9, 5)); L = P[:, None] + side[:, None] * (c * .0095)[None, :, None]
        for r in range(L.shape[0]):
            for k in range(L.shape[1]):
                x, m, _, _ = tree.find_nearest(Vector(L[r, k])); far = (L[r, k] - np.array(x)) @ np.array(m)
                if -.02 < far < .0012: L[r, k] += np.array(m) * (.0012 - far)
        for _ in range(4): L[1:-1] = .5 * L[1:-1] + .25 * (L[:-2] + L[2:])
        M = unit(np.cross(np.gradient(L, axis=0), np.gradient(L, axis=1))); M *= np.sign((M * N[:, None]).sum(-1, keepdims=True)); up, low = L + M * .0014, L; ring = np.concatenate([up, low[:, ::-1]], 1); n, m = ring.shape[:2]; V = ring.reshape(-1, 3); G = grid(n, m); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; G = outwards(V, G, np.repeat(L.mean(1) + M.mean(1) * .0007, m, 0)); u = np.r_[(c + 1) / 2, (c[::-1] + 1) / 2]; U = np.column_stack([np.tile(u * .96 + .02, n), np.repeat(far / far[-1] * .98 + .01, m)]); s.out.append(("helmet_strap", V, G, U[G]))
        k = int(n * .30); e1, e2, e3 = t[k], side[k], N[k]
        for w, h, th, lift, at in ((.034, .0265, .0052, .0016, 0.), (.020, .0225, .0044, .0016, .0245)): v, t_ = slab(rounded(w, h, .0045), th, .0012, back=True); q = P[k] + e1 * (v[:, :1] + at) + e2 * v[:, 1:2] + e3 * (v[:, 2:] + lift) - e3 * ((v[:, :1] + at) ** 2 * 5.); s.out.append(("helmet_plastic", q, t_, np.full((len(t_), 3, 2), .5)))
        v, t_ = slab(rounded(.013, .010, .0028), .0012, .0004); s.out.append(("helmet_button", P[k] + e1 * v[:, :1] + e2 * v[:, 1:2] + e3 * (v[:, 2:] + .0067), t_, np.full((len(t_), 3, 2), .5)))
    def under(s, P): return (P[:, 2] > .050) | ((P[:, 1] > .030) & (P[:, 2] > -.082))
    def pictures(s):
        from person import plain
        m = lambda k, c, q: (lambda n: plain(k, lin(c), q))
        def clear(n): b = plain("helmet_visor", lin("#5a6266"), .06); b.use_backface_culling = False; q = b.node_tree.nodes["Principled BSDF"]; q.inputs["Alpha"].default_value = .26; b.surface_render_method = "BLENDED"; return b
        return dict(helmet_shell=s._paint, helmet_foam=bolt("#17181a", 420, 420, False, .9, 6, .35, rough=.95), helmet_rubber=m("helmet_rubber", "#0c0c0d", .55), helmet_visor=clear, helmet_edge=m("helmet_edge", "#101112", .35), helmet_plastic=m("helmet_plastic", "#111214", .42), helmet_strap=webbed, helmet_button=m("helmet_button", "#a3161c", .4))
    def _paint(s, size):
        """Lacquer with a middle band and two lines beside it, dust and fine scratches. The bands are foil with small cells that send light back."""
        n = size; y, x = np.meshgrid((np.arange(n) + .5) / n - .5, (np.arange(n) + .5) / n - .5, indexing="ij"); v = np.hypot(x, y) / .495; t = np.arctan2(x, -y); q = np.arange(s.n) / s.n * 2 * math.pi; q = np.where(q > math.pi, q - 2 * math.pi, q); o = np.argsort(q); per = lambda f: np.interp(t, q[o], f[o], period=2 * math.pi); a0, a1, p1 = per(np.abs(s.start)), per(np.abs(s.edge_a)), per(s.edge_p); w = np.clip(v, 0, 1); a = a0 + (a1 - a0) * w * w; p = p1 * w; X = (s.at(a, p) * 1000).astype(F32); X[..., 0] *= np.sign(x); P = tuple(X[..., i] for i in range(3)); ax = np.abs(P[0]); e = F32(.35)
        foil = np.maximum(ss(ax, 12.5 + e, 12.5 - e), ss(np.abs(ax - 26), 4 + e, 4 - e)).astype(F32); h1 = P[1] * F32(.55) + P[2] * F32(.35); cell = bell(((P[0] / F32(1.6)) % 1 - .5) / .09) + bell((((P[0] * F32(.5) + h1 * F32(1.6)) / F32(1.6)) % 1 - .5) / .09) + bell((((P[0] * F32(.5) - h1 * F32(1.6)) / F32(1.6)) % 1 - .5) / .09); cell = np.clip(cell, 0, 1).astype(F32)
        dirt = ss(noise3(P, 34., 4, 4), .10, .75).astype(F32); fleck = noise3(P, .35, 8, 1); scratch = sum(ss(np.abs(noise3((P[0] * F32(c) + P[1] * F32(d), P[1] * F32(.06) - P[2] * F32(.05), P[2] * F32(c) + F32(k * 9.)), 3.2, 20 + k, 1)), .010, 0) * ss(noise3(P, 16., 30 + k, 2), .22, .5) for k, (c, d) in enumerate(((1., .3), (.4, .9), (.8, -.6)))).clip(0, 1).astype(F32); low = ss(v, .90, 1.).astype(F32)
        C = np.broadcast_to(lin(s.colours[0]), (n, n, 3)) * (1 + F32(.05) * fleck + F32(.06) * noise3(P, 60., 2, 2))[..., None]; C = mix(C, lin(s.colours[1]) * (F32(1) - F32(.22) * cell)[..., None], foil); C = mix(C, lin("#7b705f"), (F32(.10) * dirt + F32(.16) * low * dirt)); C = C + (F32(.10) * scratch)[..., None]; edge = bell((ax - 12.5) / .5) + bell((np.abs(ax - 26) - 4) / .5); hgt = F32(.09) * foil + F32(.012) * cell * foil + F32(.010) * noise3(P, 5., 12, 2) - F32(.012) * scratch - F32(.02) * edge.astype(F32)
        orm = np.dstack([np.ones_like(foil), F32(.24) + F32(.20) * foil + F32(.18) * dirt + F32(.25) * scratch, F32(.55) * foil]).clip(0, 1); return srgb(np.clip(C, 0, 1)).astype(F32), normals_from(hgt, .74 * 1000 / n * .9), orm.astype(F32), {"Coat Weight": .8, "Coat Roughness": .06}
def webbed(size):
    """The strap: black webbing, woven with ribs across."""
    w, h = max(256, size // 8), max(1024, size // 2); y, x = np.meshgrid((np.arange(h) + .5) / h * 330, (np.arange(w) + .5) / w * 19, indexing="ij"); x, y = x.astype(F32), y.astype(F32); rib = np.sin(x * F32(2 * math.pi / 1.1)) * np.sin((y + F32(.5) * np.floor(x / F32(.55))) * F32(2 * math.pi / 1.2)); g = noise3((x, y, 0 * x), 7., 3, 3); C = np.broadcast_to(lin("#18191b"), (h, w, 3)) * (1 + F32(.35) * rib + F32(.25) * g)[..., None]; return srgb(np.clip(C, 0, 1)).astype(F32), normals_from(F32(.09) * rib + F32(.02) * noise3((x, y, 0 * x), .5, 5, 1), 19 / w), np.dstack([np.ones_like(x), np.full_like(x, .86), 0 * x]).astype(F32)
# ---------------------------------------------------------------- the jacket
def printed(text, high, size=8.):
    """A word as a picture: (how much of it lies at x, y in millimetres around its middle). high = height of the letters."""
    import labels
    w, h = int(round(high * len(text) * 1.15)), int(round(high * 1.6)); keep = labels.SHARP; labels.SHARP = max(1, int(round(size / 2)))
    try: c = labels.Canvas(w, h, "#000000"); c.text(text, w / 2, h / 2, high, "#ffffff", .035, fit=w * .96); a = np.asarray(c.a[..., 0], F32)
    finally: labels.SHARP = keep
    k = a.shape[0] / h; a = a / max(float(a.max()), 1e-6)
    def at(x, y): i, j = np.clip(((y + h / 2) * k), 0, a.shape[0] - 1).astype(int), np.clip(((x + w / 2) * k), 0, a.shape[1] - 1).astype(int); return a[i, j] * (np.abs(x) < w / 2 - .5) * (np.abs(y) < h / 2 - .5)
    return at
def panelled(long, arm, colour="#0c8a3d", dark="#1c2125", band="#c4c9cd", text="OJOL"):
    """The cloth of a jacket with sleeves in cuffs: dark shoulders and a dark strip down the arms, piping between the colours, a band that reflects light, slanting pockets in front, and the word on chest and back. long, arm = length of the body and of the sleeve up to the armhole, in metres."""
    from cloths import dye
    L, A = long * 1000, arm * 1000; g, d, b, w = (np.asarray(dye(c), F32) for c in (colour, dark, band, "#eef0ee")); small, large = printed(text, 17.), printed(text, 62.)
    def f(x, y, k):
        body, arms, front = k < 2, (k == 2) | (k == 4), k == 0; ax = np.abs(x); line = L - 178 + .16 * ax * np.where(front, 1, -1); over = np.where(body, y - line, np.where(arms, 41 - ax, 9.)).astype(F32); C = mix(g, d, ss(over, -.25, .25).astype(F32)); pipe = (bell((over + 1.4) / .9) * (body | arms)).astype(F32); C = mix(C, w, np.clip(pipe * 1.6, 0, 1))
        lo = np.where(body, line - 52, A - 118); s = np.where(body | arms, np.minimum(y - lo, lo + 25 - y), -9.).astype(F32); s = np.where(arms & (ax < 41), np.minimum(s, 9), s); foil = ss(s, -.2, .2).astype(F32); cell = np.clip(bell(((x / F32(1.5)) % 1 - .5) / .10) + bell((((x * F32(.5) + y * F32(.866)) / F32(1.5)) % 1 - .5) / .10) + bell((((x * F32(.5) - y * F32(.866)) / F32(1.5)) % 1 - .5) / .10), 0, 1).astype(F32); C = mix(C, b * (F32(1) - F32(.20) * cell)[..., None], foil)
        word = np.where(front, small(x - 88, y - (L - 152)), np.where(k == 1, large(x, y - (L - 118)), 0)).astype(F32); C = mix(C, w, word)
        # the pockets: a welt along a slanting line, with a dark slit
        t = np.clip((y - 95) / 150, 0, 1); u = (ax - (128 - 34 * t)) * F32(.975); e = np.maximum(np.abs(y - 170) - 75, 0); welt = np.where(front, ss(np.hypot(np.maximum(np.abs(u) - 7, 0), e), .5, 0), 0).astype(F32); slit = np.where(front, bell((u - 7.4) / .7) * (e < .1), 0).astype(F32); C = mix(C, d, welt); C = C * (1 - F32(.75) * slit)[..., None]
        lift = F32(.10) * foil + F32(.12) * word + F32(.45) * welt - F32(.5) * slit + F32(.35) * pipe; return C, C * F32(.94), lift.astype(F32)
    return f
def zipper(p, worn, y0, y1, tape=.0088, pitch=.0023):
    """A zip on the middle of the front, closed from y0 to y1 on the cut: its tapes, every tooth, and the slider with its puller at the top."""
    from kit import Cloth, rest
    s = Cloth(worn); g = worn["g"]; high = np.zeros(g.n); np.maximum.at(high, worn["who"], ((worn["S"] - g.X[worn["who"]]) * worn["N"][worn["who"]]).sum(1)); q = [s.place("front", 0., y) for y in np.linspace(y0, y1, fine(170, 60))]; P, N = np.array([a[0] for a in q]), np.array([a[1] for a in q]); near = np.linalg.norm(g.X[:, None].astype(float) - P[None, ::8], axis=2).min(1) < .012; off = float(np.median(high[near])) + .0004; P, N = flow(P, 4), unit(flow(N, 6)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    def frame(v): a = np.stack([np.interp(v, d, P[:, i]) for i in range(3)], 1); m = np.stack([np.interp(v, d, N[:, i]) for i in range(3)], 1); t = np.stack([np.interp(v, d, G[:, i]) for i in range(3)], 1); t = unit(t); m = unit(m - t * (m * t).sum(1, keepdims=True)); return a, t, m, np.cross(t, m)
    G = unit(np.gradient(P, axis=0)); a, t, m, side = frame(d); c = np.linspace(-1, 1, fine(9, 5)); X = a[:, None] + side[:, None] * (c * tape)[None, :, None]; n, w = X.shape[:2]; Y, M, W = s.near(X.reshape(-1, 3)); up = (Y + M * (off + .0006)).reshape(n, w, 3); low = (Y + M * (off - .0008)).reshape(n, w, 3); W = W.reshape(n, w, -1)
    for _ in range(3): up[1:-1] = .5 * up[1:-1] + .25 * (up[:-2] + up[2:])
    ring = np.concatenate([up, low[:, ::-1]], 1); k = 2 * w; V = ring.reshape(-1, 3); T = outwards(V, grid(n, k), np.repeat((up + low).mean(1) / 2, k, 0)); parts = [rest(p, "zip_tape", V, T, np.full((len(T), 3, 2), .5), np.concatenate([W, W[:, ::-1]], 1).reshape(len(V), -1))]
    mid = up[:, w // 2]; P = flow(mid, 2); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; G = unit(np.gradient(P, axis=0)); step = pitch if LEVEL[0] == 0 else pitch * 2; at = np.arange(.003, d[-1] - .006, step); a, t, m, side = frame(at); O = rounded(.0040, step * .62, .0004, 2); v, f_ = slab(O, .0014, .0003); shift = np.where(np.arange(len(at)) % 2, .0008, -.0008)
    V = (a[:, None] + side[:, None] * (v[None, :, :1] + shift[:, None, None]) + t[:, None] * v[None, :, 1:2] + m[:, None] * v[None, :, 2:]).reshape(-1, 3); T = (f_[None] + (np.arange(len(at)) * len(v))[:, None, None]).reshape(-1, 3); share = np.stack([np.interp(at, d, W[:, w // 2, i]) for i in range(W.shape[2])], 1); parts.append(rest(p, "zip_teeth", V, T, np.full((len(T), 3, 2), .5), np.repeat(share, len(v), 0)))
    a, t, m, side = (x[0] for x in frame(np.array([d[-1] - .006])))
    for wide, tall, thick, lift, down in ((.0088, .0125, .0034, 0., 0.), (.0044, .0070, .0022, .0034, .0005), (.0062, .0300, .0014, .0036, .0165)): v, f_ = slab(rounded(wide, tall, min(wide, tall) * .32), thick, .0004, back=True); V = a + side * v[:, :1] + t * (v[:, 1:2] - down) + m * (v[:, 2:] + lift); parts.append(rest(p, "zip_metal", V, f_, np.full((len(f_), 3, 2), .5), np.tile(share[-1], (len(V), 1))))
    return parts
def zip_pictures(tape="#14171a", teeth="#6e7478"):
    from person import plain
    from shoes import metal
    return dict(zip_tape=lambda n: plain("zip_tape", lin(tape), .82), zip_teeth=lambda n: metal("zip_teeth", teeth, .36), zip_metal=lambda n: metal("zip_metal", "#8a9095", .28))
