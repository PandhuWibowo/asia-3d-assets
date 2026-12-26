"""National Monument (Monas), Jakarta: obelisk, cup-shaped yard, stepped terrace, and gilded flame."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *
S = lambda r, z: (-r, r, -r, r, z)
def build(b):
    b.part = "terrace"; steps = b.pick(24, 12, 1); h = 6.0
    b.box("marble_blocks", -31.8, 31.8, -31.8, 31.8, 0, h)
    for k in range(4):
        b.place(turn=90 * k)
        for i in range(steps): z = h * (steps - i) / steps; y = -31.8 - 9.6 * i / steps; y1 = y - 9.6 / steps; b.face("marble_blocks", (-35.4, y1, z), (35.4, y1, z), (35.4, y, z), (-35.4, y, z)); b.face("marble_blocks", (-35.4, y1, z - h / steps), (35.4, y1, z - h / steps), (35.4, y1, z), (-35.4, y1, z))
        for x in (-10.7, 10.7): b.rings("marble_white", [[(x - .55, -42, z0), (x + .55, -42, z0), (x + .55, -31, z1), (x - .55, -31, z1)] for z0, z1 in ((0, 0), (1.1, 7.1))])
        b.box("marble_blocks", 26.5, 45.5, -45.5, -26.5, 0, h)
        if b.level < 2: b.rects("marble_white", [(26.5, 45.5, -45.5, -26.5, h), (26.5, 45.5, -45.5, -26.5, h + .9), (27, 45, -45, -27, h + .9), (27, 45, -45, -27, h + .15)])
    b.place()
    b.part = "cup"
    b.box("marble_blocks", -12.2, 12.2, -12.2, 12.2, h, 7.4)
    for k in range(4):
        b.place(turn=90 * k); b.wall("marble_blocks", (-12.25, -12.25), (12.25, -12.25), h, 9.2, [(10.2, 14.3, 0, 2.3, False)], .8, "bronze", (1, 0))
    b.place()
    b.rects("marble_blocks", [S(12.2, 7), S(20.6, 13.6)], top=False)
    b.rects("recess", [S(20.4, 13.55), S(20.6, 14.0)], top=False)
    b.rects("marble_blocks", [S(20.95, 13.95), S(22.5, 15.7), S(22.5, 16.4), S(22.1, 17.0), S(21.7, 17.0), S(21.7, 15.8)], top=True)
    b.face("marble_blocks", (-20.95, 20.95, 13.95), (20.95, 20.95, 13.95), (20.95, -20.95, 13.95), (-20.95, -20.95, 13.95))
    if b.level == 0:
        for k in range(4):
            b.place(turn=90 * k)
            for x in np.arange(-19, 19.1, 2): b.box("marble_blocks", x - .22, x + .22, -21, -20.4, 13.5, 14.05)
        b.place()
    b.part = "obelisk"; n = b.pick(14, 6, 2); shaft = [(t, 4.35 - 1.72 * t - .22 * math.sin(math.pi * t)) for t in np.linspace(0, 1, n)]
    b.rects("marble_blocks", [S(r, 15.8 + 89.2 * t) for t, r in shaft] + [S(2.75, 106.6), S(3.1, 108.1), S(3.75, 109.4), S(4.9, 110.3)], top=False)
    for k in range(4): b.place(turn=90 * k); b.wall("marble_white", (-1.15, -4.5), (1.15, -4.5), 15.8, 18.6, [(.35, 1.95, 0, 2.3, False)], .3, "bronze", (1, 0)); b.box("marble_white", -1.15, 1.15, -4.49, -4, 15.8, 18.6)
    b.place()
    b.part = "observation_deck"
    b.rects("marble_white", [S(5.35, 110.3), S(5.7, 113.7), S(5.35, 113.7), S(5.35, 113.0)], bottom=True)
    b.rects("window_glass", [S(4.5, 113), S(4.5, 115.5)], top=False)
    b.rects("marble_white", [S(5.45, 115.3), S(5.45, 117.2), S(5.1, 117.2), S(5.1, 116.7)], bottom=True)
    for k in range(4):
        b.place(turn=90 * k); b.box("marble_white", -5.45, -4.95, -5.45, -4.95, 113, 115.4)
        if b.level < 2:
            for x in np.linspace(-4.4, 4.4, b.pick(12, 5)): b.box("steel_bright", x - .05, x + .05, -5.3, -5.2, 113.6, 115.4)
        if b.level == 0: b.box("steel_bright", -5.2, 5.2, -5.32, -5.24, 114.5, 114.58)
    b.place()
    b.part = "flame"; seg, rows = b.pick((72, 56), (28, 20), (10, 7)); rings = []
    for t in np.linspace(0, 1, rows):
        z = 116.7 + 15.3 * t; r = 2.95 * (1 - .12 * math.sin(t * 9) * (1 - t)) * (1 - t ** 1.45) ** .82 + .03; sway = .38 * math.sin(t * 5.5) * t; ring = []
        for a in np.linspace(0, 2 * math.pi, seg, endpoint=False):
            twist = a + 1.15 * t + .28 * math.sin(t * 11 + 2 * a); fold = abs(math.sin(twist * 4.5)) ** .7; ring.append((sway + r * (.80 + .22 * fold) * math.cos(a), .5 * sway + r * (.80 + .22 * fold) * math.sin(a), z + .5 * fold * t * (1 - t)))
        rings.append(ring)
    b.rings("gold_leaf", rings, smooth=b.level > 0 or True)
export_landmark(sys.argv[sys.argv.index("--") + 1], "monas", build, dict(title="National Monument (Monas), Jakarta", style="1975 monument, marble obelisk with a gilded flame", rights="Built by the state and open since 1975. If the state holds the rights, they ended 50 years later, in 2025. Counted from the lives of its designers, they would still run.", location=dict(lat=-6.175404, lon=106.827166, heading_deg=181.2)), photo_=((30, 7, 2.75), (0, 4, 2.75), (30, 14, .95, (0, 0, 16)), (24, -4, .5, (0, 0, 118))))
