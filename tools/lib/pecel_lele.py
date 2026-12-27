"""Pecel lele: the painted cloth banner (spanduk) and the night stall behind it.
Same coordinates as scenery.py: x = right, y = back, z = up; the painted side of the banner faces -Y."""
import scenery
from foodcart import *
from products import gas_cylinder, light
from labels import SHARP
import market  # registers the "rice_grain" picture

# ---------- Sign painter ----------
def smooth(P_, n=7, closed=True):
    """Curve through the points (Catmull-Rom)."""
    P_ = np.array(P_, float); k = len(P_); at = (lambda i: P_[i % k]) if closed else (lambda i: P_[min(max(i, 0), k - 1)]); out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [P_[-1]])
def step_(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FINE = 2 if SHARP > 1 else 1  # pixels for every pixel that the numbers below speak of; more for tools/hero
class Painter:
    """A picture painted with outlined shapes, feathers, and tapering brush strokes. Pixels, with y pointing up.
    Points are given in the units of the current figure: origin, size in pixels, and a mirror flag."""
    INK = "#14110f"
    def __init__(self, w, h, base, seed=1):
        w, h = w * FINE, h * FINE; self.w, self.h = w, h; self.a = np.ones((h, w, 3), np.float32) * hexa(base).astype(np.float32); self.r = np.random.default_rng(seed); self.figure(0, 0, 1); self.clip = None
        self.grain = clouds(1024, .9, seed + 5, (1, 5)) * .6 + clouds(1024, .5, seed + 6) * .5; self.slow = clouds(1024, 1.9, seed + 7) * 1.6
    def figure(self, x, y, size, flip=False): self.x, self.y, self.s, self.f = x * FINE, y * FINE, size * FINE, -1 if flip else 1; return self
    def px(self, P_): p = np.array(P_, float).reshape(-1, 2); return np.c_[self.x + p[:, 0] * self.s * self.f, self.y + p[:, 1] * self.s]
    def window(self, q, pad):
        x0, y0 = np.floor(q.min(0) - pad).astype(int); x1, y1 = np.ceil(q.max(0) + pad).astype(int) + 1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.w), min(y1, self.h)
        return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None
    def grid(self, win): return np.meshgrid(np.arange(win[1].start, win[1].stop) + .5, np.arange(win[0].start, win[0].stop) + .5)
    def lay(self, win, colour, alpha, clip=True):
        if clip and self.clip is not None: alpha = alpha * self.clip[win]
        c = hexa(colour) if isinstance(colour, str) else colour; self.a[win] += (c - self.a[win]) * alpha[..., None].astype(np.float32)
    def tooth(self, win): y, x = win; return self.grain[np.arange(y.start, y.stop)[:, None] % 1024, np.arange(x.start, x.stop)[None] % 1024]
    def sway(self, win): y, x = win; return self.slow[np.arange(y.start, y.stop)[:, None] // FINE * 3 % 1024, np.arange(x.start, x.stop)[None] // FINE * 3 % 1024]
    def coarse(self, win, f, cells=230):
        """Evaluates a smooth field on a coarse grid and interpolates; f(X, Y) may return several fields."""
        h, w = win[0].stop - win[0].start, win[1].stop - win[1].start; k = max(1, max(h, w) // cells); ny, nx = h // k + 2, w // k + 2; X, Y = np.meshgrid(win[1].start + .5 + np.arange(nx) * k, win[0].start + .5 + np.arange(ny) * k); u, v = np.arange(w) / k, np.arange(h) / k; i, j = u.astype(int), v.astype(int); a, b = (u - i)[None], (v - j)[:, None]
        up = lambda g: ((g[j][:, i] * (1 - a) + g[j][:, i + 1] * a) * (1 - b) + (g[j + 1][:, i] * (1 - a) + g[j + 1][:, i + 1] * a) * b).astype(np.float32); q = f(X, Y); return tuple(map(up, q)) if isinstance(q, tuple) else up(q)
    @staticmethod
    def distance(X, Y, Q):
        """Signed distance to a closed outline, negative inside."""
        d = np.full(X.shape, 1e18); inside = np.zeros(X.shape, bool)
        for (ax, ay), (bx, by) in zip(Q, np.roll(Q, -1, 0)):
            ex, ey = bx - ax, by - ay; wx, wy = X - ax, Y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            if ay != by: inside ^= ((ay > Y) != (by > Y)) & (wx < ex * wy / ey)
        return np.where(inside, -1, 1) * np.sqrt(d)
    def volume(self, win, d, R, colours, streak=.10):
        """Colours (dark, mid, light) laid over a rounded form lit from the upper left, in loose brush steps."""
        t = np.clip(-d / R, 0, 1); hgt = np.sqrt(1 - (1 - t) ** 2) * R; gy, gx = np.gradient(hgt) if min(d.shape) > 1 else (0 * d, 0 * d); s = (.42 * gx - .68 * gy + .62) / np.sqrt(gx * gx + gy * gy + 1); s = np.clip((s - .02) / .92 + streak * self.tooth(win) * 2, 0, 1); s = .55 * s + .45 * np.round(s * 4) / 4; k, m, l = map(hexa, colours); s = s[..., None]; return np.where(s < .5, k + (m - k) * s * 2, m + (l - m) * (s - .5) * 2)
    def shape(self, P_, colours, R=.12, ink=.010, curve=True, inked=None, n=7):
        """Outlined, shaded shape. Returns its coverage as a full-size mask, for use as a clip."""
        q = self.px(smooth(P_, n) if curve else P_); lw = ink * self.s; win = self.window(q, lw * 1.5 + 2); mask = np.zeros((self.h, self.w), np.float32)
        if win is None: return mask
        d = self.coarse(win, lambda X, Y: self.distance(X, Y, q)); colours = (colours,) * 3 if isinstance(colours, str) else colours; a = np.clip(.5 - d, 0, 1); self.lay(win, self.volume(win, d, R * self.s, colours), a); mask[win] = a
        if ink: self.lay(win, inked or self.INK, np.clip(lw * (.62 + .45 * self.sway(win)) - np.abs(d) + .5, 0, 1))
        return mask
    def outline(self, P_, ink=.010, colour=None):
        q = self.px(smooth(P_)); lw = ink * self.s; win = self.window(q, lw * 1.5 + 2); d = self.coarse(win, lambda X, Y: self.distance(X, Y, q)); self.lay(win, colour or self.INK, np.clip(lw * (.62 + .45 * self.sway(win)) - np.abs(d) + .5, 0, 1))
    def stroke(self, P_, widths, colour, ink=0, dry=0., n=5, alpha=1.):
        """Brush stroke through the points; widths run along its length, dry leaves bristle gaps."""
        q = self.px(smooth(P_, n, False) if len(P_) > 2 else P_); r = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(widths)), widths) * self.s / 2; e = ink * self.s; win = self.window(q, r.max() + e + 2)
        if win is None: return
        X, Y = self.grid(win); d = np.full(X.shape, 1e9, np.float32)
        for (ax, ay), (bx, by), ra, rb in zip(q, q[1:], r, r[1:]): ex, ey = bx - ax, by - ay; t = np.clip(((X - ax) * ex + (Y - ay) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - ax - ex * t, Y - ay - ey * t) - ra - (rb - ra) * t)
        if ink: self.lay(win, self.INK, np.clip(.5 + e - d, 0, 1))
        a = np.clip(.5 - d, 0, 1) * alpha
        if dry: a = a * np.clip(1 - dry * 2.2 * np.clip(self.tooth(win) + .15, 0, 1), 0, 1)
        self.lay(win, colour, a)
    def oval(self, x, y, a, b, colour, turn=0, ink=0):
        t = np.linspace(0, 2 * np.pi, 28, endpoint=False); q = math.radians(turn); X, Y = a * np.cos(t), b * np.sin(t); P_ = np.c_[x + X * math.cos(q) - Y * math.sin(q), y + X * math.sin(q) + Y * math.cos(q)]; return self.shape(P_, colour, max(a, b), ink, False)
    def feather(self, x, y, turn, length, width, base, tip, rim, shaft=True, ink=.0035):
        """One feather or scale that starts at (x, y): dark at the base, light at the tip, with a painted rim."""
        t = math.radians(turn); o = self.px([(x, y)])[0]; L, W = length * self.s, width * self.s / 2; ux, uy = math.cos(t) * self.f, math.sin(t); e = o + np.array([ux, uy]) * L; win = self.window(np.array([o, e]), W + 3)
        if win is None: return
        X, Y = self.grid(win); X, Y = X - o[0], Y - o[1]; u = (X * ux + Y * uy) / L; v = (-X * uy + Y * ux) / W; p = np.sqrt(np.clip(1 - (2 * np.clip(u, 0, 1) ** 1.25 - 1) ** 2, 0, 1)); d = (np.abs(v) - p) * W; d = np.where((u < 0) | (u > 1), 9, d); a = np.clip(.5 - d, 0, 1); lw = max(1.2, ink * self.s); c = hexa(base) + (hexa(tip) - hexa(base)) * np.clip(u * 1.15, 0, 1)[..., None]; c = c * (1 + .07 * np.sin((u * 14 - np.abs(v) * 2) * 3) + .10 * self.tooth(win))[..., None]
        self.lay(win, c, a)
        if rim: self.lay(win, rim, a * np.clip(d + lw * 2.4 + .5, 0, 1) * step_(.35, .6, u) * .9)
        self.lay(win, self.INK, np.clip(lw * .75 - np.abs(d + lw * .4) + .5, 0, 1) * step_(.1, .45, u) * (np.abs(d) < lw * 3))
        if shaft: self.lay(win, self.INK, a * np.clip(1.2 - np.abs(v) * W / (lw * .45), 0, 1) * (u < .85) * .55)
    def coat(self, mask, spots, turn, length, width, colours, rim, jitter=.12, **k):
        """Overlapping feathers inside a mask, laid from the tail towards the head."""
        self.clip = mask
        for x, y in spots: c = colours[int(self.r.integers(len(colours)))]; t = turn(x, y) if callable(turn) else turn; self.feather(x + self.r.normal(0, jitter * width * .3), y + self.r.normal(0, jitter * width * .3), t + self.r.normal(0, 5), length * self.r.uniform(.9, 1.12), width * self.r.uniform(.92, 1.08), c[0], c[1], rim, **k)
        self.clip = None
    def ribbon(self, spine, half, colours, ink=.008, patches=0.):
        """Long body along a spine; colours run from the back (left of the direction of travel) to the belly."""
        S = smooth(spine, 9, False); w = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, len(half)), half); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; edge = np.r_[S + N * w[:, None], (S - N * w[:, None])[::-1]]; q, s, nn = self.px(edge), self.px(S), N * (self.f, 1); wp = w * self.s; lw = ink * self.s; win = self.window(q, lw * 2 + 2)
        def fields(X, Y): i = np.argmin((X[..., None] - s[:, 0]) ** 2 + (Y[..., None] - s[:, 1]) ** 2, -1); return self.distance(X, Y, q), ((X - s[i, 0]) * nn[i, 0] + (Y - s[i, 1]) * nn[i, 1]) / np.maximum(wp[i], 1), i / len(s)
        d, v, u = self.coarse(win, fields, 150); a = np.clip(.5 - d, 0, 1); g = self.tooth(win); k = np.clip((1 - v) / 2 + .10 * g, 0, 1); stops = np.linspace(0, 1, len(colours)); C = np.array([hexa(c) for c in colours]); col = np.stack([np.interp(k, stops, C[:, i]) for i in range(3)], -1); col = col * (1 - patches * step_(.05, .3, np.sin(u * 46 + 3 * v) * .35 + g * 1.1) * step_(-.7, .1, v))[..., None]; col = col * (.80 + .20 * np.clip(-d / (np.max(wp) * .55), 0, 1))[..., None]; self.lay(win, col, a); mask = np.zeros((self.h, self.w), np.float32); mask[win] = a; self.lay(win, self.INK, np.clip(lw * (.62 + .45 * self.sway(win)) - np.abs(d) + .5, 0, 1)); return mask, S, N, w
    def lettering(self, words, x, y, size, fill, shadow=None, drop=(.07, -.07), fit=None, bold=.05, gap=.13, wobble=.012):
        """Hand lettering in one or two colours (top, bottom), centred on (x, y) in pixels and drawn letter by letter."""
        x, y, size, fit = x * FINE, y * FINE, size * FINE, fit and fit * FINE; H = int(size * 1.6); glyphs = []
        for c in words:
            if c == " ": glyphs.append(int(size * .40)); continue
            if c == "•": Y, X = np.mgrid[0:H, 0:int(size * .34)]; glyphs.append(np.clip(size * .15 + .5 - np.hypot(X - size * .17, Y - H / 2), 0, 1)); continue
            k = Canvas(int(size * 1.7), H, "#000000"); k.text(c, size * .85, H / 2, size * self.r.uniform(.97, 1.03), "#ffffff", bold); m = k.done()[..., 0]; m = m.reshape(H, SHARP, -1, SHARP).mean((1, 3)); on = np.flatnonzero(m.max(0) > .02); glyphs.append(m[:, on[0]:on[-1] + 1])
        air = int(size * gap); W = sum(g if isinstance(g, int) else g.shape[1] + air for g in glyphs) + air; m = np.zeros((H, W), np.float32); at = air
        for g in glyphs:
            if isinstance(g, int): at += g; continue
            m[:, at:at + g.shape[1]] = np.maximum(m[:, at:at + g.shape[1]], g); at += g.shape[1] + air
        k = min(1, (fit or W) / W); w, h = int(W * k), int(H * k); X, Y = np.meshgrid(np.arange(w), np.arange(h)); U, V = np.clip(X / k + wobble * size * np.sin(Y / size * 4), 0, W - 1.01), np.clip(Y / k + wobble * size * np.sin(X / size * 1.7 + 1), 0, H - 1.01); i, j = U.astype(int), V.astype(int); a, b = U - i, V - j; m = (m[j, i] * (1 - a) + m[j, i + 1] * a) * (1 - b) + (m[j + 1, i] * (1 - a) + m[j + 1, i + 1] * a) * b
        def stamp(colour, dx=0, dy=0):
            x0, y0 = int(x - w / 2 + dx), int(y - h / 2 + dy); ax, ay = max(0, -x0), max(0, -y0); bx, by = min(w, self.w - x0), min(h, self.h - y0); win = (slice(y0 + ay, y0 + by), slice(x0 + ax, x0 + bx)); self.lay(win, colour if isinstance(colour, str) else colour[ay:by, ax:bx], m[ay:by, ax:bx])
        for t in range(1, 11) if shadow else (): stamp(shadow, drop[0] * size * t / 10, drop[1] * size * t / 10)
        top, low = (fill, fill) if isinstance(fill, str) else fill; mix = step_(-.05, .05, (Y - h / 2) / (size * k) + .03 * np.sin(X / size * 3))[..., None]; g = self.grain[np.arange(h)[:, None] % 1024, np.arange(w)[None] % 1024][..., None]; stamp(np.clip((hexa(low) * (1 - mix) + hexa(top) * mix) * (1 + .09 * g), 0, 1))
    def grass(self, x, y, w, h, n=26):
        """Tuft of grass; x, y, w, h in figure units."""
        for i in range(n): u = self.r.uniform(-.5, .5); l = h * self.r.uniform(.45, 1) * (1.15 - abs(u)); b = u * w * .5 + self.r.normal(0, .015); c = ("#2f6b25", "#4f9a35", "#1d4a1c", "#86bf4a")[i % 4]; self.stroke([(x + u * w, y), (x + u * w + b * .4, y + l * .6), (x + u * w + b, y + l)], (.006, .017, .012, .002), c, .0022)

