"""Old paper: loose sheets, scrolls tied with jute, and scrolls on wooden rods.
A leaf is flat first, with an outline that is torn and not cut. Then it is bent, never stretched: every place keeps its distance along the paper, so wrinkles, stains, and fibres follow the roll.
Everything here is in millimetres until a piece is made. On the flat leaf x runs to the right and y away from the reader, from 0 to its length. In space: s = towards the viewer, x = right, z = up, as in solid.py."""
from release import *
from ground import F32, blur, hexa, mix, skin, ss
from complexion import by_rows, cells3, noise3
from mathutils.geometry import delaunay_2d_cdt
from textiles import strand
TAU, THICK = 2 * math.pi, .42
TONES = dict(tan=("#ddb87e", "#c4935a", "#8d5428", "#4b2811"), honey=("#cda367", "#b18349", "#7d4d28", "#412412"), cream=("#ecdcb8", "#d9bd8a", "#a9743d", "#5f3718"), pale=("#f1e8d0", "#e2cfa6", "#b98a52", "#6d431f"), brown=("#a67445", "#87572f", "#5a341a", "#321a0c"))
f32 = lambda *a: tuple(np.asarray(x, F32) for x in a)

# ---------------------------------------------------------------- the flat leaf
class Leaf:
    """wide x long; tear = how ragged its edges are, crumple = how much it was crushed, look = a tone, painted = the part of its length that gets a picture (what lies hidden in a roll borrows from it), stains = how dirty."""
    def __init__(l, wide, long, seed=1, tear=1., crumple=1., tone="tan", painted=None, stains=1., bites=9, burn=1., one=False):
        l.wide, l.long, l.seed, l.tear, l.crumple, l.tone, l.stains, l.burn, l.one = wide, long, seed, tear, crumple, [hexa(c) for c in TONES[tone]], stains, burn, one; l.lo, l.hi = painted or (0., long); r = np.random.default_rng(seed); l.round = 2 * (wide + long); n = int(bites)
        l.bites = np.stack([r.uniform(0, l.round, n), r.uniform(1.6, 7, n), r.uniform(1.5, 7.5, n) * min(tear, 1.4)], 1) if n else np.zeros((0, 3)); l.map = None
    def outline(l, step):
        """The torn edge against the clock, a point about every `step`."""
        w, h, r = l.wide / 2, l.long, 5.; a = np.linspace(0, math.pi / 2, 9); arc = lambda x, y, k: np.stack([x + r * np.cos(a + k), y + r * np.sin(a + k)], 1); Q = np.concatenate([arc(w - r, r, -math.pi / 2), arc(w - r, h - r, 0), arc(r - w, h - r, math.pi / 2), arc(r - w, r, math.pi)]); Q = np.vstack([Q, Q[:1]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(12, int(d[-1] / step)); s = np.arange(n) / n * d[-1]; at = lambda s: np.stack([np.interp(s % d[-1], d, Q[:, i]) for i in (0, 1)], 1); t = unit(at(s + 3) - at(s - 3)); return at(s) + np.stack([-t[:, 1], t[:, 0]], 1) * l.depth(s)[:, None]
    def depth(l, s):
        q = f32(s, 0 * s + l.seed * 13.7, 0 * s); k = lambda size, seed, o=1: np.abs(noise3(q, size, l.seed + seed, o)); d = .4 + l.tear * (1.9 * k(27, 1) + 1.2 * k(8, 2, 2) + .55 * k(2.2, 3, 2))
        for c, w, deep in l.bites: far = np.abs(s - c); d = d + deep * np.maximum(1 - far / w * (1 + .35 * noise3(q, 1.7, l.seed + 9)), 0) ** .8
        return d
    def far(l, X, Y):
        """How far a place lies from the torn edge, up to 30 mm."""
        if l.map is None:
            k = .6; gx, gy = np.arange(-l.wide / 2 - 4, l.wide / 2 + 4, k), np.arange(-4, l.long + 4, k); x, y = np.meshgrid(gx, gy); m = np.full(x.shape, 30.); near = np.minimum(np.minimum(l.wide / 2 - np.abs(x), y), l.long - y) < 30; E = l.outline(.6).astype(F32); p = np.stack([x[near], y[near]], 1).astype(F32); out = np.empty(len(p), F32)
            for i in range(0, len(p), 20000): b = p[i:i + 20000]; e = E[(np.abs(E[:, 1] - (b[:, 1].min() + b[:, 1].max()) / 2) < (b[:, 1].max() - b[:, 1].min()) / 2 + 32)]; out[i:i + 20000] = np.sqrt(((b[:, None, 0] - e[None, :, 0]) ** 2 + (b[:, None, 1] - e[None, :, 1]) ** 2).min(1)) if len(e) else 30
            m[near] = np.minimum(out, 30); l.map = m.astype(F32), gx[0], gy[0], k
        m, x0, y0, k = l.map; tx, ty = ((X - x0) / k).clip(0, m.shape[1] - 1.001), ((Y - y0) / k).clip(0, m.shape[0] - 1.001); i, j = tx.astype(int), ty.astype(int); f, g = (tx - i).astype(F32), (ty - j).astype(F32); return (m[j, i] * (1 - f) + m[j, i + 1] * f) * (1 - g) + (m[j + 1, i] * (1 - f) + m[j + 1, i + 1] * f) * g
    def look(l, X, Y, side):
        """Colour, height, roughness, and open sky at places of one side: 0 = the side to write on, 1 = its back."""
        X, Y = f32(X, Y); z = np.full_like(X, l.seed * 37.1 + side * 11.3); P = (X, Y, z); s = l.seed * 10 + side * 100; d = l.far(X, Y); c = l.crumple; body = (X, Y, np.full_like(X, l.seed * 37.1)); bend = 1 if side == 0 else -1
        Q = (X + 4 * noise3(body, 34, s % 100 + 1), Y + 4 * noise3(body, 34, s % 100 + 2), body[2]); h, line = 0., 0.; press = .35 + .65 * ss(noise3(body, 70, s % 100 + 3, 2), -.5, .5)
        for i, (size, deep) in enumerate(((31, .040), (15, .044), (7.5, .042), (3.6, .034), (1.8, .022))):  # both sides share the creases: a ridge here is a valley there
            n = np.abs(noise3(Q, size, s % 100 + 20 + i)); up = bend * (1 if i % 2 else -1); h = h + up * n * F32(deep * size * c) * press; here = ss(noise3(body, size * 2.2, s % 100 + 40 + i), -.15, .45); line = np.maximum(line, (1 - ss(n, 0, .10 / (1 + .12 * size))) * here * F32(1. - .12 * i))
        grain, felt = noise3(P, .55, s + 60, 2), noise3((X, Y * F32(.55), z), 1.9, s + 61, 2); fibre = 0.
        for i, (size, thin) in enumerate(((6.5, .010), (4.2, .013), (9.5, .008))): k = noise3((X + 2 * noise3(P, 11, s + 70 + i), Y, z), size, s + 73 + i); fibre = np.maximum(fibre, (1 - ss(np.abs(k), thin * .4, thin * 1.6)) * ss(noise3(P, 5.5, s + 76 + i), .15, .5))
        h = h + F32(.016) * grain + F32(.022) * felt + F32(.020) * fibre; light, mid, dark, burnt = l.tone
        big, small = noise3(P, 85, s + 80, 3), noise3(P, 17, s + 81, 3); C = mix(light, mid, (F32(.42) + F32(.52) * big + F32(.22) * small).clip(0, 1)); k = F32(l.stains)
        rings = noise3(P, 48, s + 82, 2); C = mix(C, dark, (k * F32(.30) * ss(rings, .30, .75) + k * F32(.30) * (1 - ss(np.abs(rings - F32(.42)), 0, .035)) * ss(noise3(P, 30, s + 83), -.1, .5)).clip(0, 1))
        C = C * (1 + F32(.055) * grain + F32(.06) * felt)[..., None]; C = mix(C, dark, (line * F32(.40 * min(c, 1.2)) * (F32(.55) + F32(.45) * small)).clip(0, 1)); C = mix(C, light * F32(1.06), (fibre * F32(.38)).clip(0, 1))
        a, b, own, two = cells3(P, 21., s + 84, .95, False); C = mix(C, dark, k * F32(.62) * (1 - ss(a, .1 + own * .9, .35 + own * 2.1)) * (two > .45)); a, _, own, two = cells3(P, 6.4, s + 85, .95, False); C = mix(C, burnt, F32(.55) * k * (1 - ss(a, .05, .10 + own * .22)) * (two > .62))
        reach = (F32(17) + F32(13) * noise3(P, 40, s + 86, 2)).clip(3, 30) * F32(l.burn); C = mix(C, dark, (ss(d, reach, 0) ** F32(1.6) * F32(.86)).clip(0, 1)); rim = (F32(2.3) + F32(2.4) * noise3(P, 9, s + 87, 2)).clip(.5, 6) * F32(l.burn); C = mix(C, burnt, (ss(d, rim, rim * F32(.15)) * F32(.72)).clip(0, 1)); C = mix(C, light, (ss(d, .55, .1) * F32(.35) * ss(noise3(P, 5, s + 88), 0, .5)).clip(0, 1))
        rough = F32(.80) + F32(.07) * felt - F32(.10) * line + F32(.05) * ss(d, 6, 0); return C.clip(0, 1).astype(F32), h.astype(F32), rough.clip(.45, 1).astype(F32), (1 - F32(.22) * line).astype(F32)
    def turned(l, y):
        """Where on the painted part a place of the length finds its picture: beyond its ends the picture runs back."""
        m = l.hi - l.lo; t = (np.asarray(y, float) - l.lo) % (2 * m); return l.lo + np.where(t < m, t, 2 * m - t)

class Album:
    """The square picture that several leaves share, both sides of each. leaves are laid in rows; one = both sides show the same."""
    def __init__(a, leaves, gap=7.):
        size = lambda l: (l.wide + gap, l.hi - l.lo + gap); area = sum(np.prod(size(l)) * (1 if l.one else 2) for l in leaves); a.side = math.sqrt(area) * .9
        while True:
            a.at, x, y, high, ok = {}, 0., 0., 0., True
            for k, l in enumerate(leaves):
                for side in ((0,) if l.one else (0, 1)):
                    w, h = size(l)
                    if x + w > a.side: x, y, high = 0., y + high, 0.
                    a.at[id(l), side] = l, side, x + w / 2, y + gap / 2 - l.lo; high = max(high, h); x += w; ok &= w <= a.side
            if ok and y + high <= a.side: break
            a.side *= 1.01
        a.gap = gap
    def uv(a, l, side, x, y): _, s, ox, oy = a.at[id(l), 0 if l.one else side]; return np.stack([(ox + (x if s == 0 else -x)) / a.side, (oy + l.turned(y)) / a.side], -1)
    def paint(a, name="paper"):
        n = SIZE; mm = a.side / n
        for l, *_ in a.at.values(): l.far(np.zeros(1), np.zeros(1))
        def rows(r0, r1):
            C, N, O = np.empty((r1 - r0, n, 3), F32), np.zeros((r1 - r0, n, 3), F32), np.empty((r1 - r0, n, 3), F32); N[..., 2] = 1; O[:] = (1, .85, 0); C[:] = next(iter(a.at.values()))[0].tone[1]
            for l, side, ox, oy in a.at.values():
                x0, x1, y0, y1 = (ox - l.wide / 2 - a.gap / 2) / mm, (ox + l.wide / 2 + a.gap / 2) / mm, (oy + l.lo - a.gap / 2) / mm, (oy + l.hi + a.gap / 2) / mm; i0, i1, j0, j1 = max(0, int(x0)), min(n, int(math.ceil(x1))), max(r0, int(y0)), min(r1, int(math.ceil(y1)))
                if i1 <= i0 or j1 <= j0: continue
                x, y = np.meshgrid((np.arange(i0 - 1, i1 + 1) + .5) * mm - ox, (np.arange(j0 - 1, j1 + 1) + .5) * mm - oy); c, h, r, o = l.look(x if side == 0 else -x, y, side); cut = (slice(1, -1), slice(1, -1)); gx, gy = (h[1:-1, 2:] - h[1:-1, :-2]) / F32(2 * mm), (h[2:, 1:-1] - h[:-2, 1:-1]) / F32(2 * mm); k = 1 / np.sqrt(1 + gx * gx + gy * gy); to = (slice(j0 - r0, j1 - r0), slice(i0, i1)); C[to], N[to], O[to] = c[cut], np.dstack([-gx * k, -gy * k, k]), np.dstack([o[cut], r[cut], 0 * r[cut]])
            return C, N, O
        return skin(name, *by_rows(n, rows))

# ---------------------------------------------------------------- how a leaf lies
class Way:
    """Where the places of a leaf are in space. place(x, y) gives points in millimetres; stations = the lengths at which the mesh needs a row of points; seen(side, x, y) = what somebody could ever see."""
    def stations(w, l): return np.arange(0, l.long + 1, pick(3., 8., 22., 70.))
    def across(w, l): return pick(4., 13., 40., 140.)
    def more(w, l): return np.zeros((0, 2))
    def seen(w, side, x, y): return np.ones(len(x), bool)
TURN = lambda: math.radians(pick(5., 14., 26., 45.))
def rows_of(cost, length):
    """Lengths at equal steps of a cost that is given at every tenth of a millimetre."""
    c = np.r_[0, np.cumsum(cost)[:-1]] * .1; n = max(2, int(math.ceil(c[-1]))); return np.interp(np.linspace(0, c[-1], n + 1), c, np.linspace(0, length, len(c)))
class Curled(Way):
    """A sheet on the ground whose corners roll up. curls = (x, y, direction in degrees in which it rolls, radius at the start, radius at the end)."""
    def __init__(w, l, curls, wave=2.6, seed=5):
        w.l, w.curls, w.wave, w.seed = l, [], wave, seed
        for x, y, turn, r0, r1 in curls: t = np.linspace(0, 260, 2601); r = r1 + (r0 - r1) * np.exp(-t / 45); bend = np.cumsum(ss(t, 0, 16) / r) * .1; w.curls.append(((x, y), (math.cos(math.radians(turn)), math.sin(math.radians(turn))), t, np.cumsum(np.cos(bend)) * .1, np.cumsum(np.sin(bend)) * .1))
    def place(w, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); X, Y, Z = x.copy(), y.copy(), 0 * x; P = f32(x, y, 0 * x + w.seed); d = np.minimum(np.minimum(w.l.wide / 2 - np.abs(x), y), w.l.long - y); Z += w.wave * (.55 + .55 * noise3(P, 95, w.seed, 2)).clip(0, 3) + 1.1 * w.l.crumple * np.abs(noise3(P, 30, w.seed + 1)) + (.4 + 2.2 * np.maximum(noise3(P, 26, w.seed + 2), 0)) * ss(d, 22, 0)
        for (px, py), (dx, dy), t, along, up in w.curls: k = (x - px) * dx + (y - py) * dy; on = k > 0; f = np.interp(k, t, along) - k; X += np.where(on, f * dx, 0); Y += np.where(on, f * dy, 0); Z += np.where(on, np.interp(k, t, up), 0)
        return np.stack([w.l.long / 2 - Y, X, Z], -1)
    def more(w, l):
        """More points where the sheet bends."""
        h = pick(1.8, 4.4, 11., 34.); x, y = np.meshgrid(np.arange(-l.wide / 2, l.wide / 2, h), np.arange(0, l.long, h)); p = np.stack([x.ravel(), y.ravel()], 1); on = np.zeros(len(p), bool)
        for (px, py), (dx, dy), *_ in w.curls: on |= (p[:, 0] - px) * dx + (p[:, 1] - py) * dy > -4
        return p[on]
class Roll(Way):
    """A scroll that is rolled up, from radius r0 outwards, its axis along x. gap = from one turn to the next; flap = how much of the end is loose; tied = where along x the cord holds it, and how far from there the flap opens; tele = how far the inner turns stick out at one end."""
    def __init__(w, l, r0, gap, flap=42., tied=0., opens=(14., 95.), most=1., tele=9., oval=.035, dents=1., seed=3, start=0., rest=1 / 75.):
        w.l, w.r0, w.gap, w.tele, w.oval, w.dents, w.seed, w.tied, w.opens, w.most = l, r0, gap, tele, oval, dents, seed, tied, opens, most; y = np.arange(0, l.long + .1, .1); w.y = y; g = gap / TAU
        th = (np.sqrt(r0 * r0 + 2 * g * y) - r0) / g; r = r0 + g * th; w.y1 = l.long - flap; turn = th - np.interp(w.y1, y, th) - math.radians(10) + start; w.th, w.r = th, r; P = np.stack([-r * np.sin(turn), -r * np.cos(turn)], 1); i = min(int(w.y1 * 10), len(y) - 1); w.table = []
        for k in np.linspace(0, 1, 9):
            Q = P.copy()
            if flap > 0:
                u = y[i:] - y[i]; bend = (1 - k) / r[i:] + k * (ss(u, 13, 0) / r[i:] * .55 + rest * ss(u, 4, 20)); a = np.arctan2(P[i, 1] - P[i - 1, 1], -(P[i, 0] - P[i - 1, 0])) + np.r_[0, np.cumsum(bend)[:-1]] * .1; Q[i:, 0] = P[i, 0] - np.r_[0, np.cumsum(np.cos(a))[:-1]] * .1; Q[i:, 1] = P[i, 1] + np.r_[0, np.cumsum(np.sin(a))[:-1]] * .1
            w.table.append(Q)
        w.table = np.array(w.table); w.outer = np.interp(w.y1, y, r); w.last = np.interp(np.interp(w.y1, y, th) - TAU * 1.06, th, y); w.first = np.interp(TAU * 1.06, th, y)
    def place(w, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); k = ss(np.abs(x - w.tied), *w.opens) * w.most * 8; i = np.minimum(k.astype(int), 7); f = k - i; q = y.clip(0, w.l.long) * 10; j = np.minimum(q.astype(int), len(w.y) - 2); g = q - j; T = w.table; P = ((T[i, j] * (1 - g)[..., None] + T[i, j + 1] * g[..., None]) * (1 - f)[..., None] + (T[i + 1, j] * (1 - g)[..., None] + T[i + 1, j + 1] * g[..., None]) * f[..., None])
        a = np.arctan2(P[..., 1], P[..., 0]); R = w.outer; q = f32(np.cos(a) * R, np.sin(a) * R, x); near = 1 + w.oval * np.cos(2 * a) + w.dents * (.020 * noise3(q, 55, w.seed, 2) + .010 * np.abs(noise3(q, 24, w.seed + 1))); return np.stack([-P[..., 0] * near, -(x + w.tele * (.5 - y / w.l.long)), P[..., 1] * near], -1)
    def stations(w, l): return rows_of(np.maximum(1 / (w.r * TURN()), 1 / pick(3., 9., 26., 90.)), l.long)
    def seen(w, side, x, y): return (l_end(w.l, x) < 24) | (y > w.last if side else (y < w.first) | (y > w.y1 - 14) & (l_end(w.l, x) < 110))
    def ring(w, x, off):
        """The way of a cord around the roll at x: the outermost paper at every angle, `off` above it. Angles start at the front (s) and run over the top."""
        y = np.linspace(max(w.last - 30, 0), w.l.long, 4000); P = w.place(np.full(len(y), x), y); a = np.arctan2(P[:, 2], P[:, 0]) % TAU; r = np.hypot(P[:, 0], P[:, 2]); n = 180; m = np.zeros(n); np.maximum.at(m, (a / TAU * n).astype(int) % n, r); m = np.where(m == 0, m.max(), m)
        for _ in range(6): m = np.maximum(m, (np.roll(m, 1) + np.roll(m, -1)) / 2)
        return m + off
class Spread(Way):
    """An open scroll on the ground. far = (rolled turns, rod radius) at the end away from the reader, near = the same at the reader's end, or None for a torn end."""
    def __init__(w, l, far, near=None, gap=1.0, wave=2.4, seed=5):
        w.l, w.seed, w.wave = l, seed, wave; w.rolls = []; y = np.arange(0, l.long + .1, .1); w.y = y; Z = np.zeros(len(y)); g = gap / TAU; w.in_ = np.zeros(len(y)); w.cost = np.full(len(y), 1 / pick(3.4, 9., 26., 90.)); ends = []
        for f, e in ((far, 1), (near, -1)):
            if not f: ends.append(l.long if e > 0 else 0.); continue
            th = np.arange(0, f[0] * TAU, .002); out = f[1] + .5 + g * f[0] * TAU; r = out - g * th; d = np.r_[0, np.cumsum(r[:-1] * .002)]; ends.append(l.long - d[-1] if e > 0 else d[-1]); w.rolls.append((e, ends[-1], out, f[1], th, r, d))
        w.flat = ends[1], ends[0]; mid = sum(w.flat) / 2; S = mid - y
        for e, at, out, rod_, th, r, d in w.rolls: u = (y - at) * e; on = u > 0; t = np.interp(u, d, th); q = np.interp(u, d, r); S = np.where(on, (mid - at) - e * q * np.sin(t), S); Z = np.where(on, out - q * np.cos(t), Z); w.in_ = np.where(on, t / TAU, w.in_); w.cost = np.where(on, np.maximum(1 / (q * TURN()), w.cost), w.cost)
        w.S, w.Z = S, Z
    def axis(w, k): e, at, out, rod_, *_ = w.rolls[k]; return np.array((sum(w.flat) / 2 - at, 0., out)), rod_, out
    def place(w, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); s, z = np.interp(y, w.y, w.S), np.interp(y, w.y, w.Z); lo, hi = w.flat; P = f32(x, y, 0 * x + w.seed); free = ss(y, lo + 2, lo + 45) * ss(y, hi - 2, hi - 45) if len(w.rolls) == 2 else ss(y, hi - 2, hi - 50); d = np.minimum(w.l.wide / 2 - np.abs(x), y if len(w.rolls) == 1 else 99); lift = w.wave * (.55 + .6 * noise3(P, 80, w.seed, 2)).clip(0, 3) + 1.2 * w.l.crumple * np.abs(noise3(P, 32, w.seed + 1)) + (.3 + 2.6 * np.maximum(noise3(P, 24, w.seed + 2), 0)) * ss(d, 20, 0)
        out = np.stack([s, x, z + lift * free], -1)
        for e, at, r1, *_ in w.rolls: on = ss((y - at) * e, 0, 25); c = np.array((sum(w.flat) / 2 - at, r1)); a = np.arctan2(z - c[1], s - c[0]); k = 1 + on * (.020 * noise3(f32(np.cos(a) * r1, np.sin(a) * r1, x), 50, w.seed + 4, 2)); out[..., 0], out[..., 2] = np.where(on > 0, c[0] + (out[..., 0] - c[0]) * k, out[..., 0]), np.where(on > 0, c[1] + (out[..., 2] - c[1]) * k, out[..., 2]); out[..., 1] += on * np.interp((y - at) * e, w.rolls[0][6], w.rolls[0][4] / TAU) * .9 * e
        return out
    def stations(w, l): return rows_of(w.cost, l.long)
    def seen(w, side, x, y): t = np.interp(y, w.y, w.in_); return (l_end(w.l, x) < 20) | (t < (1.08 if side else .30))
def l_end(l, x): return l.wide / 2 - np.abs(x)

def leaf(l, way, album, mat="paper"):
    """The leaf as a piece: two sides, a little apart, and the torn edge between them."""
    ys, hx = way.stations(l), way.across(l); scale = lambda p: np.stack([p[:, 0] / hx, np.interp(p[:, 1], ys, np.arange(len(ys))) + np.minimum(p[:, 1], 0) + np.maximum(p[:, 1] - l.long, 0)], 1); E = l.outline(pick(.55, 1.9, 6., 20.)); nx = max(1, int(l.wide / hx)); x = (np.arange(nx) + .5 - nx / 2) * hx; more = way.more(l); gx, gy = np.meshgrid(x, ys[1:-1]); G = np.stack([gx.ravel(), gy.ravel()], 1)
    if len(more): h = pick(1.8, 4.4, 11., 34.); cells = set(map(tuple, np.round(more / h).astype(int))); near = np.array([tuple(q) in cells for q in np.round(G / h).astype(int)]); G = np.vstack([G[~near], more])
    A, B = scale(E), scale(G); ok = np.ones(len(B), bool)
    for i in range(0, len(B), 4000): b = B[i:i + 4000]; ok[i:i + 4000] = ((b[:, None] - A[None]) ** 2).sum(-1).min(1) > (.12 if len(more) else .20)
    G, B = G[ok], B[ok]; n = len(A); flat = np.vstack([E, G]); r = np.random.default_rng(l.seed); V, _, F, own, *_ = delaunay_2d_cdt([Vector(p) for p in np.vstack([A, B + r.uniform(-.04, .04, B.shape)]).tolist()], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-7); at = np.array([o[0] if o else -1 for o in own]); F = np.array([f for f in F if len(f) == 3]); F = at[F]; F = F[(F >= 0).all(1)]
    a, b, c = flat[F[:, 0]], flat[F[:, 1]], flat[F[:, 2]]; back = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0; F[back] = F[back][:, ::-1]; X, Y = flat[:, 0], flat[:, 1]; P = way.place(X, Y); e = .35; N = unit(np.cross(way.place(X + e, Y) - way.place(X - e, Y), way.place(X, Y + e) - way.place(X, Y - e))); m = flat[F].mean(1); out = []
    for side, k in ((0, 1.), (1, -1.)): T = F[way.seen(side, m[:, 0], m[:, 1])]; T = T if side == 0 else T[:, ::-1]; out.append(Piece((P + N * k * THICK / 2)[T] * .001, mat, (N * k)[T], album.uv(l, side, X, Y)[T]))
    i = np.arange(n); j = (i + 1) % n; U = album.uv(l, 0, X[:n], Y[:n]); inner = album.uv(l, 0, *(flat[:n] * .996 + flat[:n].mean(0) * .004).T); f, g = P + N * THICK / 2, P - N * THICK / 2; O = unit(np.cross(P[j] - P[i], N[i])); quad = lambda a, b, c, d: np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); out.append(Piece(quad(g[i], g[j], f[j], f[i]) * .001, mat, quad(O, O[j], O[j], O), quad(inner[i], inner[j], U[j], U[i]))); return bag(*out)

# ---------------------------------------------------------------- jute cord
LAY = 6  # turns of the cord on its picture
def jute(name="jute", light="#cfae7c", base="#a07c4c", dark="#4a331b"):
    """Three strands of jute. The picture goes once around the cord and six turns along it, so the dark valleys lie where the shape has them."""
    w, h, long, R = 128 * SHARP, 512 * SHARP, 96., 2.5; u, v = np.meshgrid((np.arange(w) + .5) / w * TAU, (np.arange(-1, h + 1) + .5) / h * long); L, D, B = (hexa(c) for c in (light, dark, base)); phi = np.abs((u - TAU * v / (long / LAY) + math.pi / 3) % (TAU / 3) - math.pi / 3)
    def field(size, seed, o=1, twist=-34.): f = lambda v: noise3(f32(R * np.cos(u + TAU * v / twist), R * np.sin(u + TAU * v / twist), v), size, seed, o); k = ss(v, long - 14, long); return f(v) * (1 - k) + f(v - long) * k
    hair, thin, tone = field((.17, .17, 6.), 1), field((.085, .085, 3.4), 2), field(9., 3, 2); valley = ss(phi, .55, 1.04); H = .070 * hair + .035 * thin; C = mix(B.astype(F32), L, (.45 + .45 * hair + .22 * thin + .25 * tone).clip(0, 1)); C = mix(C, D, (valley * .78 + .30 * ss(hair, -.2, -.9)).clip(0, 1)); mmx, mmy = TAU * R / w, long / h
    H = H.astype(F32); gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1))[1:-1] / (2 * mmx), (H[2:] - H[:-2]) / (2 * mmy); k = 1 / np.sqrt(1 + gx * gx + gy * gy); q = slice(1, -1); return skin(name, C[q].astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([1 - .55 * valley[q], np.full((h, w), .92), np.zeros((h, w))]).astype(F32))
