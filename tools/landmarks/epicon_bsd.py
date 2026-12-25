"""The Epicon, BSD City, the white castle that opened as Froggy Edutography: a flared body on a glass drum, corner turrets, and a lift tower."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["epicon"]; CX, CY = 6.5, 0
def body_ring(r, z, n, k=3.2):
    """Rounded square, the outline of the floating storeys."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); q = r / (abs(c) ** k + abs(s) ** k) ** (1 / k); out.append((CX + q * c, CY + q * s, z))
    return out
def turret(b, x, y, z0, z1, r, tip):
    n = b.pick(28, 16, 8); m = "castle_white"
    b.lathe(m, [(.2, z0 - 5), (r * .55, z0 - 2.6), (r, z0), (r, z1), (r * 1.32, z1 + 1.8), (r * 1.32, z1 + 2.7), (r * 1.1, z1 + 2.7)], x, y, n); b.lathe("led_blue", [(r * 1.36, z1 + 1.6), (r * 1.36, z1 + 2.05)], x, y, n, top=False)
    if b.level < 2: crown(b, m, x, y, r * 1.32, z1 + 2.7, b.pick(12, 8), .9, .35)
    b.lathe(m, [(r * .62, z1 + 2.7), (r * .62, z1 + 4), (r * .5, z1 + 4.1)], x, y, n)
    for i in range(6): t = math.pi * i / 3; b.rod(m, (x + r * .55 * math.cos(t), y + r * .55 * math.sin(t), z1 + 4), (x + r * .55 * math.cos(t), y + r * .55 * math.sin(t), z1 + 6.6), .16, b.pick(6, 4, 3))
    b.lathe("cladding_light", [(r * .95, z1 + 6.6), (r * .5, z1 + 8.6), (.06, tip)], x, y, n); b.rod("steel_white", (x, y, tip - .2), (x, y, tip + 1.2), .05, 4)