# ---------- The figures, all facing left; one unit is their height (birds) or length (fish) ----------
def spots(box, step, lean=.5, order=1):
    """Staggered grid for feathers and scales, from right to left (tail to head)."""
    x0, y0, x1, y1 = box; out = []
    for i, x in enumerate(np.arange(x1, x0, -step[0])): out += [(x, y + (i % 2) * step[1] * lean) for y in np.arange(y0, y1, step[1])]
    return out[::order]
def leg(p, hip, foot, colour, toes, w=.026, spur=True):
    for t in toes: p.stroke([foot, ((foot[0] + t[0]) / 2, (foot[1] + t[1]) / 2 + .012), t], (w * .9, w * .75, w * .3), colour, .005)
    p.stroke([hip, ((hip[0] + foot[0]) / 2 + .008, (hip[1] + foot[1]) / 2), foot], (w * 1.25, w, w * 1.1), colour, .005)
    for k in np.linspace(.2, .9, 6): x, y = hip[0] + (foot[0] - hip[0]) * k, hip[1] + (foot[1] - hip[1]) * k; p.stroke([(x - w * .5, y - .004), (x + w * .4, y + .004)], (.004, .004), "#7a5210")
    if spur: k = .62; x, y = hip[0] + (foot[0] - hip[0]) * k, hip[1] + (foot[1] - hip[1]) * k; p.stroke([(x, y), (x + .035, y - .012)], (.014, .003), colour, .004)
def eye(p, x, y, r, iris="#e08a1c"): p.oval(x, y, r, r, iris, ink=.005); p.oval(x - r * .1, y, r * .52, r * .52, "#0c0a09"); p.oval(x - r * .3, y + r * .32, r * .22, r * .22, "#ffffff")
def rooster(p):
    p.grass(.0, -.03, .50, .13, 30)
    for i, k in enumerate(np.linspace(0, 1, 9)):  # sickle feathers of the tail
        P_ = [(.14, .50 + .09 * k), (.27 + .02 * k, .62 + .24 * k), (.42 - .01 * k, .62 + .27 * k), (.515 - .01 * k, .47 + .28 * k), (.530 - .01 * k, .33 + .30 * k)]; c, l = (("#12352c", "#3c9a72"), ("#0f2233", "#3f7fa8"), ("#1a4a34", "#58b07c"))[i % 3]; p.stroke(P_, (.05, .062, .060, .042, .006), c, .006, n=8); p.stroke([(x - .010, y + .012) for x, y in P_[:4]], (.004, .016, .012, .003), l, dry=.5, n=8); p.stroke(P_, (.004, .005, .005, .003, .002), "#050807", n=8)
    leg(p, (.085, .27), (.10, .035), "#d49a22", ((.0, .012), (.035, -.015), (.16, .012))); p.shape([(.03, .44), (.17, .47), (.15, .33), (.11, .24), (.06, .25)], ("#2a120a", "#5a2a14", "#8a4a20"), .06)
    leg(p, (-.03, .24), (-.03, .015), "#eebb33", ((-.15, .0), (-.095, -.03), (-.02, -.035), (.045, .0)))
    thigh = p.shape([(-.12, .45), (.08, .45), (.06, .32), (.005, .215), (-.05, .215), (-.10, .31)], ("#3a160b", "#7c3516", "#b8602a"), .08); p.coat(thigh, spots((-.13, .24, .09, .48), (.030, .036)), lambda x, y: -95 + x * 60, .075, .042, (("#4a1c0c", "#b05a24"), ("#5c2610", "#c8742e")), "#e8a850")
    body = p.shape([(-.235, .84), (-.265, .76), (-.300, .67), (-.292, .56), (-.235, .45), (-.12, .375), (.04, .37), (.16, .43), (.225, .53), (.20, .62), (.10, .655), (.0, .665), (-.075, .72), (-.112, .80), (-.135, .87), (-.185, .90)], ("#241009", "#6e2c12", "#b4561f"), .14)
    p.coat(body, spots((-.32, .37, .20, .70), (.034, .042)), lambda x, y: -35 - 40 * step_(.05, -.28, x), .085, .052, (("#1c0f0b", "#6a2a12"), ("#24130c", "#8a3a18"), ("#160d0a", "#4a2012")), "#c87430")
    for i in range(16): x = .02 + .20 * i / 15; p.stroke([(x, .655 - .03 * i / 15), (x + .05, .60), (x + .075 + .03 * p.r.uniform(-1, 1), .47 - .05 * i / 15)], (.012, .018, .003), ("#d8791f", "#f0b43c", "#b8501a", "#f6cf62")[i % 4], .003)  # saddle hackles
    W = [(-.175, .605), (-.13, .655), (-.02, .65), (.09, .605), (.185, .53), (.235, .445), (.12, .425), (-.02, .43), (-.125, .48)]; wing = p.shape(W, ("#3a140a", "#8e3a16", "#cf6f2a"), .10)
    p.clip = None
    for i in range(7): p.feather(-.03 + .012 * i, .458 + .012 * i, -9 + 2.4 * i, .285 - .006 * i, .042, "#6a3414", "#e6b87a" if i % 2 else "#c98a48", "#fbe3b4")
    p.coat(wing, spots((-.10, .47, .08, .56), (.040, .032)), -14, .085, .044, (("#0f3a30", "#2f8a68"), ("#10283c", "#2f6f94")), "#8fd0a8"); p.coat(wing, spots((-.19, .54, .04, .67), (.032, .030)), -20, .070, .040, (("#5c1c0c", "#c04a1c"), ("#742610", "#d8682a")), "#f2b060")
    for i in range(46):  # neck hackles
        k = p.r.uniform(0, 1); a = np.array([-.232 + .10 * k, .845 + .02 * math.sin(k * 3)]); b = np.array([-.315 + .32 * k, .60 + .03 * math.sin(k * 3.1) + p.r.normal(0, .015)]); m = (a + b) / 2 + (-.012 + .02 * k, .012); p.stroke([a, m, b], (.014, .021, .002), ("#c8541a", "#f2a62c", "#f8cf57", "#e07a1e", "#a83c14")[i % 5], .0028)
    face = p.shape([(-.255, .90), (-.205, .925), (-.155, .905), (-.145, .865), (-.175, .835), (-.225, .825), (-.262, .85)], ("#7a0f0c", "#cf2a1e", "#f26a4c"), .05); p.shape([(-.258, .895), (-.292, .925), (-.268, .930), (-.285, .985), (-.240, .955), (-.232, 1.015), (-.195, .962), (-.168, 1.010), (-.155, .955), (-.112, .975), (-.130, .915), (-.165, .895), (-.215, .912)], ("#8a120e", "#d92a1c", "#ff7a58"), .03, .007, n=5)
    p.shape([(-.255, .885), (-.300, .878), (-.345, .845), (-.300, .848), (-.255, .855)], ("#9a5a12", "#e8a82c", "#ffe08a"), .03, .006); p.shape([(-.255, .857), (-.300, .848), (-.318, .838), (-.255, .838)], ("#8a4a10", "#c8842a", "#e8b04c"), .02, .005)
    p.shape([(-.255, .842), (-.268, .79), (-.250, .752), (-.226, .775), (-.222, .835)], ("#8a120e", "#d92a1c", "#ff7a58"), .03, .007); p.oval(-.165, .868, .016, .022, "#f6d8c0", ink=.004); eye(p, -.212, .880, .017); p.grass(-.10, -.055, .46, .10, 20)
