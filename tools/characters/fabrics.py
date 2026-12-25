"""Woven, printed, and embroidered cloth drawn with numpy. All motifs are drawn here; none is copied from a photo.
Each function returns (colour h x w x 3 in 0..1, metal h x w in 0..1). Row 0 is the bottom edge of the cloth."""
import numpy as np
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Cloth:
    """Canvas in metres: u to the right, v up."""
    def __init__(s, wide, high, base, px=1024, seed=1):
        s.W, s.H = wide, high; s.k = px / max(wide, high); w, h = max(int(wide * s.k) // 8 * 8, 64), max(int(high * s.k) // 8 * 8, 64); s.v, s.u = np.mgrid[0:h, 0:w].astype(np.float64); s.u = (s.u + .5) * wide / w; s.v = (s.v + .5) * high / h
        s.c = np.ones((h, w, 3)) * rgb(base); s.m = np.zeros((h, w)); s.rng = np.random.default_rng(seed)
    def ink(s, sd, colour, metal=0., on=1.):
        """Fill where the distance sd (metres) is negative."""
        a = np.clip(.5 - sd * s.k, 0, 1) * on; s.c += (rgb(colour) - s.c) * a[..., None]; s.m += (metal - s.m) * a; return s
    def bands(s, axis, items, metal=0.):
        """Stripes: (centre, width, colour) along u or v."""
        q = s.u if axis == "u" else s.v
        for c, w, col in items: s.ink(np.abs(q - c) - w / 2, col, metal)
        return s
    def done(s, weave=.06):
        """Fine thread texture and slight unevenness."""
        g = s.rng.random(s.m.shape); g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, 2, 0)) / 4 - .5; row = s.rng.random((s.m.shape[0], 1)) - .5; col = s.rng.random((1, s.m.shape[1])) - .5
        return np.clip(s.c * (1 + weave * (2 * g + .6 * row + .6 * col))[..., None], 0, 1), np.clip(s.m, 0, 1)
def tile(q, n): return (q / n + .5) % 1 * n - n / 2
def star(a, b, r): """Eight-pointed star."""; a, b = np.abs(a), np.abs(b); return np.minimum(np.maximum(a, b) - r * .62, (a + b) * .7071 - r * .62)
def lattice(s, n, colour, w=.0016, metal=0., on=1.): d = np.minimum(np.abs(tile(s.u + s.v, n)), np.abs(tile(s.u - s.v, n))) * .7071; return s.ink(d - w, colour, metal, on)
def triangles(s, v0, v1, n, colour, metal=0.):
    """Row of tall triangles (bamboo-shoot border) from v0 to v1, with inner lines."""
    t = (s.v - v0) / (v1 - v0); inside = (t > 0) & (t < 1); d = np.abs(tile(s.u, n)); edge = (1 - t) * n * .46; h = abs(v1 - v0)
    for k, m in ((1, metal), (.72, 0), (.50, metal), (.2, 0)): s.ink(d - edge * k, colour if m or k in (1, .5) else "#3a1014", m, inside)
    return s
def songket(wide, high, base, gold="#d9a941", dark=None, border=.13, n=.075, px=1024):
    """Silk with supplementary gold or silver thread: star lattice, bands, and bamboo-shoot border."""
    s = Cloth(wide, high, base, px); f = (s.v > border + .03) & (s.v < high - .02); n = wide / round(wide / n); lattice(s, n, gold, .0011, .8, f)
    for o in (0, n / 2): a, b = tile(s.u + o, n), tile(s.v + o, n); s.ink(star(a, b, n * .27), gold, .8, f); s.ink(star(a, b, n * .15), dark or base, 0, f); s.ink(np.hypot(a, b) - n * .045, gold, .8, f)
    s.bands("v", [(border + .024, .006, gold), (border + .008, .003, gold), (.006, .008, gold)], .8); triangles(s, .012, border, wide / round(wide / .052), gold, .8); return s.done()
def ulos(wide, high, base="#5a1018", stripes=("#16100f", "#e9e1d0", "#a31d22"), gold=None, seed=3, px=2048):
    """Long shoulder cloth: lengthwise stripes, ikat dashes, and patterned ends."""
    s = Cloth(wide, high, base, px, seed); black, pale, red = stripes; u = np.abs(s.u / wide - .5) * 2
    s.ink((.70 - u) * wide / 2, black); s.ink((np.abs(u - .70) - .02) * wide / 2, pale); s.ink((np.abs(u - .92) - .025) * wide / 2, red); s.ink((np.abs(u - .82) - .008) * wide / 2, pale)
    for q in np.arange(.08, .66, .145):
        jitter = .003 * np.sin(s.v * 400 + q * 50); w = wide / 2; s.ink(np.maximum((np.abs(u - q) - .032) * w + jitter * .4, np.abs(tile(s.v + q * .3, .036)) - .012), pale if int(q * 100) % 2 else red); s.ink((np.abs(u - q - .072) - .006) * w, red)
    for e in (0, 1):
        v = s.v if e == 0 else high - s.v; end = v < .17; s.ink(v - .17, black); n = wide / max(round(wide / .042), 1); metal = .7 if gold else 0; g = gold or pale
        for b in (.022, .165): s.ink(np.abs(v - b) - .004, g, metal)
        for r, (b, col) in enumerate(((.052, g), (.094, red), (.134, g))):
            a, q = tile(s.u, n), v - b; s.ink(np.abs(np.abs(a) + np.abs(q) - n * .40) - .0022, col, metal * (col == g), end); s.ink(np.abs(a) + np.abs(q) - n * .17, pale if col == red else red, 0, end); s.ink(np.abs(q - .021) - .0014, red, 0, end)
    return s.done(.09)
