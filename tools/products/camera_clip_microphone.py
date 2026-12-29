"""Clip microphone for the pocket camera REKALA Saku, of the same invented brand: REKALA Bisik ("whisper"). Behind a smoked window lie its board and its battery; the grille is woven from steel wire. A muff of fur against the wind lies next to it.
Nodes: microphone > clip, which opens around its own pin (X axis), and muff.
    blender -b -P tools/products/camera_clip_microphone.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_clip_microphone"
MATERIALS.update(smoke_clear=("#1a1f24", 0, .06, dict(alpha=.26)), board_teal=("#0c3336", .1, .42, {}), trace_teal=("#23696a", .4, .4, {}), chip_black=("#15171a", 0, .5, {}), part_tan=("#a8845c", 0, .5, {}), pouch_silver=("#b4b8bc", .85, .34, {}), tape_amber=("#c07a1c", 0, .35, {}), wire_steel=("#a5a49c", 1, .3, {}), **{f"fur_{i}": (c, 0, .95, {}) for i, c in enumerate(("#2a2c2f", "#45484b", "#676a6d", "#8e9193", "#b8babb"))})
WIDE_, TALL, DEEP_ = 27., 43., 5.5                       # width, height, and half the depth of the microphone
WINDOW = (20.6, 23.4, 27.0)                              # the middle of the window above the ground, its width, its height
CLIP = (-8.9, 31.5)                                      # the pin of the clip: (s, z)
MUFF = (5., 33., 13.2)                                   # the middle of the ball of fur
def outline_(w, h, c, less=0.): w, h, k = w / 2 - less, h / 2 - less, c - less * .586; return mm([(-w + k, -h), (w - k, -h), (w, -h + k), (w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k)])
def mesh(w, h, cell=.72):
    """Woven wire in the frame of a small flat part."""
    N, R = int(w / cell), int(h / cell)
    if LEVEL[0] > 1: return plate(rect(w, h, .1), -.0001, 0, "wire_steel", 0)
    put = lambda u, v, k: np.stack([(u / N - .5) * w, k * .26 - .2, (v / R - .5) * h], -1) * .001; P = bamboo(N, R, put); return Piece(P if np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1].sum() > 0 else P[:, ::-1], "wire_steel", smooth=70)
def body():
    fine = LEVEL[0] < 2; m = TALL / 2; full = slab(poly(outline_(WIDE_, TALL, 5.2), .0012), -.001 * DEEP_, .001 * DEEP_, .0015, "s").to(mm(0, 0, m)); f = full
    if fine:
        f = cut(.0003, f, slab(box_(WINDOW[1], WINDOW[2], 2.6), -.0051, .02).to(mm(DEEP_, 0, WINDOW[0]), *FRONT)); f = cut(.0004, f, slab(slot(17.4, 3.5), -.0011, .02).to(mm(DEEP_, 0, 38.4), *FRONT), slab(slot(15.2, 4.2), -.0011, .02).to(mm(0, 0, TALL), *TOP), slab(slot(12.6, 2.9), -.0007, .02).to(mm(DEEP_, 0, 3.8), *FRONT))
        f = cut(.0003, f, slab(slot(3.0, 7.4), -.0007, .02).to(mm(0, WIDE_ / 2, 25), *RIGHT), slab(slot(3.0, 4.6), -.0007, .02).to(mm(0, WIDE_ / 2, 16), *RIGHT)); f = join(.0008, f, *(block(mm(-7.0, x, CLIP[1]), mm(3.2, .85, 2.9), .0007) for x in (-4.6, 4.6)))
    out = [solid_(f, .00036, "anodized_graphite", 34000), on(plate(rect(WINDOW[1] - .3, WINDOW[2] - .3, 2.45), -.0009, .00005, "smoke_clear", .0003), FRONT, DEEP_, 0, WINDOW[0])]
    out += [on(mark(7.4), FRONT, DEEP_ + .05, 0, 25.4), on(mesh(17., 3.1), FRONT, DEEP_ - .7, 0, 38.4), on(mesh(14.8, 3.8), TOP, 0, 0, TALL - .7)]
    if fine:
        out += [on(letters("Bisik", 2.9, track=1.04), FRONT, DEEP_ + .05, .2, 13.0), on(plate(pill(12.2, 2.5), -.0009, -.0004, "plastic_black", .00005), FRONT, DEEP_, 0, 3.8), *(on(lathe([(.72, -.5), (.72, -.1), (.55, .12), (0, .16)], "gold_contact", 18, .05), FRONT, DEEP_, x, 3.8) for x in (-4.2, -1.4, 1.4, 4.2))]
        out += [on(loft(pill(2.6, h), [(0, -.6), (0, .3), (.12, .5), (.4, .58)], "button_dark"), RIGHT, 0, WIDE_ / 2, z) for h, z in ((7., 25), (4.2, 16))]; out += [on(plate(pill(.9, .9), 0, .0001, "ring_teal", 0), RIGHT, 0, WIDE_ / 2 + .58, 25), on(letters("REKALA", 1.5, track=1.3, thick=.1), BACK, -DEEP_, 0, 38.4)]
        out += [board(), on(lathe([(1.55, -5.6), (1.55, 5.6)], "steel_bright", 24, .1), RIGHT, CLIP[0], 0, CLIP[1]), on(lathe([(0, 5.6), (1.55, 5.6), (1.55, 5.5)], "steel_bright", 24, 0), RIGHT, CLIP[0], 0, CLIP[1]), on(lathe([(0, 5.6), (1.55, 5.6), (1.55, 5.5)], "steel_bright", 24, 0), LEFT, CLIP[0], 0, CLIP[1])]
    return bag(*out)
def trace(points, w, mat="trace_teal", up=.03):
    """A flat line of copper on the board."""
    Q = mm(points); T = unit(np.gradient(Q, axis=0)); n = np.c_[-T[:, 1], T[:, 0]] * w * .0005; g = np.stack([Q + n, Q - n], 1); g = np.insert(g, 1, up * .001, axis=2); P = quads(g)[0]; return Piece(P if np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0])[1] > 0 else P[:, ::-1], mat)
def board():
    """What one sees through the window: the board with its chips, the aerial, and the battery on its amber tape. Drawn flat; x = 0 is the top of the board."""
    w, h = WINDOW[1] / 2, WINDOW[2] / 2; r = np.random.default_rng(5); chip = lambda a, b, c, d, t, mat="chip_black", e=.12: plate(rect(c, d, .18, (a, b)), 0, t * .001, mat, e * .001); out = [plate(rect(WINDOW[1] - .2, WINDOW[2] - .2, 2.4), -.0004, 0, "board_teal", 0)]
    for i in range(9): x = -7.4 + i * .75; out.append(trace([(x, 11.8), (x, 7.6 - i * .35), (x + 2.1, 5.5 - i * .35), (x + 2.1, 2.4)], .28))
    for i in range(7): z = 3.4 + i * 1.1; out.append(trace([(3.6, z), (6.2, z), (7.4 + i * .1, z + 1.0), (10.6, z + 1.0)], .26))
    zig = [(-10.7 + (1.7 if k in (1, 2) else 0), 11.6 - 1.25 * i - (.62 if k > 1 else 0)) for i in range(9) for k in range(4)]; out.append(trace(zig, .34, "gold_contact", .05))
    out += [chip(.4, 6.2, 6.6, 6.6, 1.0), on_flat(letters("RK-7", 1.0, "pouch_silver", thick=.03), .4, 1.0, 6.7), on_flat(letters("0126", .8, "pouch_silver", thick=.03), .4, 1.0, 5.1), chip(7.6, 10.4, 4.2, 2.6, .9), chip(8.6, 6.6, 1.8, 3.4, .8, "pouch_silver", .2), chip(-6.6, 1.2, 2.4, 2.4, 1.2, "chip_black", .3), chip(6.6, 1.1, 5.0, 1.7, 1.1, "plastic_black")]
    for _ in range(18):
        x, z = r.uniform(-8.2, 10.6), r.choice([.2, 1.4, 2.4, 10.9, 12.0]); turned_ = r.random() < .4; a, b = (.5, .95) if turned_ else (.95, .5)
        if abs(x - 6.6) < 3.4 and z < 2.6 or abs(x + 6.6) < 2. and z < 2.8 or abs(x - 7.6) < 2.9 and z > 8: continue
        out += [chip(x, z, a, b, .5, "part_tan", .04), *(chip(x + (0 if turned_ else s * .4), z + (s * .4 if turned_ else 0), .5 if turned_ else .2, .2 if turned_ else .5, .53, "steel_bright", .02) for s in (-1, 1))]
    out += [plate(rect(20.6, 11.4, 1.6, (.2, -6.9)), 0, .0033, "pouch_silver", .0011), plate(rect(20.8, 1.9, .1, (.2, -2.2)), .0004, .0029, "tape_amber", .0004), plate(rect(3.4, 2.6, .3, (-6.0, -.6)), .0003, .0006, "tape_amber", .0001), plate(rect(13.6, 5.4, .5, (.2, -7.6)), .0033, .00336, "plastic_black", 0)]
    out.append(on_flat(lathe([(.62, 0), (.62, .5), (.4, .72), (0, .8)], "led_teal", 20, .05), -8.6, 0, -.2)); return on(bag(*out), FRONT, DEEP_ - 5.0, 0, WINDOW[0])
def clip():
    """A springy clip with a woven rubber pad outside and teeth inside. It turns around the pin."""
    fine = LEVEL[0] < 2; s, z = CLIP; blade = slab(box_(8.0, 34.5, 2.4, (0, -13.2)).join(box_(13., 9., 2.4, (0, -26.)), .004), -.0008, .0008, .0006, "s"); f = join(.0007, blade.to(mm(s - 1.5, 0, z)), rod(mm(s, -3.55, z), mm(s, 3.55, z), .0026, edge=.0003), *(rod(mm(s + .1, -5.2, z - 23.4 - i * 2.2), mm(s + .1, 5.2, z - 23.4 - i * 2.2), .0011, edge=.0004) for i in range(3) if fine))
    out = [solid_(f, .00036, "anodized_graphite", 13000), on(lathe([(3.7, 0), (3.7, .8), (3.2, 1.2), (0, 1.3)], "pouch_silver", 36, .1), FRONT, s - .8, 0, z - 25.6)]
    if fine: N, R = 3, 8; P = bamboo(N, R, lambda u, v, h: np.stack([(u / N - .5) * 6.2, h * .44 + .02, (v / R - .5) * 16.5], -1) * .001); out += [on(Piece(P if np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1].sum() > 0 else P[:, ::-1], "grip_rubber", smooth=70), BACK, s - 2.3, 0, z - 11.4), on(mark(5.6), BACK, s - 2.3, 0, z - 26.)]
    return bag(*out)
def muff(seed=4):
    """A ball of fur, grey with light tips. The hairs lean together in locks; every one is a thin bent cone. Where the ball touches the ground they lie down.
    Between the locks a short dark undercoat hides the ball itself."""
    r = np.random.default_rng(seed); n = pick(9500, 2700, 420, 120); m = np.array(MUFF); down = np.array((0, 0, -1.))
    def all_round(n, loose): k = np.arange(n) + .5; a = np.arccos(1 - 2 * k / n); b = np.pi * (1 + 5 ** .5) * k; return unit(np.stack([np.cos(b) * np.sin(a), np.sin(b) * np.sin(a), np.cos(a)], 1) + r.normal(0, loose, (n, 3)))
    d = all_round(n, .03); C = all_round(pick(170, 150, 80, 40), .055); lean = unit(C + unit(np.cross(C, r.normal(0, 1, C.shape))) * r.uniform(.1, .55, len(C))[:, None]) * r.uniform(12.6, 15.4, len(C))[:, None]; near = (d @ C.T + r.normal(0, .025, (n, len(C)))).argmax(1)
    root = m + d * 9.6; end = m + unit(d + r.normal(0, .22, (n, 3))) * r.uniform(11.8, 15.2, n)[:, None]; end = end + (m + lean[near] - end) * r.uniform(.30, .85, n)[:, None] + down * .5; bend = root + (end - root) * .45 + d * r.uniform(.6, 1.9, n)[:, None] + r.normal(0, .35, (n, 3)); at = lambda t: root * (1 - t) ** 2 + bend * 2 * t * (1 - t) + end * t * t
    way = unit(end - root); side = unit(np.cross(way, r.normal(0, 1, (n, 3)))); other = np.cross(way, side); wide = pick(.075, .145, .42, .8) * r.uniform(.7, 1.3, n); f = np.arange(3) * 2 * np.pi / 3; steps = pick(((0, 1.), (.4, 1.1), (.72, .8)), ((0, 1.1), (.62, 1.)), ((0, 1.2),), ((0, 1.2),))
    rows = [at(t)[:, None] + (side[:, None] * np.cos(f)[None, :, None] + other[:, None] * np.sin(f)[None, :, None]) * (wide * w)[:, None, None] for t, w in steps]; T, M = [], []; tone = np.array([number(f"fur_{i}") for i in range(5)]); own = r.choice(4, n, p=(.16, .28, .34, .22))
    for i, (p, q) in enumerate(zip(rows, rows[1:])): T += [np.stack([p[:, j], p[:, (j + 1) % 3], q[:, (j + 1) % 3]], 1) for j in range(3)] + [np.stack([p[:, j], q[:, (j + 1) % 3], q[:, j]], 1) for j in range(3)]; M += [tone[np.maximum(own - (len(rows) - 2 - i), 0)]] * 6
    T += [np.stack([rows[-1][:, j], rows[-1][:, (j + 1) % 3], end], 1) for j in range(3)]; M += [tone[own + 1]] * 3; P = np.stack(T, 1); P[..., 2] = np.maximum(P[..., 2], .10 + .1 * (P[..., 0] % 1)); g = unit(P - m); N = unit(g * .85 + unit(np.cross(P[:, :, 1] - P[:, :, 0], P[:, :, 2] - P[:, :, 0]) + 1e-12)[:, :, None] * .4)
    q = Piece(P.reshape(-1, 3, 3) * .001, "fur_0", N=N.reshape(-1, 3, 3)); q.M = np.stack(M, 1).ravel(); under = []
    if LEVEL[0] < 2:
        n = pick(7000, 1500, 0, 0); d = all_round(n, .05); way = unit(d + r.normal(0, .55, (n, 3))); side = unit(np.cross(way, r.normal(0, 1, (n, 3)))); other = np.cross(way, side); foot = m + d * 10.1; w = (pick(.10, .20, 0, 0) * r.uniform(.7, 1.3, n))[:, None]; ring = [foot + (side * math.cos(x) + other * math.sin(x)) * w for x in f]; tip = foot + way * r.uniform(1.6, 2.7, n)[:, None]
        U = np.stack([np.stack([ring[j], ring[(j + 1) % 3], tip], 1) for j in range(3)], 1); U[..., 2] = np.maximum(U[..., 2], .10); g = unit(U - m); N = unit(g * .85 + unit(np.cross(U[:, :, 1] - U[:, :, 0], U[:, :, 2] - U[:, :, 0]) + 1e-12)[:, :, None] * .4); under = [Piece(U.reshape(-1, 3, 3) * .001, "fur_0", N=N.reshape(-1, 3, 3))]; under[0].M = np.repeat(tone[r.choice(2, n, p=(.6, .4))], 3)
    core = lathe([(10.3 * math.cos(x), 10.3 * math.sin(x)) for x in np.linspace(-np.pi / 2, np.pi / 2, 9)], "fur_0", 24, 0).move(*mm(MUFF)); return bag(q, *under, core)
def build(): return [("microphone", None, body(), (0, 0, 0)), ("clip", "microphone", clip(), (CLIP[0], 0, CLIP[1])), ("muff", None, muff(), MUFF)]
VIEWS_ = ((-24, 14), (30, 26), (152, 16), (8, 8))
if __name__ == "__main__": release(NAME, "Clip microphone with wind muff", "smoked window over the board, woven steel grille, spring clip, fur", build, VIEWS_)
