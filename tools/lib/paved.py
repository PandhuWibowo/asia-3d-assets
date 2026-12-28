"""Roads in good order: rolled asphalt with every stone, thick road paint, kerbs, gutters, footpaths, and the layers below.
Blender coordinates in metres: x = across the road, y = along it, z = up; the front is -Y. Pieces join end to end.
Asphalt and paint repeat every few metres and stay sharp that way; what changes from place to place (wheel tracks, dirt, oil) lies in the colours of the corners, see SHADE in solid.py."""
from ground import *
from solid import *
import rice
import solid
UP = np.array((0., 0., 1.)); ring = (slice(1, -1),) * 2
class Tile(Plan): tile = True
def table(a, tones): t = np.stack([hexa(c) for c in tones]); return t[np.minimum((np.clip(a, 0, .9999) * len(t)).astype(int), len(t) - 1)]
def part(x): return x - np.floor(x)
def scattered(w, size, seed, numbers=4, jitter=.86, warp=None):
    """The nearest of many scattered points, one in every square of about `size` metres; repeats on all sides: vector from it (x, y) and random numbers of that point."""
    nx, ny = max(3, round(w.plan.wide / size)), max(3, round(w.plan.long / size)); sx, sy = F32(w.plan.wide / nx), F32(w.plan.long / ny); R = w.plan.random(("scattered", seed), (2 + numbers, ny, nx), True); u, v = np.broadcast_arrays(((w.x / w.plan.wide + .5) * nx + 4 * nx)[None], ((w.y / w.plan.long + .5) * ny + 4 * ny)[:, None])
    if warp: u, v = u + warp[0] / sx, v + warp[1] / sy
    i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); fu, fv = (u - i).astype(F32), (v - j).astype(F32); best = np.full(fu.shape, 9e9, F32); bx, by, n = np.zeros_like(best), np.zeros_like(best), np.zeros(best.shape, np.int32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): q = ((j + dj) % ny) * nx + (i + di) % nx; dx, dy = (di + .5 - jitter / 2 + jitter * R[0].ravel()[q] - fu) * sx, (dj + .5 - jitter / 2 + jitter * R[1].ravel()[q] - fv) * sy; d = dx * dx + dy * dy; k = d < best; best = np.where(k, d, best); bx, by, n = np.where(k, dx, bx), np.where(k, dy, by), np.where(k, q, n)
    return -bx, -by, [R[2 + m].ravel()[n] for m in range(numbers)]
def chips(w, size, seed, share, bend=.15, rim=3.4, fat=1.):
    """Crushed stones, each with corners of its own, pressed flat by the roller: (height 0..1 = flat top with a rounded rim, cover, random numbers)."""
    warp = [size * bend * w.noise(size * .6, seed * 7 + k, 2) for k in (1, 2)] if size * w.px > 6 else None; x, y, (a, b, c, e) = scattered(w, size, seed, 4, .86, warp); r = size * fat * (.37 + .26 * a); k = np.zeros_like(x)
    for i in range(6): f, g = part(b * (7.13 + 3.7 * i) + c * 3.1), part(c * (9.7 + 2.3 * i) + b * 5.3); t = (b * 6.2832 + i * 1.0472 + (f - .5) * .8).astype(F32); k = np.maximum(k, (x * np.cos(t) + y * np.sin(t)) / (r * (.74 + .42 * g)))
    there = e < share; top = np.clip((1 - k) * rim, 0, 1); lean = (x * np.cos(a * 40) + y * np.sin(a * 40)) / size; return (np.sqrt(top * (2 - top)) + .22 * lean * top) * there, ss(k, 1., 1 - 1.6 / (w.px * r + 1.6)) * there, (a, b, c, e / np.maximum(share, 1e-6))
ANDESITE = ("#7d7b76", "#8b8882", "#6e6c68", "#96928a", "#64625f", "#837e77", "#77797a", "#8f8575", "#5a5956", "#a5a096", "#74706a", "#858887", "#6a675f", "#bdb7ab", "#7a7468", "#8e8b87")
def asphalt(w, wear=.5, show=.62, dust=.15, gap=.0014, sizes=((.0150, .20), (.0100, .46), (.0068, .70), (.0045, .86)), stones=ANDESITE, tar=("#3b3936", "#63605b"), film="#4a4845", light=1., groove=None, seed=1, polish=.12, **_):
    """Rolled asphalt: (colour, height, roughness, open sky). wear = how many stones lost their tar, show = how much of it; gap = how deep the mortar lies between them; groove = (step, width, depth) of grooves along the road."""
    n, s = w.noise, seed * 100; spot, mid, fine, grit = n(1.3, s + 1, 3), n(.13, s + 2, 4, .62), n(.0090, s + 3, 3, .62), n(.0017, s + 4, 2, .75); c = mix(hexa(tar[0]), hexa(tar[1]), np.clip(.45 + .26 * fine + .30 * grit + .10 * mid, 0, 1)); h = -gap * (1 + .22 * fine) + .00022 * grit; bare_ = np.zeros_like(h)
    for i, (size, share) in reversed(list(enumerate(sizes))):
        if size * w.px < 1.6: continue  # finer than the picture
        top, on, (a, b, e, f) = chips(w, size, s + 10 + i, share); bare = ss(part(f * 13.7 + b) - .07 * mid - .05 * spot, wear + .25, wear - .25) * show * np.clip(1 + .38 * fine + .30 * grit + .30 * mid, 0, 1.6)
        rock_ = table(b, stones) * (light * (.94 + .12 * a + .08 * fine + .11 * grit))[..., None]; vein = ss(np.abs(n(size * .5, s + 30 + i, 3)), .10, .0) * (e < .22); rock_ = mix(rock_, np.minimum(rock_ * 1.25, 1), vein * .5); skin_ = hexa(film) * (1 + .15 * fine + .19 * grit + .10 * (a - .5))[..., None]; edge = ss(top, .05, .95); c = mix(c, mix(skin_, rock_, np.clip(bare * edge, 0, 1)), on); h = h * (1 - on) + (-gap * (1 - np.clip(top, 0, 1.2)) - .00045 * a - .00009 * grit - .00012 * fine) * on; bare_ = bare_ * (1 - on) + bare * edge * on
    deep = np.clip(-h / gap, 0, 1)
    if groove: step, wide, cut = groove; count = max(1, round(w.plan.wide / step)); x = part((w.X / w.plan.wide + .5) * count + .0045 / step * n(.9, s + 40, 2, .5, 1.6)) - .5; k = ss(np.abs(x) * step, wide / 2 + .0007 * (1 + fine), wide / 2 - .0006) * ss(n(.05, s + 41, 2, .6, 5.) + .5 * mid, -1.35, -.75); h = h - cut * k * (.8 + .3 * fine); c = mix(c, hexa("#33302d") * (1 + .25 * fine + .2 * grit)[..., None], k * .82); deep = np.maximum(deep, k); bare_ = bare_ * (1 - k)
    lies = dust * 1.5 * ss(deep + .25 * fine, .15, .95) * ss(.5 * mid + .55 * spot, -.9, .7) + dust * .30 * ss(mid + spot, -.2, 1.2); c = mix(c, hexa("#9c9282") * (1 + .10 * fine + .12 * grit)[..., None], np.clip(lies, 0, .9)); ro = .84 - .10 * (1 - bare_) * (wear < .3) - polish * bare_ + .05 * grit + .10 * np.clip(lies, 0, 1); return c, h.astype(F32), ro.astype(F32), (1 - .46 * deep).astype(F32)
WHITE, YELLOW = "#dcd9d0", "#d9a51f"
def paint_on(w, tint=WHITE, worn=.30, thick=.0014, old=.35, **k):
    """Road paint on that asphalt: it fills the gaps, the stones wear through it first, and it cracks across the road."""
    c, h, ro, open_ = asphalt(w, **k); gap = k.get("gap", .0016); s = k.get("seed", 1) * 100 + 60; n = w.noise; spot, mid, fine, grit = n(.55, s, 3, .6, 2.), n(.06, s + 1, 4, .64), n(.0075, s + 2, 3, .65), n(.0016, s + 3, 2, .75); high = np.clip(1 + h / gap, 0, 1.1); on = 1 - ss(high * .62 + .30 * mid + .26 * spot + .22 * fine, 1.42 - worn * 1.25, 1.62 - worn * 1.25)
    far, _ = w.plates(.115, s + 4, .7, .9, (.022 * n(.07, s + 5, 3), .012 * n(.06, s + 6, 3))); crack = ss(far, .035, .008) * ss(spot + .5 * mid, -.1, .7) * old; on = on * (1 - crack); track = ss(n(.05, s + 7, 3, .6, 14.) + .4 * spot, .1, 1.1) * old; body = hexa(tint) * (1 + .045 * fine + .06 * grit + .03 * mid)[..., None]; body = mix(body, body * np.array((.70, .69, .67), F32), np.clip(track * .75 + .25 * ss(mid, .2, 1.1) * old, 0, 1)); low = ss(high, .75, .25) * old; body = body * (1 - .22 * low)[..., None]; bead = ss(grit + .5 * fine, 1.15, 1.6); body = np.minimum(body * (1 + .16 * bead)[..., None], 1)
    return mix(c, body, on), (h * (1 - .62 * on) + thick * on - .0008 * crack).astype(F32), (ro * (1 - on) + (.66 - .10 * bead + .08 * track) * on).astype(F32), (open_ * (1 - on) + (.90 + .10 * high) * on).astype(F32)
def surface(name, wide, long, f, px=None):
    """Paints a picture that repeats on all sides. f(window) -> colour, height, roughness, open sky (and metal)."""
    px = px or 1024 * SHARP / max(wide, long)
    def g(w): c, h, ro, o, *me = f(w); q = ring; me = me[0][q] if me else 0 * h[q]; return np.clip(c, 0, 1)[q].astype(np.float16), lit(h.astype(F32), w.px).astype(np.float16), np.dstack([np.clip(o, 0, 1)[q], np.clip(ro, .04, 1)[q], me]).astype(np.float16)
    c, n, o = Tile(wide, long).paint(px, g); return skin(name, c.astype(F32), n.astype(F32), o.astype(F32))
