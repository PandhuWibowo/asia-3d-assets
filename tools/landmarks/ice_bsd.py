"""Indonesia Convention Exhibition (ICE), BSD City: ten halls under a rolling roof, a 700 m glass lobby, raking canopy struts, and flagpoles."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["ice"]; Q = P["outline"]
BLOCKS = [((112.2, 288.6), (127.5, 282.5), (122.7, 270.5), (115.4, 273.5)), ((102.7, 242.2), (112.3, 238.4), (105.5, 221.7), (96.7, 225.2)), ((83.7, 193.1), (93.4, 189.2), (86.8, 173), (78.6, 176.2)), ((65.4, 143.6), (75.6, 139.6), (68.8, 122.9), (59.6, 126.6)), ((46.2, 93.4), (56.5, 89.2), (47.7, 67.4), (41.4, 69.9)),
          ((32.3, 28.5), (38.4, 27.8), (36, 5.1), (26.7, 5.8)), ((23.8, -30.4), (31.1, -31.8), (29.4, -50.8), (19.3, -49.9)), ((16.5, -87), (22.3, -87.6), (20.6, -106.5), (11.8, -105.7)), ((8.7, -141.3), (18.1, -142.1), (16.4, -161.2), (7, -160.4)), ((3.9, -195.2), (12.3, -195.9), (10.6, -214.1), (2.3, -213.3)), ((-.9, -249), (7.2, -249.7), (5.6, -268), (-2.5, -267.3))]
ep = sorted([(y, x) for q in BLOCKS for x, y in (q[0], q[3])] + [(-316, -10.8), (312, 118)]); EAST = lambda y: float(np.interp(y, [p[0] for p in ep], [p[1] for p in ep]))
wp = []
for y in np.arange(-318, 326, 1.0):  # westernmost crossing of the outline
    xs = [a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1]) for a, c in edges(Q) if (a[1] > y) != (c[1] > y)]; wp.append((y, min(xs)))
soft = np.convolve(np.pad([p[1] for p in wp], 4, mode="edge"), np.ones(9) / 9, "valid"); WEST = lambda y: float(np.interp(y, [p[0] for p in wp], soft))
smooth = np.convolve(np.pad([p[1] for p in wp], 25, mode="edge"), np.ones(51) / 51, "valid"); INNER = lambda y: float(np.interp(y, [p[0] for p in wp], smooth)) + 15
def height(y, t):
    """Roof height: one shallow vault per hall, sinking towards the lobby canopy."""
    v = abs(math.sin(math.pi * (y + 316) / 63.2)) ** .7; k = min(1, t / .32); k = k * k * (3 - 2 * k); return 13.2 + 1.2 * v * (1 - k) + k * (3.6 + 4.2 * v) * (1 - .35 * max(0, (t - .7) / .3))
def build(b):
    ny = b.pick(200, 100, 44); nt = b.pick(14, 8, 5); Y = np.linspace(-316, 311, ny + 1); T = np.linspace(0, 1, nt + 1) ** 1.25
    pt = lambda y, t: (WEST(y) + (EAST(y) - WEST(y)) * t, y, height(y, t)); G = [[pt(float(y), float(t)) for t in T] for y in Y]
    b.part = "roof"
    for r0, r1 in zip(G, G[1:]):
        for i in range(nt): b._add("roof_sheet", [r0[i], r0[i + 1], r1[i + 1], r1[i]], [(0, 1, 2, 3)], True)
        a, c = r0[0], r1[0]; b.face("paint_white", c, a, (a[0] + .4, a[1], a[2] - 1), (c[0] + .4, c[1], c[2] - 1)); u, v = INNER(a[1]) + 1, INNER(c[1]) + 1; b.face("paint_white", (a[0] + .4, a[1], a[2] - 1), (u, a[1], a[2] - .2), (v, c[1], c[2] - .2), (c[0] + .4, c[1], c[2] - 1))
    b.part = "lobby"; s = b.pick(2, 2, 2)
    for y0, y1 in zip(Y[::s], Y[s::s]): b.face("glass_blue", (INNER(y1), y1, 0), (INNER(y0), y0, 0), (INNER(y0), y0, 14.6), (INNER(y1), y1, 14.6))
    if b.level < 2:
        for y in np.linspace(-310, 305, b.pick(150, 60)): x = INNER(float(y)) - .1; b.rod("steel_white", (x, y, 0), (x, y, 14), .09, 4)
        for z in (4.4, 8.6):
            for y0, y1 in zip(Y[::4], Y[4::4]): b.rod("steel_white", (INNER(y0) - .15, y0, z), (INNER(y1) - .15, y1, z), .12, 4)
    b.part = "struts"
    for y in np.linspace(-300, 296, b.pick(44, 44, 16)):  # each trunk splits into three raking arms
        y = float(y); x = INNER(y) - 2.5; b.rod("steel_white", (x, y, 0), (x, y, 7), .32, b.pick(10, 6, 4)); w = WEST(y)
        for dy in (-4, 0, 4): b.rod("steel_white", (x, y, 7), (max(w + 1.6, x - 9), y + dy, 13), .2, b.pick(8, 4, 3))
    b.part = "halls"
    for y0, y1 in zip(Y[::s], Y[s::s]): e0, e1 = EAST(y0) - .5, EAST(y1) - .5; b.face("cladding_grey", (e0, y0, 0), (e1, y1, 0), (e1, y1, height(y1, 1) - .1), (e0, y0, height(y0, 1) - .1))
    for y, d in ((-316, 1), (311, -1)):
        q = [(INNER(y) + (EAST(y) - INNER(y)) * t, y) for t in np.linspace(0, 1, 9)]
        for (x0, _), (x1, _) in zip(q, q[1:]): tt = lambda x: (x - WEST(y)) / (EAST(y) - WEST(y)); b.face("cladding_light", *[(x0, y, 0), (x1, y, 0), (x1, y, height(y, tt(x1)) - .1), (x0, y, height(y, tt(x0)) - .1)][::d])
    for q in BLOCKS: p = [q[0], q[3], q[2], q[1]]; p = p if sum(p[i][0] * p[(i + 1) % 4][1] - p[(i + 1) % 4][0] * p[i][1] for i in range(4)) > 0 else p[::-1]; b.prism("cladding_light", p, 0, 11, "roof_slab"); b.strip("steel_dark", p, 1, 5.5, .08)
    b.part = "end_canopies"  # leaf-shaped drop-offs at both ends
    for ring in ([p for p in Q if p[1] < -320 and p[0] < -36], [p for p in Q if p[1] > 326 and p[0] > 55] ):
        c = middle(ring); ring = sorted(ring, key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0])); b.rings("paint_white", [[(x, y, 8.2) for x, y in ring], [(x, y, 9) for x, y in ring]], top=False); b.face("cladding_light", *[(x, y, 8.2) for x, y in ring][::-1]); R = [(x, y, 9) for x, y in ring]; [b.face("roof_sheet", p, q, (*c, 10.4)) for p, q in zip(R, R[1:] + R[:1])]
        for k in range(5): t = 2 * math.pi * k / 5; b.rod("steel_white", (c[0] + 2 * math.cos(t), c[1] + 2 * math.sin(t), 0), (c[0] + 11 * math.cos(t), c[1] + 6 * math.sin(t), 8.4), .24, b.pick(8, 5, 3))
    if b.level < 2:
        b.part = "flags"
        for i in range(b.pick(64, 24)):
            y = -150 + i * 300 / b.pick(64, 24); x = WEST(y) - 26; b.rod("steel_white", (x, y, 0), (x, y, 13), .09, b.pick(6, 3)); b.box(("sign_blue", "sign_white", "seat_red")[i % 3], x - .02, x + .02, y - 1.7, y - .05, 9.8, 12.5, bottom=True)
        b.part = "petals"  # small leaf canopies along the main entrance
        for i in range(9):
            y = -64 + i * 16; x = WEST(y) - 5; k = b.pick(16, 10); leaf = lambda r, z: [(x + 6.5 * r * math.cos(2 * math.pi * j / k), y + 4.6 * r * math.sin(2 * math.pi * j / k), z + .5 * math.cos(2 * math.pi * j / k)) for j in range(k)]
            b.rings("paint_white", [leaf(.5, 5), leaf(1, 5.7), leaf(1, 5.9), leaf(.5, 6.15)], bottom=True); b.face("paint_white", *leaf(.5, 6.15)); b.rod("steel_white", (x + 1, y, 0), (x + 1, y, 5.2), .16, b.pick(8, 5))
export_landmark(sys.argv[sys.argv.index("--") + 1], "ice_bsd", build, dict(title="Indonesia Convention Exhibition (ICE), BSD City", style="ten exhibition halls under a rolling metal roof, opened in 2015", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((-60, 24, 1.5), (-68, 5, .16, (-95, -60, 8)), (-120, 42, 1.6), (60, 24, 1.5)))
