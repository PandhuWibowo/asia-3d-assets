"""Bakso (meatball soup) carts. Same coordinates as scenery.py: x = right, y = back, z = up. The serving side faces -Y,
and the cart is pushed along x by the handles on the right. a and b are half the length and half the depth of the body."""
import functools
from bus import *
from labels import *
from interior import sheet  # labels.py brings in the unrelated sheet() of shapes.py
SURFACES.update(teak=("brown_planks_03", 1.3, "#ab6c3a", dict(white=True)), teak_dark=("brown_planks_03", 1.3, "#70401f", dict(white=True)))
PLAIN.update(cart_black=("#1a1817", 0, .45, {}), cart_orange=("#d9661c", 0, .5, {}), cart_fringe=("#a9472a", 0, .6, {}), cart_white=("#eceeee", 0, .22, dict(coat=1)), cart_grey=("#4a4e52", 0, .6, {}), rim_blue=("#1f7fd0", .1, .35, {}),
    pot_steel=("#cdd0d2", 1, .24, {}), broth=("#b08a4a", 0, .08, {}), meatball=("#8a6a55", 0, .6, {}), noodle_yellow=("#e6bd4c", 0, .5, {}), noodle_white=("#eeeadb", 0, .45, {}), tofu=("#c98f45", 0, .75, {}), dumpling=("#dda23c", 0, .6, {}), greens=("#5c9636", 0, .6, {}),
    chili_red=("#c2281a", 0, .3, {}), soy_black=("#1c100b", 0, .15, {}), vinegar=("#dfe3da", 0, .2, {}), basket_green=("#2ea14a", 0, .45, {}), jar_orange=("#ee7a1c", 0, .4, {}))
class Parts(Model):
    """Sorts the faces into named objects, for a .blend file that is easy to edit by hand."""
    def __init__(self): super().__init__(0); self.groups = {}; self.busy = False
def part(name):
    """Everything the function adds belongs to this part; the outermost one counts. Ignored by an ordinary Model."""
    def wrap_(f):
        @functools.wraps(f)
        def g(m, *a, **k):
            if not isinstance(m, Parts) or m.busy: return f(m, *a, **k)
            keep, m.parts, m.busy = m.parts, m.groups.setdefault(name, {}), True
            try: return f(m, *a, **k)
            finally: m.parts, m.busy = keep, False
        return g
    return wrap_
