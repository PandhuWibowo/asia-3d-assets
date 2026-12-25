"""Istiqlal Mosque, Jakarta: domed prayer hall, entrance block with a small dome, arcaded court, and minaret."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
H = 51.0; TURN = -18.4  # half width of the hall; the court is turned against the hall, which faces Mecca
SURFACES["screen_dark"] = ("#5b554b", .1, .7, None, 1)
def grid(b, p, q, z0, z1, cols, rows, mat="marble_white", frame=.42):
    """Wall made of square window openings."""
    L = math.dist(p, q); g = L / cols; h = (z1 - z0) / rows
    if b.level == 2: b.wall(mat, p, q, z0, z1, [(frame, L - frame, .5, z1 - z0 - .5, False)], .6, "screen_dark"); return
    for r in range(rows): b.wall(mat, p, q, z0 + r * h, z0 + (r + 1) * h, [(i * g + frame, (i + 1) * g - frame, frame, h - frame, False) for i in range(cols)], .9, "screen_dark", (2, 2), "marble_white")
def dome(b, x, y, z, r, n, seg, ribs=0):
    b.lathe("dome_white", [(r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, n)], x, y, seg)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        for t0, t1 in zip(np.linspace(0, 1.5, 13), np.linspace(0, 1.5, 13)[1:]): b.rod("dome_white", *[(x + (r + .02) * math.cos(t) * math.cos(a), y + (r + .02) * math.cos(t) * math.sin(a), z + (r + .02) * math.sin(t)) for t in (t0, t1)], .07, 4)
def finial(b, x, y, z, h, r):
    seg = b.pick(12, 8, 4); b.lathe("steel_bright", [(r, z), (r * .55, z + h * .3), (r * .3, z + h * .72), (.03, z + h)], x, y, seg)
    if b.level < 2:
        for i, k in enumerate((2.1, 1.7, 1.3)): b.lathe("steel_bright", [(k * r * math.sin(a) + .01, z + h * (.22 + .17 * i) - k * r * math.cos(a)) for a in np.linspace(0, math.pi, 7)], x, y, seg)
def arcade(b, p, q, z0, z1, width, gap=4.0):
    """Covered walkway: columns on both edges carrying a flat roof with a deep edge beam. The outside is right of p to q."""
    A, B = Vector((*p, 0)), Vector((*q, 0)); L = (B - A).length; d = (B - A) / L; o = Vector((d.y, -d.x, 0)); at = lambda u, w, z: tuple(A + d * u + o * w + Vector((0, 0, z))); e = .9
    b.rings("roof_slab", [[at(-e, e, z), at(L + e, e, z), at(L + e, -width - e, z), at(-e, -width - e, z)] for z in (z1 - 1.1, z1)], bottom=True)
    n = max(1, round(L / gap))
    if b.level == 2: b.rings("screen_dark", [[at(0, -1, z), at(L, -1, z), at(L, -width + 1, z), at(0, -width + 1, z)] for z in (z0, z1 - 1.1)]); return
    for i in range(n + 1):
        u = i * L / n
        for w in (-.4, -width + .4): b.rings("marble_white", [[at(u - .3, w + .4, z), at(u + .3, w + .4, z), at(u + .3, w - .4, z), at(u - .3, w - .4, z)] for z in (z0, z1 - 1.1)], top=False)
def turned(x, y): a = math.radians(TURN); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
def build(b):
    b.part = "prayer_hall"; c = 13.0; top = 27.0
    b.box("concrete", -H - 3, H + 3, -H - 3, H + 3, 0, 1.6); b.box("screen_dark", -H + 1.6, H - 1.6, -H + 1.6, H - 1.6, 1.6, top)
    for k in range(4):
        b.place(turn=90 * k)
        grid(b, (-H, -H), (-H + c, -H), 1.6, top, 3, 6); grid(b, (H - c, -H), (H, -H), 1.6, top, 3, 6)
        n = b.pick(20, 20, 10); g = (2 * H - 2 * c) / n
        for i in range(n + 1): x = -H + c + i * g; b.box("marble_white", x - .55, x + .55, -H - .35, -H + 1.7, 1.6, top)
        if b.level < 2:
            for z in np.linspace(1.6, top, 7)[1:-1]: b.box("concrete", -H + c, H - c, -H + 1.0, -H + 1.65, z - .3, z + .3, bottom=True)
        if b.level == 0:
            for i in range(n):
                for k2 in (1, 2, 3): x = -H + c + (i + k2 / 4) * g; b.box("steel_bright", x - .05, x + .05, -H + 1.3, -H + 1.4, 1.6, top)
    b.place(); s = lambda r, z: (-r, r, -r, r, z)
    b.rects("roof_slab", [s(H + .8, top), s(H + 3.2, top + 1.2), s(H + 3.2, top + 2.0), s(H + 2.4, top + 2.0), s(H + 1.6, top + 1.7), s(41, top + 3.1)], bottom=True)
    b.rects("marble_white", [s(39.4, top + 2.6), s(39.4, top + 5.2)], top=False); b.rects("roof_slab", [s(40.2, top + 5.2), s(41.6, top + 6.0), s(41.6, top + 6.7), s(40.8, top + 6.7), s(30, top + 7.6)], bottom=True)
    if b.level < 2:
        for k in range(4):
            b.place(turn=90 * k)
            for x in np.arange(-38, 38.1, b.pick(1.6, 4)): b.box("bronze", x - .35, x + .35, -39.6, -39.4, top + 3.4, top + 4.7)
        b.place()
    b.part = "main_dome"; z = top + 7.2; b.lathe("roof_slab", [(24.4, z - .4), (24.4, z + .7), (23.4, z + 1.3)], seg=b.pick(72, 36, 16), smooth=False); dome(b, 0, 0, z + 1.2, 22.6, b.pick(20, 10, 5), b.pick(72, 36, 16), b.pick(24, 0, 0))
    b.lathe("steel_bright", [(2.2, z + 23.6), (2.2, z + 24.6), (1.2, z + 25)], seg=b.pick(24, 12, 6)); finial(b, 0, 0, z + 24.6, 14, .55)
    b.part = "link"; b.box("marble_white", H, 66, -10.4, 9.4, 1.6, 24.6); grid(b, (H, -10.5), (64, -10.5), 1.6, 24.6, 3, 6); grid(b, (64, 9.5), (H, 9.5), 1.6, 24.6, 3, 6); b.rects("roof_slab", [(H - .5, 66, -11.6, 10.6, 24.6), (H - .5, 66, -11.6, 10.6, 25.6)], bottom=True)
    b.part = "entrance_block"; x, y = turned(80.4, 27.3); b.place(x, y, 0, TURN); w, d, t = 15.2, 13.2, 25.8
    b.box("marble_white", -w + 1, w - 1, -d + 1, d - 1, 0, t)
    for p, q, n in (((-w, -d), (w, -d), 8), ((w, -d), (w, d), 7), ((w, d), (-w, d), 8), ((-w, d), (-w, -d), 7)): grid(b, p, q, 1.6, t, n, 6)
    b.rects("roof_slab", [(-w - k, w + k, -d - k, d + k, z) for k, z in ((.4, t), (1.8, t + .9), (1.8, t + 1.6), (1.2, t + 1.6))], bottom=True)
    b.part = "small_dome"; b.lathe("roof_slab", [(5.4, t + 1.5), (5.4, t + 2.4)], seg=b.pick(24, 12, 8), smooth=False); b.lathe("screen_dark", [(3.2, t + 2.4), (3.2, t + 10.4)], seg=b.pick(16, 8, 8), smooth=False)
    if b.level < 2:
        for i in range(8):
            a = math.pi * (i + .5) / 4; b.rings("marble_white", [[(4.3 * math.cos(a) + u * math.cos(a) - v * math.sin(a), 4.3 * math.sin(a) + u * math.sin(a) + v * math.cos(a), z) for u, v in ((-.4, -.45), (.4, -.45), (.4, .45), (-.4, .45))] for z in (t + 2.4, t + 10.4)])
        for z in (t + 5, t + 7.7): b.lathe("marble_white", [(4.45, z - .22), (4.45, z + .22)], seg=8, smooth=False, turn=22.5, bottom=True)
    b.lathe("roof_slab", [(4.9, t + 10.3), (4.9, t + 11), (3, t + 11.3)], seg=b.pick(24, 12, 8), smooth=False, bottom=True); b.lathe("dome_white", [(4.6 * math.sin(a) + .01, t + 15.2 - 4.6 * math.cos(a)) for a in np.linspace(.6, math.pi, b.pick(16, 9, 5))], seg=b.pick(36, 18, 8)); finial(b, 0, 0, t + 19.6, 7, .28)
    # The court, in its own turned frame: x along the front arcade, y towards the entrance block.
    b.place(0, 0, 0, TURN); b.part = "court"; f = 4.2; r = 9.6
    b.box("paving_grey", 14, 139.4, -84, 13.6, 0, f - .02); b.face("paving_red", (91, -83.6, f), (139.4, -83.6, f), (139.4, 13.6, f), (91, 13.6, f)); b.face("paving_red", (14.6, -84, f), (72, -84, f), (72, -50, f), (14.6, -50, f))
    b.part = "arcades"
    for p, q, z1 in (((-22, -96), (152, -96), r), ((152, -84), (152, 26), r - .06), ((139, 26), (96.5, 26), r - .12)): arcade(b, p, q, 0, z1, 12, b.pick(3.9, 3.9, 9))  # small height steps keep the roofs from overlapping in one plane
    for i in range(3): x0 = 72 + 6.3 * i; b.box("marble_white", x0, x0 + .5, -84, 13, f, r - 1)
    b.rects("roof_slab", [(71, 92, -82.9, 13.6, r - .9), (71, 92, -82.9, 13.6, r - .03)], bottom=True); b.rings("roof_slab", [[(76, -82.8, z0), (87, -82.8, z0), (87, 13, z1), (76, 13, z1)] for z0, z1 in ((r - .5, r - .5), (r + .5, r + 3.6))])
    if b.level == 0:
        for y in np.arange(-82, 12, 3): z = r + .5 + 3.1 * (y + 84) / 97; b.box("concrete", 76, 87, y - .12, y + .12, z - .1, z + .16)
    b.part = "minaret"; x, y = 156.7, -90.1; n, rows = b.pick((26, 58), (13, 24), (10, 0)); z0, z1 = 0, 62.6
    b.lathe("screen_dark" if rows else "marble_white", [(2.75, z0), (2.4, z1)], x, y, 26 if rows else 10, smooth=False)
    if rows:
        h = (z1 - z0) / rows; R = lambda z: 3.15 - .35 * z / z1; cell = lambda a0, a1, za, zb: b.rings("marble_white", [[(x + q * math.cos(a), y + q * math.sin(a), z) for q, a in ((R(z) - .4, a0), (R(z), a0), (R(z), a1), (R(z) - .4, a1))] for z in (za, zb)], bottom=True); g = 2 * math.pi / n
        for i in range(n): cell(i * g - .06, i * g + .06, z0, z1)
        for j in range(rows + 1):
            for i in range(n):
                if (i + j) % 2 == 0: cell(i * g + .06, (i + 1) * g - .06, z0 + j * h - .22, z0 + j * h + .22)
    seg = b.pick(36, 18, 8); b.lathe("marble_white", [(2.9, 61.6), (4.3, 63), (4.3, 64.2), (3.9, 64.2), (3.9, 63.5)], x, y, seg, smooth=False); b.lathe("screen_dark", [(2.2, 63.5), (2.2, 66.2)], x, y, seg, smooth=False)
    if b.level < 2:
        for i in range(18): a = i * math.pi / 9; b.rod("gold_leaf", (x + 3.5 * math.cos(a), y + 3.5 * math.sin(a), 63.5), (x + 3.9 * math.cos(a), y + 3.9 * math.sin(a), 66.2), .16, 4)
    b.lathe("marble_white", [(4.4, 66.0), (4.9, 66.3), (4.9, 66.66), (1.4, 67.0)], x, y, seg, smooth=False, bottom=True)
    if b.level < 2:
        k = b.pick(6, 4); R = lambda z: 1.15 * (1 - (z - 66.8) / 29.9) + .02
        for i in range(k): a = 2 * math.pi * i / k; b.rod("steel_bright", (x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), 66.8), (x, y, 96.66), .07, 4)
        for z in np.arange(67.6, 95.5, b.pick(.75, 2.2)): b.lathe("steel_bright", [(R(z), z), (R(z), z + .16)], x, y, k, smooth=False, bottom=True)
        b.lathe("steel_bright", [(.32, 66.8), (.04, 96.66)], x, y, 6)
    else: b.lathe("steel_bright", [(1.1, 66.8), (.03, 96.66)], x, y, 5)
    b.place()
export_landmark(sys.argv[sys.argv.index("--") + 1], "istiqlal_mosque", build, dict(title="Istiqlal Mosque, Jakarta", style="1978 modernist mosque, marble and stainless steel", location=dict(lat=-6.169794, lon=106.830904, heading_deg=202.6)), photo_=((28, 13, 1.75), (-12, 5, 1.9), (40, 32, 2.0), (8, 9, .85, (30, -40, 24))))