def build(b):
    n = b.pick(64, 32, 16); c = lambda r, z, sx=1: [(CX + 1 + r * sx * math.cos(2 * math.pi * i / n), CY + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    b.part = "podium"; b.rings("castle_white", [c(18.5, 0), c(18.5, 4.6)], top=False); b.face("paving_grey", *c(18.5, 4.6))
    if b.level < 2:
        for i in range(b.pick(72, 24)): t = 2 * math.pi * i / b.pick(72, 24); x, y = CX + 1 + 18.2 * math.cos(t), CY + 18.2 * math.sin(t); b.rod("castle_white", (x, y, 4.6), (x, y, 5.5), .11, 4)
    b.rings("castle_white", [c(18.0, 5.5), c(18.5, 5.5), c(18.5, 5.75), c(18.0, 5.75)], top=False)
    for i in range(b.pick(10, 5, 1)): k = b.pick(10, 5, 1); z = 4.6 * (i + 1) / k; y0 = -18.2 - (k - i) * 4.6 / k * 1.35; b.box("castle_white", 13, 19, y0, -13, 0, z)
    b.part = "glass_floor"; b.rings("glass_green", [c(13.2, 4.6), c(13.2, 13.5)], top=False)
    if b.level < 2:
        for i in range(b.pick(32, 16)): t = 2 * math.pi * i / b.pick(32, 16); x, y = CX + 1 + 13.3 * math.cos(t), CY + 13.3 * math.sin(t); b.rod("steel_white", (x, y, 4.6), (x, y, 13), .09, 4)
        for z in (7.4, 10.2): b.rings("steel_white", [c(13.25, z), c(13.4, z), c(13.4, z + .15), c(13.25, z + .15)], top=False)
    b.part = "tent"; b.rings("tent_cream", [c(17.6, 7.6), c(17.8, 7.9), c(14.6, 9.4), c(13.2, 11.2)], top=False)
    b.part = "body"; N = b.pick(96, 48, 24); m = "castle_white"; b.rings(m, [body_ring(9, 11.6, N), body_ring(12.2, 12.4, N), body_ring(13.6, 15.5, N), body_ring(13.2, 33.4, N), body_ring(13.9, 34, N), body_ring(13.9, 35, N), body_ring(13.2, 35, N)], bottom=True); b.face("roof_slab", *body_ring(13.2, 34.9, N))
    if b.level < 2:
        for i in range(b.pick(28, 14)): t = 2 * math.pi * i / b.pick(28, 14); p = body_ring(13.7, 35, 1); q = 13.55 / (abs(math.cos(t)) ** 3.2 + abs(math.sin(t)) ** 3.2) ** (1 / 3.2); x, y = CX + q * math.cos(t), CY + q * math.sin(t); b.box(m, x - .5, x + .5, y - .5, y + .5, 35, 36)
    for turn in (0, 90, 180):  # arched bays on the three open sides
        b.place(CX, CY, 0, turn); f = -13.45; a = lambda u, z, w=0: (u, f - w, z); s = b.pick(14, 8, 4); arch = lambda r, z0, z1: [(r, z0)] + [(r * math.cos(t), z1 + r * math.sin(t)) for t in np.linspace(0, math.pi, s + 1)] + [(-r, z0)]
        b.face("window_glass", *[a(u, z, .28) for u, z in arch(2.6, 22.6, 27)][::-1]); 
        big = arch(4.6, 21, 27.4); small = arch(4.2, 21, 27.4)
        for (p, q), (g, h) in zip(zip(big, big[1:]), zip(small, small[1:])): b.face("led_blue", a(*g, .32), a(*h, .32), a(*q, .32), a(*p, .32))
        b.lathe(m, [(.3, 15), (2.4, 17), (3.6, 20.6), (3.9, 21), (3.9, 22), (3.6, 22), (3.6, 21.1), (0, 21.1)], 0, f - .2, b.pick(24, 14, 8)); b.lathe("led_blue", [(3.95, 21.8), (3.95, 22)], 0, f - .2, b.pick(24, 14, 8), top=False)
        for u in (-6.6, 6.6):
            for z in (17.2, 21.4, 25.6, 29.6): b.box("window_glass", u - .55, u + .55, f - .22, f, z, z + 1.9)
            if b.level < 2: [b.rod("led_blue", a(u - 1.1, z0, .3), a(u + 1.1, z0 + 2.4, .3), .13, 4) for z0 in (13.8,)]; b.rod("led_blue", a(u * 1.22, 14.5, .1), a(u * 1.22, 33, .1), .13, 4)
        zig = [(-8.4 + i * 2.1, 14.2 if i % 2 else 16.2) for i in range(9)]  # zigzag light line under the bay
        for (u0, z0), (u1, z1) in zip(zig, zig[1:]): b.rod("led_blue", a(u0, z0, .3), a(u1, z1, .3), .11, 4)
        for z in (31.2,): b.box(m, -8.4, 8.4, f - .35, f, z, z + .5, bottom=True)
        b.place()
    b.part = "turrets"
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): turret(b, CX + sx * 11.2, CY + sy * 11.2, 19, 38.5, 2.5, 51)
    b.part = "keep"; k = b.pick(40, 22, 12); b.lathe(m, [(9.6, 34.9), (8.2, 37), (6.6, 41), (5.4, 45), (5.3, 47), (6.7, 49.4), (6.7, 51), (6.1, 51), (6.1, 50), (0, 50)], CX, CY, k); b.lathe("led_blue", [(6.8, 49.2), (6.8, 49.7)], CX, CY, k, top=False); b.lathe("led_blue", [(5.66, 44.8), (5.62, 45.2)], CX, CY, k, top=False)
    if b.level < 2: crown(b, m, CX, CY, 6.7, 51, b.pick(18, 12), 1.2, .5)
    b.lathe(m, [(4.2, 50), (4.2, 52.4), (3.2, 52.6), (0, 52.6)], CX, CY, k)
    for i in range(8): t = math.pi * i / 4; b.rod(m, (CX + 2.9 * math.cos(t), CY + 2.9 * math.sin(t), 52.6), (CX + 2.9 * math.cos(t), CY + 2.9 * math.sin(t), 57), .22, b.pick(8, 5, 3))
    b.lathe("cladding_light", [(3.9, 57), (3.6, 57.6), (1.9, 61), (.08, 66)], CX, CY, k); b.rod("steel_white", (CX, CY, 66), (CX, CY, 68), .06, 4)
    b.part = "lift_tower"; b.box(m, -18.5, -3, -4.6, 3.9, 0, 40); b.box(m, -9, -3, -3.6, 3, 40, 43.4); r = 4.4; x, y = -18.2, -.4; b.lathe(m, [(r, 0), (r, 42), (r * 1.13, 43.4), (r * 1.13, 44.6), (r * .98, 44.6), (r * .98, 43.6), (0, 43.6)], x, y, k); b.lathe("led_blue", [(r * 1.16, 43.1), (r * 1.16, 43.6)], x, y, k, top=False)
    if b.level < 2: crown(b, m, x, y, r * 1.13, 44.6, b.pick(14, 9), 1.1, .45)
    for i in range(b.pick(4, 4, 2)):  # tall window strip on the round end
        t0, t1 = math.pi - .5 + i * 1 / b.pick(4, 4, 2), math.pi - .5 + (i + .86) / b.pick(4, 4, 2); q = r + .06; b.face("glass_green", (x + q * math.cos(t0), y + q * math.sin(t0), 14), (x + q * math.cos(t1), y + q * math.sin(t1), 14), (x + q * math.cos(t1), y + q * math.sin(t1), 32), (x + q * math.cos(t0), y + q * math.sin(t0), 32))
    for i in range(9): z = 4 + i * 4; [b.box("window_glass", -11.4, -10.5, *yy, z, z + 1.7) for yy in ((-4.68, -4.6), (3.9, 3.98))]
    for y0 in (-4.75, 4.05):  # crossed light lines on the link block
        for i in range(4): z = 14 + i * 6; b.rod("led_blue", (-14.2, y0, z), (-8.4, y0, z + 6), .11, 4); b.rod("led_blue", (-8.4, y0, z), (-14.2, y0, z + 6), .11, 4)
    for u in (-14.4, -8.2): b.rod("led_blue", (u, -4.7, 12), (u, -4.7, 39.6), .13, 4)
    b.part = "forecourt"
    for sx in (-1, 1): b.box("castle_white", sx * 21 - 1.4 + 6, sx * 21 + 1.4 + 6, -22, -19.4, 0, 3.2); crown(b, m, sx * 21 + 6, -20.7, 1.5, 3.2, 6, .6, .4) if b.level < 2 else None
    if b.level < 2:
        for i in range(7): t = .5 + i * .36; X, Y = CX + 1 + 16 * math.cos(t), CY + 16 * math.sin(t); b.rod("steel_white", (X, Y, 4.6), (X, Y, 7), .04, 4); b.lathe("sign_white", [(1.5, 6.9), (0, 7.6)], X, Y, 8, smooth=False)
export_landmark(sys.argv[sys.argv.index("--") + 1], "epicon_bsd", build, dict(title="The Epicon (formerly Froggy Edutography), BSD City", style="fairy-tale castle with floating upper storeys", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((28, 12), (0, 6), (60, 30), (205, 16)), spacing=2.7)