def cement(w, tones=("#8d887e", "#b3aea3"), worn=.35, dirt=.35, joints=None, seed=1, pore=.5, comb=0., stain="#4f4b43", **_):
    """Cast concrete: fine sand, pores, stains, and the pale stones that show where it is worn. comb = depth of a brushed finish across the strip."""
    n, s = w.noise, seed * 100; spot, mid, fine, grit = n(.9, s + 1, 4, .6), n(.11, s + 2, 4, .62), n(.012, s + 3, 3, .62), n(.0022, s + 4, 2, .75); c = mix(hexa(tones[0]), hexa(tones[1]), np.clip(.5 + .22 * spot + .16 * mid + .09 * fine + .12 * grit, 0, 1)); h = .0007 * mid + .00022 * fine + .00009 * grit; ro = .86 + .04 * fine
    if comb: k = np.sin(6.2832 * (w.Y + .004 * n(.3, s + 5, 2) + .0012 * n(.04, s + 6, 2)) / .0046) * ss(mid + .3 * spot, 1.2, -.2); h = h + comb * k; c = c * (1 + .05 * k)[..., None]
    rub = ss(spot * .6 + mid * .5 + .25 * fine, 1.25 - worn, 1.75 - worn)
    for i, (size, share) in enumerate(((.0050, .70), (.0098, .42))):
        if size * w.px < 1.6: continue
        top, on, (a, b, e, f) = chips(w, size, s + 10 + i, share); on = on * rub; c = mix(c, table(b, ANDESITE) * (1.06 + .10 * grit)[..., None], on * .8); h = h - .0006 * rub * (1 - top) * (i == 1)
    crowd = ss(n(.16, s + 24, 3) + .4 * spot, .0, 1.1); hole = np.zeros_like(h)
    for size, k in ((.027, 0), (.0155, 1), (.0088, 2)): x, y, (a, b, e, f) = scattered(w, size, s + 20 + k * 7, 4, 1.); r = size * (.03 + .17 * a ** 3); hole = np.maximum(hole, ss(np.sqrt(x * x + y * y), r, r * .45) * (b < pore * (.10 + .65 * crowd)))
    h = h - .0014 * hole; c = c * (1 - .42 * hole)[..., None]
    far, _ = w.plates(.55, s + 21, 1.4, .95, (.07 * n(.25, s + 22, 4, .65), .07 * n(.25, s + 23, 4, .65))); crack = ss(far, .0062, .0018) * ss(spot - .3 * mid, .15, .9); h = h - .0012 * crack; c = c * (1 - .55 * crack)[..., None]
    grime = ss(.55 * spot + .45 * mid + .12 * fine, .95 - dirt * 1.5, 1.7 - dirt); c = mix(c, hexa(stain) * (1 + .12 * fine)[..., None], grime * .55); return c, h.astype(F32), np.clip(ro, 0, 1).astype(F32), (1 - .25 * hole - .2 * crack).astype(F32)
def coated(w, tint, flake=.30, scrape=.4, seed=1, old=.5, **k):
    """Thick paint on concrete: flakes, scrapes of tyres along the stone, and a grey film of dirt."""
    c, h, ro, o = cement(w, seed=seed, **k); n, s = w.noise, seed * 100 + 50; spot, mid, fine, grit = n(.45, s, 4, .62), n(.06, s + 1, 4, .66), n(.009, s + 2, 3, .62), n(.0018, s + 3, 2, .75); lost = ss(.50 * spot + .52 * mid + .22 * fine, 1.12 - flake * 1.5, 1.20 - flake * 1.5); rub = ss(np.abs(n(.020, s + 4, 3, .6, 16.)), .07, .01) * ss(n(.22, s + 5, 3, .6, 2.) + .3 * mid, .75 - scrape, 1.35 - scrape); on = (1 - lost) * (1 - .8 * rub); body = hexa(tint) * (1 + .05 * fine + .05 * grit + .06 * mid)[..., None]; film = ss(.6 * spot + .5 * mid, -.4, 1.4) * old; body = mix(body, hexa("#6d675c"), film * .42); edge = ss(np.abs(lost - .5), .5, .1); return mix(c, body, on), (h * (1 - .5 * on) + .00045 * on + .00016 * edge).astype(F32), (ro * (1 - on) + (.58 + .16 * film + .05 * grit) * on).astype(F32), o
def soil(w, tones=("#5e4832", "#8f7552"), green=.5, dry=.35, seed=1, stones=.25, thatch=("#46551f", "#7f8f3d", "#a69658")):
    """The ground of a verge: soil, small stones, and the mat of short grass on it."""
    n, s = w.noise, seed * 100; spot, mid, fine, grit = n(.8, s + 1, 4, .62), n(.10, s + 2, 4, .64), n(.013, s + 3, 3, .62), n(.0030, s + 4, 2, .7); c = mix(hexa(tones[0]), hexa(tones[1]), np.clip(.5 + .26 * spot + .24 * mid + .12 * fine + .08 * grit, 0, 1)); h = .0050 * mid + .0014 * fine + .0004 * grit
    for i, (size, share) in enumerate(((.0070, .8), (.017, .5), (.036, .22))):
        if size * w.px < 1.6: continue
        top, on, (a, b, e, f) = chips(w, size, s + 10 + i, share * stones * 1.6, rim=2.); c = mix(c, table(b, ANDESITE) * (.98 + .10 * grit)[..., None], on * .85); h = h + on * top * size * .28
    lines = .55 * n(.0050, s + 20, 2, .6, 7.) + .55 * n(.0062, s + 21, 2, .6, .16) + .4 * n(.0048, s + 22, 2, .6, 1.); tuft = n(.040, s + 23, 3, .62); mat = ss(spot * .55 + mid * .30 + .45 * tuft + .12 * lines, .75 - 1.25 * green, 1.10 - 1.25 * green); g = mix(hexa(thatch[0]), hexa(thatch[1]), np.clip(.45 + .24 * lines + .30 * tuft + .12 * spot, 0, 1)); g = mix(g, hexa(thatch[2]) * (1 + .12 * lines)[..., None], ss(n(.16, s + 24, 4, .62) + .55 * lines, 1.0 - dry * 1.3, 1.8 - dry * 1.3) * .85); c = mix(c, g, mat * .94); h = h * (1 - .5 * mat) + mat * (.0080 * tuft + .0022 * lines + .004); return c, h.astype(F32), (.93 + 0 * h).astype(F32), (1 - .40 * ss(tuft + .5 * lines, .2, -1.2) * mat).astype(F32)
def layered(w, deep=.5, top=("asphalt", .05, .07, .20)):
    """The cut through a road, lying down: X = height. Two courses of asphalt, crushed stone, and the soil below."""
    n = w.noise; d = deep / 2 - w.X; wave = .006 * n(.30, 7, 3) + .003 * n(.05, 8, 3); a, b, c_ = top[1], top[1] + top[2], top[1] + top[2] + top[3]; spot, mid, fine, grit = n(.4, 1, 3), n(.07, 2, 4, .62), n(.011, 3, 3, .6), n(.0025, 4, 2, .7); c = mix(hexa("#4a3a2a"), hexa("#806648"), np.clip(.5 + .24 * spot + .24 * mid + .12 * fine + .08 * grit, 0, 1)); h = .004 * mid + .0012 * fine; l2, l3 = ss(d + wave, c_ + .006, c_ - .006), ss(d + wave * .5, b + .003, b - .003); l4 = ss(d, a + .0015, a - .0015)
    def bed(sizes, stones, tar, gap): 
        q = mix(hexa(tar[0]), hexa(tar[1]), np.clip(.45 + .3 * fine + .25 * grit, 0, 1)); z = np.full(d.shape, -gap, F32)
        for i, (size, share) in enumerate(sizes):
            if size * w.px < 1.6: continue
            t, on, (r1, r2, r3, r4) = chips(w, size, 40 + i + int(size * 1e4), share, rim=2.2); q = mix(q, table(r2, stones) * (.95 + .10 * grit + .08 * fine)[..., None], on); z = z * (1 - on) + (-gap * (1 - np.clip(t, 0, 1))) * on
        return q, z
    for on, args in ((l2, (((.010, .8), (.020, .75), (.034, .62)), ("#a29a8b", "#b5ad9d", "#8f887b", "#c4bcab", "#7f796e"), ("#7d735f", "#9c917b"), .006)), (l3, (((.0065, .85), (.012, .72), (.020, .50)), ("#5b5955", "#6d6a65", "#4a4846", "#7d7972", "#65615b"), ("#1d1c1a", "#34322f"), .003)), (l4, (((.0048, .85), (.0085, .68), (.0125, .42)), ("#6a6863", "#7f7c76", "#565450", "#8f8b83", "#74706a"), ("#201f1d", "#383633"), .0022))): q, z = bed(*args); c = mix(c, q, on); h = h * (1 - on) + z * on
    seam = np.exp(-((d - a) / .0012) ** 2) + np.exp(-((d + wave * .5 - b) / .002) ** 2); c = c * (1 - .45 * np.clip(seam, 0, 1))[..., None]; return c, h.astype(F32), (.90 + 0 * h).astype(F32), (1 - .35 * np.clip(-h / .004, 0, 1)).astype(F32)
def cut_skin(name="road_cut", deep=.5, **k): p = Tile(deep, 4.); px = (256 * SHARP if HERO else 512) / 1.; f = lambda w: layered(w, deep, **k); g = lambda w: (lambda c, h, ro, o: (np.clip(c, 0, 1)[ring].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([o, ro, 0 * ro])[ring].astype(np.float16)))(*f(w)); c, n, o = p.paint(px, g); turn = lambda a: a.swapaxes(0, 1); return skin(name, turn(c).astype(F32), turn(n)[..., [1, 0, 2]].astype(F32), turn(o).astype(F32))
# ---------------------------------------------------------------- outlines of what is painted on the road
def box2(x0, y0, x1, y1): return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
def line(x, long=8., wide=.12): return [[box2(x - wide / 2, -long / 2, x + wide / 2, long / 2)]]
def dashes(x, long=8., dash=3., gap=5., wide=.12, start=None):
    """Dashes whose rhythm fits into the piece, so that pieces join."""
    n = round(long / (dash + gap)); step = long / n; a = -long / 2 + (gap / 2 if start is None else start); return [[box2(x - wide / 2, a + i * step, x + wide / 2, a + i * step + dash)] for i in range(n)]
def turned2(g, deg, at=(0, 0)): a = math.radians(deg); R = np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))]); return np.asarray(g, float) @ R + np.asarray(at, float)
def arrow(at, long=4., kind="straight", turn=0.):
    """An arrow for a lane, its foot at `at`, pointing along +y: straight, left, right, or both of straight and left/right."""
    s, h, w = .15, 1.6, .60; out = []; h = min(h, long * .36) if "straight" in kind and kind != "straight" else h
    if "straight" in kind or kind == "both": out.append([np.array([(-s / 2, 0), (s / 2, 0), (s / 2, long - h), (w / 2, long - h - .12), (0, long), (-w / 2, long - h - .12), (-s / 2, long - h)])])
    for side in (-1, 1):
        if ("left", None, "right")[side + 1] in kind:
            y = long * .22; g = np.array([(-s / 2, y - .30), (-s / 2, y + .16), (-.50, y + .66), (-.50, y + .28), (-.98, y + .88), (-.50, y + 1.46), (-.50, y + 1.08), (-s / 2, y + .60)]) if out else np.array([(s / 2, 0), (-s / 2, 0), (-s / 2, long * .52), (-.55, long * .66), (-.55, long * .54), (-1.10, long * .76), (-.55, long * .99), (-.55, long * .84), (s / 2, long * .66)]); g = g * (-side, 1); g = g if area(g) > 0 else g[::-1]
            if out: out.append([g + (side * -.004, 0)])
            else: out.append([g])
    return [[turned2(l, turn, at) for l in g] for g in out]