def save_blend(category, name, body, wheel=None, places=()):
    """Saves name.blend next to the GLB: the full model as separate named objects, with its pictures packed."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    m = Parts(); body(m); m.groups["frame"] = m.parts; root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    for n, p in m.groups.items():
        if p: m.parts = p; o = m.finish(n); o.name = n; o.parent = root
    for n, loc in places: w = Model(0); wheel(w); o = w.finish(n); o.name = n; o.location = loc; o.parent = root
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{sys_assets()}/{category}/{name}/{name}.blend", compress=True)
FLAMES = ("#c5301a", "#ef8a1d", "#f8c832")
def flames(c, x0, x1, y, h, seed=1):
    """Row of flame tongues, drawn in three layers."""
    r = np.random.default_rng(seed)
    for k, col in enumerate(FLAMES):
        s = 1 - .3 * k; x = x0
        while x < x1:
            w = r.uniform(.35, .6) * h; t = r.uniform(.6, 1) * h * s; lean = r.uniform(-.2, .3) * w; c.triangles([((x - w * .5, y), (x + w * .5, y), (x + w * .3, y + t * .5)), ((x - w * .5, y), (x + w * .3, y + t * .5), (x - w * .25 + lean * .5, y + t * .5)), ((x - w * .25 + lean * .5, y + t * .5), (x + w * .3, y + t * .5), (x + lean, y + t))], col); x += w * .62
def bowl_art(c, x, y, r):
    """Bowl of bakso: noodles, meatballs, greens, and steam."""
    c.oval(x, y, r, r * .34, "#f7f2e6"); c.oval(x, y, r * .9, r * .27, "#c98a35")
    for i in range(7): c.oval(x + r * (-.6 + .2 * i), y + r * .04 * (-1) ** i, r * .17, r * .08, "#f0cc62")
    for dx, dy, q in ((-.42, .10, .20), (.02, .16, .25), (.44, .09, .20)): c.oval(x + dx * r, y + dy * r, q * r, q * r, "#5d3d2c"); c.oval(x + dx * r - .03 * r, y + dy * r + .04 * r, q * r * .8, q * r * .75, "#8d6249")
    c.fan([(x + .62 * r, y), (x + .85 * r, y + .3 * r), (x + .66 * r, y + .36 * r), (x + .5 * r, y + .1 * r)], "#4e9a35")
    t = np.linspace(0, np.pi, 24); c.fan([(x - r * math.cos(q), y - r * .72 * math.sin(q) ** .8 - r * .02) for q in t], "#f7f2e6"); c.oval(x, y - r * .72, r * .36, r * .07, "#d9d2c0"); c.fan([(x - .9 * r, y - .22 * r), (x + .9 * r, y - .22 * r), (x + .85 * r, y - .32 * r), (x - .85 * r, y - .32 * r)], "#c5301a")
def art_wood_sign(): c = Canvas(1024, 160, "#f3e3bd"); c.rect(10, 10, 1014, 150, "#9c2a1b"); c.rect(18, 18, 1006, 142, "#f3e3bd"); bowl_art(c, 110, 90, 68); bowl_art(c, 914, 90, 68); c.text("BAKSO & MIE AYAM", 512, 80, 74, "#9c2a1b", .04, fit=640); return c
def art_wood_side(): c = Canvas(480, 160, "#f3e3bd"); c.rect(10, 10, 470, 150, "#9c2a1b"); c.rect(18, 18, 462, 142, "#f3e3bd"); c.text("BAKSO", 240, 80, 84, "#9c2a1b", .04, fit=400); return c
def art_print_sign(): c = Canvas(1024, 160, "#ef8321"); c.rect(190, 0, 834, 160, "#1c1512"); flames(c, 200, 830, 0, 100, 3); c.text("BAKSO URAT", 512, 88, 82, "#ffffff", .05, "#1c1512", .06, fit=600); bowl_art(c, 95, 92, 68); bowl_art(c, 929, 92, 68); return c
def art_print_side(): c = Canvas(480, 160, "#1c1512"); flames(c, 0, 480, 0, 90, 5); c.text("BAKSO", 240, 90, 82, "#ffd23c", .05, "#1c1512", .06, fit=420); return c
def art_print_body(): c = Canvas(1024, 400, "#f7b12c", "#e2561c"); flames(c, 0, 1040, 0, 190, 8); c.text("BAKSO", 700, 300, 120, "#1c1512", .05, "#ffffff", .05, .15, fit=560); c.text("URAT & TELUR", 790, 178, 62, "#ffe04a", .05, "#1c1512", .07, .15, fit=410); bowl_art(c, 215, 318, 82); return c
def art_print_end(): c = Canvas(480, 400, "#f7b12c", "#e2561c"); flames(c, 0, 490, 0, 150, 9); bowl_art(c, 240, 250, 120); c.text("BAKSO", 240, 80, 74, "#ffffff", .05, "#1c1512", .08, fit=400); return c
def art_menu(): c = Canvas(240, 320, "#1f1b19"); c.rect(8, 8, 232, 312, "#f2ead8"); c.rect(14, 14, 226, 306, "#1f1b19"); c.text("MENU", 120, 276, 34, "#ffd23c", .04); [c.text(t, 120, 226 - 42 * i, 21, "#ffffff", .02, fit=190) for i, t in enumerate(("BAKSO HALUS", "BAKSO URAT", "BAKSO TELUR", "MIE AYAM", "ES TEH"))]; return c
def art_alu_sign(): c = Canvas(1024, 160, "#c5241c"); c.rect(0, 0, 1024, 14, "#f6c52e"); c.rect(0, 146, 1024, 160, "#f6c52e"); c.text("BAKSO MALANG", 560, 80, 86, "#ffffff", .05, fit=720); bowl_art(c, 110, 90, 66); return c
def art_alu_side(): c = Canvas(480, 160, "#c5241c"); c.rect(0, 0, 480, 14, "#f6c52e"); c.rect(0, 146, 480, 160, "#f6c52e"); c.text("BAKSO", 240, 80, 82, "#ffffff", .05, fit=400); return c
def art_rooster():
    """The rooster bowl of every noodle stall, drawn for this pack."""
    c = Canvas(1024, 160, "#f4f1e8"); c.rect(0, 146, 1024, 152, "#3b6ea8")
    for x in (170, 512, 854):
        t = np.linspace(0, 2 * np.pi, 20, endpoint=False); c.fan([(x + 38 * math.cos(q), 74 + 22 * math.sin(q)) for q in t], "#c2401f"); c.fan([(x - 46, 74), (x - 22, 74), (x - 28, 122), (x - 44, 128)], "#d86a24"); c.oval(x - 40, 122, 12, 10, "#d86a24"); c.fan([(x - 48, 128), (x - 30, 128), (x - 34, 142), (x - 46, 140)], "#c5201a"); c.fan([(x - 52, 124), (x - 52, 117), (x - 64, 119)], "#e6b32c")
        for k, col in enumerate(("#1d2b26", "#25503c", "#1d2b26")): c.fan([(x + 24, 72 + 6 * k), (x + 50 + 8 * k, 118 - 8 * k), (x + 74 + 4 * k, 104 - 20 * k), (x + 34, 66 + 4 * k)], col)
        for d in (-8, 10): c.rect(x + d, 34, x + d + 4, 56, "#e6b32c")
        c.oval(x + 90, 46, 14, 14, "#d2456a"); c.oval(x + 90, 46, 6, 6, "#f0c040"); [c.fan([(x + p, 24), (x + p + 10, 28), (x + p + 24, 52), (x + p + 6, 40)], "#4d8a3c") for p in (-90, -70, 60, 104)]
    return c
for n, f in dict(wood_sign=art_wood_sign, wood_side=art_wood_side, print_sign=art_print_sign, print_side=art_print_side, print_body=art_print_body, print_end=art_print_end, menu=art_menu, alu_sign=art_alu_sign, alu_side=art_alu_side, rooster=art_rooster).items(): label("bakso_" + n, f, .35, n.endswith("_sign"))
def carving():
    """Openwork scrolls: a wavy stem with curling shoots; the ground between them is cut away."""
    h, w = 128, 512; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); d = np.full((h, w), 99., np.float32)
    def line(P_, r0, r1):
        for (x, y), r in zip(P_, np.linspace(r0, r1, len(P_))): np.minimum(d, np.hypot(np.minimum(np.abs(X - x), w - np.abs(X - x)), Y - y) / r, out=d)
    t = np.linspace(0, w, 220); line([(x, 64 + 34 * math.sin(x / w * 4 * np.pi)) for x in t], 6, 6)
    for i in range(4):
        s = -1 if i % 2 else 1; cx, cy = 64 + 128 * i, 64 - s * 8; line([(cx + (36 * (1 - q)) * math.cos(s * (q * 9 + 1.6)), cy + (36 * (1 - q)) * math.sin(s * (q * 9 + 1.6))) for q in np.linspace(0, .85, 90)], 6, 5); line([(cx, cy)], 11, 11)
        for e in (-1, 1): line([(cx + 64 * e * .8 + 14 * q * e, 64 + s * (30 + 24 * q)) for q in np.linspace(-.6, 1, 16)], 9, 3)
    a = ((d < 1) | (Y < 9) | (Y > h - 10)).astype(np.float32); light_ = np.clip(1.25 - .55 * np.clip(d, 0, 1) ** 2, .5, 1.3); light_[(Y < 9) | (Y > h - 10)] = .9; return np.dstack([hexa("#784724")[None, None] * light_[..., None], a]).astype(np.float32)
FOLIAGE["bakso_carving"] = (carving, "#ffffff", .5, .6)

# ---------- Woodwork ----------
def around(a, b): return ((0, 2 * a, b), (90, 2 * b, a), (180, 2 * a, b), (270, 2 * b, a))  # turn, width, distance of each side
def posts(m, mat, a, b, z0, z1, t=.05, feet=()):
    """Corner posts; feet = the sides (-1 left, 1 right) whose posts reach the ground."""
    for x in (-1, 1):
        for y in (-1, 1): z = 0 if x in feet else z0; rbox(m, mat, (x * (a - t / 2), y * (b - t / 2), (z + z1) / 2), (t, t, z1 - z), .005, seg=1)
def ring(m, mat, a, b, z, h=.05, t=.035, detail=0):
    for turn, w, d in around(a, b):
        with m.at(turn=turn): m.box(mat, (0, -d + t / 2, z), (w - .09, t, h), detail, "x")
@part("panels")
def framed(m, frame, panel, x0, x1, z0, z1, d, t=.045, handle=None):
    """Framed panel on the side that faces -y, at distance d. handle: x of a pull and a latch."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; m.box(panel, (cx, -d + .02, cz), (x1 - x0, .012, z1 - z0))
    for x in (x0 + t / 2, x1 - t / 2): m.box(frame, (x, -d + .01, cz), (t, .025, z1 - z0), 1)
    for z in (z0 + t / 2, z1 - t / 2): m.box(frame, (cx, -d + .01, z), (x1 - x0 - 2 * t, .025, t), 1, "x")
    if handle is not None: m.tube("chrome_leg", [(handle, -d - .002, cz - .04), (handle, -d - .025, cz - .03), (handle, -d - .025, cz + .03), (handle, -d - .002, cz + .04)], .005, 6, 1); rbox(m, "metal", (handle, -d - .006, cz + .10), (.05, .012, .022), .004, 2)