def duck(p):
    p.grass(.02, -.03, .56, .12, 30)
    leg(p, (.15, .22), (.155, .05), "#c8691c", (), .032, False); p.shape([(.155, .06), (.05, .018), (.075, .004), (.11, .008), (.145, -.008), (.19, .012), (.18, .045)], ("#8a3c0c", "#cf6f1e", "#f09a3c"), .03, .006)
    leg(p, (.0, .20), (-.015, .035), "#ec8a26", (), .034, False); p.shape([(-.015, .048), (-.14, .0), (-.105, -.016), (-.065, -.010), (-.025, -.030), (.025, -.006), (.015, .03)], ("#a84c10", "#ec8a26", "#ffc060"), .03, .006)
    for i in range(6): p.feather(.33 + .012 * i, .36 + .018 * i, 14 + 7 * i, .18, .055, "#3a2212", "#8a5a34", "#e8cba0")
    body = p.shape([(-.205, .66), (-.262, .56), (-.295, .45), (-.270, .33), (-.180, .235), (-.03, .185), (.16, .19), (.32, .265), (.43, .375), (.485, .475), (.38, .485), (.23, .535), (.08, .565), (-.03, .600), (-.085, .67), (-.15, .70)], ("#3c2110", "#8a5428", "#c98e54"), .17)
    p.coat(body, spots((-.31, .17, .44, .62), (.042, .046)), lambda x, y: -22 - 45 * step_(-.05, -.28, x) + 26 * step_(.15, .45, x), .092, .058, (("#4a2a14", "#a06a38"), ("#5a341a", "#b88048"), ("#3f2210", "#8e5a2e")), "#f0d4a4")
    neck = p.shape([(-.250, .60), (-.262, .70), (-.258, .78), (-.285, .85), (-.292, .925), (-.250, .985), (-.180, .995), (-.120, .955), (-.102, .885), (-.115, .80), (-.105, .70), (-.070, .625), (-.150, .575)], ("#08251c", "#1c6a48", "#5cc08a"), .075); p.clip = neck
    for i in range(60): x, y = p.r.uniform(-.28, -.09), p.r.uniform(.64, .98); p.stroke([(x, y), (x + .006, y - .03)], (.007, .002), ("#0c3a2a", "#3f9a6c", "#7fd8a4", "#0a2a34")[i % 4])
    p.shape([(-.30, .655), (-.18, .625), (-.05, .665), (-.05, .635), (-.18, .588), (-.30, .620)], ("#b8b0a0", "#f4efe2", "#ffffff"), .02, .005); p.clip = None
    p.shape([(-.278, .930), (-.335, .905), (-.405, .878), (-.440, .862), (-.430, .838), (-.360, .838), (-.300, .848), (-.272, .870)], ("#a85c0c", "#f0a21e", "#ffe07a"), .035, .008); p.stroke([(-.432, .853), (-.360, .862), (-.290, .868)], (.005, .006, .003), Painter.INK); p.oval(-.345, .888, .010, .005, "#5a2c08", -20); eye(p, -.215, .925, .019, "#7a3a14")
    W = [(-.165, .475), (-.10, .530), (.03, .535), (.19, .500), (.33, .440), (.455, .400), (.33, .335), (.17, .295), (.0, .290), (-.11, .345)]; wing = p.shape(W, ("#2e180b", "#744420", "#b47c44"), .12)
    for i in range(7): p.feather(.03 + .014 * i, .325 + .017 * i, 4 + 2.2 * i, .40 - .014 * i, .052, "#3a200e", "#a87444" if i % 2 else "#8a5a30", "#f4dcb0")
    p.coat(wing, spots((.0, .34, .16, .44), (.045, .034)), 0, .10, .046, (("#14306a", "#3f78c8"), ("#10264e", "#2f60a8")), "#ffffff"); p.coat(wing, spots((-.17, .36, .06, .54), (.038, .038)), -14, .085, .050, (("#4a2812", "#a86c38"), ("#5c3418", "#c08a50")), "#f6dcae"); p.stroke([(.13, .520), (.03, .537), (-.10, .532), (-.168, .475), (-.112, .343), (.0, .288), (.14, .292)], (.003, .009, .012, .012, .009, .003), Painter.INK, n=9); p.grass(.14, -.05, .42, .10, 18)
def quail(p):
    p.grass(.04, -.04, .95, .17, 26)
    leg(p, (.12, .24), (.13, .03), "#c89a5a", ((.03, .0), (.09, -.02), (.19, .0)), .030, False); leg(p, (-.02, .23), (-.02, .01), "#dcae6c", ((-.13, -.01), (-.06, -.035), (.05, -.01)), .032, False)
    body = p.shape([(-.29, .70), (-.315, .80), (-.265, .895), (-.165, .915), (-.075, .855), (.03, .775), (.20, .690), (.36, .560), (.48, .385), (.36, .315), (.20, .235), (.0, .205), (-.16, .265), (-.265, .40), (-.305, .56)], ("#4a2c14", "#a8743c", "#e6bd82"), .20, .013)
    p.coat(body, spots((-.32, .20, .46, .80), (.058, .060)), lambda x, y: -34 - 40 * step_(0, -.3, x), .125, .080, (("#5a3518", "#b88448"), ("#3c2210", "#94602c"), ("#74491f", "#d6a566")), "#f7e2b6", ink=.006)
    p.clip = body
    for i in range(46): x, y = p.r.uniform(-.20, .42), p.r.uniform(.32, .74); p.stroke([(x, y), (x + .055, y - .038)], (.016, .003), ("#1d1009", "#f4dfb0", "#2c180c")[i % 3])
    for i in range(34): x, y = p.r.uniform(-.30, -.02), p.r.uniform(.28, .60); p.oval(x, y, .013, .009, "#2c180c", -40)
    p.shape([(-.31, .70), (-.32, .80), (-.262, .905), (-.165, .92), (-.09, .86), (-.12, .74), (-.20, .67)], ("#3c2210", "#94602c", "#cf9a5c"), .10, 0); p.clip = None
    p.stroke([(-.315, .855), (-.22, .882), (-.10, .820)], (.012, .030, .008), "#f7e6c0"); p.stroke([(-.30, .79), (-.22, .77), (-.14, .73)], (.008, .024, .006), "#f7e6c0"); p.stroke([(-.285, .725), (-.21, .70), (-.13, .70)], (.010, .026, .006), "#1d1009"); p.shape([(-.305, .845), (-.385, .800), (-.305, .782)], ("#3a2a1c", "#6a5038", "#a88a68"), .03, .009, False); eye(p, -.225, .825, .026, "#4a2410"); p.grass(-.12, -.06, .50, .13, 16)