def words(text, at, high=1.6, wide=None, turn=0.):
    """Long letters for drivers, their feet at `at`; high = how long they are along the road, wide = how much of the lane they fill."""
    from underbone.marks import outlines
    G = outlines(text, 1., 5); lo, hi = np.vstack([g[0] for g in G]).min(0)[0], np.vstack([g[0] for g in G]).max(0)[0]; k = (wide / (hi - lo)) if wide else high * .42; return [[turned2((l - ((lo + hi) / 2, 0)) * (k, high), turn, at) for l in g] for g in G]
def ragged(g, step, much, ends, q, slow=0.):
    """The same outline with the small unevenness of a line on rough ground, and, with slow, that of a hand that drew it; what lies on the ends of the piece stays there."""
    g = np.asarray(g, float); h = np.roll(g, -1, 0); out = np.concatenate([p + (r - p) * (np.arange(n) / n)[:, None] for p, r in zip(g, h) for n in [max(1, int(math.ceil(np.linalg.norm(r - p) / step)))]])
    if not much and not slow: return out
    d = np.roll(out, -1, 0) - np.roll(out, 1, 0); n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; soft = lambda a, k: sum(np.roll(a, i) for i in range(-k, k + 1)) / math.sqrt(2 * k + 1); a = much * (.8 * soft(q.normal(0, 1, len(out)), 1) + .4 * q.normal(0, 1, len(out))) + slow * soft(soft(q.normal(0, 1, len(out)), 3), 3) * .42; keep = (np.abs(out[:, 0]) < ends[0] - 1e-6) & (np.abs(out[:, 1]) < ends[1] - 1e-6); return out + n * (a * keep)[:, None]
def inside_of(P, g):
    """Which places lie inside a closed line."""
    lo, hi = g.min(0), g.max(0); near = np.flatnonzero(((P >= lo) & (P <= hi)).all(1)); out = np.zeros(len(P), bool); h = np.roll(g, -1, 0)
    for part_ in np.array_split(near, len(near) * len(g) // 4000000 + 1): p = P[part_]; a, b = g[None, :, 1] > p[:, None, 1], h[None, :, 1] > p[:, None, 1]; dz = np.where(h[:, 1] == g[:, 1], 1e-15, h[:, 1] - g[:, 1]); out[part_] = ((a != b) & (p[:, None, 0] < (h[:, 0] - g[:, 0]) * (p[:, None, 1] - g[:, 1]) / dz + g[:, 0])).sum(1) % 2 == 1
    return out
class Deck:
    """A flat surface with paint let into it: nothing lies on top of each other, so nothing flickers. height(P) = its height at the places P (n x 2); holes = outlines that stay open."""
    def __init__(d, outline, mat="asphalt", height=None, tile=(4., 4.), step=None, ends=None, holes=(), off=(0., 0.)): d.outline, d.mat, d.height, d.tile, d.step, d.holes, d.off = np.asarray(outline, float), mat, height or (lambda P: 0 * P[:, 0]), tile, step or pick(.07, .30, .8, 2.), [np.asarray(h, float) for h in holes], off; d.ends = ends or tuple(np.abs(d.outline).max(0)); d.marks = []
    def mark(d, shapes, mat="road_white", tile=(1., 4.), lift=.0016, rough=.0012, slow=.0004): d.marks += [(g, mat, tile, lift, rough, slow) for g in shapes]; return d
    def up(d, P, e=.02): dx, dy = ((d.height(P + v) - d.height(P - v)) / (2 * e) for v in ((e, 0), (0, e))); return unit(np.stack([-dx, -dy, np.ones(len(P))], 1))
    def face(d, P, T, mat, tile, lift): use, T = np.unique(T, return_inverse=True); P = P[use]; return piece(np.c_[P, d.height(P) + lift], T.reshape(-1, 3), mat, d.up(P), (P + d.off) / tile)
    def build(d):
        q = np.random.default_rng(5); fine = pick(.014, .12, .5, 9.); shapes = [([ragged(l, fine, r * (LEVEL[0] < 2), d.ends, q, u * (LEVEL[0] < 2)) for l in g], m, t, z) for g, m, t, z, r, u in d.marks]; out_ = ragged(d.outline, pick(.10, .30, .8, 4.), 0, d.ends, q); holes = [ragged(h, pick(.05, .2, .6, 4.), 0, d.ends, q) for h in d.holes]; lo, hi = d.outline.min(0), d.outline.max(0); x, y = np.meshgrid(np.arange(lo[0] + d.step / 2, hi[0], d.step), np.arange(lo[1] + d.step / 2, hi[1], d.step)); more = np.stack([x.ravel(), y.ravel()], 1); more = more + q.uniform(-.2, .2, more.shape) * d.step; loops = [out_, *holes, *(l for s in shapes for l in s[0])]
        P = np.vstack([*loops, more]); E, k = [], 0
        for g in loops: E += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]; k += len(g)
        size = np.abs(P).max(); v, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in (P / size).tolist()], E, [], 0, 1e-8); P = np.array([tuple(p) for p in v]) * size; T = np.array([f for f in F if len(f) == 3], int); a = P[T]; s = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); T[s < 0] = T[s < 0][:, ::-1]; T = T[np.abs(s) > 2e-8]; c = P[T].mean(1); on = inside_of(c, out_)
        for h in holes: on &= ~inside_of(c, h)
        T, c = T[on], c[on]; kind = np.full(len(T), -1)
        for i, (g, *_r) in enumerate(shapes): hit = inside_of(c, g[0]); [hit.__iand__(~inside_of(c, h)) for h in g[1:]]; kind[hit] = i
        out = [d.face(P, T[kind < 0], d.mat, d.tile, 0.)]
        for i, (g, mat, tile, lift) in enumerate(shapes):
            if (kind == i).any(): out.append(d.face(P, T[kind == i], mat, tile, lift))
            for l in g if LEVEL[0] < 2 else []: m = len(l); z = d.height(l); e = np.roll(l, -1, 0) - np.roll(l, 1, 0); n = unit(np.c_[e[:, 1], -e[:, 0], np.full(m, .6 * np.linalg.norm(e, axis=1).mean() + 1e-9)]); j = np.arange(m); k = (j + 1) % m; inner = (np.abs(l) < np.array(d.ends) - 1e-6).any(1); far = ~((np.abs(np.abs(l[j]) - d.ends) < 1e-6) & (np.abs(np.abs(l[k]) - d.ends) < 1e-6)).any(1); V = np.r_[np.c_[l, z], np.c_[l, z + lift]]; f = np.r_[np.c_[j, k, k + m], np.c_[j, k + m, j + m]][np.r_[far, far]]; out.append(piece(V, f, mat, np.r_[n, n], np.r_[l, l] / tile))
        return bag(*out)
# ---------------------------------------------------------------- cast parts
def swept(line, ys, mat, seed=1, bevel=.004, uneven=.0006, off=0., chips_=0, smooth=50, rows=None):
    """One cast stone: the profile `line` (x, z), open at its foot, pulled from ys[0] to ys[1], with eased ends and a few chips along its edges."""
    q = np.random.default_rng(seed); L = np.asarray(line, float); n = len(L); a, b = ys; long = b - a; m = rows or pick(max(8, int(long / .021)), 5, 2, 1); t = np.unique(np.r_[0, np.linspace(0, long, m + 1), *( [bevel * .3, bevel, long - bevel * .3, long - bevel] if LEVEL[0] < 2 else [])]); d = np.gradient(L, axis=0); N = np.stack([-d[:, 1], d[:, 0]], 1); N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; e = np.minimum(t, long - t); back = bevel * (1 - np.sqrt(np.clip(1 - (1 - np.minimum(e / bevel, 1)) ** 2, 0, 1))) if LEVEL[0] < 2 else 0 * t; G = L[:, None] - N[:, None] * back[None, :, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    if LEVEL[0] == 0:
        k = np.cumsum(q.normal(0, 1, (n, len(t))), 0); k = (k - k.mean()) / (np.abs(k).max() + 1e-9); G = G + N[:, None] * (k * uneven)[..., None]
        for _ in range(chips_): i, j, r = q.integers(1, n - 1), q.uniform(0, long), q.uniform(.008, .030); f = np.clip(1 - np.hypot(s[:, None] - s[i], t[None] - j) / r, 0, 1); G = G - N[:, None] * (np.minimum(f * r * .8, r * .26))[..., None]
    P = np.stack([G[..., 0], np.broadcast_to(a + t[None], G.shape[:2]), G[..., 1]], -1); U = np.stack(np.broadcast_arrays(s[:, None], (a + t + off)[None]), -1); I = np.arange(n * len(t)).reshape(n, len(t)); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); body = piece(P.reshape(-1, 3), np.r_[f[:, :3], f[:, [0, 2, 3]]], mat, None, U.reshape(-1, 2), smooth); caps = []
    for j, y in ((0, a), (len(t) - 1, b)): g = P[:, j][:, [0, 2]]; c = np.r_[g, [[g[-1, 0], g[-1, 1] - .05], [g[0, 0], g[-1, 1] - .05]]] if abs(g[0, 1] - g[-1, 1]) > 9 else g; o = c.mean(0); k = np.arange(len(c)); V = np.r_[np.c_[c[:, 0], np.full(len(c), y), c[:, 1]], [[o[0], y, o[1]]]]; F = np.c_[k, (k + 1) % len(c), np.full(len(c), len(c))]; F = F if j else F[:, ::-1]; caps.append(piece(V, F, mat, (0, 1 if j else -1, 0), np.c_[V[:, 0], V[:, 2]]))
    return bag(body, *caps)
def kerb(x, way, y0, y1, colours=("kerb_white", "kerb_black"), block=.5, wide=.15, high=.16, z=0., seed=1, foot=.10, joint=.007):
    """A row of kerb stones. x = their face, way = 1 if the footpath lies at larger x; z = height of the gutter at their foot. The number of stones is even, so that the colours go on in the next piece."""
    n = max(1, round((y1 - y0) / block)); step = (y1 - y0) / n; r = .020; arc = np.linspace(0, np.pi / 2, pick(7, 4, 2, 2)); a = np.stack([.014 + r - r * np.cos(arc), high - r + r * np.sin(arc)], 1); b = np.stack([wide - .010 + .010 * np.sin(arc), high - .010 + .010 * np.cos(arc)], 1); up = np.r_[-foot, np.linspace(-.02, high - r, pick(8, 3, 2, 2))]; front = np.stack([.014 * np.clip(up / (high - r), 0, 1), up], 1); top = np.linspace(.014 + r, wide - .010, pick(6, 3, 2, 2))[1:-1]; P = np.r_[front, a[1:], np.c_[top, np.full(len(top), high)], b[::pick(2, 1, 1, 1)], [[wide, -foot]]]; q = np.random.default_rng(seed); out = []
    for i in range(n):
        s = P * (way, 1) + (x + way * q.normal(0, .0016), z + q.normal(0, .0012)); s = s if way > 0 else s[::-1]; g = joint / 2; out.append(swept(s, (y0 + i * step + g, y0 + (i + 1) * step - g), colours[i % len(colours)], seed * 100 + i, off=q.uniform(0, 2), chips_=q.integers(1, 5)))
    m = P * .97 * (way, 1) + (x + way * .004, z - .003); m = m if way > 0 else m[::-1]; out.append(swept(m, (y0, y1), "mortar", 1, uneven=0, bevel=1e-4, rows=n * pick(4, 2, 1, 1))); return bag(*out)
