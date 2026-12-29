"""Flooded fields: soft mud, banks to walk on, still brown water between the plants, and the soil of the cut sides.
Heights and water level are functions of the place, as in ground.py, so that the shape and the pictures fit at every size."""
from rice import *
ring = (slice(1, -1),) * 2
CHIPS = [hexa(c) for c in ("#6b5a43", "#8a7656", "#4c3f31", "#a08b68", "#74624a", "#58493a")]
class Wet:
    """A piece of wet ground, wide x long metres. shape(window) -> (height, water level) in metres; mud = (dark, light); the pictures are `sharp` pixels wide."""
    def __init__(g, wide, long, shape, low=-.35, mud=("#4b3b2a", "#8d7654"), water="#6f5f42", green=.35, px=None, tol=None, seed=1, weed=.4, straw=.5, open_=(.03, .12, .4), scum=.35, shine=1.):
        g.wide, g.long, g.shape, g.low, g.mud, g.water, g.green, g.seed, g.weed, g.straw, g.tol, g.scum, g.shine = wide, long, shape, low, mud, water, green, seed, weed, straw, tol, scum, shine; g.plan = Plan(wide, long); g.px = px or (420 if HERO else 200); g.dense = 1024 * SHARP / max(wide, long); h, level = shape(Window(g.plan, g.px, pad=0)); g.h, g.level = h.astype(F32), np.broadcast_to(level, h.shape).astype(F32); g.turf = None; g.deep = g.level - g.h; g.open = shade_map(g.h, g.px, open_)
    def at(g, P, a=None): return look(g.h if a is None else a, g.px, g.plan, P)
    def ground(g):
        """The mud with its banks (its normal picture holds the whole shape), and the four cut sides down to `low`."""
        t = g.tol or 1.; P = relief(g.h, g.px, g.plan, pick(.0022, .012, .03, .06) * t, pick(5, 6, 6, 7)); P, F = triangles_of([], P); V = np.c_[P, g.at(P)]; out = [piece(V, F, "wet_mud", UP, flat_uv(P, g.plan))]; a, b = g.wide / 2, g.long / 2
        for p, d, L in (((-a, -b), (1, 0), g.wide), ((a, -b), (0, 1), g.long), ((a, b), (-1, 0), g.wide), ((-a, b), (0, -1), g.long)):
            p, d = np.array(p, float), np.array(d, float); on = np.abs((V[:, 0] - p[0]) * d[1] - (V[:, 1] - p[1]) * d[0]) < 2e-4; e = V[on]; s = (e[:, :2] - p) @ d; i = np.argsort(s); e, s = e[i], s[i]; n = len(s); k = np.arange(n - 1); out.append(piece(np.r_[np.c_[e[:, :2], np.full(n, g.low)], e], np.r_[np.c_[k, k + 1, k + n + 1], np.c_[k, k + n + 1, k + n]], "soil_cut", None, np.r_[np.c_[s / 4, 0 * s], np.c_[s / 4, e[:, 2] - g.low]]))
        return out
    def pool(g):
        """The water: its line follows the mud."""
        f = np.clip(g.deep + .0015, -.05, .05).astype(F32); loops = outlines(f, g.px, g.plan, pick(.0025, .010, .03, .08), pick(.004, .01, .04, .1))
        if not loops: return []
        q = np.random.default_rng(3); s = pick(.12, .4, 1., 2.); x, y = np.meshgrid(np.arange(-g.wide / 2 + s / 2, g.wide / 2, s), np.arange(-g.long / 2 + s / 2, g.long / 2, s)); inner = np.stack([x.ravel(), y.ravel()], 1); inner = inner[look(f, g.px, g.plan, inner) > .012]; P, F = triangles_of(loops, inner); H, W = f.shape; c = P[F].mean(1); z = g.level[np.clip(((c[:, 1] + g.long / 2) * g.px).astype(int), 0, H - 1), np.clip(((c[:, 0] + g.wide / 2) * g.px).astype(int), 0, W - 1)]; V = np.c_[P[F].reshape(-1, 2), np.repeat(z, 3)]; return [piece(V, np.arange(len(V)).reshape(-1, 3), "field_water", UP, flat_uv(V, g.plan))]
    def paint_mud(g):
        s = g.seed * 1000
        def f(w):
            n = w.noise; h0, deep, open_ = w.at(g.h, g.px), w.at(g.deep, g.px), w.at(g.open, g.px); spot, mid, fine, grit = n(.55, s + 1, 4, .6), n(.09, s + 2, 4, .62), n(.012, s + 3, 3, .6), n(.0035, s + 4, 2, .6); dry = ss(-deep + .035 * spot + .012 * mid, .035, .15); wet = ss(deep, -.055, -.004); under = ss(deep, .0, .012)
            c = mix(hexa(g.mud[0]), hexa(g.mud[1]), np.clip(.40 + .30 * dry + .20 * spot + .20 * mid + .10 * fine + .05 * grit, 0, 1)); h = .0040 * mid + .0015 * fine + .0005 * grit
            v, w_, crack, _ = (*w.plates(.085, s + 5, 1., .9, (.012 * n(.05, s + 6, 2), .012 * n(.05, s + 7, 2))), 0, 0); crack = ss(v, .10, .0) * dry * ss(spot + .4 * mid, .0, .7); c = c * (1 - .55 * crack)[..., None]; h = h - .004 * crack
            for size, k, much in ((.016, 8, .16), (.007, 9, .30)):
                if size * w.px < 1.5: continue  # finer than the picture
                a, b, i, _ = w.stones(size, s + k, np.clip(much * (.4 + .8 * dry) + .10 * spot, 0, .7), .5); c = mix(c, np.stack(CHIPS)[(i * 5.99).astype(int)] * (1 + .12 * fine)[..., None], b * .8); h = np.where(b > .5, np.maximum(h, a), h)
            if g.turf is not None:  # a thick mat of grass, seen from above as a tangle of blades
                turf = ss(w.at(g.turf, g.px) + .30 * spot + .22 * mid, .30, .80); lines = n(.0045, s + 13, 2, .6, 9.) * .6 + n(.0060, s + 14, 2, .6, .16) * .6; tuft = n(.030, s + 15, 3, .62); clump = n(.11, s + 17, 3, .6); green = mix(hexa("#33481a"), hexa("#7f9a3f"), np.clip(.38 + .26 * lines + .28 * tuft + .20 * clump + .10 * spot, 0, 1)); green = mix(green, hexa("#a8964f"), ss(n(.12, s + 16, 3) + .5 * lines, .55, 1.3) * .6); c = mix(c, green, turf * .94); h = h * (1 - .5 * turf) + turf * (.0090 * tuft + .0018 * lines + .020 * clump)
            grass = ss(dry + .35 * spot + .2 * mid, .55, 1.15) * g.green; c = mix(c, mix(hexa("#46521f"), hexa("#7f8a3c"), np.clip(.5 + .3 * mid + .35 * fine, 0, 1)), grass * ss(fine + .6 * grit, -.5, .5) * .85); slime = ss(np.abs(deep + .004), .022, .004) * ss(n(.30, s + 10, 3) + .4 * mid, .1, .9); c = mix(c, hexa("#5a6328"), slime * .45)
            bits = ss(np.abs(n(.010, s + 11, 2, .5, .22)), .10, .02) * ss(n(.035, s + 12, 2), .55, 1.0) * g.straw * (1 - under); c = mix(c, hexa("#c2a76c") * (1 + .1 * fine)[..., None], bits * .75); h = h + .0016 * bits
            c = c * (1 - .42 * np.maximum(wet, under * .8))[..., None]; film = wet * (1 - under) * ss(.5 * mid + .4 * fine - h * 90, -.45, .35) * g.shine; h = h * (1 - .65 * film); ro = .95 - .40 * wet - .38 * film; c = c * (.50 + .50 * open_)[..., None]; q = ring; return c[q].astype(np.float16), lit(h + h0, w.px).astype(np.float16), np.dstack([open_, np.clip(ro, .10, 1), 0 * ro])[q].astype(np.float16)
        return g.plan.paint(g.dense, f)
    def paint_water(g):
        """Brown water: clear at the rim, thick where it is deep, with duckweed that the wind drove together and a skin of dust."""
        s = g.seed * 1000 + 500
        def f(w):
            n = w.noise; deep = w.at(g.deep, g.px); spot, mid, fine = n(.9, s + 1, 4, .62), n(.10, s + 2, 4, .6), n(.012, s + 3, 3, .6); c = mix(hexa(g.water) * .70, hexa(g.water) * 1.08, np.clip(.5 + .30 * spot + .16 * mid, 0, 1)); a = ss(deep + .002 * mid, .0, .006) * (.50 + .46 * (1 - np.exp(-np.maximum(deep, 0) / .022))); h = .00030 * n(.26, s + 4, 3) + .00006 * n(.05, s + 5, 2); ro = .035 + 0 * a
            scum = ss(np.abs(n(.35, s + 6, 4, .66)), .10, .01) * ss(spot + .3 * mid, .0, .8); c = mix(c, hexa("#a89a78"), scum * g.scum); ro = ro + .20 * scum; drift = ss(spot * .8 + .55 * n(.22, s + 7, 4, .66) + .55 * ss(deep, .05, .0), 1.25 - g.weed, 1.75 - g.weed); weed = np.zeros_like(a)
            for size, k in ((.0072, 8), (.0060, 9), (.0052, 10)):
                if size * w.px < 1.5: c = mix(c, hexa("#7f9a3a"), drift * .5); continue
                d, b, i, j = w.stones(size, s + k, drift * 1.1, .10, True); top = mix(hexa("#5f7f26"), hexa("#a9bf4e"), np.clip(.35 + .5 * i + 25 * d / size * .1 + .1 * fine, 0, 1)); c = mix(c, top, b); h = h + d * b * .5; ro = np.where(b > .5, .42, ro); weed = np.maximum(weed, b)
            a = np.maximum(a, weed * .97); q = ring; return np.dstack([c, a])[q].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([1 + 0 * a, np.clip(ro, .03, 1), 0 * a])[q].astype(np.float16)
        return g.plan.paint(g.dense, f)
    def paint(g):
        for name, p, alpha in (("wet_mud", g.paint_mud, False), ("field_water", g.paint_water, True)): c, n, o = p(); skin(name, c.astype(F32), n.astype(F32), o.astype(F32) if not LEVEL[0] else (o[::2, ::2] + o[1::2, ::2] + o[::2, 1::2] + o[1::2, 1::2]).astype(F32) / 4, alpha); del c, n, o
        cut_soil(g.mud)