@part("counter")
def counter(m, mat, a, z, y0, y1, hole=None, t=.03):
    """Worktop; hole = (x, y, r) for the pot, cut as a square that the rim of the pot covers."""
    if not hole: return rbox(m, mat, (0, (y0 + y1) / 2, z - t / 2), (2 * a, y1 - y0, t), .006, along="x", seg=1)
    x, y, r = hole; r *= .9
    for u0, u1, v0, v1 in ((-a, x - r, y0, y1), (x + r, a, y0, y1), (x - r, x + r, y0, y - r), (x - r, x + r, y + r, y1)): m.box(mat, ((u0 + u1) / 2, (v0 + v1) / 2, z - t / 2), (u1 - u0, v1 - v0, t), along="x")
@part("signs")
def signs(m, prefix, frame, a, b, z0, z1, back=True):
    for turn, w, d in around(a, b):
        with m.at(turn=turn):
            m.box(frame, (0, -d + .025, (z0 + z1) / 2), (w - .09, .03, z1 - z0), along="x"); wide = turn % 180 == 0; W = w - .12; H = z1 - z0 - .03; ratio = 6.4 if wide else 3; W = min(W, H * ratio); H = W / ratio; board(m, f"bakso_{prefix}_{'sign' if wide else 'side'}", 0, (z0 + z1) / 2, W, H, -d + .008)
