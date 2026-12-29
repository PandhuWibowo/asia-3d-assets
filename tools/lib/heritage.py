"""Old buildings: weathered surfaces painted in code, walls with arched openings, sash windows, iron brackets, and plants in the cracks.
Same coordinates as scenery.py. The pictures of plaster are as tall as a wall: v = 0 is the floor, so damp sits at the bottom and streaks run down from the top."""
import functools, inspect, scenery
from scenery import *

# ---------------------------------------------------------------- notes for the hero models, which paint the same surfaces again, but sharper (tools/hero/aged.py)
LAST = []
def noted(painter):
    """Remembers what a painter was asked for."""
    @functools.wraps(painter)
    def f(*a, **k): q = inspect.signature(painter).bind(*a, **k); q.apply_defaults(); LAST.append([painter.__name__, dict(q.arguments)]); return painter(*a, **k)
    return f
def remark(**more): """Something that was painted on top of the last surface."""; LAST[0][1].update(more)

# ---------------------------------------------------------------- numbers for pictures; row 0 is the lower edge
PX = 512 if FAST else 1024
def rgb(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def field(seed, across, up=None, n=None):
    """Soft noise that repeats, about -2 to 2; across and up are the size of a spot as a share of the picture."""
    n = n or PX; w = np.random.default_rng(seed).normal(size=(n, n)); f = np.fft.fftfreq(n) * n; g = np.exp(-((f[None] * across) ** 2 + (f[:, None] * (up or across)) ** 2) * 2.2); r = np.fft.ifft2(np.fft.fft2(w) * g).real; return ((r - r.mean()) / r.std()).astype(np.float32)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blend(c, other, k): return c * (1 - k[..., None]) + (other if getattr(other, "ndim", 1) == 3 else np.broadcast_to(other, c.shape)) * k[..., None]
def normal_map(h, metres):
    """h in metres."""
    k = h.shape[0] / metres / 2; dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; q = np.dstack([-dx, -dy, np.ones_like(h)]); return q / np.linalg.norm(q, axis=2, keepdims=True) * .5 + .5
def courses(metres, w, h, joint, seed, shift=.5):
    """Bricks or blocks: distance into the brick (0 in the joint), a random number per brick, and the place in it."""
    nx, ny = max(1, round(metres / w)), max(2, round(metres / h / 2) * 2); y, x = (np.mgrid[0:PX, 0:PX] + .5) / PX; b = y * ny; j = b.astype(int); a = (x * nx + (j % 2) * shift) % nx; i = a.astype(int); fx, fy = a % 1, b % 1; e = np.minimum(np.minimum(fx, 1 - fx) * metres / nx, np.minimum(fy, 1 - fy) * metres / ny); return ramp(e, joint * .35, joint * .9), np.random.default_rng(seed).uniform(0, 1, (ny, nx))[j, i], fx, fy
@noted
def bricks(metres, w, h, colour, mortar, seed, joint=.012, grooves=0, spread=.35):
    k, r, fx, fy = courses(metres, w, h, joint, seed); c = rgb(colour) * (1 - spread / 2 + spread * r)[..., None] * (1 + .07 * field(seed + 1, .004))[..., None]; g = k.copy()
    if grooves: s = np.sin(fy * grooves * 2 * np.pi); c = c * (1 - .16 * (s > .3))[..., None]; g = g * (1 - .25 * (s > .3))
    return blend(np.broadcast_to(rgb(mortar), c.shape) * (1 + .08 * field(seed + 2, .006))[..., None], c, k), g * .008
@noted
def plaster(base, seed, metres=8.0, damp=.8, peel=.4, streaks=.5, top=None, under="#8f897e", brick="#8c4b36", second=None, dado=None, mould="#3f4238"):
    """Lime plaster after a hundred years. peel 0..1 = how much has fallen off; top = height of the eaves; dado = (colour, height)."""
    z = (np.mgrid[0:PX, 0:PX][0] + .5) / PX * metres; f = lambda i, size, up=None: field(seed * 31 + i, size / metres, up and up / metres); top = top or metres
    c = rgb(base) * (1 + .035 * f(1, .05) + .045 * f(2, .6))[..., None]; c = blend(c, rgb(second or "#b9a684"), .22 * ramp(f(3, 1.1), -.2, 1.6))
    if dado: k = ramp(dado[1] + .012 * f(16, .1) - z, -.012, .012) * (1 - .8 * ramp(f(17, .09), 1.0, 1.4)); c = blend(c, rgb(dado[0]), k)
    run = f(4, .035, 1.4) * .6 + f(5, .16, 1.9) * .6; c = blend(c, rgb(mould), np.clip(streaks * ramp(run + 1.6 * ramp(z, top - 2.2, top) - 1.0, .3, 2.2), 0, .85)); c = blend(c, rgb(mould), .5 * streaks * ramp(z + .22 * f(6, .4), top - .5, top + .15))
    wet = ramp(damp * (1 + .34 * f(7, .7) + .1 * f(8, .12)) - z, -.12, .55 * max(damp, .2)); c = blend(c, rgb(mould) * .5 + rgb(under) * .5, wet * .62 * (.75 + .25 * ramp(f(9, .1), -1, 1)))
    p = f(10, .42) * .8 + f(11, .11) * .33 + f(12, .035) * .1 + 1.1 * np.exp(-z / .75) + .35 * ramp(z, top - .8, top) - 2.9 + 2.3 * peel; bare, deep = ramp(p, 0, .03), ramp(p + .22 * f(13, .2), .5, .56)
    wall, joints = bricks(metres, .23, .075, brick, "#a39a8a", seed + 5); wall = blend(wall, rgb(mould), wet * .45); grey = rgb(under) * (1 + .09 * f(14, .03) + .06 * f(15, .2))[..., None]; c = c * (1 - .35 * ramp(p, -.09, 0) * (1 - bare))[..., None]; c = blend(blend(c, grey, bare), wall, deep); return c, .012 * (1 - bare) + .008 * (1 - deep) + joints * deep + .0006 * f(18, .02)
@noted
def boards(paint, wood, seed, metres=4.0, width=.16, flake=.4, grime="#4a4438", panel=0):
    """Upright boards with paint that flakes off along the grain."""
    n = round(metres / width); y, x = (np.mgrid[0:PX, 0:PX] + .5) / PX; a = x * n; i = a.astype(int) % n; r = np.random.default_rng(seed).uniform(0, 1, n)[i]; e = np.minimum(a % 1, 1 - a % 1) * width; f = lambda k, s, up: field(seed * 17 + k, s / metres, up / metres); grain = f(1, .006, .5); c = rgb(wood) * (.8 + .4 * r + .1 * grain)[..., None]
    p = f(2, .05, .35) * .7 + f(3, .3, .5) * .6 + f(4, .012, .1) * .3 + (r - .5) * .9 - 1.5 + 2.4 * flake; on = 1 - ramp(p, 0, .08); q = rgb(paint) * (1 + .03 * grain + .03 * f(5, .3, .3) - .04 * r)[..., None]; q = blend(q, rgb(grime), .3 * ramp(f(6, .08, .9), .4, 2)); c = blend(c, q, on); gap = 1 - ramp(e, .003, .009); return blend(c, rgb("#1b1612"), gap * .9), .0015 * on - .006 * gap + .0004 * grain
@noted
def old_tiles(seed=3, tint="#a08377", moss=.45, fresh=.5):
    """The photo of clay tiles, darkened by lichen, with some tiles that were replaced later."""
    im = bpy.data.images.load(f"{TEXTURES}/clay_roof_tiles_02_color.jpg", check_existing=True); p = pixels(im)[..., :3]; s = max(1, p.shape[0] * 2 // PX); p = np.tile(p[::s, ::s], (2, 2, 1))[:PX, :PX]; g = p.mean(2, keepdims=True); f = lambda i, size: field(seed * 13 + i, size); c = (g * .74 + p * .26) * rgb(tint) * 1.5 * (1 + .13 * f(1, .02) + .1 * f(2, .12))[..., None]; c = blend(c, (g * rgb("#4c4a3c") * 1.5), moss * ramp(f(3, .05) + .5 * f(4, .01), .1, 1.4)); return blend(c, p * rgb("#d98a62") * 1.25, fresh * ramp(f(5, .016) + .6 * f(6, .12), .9, 1.6)), None
def spread_tiles():
    q = pixels(bpy.data.images.load(f"{TEXTURES}/clay_roof_tiles_02_normal.jpg", check_existing=True))[..., :3]; s = max(1, q.shape[0] * 2 // PX); return np.tile(q[::s, ::s], (2, 2, 1))[:PX, :PX]

# ---------------------------------------------------------------- materials: name -> (painter, metres per repeat, roughness)
AGED = {}; made_before = scenery.surface
def aged(name, metres, rough, painter): AGED[name] = (painter, metres, rough); scenery.SURFACES[name] = (None, metres, "#ffffff", {})
def surface(name):
    if name not in AGED: return made_before(name)
    m = bpy.data.materials.get(name)
    if m: return m
    painter, metres, rough = AGED[name]; LAST.clear(); c, h = painter(); scenery.NOTES.update({name: LAST[0] + [metres]} if LAST else {}); m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; b = link_color(m, picture(name, c), "#ffffff"); b.inputs["Roughness"].default_value = rough; N = m.node_tree; q = normal_map(h, metres) if h is not None else spread_tiles() if "tiles" in name else None
    if q is not None: t, k = N.nodes.new("ShaderNodeTexImage"), N.nodes.new("ShaderNodeNormalMap"); t.image = picture(name + "_normal", q, data=True); N.links.new(t.outputs[0], k.inputs[1]); N.links.new(k.outputs[0], b.inputs["Normal"])
    return m
scenery.surface = surface
PLAIN.update({"old_glass": ("#2b3432", 0, .22, {}), "pane_dusty": ("#8d8c80", 0, .55, {}), "paint_green": ("#2f5a48", 0, .55, {}), "paint_cream": ("#cfc6ab", 0, .6, {}), "paint_white_old": ("#cbc7ba", 0, .65, {}), "paint_maroon": ("#5b2420", 0, .55, {}), "iron_green": ("#33564a", .3, .55, {}), "iron_black": ("#23221f", .6, .55, {}), "iron_rust": ("#5a3a28", .3, .85, {}), "wood_black": ("#2a211b", 0, .8, {}), "wood_grey": ("#5d5347", 0, .85, {}), "wood_brown": ("#7a5f43", 0, .8, {}), "dark_room": ("#0d0c0b", 0, 1, {}), "terracotta": ("#a5512f", 0, .8, {}), "dish": ("#b9b9b2", .2, .5, {}), "box_grey": ("#7f8482", .3, .5, {}), "stone_grey": ("#8d877b", 0, .85, {}), "dome_orange": ("#b9532a", .1, .5, {}), "lead": ("#7b8483", .4, .5, {})})
aged("old_tiles", 6.8, .85, old_tiles)

# ---------------------------------------------------------------- walls
class Round:
    """Bends a wall around a corner tower: x runs along the outside of a circle, y goes inwards."""
    def __init__(self, radius): self.r = radius
    def place(self, x, y, z): a = x / self.r; r = self.r - y; return (r * math.sin(a), -r * math.cos(a), z)
    def out(self, x): a = x / self.r; return (math.sin(a), -math.cos(a), 0)
def outline(m, hole):
    """The edge of an opening from the lower left corner over the top to the lower right one."""
    x0, z0, x1, z1, *rise = hole
    if not rise or not rise[0]: return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
    n = (16, 8, 4)[m.level]; c, w = (x0 + x1) / 2, (x1 - x0) / 2; return [(x0, z0)] + [(c - w * math.cos(math.pi * i / n), z1 + rise[0] * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x1, z0)]
def facade(m, mat, width, height, holes=(), thick=.3, u=0, bend=None, back=False, detail=0, inside=None, floor=0):
    """Wall along x, outside facing -y. holes = [(x0, z0, x1, z1, rise)] from left to right; rise is the height of the arch above z1.
    floor shifts the picture up, for storeys above the first."""
    V, F, UV, NO = [], [], [], []
    def quad(p, y=0, flip=False):
        k = len(V); p = p[::-1] if flip else p
        for x, z in p: V.append(bend.place(x, y, z) if bend else (x, y, z)); UV.append((x + u, z + floor)); NO.append((np.array(bend.out(x)) * (-1 if flip else 1)) if bend else (0, 1 if flip else -1, 0))
        F.append((k, k + 1, k + 2, k + 3))
    def rect(a, b, c, d):
        if b - a < 1e-4 or d - c < 1e-4: return
        n = max(1, math.ceil((b - a) / (.45 * (1 + m.level)))) if bend else 1
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; r = [(p, c), (q, c), (q, d), (p, d)]; quad(r)
            if back: quad(r, thick, True)
    x = 0
    for h in holes:
        e = outline(m, h); rect(x, h[0], 0, height); rect(h[0], h[2], 0, h[1])
        for a, b in zip(e[1:-2], e[2:-1]):
            r = [a, b, (b[0], height), (a[0], height)]; quad(r)
            if back: quad(r, thick, True)
        x = h[2]; e = e + [e[0]]
        for a, b in zip(e, e[1:]):
            low = .003 * (a[1] == b[1] == h[1] < 1e-6); P_ = [(a[0], 0, a[1] - low), (a[0], thick, a[1] - low), (b[0], thick, b[1] - low), (b[0], 0, b[1] - low)]  # the threshold of a door lies under the floor
            m.mesh(inside or mat, [bend.place(*q) if bend else q for q in P_], [(0, 1, 2, 3)], [(q[0] + q[1] + u, q[2] + floor) for q in P_], detail)
    rect(x, width, 0, height); m.mesh(mat, V, F, UV, detail, NO, bool(bend))
def panel(m, mat, hole, y, detail=0, u=0): e = outline(m, hole); m.mesh(mat, [(a, y, b) for a, b in reversed(e)], [range(len(e))], [(a + u, b) for a, b in reversed(e)], detail)
def surround(m, mat, hole, w=.14, out=.04, detail=1, sill=False):
    """A flat band around an opening, standing `out` in front of the wall."""
    x0, z0, x1, z1, *rise = hole; big = (x0 - w, z0, x1 + w, z1 if rise and rise[0] else z1 + w, (rise[0] + w) if rise and rise[0] else 0); a, b = outline(m, hole), outline(m, big); n = len(a); V = [(p, -out, q) for p, q in a] + [(p, -out, q) for p, q in b] + [(p, .01, q) for p, q in b] + [(p, .01, q) for p, q in a]
    F = [f for i in range(n - 1) for f in ((i, n + i, n + i + 1, i + 1)[::-1], (n + i, 2 * n + i, 2 * n + i + 1, n + i + 1)[::-1], (3 * n + i, i, i + 1, 3 * n + i + 1)[::-1])]; m.mesh(mat, V, F, [(v[0] + v[1], v[2]) for v in V], detail)
    if sill: m.box(mat, ((x0 + x1) / 2, -out / 2 - .02, z0 - .045), (x1 - x0 + 2 * w + .06, out + .1, .09), detail)
def band(m, mat, x0, x1, line, bend=None, detail=0, caps=True):
    """A moulding along a wall. line = [(how far out, z)] from bottom to top."""
    n = max(1, math.ceil((x1 - x0) / (.45 * (1 + m.level)))) if bend else 1; X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; P_ = lambda x, o, z: bend.place(x, -o, z) if bend else (x, -o, z)
    for (o, z), (p, w) in zip(line, line[1:]): m.mesh(mat, [P_(x, *q) for x in X for q in ((o, z), (p, w))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], [(x, t) for x in X for t in (z, z + math.hypot(p - o, w - z))], detail)
    if caps and not bend: [m.mesh(mat, [P_(x, *q) for q in (line if x == x1 else line[::-1])], [range(len(line))], [(o, z) for o, z in (line if x == x1 else line[::-1])], detail) for x in (x0, x1)]
def sash(m, x0, z0, x1, z1, cols=2, rows=3, frame="paint_white_old", glass="old_glass", y=.12, t=.06, bar=.028, panes=(), missing=()):
    """Window with glazing bars. panes = {(col, row): material} for panes that were replaced; missing = panes without glass."""
    w, h = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; panes = dict(panes)
    for p, q in (((x0 + t / 2, y, cz), (t, .09, h)), ((x1 - t / 2, y, cz), (t, .09, h)), ((cx, y, z0 + t / 2), (w - .02, .08, t)), ((cx, y, z1 - t / 2), (w - .02, .08, t))): m.box(frame, p, q, 0 if t > .07 else 1)
    a, b = (w - 2 * t) / cols, (h - 2 * t) / rows
    for i in range(1, cols): m.box(frame, (x0 + t + a * i, y + .01, cz), (bar, .05, h - 2 * t), 1)
    for j in range(1, rows): m.box(frame, (cx, y + .011, z0 + t + b * j), (w - 2 * t, .046, bar), 1)  # 3 mm behind the upright bars, so that no two faces lie on the same spot
    if not panes and not missing or m.level == 2: m.quad(glass, (x0, y + .03, z0), (x1, y + .03, z0), (x1, y + .03, z1), (x0, y + .03, z1)); return
    m.quad("dark_room", (x0, y + .25, z0), (x1, y + .25, z0), (x1, y + .25, z1), (x0, y + .25, z1))
    for i in range(cols):
        for j in range(rows):
            if (i, j) not in missing: p, q = x0 + t + a * i, z0 + t + b * j; m.quad(panes.get((i, j), glass), (p, y + .03, q), (p + a, y + .03, q), (p + a, y + .03, q + b), (p, y + .03, q + b))
def louvres(m, x0, z0, x1, z1, mat="paint_green", y=.1, step=.09, t=.06):
    w, h = x1 - x0, z1 - z0
    if m.level == 2: m.box(mat, ((x0 + x1) / 2, y, (z0 + z1) / 2), (w - .01, .05, h - .01)); return
    m.quad("dark_room", (x0, y + .06, z0), (x1, y + .06, z0), (x1, y + .06, z1), (x0, y + .06, z1))
    for p, q in (((x0 + t / 2, y, (z0 + z1) / 2), (t, .08, h)), ((x1 - t / 2, y, (z0 + z1) / 2), (t, .08, h)), (((x0 + x1) / 2, y, z0 + t / 2), (w - .02, .07, t)), (((x0 + x1) / 2, y, z1 - t / 2), (w - .02, .07, t))): m.box(mat, p, q, 1)
    for z in np.arange(z0 + t + step / 2, z1 - t, step * (1 + (m.level == 1))):
        with m.at((x0 + x1) / 2, y + .01, z, tilt=-38 if m.level == 0 else -12): m.box(mat, (0, 0, 0), (w - 2 * t, .012, step * (.95 if m.level == 0 else 2.06)), 1)
def plank_door(m, x0, z0, x1, z1, mat, leaves=2, y=.14, frame=None, rails=(.18, .52, .86), knob="iron_black"):
    w = (x1 - x0) / leaves; h = z1 - z0
    for i in range(leaves):
        a = x0 + w * i; m.box(mat, (a + w / 2, y, (z0 + z1) / 2), (w - .012, .05, h)); [m.box(mat, (a + w / 2, y - .035, z0 + h * r), (w - .06, .03, .11), 1, "x") for r in rails]; s = 1 if i == 0 else -1; m.box(knob, (a + w / 2 + s * (w / 2 - .08), y - .06, z0 + 1.0), (.03, .05, .16), 2)
    if frame: [m.box(frame, (p, y - .022, (z0 + z1) / 2), (.08, .124, h + .08)) for p in (x0 - .0, x1 + .0)]; m.box(frame, ((x0 + x1) / 2, y - .025, z1 + .033), (x1 - x0 + .088, .13, .08), along="x")
def fan(m, x0, x1, z, rise, y, mat="iron_black", spokes=6, rings=(.42, .75), glass="dark_room"):
    """The half-round grille over an old door."""
    c, w = (x0 + x1) / 2, (x1 - x0) / 2; panel(m, glass, (x0, z, x1, z, rise), y + .05); n = 12 if m.level == 0 else 6; arc = lambda k: [(c - w * k * math.cos(math.pi * i / n), y, z + rise * k * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for k in rings: m.tube(mat, arc(k), .014, 6, 1)
    m.tube(mat, arc(.97), .026, 6, 1)
    for i in range(1, spokes): a = math.pi * i / spokes; m.tube(mat, [(c - w * .12 * math.cos(a), y, z + rise * .12 * math.sin(a)), (c - w * .97 * math.cos(a), y, z + rise * .97 * math.sin(a))], .013, 6, 1)
    m.box(mat, (c, y, z), (2 * w, .07, .07), 1)
def scroll(m, mat, x, y, z, size, turn=0, r=.018, detail=1):
    """Iron bracket: a quarter arc from a post at (x, y, z) out to a beam `size` higher, with a curl in the corner."""
    with m.at(x, y, z, turn=turn):
        m.tube(mat, [(size * (1 - math.cos(a)), 0, size * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)], r, 6, detail); c = size * .30; m.tube(mat, [(c + (.05 + .20 * size * (1 - t)) * math.cos(6.6 * t + 2.2), 0, size * .74 + (.05 + .20 * size * (1 - t)) * math.sin(6.6 * t + 2.2)) for t in np.linspace(0, 1, 16)], r * .7, 5, 2)

# ---------------------------------------------------------------- roofs
def slope(m, mat, a, b, c, d, thick=.08, under="wood_grey"):
    """One slope, a-b along the eaves, with boards below."""
    m.quad(mat, a, b, c, d); low = lambda p: (p[0], p[1], p[2] - thick)
    if (Vector(c) - Vector(d)).length > 1e-3: m.quad(under, low(b), low(a), low(d), low(c))
    else: m.mesh(under, [low(b), low(a), low(c)], [(0, 1, 2)], [(b[0], b[1]), (a[0], a[1]), (c[0], c[1])])
def eaves(m, mat, a, b, up, r=.075, step=.23, long=.34):
    """The round ends of the tiles along an edge. up = direction up the slope."""
    a, b, up = Vector(a), Vector(b), Vector(up).normalized(); n = max(1, round((b - a).length / step)); m.level or [m.tube(mat, [p - up * .06, p + up * long], r, 8, 2, uv=.5) for i in range(n) for p in [a + (b - a) * ((i + .5) / n) + Vector((0, 0, .012))]]
def skirt(m, mat, a, b, z0, c, d, z1, trim="wood_grey", sides="0123", ends=True, fascia=.16):
    """Lean-to roof around a building: outer half sizes a, b at height z0, inner ones c, d at z1. sides: 0 front, 1 right, 2 back, 3 left."""
    O = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)]; I = [(-c, -d, z1), (c, -d, z1), (c, d, z1), (-c, d, z1)]
    for k in map(int, sides):
        j = (k + 1) % 4; slope(m, mat, O[k], O[j], I[j], I[k]); q = lambda p: (p[0], p[1], p[2] - fascia / 2 - .01); m.beam(trim, q(O[k]), q(O[j]), .045, fascia); up = (Vector(I[k]) + Vector(I[j]) - Vector(O[k]) - Vector(O[j])); eaves(m, mat, O[k], O[j], up); m.tube(mat, [O[j], I[j]], .09, 8, 1, uv=.6)
def hipped(m, mat, w, d, z, rise, ridge, trim="wood_grey", fascia=.16, cap=0):
    """Hip roof around the origin with the ridge along x; cap raises a short wall of ridge tiles."""
    a, b, r = w / 2, d / 2, ridge / 2; k = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; L, R = (-r, 0, z + rise), (r, 0, z + rise)
    for i, q in enumerate([(k[0], k[1], R, L), (k[1], k[2], R, R), (k[2], k[3], L, R), (k[3], k[0], L, L)]):
        slope(m, mat, *q); p, e = q[0], q[1]; m.beam(trim, (p[0], p[1], z - fascia / 2 - .01), (e[0], e[1], z - fascia / 2 - .01), .045, fascia); eaves(m, mat, p, e, Vector(q[2]) + Vector(q[3]) - Vector(p) - Vector(e))
    for p, q in ((k[0], L), (k[1], R), (k[2], R), (k[3], L), (L, R)):
        if (Vector(p) - Vector(q)).length > .05: m.tube(mat, [p, q], .10, 8, 1, uv=.6)
    if cap: m.box(mat, (0, 0, z + rise + cap / 2), (ridge + .3, .16, cap)); m.tube(mat, [(-r - .25, 0, z + rise + cap), (r + .25, 0, z + rise + cap)], .11, 8, 1, uv=.6)

# ---------------------------------------------------------------- what grows and what was added later
def clump(m, at, size=.5, n=26, mat="leaf_round", leaf=.32, hang=0, seed=0):
    """A shrub that took root in a ledge."""
    r = np.random.default_rng(int(seed) + 91); n = max(5, n >> m.level); P_ = r.normal(0, 1, (n, 3)); P_ /= np.linalg.norm(P_, axis=1, keepdims=True); P_ *= (r.uniform(.25, 1, n) ** .6)[:, None] * size; P_[:, 1] = -np.abs(P_[:, 1]) * .8; P_[:, 2] = P_[:, 2] * .8 + size * .35
    if hang: P_[:, 2] -= r.uniform(0, 1, n) ** 1.5 * hang
    m.cards(mat, P_ + np.array(at), leaf * (1 + .35 * m.level), center=np.array(at) + np.array([0, .2, 0]))
def cable(m, mat, a, b, sag, r=.012, detail=2): a, b = Vector(a), Vector(b); m.tube(mat, [a + (b - a) * t - Vector((0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 11)], r, 5, detail)