def tilapia(p):
    fin = ("#6e1c0e", "#d2491f", "#ff9a4e")
    p.shape([(.31, .055), (.42, .135), (.525, .205), (.505, .07), (.495, 0), (.508, -.07), (.525, -.205), (.42, -.135), (.31, -.055)], fin, .06, .007); p.shape([(-.24, .16), (-.235, .275), (-.17, .335), (-.05, .355), (.08, .340), (.20, .315), (.335, .285), (.285, .185), (.235, .09)], fin, .05, .007); p.shape([(.04, -.16), (.11, -.285), (.20, -.305), (.305, -.255), (.255, -.17), (.235, -.09)], fin, .05, .007); p.shape([(-.20, -.17), (-.155, -.30), (-.095, -.345), (-.055, -.27), (-.03, -.20)], fin, .04, .007)
    for i in range(12): x = -.225 + i * .036; h = .33 + .02 * math.sin(i / 11 * 3.1) - .003 * i; p.stroke([(x, .17), (x + .02 + .003 * i, h)], (.007, .003), "#5a140a"); p.stroke([(x + .02 + .003 * i, h - .01), (x + .026 + .003 * i, h + .018)], (.008, .002), Painter.INK)
    for i, k in enumerate(np.linspace(-1, 1, 11)): p.stroke([(.33, .045 * k), (.42, .110 * k), (.50, .175 * k)], (.006, .005, .002), "#5a140a" if i % 2 else "#ffc88a")
    for i in range(7): p.stroke([(.07 + .027 * i, -.17), (.12 + .027 * i, -.27 + .006 * abs(i - 2))], (.006, .002), "#5a140a")
    for i in range(5): p.stroke([(-.16 + .022 * i, -.20), (-.125 + .010 * i, -.31)], (.006, .002), "#5a140a")
    body = p.shape([(-.470, -.005), (-.435, .060), (-.360, .130), (-.240, .205), (-.080, .240), (.080, .215), (.220, .140), (.315, .070), (.365, .058), (.365, -.058), (.315, -.070), (.210, -.135), (.070, -.200), (-.090, -.225), (-.250, -.180), (-.375, -.105), (-.445, -.050)], ("#7a1f0e", "#e0602a", "#ffc48a"), .17, .009)
    p.coat(body, spots((-.21, -.24, .35, .25), (.034, .040)), lambda x, y: 180, .058, .050, (("#ffd9a0", "#e8702e"), ("#ffcb8a", "#d85a24"), ("#ffe6bc", "#f08a40")), "#8a2a10", shaft=False)
    p.clip = body
    for x in (-.10, .02, .14, .25): p.stroke([(x, .24), (x + .015, .08), (x + .005, -.08)], (.045, .035, .010), "#8a2a10", dry=.75, alpha=.55)
    p.stroke([(-.24, -.17), (-.08, -.205), (.10, -.175)], (.02, .05, .01), "#fff0d2", dry=.6, alpha=.7); p.stroke([(-.18, .045), (.05, .055), (.33, .010)], (.005, .005, .004), "#6a1c0c"); p.clip = None
    p.shape([(-.470, -.005), (-.435, .060), (-.360, .130), (-.262, .188), (-.205, .10), (-.190, .0), (-.215, -.10), (-.268, -.172), (-.375, -.105), (-.445, -.050)], ("#8a2a10", "#ea7434", "#ffd0a0"), .12, .006); p.stroke([(-.285, .13), (-.258, .03), (-.285, -.10)], (.004, .010, .003), "#6a1c0c"); p.stroke([(-.468, -.012), (-.430, -.020), (-.405, -.040)], (.010, .009, .003), Painter.INK); eye(p, -.365, .055, .027, "#f4d24a"); p.oval(-.425, .040, .006, .005, Painter.INK)
    for i in range(6): p.feather(-.185, -.030 - .008 * i, -6 - 11 * i, .15 - .008 * i, .034, "#c8481c", "#ffb468", "#ffe4b8")
def catfish(p):
    back, belly = ("#0c1318", "#24363f", "#4d6a74", "#9fb0a8", "#ece2c6", "#cbb890"), ("#101a20", "#2c4450", "#5a7a84")
    spine = [(-.405, .000), (-.310, .040), (-.180, .075), (-.030, .060), (.100, -.015), (.215, -.085), (.330, -.085), (.420, -.020)]; half = (.052, .080, .086, .078, .066, .052, .036, .020); S = smooth(spine, 9, False); w = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, 8), half); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]
    at = lambda k, side: tuple((S + N * w[:, None] * side)[int(k * (len(S) - 1))]); out = lambda k, side, h: tuple((S + N * (w[:, None] * side + math.copysign(h, side)))[int(k * (len(S) - 1))])
    def fringe(k0, k1, side, h, colours):
        K = np.linspace(k0, k1, 12); hh = h * np.sin(np.pi * np.linspace(.07, .97, 12)) ** .4; p.shape([at(k, side * .8) for k in K] + [out(k, side, q * (1 + .10 * (i % 2))) for i, (k, q) in enumerate(zip(K, hh))][::-1], colours, .03, .006, n=4)
        for k in np.linspace(k0 + .02, k1 - .02, 26): p.stroke([at(k, side), out(min(k + .012, 1), side, h * .82)], (.004, .002), "#0c1318")
    e, t = S[-1], T[-1]; nrm = N[-1]; tail = [tuple(e + t * a + nrm * b) for a, b in ((-.02, .020), (.045, .062), (.105, .085), (.140, .050), (.150, .0), (.135, -.052), (.095, -.080), (.040, -.055), (-.02, -.020))]; p.shape(tail, belly, .05, .007)
    for b in np.linspace(-.9, .9, 9): p.stroke([tuple(e + nrm * b * .015), tuple(e + t * .125 + nrm * b * .068)], (.006, .002), "#0c1318" if abs(b) % .45 < .2 else "#8fb0b8")
    fringe(.30, .97, 1, .048, belly); fringe(.52, .97, -1, .036, belly)
    for P_ in ([(-.405, .045), (-.470, .130), (-.500, .190), (-.485, .235)], [(-.425, .030), (-.530, .080), (-.600, .160), (-.640, .150)]): p.stroke(P_, (.013, .010, .006, .002), "#1c2a30", .003)
    body, *_ = p.ribbon(spine, half, back, .009, .34); p.clip = body
    for i in range(60): k = p.r.uniform(.22, .97); q = np.array(at(k, p.r.uniform(-.1, .9))); p.oval(q[0], q[1], p.r.uniform(.004, .010), .004, "#0c1318" if i % 3 else "#a8c0c0", p.r.uniform(-40, 40))
    p.stroke([at(k, .55) for k in np.linspace(.18, .85, 9)], (.004, .020, .016, .003), "#a9c4c8", dry=.8, alpha=.75); p.stroke([at(k, .05) for k in np.linspace(.27, .97, 10)], (.004, .004, .003), "#0c1318"); p.clip = None
    p.shape([(-.458, -.012), (-.440, .040), (-.385, .078), (-.300, .108), (-.232, .118), (-.212, .055), (-.222, -.010), (-.290, -.035), (-.390, -.050), (-.448, -.040)], ("#0c1318", "#2f4650", "#7d9aa2"), .07, .007); p.stroke([(-.250, .108), (-.225, .040), (-.245, -.022)], (.003, .010, .003), "#0c1318"); p.shape([(-.452, -.030), (-.390, -.048), (-.290, -.036), (-.250, -.040), (-.330, -.072), (-.420, -.066)], ("#a89868", "#ece2c6", "#fffaea"), .04, .006); p.stroke([(-.460, -.022), (-.400, -.036), (-.352, -.030)], (.010, .009, .003), "#0c0a09"); eye(p, -.372, .034, .014, "#e8c84a")
    for P_ in ([(-.455, -.030), (-.540, -.060), (-.610, -.030), (-.650, -.050)], [(-.440, -.050), (-.500, -.130), (-.560, -.150), (-.580, -.200)], [(-.415, -.058), (-.430, -.140), (-.470, -.190), (-.455, -.240)], [(-.390, -.060), (-.370, -.140), (-.385, -.200), (-.350, -.235)]): p.stroke(P_, (.013, .010, .006, .002), "#24343b", .003)
    q = np.array(at(.24, -.75)); p.shape([tuple(q + v) for v in ((0, .02), (.055, -.015), (.110, -.085), (.075, -.110), (.025, -.085), (-.010, -.030))], belly, .03, .006); [p.stroke([tuple(q + (.012 * i, 0)), tuple(q + (.035 + .016 * i, -.085 + .006 * i))], (.004, .002), "#0c1318") for i in range(4)]

# ---------- Block letters with slab serifs ----------
SLAB = dict(P=([(.10, 0, .38, 1), (0, 0, .48, .15), (0, .85, .45, 1), (.20, .38, .86, 1, .27)], [(.38, .57, .60, .82, .10)]), E=([(.10, 0, .38, 1), (0, .82, .80, 1), (0, 0, .82, .18), (.30, .43, .60, .58), (.50, .34, .64, .67), (.62, .62, .80, 1), (.64, 0, .82, .38)], []), L=([(.10, 0, .38, 1), (0, .85, .48, 1), (0, 0, .80, .18), (.60, 0, .80, .42)], []), C=([(0, 0, .82, 1, .32), (.64, .56, .82, .98)], [(.28, .19, .58, .81, .14), (.52, .37, 1, .60)]))
def slab(X, Y, letter):
    """Signed distance to a letter that is one unit high."""
    def box(b): x0, y0, x1, y1, *r = b; r = r[0] if r else .015; qx, qy = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    solid, holes = SLAB[letter]; d = np.minimum.reduce([box(b) for b in solid])
    for h in holes: d = np.maximum(d, -box(h))
    return d
def headline(p, words, x, y, height, width, top, low, block, shade, ink="#17130f", shine="#fff6c8", bow=0.):
    """Big sign letters centred on (x, y): two-colour fill, a white gleam, an outline, and a thick drop shadow."""
    x, y, height, width, bow = (v * FINE for v in (x, y, height, width, bow)); n = sum(.92 if c != " " else .30 for c in words) - .08; k = width / n; at = x - width / 2; deep = height * .13
    for letter in words:
        if letter == " ": at += .30 * k; continue
        h = height * p.r.uniform(.98, 1.03); w = k; y0 = y - h / 2 + bow * ((at + w * .4 - x) / width * 2) ** 2 + p.r.normal(0, height * .008); lean = p.r.normal(0, .010); q = np.array([(at, y0), (at + .84 * w, y0 + h)]); win = p.window(q, deep + height * .06); X, Y = p.grid(win); at += .92 * k
        field = lambda dx, dy: slab((X - dx - q[0, 0]) / w - lean * (Y - y0) / h * 2 + .008 * np.sin(Y / h * 7), (Y - dy - y0) / h + .008 * np.sin(X / w * 6), letter) * min(w, h); e = height * .022
        drop = np.minimum.reduce([field(deep * t, -deep * t) for t in np.linspace(0, 1, 26 * FINE)]); side = np.minimum.reduce([field(deep * t, -deep * t * .25) for t in np.linspace(0, 1, 20 * FINE)]); d = field(0, 0); p.lay(win, ink, np.clip(e + .5 - drop, 0, 1)); p.lay(win, block, np.clip(.5 - drop, 0, 1)); p.lay(win, shade, np.clip(.5 - side, 0, 1)); p.lay(win, ink, np.clip(e + .5 - d, 0, 1)); g = p.tooth(win); v = (Y - y0) / h + .015 * np.sin(X / w * 9 + at) + .02 * g; mix = step_(.44, .54, v)[..., None]; c = hexa(low) * (1 - mix) + hexa(top) * mix; c = c * (1 + .10 * g + .10 * (v - .5))[..., None]; p.lay(win, np.clip(c, 0, 1), np.clip(.5 - d, 0, 1)); inner = np.clip(e * .55 - np.abs(d + e * 2.3) + .5, 0, 1); gy, gx = np.gradient(d); p.lay(win, shine, inner * step_(.15, .6, -gx * .7 + gy * .7) * np.clip(1.1 - .9 * g, 0, 1))