@part("roof")
def gable(m, mat, under, a, b, z, rise, over=.12, t=.022, fringe=None):
    """Low gable roof with the ridge along x."""
    slope = math.atan2(rise, b); length = (b + over) / math.cos(slope); A = a + over
    for turn in (0, 180):
        with m.at(0, 0, z + rise, turn=turn):
            with m.at(tilt=math.degrees(slope)): m.box(mat, (0, -length / 2, t * .75), (2 * A, length, t / 2)); m.box(under, (0, -length / 2, t / 4), (2 * A, length, t / 2), along="x"); m.box(under, (0, -length, 0), (2 * A, .02, .06), along="x")
            if fringe: scallops(m, fringe, A, (b + over) + .012, -(b + over) * math.tan(slope) - .02)
        with m.at(turn=turn + 90):
            k = a - .03; m.mesh(under, [(-b, -k, z), (b, -k, z), (0, -k, z + rise)], [(0, 1, 2)], [(-b, z), (b, z), (0, z + rise)])
            for s in (-1, 1): m.beam(under, (0, -A, z + rise), (s * (b + over), -A, z + rise - (b + over) * math.tan(slope)), .022, .06)
    m.box(under, (0, 0, z + rise + t * .8), (2 * A, .06, .018), along="x")
@part("roof")
def scallops(m, mat, A, d, z, w=.065, h=.075):
    """Hanging fringe of rounded tongues along an eave, seen from both sides."""
    if m.level == 2: m.box(mat, (0, -d, z - h / 2), (2 * A, .008, h), 0); return
    n = round(2 * A / w); w = 2 * A / n; m.box(mat, (0, -d, z), (2 * A, .014, .02))
    for i in range(n):
        x = -A + w * (i + .5); q = [(-.48, 0), (-.48, -.6), (-.25, -.9), (0, -1), (.25, -.9), (.48, -.6), (.48, 0)]; V = [(x + u * w, -d - .004, z + v * h) for u, v in q]; B = [(p[0], -d + .004, p[2]) for p in V]; uv = [(p[0], p[2]) for p in V]; m.mesh(mat, V, [range(7)], uv); m.mesh(mat, B[::-1], [range(7)], uv[::-1])