def slabs(xs, ys, mats, height, joint=.006, bevel=.0035, seed=1, uneven=.0012, bond=.0, off=1.7, thick=.03):
    """Paving stones: xs, ys = the lines between them; every stone is a body of its own with an eased edge. mats = one material or a function (column, row) -> material; bond = shift of every other row."""
    q = np.random.default_rng(seed); out = {}; r = pick(3, 2, 1, 1); k = np.linspace(0, np.pi / 2, r + 1); ins = bevel * (1 - np.sin(k)) if r > 1 else np.array([0., bevel]); low = bevel * (1 - np.cos(k)) if r > 1 else np.array([bevel, 0.])
    rings_ = [(0., -thick)] + [(bevel * (1 - math.cos(v)), -bevel * (1 - math.sin(v))) for v in k]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            x0, x1, y0, y1 = xs[i] + joint / 2, xs[i + 1] - joint / 2, ys[j] + joint / 2, ys[j + 1] - joint / 2; m = mats if isinstance(mats, str) else mats(i, j); out.setdefault(m, []).append((x0, x1, y0, y1))
    res = []
    for m, B in out.items():
        B = np.array(B); n = len(B); C = np.stack([(B[:, 0] + B[:, 1]) / 2, (B[:, 2] + B[:, 3]) / 2], 1); H = np.stack([(B[:, 1] - B[:, 0]) / 2, (B[:, 3] - B[:, 2]) / 2], 1); z = height(C) + q.normal(0, uneven, n); lean = q.normal(0, uneven * .8, (n, 2)); corner = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); V = np.stack([np.concatenate([C[:, None] + corner[None] * (H[:, None] - d), np.broadcast_to((z + h)[:, None, None], (n, 4, 1))], -1) for d, h in rings_], 1); V[..., 2] += ((V[..., :2] - C[:, None, None]) * lean[:, None, None]).sum(-1); R = len(rings_); I = np.arange(n * R * 4).reshape(n, R, 4); F = [np.stack([I[:, a, c], I[:, a, (c + 1) % 4], I[:, a + 1, (c + 1) % 4], I[:, a + 1, c]], -1) for a in range(R - 1) for c in range(4)] + [I[:, -1]]; F = np.concatenate(F); U = (V[..., :2] + q.uniform(0, 4, (n, 1, 1, 2))) / off; res.append(piece(V.reshape(-1, 3), np.r_[F[:, :3], F[:, [0, 2, 3]]], m, None, U.reshape(-1, 2), 40))
    return bag(*res)
def bed(x0, x1, y0, y1, height, mat, tile=2., step=None, off=(0, 0)): return Deck(box2(x0, y0, x1, y1), mat, height, (tile, tile), step or pick(.25, .6, 1.5, 4.), off=off).build()
def verge(x0, x1, y0, y1, height, seed=1, mat="verge", tall=(.05, .15), dense=520, tile=2., lump=.018, keep=None, edge=0., bend=3, step=.045):
    """Grass and soil: a bumpy strip, and blades that stand in tufts. keep(P) = how much grass grows there, 0..1; bend = in how many parts a blade can bend (1 is enough for a mown lawn)."""
    from paddy import tufts
    plan = Plan(x1 - x0, y1 - y0); mid = np.array(((x0 + x1) / 2, (y0 + y1) / 2)); w = Window(plan, 40, pad=0); q = np.random.default_rng(seed); m = (w.noise(.55, seed + 1, 3) * lump + w.noise(.10, seed + 2, 3) * lump * .35).astype(F32); rim_ = lambda P: np.clip(np.minimum(np.minimum(P[:, 0] - x0, x1 - P[:, 0]), np.minimum(P[:, 1] - y0, y1 - P[:, 1])) / .10, 0, 1); z = lambda P: height(P) + (look(m, 40, plan, P - mid) + lump * .7) * rim_(P); out = [Deck(box2(x0, y0, x1, y1), mat, z, (tile, tile), pick(step, .22, .6, 2.), off=(seed * .37, 0)).build()]
    n = int((x1 - x0) * (y1 - y0) * dense * pick(1, .42, .09, .014)); P = np.stack([q.uniform(x0 + edge, x1 - edge, n), q.uniform(y0 + .02, y1 - .02, n)], 1); thick = look(w.noise(.45, seed + 3, 3), 40, plan, P - mid); on = q.random(n) < np.clip(.55 + .45 * thick, .08, 1) * (1 if keep is None else keep(P)); P, thick = P[on], thick[on]; out.append(tufts(np.c_[P, z(P) - .004], q.uniform(*tall, len(P)) * (1 + .4 * np.clip(thick, -.5, 1)), seed + 4, pick(4, 3, 3, 3), min(bend, pick(3, 2, 1, 1)))); return bag(*out)
DEEP = dict(road_cut=.5, soil_cut=1.)  # how much of the ground each picture of a cut shows, from the top down
def sides(cuts, long, low=-.45):
    """The cut ends and flanks of a piece. cuts = [(x0, x1, height(P), material)] from left to right: the upper line follows each strip."""
    out = []; y = long / 2; n = pick(24, 6, 3, 1)
    for x0, x1, height, mat in cuts:
        x = np.linspace(x0, x1, max(2, int(math.ceil((x1 - x0) / pick(.12, .5, 1.5, 9.))) + 1))
        for s in (-1, 1): P = np.stack([x, np.full(len(x), s * y)], 1); z = height(P); u = x if s < 0 else -x; m = len(x); V = np.r_[np.c_[P, np.full(m, low)], np.c_[P, z]]; k = np.arange(m - 1); F = np.r_[np.c_[k, k + 1, k + m + 1], np.c_[k, k + m + 1, k + m]]; F = F if s < 0 else F[:, ::-1]; out.append(piece(V, F, mat, (0, s, 0), np.r_[np.c_[u / 4, 1 + (low - z) / DEEP.get(mat, .5)], np.c_[u / 4, np.ones(m)]]))
    for (x0, x1, height, mat), s in ((cuts[0], -1), (cuts[-1], 1)): x = x0 if s < 0 else x1; t = np.linspace(-y, y, n + 1); P = np.stack([np.full(n + 1, x), t], 1); z = height(P); V = np.r_[np.c_[P, np.full(n + 1, low)], np.c_[P, z]]; k = np.arange(n); F = np.r_[np.c_[k, k + 1, k + n + 2], np.c_[k, k + n + 2, k + n + 1]]; F = F if s > 0 else F[:, ::-1]; u = t if s > 0 else -t; out.append(piece(V, F, mat, (s, 0, 0), np.r_[np.c_[u / 4, 1 + (low - z) / DEEP.get(mat, .5)], np.c_[u / 4, np.ones(n + 1)]]))
    return bag(*out)
# ---------------------------------------------------------------- light and dirt that belong to a place
def patches(wide, long, scale, seed, octaves=3, px=16): p = Plan(wide, long); a = Window(p, px, pad=0).noise(scale, seed, octaves); return lambda P: look(a, px, p, P)
def traffic(lanes, wide, long, seed=1, track=.13, oil=.16, edge=None):
    """Wheels polish and darken two tracks in every lane, oil drips between them, and it varies along the road."""
    a, b, c = patches(wide, long, 2.6, seed), patches(wide, long, .35, seed + 1), patches(wide, long, .12, seed + 2, 2)
    def f(P):
        x = P[:, 0]; k = .93 + .035 * a(P) + .025 * b(P)
        for m in lanes:
            for s in (-.76, .76): k = k - track * np.exp(-((x - m - s - .05 * a(P)) / .30) ** 2) * (.8 + .25 * a(P))
            k = k - oil * np.exp(-((x - m + .04 * b(P)) / .20) ** 2) * np.clip(.45 + .5 * a(P) + .45 * c(P), 0, 1.2)
        return np.clip(k, .35, 1)[:, None] * np.ones(3)
    return f
# ---------------------------------------------------------------- edges, loose stones, and weeds
def wander(long, seed, parts=((1.3, .045), (.22, .016), (.05, .007))):
    """A line that strays to both sides, the same at both ends of the piece: y -> metres."""
    q = np.random.default_rng(seed); K = [(max(3, round(long / s)), a) for s, a in parts]; R = [q.uniform(-1, 1, n) for n, _ in K]
    def f(y):
        out = 0 * np.asarray(y, float)
        for (n, a), r in list(zip(K, R))[:pick(9, 2, 2, 1)]: u = (np.asarray(y, float) / long + .5) * n; j = np.floor(u).astype(int); t = u - j; t = t * t * (3 - 2 * t); out = out + a * (r[j % n] * (1 - t) + r[(j + 1) % n] * t)
        return out
    return f
def strip(left, right, long, step=None):
    """The outline of a strip between two lines x = left(y) and x = right(y)."""
    y = np.linspace(-long / 2, long / 2, int(long / (step or pick(.012, .08, .4, 2.))) + 1); return np.r_[np.c_[right(y), y], np.c_[left(y[::-1]), y[::-1]]]
def crumbled(edge, way, top, foot, long, wide=.07, mat="asphalt", tile=None, seed=1, lump=.0035, dip=.012, bits=520, size=(.007, .019)):
    """The rough slope where a layer of asphalt ends: x = edge(y), way = 1 or -1 for the side on which it ends, top(P) and foot(P) = the heights of the layer and of the ground, bits = how many stones stick out of a metre of it."""
    q = np.random.default_rng(seed); n = pick(720, 110, 20, 4); m = pick(8, 3, 2, 1); y = np.linspace(-long / 2, long / 2, n + 1); t = np.linspace(0, 1, m + 1); tile = tile or M
    def rough(a, b): r = q.normal(0, 1, (n, m + 1)); r = r + a * np.roll(r, 1, 0) + a * np.roll(r, -1, 0); r[:, 1:] += b * r[:, :-1]; r = r / r.std(); return np.r_[r, r[:1]]
    x = edge(y)[:, None]; W = wide * (1 + .35 * rough(1, 0)[:, :1].clip(-1.5, 2.)); X = x + way * W * t[None]; Y = np.broadcast_to(y[:, None], X.shape); a = top(np.c_[x[:, 0], y])[:, None]; b = foot(np.c_[X[:, -1], y])[:, None] - dip; Z = a + (b - a) * (1 - np.sqrt(np.clip(1 - t[None] ** 2.2, 0, 1))); k = np.clip(t * 4, 0, 1)[None] * lump * (LEVEL[0] < 2); g = rough(.8, .6); X = X + way * k * g * .8; Z = Z + k * rough(.8, .6) * .8 * np.clip((1 - t[None]) * 4, 0, 1)
    arc = np.concatenate([0 * x, np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)], 1); I = np.arange(X.size).reshape(X.shape); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); f = f if way > 0 else f[:, ::-1]; out = piece(np.stack([X, Y, Z], -1).reshape(-1, 3), np.r_[f[:, :3], f[:, [0, 2, 3]]], mat, None, np.stack([(x + way * arc) / tile, Y / tile], -1).reshape(-1, 2), 60)
    k = int(bits * long * pick(1, .22, .03, 0))
    if not k: return out
    v, u = q.uniform(-long / 2 + .008, long / 2 - .008, k), 1 - (1 - q.random(k)) ** 1.6; e = edge(v); w = wide * (1 + .2 * q.normal(0, 1, k).clip(-1, 1.5)); a = top(np.c_[e, v]); b = foot(np.c_[e + way * w, v]); return bag(out, stones(np.c_[e + way * w * u, v, a + (b - a) * (1 - np.sqrt(np.clip(1 - u ** 2.2, 0, 1))) - .002], sizes_of(k, *size, seed, .5) * pick(1, 1.5, 2, 1), "crumb", seed + 5, .42, 1.2))
