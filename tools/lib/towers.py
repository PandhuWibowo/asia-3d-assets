"""City towers. The facade types, colours, and rooftop rules follow the Buana 3D map by the same author,
where a shader draws them; here they are real geometry."""
from scenery import *
def panes(dye, blinds):
    """16 x 16 window panes; some have a blind pulled part of the way down."""
    def make():
        n, k = 512, 32; r = np.random.default_rng(6); y, x = np.mgrid[0:n, 0:n]; i, j = y // k, x // k; f = (y % k) / k; tone = r.uniform(.75, 1.3, (16, 16))[i, j]; down = np.where(r.random((16, 16)) < blinds, r.uniform(.35, 1, (16, 16)), 2)[i, j]; c = np.array(dye) * tone[..., None] * (1 - .25 * f[..., None]); return np.where((f > down)[..., None], c * .45 + np.array([.3, .29, .26]), c)
    return make
FOLIAGE.update(glass_blue=(panes((.13, .25, .33), .3), "#ffffff", None, .07), glass_green=(panes((.12, .26, .25), .4), "#ffffff", None, .08), glass_bronze=(panes((.27, .21, .15), .35), "#ffffff", None, .08))
PLAIN.update(spandrel_blue=("#33505f", .3, .25, {}), aluminium=("#b9bec0", .8, .38, {}))
def glass(m, mat, x0, x1, z0, z1, y, pane):
    w, h = pane; V = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; m.mesh(mat, V, [(0, 1, 2, 3)], [(p[0] / w / 16, p[2] / h / 16) for p in V])
def faces(m, w, d):
    """The four sides of a block; yields (width, model) with local x along the side and the outside at -y."""
    for t, a, b in ((0, w, d), (90, d, w), (180, w, d), (270, d, w)):
        with m.at(turn=t), m.at(-a / 2, -b / 2, 0): yield a
def shell(m, kind, w, d, z, floors, F, skin, mat):
    H = floors * F
    for a in faces(m, w, d):
        if kind == "glass":
            n = max(2, round(a / 1.5)); glass(m, mat, 0, a, z, z + H, 0, (a / n, F))
            for f in range(floors): m.box("spandrel_blue", (a / 2, -.02, z + f * F + .42), (a, .06, .84), skip="YxX")
            for i in range(n + 1): m.box("aluminium", (a * i / n, -.07, z + H / 2), (.07, .16, H), 0 if i in (0, n) else 1, skip="YzZ")
        elif kind == "ribbon":
            glass(m, mat, 0, a, z, z + H, .25, (1.6, F))
            for f in range(floors + 1): h = 1.75 if f < floors else .9; m.box(skin, (a / 2, .12, z + f * F + h / 2 - .35), (a, .26, h), skip="Y")
            for i in range(1, round(a / 3.2)): m.box("metal_dark", (a * i / round(a / 3.2), .2, z + H / 2), (.07, .1, H), 1, skip="YzZ")
        else:
            glass(m, mat, 0, a, z, z + H, .3, (1.35, F)); n = max(3, round(a / 1.7))
            for f in range(floors + 1): m.box("metal_dark", (a / 2, .27, z + f * F), (a, .1, .5), 1, skip="Y")
            for i in range(n + 1): m.box(skin, (a * i / n, .07, z + H / 2), (.5 if i not in (0, n) else .9, .5, H + .6), skip="Yz")
def lobby(m, w, d, h, skin):
    for k, a in enumerate(faces(m, w - 1.6, d - 1.6)):
        glass(m, "glass_blue", 0, a, .3, h, 0, (2, 3)); n = round(a / 2.2); [m.box("metal_dark", (a * i / n, -.03, .3 + h / 2), (.08, .1, h), 1, skip="YzZ") for i in range(n + 1)]; m.box("metal_dark", (a / 2, -.03, 3.4), (a, .1, .12), 1, "x")
        if k == 0: m.box("aluminium", (a / 2, -2.3, 3.75), (7.5, 3.8, .22)); [m.box("metal_dark", (a / 2 + s * 3.4, -3.9, 2), (.16, .16, 3.4)) for s in (-1, 1)]; m.door(a / 2 - 1.3, a / 2 + 1.3, 2.7, "aluminium", "window_glass", 2, .3)
    for a in faces(m, w, d): n = max(2, round(a / 7)); [m.box(skin, (.5 + (a - 1) * i / n, .5, h / 2 + .15), (.9, .9, h)) for i in range(n)]
    m.box("concrete", (0, 0, .15), (w + 5, d + 5, .3)); m.box(skin, (0, 0, h + .1), (w + .3, d + .3, .6))
def rooftop(m, w, d, z, skin, crown):
    m.box("concrete", (0, 0, z - .1), (w - .3, d - .3, .2)); r = np.random.default_rng(int(w * 10))
    for a in faces(m, w, d): m.box(skin, (a / 2, .15, z + .55), (a, .3, 1.1))
    m.box(skin, (0, 0, z + crown / 2), (w * .5, d * .42, crown)); m.box("concrete", (0, 0, z + crown + .1), (w * .53, d * .46, .25))
    for i in range(9):
        x, y = (r.uniform(-.42, .42) * w, r.choice([-1, 1]) * d * r.uniform(.3, .4)); q = r.uniform(1.3, 2.6); m.box("white_plastic", (x, y, z + .75), (q, 1.5, 1.4), 1); m.tube("metal_dark", [(x, y, z + 1.45), (x, y, z + 1.5)], .5, 14, 2)
    m.tube("metal", [(w * .15, 0, z + crown), (w * .15, 0, z + crown + 9)], [.12, .03], 8)
def tower(name, title, kind, w, d, floors, F, skin, mat, step=None):
    def make(m):
        h = 8.4; lobby(m, w, d, h, skin); z = h + .4; low = step[0] if step else floors; shell(m, kind, w, d, z, low, F, skin, mat); z += low * F
        if step:
            m.box("concrete", (0, 0, z - .1), (w - .2, d - .2, .2)); [m.box(skin, (a / 2, .15, z + .5), (a, .3, 1)) for a in faces(m, w, d)]; W, D_ = w * step[1], d * step[1]; shell(m, kind, W, D_, z, floors - low, F, skin, mat); rooftop(m, W, D_, z + (floors - low) * F, skin, 6)
        else: rooftop(m, w, d, z, skin, 5)
    export_scenery(name, make, dict(category="buildings", title=title), ((34, 3), (205, 12)), 1.05)