@part("handles")
def handles(m, mat, a, b, z, reach=.42):
    for s in (-1, 1): rbar(m, mat, (a - .35, s * (b + .018), z), (a + reach, s * (b + .018), z + .03), .034, .05, .010)
    m.tube(mat, [(a + reach - .05, -b - .02, z + .028), (a + reach - .05, b + .02, z + .028)], .017, 10)

# ---------- Food and tableware ----------
def ball(m, mat, x, y, z, r, detail=1, seg=10):
    with m.at(x, y, z): m.lathe(mat, [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, 6 if m.level == 0 else 4)], seg, detail)
def pile(m, make, x0, x1, y0, y1, z, step, layers=2, seed=1):
    r = np.random.default_rng(seed)
    for k in range(layers):
        inset = k * step * .5
        for x in np.arange(x0 + inset + step / 2, x1 - inset - step / 2 + 1e-6, step):
            for y in np.arange(y0 + inset + step / 2, y1 - inset - step / 2 + 1e-6, step): make(x + r.normal(0, step * .05), y + r.normal(0, step * .05), z + step * (.5 + .72 * k), r)
@part("food")
def noodles(m, mat, x, y, z, r, seed=1):
    """Nest of noodles: one long strand that winds around itself."""
    g = np.random.default_rng(seed); n = 110 if m.level == 0 else 50; t = np.linspace(0, 1, n); q = t * 2 * np.pi * 11; R = r * (.62 + .36 * np.sin(q * .37 + seed)); m.tube(mat, np.c_[x + R * np.cos(q), y + R * np.sin(q), z + r * (.18 + .30 * np.abs(np.sin(q * .61 + seed)) + .25 * (1 - R / r)) + g.normal(0, .001, n)], .0055, 5, 1, caps=False)
    with m.at(x, y, z): m.lathe(mat, [(r * .92, 0), (r * .85, r * .25), (r * .4, r * .42), (0, r * .45)], 14)