# ---------- The banners ----------
BORDER = "#a9e01c"
def cloth_ground(w, h, seed=1, border=58):
    """White cotton with a sewn lime-green border."""
    p = Painter(w, h, "#f1eee4", seed); Y, X = np.mgrid[0:h * FINE, 0:w * FINE] / FINE; e = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) + 3 * np.sin(X / 160 + seed) + 3 * np.sin(Y / 110); rim = np.clip(border - e + .5, 0, 1); whole = (slice(0, p.h), slice(0, p.w)); p.lay(whole, BORDER, rim); p.lay(whole, "#6f9a12", np.clip(1.6 - np.abs(e - border + 1), 0, 1) * .8); p.lay(whole, "#e8f7a8", np.clip(1.4 - np.abs(e - border + 12), 0, 1) * ((X + Y) % 22 < 13) * .8); return p
def aged(p, seed=3):
    """Weave, soft stains, and creases over the finished picture."""
    h, w = p.h, p.w; n = 1024; iy, ix = np.arange(h)[:, None] // FINE % n, np.arange(w)[None] // FINE % n; stain = clouds(n, 1.7, seed)[iy, ix]; Y, X = np.mgrid[0:h, 0:w]; weave = .012 * (np.sin(X * 2.1) + np.sin(Y * 2.1)); low = np.clip(1 - Y / h * 3.2, 0, 1) * np.clip(stain + .35, 0, 1); k = 1 + weave + .035 * stain; p.a *= k[..., None].astype(np.float32); p.a += (hexa("#b9a27c").astype(np.float32) - p.a) * (low * .22 + np.clip(stain - .35, 0, 1) * .25)[..., None].astype(np.float32); return np.clip(p.a, 0, 1)
def paint_front():
    p = cloth_ground(4096, 1152, 1); mid = 2020; p.figure(415, 122, 880); rooster(p); p.figure(3590, 120, 880, True); duck(p); p.figure(1190, 262, 390, True); quail(p); p.figure(2030, 408, 790); catfish(p); p.figure(2810, 415, 560, True); tilapia(p)
    headline(p, "PECEL LELE", mid, 912, 268, 2120, "#ffd21f", "#e2331a", "#173a8c", "#2f66c8"); p.lettering("TAHU TEMPE • ATI AMPELA", mid, 672, 92, "#14703a", fit=1700); p.figure(0, 0, 1); q = [(960, 102), (1500, 102), (1530, 160), (1500, 220), (960, 220), (930, 160)]; p.shape(q, ("#a01710", "#d8231a", "#ee4a34"), 60, 5); p.lettering("NASI UDUK", 1230, 161, 72, "#ffffff", fit=480); p.lettering("BAKAR • GORENG", 2370, 160, 112, ("#2c6fd0", "#143a94"), "#0d1c3c", (.05, -.05), fit=1350); return aged(p)
def paint_side():
    p = cloth_ground(2048, 1152, 7); p.figure(330, 128, 640); rooster(p); p.figure(1330, 430, 760, True); catfish(p); headline(p, "PECEL LELE", 1090, 935, 190, 1500, "#ff9a1c", "#1f8a3c", "#151515", "#4a4a4a"); p.lettering("AYAM • BEBEK • LELE", 1290, 738, 84, ("#e2331a", "#b81c10"), fit=1180); p.lettering("NASI UDUK", 1290, 168, 112, ("#2c6fd0", "#143a94"), "#0d1c3c", (.05, -.05), fit=1050); return aged(p, 9)
PAINTED = {}
def front_(): return PAINTED.setdefault("front", paint_front())
def side_(): return PAINTED.setdefault("side", paint_side())
def seen_through(a): h, w = a.shape[0] // 4, a.shape[1] // 4; q = a[:h * 4, :w * 4].reshape(h, 4, w, 4, 3).mean((1, 3)); return q * .42 + hexa("#ddd8ca") * .58
for n, f in dict(front=front_, side=side_).items(): FOLIAGE[f"pecel_banner_{n}"] = (f, "#ffffff", None, .85); FOLIAGE[f"pecel_banner_{n}_back"] = (lambda f=f: seen_through(f()), "#ffffff", None, .9)
scenery.TWO_LAYERS += tuple(n for n in FOLIAGE if n.startswith("pecel_banner"))  # front and back are separate one-sided layers

# ---------- Surfaces ----------
PLAIN.update(lele_raw=("#39444a", 0, .22, {}), lele_belly=("#b9b7a6", 0, .3, {}), lele_fried=("#7c3f14", 0, .5, {}), chicken_spiced=("#e2a93a", 0, .4, {}), chicken_fried=("#a85c1e", 0, .55, {}), bone=("#efe6cf", 0, .5, {}), tofu_white=("#f0e4c0", 0, .55, {}), tempeh=("#d6bd8b", 0, .75, {}), liver=("#5c2a1c", 0, .35, {}),
    cabbage=("#cfe09c", 0, .5, {}), cabbage_rib=("#eef2d2", 0, .5, {}), cucumber=("#3f7d2c", 0, .4, {}), cucumber_cut=("#dbe9b4", 0, .4, {}), basil=("#3c7a2a", 0, .55, {}), long_bean=("#6da03c", 0, .5, {}), sambal=("#b3240f", 0, .3, {}), lava_stone=("#46474a", 0, .85, {}), frying_oil=("#b06a12", 0, .05, {}),
    rattan=("#b88748", 0, .7, {}), food_paper=("#a97b4c", 0, .8, {}), wok_iron=("#191a1c", .5, .4, {}), gas_flame=("#3f8cff", 0, .4, dict(glow=3)), neon=("#f4faff", 0, .3, dict(glow=4)), enamel_white=("#f1f1ec", 0, .2, {}), tea_brown=("#7a3a10", 0, .08, dict(alpha=.85)), cracker=("#edd39a", 0, .7, {}), rope_blue=("#2c6fb4", 0, .7, {}), rope_white=("#d9d4c4", 0, .85, {}))
def tarpaulin():
    """Faded orange-red tarpaulin with seams, folds from storage, and water marks."""
    h, w = 512, 1536; n = 1024; Y, X = np.mgrid[0:h, 0:w]; s, f = clouds(n, 1.7, 21)[Y % n, X % n], clouds(n, .6, 22)[Y % n, X % n]; c = hexa("#d8481c") * (1 + .16 * s + .06 * f)[..., None]; c = c + (hexa("#ef8a4c") - c) * np.clip(s * 1.2 - .1, 0, .45)[..., None]; fold = np.minimum(np.abs((X % 256) - 128), np.abs((Y % 256) - 128)); c = c * (1 - .10 * np.clip(1 - fold / 2.5, 0, 1))[..., None]; seam = np.abs(X % 512 - 40); c = c * (1 - .22 * np.clip(1.5 - np.abs(seam - 9), 0, 1))[..., None]; stain = np.clip(clouds(n, 1.9, 23)[Y % n, X % n] - .3, 0, 1) * (1 - Y / h * .6); return np.clip(c + (hexa("#5a2a18") - c) * (stain * .7)[..., None], 0, 1)
def oilcloth():
    """Plastic table cloth: a check with small flowers."""
    c = Canvas(512, 512, "#f4ecd2")
    for i in range(4): c.rect(i * 128, 0, i * 128 + 64, 512, "#e9d59c"); c.rect(0, i * 128 + 60, 512, i * 128 + 68, "#d9b45c"); c.rect(i * 128 + 60, 0, i * 128 + 68, 512, "#d9b45c")
    for i in range(4):
        for j in range(4):
            x, y = i * 128 + 96, j * 128 + 96; k = ("#c8342a", "#2f6fb0")[(i + j) % 2]; c.fan([(x - 4, y), (x - 26, y - 20), (x - 12, y - 24)], "#4d8f3a"); c.fan([(x + 4, y), (x + 26, y - 20), (x + 12, y - 24)], "#4d8f3a"); [c.oval(x + 12 * math.cos(a), y + 12 * math.sin(a), 9, 7, k, math.degrees(a)) for a in np.arange(5) * 1.2566]; c.oval(x, y, 6, 6, "#f2c53a")
    return c.done()
def basket_weave():
    """Bamboo weave of the rice and vegetable baskets, with relief; made on first use."""
    if bpy.data.materials.get("basket_weave"): return
    n = 512; Y, X = np.mgrid[0:n, 0:n]; q = 64; over = ((X // q) + (Y // q)) % 2; across = np.where(over, (Y % q), (X % q)) / q; along = np.where(over, (X % q), (Y % q)) / q; g = np.where(over, clouds(n, .8, 4, (8, 1)), clouds(n, .8, 5, (1, 8))); hgt = np.sin(across * np.pi) ** .35 * (.55 + .45 * np.sin(along * np.pi)); painted("basket_weave", .11, np.clip(hexa("#d0a35e") * (.34 + .70 * hgt + .22 * g)[..., None], 0, 1), hgt, np.full((n, n), .75, np.float32), .0018)
FOLIAGE.update(tarp_pecel=(tarpaulin, "#ffffff", None, .55), oilcloth=(oilcloth, "#ffffff", None, .28))
def skin(m, mat, f, nu, nv, uv=None, back=None, gap=.004, detail=0):
    """Smooth surface over f(u, v); its front looks along du x dv. back = material of a second layer behind it."""
    U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); U, W = U.ravel(), W.ravel(); g = lambda u, v: np.stack(np.broadcast_arrays(*f(u, v)), -1).astype(float); e = 1e-3; p = g(U, W); n = np.cross(g(U + e, W) - g(U - e, W), g(U, W + e) - g(U, W - e)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-14); k = nv + 1; F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(nu) for j in range(nv)]; q = np.c_[U, W] if uv is None else np.c_[uv(U, W)]
    if back: F = [t for a, b, c, d in F for t in ((a, b, c), (a, c, d))]  # both layers share their diagonals, so they never cross
    m.mesh(mat, p, F, q, detail, n, True)
    if back: m.mesh(back, p - n * gap, [r[::-1] for r in F], q, detail, -n, True)