def cut_soil(mud, name="soil_cut", size=None):
    """Heavy wet soil cut with a spade: 4 m long, 1 m high, with roots near the top and rusty streaks."""
    p = Plan(1., 4.)
    def f(w):
        n = w.noise; spot, mid, fine = n(.45, 1, 4, .6), n(.07, 2, 4, .62), n(.010, 3, 3, .6); v = w.X + .5; cut = n(.22, 4, 3, .6, .45); bent = (.035 * n(.09, 10, 4, .65), .035 * n(.09, 11, 4, .65)); (lump, own), (small, own2) = w.plates(.085, 9, .7, .95, bent), w.plates(.026, 14, .8, .95, bent); torn = ss(n(.24, 13, 3) + .4 * mid, .05, .9); a, b, i, _ = w.stones(.026, 5, .05, .30); lay = n(.10, 12, 3, .55, 9.); c = mix(hexa(mud[0]) * .72, hexa(mud[1]) * .80, np.clip(.30 + .20 * spot + .18 * mid + .12 * fine + .07 * cut + .16 * lay + (.16 * (own - .5) + .12 * (own2 - .5)) * (.35 + .65 * torn) + .24 * v, 0, 1)); c = c * (1 - .30 * (ss(lump, .05, .0) + .6 * ss(small, .05, .0)) * torn)[..., None]; c = mix(c, hexa("#7d5a35"), ss(np.abs(n(.05, 6, 3, .6, .5)), .12, .02) * ss(spot, .1, .9) * .45); root = ss(np.abs(n(.030, 7, 3, .6, .35)), .050, .012) * ss(v, .25, .55) * ss(n(.12, 8, 2), .1, .8); c = mix(c, hexa("#b39c6c"), root * .7); c = mix(c, np.stack(CHIPS)[(i * 5.99).astype(int)], b * .85); h = .0060 * mid + .0016 * fine + .0040 * cut + (.0070 * ss(lump, .0, .16) * (.4 + own) + .0030 * ss(small, .0, .16) * (.4 + own2)) * torn + np.maximum(a, 0) + .0018 * root; return c[ring], lit(h, w.px), (.80 + .10 * ss(v, .3, .6))[ring]
    c, n, ro = along_wall(p, size or (128 * SHARP if HERO else 512), f); return skin(name, c.astype(F32), n.astype(F32), np.dstack([np.ones_like(ro), ro, 0 * ro]).astype(F32))
