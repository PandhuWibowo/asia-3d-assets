"""Step 1: the pictures in the unrolled skin of the van, x = s along the outline, y = height. All are drawn, nothing is a photo.
blender -b --factory-startup -P maps.py -- work"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *
W, H_ = 2048, 384
def helpers(b): return (lambda s: s / b.S * W), (lambda z: z / b.height * H_)
def both(b): return ((b.left(-b.length / 2), 1, b.left), (b.right(-b.length / 2), -1, b.right))
def livery(b):
    X, Y = helpers(b); c = SharpCanvas(W, H_, "#1f7f63"); c.rect(0, Y(1.02), W, Y(1.30), "#f2c230"); c.rect(0, Y(.97), W, Y(1.0), "#f3ead2"); c.rect(0, Y(1.318), W, Y(1.330), "#155c47")
    for front, d, side in both(b):
        c.text("ANGKOT 07", X(front + d * 5.05), Y(1.16), 24, "#1b2a26", .03); c.text("PASAR - TERMINAL", X(front + d * (1.52 if d > 0 else 3.02)), Y(1.19), 9.6 if d > 0 else 17, "#1b2a26", .02)
        for i, t in enumerate(("JBB 2100 KG", "ORANG 10")): c.text(t, X(front + d * (4.22 if d > 0 else 3.2)), Y(.80 - i * .075), 5.4, "#e9e4d2", .02)
    c.text("07", X(b.S / 2), Y(1.16), 30, "#1b2a26", .03)
    for u in (.62, b.S - .62): c.text("07" if u < 1 else "PASAR", X(u), Y(1.16), 20 if u < 1 else 15, "#1b2a26", .03)
    return c.done().astype(np.float32)
def door_path(b, side):
    """Seam of a front door: down the front, over the wheel arch, along the sill, and up again."""
    r = b.R + .085 + .055; y = b.axles[0]; t0 = math.asin((1.0 - b.R) / r); arc = [(y - r * math.cos(t), b.R + r * math.sin(t)) for t in np.linspace(t0, np.pi, 40)]; return [(side(p), z) for p, z in [(-2.72, 1.66), (-2.72, 1.03), (-2.70, 1.0), (y - r * math.cos(t0) - .02, 1.0)] + arc + [(y + r, .43), (y + r + .02, .41), (-1.02, .41), (-.985, .44), (-.985, 1.62)]]
def lines(b):
    """red = seams, green = rivets, blue = scratches"""
    X, Y = helpers(b); c = SharpCanvas(W, H_, "#000000"); r = np.random.default_rng(5)
    for front, d, side in both(b):
        for i in range(46):
            y, z = r.uniform(-2.6, 2.8), min(r.gamma(5, .14) + .35, 1.5); l = r.gamma(1.6, .16); k = r.normal(0, .05); n = 5; q = [(X(side(y + l * t)), Y(z + k * l * t + r.normal(0, .003))) for t in np.linspace(0, 1, n)]; c.line(q, r.choice([.18, .22, .34]), "#0000ff" if r.random() < .5 else "#000088")
        c.line([(X(s), Y(z)) for s, z in door_path(b, side)], 1.15, "#ff0000")
        if d < 0: c.line([(X(side(.75)), Y(.40)), (X(side(.75)), Y(1.62))], 1.0, "#ff0000")
        f = [(X(side(y)), Y(z)) for y, z in ((2.62, .74), (2.62, .95), (2.86, .95), (2.86, .74), (2.62, .74))]; d < 0 and c.line(f, .9, "#ff0000")
        for y in np.arange(-.86, 1.25, .11): c.oval(X(side(y)), Y(b.sill + .055), .9, .9, "#00ff00") if d < 0 or abs(y - .05) > .74 else None
        for y in np.arange(2.60, 2.95, .11): c.oval(X(side(y)), Y(b.sill + .055), .9, .9, "#00ff00")
    for q in ([(0, .60), (1.10, .60)], [(1.10, .60), (1.10, 2.62)], [(b.S - 1.10, .60), (b.S, .60)], [(b.S - 1.10, .60), (b.S - 1.10, 2.62)]): c.line([(X(s), Y(z)) for s, z in q], 1.1, "#ff0000")
    for u in np.arange(-1.35, 1.36, .30): c.oval(X(b.mid + u), Y(1.44), .8, .8, "#00ff00")
    return c.done().astype(np.float32)
def fast_blur(a, n, axis):
    """Box blur with a running sum."""
    p = [(0, 0), (0, 0)]; p[axis] = (n // 2 + 1, n - n // 2 - 1); c = np.cumsum(np.pad(a, p, "edge"), axis=axis, dtype=np.float64); s0, s1 = [slice(None)] * 2, [slice(None)] * 2; s0[axis] = slice(n, None); s1[axis] = slice(0, -n); return ((c[tuple(s0)] - c[tuple(s1)]) / n).astype(np.float32)
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def px(n): return max(1, round(n * SHARP / 4) // 2 * 2 + 1)  # widths were chosen at SHARP = 4
def relief(b):
    """(height in metres, seams, streaks, scratches), and (rust-prone, wiped glass, rivets, near the wheels)"""
    L = lines(b); h, w = L.shape[:2]; gap, rivet, scratch = L[..., 0], L[..., 1], L[..., 2]; k = b.scale; s = (np.arange(w) + .5) / w * b.S; z = (np.arange(h) + .5) / h * b.height; r = np.random.default_rng(8)
    crease = .0035 * (smooth(z, 1.405, 1.425) - smooth(z, 1.385, 1.40) * 0) * (1 - smooth(z, 1.50, 1.62)) + .0030 * (smooth(z, .720, .742) - smooth(z, .800, .822)) * 1
    H = np.repeat(crease[:, None].astype(np.float32), w, 1); front = np.abs(s - b.mid) < b.width / 2 - b.corner + .25; H[:, front] *= .0; H = fast_blur(H, px(25), 1); g = fast_blur(fast_blur(gap, px(3), 0), px(3), 1); soft = fast_blur(fast_blur(gap, px(13), 0), px(13), 1); H -= g * .0032 + soft * .0006
    H += np.sqrt(np.clip(fast_blur(fast_blur(rivet, px(5), 0), px(5), 1), 0, 1)) * .0011; H -= scratch * .00010
    # drops run down from the seams, the window seals, the lamps, and the rivets, and fade on the way
    per = lambda n, seed: np.interp(np.arange(w), np.linspace(0, w, n), np.random.default_rng(seed).random(n)).astype(np.float32); col = np.clip((per(1400, 1) * .55 + per(3600, 2) * .45 - .50) * 4.2, 0, 1) * np.clip(per(90, 3) * 1.7 - .35, 0, 1); src = np.clip(gap * .55 + rivet * .8, 0, 1); belt = np.array([b.zone(q)[1] if b.zone(q)[0] != "door" else -1 for q in np.clip(s, 1e-6, b.S - 1e-6)]); row = (belt / b.height * h).astype(int); ok = row > 0; src[row[ok], np.where(ok)[0]] = 1
    corners = [v for s0, s1, *_ in b.panes() for v in (s0 % b.S, s1 % b.S)]; near = np.max([np.exp(-((s - q) / .035) ** 2) for q in corners], 0).astype(np.float32); col = np.clip(col + near * (.35 + .65 * per(2400, 6)), 0, 1)
    run = np.zeros((h, w), np.float32); keep = (.9915 + .0065 * per(700, 4)) ** (4 / SHARP); now = np.zeros(w, np.float32)
    for i in range(h - 1, -1, -1): now = np.maximum(now * keep, src[i] * col); run[i] = now
    run = fast_blur(run, px(3), 1)
    y_of = np.interp(s, b.q, b.P[:, 1]); side = np.abs(np.interp(s, b.q, b.P[:, 0])) > b.width / 2 - .05; ring = np.zeros((h, w), np.float32); wet = np.zeros((h, w), np.float32)
    for y in b.axles: d = np.hypot((y_of[None] - y), (z[:, None] - b.R)); ring = np.maximum(ring, side * np.exp(-np.clip(d - (b.R + .085), 0, 9) / .045)); wet = np.maximum(wet, side * np.exp(-np.clip(d - (b.R + .085), 0, 9) / .30))
    low = b.low(s); prone = np.maximum(ring, np.exp(-np.clip(z[:, None] - low[None], 0, 9) / .05)); prone = np.maximum(prone, fast_blur(fast_blur(gap, px(21), 0), px(21), 1) * 1.6); prone = np.clip(prone, 0, 1).astype(np.float32)
    # the two wipers have cleaned a fan each
    wiped = np.zeros((h, w), np.float32); Z = z[:, None]
    for e in (-1, 1): du, dz = s[None] - (b.mid + e * .55), Z - (b.front[0] + .02); q = np.hypot(du, dz); a = np.degrees(np.arctan2(dz, du)); wiped = np.maximum(wiped, smooth(q, .13, .16) * (1 - smooth(q, 1.05, 1.08)) * smooth(a, 74, 78) * (1 - smooth(a, 172, 175)) * (.86 + .14 * np.sin(q * 160 + np.sin(q * 37) * 2)))
    return np.dstack([H, gap, run, scratch]).astype(np.float32), np.dstack([prone, wiped, rivet, wet]).astype(np.float32)
def stickers(b):
    """Stickers on the glass; black = no sticker."""
    X, Y = helpers(b); c = SharpCanvas(W, H_, "#000000")
    for u in (0, b.S): c.text("DOA IBU", X(u), Y(2.24), 27, "#f3efe2", .03, outline="#b3261d", edge=.05)
    c.text("07", X(b.mid + 1.02), Y(1.74), 16, "#f3efe2", .03); c.oval(X(b.mid - 1.10), Y(1.70), 5.2, 5.2, "#2c61a5"); c.oval(X(b.mid - 1.10), Y(1.70), 4.0, 4.0, "#e9e4d2"); c.rect(X(b.mid - 1.02), Y(1.66), X(b.mid - .90), Y(1.75), "#e2b53a"); c.small_print(X(b.mid - 1.01), Y(1.725), 10, 1, "#403a2c"); return c.done().astype(np.float32)
def sidewall():
    """Letters and ribs on the tyre: x = once around, y = from the bead to the shoulder."""
    c = SharpCanvas(1536, 64, "#000000")
    for i in range(2): o = i * 768; c.text("185 R14C  102/100R", o + 190, 32, 33, "#ffffff", .03); c.text("RADIAL  TUBELESS", o + 580, 32, 24, "#ffffff", .03)
    return c.done().astype(np.float32)[..., :1]
def exr(name, a, folder):
    """Float picture on disk, so that Blender keeps it when the file is saved."""
    h, w = a.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :a.shape[2]] = a; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(q.ravel()); im.filepath_raw = f"{folder}/{name}.exr"; im.file_format = "OPEN_EXR"; im.save(); return im

if __name__ == "__main__":
    OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True); b, extra, info = load_design(); A, B = relief(b); exr("hero_relief", A, OUT); exr("hero_wear", B[::2, ::2], OUT); del A, B; exr("hero_tyre", sidewall(), OUT)
    def png(name, a): h, w = a.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :3] = a; im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(q.ravel()); im.filepath_raw = f"{OUT}/{name}.png"; im.file_format = "PNG"; im.save()
    png("hero_livery", livery(b)); png("hero_stickers", stickers(b)); png("hero_bus_plate", plate_art().done()); png("hero_bus_sign", FOLIAGE["bus_sign"][0]()); print("HERO source pictures", W * SHARP, "x", H_ * SHARP)