@part("food")
def dumplings(m, x0, x1, y0, y1, z, layers=3, step=.062):
    """Fried wonton skins, folded and heaped up."""
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    def one(x, y, z_, r):
        with m.at(x, y, z_, r.uniform(0, 360), r.uniform(-45, 45), r.uniform(-45, 45)): k = r.uniform(.85, 1.25); sheet(m, "dumpling", lambda u, v: ((u - .5) * .080 * k, (v - .5) * .080, .024 * np.sin(5 * u + 3 * v) + .024 * np.abs(u - v)), 3, 3, .003, 1)
    top = .030 * layers; loft(m, "dumpling", [[(cx + i * hx * k, cy + j * hy * k, z + h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, h in ((.92, 0), (.80, top * .6), (.45, top))]); r = np.random.default_rng(4)
    for x in np.arange(x0 + step * .5, x1 - step * .4, step * .82):
        for y in np.arange(y0 + step * .5, y1 - step * .4, step * .82): e = max(abs(x - cx) / hx, abs(y - cy) / hy); h = top * float(np.interp(e, (0, .45, .80, .92), (1, 1, .6, 0))); one(x + r.normal(0, .005), y + r.normal(0, .005), z + .022 + h, r)
@part("food")
def greens(m, x, y, z, n=7):
    for i in range(n):
        with m.at(x + .012 * (i % 3), y - .05 + .1 * i / n, z + .012 + .006 * (i % 3), 6 * (i % 4) - 9): sheet(m, "greens", lambda u, v: ((u - .3) * .20, (v - .5) * .075 * np.sin(np.pi * np.clip(u * .85 + .12, 0, 1)), .018 * np.sin(u * 7) * (v - .5) + .03 * u), 6, 2, .002, 1); m.tube("noodle_white", [(-.13, 0, 0), (-.03, 0, .006)], .008, 6, 1)
@part("pot")
def pot(m, x, y, z, r=.19, h=.24, sunk=.13):
    """Steel pot let into the worktop, with broth, meatballs, and a ladle."""
    with m.at(x, y, z - sunk):
        m.lathe("pot_steel", [(0, 0), (r * .95, 0), (r, .012), (r, sunk - .004), (r + .025, sunk - .002), (r + .025, sunk + .006), (r, sunk + .008), (r, h), (r + .010, h + .004), (r + .010, h + .010), (r - .004, h + .010), (r - .006, h), (r - .006, h - .05)], 40); L = h - .045; m.lathe("broth", [(r - .005, L), (r * .5, L + .0005), (0, L + .001)], 32); g = np.random.default_rng(2)
        for i in range(16): q = i * 2.4; k = (r - .035) * math.sqrt((i + .5) / 16); ball(m, "meatball", k * math.cos(q), k * math.sin(q), L + .002, g.uniform(.021, .029), 0 if i % 2 else 1)
        for s in (-1, 1): m.tube("pot_steel", [(s * r, -.04, h - .04), (s * (r + .035), -.035, h - .035), (s * (r + .035), .035, h - .035), (s * r, .04, h - .04)], .006, 8, 1)
        m.tube("pot_steel", [(.04, .03, L + .01), (.09, .10, L + .16), (.115, .135, L + .27)], .005, 8, 1); m.tube("teak_dark", [(.115, .135, L + .27), (.135, .163, L + .36)], .010, 8, 1)
@part("bowls")
def bowls(m, x, y, z, n=6):
    for i in range(n):
        with m.at(x, y, z + .022 * i): wrap(m, "bakso_rooster", [(.034, .012), (.052, .018), (.070, .038), (.080, .062)], 32, 0 if i in (0, n - 1) else 1); m.lathe("cart_white", [(.030, 0), (.034, .012)], 20, 1)
    with m.at(x, y, z + .022 * (n - 1)): m.lathe("cart_white", [(.080, .062), (.077, .062), (.066, .038), (.045, .021), (0, .018)], 32)
@part("bottles")
def bottle(m, mat, x, y, z, h=.19, cap="chili_red"):
    with m.at(x, y, z): m.lathe(mat, [(0, 0), (.028, 0), (.030, .008), (.030, h * .62), (.022, h * .74), (.012, h * .80), (.012, h * .84)], 18); m.lathe(cap, [(.015, h * .84), (.015, h * .90), (.007, h * .92), (.003, h), (0, h)], 14)
@part("sambal_jars")
def jar(m, mat, x, y, z):
    with m.at(x, y, z): m.lathe(mat, [(0, 0), (.036, 0), (.044, .05), (.046, .056), (.046, .066), (.030, .078), (.010, .082), (.010, .094), (0, .096)], 20); m.tube("pot_steel", [(.03, 0, .06), (.062, 0, .115)], .004, 6, 1)
@part("cutlery")
def cutlery(m, x, y, z):
    with m.at(x, y, z):
        m.lathe("basket_green", [(0, .002), (.036, .002), (.042, .10), (.038, .10), (.033, .01), (0, .01)], 18)
        for i in range(9): q = i * .7; e = m.at(.018 * math.cos(q), .018 * math.sin(q), .02, 40 * i, 7); e.__enter__(); m.tube("pot_steel", [(0, 0, 0), (0, 0, .13)], .003, 5, 1); m.tube("pot_steel", [(0, 0, .125), (0, 0, .145), (0, 0, .17)], [.004, .013, .004], 8, 1); e.__exit__(None, None, None)
def condiments(m, x, y, z):
    for i, (c, k) in enumerate((("chili_red", "chili_red"), ("soy_black", "chili_red"), ("vinegar", "rim_blue"))): bottle(m, c, x + .075 * i, y, z, cap=k)
@part("cabinet")
def cabinet(m, frame, x0, x1, b, z0, z1, shelves=2, doors=True, seed=0):
    """Glass food cabinet: noodles, fried wontons, tofu, meatballs, and mustard greens on its shelves."""
    cx, w = (x0 + x1) / 2, x1 - x0; t = .035; zs = [z0 + (z1 - z0) * i / (shelves + 1) for i in range(shelves + 1)]
    for x in (x0 + t / 2, x1 - t / 2):
        for y in (-b + t / 2, b - t / 2): m.box(frame, (x, y, (z0 + z1) / 2), (t, t, z1 - z0))
    for y in (-b + t / 2, b - t / 2): [m.box(frame, (cx, y, z), (w - 2 * t, t * .8, t), 0, "x") for z in (z0 + t / 2, z1 - t / 2)]; m.box("glass_clear", (cx, y, (z0 + z1) / 2), (w - 2 * t, .004, z1 - z0 - 2 * t))
    for x in (x0 + t / 2, x1 - t / 2): m.box("glass_clear", (x, 0, (z0 + z1) / 2), (.004, 2 * b - 2 * t, z1 - z0 - 2 * t))
    for z in zs[1:]: m.box(frame, (cx, 0, z), (w - .01, 2 * b - .02, .016), along="x")
    if doors: m.box(frame, (cx, -b + t / 2, (z0 + z1) / 2), (t * 1.2, t, z1 - z0 - 2 * t)); [m.tube("chrome_leg", [(cx + s * .012, -b, (z0 + z1) / 2 - .03), (cx + s * .012, -b - .02, (z0 + z1) / 2 - .02), (cx + s * .012, -b - .02, (z0 + z1) / 2 + .02), (cx + s * .012, -b, (z0 + z1) / 2 + .03)], .004, 6, 1) for s in (-1, 1)]
    i0, i1, y0, y1 = x0 + .05, x1 - .05, -b + .05, b - .05; Z = [z + .010 for z in zs]; Z[0] = z0 + .002; r = .068
    for k, (mat, x) in enumerate((("noodle_yellow", i0 + r), ("noodle_yellow", i0 + 3.1 * r), ("noodle_white", i0 + 5.2 * r), ("noodle_white", i0 + 7.3 * r))):
        if x + r <= i1 + .01: [noodles(m, mat, x, y, Z[1 % len(Z)], r, k * 3 + j) for j, y in enumerate((y0 + r, 0, y1 - r)) if j != 1 or b > .28]
    dumplings(m, i0, i1, y0, y1, Z[-1], 3); mid = cx - .02
    pile(m, lambda x, y, z, g: ball(m, "meatball", x, y, z, .026), i0, mid, y0, y1, Z[0], .053, 2, 5); m.box("tofu", ((mid + i1) / 2 + .02, .10, Z[0] + .03), (i1 - mid - .06, y1 - .12 + .10, .06)); pile(m, lambda x, y, z, g: rbox(m, "tofu", (x, y, z), (.05, .05, .045), .008, 1, seg=1), mid + .03, i1, .02, y1, Z[0] + .02, .058, 2, 6); greens(m, (mid + i1) / 2 + .02, y0 + .10, Z[0])
@part("lamp")
def lamp(m, x, y, z): m.tube("metal_dark", [(x, y, z), (x, y, z - .07)], .004, 6, 1); m.tube("bulb", [(x, y, z - .07), (x, y, z - .10), (x, y, z - .13)], [.012, .028, .006], 12, 1)
@part("cracker_bags")
def crackers(m, x, y, z):
    """Bags of crackers on a string."""
    for i in range(3):
        with m.at(x + i * .10, y, z - .10 - .015 * (i % 2), turn=8 * i - 8): pillow(m, "cracker_bag", .085, .15, .035, n=8); m.tube("metal_dark", [(0, 0, .07), (0, 0, .12)], .0015, 4, 2)
PLAIN["cracker_bag"] = ("#ecd9a8", 0, .3, {})

# ---------- Wheels ----------
def cycle_wheel(m, R=.33, rim="chrome_leg", spokes=28, thick=.0016):
    """Bicycle wheel around the origin; it turns around y."""
    t = np.linspace(0, 2 * np.pi, (49, 29, 15)[m.level]); n = max(8, spokes >> m.level) if spokes > 12 else spokes; circle = lambda r: [(r * math.cos(a), r * math.sin(a), 0) for a in t]
    with m.at(tilt=90):
        m.tube("tyre", circle(R - .020), .020, 10, caps=False); m.tube(rim, circle(R - .044), .012, 6, caps=False); m.lathe(rim, [(0, -.04), (.024, -.039), (.018, -.012), (.018, .012), (.024, .039), (0, .04)], 14)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False)): s = (-1) ** i; e = a + (.25 * (-1) ** (i // 2) if spokes > 12 else 0); m.tube(rim, [(.02 * math.cos(a), .02 * math.sin(a), .028 * s), ((R - .045) * math.cos(e), (R - .045) * math.sin(e), 0)], thick if m.level == 0 else max(thick, .003), 4 if thick < .004 else 8)
def caster(m):
    """Small swivel wheel; the origin is the axle, so the bracket turns with the part."""
    with m.at(tilt=90): m.lathe("tyre", [(0, -.012), (.045, -.012), (.05, -.007), (.05, .007), (.045, .012), (0, .012)], 24); m.lathe("aluminium", [(0, -.016), (.018, -.016), (.018, .016), (0, .016)], 14, 1)
class Cart: scale = 1.0; coach = False; width = 1.0; axles = (0, 0); R = .33
def export_cart(name, title, style, body, wheel, places, views=((28, 9), (-150, 12), (1, 5), (62, 12))):
    c = Cart(); c.body = body; c.cabin = lambda m: None; c.wheel = lambda m, dual=False: wheel(m); c.wheel_places = places; export_bus(name, c, lambda m: None, dict(title=title, category="vehicles", style=style), views, 1 / 1.22); save_blend("vehicles", name, body, wheel, places)
@part("axle")
def axle(m, x, b, z=.33): m.tube("metal_dark", [(x, -b - .10, z), (x, b + .10, z)], .012, 10)