FALLEN = [hexa(c) for c in ("#a78a3e", "#8a6a34", "#6d7f33", "#7b4f2a", "#b89b52")]
def adrift(w, step, seed, share, least=.030):
    """Fallen leaves that lie flat, seen from above, at most one in every square of `step` metres: (where they are, colour, height). share may be a map."""
    x, y, _, (p, q, e, g) = w.cells(step, seed, 4, .8); t = p * 6.283; u, v = x * np.cos(t) + y * np.sin(t), y * np.cos(t) - x * np.sin(t); long, wide = least * (1 + .9 * q), least * (.28 + .20 * g); half = wide * np.clip(1 - (u / long) ** 2, 0, 1) ** .8 * (1 + .25 * u / long); v = v + .10 * u * (q - .5); on = ss(np.abs(v), half + .0008, half - .0004) * (np.abs(u) < long) * (e < share); rib = np.maximum(ss(np.abs(v), .0011, .0003), ss(np.abs(np.mod(u / (least * .22) - np.abs(v) * 90, 1) - .5), .10, .02) * .45)
    return on, np.stack(FALLEN)[np.clip(g * 4.99, 0, 4).astype(int)] * (1 + .16 * w.noise(.012, seed + 1, 3) + .22 * rib)[..., None], .0016 + .0005 * rib + .0030 * (np.abs(v) / wide) ** 2