def named(m, name, f, *a, **k): part(name)(f)(m, *a, **k)

# ---------- Banner ----------
BANNER = (4.8, 1.35); SHORT = (2.4, 1.35)
def cloth(m, art, w, h, seed=0., sag=.055, wind=.05, reach=.16):
    """Banner that hangs from its upper corners; the origin is the middle of the upper edge. reach = length of the ties."""
    def f(u, v):
        d = (1 - v) * h; y = -wind * np.sin(np.pi * np.clip(u, 0, 1)) * np.sin(np.pi * .62 * (1 - v)) - .010 * np.sin(u * w * 5.2 + v * 2 + seed) * (.35 + .65 * (1 - v)) - .006 * np.sin(u * w * 11 - v * 5 + seed * 2)
        for c in (0, 1): a = np.arctan2(d + .02, np.abs(u - c) * w + .02); r = np.hypot(d, (u - c) * w); y = y - .030 * np.exp(-r / 1.1) * np.sin(a * 7 + seed + c) * np.clip(r / .55, 0, 1) ** 1.5
        return (u - .5) * w * (1 - .010 * (1 - v)), y, -d - sag * 4 * u * (1 - u) * (.45 + .55 * v) + .018 * (1 - v) * np.sin(u * 7 + seed)
    skin(m, f"pecel_banner_{art}", f, (int(w * 15), int(w * 6), int(w * 2.2))[m.level], (18, 8, 3)[m.level], back=f"pecel_banner_{art}_back")
    for u, v, dx, dz in ((0, 1, -reach * .7, reach * .7), (1, 1, reach * .7, reach * .7), (.5, 1, 0, reach * .8), (.25, 1, 0, reach * .75), (.75, 1, 0, reach * .75), (0, 0, -reach * .9, -reach * .2), (1, 0, reach * .9, -reach * .2)):
        p = np.array([float(q) for q in f(np.float64(u), np.float64(v))]); i = np.array(((.03 if u == 0 else -.03 if u == 1 else 0), 0, -.025 if v else .025)); o = p + (dx, 0, dz); m.tube("rope_white", [p + i + (0, -.006, 0), p + (dx * .15, -.004, dz * .15), (p + o) / 2 + (0, 0, -.008), o], .0045, 6, 0 if v and u in (0, 1) else 1)
        if v: m.tube("rope_white", [p + i + (.009 * math.cos(a), -.006, .009 * math.sin(a)) for a in np.linspace(0, 6.283, 9)], .003, 4, 2, caps=False)
def pecel_lele_banner(m):
    with m.at(z=BANNER[1] + .06): named(m, "banner", cloth, "front", *BANNER)

# ---------- Food ----------
def catfish_body(m, mat, L=.27, bend=.03, belly=None):
    """Whole catfish lying along x, head to the left."""
    t = np.linspace(0, 1, 10); c = np.c_[(t - .5) * L, bend * np.sin(t * 4.6), np.full(10, .020)]; r = np.interp(t, (0, .06, .18, .32, .6, .85, 1), (.008, .017, .024, .023, .017, .009, .004)) * L / .27; m.tube(mat, c, r, 10); e = c[-1]; k = L / .27
    sheet(m, mat, lambda u, v: (e[0] - .004 + .04 * k * u, e[1] + bend * .4 * u, .020 + (v - .5) * .042 * k * (.35 + .8 * u)), 2, 2, .003, 1); sheet(m, mat, lambda u, v: (np.interp(.36 + .55 * u, t, c[:, 0]), np.interp(.36 + .55 * u, t, c[:, 1]), .020 + np.interp(.36 + .55 * u, t, r) * .8 + .013 * k * v * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1)) ** .5), 5, 1, .002, 1)
    for s in (-1, 1): [m.tube(mat, [(c[0][0] + .006, c[0][1] + s * .008, .020), (c[0][0] - .02 * k, c[0][1] + s * (.018 + .012 * i), .026 - .010 * i), (c[0][0] - .035 * k, c[0][1] + s * (.034 + .014 * i), .010)], .0013, 4, 2) for i in (0, 1)]; sheet(m, mat, lambda u, v, s=s: (c[2][0] + .012 + .03 * k * u, c[2][1] + s * (r[2] * .8 + .026 * k * v), .014 - .004 * v), 1, 2, .002, 2)
def drumstick(m, mat):
    m.tube(mat, [(-.055, 0, .022), (-.035, 0, .024), (0, .004, .027), (.03, .006, .028), (.055, .004, .026)], [.010, .013, .026, .031, .014], 10); m.tube("bone", [(-.075, 0, .021), (-.05, 0, .022)], .007, 6, 1)