def stones(P, sizes, mat="gravel", seed=1, sink=.30, tilt=.5, kinds=None, round_=0.):
    """Loose stones at the places P (n x 3)."""
    return strew(np.asarray(P), np.asarray(sizes), [rock(k + seed * 10, round_ if LEVEL[0] < 2 else 0, pick(13, 8, 6, 5), .75, 0) for k in range(kinds or pick(9, 5, 3, 2))], mat, seed, sink=sink, tilt=tilt, smooth=30, metres=.10)
def scatter(n, box_, seed=1, where=None):
    """Places in a rectangle (x0, y0, x1, y1); where(P) = how likely a place is kept."""
    q = np.random.default_rng(seed); n = max(1, int(n * pick(1, .35, .08, .015))); P = np.stack([q.uniform(box_[0], box_[2], n), q.uniform(box_[1], box_[3], n)], 1); return P if where is None else P[q.random(n) < where(P)]
def sizes_of(n, least, most, seed=1, power=.55): return np.clip(least * (1 - np.random.default_rng(seed + 77).random(n)) ** -power, least, most) * pick(1, 1.25, 2., 4.)
def weeds(at, seed=1, size=(.012, .027), spread=.055, high=(.008, .055), mat="weed_leaf", many=None):
    """Low plants with small round leaves that cover the ground: at = roots (n x 3)."""
    q = np.random.default_rng(seed); k = many or pick(14, 9, 4, 2); n = len(at) * k; a = q.uniform(0, 6.283, n); r = spread * np.sqrt(q.random(n)); z = q.uniform(*high, n) * (1.15 - .6 * r / spread); B = np.repeat(np.asarray(at, float), k, 0) + np.c_[np.cos(a) * r, np.sin(a) * r, z]; L = q.uniform(*size, n) * pick(1, 1.35, 2.2, 4.5); e = q.uniform(-.15, .55, n); b = a + q.normal(0, .7, n); D = np.c_[np.cos(b) * np.cos(e), np.sin(b) * np.cos(e), np.sin(e)]; S = np.c_[-np.sin(b), np.cos(b), 0 * b]; S = unit(S + UP * q.normal(0, .25, n)[:, None]); F = unit(np.cross(D, S)); t = np.linspace(0, 1, pick(4, 3, 3, 2)); c = np.array([-1., 0, 1]) if LEVEL[0] < 2 else np.array([-1., 1]); w = (np.sin(np.pi * np.clip(t, .03, .97) ** .78) ** .75 * .36); w = w if len(t) > 2 else np.array([.30, .30])
    G = B[:, None, None] + D[:, None, None] * (L[:, None, None] * t[None, :, None])[..., None] + S[:, None, None] * (L[:, None, None] * w[None, :, None] * c[None, None])[..., None] + F[:, None, None] * (L[:, None, None] * (.16 * w[None, :, None] * np.abs(c)[None, None] - .22 * t[None, :, None] ** 2))[..., None]; N = unit(F[:, None, None] * .55 + UP * .65 - S[:, None, None] * (c * .22)[None, None, :, None]); kind = q.integers(0, 4, n); U = np.stack(np.broadcast_arrays((kind[:, None, None] + .5 + c[None, None] * w[None, :, None] * 1.25) / 4, np.clip(t, .02, .98)[None, :, None]), -1); I = np.arange(G[..., 0].size).reshape(G.shape[:3]); f = np.stack([I[:, :-1, :-1], I[:, 1:, :-1], I[:, 1:, 1:], I[:, :-1, 1:]], -1).reshape(-1, 4); return piece(G.reshape(-1, 3), np.r_[f[:, :3], f[:, [0, 2, 3]]], mat, np.broadcast_to(N, G.shape).reshape(-1, 3), U.reshape(-1, 2))
def weed_skin(name="weed_leaf", tones=("#5f9420", "#7db336", "#4c7f1c", "#93bd48")):
    """Four small leaves side by side: a pale rib, side veins, and darker rims."""
    size = 256 * FINER * 2; u, v = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size // 2) + .5) / (size // 2)); k = np.minimum((u * 4).astype(int), 3); x = (u * 4) % 1 - .5; t = np.stack([hexa(c) for c in tones])[k]; vein = np.exp(-(np.abs(x) / .016) ** 2) + .5 * np.exp(-(((v * 8 - np.abs(x) * 7) % 1 - .5) / .08) ** 2) * (np.abs(x) < .45); n = Plan(1., .5).paint(size, lambda w: [w.noise(.05, 5, 4, .65)[ring]])[0]; return skin(name, t * (1 + .16 * n + .22 * vein - .35 * np.abs(x))[..., None], rough=.5, both=True)
def dusty(clean, scale=.9, seed=1, much=.5, wide=8., long=8., also=None):
    """Clean asphalt and paler patches of dust: the picture shows the dusty road, and the colours of the corners darken it where it is clean."""
    a, b, d = patches(wide, long, scale, seed, 4), patches(wide, long, scale * 2.8, seed + 1, 2), patches(wide, long, .10, seed + 2, 3); clean = np.asarray(clean, float)
    def f(P): k = ss(a(P) + .55 * b(P) + .22 * d(P), .95 - much, 1.9 - much); k = np.clip(k + (also(P) if also else 0), 0, 1)[:, None]; return clean * (1 + .10 * b(P) + .05 * d(P))[:, None] * (1 - k) + k
    return f
# ---------------------------------------------------------------- steel, drains, fences, and round corners
def steel(w, tint, rust=.25, seed=1, dirt=.35, metal=0.):
    """Painted steel: a soft grain, dust that settled, and rust that comes through; with metal = 1 bare iron."""
    n, s = w.noise, seed * 100 + 70; spot, mid, fine, grit = n(.35, s, 4, .6), n(.05, s + 1, 4, .64), n(.007, s + 2, 3, .6), n(.0016, s + 3, 2, .7); c = hexa(tint) * (1 + .035 * mid + .03 * fine + .025 * grit)[..., None]; r = ss(.55 * spot + .5 * mid + .28 * fine, 1.25 - rust, 1.42 - rust); bleed = ss(.55 * spot + .5 * mid + .15 * fine, .95 - rust, 1.42 - rust) * (1 - r); c = mix(c, c * np.array((.88, .68, .48), F32), bleed * .6); c = mix(c, mix(hexa("#4e2a17"), hexa("#9a5527"), np.clip(.5 + .35 * fine + .25 * grit, 0, 1)), r); film = ss(mid + .5 * spot, -.3, 1.3) * dirt; c = mix(c, hexa("#8b8474"), film * .40); return c, (.00012 * fine + .00003 * grit - .00030 * r + .00012 * grit * r).astype(F32), (.40 + .20 * film + .42 * r + .05 * fine).astype(F32), 1 + 0 * r, (metal * (1 - r) * (1 - film)).astype(F32)
def metal(name, tint, size=1., **k): return surface(name, size, size, lambda w: steel(w, tint, **k), 1024 * SHARP / size / (2 if SHARP > 2 else 1))
def grate(x, y, half, height, bars=8, mat="iron"):
    """An iron grate over a drain, flush with the ground, and the dark pit below it. half = (half its size across the road, along it)."""
    from broken_road import box
    a, b = half; z = float(height(np.array([(x, y)]))[0]); slope = math.degrees(math.atan((float(height(np.array([(x + .1, y)]))[0]) - float(height(np.array([(x - .1, y)]))[0])) / .2)); d = .030; e = .0025; f = .022; out = [box((0, s * (b - f / 2), -d), (2 * a, f, d), 0, mat, e) for s in (-1, 1)] + [box((s * (a - f / 2), 0, -d), (f, 2 * (b - f), d), 0, mat, e) for s in (-1, 1)]; g = 2 * (b - f) / bars; out += [box((0, -b + f + (i + .5) * g, -d - .001), (2 * (a - f) + .004, g * .42, d - .002), 0, mat, e) for i in range(bars)] if LEVEL[0] < 3 else []; top = bag(*out).turn(slope, (1, 0, 0)).move(-y, x, z - .0015); k = [(-a, -b), (a, -b), (a, b), (-a, b)]; V = np.array([(*q, h) for h in (-.005, -.42) for q in k]); F = [t for i in range(4) for t in ((i, i + 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, (i + 1) % 4))] + [(4, 7, 6), (4, 6, 5)]; return bag(top, piece(V + (x, y, z), np.array(F), "pit", None, np.c_[V[:, 0] + V[:, 1], V[:, 2]], 20))
def gutter(x0, x1, height, long, inlets=(), block=2., mat="gutter", half=(.15, .22), at=None, seed=1):
    """A concrete channel beside the kerb, cast piece by piece, with iron grates over its drains (inlets = their places along the road, at = their middle across it)."""
    n = round(long / block); at = (x0 + x1) / 2 if at is None else at; hole = lambda y: box2(at - half[0], y - half[1], at + half[0], y + half[1]); out = []
    for i in range(n): a, b = -long / 2 + i * block, -long / 2 + (i + 1) * block; out.append(Deck(box2(x0, a + .004 * (i > 0), x1, b - .004 * (i < n - 1)), mat, height, (1., 2.), pick(.05, .2, .6, 2.), holes=[hole(y) for y in inlets if a < y < b], off=(seed * .3, i * .37)).build())
    return bag(*out, Deck(box2(x0, -long / 2, x1, long / 2), "mortar", lambda P: height(P) - .014, (1., 1.), 1., holes=[hole(y) for y in inlets]).build(), *(grate(at, y, half, height) for y in inlets))