def tufts(at, tall, seed=5, blades=None, seg=None, kinds=8, spread=.022):
    """Grass that grows by itself: at = roots (n x 3), tall = the length of its blades (n)."""
    q = np.random.default_rng(seed); k = blades or pick(11, 7, 4, 3); n = len(at) * k; a = q.uniform(0, 6.283, n); return ribbons(np.repeat(at, k, 0) + flat(a) * q.uniform(0, spread, n)[:, None], a + q.normal(0, .5, n), q.uniform(.08, .85, n), q.uniform(.2, 1.3, n), np.repeat(tall, k) * q.uniform(.5, 1.15, n), q.uniform(.0035, .0062, n) * pick(1, 1.2, 1.8, 2.6), q.choice(kinds, n, p=np.array([.17, .17, .16, .15, .14, .08, .08, .05])[:kinds]), kinds, seed=seed + 1, twist=.7, seg=seg or pick(4, 3, 2, 1), cross=pick(3, 2, 2, 2))
def coarse(level):
    """A simpler shape inside a finer one: with coarse(2): ... builds that part as LEVEL 2 (never finer than the present LEVEL)."""
    from contextlib import contextmanager
    @contextmanager
    def f():
        old = LEVEL[0]; LEVEL[0] = max(old, level)
        try: yield
        finally: LEVEL[0] = old
    return f()