def smooth(points, step=.8):
    """A soft line through points in millimetres, with even steps."""
    q = path3(np.asarray(points, float), 14); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(4, int(d[-1] / step)); return np.stack([np.interp(np.linspace(0, d[-1], n + 1), d, q[:, i]) for i in range(3)], 1)
def even(p, step):
    """The same line with even steps."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, d[-1], max(8, int(d[-1] / step)) + 1), d, p[:, i]) for i in range(3)], 1)
def eased(points, r, tight=2.):
    """The same line, nowhere bent into a circle smaller than `tight` times the thickness r of the cord: a real cord cannot fold like paper."""
    h = r * .12; w = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); w /= w.sum(); p = even(np.asarray(points, float), h); soft = lambda a: np.stack([np.convolve(np.pad(a[:, i], 12, mode="reflect", reflect_type="odd"), w, "valid") for i in range(a.shape[1])], 1)
    p = soft(p)
    for _ in range(80):
        bend = np.r_[0, np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1) / h ** 2, 0]; bad = (soft(bend[:, None])[:, 0] > 1 / (tight * r)).astype(float)
        if not bad.any(): break
        k = np.minimum(1, np.convolve(np.pad(bad, 16, mode="edge"), np.hanning(35)[1:-1], "valid"))[:, None]; p = even(p + (soft(p) - p) * k, h)
    return p
def cord(points, r, mat="jute", fluff=1., frayed=(0, 0), seed=1):
    """Cord along a line in millimetres, with loose fibres. frayed = how long the fibres at its two ends are."""
    points = eased(points, r); lay = r * 6.4; p = strand(points * .001, r * .001, mat, 3, lay * .001, step=lay * .001 / pick(26, 9, 3, 1.5), around_=pick(30, 12, 6, 4)); low = points[:, 2].min() - r; p.U = np.where(np.isnan(p.U), 0, p.U) / (TAU * r * .001, lay * LAY * .001); n = int(len(points) * r * .12 * pick(1.5, .30, 0, 0) * fluff); q = np.random.default_rng(seed); out = [p]; t = unit(np.gradient(points, axis=0))
    def hairs(base, way, long, wide, segs):
        """Thin fibres that bend: base and way = n x 3."""
        k = np.linspace(0, 1, segs + 1)[None, :, None]; side = unit(np.cross(way, q.normal(size=way.shape))); bow = side * q.uniform(-.7, .7, (len(way), 1)) - np.array((0, 0, .25)); line = base[:, None] + way[:, None] * long[:, None, None] * k + bow[:, None] * long[:, None, None] * k * k * .6; e = unit(np.cross(way, side))[:, None] * wide * (1 - k * .75); a, b = line - e, line + e; a[..., 2], b[..., 2] = np.maximum(a[..., 2], low), np.maximum(b[..., 2], low); Q = np.concatenate([np.stack([a[:, :-1], b[:, :-1], b[:, 1:]], 2), np.stack([a[:, :-1], b[:, 1:], a[:, 1:]], 2)], 1).reshape(-1, 3, 3); u = np.full((len(Q), 3, 2), .21) + q.uniform(0, .02, (len(Q), 3, 2)); h = Piece(Q * .001, mat, U=u, smooth=80); return [h, h.over()]
    if n: i = q.integers(2, len(points) - 2, n); v = unit(q.normal(size=(n, 3))); v = unit(v - t[i] * (v * t[i]).sum(1, keepdims=True)); w = unit(v * q.uniform(.25, 1, (n, 1)) + t[i] * q.choice((-1., 1.), (n, 1))); out += hairs(points[i] + v * r * .86, w, r * q.uniform(1., 3.2, n), r * .022, pick(3, 2))
    for end, long in zip((0, -1), frayed):
        m = pick(110, 36, 0, 0)
        if long and m: d = t[end] * (-1 if end == 0 else 1); v = q.normal(size=(m, 3)); w = unit(d * q.uniform(.9, 2.2, (m, 1)) + v * .42); out += hairs(points[end] - d * r * .8 + unit(v) * r * q.uniform(.1, .85, (m, 1)), w, long * q.uniform(.45, 1, m), r * .055, pick(4, 2))
    return bag(*out)
def bound(way, x, r, turns=3, knot=52., ends=((6, 4, 2), (10, 9, -4)), other=((-6, -4, 2), (-10, -9, -4)), bow=0., seed=1):
    """The line of a cord that is wound around a roll at x (on the flat leaf) and knotted at the angle `knot` above the front. ends and other = where its two ends run from the knot, as (towards the front, along the roll, up); bow = size of the loops of a bow, 0 for none."""
    K = math.radians(knot); m = max(60, 48 * turns); pitch = 2.04 * r; a = np.linspace(K + .20, K + TAU * turns - .20, m); u = (a - K) / (TAU * turns); q = np.random.default_rng(seed); wob = np.cumsum(q.normal(0, .02, m)); X = (u - .5) * pitch * turns + (wob - np.linspace(wob[0], wob[-1], m)) * r * .3; n = 180
    R = np.array([way.ring(x + (i - (turns - 1) / 2) * pitch, r * .94) for i in range(turns)]); k = np.clip(((a - K) / TAU).astype(int), 0, turns - 1); high = lambda row, b: np.interp(b % TAU / TAU * n, np.arange(n + 1), np.r_[row, row[0]]); mid = way.place(np.array([x]), np.array([way.l.long]))[0][1]; at = lambda b, h, X: np.stack([np.cos(b) * h, mid - X, np.sin(b) * h], -1); body = at(a, np.array([high(R[i], b) for b, i in zip(a, k)]), X)
    t_, n_, x_ = np.array((-math.sin(K), 0, math.cos(K))), np.array((math.cos(K), 0, math.sin(K))), np.array((0, 1., 0)); c = at(np.array([K]), np.array([high(R[turns // 2], K)]), np.array([0.]))[0] + n_ * r * (1.5 if turns > 1 else .8); k = np.linspace(-1, 1, 11); parts = []
    for sign, free in ((1, ends), (-1, other)):  # the two ends go around each other once and leave on opposite sides
        psi = k * math.pi * .95 * sign + (.6 if sign > 0 else .6 + math.pi); helix = c + t_ * (k * r * 3.1 * sign)[:, None] + r * 1.04 * (np.cos(psi)[:, None] * x_ + (np.sin(psi)[:, None] + .25) * n_); tail = []
        if bow: b = bow * (1 if sign > 0 else .9); o = c + n_ * r * 1.6; tail = [o + t_ * (r * 2.4 * sign) + x_ * sign * b * .10, o + x_ * sign * b * .55 + n_ * b * .30 + t_ * b * .16, o + x_ * sign * b * 1.02 + n_ * b * .20, o + x_ * sign * b * .92 - t_ * b * .20 + n_ * b * .06, o + x_ * sign * b * .40 - t_ * b * .12 + n_ * b * .14, o - x_ * sign * r + n_ * r * 1.8]
        parts.append((helix, np.array(tail + [c + np.array(p, float) for p in free])))
    (h1, t1), (h2, t2) = parts; return np.vstack([t1[::-1], h1[::-1], body, h2, t2])
def on_ground(line, r):
    """Keeps a cord above the ground."""
    line = line.copy(); line[:, 2] = np.maximum(line[:, 2], r * .96); return line

# ---------------------------------------------------------------- rods
def timber(name="rod_wood", stain="#4b2c17", light="#7c5130", dark="#1e0f07", brass="#a9813f", bands=()):
    """Dark turned wood. The picture goes around the rod (u) and 130 mm along it (v); bands = (from, to) in millimetres of the length that are brass."""
    w, long, R = 512 * SHARP, 130., 9.; S, L, D, M = (hexa(c) for c in (stain, light, dark, brass))
    def rows(r0, r1):
        u, v = np.meshgrid((np.arange(w) + .5) / w * TAU, (np.arange(r0 - 1, r1 + 1) + .5) / w * long); P = f32(R * np.cos(u), R * np.sin(u), v); warp = noise3(P, 26, 3, 2); g = noise3((P[0] + warp * F32(.8), P[1], P[2]), (1.1, 1.1, 38.), 1, 3); pore = ss(noise3(P, (.16, .16, 4.2), 2), .42, .8); lathe = noise3((P[2], 0 * P[0], 0 * P[0]), .8, 5, 2); C = mix(mix(S, L, (.30 + .55 * g).clip(0, 1)), D, (pore * F32(.7) + F32(.35) * ss(noise3(P, 12, 7, 2), .1, .8)).clip(0, 1)); H = F32(.022) * g - F32(.05) * pore + F32(.012) * lathe; m = np.zeros_like(P[0])
        for a, b in bands: m = np.maximum(m, ss(v, a - .06, a + .06) * ss(v, b + .06, b - .06))
        old = ss(noise3(P, 5.5, 9, 3), -.25, .55); m = m.astype(F32); C = mix(C, mix(M, D * F32(1.6), old * F32(.62)), m); H = H * (1 - m) + m * F32(.010) * noise3(P, .7, 11, 2); rough = mix(F32(.50) + F32(.18) * pore + F32(.10) * warp, F32(.34) + F32(.36) * old, m); gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1))[1:-1] / F32(2 * TAU * R / w), (H[2:] - H[:-2]) / F32(2 * long / w); k = 1 / np.sqrt(1 + gx * gx + gy * gy); q = slice(1, -1); return C[q].clip(0, 1).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([1 - F32(.25) * pore[q], rough[q].clip(.2, 1), m[q] * (1 - F32(.35) * old[q])]).astype(F32)
    return skin(name, *by_rows(w, rows))
def rod(profile, at, half_, mat="rod_wood"):
    """A rod along x through `at`, whose ends stick out of the paper by the profile (distance from the paper, radius), the last point on the axis."""
    q = np.asarray(profile, float); n = pick(64, 28, 14, 8); a = np.linspace(0, TAU, n + 1); out = []; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    for e in (1, -1):
        P = np.stack([np.stack([at[0] + r * np.cos(a), np.full(n + 1, at[1] + e * (half_ + x)), at[2] + r * np.sin(a)], 1) for x, r in q]); U = np.stack(np.broadcast_arrays(a[None] / TAU + (0 if e > 0 else .37), d[:, None] / 130. + (.02 if e > 0 else .52)), -1); I = np.arange(P.shape[0] * (n + 1)).reshape(P.shape[:2]); f = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); V, W = P.reshape(-1, 3), U.reshape(-1, 2); T = T[np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-9]; g = V[T]; N = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); c = g.mean(1) - np.asarray(at); c[:, 1] = 0
        if (N * c).sum() < 0: T = T[:, ::-1]
        out.append(Piece(V[T] * .001, mat, U=W[T], smooth=34))
    return bag(*out)
def rounded(profile, r=.8):
    """Breaks the edges of a turned outline."""
    q = np.asarray(profile, float); out = [q[0]]
    if LEVEL[0] > 1: return q
    for a, b, c in zip(q[:-2], q[1:-1], q[2:]): u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu * .45, lv * .45); s, e = b + u / lu * k, b + v / lv * k; t = np.linspace(0, 1, pick(6, 3))[:, None]; out += list((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.array(out + [q[-1]])
def grounded(p, tilt=0.):
    """Turns the piece by `tilt` degrees around the viewing direction and sets it on the ground."""
    p = p.turn(tilt, (1, 0, 0)) if tilt else p; return p.move(0, 0, -p.P[..., 2].min())