def batik_kawung(wide, high, base="#2a1a12", light="#d8b27a", dot="#7a4a26", n=.07, px=1024):
    s = Cloth(wide, high, base, px); n = wide / round(wide / n); a, b = tile(s.u, n) / n, tile(s.v, n) / n; p, q = np.abs(a + b) * .7071, np.abs(a - b) * .7071; e = np.minimum(np.hypot((p - .25) / .19, q / .105), np.hypot(p / .105, (q - .25) / .19))
    s.ink((e - 1) * n * .12, light); s.ink((np.abs(e - .62) - .07) * n * .12, dot); s.ink((e - .22) * n * .12, dot); s.ink(np.hypot(a, b) * n - .0035, light); s.ink(np.hypot(np.abs(a) - .5, np.abs(b) - .5) * n - .0025, light); return s.done(.04)
def batik_parang(wide, high, base="#e3cfa4", dark="#3a2114", mid="#8a5228", n=.085, px=1024):
    """Diagonal rows of linked S curves."""
    s = Cloth(wide, high, base, px); k = wide / round(wide / (n * 1.4142)) * .7071; p, q = (s.u + s.v) * .7071, (s.u - s.v) * .7071; r = tile(q, k); w = k * .5; ph = p + .55 * r + .010 * np.sin(r / w * np.pi); a = tile(ph, k * .62)
    row = np.abs(r) - w * .78; s.ink(np.maximum(np.abs(a) - k * .235 * (1 - .35 * (r / w) ** 2), row), dark); s.ink(np.maximum(np.abs(a) - k * .10 * (1 - .6 * (r / w) ** 2), row + .004), mid); s.ink(np.abs(np.abs(r) - w * .87) - k * .022, dark); d = tile(p, k * .31); s.ink(np.abs(d) + np.abs(np.abs(r) - w) - k * .055, mid); return s.done(.04)
def flowers(wide, high, base, petal, leaf, seed=5, n=60, size=.022, px=1024, gold=False):
    """Scattered flowers and leaves; wraps around the sides."""
    s = Cloth(wide, high, base, px, seed); pts = []
    for _ in range(n * 30):
        q = s.rng.random(2) * (wide, high)
        if all(np.hypot((abs(q[0] - p[0]) + wide / 2) % wide - wide / 2, q[1] - p[1]) > size * 2.5 for p in pts): pts.append(q)
        if len(pts) == n: break
    for i, (x, y) in enumerate(pts):
        a, b = (s.u - x + wide / 2) % wide - wide / 2, s.v - y; r, t = np.hypot(a, b), np.arctan2(b, a) + i; z = size * (.8 + .4 * s.rng.random()); near = r < z * 2.6
        for o in (.6, 2.5, 4.4): c_, s_ = np.cos(o + i), np.sin(o + i); p, q = a * c_ + b * s_ - z * 1.35, -a * s_ + b * c_; s.ink((np.hypot(p / .62, q / .2) - z), leaf, .7 * gold, near)
        s.ink(r - z * (.72 + .28 * np.cos(5 * t)), petal, .7 * gold, near); s.ink(np.abs(r - z * .42) - .0012, base, 0, near); s.ink(r - z * .2, leaf, .7 * gold, near)
    return s.done(.04)
def checks(wide, high, base, colours, n=.09, px=1024):
    """Woven plaid sarong: crossing translucent bands."""
    s = Cloth(wide, high, base, px); n = wide / round(wide / n)
    for q in (s.u, s.v):
        for o, w, col in colours: a = np.clip(.5 - (np.abs(tile(q - o * n, n)) - w * n / 2) * s.k, 0, 1) * .55; s.c += (rgb(col) - s.c) * a[..., None]
    return s.done(.08)
def poleng(wide, high, n=.045, px=1024):
    """Balinese black, white, and grey checks."""
    s = Cloth(wide, high, "#eceae4", px); n = wide / 2 / round(wide / 2 / n); a, b = (s.u // n) % 2, (s.v // n) % 2; s.c[:] = np.where((a + b == 2)[..., None], rgb("#17171a"), np.where((a + b == 1)[..., None], rgb("#77777a"), rgb("#eceae4"))); return s.done(.08)
def stripes(wide, high, base, colours, n=.03, px=1024):
    """Narrow lengthwise stripes (lurik)."""
    s = Cloth(wide, high, base, px); n = wide / round(wide / n)
    for o, w, col in colours: s.ink(np.abs(tile(s.u - o * n, n)) - w * n / 2, col)
    return s.done(.10)
def plain(wide, high, base, px=256, weave=.08): return Cloth(wide, high, base, px).done(weave)
def gold_bands(wide, high, base, gold="#d9a941", n=.03, px=512):
    """Band covered with gold studs and lines, for belts and headbands."""
    s = Cloth(wide, high, base, px); n = wide / round(wide / n); a, b = tile(s.u, n), s.v - high / 2
    s.ink(np.abs(np.abs(b) - high * .42) - high * .045, gold, .9); s.ink(np.abs(np.abs(a) + np.abs(b) * n / high - n * .36) - n * .05, gold, .9); s.ink(np.hypot(a, b) - n * .15, gold, .9); s.ink(np.hypot(np.abs(a) - n / 2, b) - n * .09, gold, .9); return s.done(.05)