def heap(m, make, x0, x1, y0, y1, z, n, seed=1, turn=360):
    r = np.random.default_rng(seed)
    for i in range(n):
        with m.at(r.uniform(x0, x1), r.uniform(y0, y1), z + .012 * (i // 4), r.uniform(0, turn), 0, r.uniform(-6, 6)): make(i)
def tray(m, x, y, z, w, d, mat="aluminium"):
    rbox(m, mat, (x, y, z + .004), (w, d, .008), .003, seg=1); [m.box(mat, (x + s * w / 2, y, z + .014), (.004, d, .024), 1) for s in (-1, 1)]; [m.box(mat, (x, y + s * d / 2, z + .014), (w, .004, .024), 1) for s in (-1, 1)]
def display_case(m, w=.86, d=.42, h=.50):
    """Glass case with raw catfish and chicken below, tofu, tempeh, and liver skewers above. Stands on z = 0."""
    A = "aluminium"; t = .018; rbox(m, A, (0, 0, .012), (w, d, .024), .003, seg=1); rbox(m, A, (0, 0, h), (w + .02, d + .02, .016), .003, seg=1); m.box("glass_clear", (0, 0, .27), (w - .03, d - .03, .006))
    for x in (-1, 1):
        for y in (-1, 1): m.box(A, (x * (w - t) / 2, y * (d - t) / 2, h / 2), (t, t, h))
        m.box("glass_clear", (x * (w / 2 - .008), 0, h / 2), (.004, d - 2 * t, h - .04)); m.box(A, (0, x * (d - t) / 2, .27), (w - 2 * t, t * .7, t), 1, "x")
    m.box("glass_clear", (0, -d / 2 + .008, h / 2), (w - 2 * t, .004, h - .04)); tray(m, -.21, 0, .026, .40, .34); tray(m, .21, 0, .026, .38, .34)
    for i in range(6):
        with m.at(-.21 + .01 * (i % 2), -.125 + .05 * i, .034 + .004 * (i % 2), 180 * (i % 2) + 4 * (i % 3)): catfish_body(m, "lele_raw", .30, .012)
    heap(m, lambda i: drumstick(m, "chicken_spiced"), .09, .33, -.10, .10, .034, 11, 3)
    tray(m, -.27, 0, .274, .26, .32); [rbox(m, "tofu_white", (-.36 + .06 * (i % 4), -.11 + .062 * (i // 4 % 4), .302 + .042 * (i // 16)), (.05, .05, .038), .006, 0 if i < 16 else 1, seg=1) for i in range(24)]
    tray(m, .02, 0, .274, .26, .32); [rbox(m, "tempeh", (-.04 + .045 * (i % 3) + .004 * (i // 3 % 2), -.11 + .075 * (i // 3 % 4), .292 + .018 * (i // 12)), (.040, .068, .014), .003, 0 if i < 12 else 1, seg=1) for i in range(24)]
    tray(m, .29, 0, .274, .22, .32)
    for i in range(8):
        with m.at(.29, -.125 + .035 * i, .296 + .01 * (i % 2)): m.tube("rattan", [(-.10, 0, 0), (.09, 0, 0)], .0018, 4, 1); [rbox(m, "liver", (-.05 + .032 * k, 0, 0), (.026, .024, .018), .008, 1, seg=1) for k in range(4)]
def leaves(m, mat, x, y, z, n, size, seed=1, spread=.05):
    r = np.random.default_rng(seed)
    for i in range(n):
        with m.at(x + r.normal(0, spread), y + r.normal(0, spread), z + r.uniform(0, spread * .8), r.uniform(0, 360), r.uniform(-35, 35), r.uniform(-30, 30)): k = r.uniform(.7, 1.2) * size; sheet(m, mat, lambda u, v: ((u - .1) * k, (v - .5) * k * .55 * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1)), .12 * k * np.abs(v - .5) * 2), 4, 2, .0015, 1)
def cabbage(m, x, y, z, r=.075):
    with m.at(x, y, z + r * .85): m.lathe("cabbage", [(r * math.cos(t), r * .88 * math.sin(t)) for t in np.linspace(-1.57, 1.57, 9)], 18); [sheet(m, "cabbage_rib" if i % 2 else "cabbage", lambda u, v, a=i * 1.05: (np.cos(a + (u - .5) * 1.5) * r * (1.04 + .10 * v ** 2) * np.cos(v * 1.25 - .55), np.sin(a + (u - .5) * 1.5) * r * (1.04 + .10 * v ** 2) * np.cos(v * 1.25 - .55), r * .92 * np.sin(v * 1.25 - .55)), 6, 5, .002, 1) for i in range(6)]
def vegetables(m, x, y, z):
    """Flat basket of cabbage, cucumber, lemon basil, and long beans."""
    basket_weave()
    with m.at(x, y, z):
        m.lathe("basket_weave", [(0, .004), (.17, .004), (.215, .055), (.222, .060), (.215, .064), (.168, .014), (0, .012)], 28); cabbage(m, -.09, .05, .012); cabbage(m, .05, .10, .012, .066)
        for i in range(6): a = .3 + .10 * i; m.tube("cucumber", [(-.02 + .02 * i, -.13 + .012 * i, .034 + .018 * (i % 2)), (.05 + .02 * i, -.09 + .012 * i, .040 + .018 * (i % 2)), (.11 + .015 * i, -.04 + .012 * i, .036 + .018 * (i % 2))], [.010, .019, .011], 10, 0 if i % 2 == 0 else 1)
        leaves(m, "basil", -.10, -.09, .045, 34, .048, 5, .036); [m.tube("long_bean", [(.02, .02 + .008 * i, .06), (.12, .03 + .010 * i, .075 + .004 * (i % 3)), (.21, .01 + .014 * i, .066)], .0042, 5, 1) for i in range(8)]
def mortar(m, x, y, z, r=.13, pestle=True):
    """Stone cobek with sambal, and its angled pestle."""
    with m.at(x, y, z):
        m.lathe("lava_stone", [(0, 0), (r * .55, 0), (r * .60, .010), (r * .95, .036), (r, .044), (r * .96, .050), (r * .80, .036), (r * .45, .020), (0, .016)], 28); m.lathe("sambal", [(r * .72, .031), (r * .55, .034), (r * .3, .036), (0, .037)], 20); g = np.random.default_rng(4)
        for i in range(12): a, q = g.uniform(0, 6.28), g.uniform(0, r * .5); m.box(("chili_red", "cabbage_rib", "sambal")[i % 3], (q * math.cos(a), q * math.sin(a), .038), (.010, .007, .004), 2)
        if pestle: m.tube("lava_stone", [(.01, .0, .052), (.045, .03, .066), (.075, .055, .082), (.095, .062, .115)], [.020, .017, .014, .016], 10)
def rice(m, x, y, z, r, h):
    with m.at(x, y, z): m.lathe("rice_grain", [(r * math.cos(t) ** .8, h * math.sin(t)) for t in np.linspace(0, 1.57, 7)], 20)
def rice_basket(m, x, y, z):
    basket_weave()
    with m.at(x, y, z): m.lathe("basket_weave", [(0, .005), (.105, 0), (.115, .010), (.155, .10), (.172, .155), (.178, .160), (.170, .165), (.150, .14), (.145, .13)], 28); m.lathe("rattan", [(.172, .148), (.181, .155), (.181, .168), (.172, .172)], 28, 1); rice(m, 0, 0, .125, .152, .075); m.tube("teak_dark", [(.02, -.02, .19), (.08, -.10, .26), (.10, -.13, .285)], [.022, .008, .009], 8, 1)
def plates(m, x, y, z, n=9):
    for i in range(n):
        with m.at(x, y, z + .009 * i): m.lathe("enamel_white", [(.055, 0), (.060, .004), (.105, .018), (.108, .020), (.104, .020), (.060, .007), (0, .006)] if i in (0, n - 1) else [(.060, .004), (.105, .018), (.108, .020), (.104, .020)], 26, 0 if i in (0, n - 1) else 1)
def served(m, x, y, z, turn=0, fish=True):
    """A served portion: fried catfish or chicken on a woven plate, with rice, raw vegetables, and sambal."""
    with m.at(x, y, z, turn):
        m.lathe("rattan", [(0, .003), (.095, .003), (.125, .016), (.128, .020), (.123, .021), (.092, .009), (0, .008)], 24); m.lathe("food_paper", [(.098, .013), (.06, .0105), (0, .010)], 14)
        with m.at(0, -.035, .008, 8): catfish_body(m, "lele_fried", .20, .02) if fish else drumstick(m, "chicken_fried")
        with m.at(-.065, .045, .010): m.lathe("lava_stone", [(0, 0), (.026, 0), (.036, .014), (.032, .016), (.022, .008), (0, .007)], 14); m.lathe("sambal", [(.028, .012), (0, .015)], 12)
        for i in range(4):
            with m.at(.030 + .018 * i, .062 - .012 * i, .016 + .003 * i, 0, 20): m.lathe("cucumber_cut", [(0, 0), (.016, 0), (.016, .004), (0, .004)], 12, 1); m.lathe("cucumber", [(.0165, 0), (.0165, .004)], 12, 2)
        leaves(m, "basil", -.005, .070, .018, 7, .030, 8, .012)
def rice_plate(m, x, y, z):
    with m.at(x, y, z): m.lathe("enamel_white", [(0, .001), (.055, 0), (.095, .016), (.092, .018), (.054, .006), (0, .005)], 24); rice(m, 0, 0, .006, .056, .048)
def tea_glass(m, x, y, z):
    with m.at(x, y, z): m.lathe("glass_clear", [(.024, 0), (.033, .115)], 16); m.lathe("tea_brown", [(0, .004), (.023, .004), (.031, .098), (0, .098)], 16)
def cracker_jar(m, x, y, z):
    with m.at(x, y, z):
        m.lathe("glass_clear", [(0, 0), (.088, 0), (.094, .01), (.094, .20), (.075, .222)], 24); m.lathe("plastic_red", [(.082, .216), (.086, .218), (.086, .246), (.080, .252), (0, .254)], 24); g = np.random.default_rng(6)
        for i in range(26):
            with m.at(g.uniform(-.045, .045), g.uniform(-.045, .045), .02 + .0068 * i, g.uniform(0, 360), g.uniform(-40, 40), g.uniform(-40, 40)): m.lathe("cracker", [(0, -.002), (.024, -.004), (.030, .002), (.024, .003), (0, .004)], 9, 1)
def table_things(m, x, y, z):
    """Sauce bottles, spoons, a cracker jar, and paper napkins in the middle of a table."""
    bottle(m, "soy_black", x, y, z); bottle(m, "chili_red", x + .075, y + .01, z); cutlery(m, x - .10, y, z); rbox(m, "plastic_blue", (x + .20, y, z + .035), (.13, .10, .07), .012, seg=1); m.box("paper", (x + .20, y, z + .075), (.05, .012, .035), 1)

# ---------- Furniture and cooking ----------
def cloth_table(m, x, y, L, w, h=.74, drop=.17):
    """Folding table under a plastic cloth."""
    with m.at(x, y):
        rbox(m, "planks_warm", (0, 0, h - .015), (L, w, .03), .004, along="x", seg=1); m.quad("oilcloth", (-L / 2 - .004, -w / 2 - .004, h + .003), (L / 2 + .004, -w / 2 - .004, h + .003), (L / 2 + .004, w / 2 + .004, h + .003), (-L / 2 - .004, w / 2 + .004, h + .003)); T = m.parts["oilcloth"]["uv"] if "oilcloth" in m.parts else None
        if T: T[-1] = T[-1] * 2.4
        for turn, l, d in ((0, L, w), (90, w, L), (180, L, w), (270, w, L)):
            with m.at(turn=turn): skin(m, "oilcloth", lambda u, v: ((u - .5) * (l + .008), -d / 2 - .004 - .016 * (1 - v) * (1 + np.sin(u * l * 17)) * np.sin(np.pi * np.clip(u, .02, .98)) ** .3, h + .003 - drop * (1 - v)), max(1, int(l * (18, 8, 1)[m.level])), (3, 1, 1)[m.level], lambda u, v: (u * l * 2.4, v * drop * 2.4))
        for s in (-1, 1):
            for k in (-1, 1): m.beam("timber", (s * (L / 2 - .10), k * (w / 2 - .07), 0), (s * (L / 2 - .10), k * (w / 2 - .07), h - .03), .045)
            m.beam("timber", (s * (L / 2 - .10), -w / 2 + .07, .20), (s * (L / 2 - .10), w / 2 - .07, .20), .03, .04, 1)
def stool(m, x, y, turn, mat): light(m, lambda q: plastic_stool(q, mat), 1, x=x, y=y, turn=turn)
def stove(m, x, y, h=.60):
    """Gas stove on a low rack, with a wok of oil and frying catfish and a pot of stock."""
    with m.at(x, y):
        for s in (-1, 1):
            for k in (-1, 1): m.beam("metal_dark", (s * .40, k * .20, 0), (s * .40, k * .20, h), .028)
            m.beam("metal_dark", (s * .40, -.20, .18), (s * .40, .20, .18), .022, detail=1)
        m.box("metal_dark", (0, 0, h), (.86, .46, .03)); rbox(m, "aluminium", (0, 0, h + .055), (.74, .38, .08), .01, seg=1); z = h + .095
        for s in (-1, 1):
            with m.at(s * .19, 0, z): m.lathe("metal_dark", [(0, .004), (.045, .004), (.048, .016), (.030, .022), (0, .022)], 18); m.lathe("gas_flame", [(.044, .016), (.060, .034), (.052, .040)], 18, 1); [m.beam("metal_dark", (.05 * math.cos(a), .05 * math.sin(a), .012), (.13 * math.cos(a), .13 * math.sin(a), .046), .008, .014) for a in (.785, 2.356, 3.927, 5.498)]
            with m.at(s * .19, -.192, h + .055, 0, 90): m.lathe("plastic_black", [(0, 0), (.022, 0), (.020, .018), (0, .020)], 14, 1)
        with m.at(.19, 0, z + .035):  # wok
            m.lathe("wok_iron", [(0, 0), (.07, .008), (.15, .045), (.215, .105), (.222, .108), (.214, .112), (.148, .052), (.07, .016), (0, .010)], 32); m.lathe("frying_oil", [(.185, .080), (.09, .081), (0, .081)], 28)
            for i, (px_, py, t) in enumerate(((-.03, -.06, 12), (.02, .01, 170), (-.02, .075, 24))):
                with m.at(px_, py, .066, t): catfish_body(m, "lele_fried", .22, .015)
            for s in (-1, 1): m.tube("wok_iron", [(s * .212, -.045, .104), (s * .262, -.035, .122), (s * .262, .035, .122), (s * .212, .045, .104)], .007, 8, 1)
            m.tube("metal", [(.10, .05, .088), (.20, .16, .20), (.27, .24, .30)], .005, 6, 1)
        with m.at(-.19, 0, z + .046): m.lathe("pot_steel", [(0, 0), (.145, 0), (.150, .008), (.150, .20), (.156, .204), (.150, .208), (.142, .206)], 30); m.lathe("pot_steel", [(.150, .206), (.142, .222), (.07, .240), (0, .244)], 30); m.lathe("plastic_black", [(0, .240), (.012, .244), (.018, .262), (0, .268)], 12, 1); [m.tube("pot_steel", [(s * .148, -.035, .16), (s * .182, -.03, .165), (s * .182, .03, .165), (s * .148, .035, .16)], .005, 6, 1) for s in (-1, 1)]
        light(m, gas_cylinder, 1, x=.62, y=.12, z=0, turn=-20); m.tube("plastic_red", [(.62, .09, .275), (.55, .02, .30), (.46, .06, .46), (.36, .10, h + .05)], .006, 6, 1)
def bucket(m, x, y, mat, water=True, r=.155, h=.27):
    with m.at(x, y):
        m.lathe(mat, [(0, .006), (r * .74, 0), (r * .77, .01), (r * .97, h - .03), (r * 1.05, h - .03), (r * 1.05, h - .008), (r, h), (r * .97, h - .006), (r * .75, .014), (0, .012)], 28); m.tube("metal", [(r * 1.04 * math.cos(a), -.03 - .10 * math.sin(a), h - .02 + .035 * math.sin(a)) for a in np.linspace(0, np.pi, 13)], .003, 5, 1)
        if water: m.lathe("water_blue", [(r * .90, h * .72), (r * .4, h * .72), (0, h * .72)], 24)
def hanging_bulb(m, x, y, top, z):
    m.tube("metal_dark", [(x, y, top), (x, y, z + .05)], .004, 5, 1)
    with m.at(x, y, z): m.lathe("bulb", [(0, -.062), (.018, -.057), (.032, -.036), (.034, -.018), (.024, .006), (.014, .022)], 18); m.lathe("plastic_black", [(.015, .020), (.017, .022), (.017, .050), (.008, .058), (0, .058)], 14)
def neon_tube(m, x, y, z, L=1.1): m.box("enamel_white", (x, y, z + .022), (L + .06, .045, .022)); m.tube("neon", [(x - L / 2, y, z - .008), (x + L / 2, y, z - .008)], .014, 10); [m.box("enamel_white", (x + s * (L / 2 + .012), y, z), (.022, .034, .045), 1) for s in (-1, 1)]

# ---------- The tent ----------
W, D, EAVE, RIDGE, OUT = 5.6, 3.2, 2.20, 2.93, .16
LAMPS = ((-1.55, -.35, 2.05), (.05, -.35, 2.05), (1.75, .15, 2.02)); NEON = (.75, 1.02, 2.02)
def roof(m):
    """Tarpaulin over the ridge pole; it sags between the poles and flutters along the eaves."""
    a, b = W / 2 + .30, D / 2; e = b + OUT; slope = (RIDGE - EAVE) / b
    for s in (-1, 1):
        def f(u, v, s=s):
            x = (u - .5) * 2 * a; q = (1 - v) * e; k = np.sin(np.pi * np.clip(q / b, 0, 1)); hang = np.sin(np.pi * np.clip((x + W / 2) / (W / 2), 0, 2)) ** 2; z = RIDGE + .056 - slope * q - .115 * hang * k - np.clip(q - b, 0, 1) * (.18 + .10 * np.sin(x * 4.1 + s)) - .030 * hang * np.clip(q / b, 0, 1) ** 3; z = z + .010 * np.sin(x * 6.3 + q * 5 + s) * k * hang + .006 * np.sin(x * 15 - q * 3) * k * hang; return x * -s, s * q, z
        skin(m, "tarp_pecel", f, (52, 24, 8)[m.level], (16, 8, 3)[m.level], lambda u, v: (u, v), "tarp_pecel", .004)
    m.tube("tarp_pecel", [(-a, 0, RIDGE + .045), (0, 0, RIDGE + .040), (a, 0, RIDGE + .045)], .030, 8)
def poles(m):
    for x in (-W / 2, 0, W / 2):
        for y in (-D / 2, D / 2): m.tube("bamboo", [(x, y, 0), (x + .008, y, 1.1), (x, y, EAVE - .035)], [.034, .032, .029], 12); [m.tube("bamboo", [(x + .004, y, z), (x + .004, y, z + .016)], .037, 12, 2) for z in np.arange(.32, EAVE, .36)]
    for x in (-W / 2, W / 2): m.tube("bamboo", [(x, 0, 0), (x - .008, 0, 1.4), (x, 0, RIDGE)], [.036, .034, .030], 12); [m.tube("bamboo", [(x, 0, z), (x, 0, z + .016)], .039, 12, 2) for z in np.arange(.4, RIDGE, .38)]
    for y, z, r in ((-D / 2, EAVE - .06, .027), (D / 2, EAVE - .06, .027), (0, RIDGE, .031)): m.tube("bamboo", [(-W / 2 - .22, y, z), (0, y, z - .012), (W / 2 + .22, y, z)], r, 12)
    for x in (-W / 2, 0, W / 2):
        for s in (-1, 1): m.tube("bamboo", [(x, s * (D / 2 + .06), EAVE - .045), (x, 0, RIDGE - .03)], .022, 10); m.tube("rope_blue", [(x + .036 * math.cos(a), s * D / 2 + .036 * math.sin(a), EAVE - .08 + .012 * a / 6.28) for a in np.linspace(0, 18.8, 25)], .005, 5, 1)
def ropes(m):
    """Guy lines from the corners to pegs in the ground."""
    for x in (-1, 1):
        for y in (-1, 1): p, q = np.array((x * W / 2, y * D / 2, EAVE - .07)), np.array((x * (W / 2 + .75), y * (D / 2 + .55), .06)); m.tube("rope_blue", [p, (p + q) / 2 - (0, 0, .05), q], .0055, 6); m.tube("metal_dark", [q + (x * .03, y * .02, .06), q - (x * .02, y * .015, .06)], .010, 6)
def pecel_lele_tent(m):
    named(m, "roof", roof); named(m, "poles", poles); named(m, "guy_ropes", ropes)
    with m.at(-.42, -D / 2 - .055, EAVE - .19): named(m, "banner_front", cloth, "front", *BANNER)
    with m.at(-W / 2 - .06, -.28, EAVE - .19, turn=-90): named(m, "banner_left", cloth, "side", *SHORT, seed=1.7)
    with m.at(-1.35, D / 2 + .06, EAVE - .19, turn=180): named(m, "banner_back", cloth, "side", *SHORT, seed=3.1)
    h = .743; named(m, "table_long", cloth_table, -.45, -.72, 3.5, .66); named(m, "table_small", cloth_table, -1.75, .72, 1.5, .62); named(m, "counter", cloth_table, .75, 1.02, 2.05, .74, drop=.30)
    seats = [(-1.85, -1.27), (-1.05, -1.24), (-.25, -1.28), (.60, -1.25), (-1.75, -.17), (-.70, -.15), (.15, -.19), (.95, -.14), (-2.15, .17 + 1.04), (-1.40, 1.24)]
    for i, (x, y) in enumerate(seats): named(m, f"stool_{i + 1}", stool, x, y, (i * 37) % 90 - 45, "plastic_blue" if i % 3 else "plastic_red")
    named(m, "stool_11", stool, 1.62, -.72, 12, "plastic_red")
    for i, (x, y, t, fish) in enumerate(((.62, -.86, 10, True), (-.95, -.58, 200, True), (-1.95, .60, -30, False))): named(m, "served_food", served, x, y, h, t, fish); named(m, "served_food", rice_plate, x - .25, y + .03, h); named(m, "served_food", tea_glass, x + .20, y + .06, h)
    named(m, "table_things", table_things, -.15, -.70, h); named(m, "table_things", table_things, -1.45, .74, h); named(m, "cracker_jar", cracker_jar, -.52, -.72, h)
    with m.at(.20, 1.06, h): named(m, "display_case", display_case)
    named(m, "vegetables", vegetables, .93, .86, h); named(m, "rice_basket", rice_basket, .86, 1.22, h); named(m, "mortar", mortar, 1.32, .83, h); named(m, "plates", plates, 1.22, 1.18, h); named(m, "sauces", bottle, "soy_black", 1.50, 1.18, h); named(m, "sauces", bottle, "vinegar", 1.58, 1.20, h, cap="rim_blue"); named(m, "sauces", jar, "jar_orange", 1.58, 1.03, h)
    named(m, "stove", stove, 2.28, .98); named(m, "buckets", bucket, 2.52, .28, "plastic_blue"); named(m, "buckets", bucket, 2.15, .30, "plastic_red", True, .14, .24)
    for i, (x, y, z) in enumerate(LAMPS): named(m, "lamps", hanging_bulb, x, y, RIDGE - .06 - abs(y) * .45, z)
    named(m, "lamps", neon_tube, *NEON); [named(m, "lamps", lambda q, x: q.tube("metal_dark", [(x, NEON[1], NEON[2] + .03), (x, NEON[1], RIDGE - .10 - NEON[1] * .45)], .003, 4, 1), NEON[0] + s * .45) for s in (-1, 1)]; named(m, "cracker_bags", crackers, 1.98, D / 2 - .06, EAVE - .04)
def night_photo(folder, index, direction, lamps, target=(0, 0, 1.15), spacing=9.5):
    """The same stall after dark, lit by its own lamps."""
    sc = bpy.context.scene; bpy.data.objects["_sun"].data.energy = .05; bpy.data.objects["_sun"].data.color = (.55, .7, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .035; sc.view_settings.exposure = .9
    for (x, y, z), power, colour in lamps: L = bpy.data.lights.new("_lamp", "POINT"); L.energy = power; L.color = colour; L.shadow_soft_size = .05; o = bpy.data.objects.new("_lamp", L); o.location = (x, y, z); sc.collection.objects.link(o)
    L = bpy.data.lights.new("_street", "AREA"); L.energy = 420; L.size = 1.2; L.color = (1, .80, .56); o = bpy.data.objects.new("_street", L); o.location = (-3.5, -8, 5.2); o.rotation_euler = (Vector((-.4, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    photo(sc.camera, f"{folder}/preview_{index}.png", direction, target, spacing)