def bars_(ends, r, mat, n=8, tile=1.):
    """Many round bars at once: ends (m x 2 x 3)."""
    E = np.asarray(ends, float); m = len(E); n = max(3, int(round(n * pick(2., 1, .6, .4)))); T = unit(E[:, 1] - E[:, 0]); a = unit(np.cross(T, np.where(np.abs(T[:, 2:]) < .9, UP, (1., 0, 0)))); b = np.cross(T, a); k = np.linspace(0, 2 * np.pi, n + 1); N = a[:, None] * np.cos(k)[None, :, None] + b[:, None] * np.sin(k)[None, :, None]; G = E[:, :, None] + N[:, None] * r; l = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); U = np.stack(np.broadcast_arrays(k[None, None] * r / tile, np.stack([0 * l, l], 1)[:, :, None] / tile + np.arange(m)[:, None, None] * .13), -1); I = np.arange(m * 2 * (n + 1)).reshape(m, 2, n + 1); f = np.stack([I[:, 0, :-1], I[:, 0, 1:], I[:, 1, 1:], I[:, 1, :-1]], -1).reshape(-1, 4); caps = [piece(G[:, j].reshape(-1, 3), np.concatenate([np.stack([I[:, 0, 0] // 2 * 0 + np.arange(m) * (n + 1), np.arange(m) * (n + 1) + (i if j else i + 1), np.arange(m) * (n + 1) + (i + 1 if j else i)], 1) for i in range(1, n - 1)]), mat, np.repeat(T * (1 if j else -1), n + 1, 0), G[:, j].reshape(-1, 3)[:, :2] / tile) for j in (0, 1)] if LEVEL[0] < 2 else []; return bag(piece(G.reshape(-1, 3), np.r_[f[:, :3], f[:, [0, 2, 3]]], mat, np.broadcast_to(N[:, None], G.shape).reshape(-1, 3), U.reshape(-1, 2)), *caps)
def railing(x, y0, y1, height, high=1.10, step=2., gap=.105, mat="fence_paint", seed=1):
    """A steel fence: square posts, two rails, and round bars between them."""
    from broken_road import box
    n = round((y1 - y0) / step); step = (y1 - y0) / n; z = float(height(np.array([(x, 0.)]))[0]); out = [box((x, y0 + (i + .5) * step, z - .05), (.050, .050, high + .11), 0, mat, .003) for i in range(n)]; out += [box((x, (y0 + y1) / 2, z + h), (.024, y1 - y0, .040), 0, mat, .002) for h in (.10, high - .06)]; k = round((y1 - y0) / gap); y = y0 + (np.arange(k) + .5) * (y1 - y0) / k; y = y[np.abs((y - y0) / step % 1 - .5) * step > .045]; y = y[::pick(1, 1, 2, 5)]; return bag(*out, bars_(np.stack([np.c_[0 * y + x, y, 0 * y + z + .02], np.c_[0 * y + x, y, 0 * y + z + high]], 1), .0075 * pick(1, 1, 1.4, 2.4), mat, 8))
def rounded(p, centre, radius, start=0., way=1):
    """Bends a piece that was built along y into an arc: its line x = 0 becomes a circle, y runs along it from the angle `start` (degrees), and +x points away from the centre (way = 1) or to it (-1)."""
    q = p.copy(); x, y, z = p.P[..., 1], -p.P[..., 0], p.P[..., 2]; a = math.radians(start) + y / radius; r = radius + way * x; c, s = np.cos(a), np.sin(a); X, Y = centre[0] + r * c, centre[1] + r * s; q.P = np.stack([-Y, X, z], -1); nx, ny = p.N[..., 1] * way, -p.N[..., 0]; X, Y = nx * c - ny * s, nx * s + ny * c; q.N = np.stack([-Y, X, p.N[..., 2]], -1); return q if way > 0 else q._flip()
def fallen(places, seed=3, size=(.035, .085)):
    """Dry leaves on the ground, one layer that is seen from both sides."""
    from broken_road import leaves
    p = leaves(None, places, seed, size); n = len(p.P) // 2
    for k in "PNUM": setattr(p, k, getattr(p, k)[:n])
    return p
def leaf_skins(tones=("#a8672f", "#c0853f", "#87502a", "#c9a058")):
    from broken_road import leaf_skin
    m = leaf_skin(tones=tones); m.use_backface_culling = False; return m
# ---------------------------------------------------------------- hedges, granite, and slabs of many sizes
def leafy(w, tones=("#2f4a18", "#41661f", "#55802a", "#6b9636"), size=.034, seed=1, gloom="#121a09", layers=5):
    """Leaves over leaves, as a trimmed hedge shows them."""
    n, s = w.noise, seed * 100; mid, fine = n(.12, s, 3, .6), n(.006, s + 1, 3, .6); c = np.ones((*mid.shape, 3), F32) * hexa(gloom); h = np.full(mid.shape, -.018, F32); o = np.full(mid.shape, .35, F32)
    for i in range(layers):
        x, y, (a, b, e, f) = scattered(w, size, s + 10 + i, 4, 1.); t = a * 6.2832; u, v = x * np.cos(t) + y * np.sin(t), y * np.cos(t) - x * np.sin(t); L = size * (.62 + .22 * b); g = np.clip(1 - (u / L) ** 2, 0, 1) ** .85 * L * (.40 + .12 * e); on = ss(1 - np.abs(v) / np.maximum(g, 1e-5), 0, .10) * (f < .90); k = i / (layers - 1); rib = np.exp(-(v / (L * .035)) ** 2); vein = np.exp(-(((u / L * 4 - np.abs(v) / L * 5) % 1 - .5) / .13) ** 2); leaf = table(np.clip(.15 + .60 * k + .30 * (b - .5) + .15 * mid, 0, .999), tones) * (.80 + .28 * k + .10 * fine + .20 * rib + .07 * vein + .22 * v / np.maximum(g, 1e-5) * .5)[..., None]; c = mix(c, leaf, on); h = h * (1 - on) + (-.018 + .018 * (k + .3 * b) + .10 * np.abs(v) - .0010 * rib + .004 * (e - .5) * u / L) * on; o = o * (1 - on) + (.45 + .55 * k) * on
    return c, h.astype(F32), (.52 + .10 * fine).astype(F32), o.astype(F32)
def leaves_on(P, N, seed=1, size=(.026, .044), mat="hedge_leaf", kinds=4, lay=.5, curl=.25, broad=.36):
    """Single leaves at the places P of a plant whose surface looks towards N."""
    q = np.random.default_rng(seed); n = len(P); L = q.uniform(*size, n) * pick(1, 1.4, 2.4, 5.); r = q.normal(size=(n, 3)); D = unit(np.cross(N, unit(r)) + N * q.uniform(-.15, .9, n)[:, None] * lay + UP * .15); S = unit(np.cross(D, N + r * .28)); F = np.cross(S, D); t = np.linspace(0, 1, pick(4, 3, 2, 2)); c = np.array([-1., 0, 1]) if LEVEL[0] < 2 else np.array([-1., 1]); w = np.sin(np.pi * np.clip(t, .03, .97) ** .80) ** .7 * broad if len(t) > 2 else np.array([broad, broad]) * .9; G = P[:, None, None] + D[:, None, None] * (L[:, None, None] * t[None, :, None])[..., None] + S[:, None, None] * (L[:, None, None] * w[None, :, None] * c[None, None])[..., None] + F[:, None, None] * (L[:, None, None] * (.22 * w[None, :, None] * np.abs(c)[None, None] - curl * t[None, :, None] ** 2))[..., None]
    M_ = unit(N[:, None, None] * .75 + F[:, None, None] * .45 - S[:, None, None] * (c * .2)[None, None, :, None]); kind = q.integers(0, kinds, n); U = np.stack(np.broadcast_arrays((kind[:, None, None] + .5 + c[None, None] * w[None, :, None] * .45 / broad) / kinds, np.clip(t, .02, .98)[None, :, None]), -1); I = np.arange(G[..., 0].size).reshape(G.shape[:3]); f = np.stack([I[:, :-1, :-1], I[:, :-1, 1:], I[:, 1:, 1:], I[:, 1:, :-1]], -1).reshape(-1, 4); return piece(G.reshape(-1, 3), np.r_[f[:, :3], f[:, [0, 2, 3]]], mat, np.broadcast_to(M_, G.shape).reshape(-1, 3), U.reshape(-1, 2))
def hedge(x0, x1, y0, y1, z0, high, seed=1, dense=1900, wild=.022, size=(.026, .044), ends=False, core="hedge_core", mat="hedge_leaf", shape=None, thin=.03):
    """A trimmed hedge: a dark body, and single leaves all over it. shape(y) = how high it is at that place, compared to high; it is the same at both ends of the piece."""
    long = y1 - y0; ny, nx, nz = pick(120, 40, 12, 2), pick(8, 4, 3, 2), pick(8, 4, 2, 2); y = np.linspace(y0, y1, ny + 1); wx, r = (x1 - x0) / 2, min(.10, high * .3); mid = (x0 + x1) / 2; z0_ = z0 if callable(z0) else (lambda P: 0 * P[:, 0] + z0); a = np.linspace(0, np.pi / 2, pick(6, 3, 2, 2)); side = np.linspace(0, high - r, nz); prof = np.r_[np.c_[np.full(nz, -wx), side], np.c_[-wx + r - r * np.cos(a), high - r + r * np.sin(a)][1:], np.c_[np.linspace(-wx + r, 0, nx), np.full(nx, high)][1:]]; prof = np.r_[prof, np.c_[-prof[-2::-1, 0], prof[-2::-1, 1]]]; n = len(prof); d = np.gradient(prof, axis=0); pn = np.stack([-d[:, 1], d[:, 0]], 1); pn = pn / np.linalg.norm(pn, axis=1)[:, None]
    A, B = (wander(long, seed * 7 + k, ((.8, wild), (.22, wild * .6), (.09, wild * .3))) for k in (1, 2)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    def at(i, v):
        """Places and normals of the surface: i = place along the profile (float), v = along the hedge."""
        j = np.minimum(i.astype(int), n - 2); t = (i - j)[:, None]; g = prof[j] * (1 - t) + prof[j + 1] * t; m = pn[j] * (1 - t) + pn[j + 1] * t; k = A(v + i * .13) + B(v * 1. - i * .21); h = shape(v) if shape else 1.; x = g[:, 0] + m[:, 0] * k; z = g[:, 1] * h + m[:, 1] * k; P = np.stack([mid + x, v], 1); return np.c_[P, z0_(P) + z], unit(np.c_[m[:, 0], 0 * v, m[:, 1]])
    I, V = np.meshgrid(np.arange(n, dtype=float), y, indexing="ij"); P, N = at(I.ravel(), V.ravel()); P = P - N * thin; k = np.arange(n * (ny + 1)).reshape(n, ny + 1); f = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); out = [piece(P, np.r_[f[:, :3], f[:, [0, 2, 3]]], core, N, np.c_[np.interp(I.ravel(), np.arange(n), l), V.ravel()])]
    q = np.random.default_rng(seed); m = int(l[-1] * long * dense * pick(1, .38, .07, .012)); i = np.interp(q.uniform(0, l[-1], m), l, np.arange(n)); v = q.uniform(y0 + .01, y1 - .01, m); P, N = at(i, v); out.append(leaves_on(P + N * (q.uniform(-.035, .006, m)[:, None]), N, seed, size, mat))
    for s in (0, 1): g, m = at(np.arange(n, dtype=float), np.full(n, (y0, y1)[s])); g = g - m * thin; c = np.r_[g, [g.mean(0)]]; k = np.arange(n); F = np.c_[k, (k + 1) % n, 0 * k + n]; F = F if s else F[:, ::-1]; out.append(piece(c, F, core, (0, 1 if s else -1, 0), np.c_[c[:, 0], c[:, 2]]))
    return bag(*out)
def hedge_skins(tones=("#3c5f1c", "#517c27", "#67933a", "#456c22"), core=("#22360f", "#33521a", "#456a24", "#578030"), size=.034): surface("hedge_core", 1., 1., lambda w: leafy(w, core, size), 1024 * SHARP / (2 if SHARP > 2 else 1)); return weed_skin("hedge_leaf", tones)
def granite(w, tones=("#a09e99", "#aeaba6", "#bab7b1", "#c5c1b9", "#918f8a", "#a8a59f"), dark="#656462", seed=1, dirt=.3, cut=0.):
    """Granite with a flamed face: crystals of grey, white, and black."""
    n, s = w.noise, seed * 100; spot, mid, fine, grit = n(.8, s + 1, 4, .6), n(.09, s + 2, 4, .62), n(.010, s + 3, 3, .6), n(.0020, s + 4, 2, .7); c = np.ones((*mid.shape, 3), F32) * hexa(tones[1]); h = .0005 * mid + .0004 * fine + .00016 * grit
    for i, size in enumerate((.0105, .0062, .0038)):
        if size * w.px < 1.6: continue
        x, y, (a, b, e, f) = scattered(w, size, s + 10 + i, 4, 1., [size * .5 * n(size * .8, s + 20 + i * 2 + k, 2) for k in (0, 1)] if size * w.px > 5 else None); on = f < .62; g = table(a, tones); g = np.where((b < .08)[..., None], hexa(dark), g); c = np.where(on[..., None], g, c); h = h + (e - .5) * .00040 * on
    c = c * (1 + .06 * spot + .05 * mid + .06 * fine)[..., None]; film = ss(.6 * spot + .5 * mid + .1 * fine, 1.05 - dirt * 1.6, 2.0 - dirt * 1.6); c = mix(c, hexa("#6b655a"), film * .45); return c, h.astype(F32), (.74 + .06 * fine).astype(F32), 1 + 0 * h
def paving(cells, mat, height, joint=.006, bevel=.0030, seed=1, uneven=.0010, off=2., thick=.03):
    """Paving stones: cells = their rectangles (n x 4: x0, x1, y0, y1); every stone is a body of its own with an eased rim, not quite level with its neighbours."""
    B = np.array(cells, float) + np.array((joint / 2, -joint / 2, joint / 2, -joint / 2)); q = np.random.default_rng(seed); n = len(B); k = np.linspace(0, np.pi / 2, pick(3, 2, 1, 1) + 1); rows = [(0., -thick)] + [(bevel * (1 - math.cos(v)), -bevel * (1 - math.sin(v))) for v in k]; C = np.stack([(B[:, 0] + B[:, 1]) / 2, (B[:, 2] + B[:, 3]) / 2], 1); H = np.stack([(B[:, 1] - B[:, 0]) / 2, (B[:, 3] - B[:, 2]) / 2], 1); lean = q.normal(0, uneven * .8, (n, 2)); step = q.normal(0, uneven, n); corner = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); V = np.zeros((n, len(rows), 4, 3))
    for j, (d, h) in enumerate(rows): Q = C[:, None] + corner[None] * (H[:, None] - d); V[:, j, :, :2] = Q; V[:, j, :, 2] = height(Q.reshape(-1, 2)).reshape(n, 4) + step[:, None] + h + ((Q - C[:, None]) * lean[:, None]).sum(-1)
    R = len(rows); I = np.arange(n * R * 4).reshape(n, R, 4); F = np.concatenate([np.stack([I[:, a, c], I[:, a, (c + 1) % 4], I[:, a + 1, (c + 1) % 4], I[:, a + 1, c]], -1) for a in range(R - 1) for c in range(4)] + [I[:, -1]]); U = (V[..., :2] + q.uniform(0, 4, (n, 1, 1, 2))) / off; return piece(V.reshape(-1, 3), np.r_[F[:, :3], F[:, [0, 2, 3]]], mat, None, U.reshape(-1, 2), 40)
def ashlar(x0, x1, y0, y1, unit_=.4, sizes=((2, 2, 5), (2, 1, 3), (1, 2, 3), (1, 1, 2), (2, 3, 3), (3, 2, 2)), seed=1):
    """Rectangles of many sizes that fill an area without a gap."""
    q = np.random.default_rng(seed); nx, ny = round((x1 - x0) / unit_), round((y1 - y0) / unit_); free = np.ones((nx, ny), bool); out = []; w = np.array([s[2] for s in sizes], float)
    for j in range(ny):
        for i in range(nx):
            if not free[i, j]: continue
            for k in q.permutation(len(sizes)) if False else q.choice(len(sizes), len(sizes), False, w / w.sum()):
                a, b, _ = sizes[k]
                if i + a <= nx and j + b <= ny and free[i:i + a, j:j + b].all(): break
            else: a = b = 1
            free[i:i + a, j:j + b] = False; out.append((x0 + i * unit_, x0 + (i + a) * unit_, y0 + j * unit_, y0 + (j + b) * unit_))
    return out
def each(cells, spread=.14, seed=1, also=None):
    """A function for SHADE that gives every stone a tone of its own."""
    B = np.array(cells, float); t = 1 - np.random.default_rng(seed).random(len(B)) * spread
    def f(Q):
        c = Q.reshape(-1, 3, 3)[:, :, :2].mean(1); on = (c[:, None, 0] > B[None, :, 0]) & (c[:, None, 0] < B[None, :, 1]) & (c[:, None, 1] > B[None, :, 2]) & (c[:, None, 1] < B[None, :, 3]) if len(c) < 60000 else None
        k = on.argmax(1) if on is not None else np.zeros(len(c), int); r = np.repeat(t[k], 3)[:, None] * np.ones(3); return r * also(Q) if also else r
    return f
# ---------------------------------------------------------------- small parts in large numbers, tactile tiles, manholes, and pavers
def copies(p, at, turn=None, tile=1.):
    """The same small part at many places: p = a piece around zero, at = places (n x 3), turn = angles in degrees. Its texture coordinates are those of the ground below it."""
    at = np.asarray(at, float); n = len(at); a = np.radians(np.zeros(n) if turn is None else np.asarray(turn, float)); c, s = np.cos(a), np.sin(a); R = np.zeros((n, 3, 3)); R[:, 0, 0], R[:, 0, 1], R[:, 1, 0], R[:, 1, 1], R[:, 2, 2] = c, -s, s, c, 1; q = p.copy(); o = np.stack([-at[:, 1], at[:, 0], at[:, 2]], 1); q.P = (np.einsum("nij,tkj->ntki", R, p.P) + o[:, None, None]).reshape(-1, 3, 3); q.N = np.einsum("nij,tkj->ntki", R, p.N).reshape(-1, 3, 3); q.U = np.stack([q.P[..., 1], -q.P[..., 0]], -1) / tile + q.P[..., 2:] * .7 / tile; q.M = np.tile(p.M, n); return q
def lathe(line, mat, n=24, smooth=40):
    """A round part around the upright axis: line = [(radius, height)] from its foot to its top."""
    L = np.asarray(line, float); k = np.linspace(0, 2 * np.pi, n + 1); G = np.stack([L[:, None, 0] * np.cos(k), L[:, None, 0] * np.sin(k), np.broadcast_to(L[:, None, 1], (len(L), n + 1))], -1); G[:, -1] = G[:, 0]; I = np.arange(len(L) * (n + 1)).reshape(len(L), n + 1); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); T = np.r_[f[:, :3], f[:, [0, 2, 3]]]; P = G.reshape(-1, 3); a = P[T]; T = T[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-10]; return piece(P, T, mat, None, P[:, :2] + P[:, 2:], smooth)
def tactile(x0, y0, nx, ny, height, size=.30, mat="tactile", seed=1):
    """Tiles with domes that people who cannot see feel under their feet."""
    cells = [(x0 + i * size, x0 + (i + 1) * size, y0 + j * size, y0 + (j + 1) * size) for i in range(nx) for j in range(ny)]; top = paving(cells, mat, lambda P: height(P) + .001, .003, .0015, seed, .0004, 1.); g = size / 5; x, y = np.meshgrid(x0 + g * (np.arange(nx * 5) + .5), y0 + g * (np.arange(ny * 5) + .5)); P = np.stack([x.ravel(), y.ravel()], 1)
    if LEVEL[0] > 1: return top
    return bag(top, copies(lathe([(.0172, -.001), (.0162, .0022), (.0126, .0052), (0, .0058)] if LEVEL[0] == 0 else [(.0170, 0), (.0125, .0052), (0, .0056)], mat, pick(12, 7)), np.c_[P, height(P) + .001]))
def manhole(x, y, height, r=.30, mat="iron", turn=15.):
    """A cast-iron manhole cover in its frame, with raised squares and two slots for the hooks. Leave a round hole of r + .045 in the road (see `round_`)."""
    z = float(height(np.array([(x, y)]))[0]); n = pick(96, 32, 14, 8); parts = [lathe([(r + .045, -.05), (r + .045, -.001), (r + .043, .001), (r + .008, .001), (r + .006, -.001), (r + .006, -.03)], mat, n), lathe([(r, -.03), (r, -.003), (r - .002, -.001), (r - .020, -.001), (r - .022, -.004), (0, -.004)], mat, n), lathe([(r + .02, -.028), (0, -.028)], "pit", n)]
    if LEVEL[0] < 2:
        g = .043; a, b = np.meshgrid(np.arange(-8, 9), np.arange(-8, 9)); C = np.stack([a.ravel(), b.ravel()], 1) * g; d = np.linalg.norm(C, axis=1); hook = np.minimum(np.linalg.norm(C - (r * .62, 0), axis=1), np.linalg.norm(C + (r * .62, 0), axis=1)); C = C[(d < r - .042) & (hook > .036)]; h, e, f = .0032, .0142, .0118; V = np.array([(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0), (-f, -f, h), (f, -f, h), (f, f, h), (-f, f, h)]); F = np.array([t for i in range(4) for t in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4))] + [(4, 5, 6), (4, 6, 7)]); parts.append(copies(piece(V, F, mat, None, V[:, :2], 20), np.c_[C, np.full(len(C), -.0042)])); parts += [lathe([(.022, -.0042), (.022, -.0022), (.013, -.0022), (.012, -.018), (0, -.018)], mat, pick(20, 10)).to((0, s * r * .62, 0)) for s in (-1, 1)]
    q = bag(*parts).turn(turn, (0, 0, 1)).move(-y, x, z); return q.uv(lambda P, N: np.stack([P[..., 1], P[..., 0]], -1) + P[..., 2:] * .5)
def round_(x, y, r, n=None): a = np.linspace(0, 2 * np.pi, (n or pick(96, 32, 14, 8)) + 1)[:-1]; return np.c_[x + r * np.cos(a), y + r * np.sin(a)]
def pavers(w, size=(.4, .4), joint=.004, tones=("#9b978c", "#bfbaad"), stagger=0., seed=1, spread=.16, **k):
    """Cast paving stones: every stone with a tone of its own, eased rims, and dirt in the joints. The picture has to hold a whole number of them."""
    c, h, ro, o = cement(w, tones, seed=seed, **k); nx, ny = round(w.plan.wide / size[0]), round(w.plan.long / size[1]); q = np.random.default_rng(seed); u = w.X / size[0]; j = np.floor(w.Y / size[1]).astype(int); u = u + stagger * (j % 2); i = np.floor(u).astype(int); a = q.random((nx, ny, 4))[i % nx, j % ny]; x, y = (u - i - .5) * size[0], (w.Y / size[1] - j - .5) * size[1]; d = np.minimum(size[0] / 2 - np.abs(x), size[1] / 2 - np.abs(y)) + .0006 * w.noise(.02, seed * 100 + 60, 3); gap = ss(d, joint / 2 + .0008, joint / 2 - .0004); rim_ = ss(d, joint / 2 + .0045, joint / 2); c = c * (1 - spread * .5 + spread * a[..., 0] - .05 * rim_)[..., None]; dirt_ = hexa("#4a463e") * (1 + .16 * w.noise(.006, seed * 100 + 61, 2))[..., None]; c = mix(c, dirt_, gap * .92); h = h + ((a[..., 1] - .5) * .0008 + x * (a[..., 2] - .5) * .005 + y * (a[..., 3] - .5) * .005) - .0012 * rim_ ** 2; h = h * (1 - gap) - .0040 * gap; return c, h.astype(F32), ro, o * (1 - .35 * gap)
def cut(line_, height, mat="soil_cut", low=-.45):
    """The cut side of a piece below a line of places; the outside lies to the right of its direction."""
    L = np.asarray(line_, float); e = pick(.12, .5, 1.5, 9.); P = np.concatenate([np.linspace(a, b, max(1, int(math.ceil(np.linalg.norm(b - a) / e))) + 1)[(i > 0):] for i, (a, b) in enumerate(zip(L, L[1:]))]); out = []; z = height(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = len(P); d = unit(np.c_[np.diff(P, axis=0), np.zeros(m - 1)]); k = np.arange(m - 1); V = np.r_[np.c_[P, np.full(m, low)], np.c_[P, z]]; F = np.r_[np.c_[k, k + 1, k + m + 1], np.c_[k, k + m + 1, k + m]]; return piece(V, F, mat, None, np.r_[np.c_[s / 4, 1 + (low - z) / DEEP.get(mat, .5)], np.c_[s / 4, np.ones(m)]], 20)
SPIN = [lambda g: np.asarray(g, float), lambda g: np.c_[-np.asarray(g, float)[:, 1], np.asarray(g, float)[:, 0]], lambda g: -np.asarray(g, float), lambda g: np.c_[np.asarray(g, float)[:, 1], -np.asarray(g, float)[:, 0]]]  # a quarter turn, k times
# ---------------------------------------------------------------- the usual skins and the place for the photos
M = 4. if SHARP > 1 else 2.  # metres of asphalt on one picture
def lay(name="asphalt", **k): return surface(name, M, M, lambda w: asphalt(w, **k))
def stripe(name="road_white", tint=WHITE, worn=.30, thick=.0014, old=.35, **k): return surface(name, 1., M, lambda w: paint_on(w, tint, worn, thick, old, **k))
def cast(name, wide=1., long=2., tint=None, **k): return surface(name, wide, long, lambda w: cement(w, **k) if tint is None else coated(w, tint, **k))
def turf(name="verge", wide=2., **k): return surface(name, wide, wide, lambda w: soil(w, **k), 1024 * SHARP / wide / (2 if SHARP > 2 else 1))  # half as sharp: it lies under the grass
def earth(mud=("#4b3626", "#927049")):
    from paddy import cut_soil
    return cut_soil(mud)
def grass(tones=None, name="rice_blade"):
    from rice import BANK, blade_skin
    return blade_skin(tones or BANK, name)
def edges(o):
    """Where a piece ends on its left and on its right, and how high its ground is there, read from its cut sides."""
    me = o.data; n = len(me.polygons); V = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); k = np.empty(n, np.int32); me.polygons.foreach_get("material_index", k); f = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", f); cut = [i for i, m in enumerate(me.materials) if m and m.name.split(".")[0].endswith("_cut")]; on = np.isin(k, cut); P = V[f.reshape(-1, 3)[on].ravel()] if len(f) == 3 * n and on.any() else V; return [(float(x), float(P[np.abs(P[:, 0] - x) < 2e-3, 2].max())) for x in (P[:, 0].min(), P[:, 0].max())]
def again(o, far, back=2, step=8., across=False):
    """Repeats an object along the road (or across it), without using more memory for it."""
    g = bpy.data.node_groups.new("again", "GeometryNodeTree"); [g.interface.new_socket("Geometry", in_out=w, socket_type="NodeSocketGeometry") for w in ("INPUT", "OUTPUT")]; a, b, l, i, t = (g.nodes.new(x) for x in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshLine", "GeometryNodeInstanceOnPoints", "GeometryNodeGeometryToInstance")); l.inputs["Count"].default_value = far + back + 1; l.inputs["Start Location"].default_value = (0, -back * step, 0); l.inputs["Offset"].default_value = (0, step, 0); link = g.links.new; link(a.outputs[0], t.inputs[0]); link(l.outputs[0], i.inputs["Points"]); link(t.outputs[0], i.inputs["Instance"]); link(i.outputs[0], b.inputs[0]); m = o.modifiers.new("again", "NODES"); m.node_group = g; return o
def country(name, land, sea=False):
    """Open land in two colours, or water, for the ground beside a road in a photo."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; link, new = N.links.new, N.nodes.new; b = next(n for n in N.nodes if n.type == "BSDF_PRINCIPLED"); at, n1, n2, mx, ad, plus, bump = (new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeMix", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeBump")); n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = .11, 9; n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = .8 if sea else 2.6, 6; [link(at.outputs["Position"], n.inputs["Vector"]) for n in (n1, n2)]; ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value, ad.inputs[2].default_value = 1.1, -.55; link(n2.outputs[0], ad.inputs[0]); link(ad.outputs[0], plus.inputs[0]); link(n1.outputs[0], plus.inputs[1]); mx.data_type = "RGBA"; link(plus.outputs[0], mx.inputs[0]); mx.inputs[6].default_value, mx.inputs[7].default_value = ((*np.power(hexa(c), 2.2), 1) for c in land); link(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .10 if sea else .95; bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = (.35, .06) if sea else (.7, .10); link(n2.outputs[0], bump.inputs["Height"]); link(bump.outputs[0], b.inputs["Normal"]); return m
def ground(name, box, z, m):
    """A flat piece of land, box = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box; me = bpy.data.meshes.new(name); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def horizon(size, wh, far=36, back=2, sea=False, land=("#66743a", "#a39a5e"), left=None, drop=0., clouds=.52, hills=1., sun=(54, -58), light=.30, step=8., lens=34, crossing=False):
    """The place for the photos: the piece again and again until the horizon, open land beside it, far hills in the haze, and a blue sky with small clouds. sea = there is water on the right, `drop` metres lower; left = other colours for the land on the left; crossing = the land begins at the corners of a crossing."""
    import scenery; k = scenery.outdoors(size, wh); s = bpy.context.scene; s.view_settings.exposure = light; bpy.data.objects["_sun"].rotation_euler = (math.radians(sun[0]), 0, math.radians(sun[1])); k.data.clip_end = 6000; k.data.clip_start = .05; k.data.lens = lens; g = [o for o in s.objects if o.type == "MESH" and o.name[0] != "_"]; e = [edges(o) for o in g] or [[(0, 0), (0, 0)]]; l, r = min(q[0] for q in e), max(q[1] for q in e); z = min(l[1], r[1] - drop) - .004; bpy.data.objects["_floor"].hide_render = True; bpy.data.objects["_floor"].hide_viewport = True
    if not crossing: [again(o, far, back, step) for o in g]; ground("_left", (-4000, -400, l[0] + .02, 4000), l[1] - .004, country("_left", left or land)); ground("_right", (r[0] - .02, -400, 4000, 4000), r[1] - .004 - drop, country("_right", land, sea))
    W = s.world.node_tree; link, new = W.links.new, W.nodes.new; bg = next(n for n in W.nodes if n.type == "BACKGROUND"); sky = bg.inputs[0].links[0].from_socket; co = new("ShaderNodeTexCoord"); sep, over, com, no, ramp, mx, hi = (new(x) for x in ("ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeVectorMath", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMix", "ShaderNodeMapRange")); link(co.outputs["Generated"], sep.inputs[0]); over.operation = "ADD"; over.inputs[1].default_value = .10; link(sep.outputs[2], over.inputs[0]); com.operation = "DIVIDE"; link(co.outputs["Generated"], com.inputs[0]); link(over.outputs[0], com.inputs[1]); no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.35, 10, .56; link(com.outputs[0], no.inputs["Vector"]); ramp.inputs[1].default_value, ramp.inputs[2].default_value = 1.05 - clouds, 1.19 - clouds; r = next((n for n in W.nodes if n.type == "VALTORGB"), None); w = next((n for n in W.nodes if n.type == "MAP_RANGE" and n not in (ramp, hi)), None); w.inputs[1].default_value, w.inputs[2].default_value = -.02, .50; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.60, .74, .86, 1), (.055, .19, .56, 1); r.color_ramp.interpolation = "EASE"; bg.inputs[1].default_value = .68; bpy.data.objects["_sun"].data.energy = 5.2; ramp.interpolation_type = "SMOOTHSTEP"; link(no.outputs[0], ramp.inputs[0]); hi.inputs[1].default_value, hi.inputs[2].default_value = .01, .07; link(sep.outputs[2], hi.inputs[0]); t = new("ShaderNodeMath"); t.operation = "MULTIPLY"; link(ramp.outputs[0], t.inputs[0]); link(hi.outputs[0], t.inputs[1]); mx.data_type = "RGBA"; link(t.outputs[0], mx.inputs[0]); link(sky, mx.inputs[6]); mx.inputs[7].default_value = (1., .99, .97, 1); link(mx.outputs[2], bg.inputs[0])
    q = np.random.default_rng(4)
    for i, (d, h, c) in enumerate(((430, 9, "#5d6e58"), (1300, 62, "#8097a0"), (2600, 165, "#9db2c2"))) if hills else ():
        a = np.linspace(-1.35, 1.35, 3000); y = 0 * a
        for o in range(9 if i else 7): m = int((9 if i else 60) * 2 ** o); v = q.uniform(-1, 1, m + 2); u = (a - a[0]) / (a[-1] - a[0]) * m; j = np.minimum(u.astype(int), m); t = u - j; t = t * t * (3 - 2 * t); y = y + (v[j] * (1 - t) + v[j + 1] * t) * (.52 if i else .66) ** o
        y = h * hills * np.clip(.60 + .42 * y, .06, 2.); P = np.stack([np.sin(a) * d, np.cos(a) * d, 0 * a], 1); me = bpy.data.meshes.new("_hill"); V = np.r_[P - (0, 0, 3), P + np.c_[0 * a, 0 * a, y]]; j = np.arange(len(a) - 1); me.from_pydata(V.tolist(), [], np.c_[j, j + 1, j + len(a) + 1, j + len(a)].tolist()); m = bpy.data.materials.new("_hill"); m.use_nodes = True; T = m.node_tree; e = T.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*np.power(hexa(c), 2.2), 1); e.inputs[1].default_value = .95; T.links.new(e.outputs[0], next(n for n in T.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); me.materials.append(m); o = bpy.data.objects.new("_hill", me); o.location.z = z; o.visible_shadow = False; s.collection.objects.link(o)
    return k
