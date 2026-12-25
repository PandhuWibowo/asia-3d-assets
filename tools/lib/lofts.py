"""Foresta Business Loft, BSD City: narrow detached office units on a half-sunk car park, one facade design per phase."""
from building import *

SIZE = {"1": (8, 15, 4), "3": (8, 15, 4), "5": (8, 14, 5), "6": (8, 14, 4), "7": (8, 14, 4), "signature": (11, 15, 6)}
def loft(phase):
    W, D, floors = SIZE[phase]; w, f, r = W / 2, -D / 2, D / 2; P = 1.3  # P = ground floor level above the pavement
    def base(b, stone):
        b.part = "plinth"; b.box("concrete", -w + .04, w - .04, f + .04, r - .04, 0, P); b.box("paving_grey", -w, w, f - 2.4, f, 0, P - .02)
        n = b.pick(5, 3, 1)
        for i in range(n): b.box("paving_grey", -1.5, 1.5, f - 2.4 - (n - i) * .34, f - 2.4, 0, (P - .02) * (i + 1) / (n + 1))
        for s in (-1, 1): x0, x1 = sorted((s * 1.7, s * (w - .55))); b.box(stone, x0, x1, f - 3.6, f - 2.4, 0, .7); b.box("hedge", x0 + .12, x1 - .12, f - 3.5, f - 2.5, .7, 1.15)
        b.box("steel_dark", -w + .8, w - .8, r, r + .06, .1, 3.4)  # roller shutter of the car park at the back
    def shell(b, mat, z0, z1, y0=None, x=w):
        y0 = f if y0 is None else y0; b.part = "body"; b.box(mat, -x, x, y0, r, z0, z1)
        b.part = "windows"; k = int((z1 - z0) / 3.6)
        for i in range(k):
            z = z0 + 1 + i * 3.6
            for s in (-1, 1):
                for y in (-D * .12, D * .16, D * .36): xx = sorted((s * x, s * (x + .05))); b.box("window_glass", *xx, y, y + 1.1, z, z + 1.7)
            for u in (-w * .5, w * .5): b.box("window_glass", u - 1.1, u + 1.1, r, r + .05, z + (2.4 if i == 0 else 0), z + (3.4 if i == 0 else 1.7))
    def roof(b, z, mat, h=1.0, y0=None):
        b.part = "roof"; t = .25; g = f if y0 is None else y0
        for x0, x1, y0, y1 in ((-w, w, g, g + t), (-w, w, r - t, r), (-w, -w + t, g + t, r - t), (w - t, w, g + t, r - t)): b.box(mat, x0, x1, y0, y1, z, z + h)
        b.box("cladding_grey", -1.6, 1.6, r - 4.4, r - 1.2, z, z + 2.4)
        if b.level < 2: [b.box("steel_white", x - .5, x + .5, 0, .9, z, z + .9) for x in (-2, -.6)]
    def lobby(b, z1, y, mullion="steel_dark", n=6, x=w - .5):
        b.part = "lobby"; b.box("window_glass", -x, x, y, y + .1, P, z1)
        if b.level < 2:
            for i in range(n + 1): u = -x + 2 * x * i / n; b.box(mullion, u - .04, u + .04, y - .1, y, P, z1)
            b.box(mullion, -x, x, y - .08, y, P + 2.5, P + 2.6); [b.rod("steel_white", (u, y - .16, P + .8), (u, y - .16, P + 1.7), .025, 5) for u in (-.12, .12)]
    def raking(b, mat, y, z0, z1, n, x, lean, wide=.09, deep=.32):
        """Fins that lean sideways across the glass."""
        for i in range(n):
            u = -x + 2 * x * (i + .5) / n; v = max(-x, min(x, u + lean * (1 if i % 2 else .45))); q = lambda a, z, yy: (a, yy, z)
            for s in (-1, 1): b.face(mat, *[q(u + s * wide, z0, y), q(u + s * wide, z0, y - deep), q(v + s * wide, z1, y - deep), q(v + s * wide, z1, y)][::-s])
            b.face(mat, q(u - wide, z0, y - deep), q(u + wide, z0, y - deep), q(v + wide, z1, y - deep), q(v - wide, z1, y - deep))
    def build(b):
        H = P + 4.4 + (floors - 1) * 3.6; top = P + 4.4
        if phase == "1":  # white raking fins over dark glass, deep dark canopy on columns
            base(b, "cladding_grey"); shell(b, "cladding_light", P, H, f + 1); lobby(b, top - .3, f + .9); b.part = "facade"; b.box("window_glass", -w + .2, w - .2, f + .8, f + 1, top, H)
            for i in range(floors - 1): b.box("cladding_light", -w + .3, w - .3, f + .45, f + 1, top + i * 3.6 - .15, top + i * 3.6 + .25)
            for s in (-1, 1): b.box("cladding_light", *sorted((s * w, s * (w - .3))), f, f + 1, top, H + .6)
            b.box("cladding_light", -w + .3, w - .3, f, f + 1, H, H + .6); raking(b, "steel_white", f + .42, top, H, b.pick(15, 11, 6), w - .4, .55)
            b.box("steel_dark", -w - .08, w + .08, f - 1.6, f + 1, top - .35, top + .1); [b.rod("steel_white", (s * (w - 1), f - 1.1, P), (s * (w - 1), f - 1.1, top - .3), .2, b.pick(12, 8, 4)) for s in (-1, 1)]; roof(b, H, "cladding_light", .6, f + 1)
        elif phase == "3":  # splayed grey portal with fins, tan side walls
            base(b, "stone_grey"); shell(b, "stone_tan", P, H, f + .7); lobby(b, top - .3, f + .65); b.part = "facade"; b.box("window_glass", -w + .6, w - .6, f + .6, f + .7, top, H - .4)
            for s in (-1, 1): b.box("stone_grey", *sorted((s * w, s * (w - .6))), f - .5, f + .7, 0, H + .8)
            b.box("stone_grey", -w + .6, w - .6, f - .5, f + .7, H - .4, H + .8); b.box("cladding_grey", -w + .6, w - .6, f - 1.3, f + .7, top - .3, top + .1)
            for i in range(1, floors - 1): b.box("stone_grey", -w + .6, w - .6, f + .3, f + .6, top + i * 3.6 - .3, top + i * 3.6 + .2)
            raking(b, "cladding_light", f + .3, top + .1, H - .4, b.pick(6, 6, 4), w - .8, .25, .07, .4); roof(b, H, "stone_tan", .8, f + .7)
        elif phase == "5":  # tan stone with a white window bay, balustrade, and roof garden
            base(b, "stone_tan"); shell(b, "stone_tan", P, H); lobby(b, top - .5, f - .06, "gold_trim", 6, w - 1.1); b.part = "facade"; x = w - 1.4; b.box("cladding_light", -x, x, f - .5, f, top + .2, H + .2, bottom=True)
            for i in range(floors - 1):
                z = top + .75 + i * 3.6; b.box("cladding_light", -x - .15, x + .15, f - .65, f, z + 2.55, z + 2.8, bottom=True)
                for u in np.linspace(-x + .75, x - .75, 3): b.box("window_glass", u - .55, u + .55, f - .55, f - .5, z, z + 2.2); b.box("gold_trim", u - .03, u + .03, f - .58, f - .55, z, z + 2.2) if b.level < 2 else None
                for s in (-1, 1): b.box("window_glass", s * (w - .7) - .28, s * (w - .7) + .28, f - .05, f, z, z + 2.2)
            b.box("cladding_light", -w - .25, w + .25, f - .45, r, H - .1, H + .25, bottom=True); b.box("cladding_light", -w, w, f - 2.6, f, top - .55, top - .1, bottom=True); b.box("gold_trim", -w, w, f - 2.64, f - 2.6, top - .55, top - .4); [b.box("stone_tan", s * (w - .5) - .3, s * (w - .5) + .3, f - 2.4, f - 1.8, P, top - .55) for s in (-1, 1)]
            roof(b, H + .2, "cladding_light", .9); rr = np.random.default_rng(5)
            for i in range(b.pick(9, 5, 2)): u = -w + .8 + i * (W - 1.6) / b.pick(8, 4, 1); q = rr.uniform(.5, .85); b.lathe("hedge", [(.1, H + .3), (q, H + 1), (q * .7, H + 1.6), (0, H + 1.9)], u, f + 1.1, 7, smooth=False)
        elif phase == "6":  # grey metal box over a glazed base, tall windows between gold fins
            base(b, "stone_grey"); m = P + 7.4; shell(b, "stone_grey", P, H + .6, f + .6); b.part = "facade"; b.box("stone_grey", -w, w, f - .5, f + .6, m, H + 1, bottom=True); b.box("gold_trim", -w, w, f - .54, f - .5, m, m + .14)
            b.box("stone_grey", w - 2.2, w - .03, f - .3, f + 4.5, H + .7, H + 3)  # raised corner block
            b.box("window_glass", -w + .5, w - 2.4, f - .54, f - .5, m + .7, H + .2); n = b.pick(6, 6, 3); x0, x1 = -w + .5, w - 2.4
            for i in range(n + 1): u = x0 + (x1 - x0) * i / n; b.box("gold_trim" if i % 2 == 0 else "steel_dark", u - .05, u + .05, f - .8, f - .54, m + .7, H + .2)
            if b.level < 2: b.box("gold_trim", x0, x1, f - .64, f - .54, m + (H - m) / 2 + .35, m + (H - m) / 2 + .47)
            lobby(b, m, f + .5, "gold_trim", 8, w - .2); b.part = "canopy"; b.box("cladding_grey", -w, w, f - 3.2, f + .5, top - .6, top - .15, bottom=True); b.box("gold_trim", -w, w, f - 3.24, f - 3.2, top - .36, top - .28); [b.box("stone_grey", *sorted((s * w, s * (w - .45))), f - 3, f - 1.9, 0, top - .6) for s in (-1, 1)]; roof(b, H + .6, "stone_grey", .4, f + .6)
        elif phase == "7":  # paired brown stone frames with tan reveals
            base(b, "stone_brown"); shell(b, "stone_tan", P, H, f + .5); b.part = "facade"; b.box("window_glass", -w + .5, w - .5, f + .4, f + .5, top, H - .3)
            for s in (-1, 1):
                b.box("stone_brown", *sorted((s * w, s * (w - .55))), f - .5, f + .5, 0, H + .7); b.box("stone_tan", *sorted((s * (w - .55), s * (w - .75))), f - .35, f + .5, P, H - .3)
            b.box("stone_brown", -w + .55, w - .55, f - .5, f + .5, H - .3, H + .7); b.box("stone_tan", -.45, .45, f - .2, f + .4, top, H - .3)
            for i in range(1, floors - 1): b.box("stone_brown", -w + .75, w - .75, f + .05, f + .4, top + i * 3.6 - .35, top + i * 3.6 + .25)
            for i in range(b.pick(8, 8, 4)): u = -w + 1.2 + i * (W - 2.4) / b.pick(7, 7, 3); b.box("gold_trim", u - .035, u + .035, f + .12, f + .4, top, H - .3)
            lobby(b, top - .4, f + .4, "gold_trim", 6, w - .75); b.box("steel_dark", -w - .1, w + .1, f - 2.2, f + .4, top - .4, top); b.box("gold_trim", -w - .1, w + .1, f - 2.24, f - 2.2, top - .1, top); roof(b, H, "stone_brown", .7, f + .5)
        else:  # Signature: a tall stone portal, white window grid, and a two-storey glass lobby
            base(b, "stone_tan"); m = P + 7.2; shell(b, "stone_tan", P, H, f + 1.6); b.part = "facade"; x = w - 1.3
            for s in (-1, 1): b.box("stone_tan", *sorted((s * w, s * x)), f, f + 1.6, 0, H + 1.2)
            b.box("stone_tan", -x, x, f, f + 1.6, H - .2, H + 1.2, bottom=True); b.box("cladding_light", -x - .2, x + .2, f - .2, f + 1.6, m - .4, m + .5, bottom=True); lobby(b, m - .4, f + 1.5, "steel_white", 8, x)
            b.box("window_glass", -x, x, f + .6, f + .7, m + .5, H - .2); n = 7
            for i in range(n + 1): u = -x + 2 * x * i / n; b.box("cladding_light", u - .14, u + .14, f + .1, f + .6, m + .5, H - .2)
            k = 4
            for i in range(1, k): z = m + .5 + (H - .7 - m) * i / k; b.box("cladding_light", -x, x, f + .3, f + .6, z - .3, z + .3)
            if b.level == 0: [b.box("cladding_light", u - .03, u + .03, f + .5, f + .6, m + .5, H - .2) for u in [-x + 2 * x * (i + .5) / n for i in range(n)]]
            roof(b, H, "stone_tan", 1.2, f + 1.6)
    return build
NAMES = {"1": "Foresta Business Loft, phase 1 and 2", "3": "Foresta Business Loft, phase 3", "5": "Foresta Business Loft 5", "6": "Foresta Business Loft 6", "7": "Foresta Business Loft 7", "signature": "Foresta Business Loft Signature"}
STYLES = {"1": "white raking fins over dark glass", "3": "grey portal with slim fins", "5": "tan stone with white window bays", "6": "grey metal box with gold fins", "7": "brown stone frames with gold fins", "signature": "stone portal with a white window grid"}
def export_loft(out, phase): export_landmark(out, f"foresta_loft_{phase}", loft(phase), dict(title=NAMES[phase], style=STYLES[phase]), photo_=((32, 14), (-24, 7), (0, 5), (205, 24)), spacing=3.1, category="buildings")
