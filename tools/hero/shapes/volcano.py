"""A stratovolcano, 2 km across and 522 m high, carved by rain: ravines and sharp ridges, ledges of hard lava, an open crater with a dome of fresh lava, and the grey path of its avalanches. Forest covers the middle, terraces and fields the foot."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
from ground import spline
import erosion, hashlib, inspect, pathlib
from erosion import lumps, doubled
R, H = 1000., 521.85; WAY = np.array([math.sin(.17), -math.cos(.17)])  # the crater opens to the front, a little to the right

# ---------------------------------------------------------------- shape
def along(x, y): return x * WAY[0] + y * WAY[1], y * WAY[0] - x * WAY[1]
def young(w, q):
    """The mountain before the rain: layers of lava flows around the summit, an older cone half buried at its shoulder, and the groove below the opening."""
    r, a = w.R / R, w.A; z = H * 1.06 * np.clip(1 - r * (1 + .05 * np.cos(a - 2.2) + .03 * np.cos(2 * a + .6)), 0, None) ** 1.60 * ss(r, 1., .92); s, t = along(w.X, w.Y)
    for k in range(30): b, wide, end = q.uniform(0, 6.283), q.uniform(.05, .14), q.uniform(.35, .95); d = np.angle(np.exp(1j * (a - b - .25 * np.sin(r * 5 + k) * r))); z = z + q.uniform(5, 18) * np.exp(-(d / wide) ** 2) * ss(r, .04, .16) * ss(r, end, end * .80)
    z = z - 34 * np.exp(-(t / (22 + .05 * np.clip(s, 0, None))) ** 2) * ss(s, 20, 90) * ss(s, 820, 300); return z + 30 * np.exp(-(np.hypot(w.X + .31 * R, w.Y - .26 * R) / R / .085) ** 2)
def crater(w, z, q):
    """A horseshoe: the rim is highest at the back, and the front is gone."""
    s, t = along(w.X, w.Y); c, a = np.hypot(s + 4, t), np.arctan2(t, s + 4); wob = lumps(w, 46, q, 4, .6); z = z + 16 * np.exp(-((c - 74 - 7 * wob) / 15) ** 2) * (.25 + np.clip(-np.cos(a), 0, 1)); floor = 446 - .16 * np.clip(s, -60, 200); wall = floor + np.clip(c - 44 - 4 * wob, 0, None) * (1.35 + .35 * wob)
    gate = floor - .42 * np.clip(s - 40, 0, None) + np.clip(np.abs(t) - 26 - .16 * np.clip(s, 0, None) - 5 * wob, 0, None) * 1.25; return np.minimum(np.where(s > 0, z - np.clip(z - gate, 0, None) * ss(s, 350, 150), z), wall)
def avalanche(w, z, q):
    """Hot clouds and mudflows that came out of the opening again and again filled the ravine below it: a floor of grey ash and blocks, a little higher in the middle, that opens into a fan at the foot. Gives (heights, how deep the ash lies)."""
    s, t = along(w.X, w.Y); off = w.R * np.abs(np.angle(np.exp(1j * (w.A - math.atan2(WAY[1], WAY[0]))))); r = w.r; cost = z + .10 * off; i = int(np.argmin(np.where(off[:, 0] < 60, cost[:, np.searchsorted(r, 150)], 1e9))); path = np.zeros(w.m, int)
    for j in range(w.m):  # the deepest line, followed outwards
        if r[j] > 150: near = (i + np.arange(-3, 4)) % w.n; i = int(near[np.argmin(z[near, j] + 1e-3 * np.abs(np.arange(-3, 4)))])
        path[j] = i
    a = np.unwrap(path * w.turn); k = max(3, w.m // 60); a = np.convolve(np.pad(a, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid"); z0 = np.array([z[path[j], j] for j in range(w.m)]); low = np.minimum.accumulate(np.convolve(np.pad(z0, 4, mode="edge"), np.ones(9) / 9, "valid")); cross = w.R * np.angle(np.exp(1j * (w.A - a[None]))); wob = lumps(w, 60, q, 4, .6)
    deep = (17 * ss(r, 120, 260) * ss(r, 1010, 640) + 4 * ss(r, 200, 500))[None] * ss(r, 925, 860)[None]; half = (46 + 60 * ss(r, 560, 900))[None] * (1 + .22 * wob); level = low[None] + deep * (1 - .55 * (np.abs(cross) / half) ** 2.2) + .7 * wob + .35 * lumps(w, 12, q, 3, .6); fill = np.clip(level - z, 0, None) * ss(np.abs(cross), half * 1.25, half * .95) * (r > 125)[None]
    inside = ss(np.hypot(s - 75, t * 1.2) + 16 * wob, 108, 66) * ss(z, 458, 448); return z + fill, np.maximum(ss(fill, .15, 1.6), inside * .9).astype(F32)
def simulate(finest):
    """Heights, water, rills, and the way of the avalanches on the web around the summit."""
    q = np.random.default_rng(7); w = erosion.Web(512, 14., R); old = young(w, q); z = old + lumps(w, 150, q, 5, .6) * 8 * ss(w.R / R, 1., .8) * ss(w.R / R, .0, .2)
    for k, (steps, rate, slide, creep, begin) in enumerate(((80, .013, 3, .8, 80), (30, .012, 4, .5, 55), (14, .011, 4, .22, 30))[:finest]):
        if k: w = w.finer(); z = doubled(z, w.m) + lumps(w, 14. / k, q, 3, .6) * (.9 / k) * ss(w.R / R, 1., .7); old = doubled(old, w.m)
        if k == 1: z = crater(w, z, np.random.default_rng(11))
        base = w.R > R * .995; z = np.where(base, 0, z); tough, wavy = lumps(w, 210, np.random.default_rng(5), 4, .6), lumps(w, 90, np.random.default_rng(6), 3) * 7
        def rock(z): deep = old - z + wavy; lava = ss(.5 + .5 * np.sin(deep / 5.2 + 1.5 * np.sin(deep / 17)), .62, .86) * ss(deep, 2, 9); return np.clip(1 + .45 * tough + 1.3 * lava, .5, 3.), np.interp(z, [0, 120, 300, 420, 520], [.50, .62, .72, .74, .70]) * (1 + .45 * lava)
        z, a = erosion.carve(z, base, w, steps, rock, rate, q, creep=creep, start=begin, slide=slide); print(f"HERO erosion {z.shape}", flush=True)
    z, ash = avalanche(w, z, q)
    rill = erosion.streaks(z, w, q.standard_normal(z.shape).astype(F32), 46); return w, z.astype(F32), a.astype(F32), (rill / rill.std() / 2.2).astype(F32), ash
def simulated(finest):
    """Runs once on a computer; the light copy uses the same mountain."""
    k = hashlib.sha256((pathlib.Path(erosion.__file__).read_text() + "".join(map(inspect.getsource, (along, young, crater, avalanche, simulate))) + str(finest)).encode()).hexdigest()[:12]; f = pathlib.Path(tempfile.gettempdir()) / f"volcano_{k}.npz"
    if not f.exists(): w, *m = simulate(finest); np.savez(f"{f}.part.npz", *m, n=w.n); os.replace(f"{f}.part.npz", f)
    d = np.load(f); return erosion.Web(int(d["n"]), 14., R), [d[f"arr_{i}"] for i in range(4)]
def curved(w, a, px):
    """A map at the pixels of a window, without the edges that straight lines between its places would show."""
    (j, b), (i, c) = spline((w.y + w.plan.long / 2) * px - .5), spline((w.x + w.plan.wide / 2) * px - .5); n, m = a.shape; t = sum(a[np.clip(j + k, 0, n - 1)] * b[k][:, None] for k in range(4)); return sum(t[:, np.clip(i + k, 0, m - 1)] * c[k][None] for k in range(4))
def lava(w):
    """What came out last: a dome of blocks that filled the vent, and a tongue that hangs out of the opening between its own banks."""
    s, t = along(w.X, w.Y); near = (np.hypot(s - 110, t) < 260).any()
    if not near: return np.zeros(s.shape, F32), np.zeros(s.shape, F32)
    n = w.noise; wob, mid, fine = n(26, 61, 4, .6), n(9, 62, 4, .62), n(2.6, 63, 3, .6); c = np.hypot(s - 2, t) / (42 + 6 * wob); dome = 45 * np.clip(1 - np.clip(c, 0, 1) ** 2.4, 0, None) ** .62; bend = t + 9 * np.sin(s / 38) - 3; v = np.clip((s - 16) / 235, 0, 1); half = (15 + 5 * wob + 15 * v) * np.sqrt(np.clip(1 - np.clip((v - .86) / .14, 0, 1) ** 2, 0, 1)) + .01; u = np.abs(bend) / half; tongue = (14 * (1 - v) ** .5 + 5) * np.clip(1 - np.clip(u, 0, 1) ** 3.2, 0, None) ** .55 * (1 - .30 * ss(u, .75, .2)) * (s > 0) * (v < 1); wave = np.sin((s + .012 * bend ** 2) / 3.1 + 1.6 * wob) * ss(u, 1, .4) * (tongue > 1)
    return (np.maximum(dome, tongue) * (1 + .10 * mid + .05 * fine) + .5 * wave).astype(F32), ss(np.maximum(dome, tongue), .5, 3.).astype(F32)
class Mountain:
    def __init__(g):
        g.plan = Plan(2 * R, 2 * R); g.px = pick(4096, 2048, 1024, 512) / (2 * R); g.dense = 1024 * SHARP / (2 * R); web, maps = simulated(pick(3, 3, 2, 2)); w = Window(g.plan, g.px, pad=0); rows = np.array_split(np.arange(len(w.y)), max(1, len(w.y) // 128)); out = []
        for m in maps: out.append(np.concatenate([web.at(m, *np.meshgrid(w.x, w.y[r])).astype(F32) for r in rows]))
        del maps, web; g.h, water, g.rill, g.ash = out; g.fresh = np.zeros_like(g.h)
        for r in rows: v = Window(g.plan, g.px, r[0], r[-1] + 1, 0); more, g.fresh[r] = lava(v); g.h[r] = g.h[r] * ss(np.hypot(v.X, v.Y), R, R * .955) + more; water[r] = ss(np.log10(np.maximum(water[r], 1)), 3.5, 5.1)
        g.h *= F32(H / g.h.max()); g.bed = water; g.half, g.few = g.px / 2, g.px / 4; g.soft, g.near = blur(g.h[::4, ::4], 15 * g.few), blur(g.ash[::4, ::4], 26 * g.few); g.open = shade_map(g.h[::2, ::2], g.half, (9., 34., 110.)).astype(F32)
    def shape(g):
        n = pick(720, 360, 120, 60); a = np.arange(n) / n * 2 * np.pi; rim = np.stack([np.cos(a), np.sin(a)], 1) * R; P = relief(g.h, g.px, g.plan, pick(.62, 2.2, 6., 14.), pick(6, 6, 6, 6)); P = P[np.hypot(P[:, 0], P[:, 1]) < R * (1 - 2.2 / n)]; P, F = triangles_of([rim], P); z = look(g.h, g.px, g.plan, P); z[np.hypot(P[:, 0], P[:, 1]) > R * (1 - 1e-4)] = 0; V = np.c_[P, z]; return piece(V, F, "volcano_skin", UP, flat_uv(P, g.plan))

# ---------------------------------------------------------------- pictures
CROWNS = [hexa(c) for c in ("#25381d", "#2d4220", "#354c26", "#3d552a", "#465f2f", "#4c6333", "#55693a", "#3a5031", "#304a32", "#5c6c3e")]
CROPS = [hexa(c) for c in ("#536b34", "#61793d", "#475f30", "#717f47", "#837e51", "#655743", "#425833", "#716e4d", "#506539", "#79864d", "#545d3f", "#70796a")]; WET = 11
ROOFS = [hexa(c) for c in ("#8f4a35", "#a05a41", "#7b4233", "#b0694c", "#8c8f8f", "#6f5a4c", "#96705a", "#a7a49c")]
class Hamlets:
    """Villages at the foot: their middle, how far they reach, and which way the houses stand."""
    def __init__(s): q = np.random.default_rng(21); a = np.array([4.05, 4.42, 5.10, 5.55, .18, .75, 1.35, 1.95, 2.50, 3.05, 3.55]) + q.normal(0, .05, 11); r = q.uniform(840, 930, 11); s.x, s.y, s.size, s.turn = r * np.cos(a), r * np.sin(a), q.uniform(34, 62, 11), a
    def near(s, X, Y):
        """How much village a place is (1 in the middle), the direction of its lanes, and its middle with its reach."""
        much, turn, at = np.zeros(X.shape, F32), np.zeros(X.shape, F32), np.zeros((*X.shape, 3), F32)
        for x, y, r, t in zip(s.x, s.y, s.size, s.turn):
            if abs(np.clip(y, Y.min(), Y.max()) - y) > r * 1.6: continue
            m = np.clip(1.5 - np.hypot(X - x, (Y - y)) / r, 0, 1); on = m > much; turn = np.where(on, t, turn); at[on] = (x, y, r); much = np.maximum(much, m)
        return much.astype(F32), turn.astype(F32), at
def crowns(w, wood, sizes, mid):
    """Trees beside each other, seen from above: (height of the crowns, colour)."""
    top, kind, light = np.zeros(wood.shape, F32), np.zeros(wood.shape, F32), np.zeros(wood.shape, F32)
    leafy, twigs, there = w.noise(1.5, 51, 2, .6), w.noise(.62, 52, 1), np.clip(wood * 1.25 - .1, 0, 1)
    for size, seed, much, high in sizes:
        if size * w.px < 1.5: continue
        x, y, _, (p, i, j, e) = w.cells(size, seed, 4, .80); r = size * (.27 + .26 * p); k = np.hypot(x, y) / r * (1 + .17 * leafy + .07 * twigs); a = np.sqrt(np.maximum(1 - k * k, 0)) * r * (.62 + .10 * leafy + .07 * twigs) * high * (e < there * much); on = a > top; top, kind, light = np.where(on, a, top), np.where(on, i, kind), np.where(on, j, light)
    return top, np.stack(CROWNS)[np.clip(kind * 9.99 + .9 * mid, 0, 9.99).astype(int)] * (.92 + .15 * light)[..., None]
def face(g, w, homes=Hamlets()):
    """Colour, normal, and surface of a window of the mountain."""
    n = w.noise; h0 = curved(w, g.h, g.px); gy, gx = np.gradient(h0, 1 / w.px); steep = np.hypot(gx, gy); rill, ash, fresh, bed = (w.at(m, g.px) for m in (g.rill, g.ash, g.fresh, g.bed)); open_, soft, near = w.at(g.open, g.half), w.at(g.soft, g.few), w.at(g.near, g.few); r = np.hypot(w.X, w.Y) / R; hollow = 1 - open_; T = np.random.default_rng(3).random((4096, 3)).astype(F32)
    big, mid, small, fine, grit = n(260, 1, 4, .55), n(62, 2, 4, .6), n(15, 3, 4, .62), n(3.4, 4, 3, .62), n(1.0, 5, 2, .6); z = h0 + 14 * big + 10 * mid + 4 * small; one = lambda x: np.clip(x, 0, 1); vent = ss(np.hypot(w.X + 1, w.Y + 4), 104, 78)
    # cinders and ash of old eruptions: pale on the ribs, dark in the gullies, rusty near the vent, with ledges of lava where it is steep
    c = mix(hexa("#48413c"), hexa("#91867a"), one(.45 + .24 * rill + .15 * small + .13 * fine + .08 * grit - .5 * hollow)); c = mix(c, hexa("#b0a493"), ss(n(38, 6, 4, .62) + .45 * rill, .7, 1.7) * .55); c = mix(c, hexa("#7c5442"), ss(mid + .4 * rill + .2 * fine, .35, 1.3) * ss(h0, 340, 450) * .60); h = .50 * rill + .30 * small + .15 * fine + .05 * grit
    ledge = ss(steep + .18 * small + .10 * fine, 1.02, 1.42); x = (h0 + 2.6 * small + .7 * fine + 4 * mid) / 1.9 + 40; i = np.floor(x).astype(int); e = ss(x - i, .25, .75); L = T[:, 1] * 2 - 1; layer = (L[i % 4096] * (1 - e) + L[(i + 1) % 4096] * e) * (.65 + .35 * ss(mid + small, -1, 1)); L = T[:, 2]; rust = L[i % 4096] * (1 - e) + L[(i + 1) % 4096] * e; rock = mix(hexa("#37322f"), hexa("#857a6e"), one(.42 + .26 * layer + .18 * fine + .12 * grit + .12 * rill)); rock = mix(rock, hexa("#7a4c39"), ss(rust + .10 * fine, .74, .95) * .5); ledge = np.maximum(ledge, vent * ss(steep, .72, 1.0)); c = mix(c, rock, ledge * .92); h = h + ledge * (.70 * layer + .34 * fine + .30 * small)
    a, b, i, _ = w.stones(3.0, 7, one(.05 + .16 * ss(fine + small, .3, 1.6)), .5); c = mix(c, mix(hexa("#45403b"), hexa("#7e756b"), i), b * .7); h = h + a * .7; ro = np.full(c.shape[:2], .94, F32)
    # grass and ferns climb highest in the hollows
    green = ss(z + 60 * hollow + 7 * rill, 446, 372) * (1 - .75 * ledge) * (1 - vent) * ss(small + .6 * fine + .4 * rill + ss(z, 430, 360) * 3.2, -.2, 1.2); turf = mix(hexa("#535a30"), hexa("#8c8850"), one(.46 + .22 * rill + .22 * small + .16 * fine + .10 * grit)); turf = mix(turf, hexa("#45532a"), one(hollow * 2.2) * .7); c = mix(c, turf, green * .94); a, b, i, _ = w.stones(2.4, 8, green * ss(small + .5 * fine + 2.4 * ss(z, 430, 350), .2, 2.2) * .85, .6, True); c = mix(c, mix(hexa("#2f3f1e"), hexa("#5c6a35"), i) * (.75 + .35 * one(a))[..., None], b * .9); h = h * (1 - .5 * green) + a * .8
    # what grows where: fields on gentle ground, villages between them, forest on everything else
    much, turn, at = homes.near(w.X, w.Y); town = ss(much + .10 * small, .30, .55); tame = ss(z + 24 * ss(steep, .30, .75) + 40 * hollow, 128, 84) * ss(steep, .80, .56); tame = tame * ss(ash + .1 * small, .30, .08); wild = ss(n(52, 9, 4, .62) + .3 * small, .72, .95) * ss(r, .99, .95); gully = ss(bed + 1.1 * hollow + .12 * small, .40, .74) * ss(r, .985, .93); tame = one(np.maximum(tame * (1 - np.maximum(wild, gully)), town)); wood = ss(z + 40 * hollow, 392, 338) * (1 - tame) * (1 - .9 * ss(steep, 1.45, 1.9))
    top, leaf = crowns(w, wood, ((6.4, 10, .60, 1.2), (4.9, 11, .95, 1.1), (4.1, 14, .95, 1.), (3.4, 12, .95, .95), (2.7, 13, .95, .85)), mid); full = ss(top, .10, .7); leaf = mix(leaf, np.mean(CROWNS, 0) * np.array((.80, .86, .84), F32) * (1 + .16 * small + .12 * mid)[..., None], .62 + 0 * full); lush = mix(mix(hexa("#1d2b13"), hexa("#293c1c"), one(.5 + small)), leaf, full * .9) * (one(.66 + .28 * top) * (1 + .09 * fine + .08 * grit) * (.93 + .12 * mid * .5 + .10 * big * .5))[..., None]; lush = mix(lush, lush * np.array((.80, .98, 1.06), F32) * .86, one(hollow * 2.4)); lush = mix(lush, lush * 1.12 + hexa("#2a2a14") * .18, ss(z, 300, 385)); c = mix(c, lush, wood * .97); h = h * (1 - .8 * wood) + top * wood * .85
    # fields: steps that follow the slope, narrow where it is steep, wide at the foot, each cut into plots
    lift = h0 / 2.3 + (1 - r) * R / 21 + .55 * n(46, 14, 3) + .16 * n(12, 15, 3); k = np.floor(lift); v = lift - k; K = k.astype(int); N = 130 + np.floor(T[(K * 37) % 4096, 1] * 40); u = (np.arctan2(w.Y, w.X) / (2 * np.pi) + 1) * N + T[(K * 37) % 4096, 0] + .10 * n(18, 16, 3); m = np.floor(u); own = (K * 7919 + (m.astype(int) % N.astype(int)) * 104729) % 4096; tone = np.clip(T[own, 1] * 11.99, 0, 11.99).astype(int); rows = np.sin(np.where(T[own, 0] > .5, v * 44, (u - m) * 150)); crop = np.stack(CROPS)[tone] * (.90 + .20 * T[own, 2] + .10 * fine + .09 * grit + .06 * rows)[..., None]
    bank = np.maximum(ss(v, .82, .90) * ss(steep, .08, .22), np.maximum(ss(v, .070, .030), ss(v, .930, .970)) * .9); hedge = ss(np.abs(u - m - .5), .462, .482); edge = np.maximum(bank, hedge); crop = mix(crop, mix(hexa("#424e27"), hexa("#77743f"), one(.5 + .4 * small + .3 * grit)), edge * .85); wet = (tone == WET) * (1 - edge) * tame * (1 - town); c = mix(c, crop, tame); h = h * (1 - .9 * tame) + tame * (1.3 * (ss(v, .82, 1.) - v) * ss(steep, .06, .20) + .12 * edge + .04 * rows * (1 - wet) * (1 - edge)); ro = ro * (1 - wet) + .22 * wet
    trees, leaf = crowns(w, tame * (1 - town) * one(.10 + .34 * ss(small + .6 * mid, .35, 1.4)), ((4.6, 17, .9, 1.2), (3.1, 18, .8, 1.)), mid); on = ss(trees, .06, .4); c = mix(c, leaf * (.72 + .34 * one(trees))[..., None], on); h = h + trees * .8; ro = mix(ro, .94, on)
    # villages: roofs along lanes, yards, and trees between the houses
    if town.any():
        cs, sn = np.cos(turn), np.sin(turn); bx, by = w.X - at[..., 0] + 5 * n(75, 31, 2), w.Y - at[..., 1] + 5 * n(75, 32, 2); p, q = bx * cs + by * sn, by * cs - bx * sn; gx_, gy_ = 11.5, 13.; i, j = np.floor(p / gx_), np.floor(q / gy_); own = (i.astype(int) * 7349 + j.astype(int) * 3571 + (turn * 100).astype(int) * 97) % 4096; fx, fy = p - (i + .5) * gx_ - (T[own, 0] - .5) * 2.6, q - (j + .5) * gy_ - (T[own, 1] - .5) * 3.; lx, ly = 3.0 + 1.2 * T[(own + 5) % 4096, 0], 3.8 + 1.4 * T[(own + 9) % 4096, 1]; there = (T[(own + 3) % 4096, 2] < .74) * (np.hypot((i + .5) * gx_, (j + .5) * gy_) < at[..., 2] * (.72 + .45 * T[(own + 17) % 4096, 1])); roof = ss(np.abs(fx), lx + .12, lx - .12) * ss(np.abs(fy), ly + .12, ly - .12) * there; yard = town * (1 - roof); c = mix(c, mix(hexa("#7a6a52"), hexa("#a29277"), one(.5 + .3 * small + .3 * fine)), yard * .55); lane = ss(np.abs(q / gy_ - np.round(q / gy_)) * gy_, 1.7, 1.2) * town; c = mix(c, hexa("#8f8a83"), lane * .85)
        rise = np.where(np.abs(fx) < lx, (lx - np.abs(fx)) * .62 + 2.4, 0); tile = np.stack(ROOFS)[(T[(own + 11) % 4096, 0] * 7.99).astype(int)] * (.86 + .12 * np.sign(fx) + .10 * fine + .06 * np.sin(fx * 9))[..., None]; c = mix(c, tile, roof); h = h * (1 - town * .7) + roof * rise; ro = mix(ro, .80, roof); shade = ss(np.abs(fx), lx + 1.6, lx) * ss(np.abs(fy), ly + 1.6, ly) * there * (1 - roof); c = c * (1 - .40 * shade)[..., None]
        trees, leaf = crowns(w, town * (1 - roof) * (1 - lane) * .62, ((5.2, 27, .8, 1.35), (3.6, 28, .8, 1.1)), mid); on = ss(trees, .08, .5) * (1 - roof); c = mix(c, leaf * (.66 + .30 * one(trees))[..., None], on); h = h + trees * on * 1.1
    # a road around the foot, at one height, and the beds of the rivers
    f = soft + 5 * n(150, 29, 2) - 17; f = np.abs(f) / np.maximum(np.hypot(*np.gradient(f, 1 / w.px)), .10); road = ss(f, 2.5, 1.9) * (1 - ss(bed, .5, .8)) * ss(ash, .2, .05); c = mix(c, hexa("#5b5955") * (1 + .08 * fine)[..., None], road * .95); h = h * (1 - road); stream = ss(bed + .10 * small, .84, .98) * ss(h0, 210, 130); c = mix(c, mix(hexa("#68635a"), hexa("#a19a8b"), one(.5 + .4 * fine + .3 * grit)), stream * .8); h = h * (1 - .6 * stream)
    # the way of the hot clouds: scorched trees at its rim, then grey ash with blocks and the channels that rain has cut since
    rim = ash + .16 * small + .06 * fine; gone = ss(rim, .34, .62); burnt = ss(near * (1 + .8 * small + .6 * mid), .05, .30) * (1 - gone); c = mix(c, mix(hexa("#544a3a"), hexa("#8b7c62"), one(.5 + .4 * small + .3 * fine)) * (.80 + .25 * one(top * .5))[..., None], burnt * .82); run = ss(np.abs(n(26, 19, 4, .6, 3.2)), .16, .02); vein = n(9, 28, 4, .62, 4.); dust = mix(hexa("#5e5851"), hexa("#aaa194"), one(.50 + .22 * n(70, 20, 3, .6, 2.4) + .18 * small + .16 * vein + .14 * fine + .10 * grit - .36 * run - .22 * vent)); dust = mix(dust, hexa("#80695a"), ss(n(40, 33, 3) + .3 * vein, .6, 1.5) * .35); a, b, i, _ = w.stones(2.2, 21, gone * one(.14 + .24 * small + .30 * vent), .6); a2, b2, i2, _ = w.stones(5.0, 22, gone * (.07 + .12 * vent), .6); dust = mix(dust, mix(hexa("#524c47"), hexa("#958c82"), i), b * .85); dust = mix(dust, mix(hexa("#46413d"), hexa("#8b8278"), i2), b2 * .9); c = mix(c, dust, gone); h = h * (1 - gone) + gone * (.45 * small + .30 * vein + .22 * fine + .08 * grit - .75 * run + np.maximum(a, a2)); ro = mix(ro, .95, gone)
    # fresh lava, and sulphur where gas comes out
    if fresh.any(): (a, b, i, _), (a2, b2, i2, _), (a3, b3, i3, _) = w.stones(8.5, 23, fresh * .42, .75), w.stones(4.0, 24, fresh * .62, .8), w.stones(1.8, 27, fresh * .85, .75); a, i = np.maximum(a, np.maximum(a2, a3)), np.maximum(i * b, np.maximum(i2 * b2, i3 * b3)); new = mix(hexa("#2b2726"), hexa("#71675f"), one(.24 + .24 * small + .22 * fine + .12 * grit + .40 * i)); new = mix(new, hexa("#83503c"), ss(n(17, 25, 3) + .35 * fine, .7, 1.4) * .55); c = mix(c, new, fresh); h = h * (1 - fresh) + fresh * (a * 1.1 + .55 * small + .34 * fine)
    fume = ss(n(14, 26, 4, .68) + .3 * fine + .2 * rill, .80, 1.55) * vent * (1 - .6 * fresh); c = mix(c, hexa("#c9bd86"), fume * .62)
    c = c * (.62 + .38 * open_)[..., None]; q = ring; return c[q].astype(np.float16), lit(h + h0, w.px).astype(np.float16), np.dstack([open_, one(ro), 0 * ro])[q].astype(np.float16)
def skin_of(g): return g.plan.paint(g.dense, lambda w: face(g, w))
_made = []
def mountain():
    if not _made: _made.append((LEVEL[0], Mountain()))
    if _made[-1][0] != LEVEL[0]: _made.append((LEVEL[0], Mountain()))
    return _made[-1][1]
def paint(): c, n, o = skin_of(mountain()); skin("volcano_skin", c.astype(F32), n.astype(F32), o.astype(F32))
def build(): return bag(mountain().shape())
def plain(size, wh):
    """The place for the photos: low sun over a plain of fields that fades into haze."""
    k = garden(size, wh); o = bpy.data.objects["_floor"]; o.location.z = -.06; o.scale = (40, 40, 1); bpy.data.objects["_sun"].rotation_euler = (math.radians(57), 0, math.radians(-62)); bpy.data.objects["_sun"].data.energy = 5; t = o.data.materials[0].node_tree; N, link = t.nodes, t.links.new; b = N["Principled BSDF"]
    at = N.new("ShaderNodeNewGeometry"); cells = N.new("ShaderNodeTexVoronoi"); cells.inputs["Scale"].default_value = .034; tone = N.new("ShaderNodeValToRGB"); link(at.outputs["Position"], cells.inputs["Vector"]); split = N.new("ShaderNodeSeparateColor"); link(cells.outputs["Color"], split.inputs[0]); link(split.outputs[0], tone.inputs[0]); e = tone.color_ramp.elements; e[0].color, e[1].color = (.055, .085, .026, 1), (.120, .125, .052, 1); [setattr(e.new(a), "color", (*c, 1)) for a, c in ((.30, (.070, .105, .032)), (.55, (.092, .120, .040)), (.75, (.105, .092, .055)))]; link(tone.outputs[0], b.inputs["Base Color"])
    far = N.new("ShaderNodeCameraData"); fade = N.new("ShaderNodeMapRange"); fade.inputs[1].default_value, fade.inputs[2].default_value = 2300, 12000; fade.interpolation_type = "SMOOTHSTEP"; haze = N.new("ShaderNodeEmission"); haze.inputs[0].default_value = (.69, .735, .76, 1); haze.inputs[1].default_value = .85; both = N.new("ShaderNodeMixShader"); link(far.outputs["View Distance"], fade.inputs[0]); link(fade.outputs[0], both.inputs[0]); link(b.outputs[0], both.inputs[1]); link(haze.outputs[0], both.inputs[2]); link(both.outputs[0], next(x for x in N if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    W = bpy.context.scene.world.node_tree; N, link = W.nodes, W.links.new; ramp, bg = (next(x for x in N if x.type == t) for t in ("VALTORGB", "BACKGROUND")); ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.69, .735, .76, 1), (.13, .30, .60, 1); at, cloud, see, both = (N.new("ShaderNode" + x) for x in ("TexCoord", "TexNoise", "MapRange", "MixRGB")); flat_ = N.new("ShaderNodeMapping"); flat_.inputs["Scale"].default_value = (1, 1, 3.4); cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value, cloud.inputs["Roughness"].default_value = 2.3, 9, .60; see.inputs[1].default_value, see.inputs[2].default_value, see.inputs[4].default_value = .50, .72, .80; link(at.outputs["Generated"], flat_.inputs[0]); link(flat_.outputs[0], cloud.inputs["Vector"]); link(cloud.outputs[0], see.inputs[0]); link(see.outputs[0], both.inputs[0]); link(ramp.outputs[0], both.inputs[1]); both.inputs[2].default_value = (.86, .87, .87, 1); link(both.outputs[0], bg.inputs[0]); return k
VIEWS, STAGE = ((24, 6, 0, 0, 200, 2950), (0, 28)), plain
CLOSE = (11, 15, 55, -190, 365, 980)
if __name__ == "__main__": release("volcano", "nature", "Volcano (background)", paint, build, VIEWS, 1.25)
