"""Lawang Sewu, Semarang (building A, 1907): two arcaded wings at a right angle, twin domed towers, the gabled hall, and the stained-glass stair bay.
The plan follows the outlines in OpenStreetMap; heights are measured from photos against the mapped distance between the towers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import candi
from candi import *
PLASTER, TRIM, BRICK, ROOF, COPPER, WOOD, JOINERY, FLOOR, GLASS, FRIEZE, COBBLE, IRON = MATS = ("plaster", "stone_trim", "glazed_brick", "clay_tiles", "copper_red", "wood_brown", "joinery", "floor_tiles", "stained_glass", "frieze", "cobble", "iron")
TILE.clear(); TILE.update({PLASTER: 6.0, TRIM: 3.0, BRICK: 1.6, ROOF: 4.0, COPPER: 4.0, WOOD: 1.0, JOINERY: 1.0, FLOOR: 3.0, GLASS: 1.0, FRIEZE: 1.92, COBBLE: 2.5, IRON: 1.0})
PANE, FIGURE = "window_glass", "bronze_dark"  # only in the hero model, which has real frames and slats
NOTES.clear(); NOTES.update({BRICK: ["bricks", dict(w=.2, h=.0667, colour="#c98a35", mortar="#6d5a40", seed=7, joint=.006, spread=.28, rough=.38), 1.6], COBBLE: ["rubble", dict(seed=5), 2.5], FLOOR: ["corridor", dict(seed=6), 3.0], TRIM: ["blocks", dict(wide=1.0, high=.5, colour="#8b8377", seed=8, look="stone", rough=.85), 3.0]})
# Parts of the joinery picture (u0, v0, u1, v1).
DOOR, SASH, ATTIC, ARCHED, SLIT, GLAZED = (0, 0, .5, .875), (.5, .5, .75, .95), (.5, 0, .75, .2), (.75, .5, 1, .95), (.75, 0, .85, .45), (.5, .22, .75, .48)
F0, F1, W, OFF = 1.25, 6.05, 21.4, 18.36  # floors, width of a wing, distance of the street wall from the crossing
ENDS = {-1: 52.7, 1: 31.0}  # length of the north (left) and south (right) wing

# ---------------------------------------------------------------- pictures
class Paint:
    """Flat colours and heights on a square picture, addressed from 0 to 1."""
    def __init__(self, px, colour): self.n = px; self.c = np.ones((px, px, 3)) * hexed(colour); self.h = np.zeros((px, px))
    def rect(self, x0, y0, x1, y1, colour, h=None):
        s = (slice(max(0, round(y0 * self.n)), max(0, round(y1 * self.n))), slice(max(0, round(x0 * self.n)), max(0, round(x1 * self.n)))); self.c[s] = hexed(colour)
        if h is not None: self.h[s] = h
    def shape(self, test, colour): y, x = (np.mgrid[0:self.n, 0:self.n] + .5) / self.n; self.c[test(x, y)] = hexed(colour)
def hexed(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def joinery(px):
    p = Paint(px, "#3a2a20"); wood, lit, dark, glass = "#43301f", "#59422e", "#1d140e", "#20282b"
    def frame(r, w): x0, y0, x1, y1 = r; p.rect(x0, y0, x1, y1, wood, .03); return x0 + w, y0 + w, x1 - w, y1 - w
    def panes(x0, y0, x1, y1, nx, ny, bar=.006):
        for i in range(nx):
            for j in range(ny): a = (x1 - x0) / nx; b = (y1 - y0) / ny; p.rect(x0 + i * a + bar, y0 + j * b + bar, x0 + (i + 1) * a - bar, y0 + (j + 1) * b - bar, glass, 0)
    def louvres(x0, y0, x1, y1, n):
        d = (y1 - y0) / n
        for i in range(n): y = y0 + i * d; p.rect(x0, y, x1, y + d * .28, dark, 0); p.rect(x0, y + d * .28, x1, y + d * .75, wood, .012); p.rect(x0, y + d * .75, x1, y + d, lit, .022)
    x0, y0, x1, y1 = frame(DOOR, .022)  # louvred double door under a transom light
    for a, b in ((x0, (x0 + x1) / 2), ((x0 + x1) / 2, x1)): p.rect(a + .003, y0, b - .003, .62, lit, .02); louvres(a + .025, .30, b - .025, .595, 18); p.rect(a + .025, .03, b - .025, .27, wood, .008); p.rect(a + .05, .055, b - .05, .245, lit, .018)
    panes(x0, .645, x1, y1, 4, 2); q = frame(SASH, .012); panes(*q[:3], q[1] + (q[3] - q[1]) * .62, 2, 2); panes(q[0], q[1] + (q[3] - q[1]) * .66, q[2], q[3], 4, 1); q = frame(ATTIC, .016); panes(*q, 2, 1)
    q = frame(ARCHED, .012); panes(q[0], q[1], q[2], q[1] + (q[3] - q[1]) * .56, 3, 3, .005); panes(q[0], q[1] + (q[3] - q[1]) * .60, q[2], q[3], 3, 3, .005); q = frame(SLIT, .010); louvres(*q, 16); q = frame(GLAZED, .014); panes(*q, 4, 3, .005)
    g = 1 + .05 * wave(px, .8, 61); return p.c * g[..., None], p.h
def stained(px):
    """Three lights by five rows for the tall window (left half) and three by three for the side windows (right half), with ornament drawn for this pack."""
    p = Paint(px, "#17120e"); r = np.random.default_rng(12); jewel = ["#c8352c", "#2c5fa8", "#2f8a50", "#e3b13a", "#7b3f91", "#d97b2b", "#4fa3b5"]; pale = ["#d8bd72", "#a9c08a", "#e0a95c", "#8fb4c0"]
    def light(x0, y0, x1, y1, kind):
        w, h = x1 - x0, y1 - y0; s = min(w, h); p.rect(x0, y0, x1, y1, jewel[r.integers(7)]); n = 9; m = max(2, round(n * h / w))
        for i in range(n): p.rect(x0 + i * w / n + .001, y0 + .001, x0 + (i + 1) * w / n - .001, y1 - .001, jewel[(i * 3 + kind) % 7] if i % 2 else pale[i % 4])
        for j in range(m): p.rect(x0 + .001, y0 + j * h / m + .001, x1 - .001, y0 + (j + 1) * h / m - .001, jewel[(j * 2 + kind) % 7] if j % 2 else pale[j % 4])
        b = s * .13; a0, b0, a1, b1 = x0 + b, y0 + b, x1 - b, y1 - b; p.rect(a0, b0, a1, b1, "#17120e"); p.rect(a0 + .002, b0 + .002, a1 - .002, b1 - .002, pale[kind % 4]); cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, s * .30; box = lambda x, y: (x > a0) & (x < a1) & (y > b0) & (y < b1)
        if kind == 9:  # robed figure
            col = jewel[4 if cx < .25 else 1]; p.rect(a0 + .002, b0 + .002, a1 - .002, b0 + h * .22, "#3f8f55"); p.shape(lambda x, y: box(x, y) & (np.abs(x - cx) < s * (.10 + .20 * np.clip((y1 - h * .32 - y) / (h * .6), 0, 1))) & (y < y1 - h * .32), col); p.shape(lambda x, y: box(x, y) & (np.abs(x - cx) < s * .06) & (y < y1 - h * .34), "#e8c65a"); p.shape(lambda x, y: np.hypot(x - cx, (y - (y1 - h * .26))) < s * .15, "#8a4a20"); p.shape(lambda x, y: np.hypot(x - cx, (y - (y1 - h * .27))) < s * .10, "#efc9a4"); return
        c1, c2 = jewel[(kind * 2 + 1) % 7], jewel[(kind * 3 + 4) % 7]
        for k in range(-3, 4): p.shape(lambda x, y: box(x, y) & (np.abs((x - cx) - (y - cy) * .9 - k * s * .42) < .0016), "#6d6a58"); p.shape(lambda x, y: box(x, y) & (np.abs((x - cx) + (y - cy) * .9 - k * s * .42) < .0016), "#6d6a58")
        A = lambda x, y: np.arctan2(y - cy, x - cx); D = lambda x, y: np.hypot(x - cx, y - cy)
        if kind % 4 == 0: p.shape(lambda x, y: D(x, y) < R * (.72 + .28 * np.cos(6 * A(x, y))), "#17120e"); p.shape(lambda x, y: D(x, y) < R * (.62 + .28 * np.cos(6 * A(x, y))), c1); p.shape(lambda x, y: D(x, y) < R * .28, "#f0d264")
        elif kind % 4 == 1: p.shape(lambda x, y: (np.abs(x - cx) < R * .8 * np.sqrt(np.clip((y - cy + R * 1.15) / (R * 1.3), 0, 1))) & (np.abs(y - cy) < R * 1.1), "#17120e"); p.shape(lambda x, y: (np.abs(x - cx) < R * .68 * np.sqrt(np.clip((y - cy + R * 1.0) / (R * 1.2), 0, 1))) & (np.abs(y - cy) < R), c1); p.shape(lambda x, y: (np.abs(x - cx) < R * .12) & (np.abs(y - cy) < R * .8), "#f0d264")
        elif kind % 4 == 2: p.shape(lambda x, y: D(x, y) < R, "#17120e"); p.shape(lambda x, y: (D(x, y) < R * .9) & (D(x, y) > R * .66), c2); p.shape(lambda x, y: (D(x, y) < R * .66) & (np.abs(np.sin(4 * A(x, y))) > .3), "#e6cf8c"); p.shape(lambda x, y: D(x, y) < R * .2, c1)
        else: [p.shape(lambda x, y: (((x - cx - R * .42 * math.cos(q)) ** 2 + (y - cy - R * .42 * math.sin(q)) ** 2) < (R * .40) ** 2), c) for q, c in ((.8, "#2f8a50"), (2.35, "#3f9f5c"), (3.93, "#2f8a50"), (5.5, "#3f9f5c"))]; p.shape(lambda x, y: D(x, y) < R * .3, c1)
    for i in range(3):
        for j in range(5): light(i / 6 + .005, j / 5 + .005, (i + 1) / 6 - .005, (j + 1) / 5 - .005, 9 if j == 0 and i != 1 else int(r.integers(0, 8)))
        for j in range(3): light(.5 + i / 6 + .005, j / 3 + .006, .5 + (i + 1) / 6 - .005, (j + 1) / 3 - .006, int(r.integers(0, 8)))
    return p.c
def rows(px, nx, ny, seed, joint, shift=.5):
    """Even bricks or tiles: number, position within the tile, and distance to the joint in pixels."""
    y, x = np.mgrid[0:px, 0:px]; a, b = px / nx, px / ny; j = (y // b).astype(int); X = (x + (j % 2) * shift * a) % px; i = (X // a).astype(int) % nx; fx, fy = X / a % 1, y / b % 1; return j * nx + i, fx, fy, np.minimum(np.minimum(fx, 1 - fx) * a, np.minimum(fy, 1 - fy) * b) / joint
def surfaces(level):
    for old in [m for m in bpy.data.materials if m.name.split(".")[0] in MATS]: bpy.data.materials.remove(old)
    for old in [i for i in bpy.data.images if i.name.split(".")[0].replace("_normal", "") in MATS]: bpy.data.images.remove(old)
    S = lambda *n: n[min(level, len(n) - 1)]
    def make(n, colour, height=None, metres=1, rough=.8, metal=0.0, glow=0, both=False, flat=None):
        m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; m.use_backface_culling = not both; v = T.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Color"; x = T.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; T.links.new(v.outputs[0], x.inputs[7]); T.links.new(x.outputs[2], b.inputs["Base Color"])
        if flat: x.inputs[6].default_value = (*to_linear(flat), 1); return
        t = T.nodes.new("ShaderNodeTexImage"); t.image = image(n, colour); T.links.new(t.outputs[0], x.inputs[6])
        if glow: T.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
        if height is not None and level < 2: q = T.nodes.new("ShaderNodeTexImage"); q.image = image(n + "_normal", normals(height, metres / height.shape[1]), True); N = T.nodes.new("ShaderNodeNormalMap"); T.links.new(q.outputs[0], N.inputs["Color"]); T.links.new(N.outputs[0], b.inputs["Normal"])
    px = S(1024, 512, 128); g = 1 + .022 * wave(px, 1.3, 1) + .012 * wave(px, .5, 2); make(PLASTER, hexed("#ebe8df") * g[..., None], rough=.85)
    px = S(512, 256, 128); g = 1 + .07 * wave(px, 1.1, 3) + .06 * wave(px, .3, 4); make(TRIM, hexed("#8b8377") * g[..., None], .0016 * wave(px, .5, 4), 3.0, .85)
    i, fx, fy, d = rows(px, 8, 24, 5, 1.6 * px / 512); r = np.random.default_rng(5); e = np.clip(d, 0, 1); c = hexed("#c98a35") * (r.uniform(.84, 1.12, 192)[i] * (1 + .03 * wave(px, .6, 6)))[..., None]; make(BRICK, c * e[..., None] + hexed("#6d5a40") * (1 - e[..., None]), .006 * e, 1.6, .35)
    px = S(1024, 512, 256); i, fx, fy, d = rows(px, 18, 13, 7, 1.5 * px / 1024, 0); c = hexed("#ae5c39") * (r.uniform(.80, 1.12, 234)[i] * (1 + .08 * wave(px, 1.2, 8) + .04 * wave(px, .4, 9)))[..., None]; dark = np.clip(1 - fy * 6, 0, 1) * .45 + np.clip(np.abs(fx - .5) * 2 - .78, 0, 1) * 1.4; k = np.clip(wave(px, 1.3, 10) - .8, 0, 1)[..., None] * .35; c = c * (1 - k) + hexed("#5b4a40") * k; make(ROOF, c * np.clip(1 - dark, .35, 1)[..., None], .035 * np.sin(np.pi * fx) ** .7 + .03 * (1 - fy), 4.0, .8)
    c, h = joinery(S(1024, 512, 256)); make(JOINERY, c, h * .6, 1.9 / .5, .45)
    if level < 2:
        px = S(512, 256); y, x = (np.mgrid[0:px, 0:px] + .5) / px; q = np.minimum(x, 1 - x) * 3.0; c = np.ones((px, px, 3)) * hexed("#d9d4c4"); k = (np.floor(y * 20) % 2 == 0)  # corridor floor: cream tiles between stepped red and black borders
        c[q < 1.0] = hexed("#8f9088"); c[(q < 1.0) & (q > .85) & k] = hexed("#e4dfd0"); c[(q < .85) & (q > .70) & ~k] = hexed("#e4dfd0"); c[(q < .85) & (q > .70) & k] = hexed("#a9482c"); c[q < .70] = hexed("#a9482c"); c[(q < .58) & (q > .53)] = hexed("#9d9c94"); c[(q < .38) & (q > .23) & k] = hexed("#2c2826"); c[q < .23] = hexed("#2c2826"); c[q < .08] = hexed("#7d766b")
        j = np.minimum(np.abs((x * 20) % 1 - .5), np.abs((y * 20) % 1 - .5)); j = np.clip((.5 - np.maximum(np.abs((x * 20) % 1 - .5), np.abs((y * 20) % 1 - .5))) * 20, 0, 1); make(FLOOR, c * (.72 + .28 * j)[..., None] * (1 + .03 * wave(px, .9, 14))[..., None], None, 3, .3)
    make(GLASS, stained(4096 if FINE and not level else S(1024, 512, 128)), rough=.2, glow=.30); px = 1024 if FINE and not level else S(256, 128, 64); y, x = (np.mgrid[0:px, 0:px] + .5) / px; c = np.ones((px, px, 3)) * hexed("#ece9e0"); c[(np.abs((x * 8) % 1 - .5) < .24) & (np.abs(y - .5) < .24)] = hexed("#2b3036"); c[(y < .13) | (y > .87)] = hexed("#c98a35"); make(FRIEZE, c, rough=.4)
    px = S(384, 192, 96); y, x = (np.mgrid[0:px, 0:px] + .5) / px; q = np.random.default_rng(15).random((85, 2)); D = np.full((px, px), 9.); D2 = D.copy(); at = np.zeros((px, px), int)
    for n, (a, b) in enumerate(q): t = np.hypot(np.abs((x - a + .5) % 1 - .5), np.abs((y - b + .5) % 1 - .5)); m = t < D; D2 = np.where(m, D, np.minimum(D2, t)); at[m] = n; D = np.where(m, t, D)
    e = np.clip((D2 - D) * 22, 0, 1); c = hexed("#6b665f") * (np.random.default_rng(16).uniform(.65, 1.25, 85)[at] * (1 + .06 * wave(px, .6, 17)))[..., None]; make(COBBLE, c * e[..., None] + hexed("#3b3833") * (1 - e[..., None]), .04 * e ** .5, 2.5, .85)
    if FINE: make(PANE, None, rough=.06, flat="#1b2326"); make(FIGURE, None, rough=.55, metal=.6, flat="#34383a"); TILE.update({PANE: 1.0, FIGURE: 1.0})
    make(COPPER, None, rough=.5, metal=.15, flat="#a3493a"); make(WOOD, None, rough=.6, flat="#3f2d20"); make(IRON, None, rough=.6, metal=.2, flat="#7f7d78")
class House(Temple):
    def __init__(self, level): self.level, self.parts, self.copies = level, {}, []; surfaces(level)

# ---------------------------------------------------------------- windows and doors of the hero model
def joiner(k, part, cx, w, b, t, rise, y, n):
    """A window or door made of wood and glass, in place of its picture. y = the plane of the picture."""
    l, r, half, spring = cx - w / 2, cx + w / 2, w / 2, t - rise; roof = lambda x: spring + rise * math.sqrt(max(0, 1 - ((x - cx) / half) ** 2)) if rise else t; side = lambda z: half * math.sqrt(max(0, 1 - ((z - spring) / rise) ** 2)) if rise and z > spring else half
    beam = lambda x0, x1, z0, z1, out=.05, back=.03, m=WOOD: k.box(m, x0, x1, y - out, y + back, z0, z1, "b") if x1 - x0 > .004 and z1 - z0 > .004 else None; f = min(.075, w * .09)
    top = curve(cx, w, t, rise, n); pts = [(l, y + .012, b), (r, y + .012, b)] + [(p[0], y + .012, p[1]) for p in top]; k.tri(PANE, [(pts[0], pts[i], pts[i + 1]) for i in range(1, len(pts) - 1)])
    beam(l, l + f, b, spring if rise else t); beam(r - f, r, b, spring if rise else t); beam(l + f, r - f, b, b + f * 1.2)
    if rise: band(k, cx, w - 2 * f, t - f, rise - f, 0, f, y + .03, WOOD, n, out=.08); i = curve(cx, w - 2 * f, t - f, rise - f, n); k.quad(WOOD, [[(p[0], y - .05, p[1]), (q[0], y - .05, q[1]), (q[0], y + .03, q[1]), (p[0], y + .03, p[1])][::-1] for p, q in zip(i, i[1:])], T=.8)
    else: beam(l + f, r - f, t - f, t)
    x0, x1, z0, z1 = l + f, r - f, b + f * 1.2, t - f
    def panes(a, c, lo, hi, nx, nz, bar=.032):
        for i in range(1, nx): x = a + (c - a) * i / nx; beam(x - bar / 2, x + bar / 2, lo, min(hi, roof(x) - f * .5), .030, .012)
        for j in range(1, nz): z = lo + (hi - lo) * j / nz; s = side(z) - f * .5; beam(max(a, cx - s), min(c, cx + s), z - bar / 2, z + bar / 2, .028, .012)
    def rail(z, high=.07): s = side(z) - f * .5; beam(max(x0, cx - s), min(x1, cx + s), z - high / 2, z + high / 2, .055, .02)
    def slats(a, c, lo, hi, pitch=.052):
        m = max(1, round((hi - lo) / pitch)); d = (hi - lo) / m; Q = []
        for i in range(m): z = lo + i * d; Q += [[(a, y - .036, z + .004), (c, y - .036, z + .004), (c, y - .036, z + .013), (a, y - .036, z + .013)], [(a, y - .036, z + .013), (c, y - .036, z + .013), (c, y + .004, z + d + .006), (a, y + .004, z + d + .006)]]
        k.quad(WOOD, Q, T=[(1, 1, 1, 1), (.95, .95, .45, .45)] * m)
    H = z1 - z0; at = lambda v: z0 + H * v
    if part == DOOR:
        cut = at(.722); rail(cut, .10); panes(x0, x1, cut + .05, z1, 4, 2)
        for a, c in ((x0, cx - .004), (cx + .004, x1)):
            s = .085; beam(a, a + s, z0, cut - .05, .044); beam(c - s, c, z0, cut - .05, .044); beam(a + s, c - s, z0, z0 + .10, .044); beam(a + s, c - s, at(.315) - .05, at(.315) + .05, .044); beam(a + s, c - s, cut - .14, cut - .05, .044); slats(a + s, c - s, at(.315) + .05, cut - .14); beam(a + s, c - s, z0 + .10, at(.315) - .05, .012); beam(a + s + .05, c - s - .05, z0 + .15, at(.315) - .10, .026)
        k.box(IRON, cx + .05, cx + .075, y - .085, y - .044, at(.36), at(.40), "b")
    elif part == SASH: rail(at(.635)); panes(x0, x1, z0, at(.635), 2, 2); panes(x0, x1, at(.635), z1, 4, 1); beam(cx - .035, cx + .035, z0, at(.635), .045)
    elif part == ARCHED: rail(at(.58)); panes(x0, x1, z0, at(.58), 3, 3); panes(x0, x1, at(.58), t, 3, 3)
    elif part == ATTIC: panes(x0, x1, z0, z1, 2, 1, .045)
    elif part == GLAZED: panes(x0, x1, z0, z1, 4, 3, .026)
    else: slats(x0, x1, z0, z1, .06)
# ---------------------------------------------------------------- walls; everything faces -Y at y = 0, with the inside at +y
def curve(cx, w, zt, rise, n): return [(cx + w / 2 * math.cos(t), zt - rise + rise * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] if rise else [(cx + w / 2, zt), (cx - w / 2, zt)]
def wall(k, x0, x1, z0, z1, holes=(), y=0.0, depth=.3, mat=PLASTER, n=8, T=(.92, 1), rim=None):
    """holes, from left to right: (centre, width, bottom, top, rise of the arch, filling). The filling is None for an open arch, a material, or a part of the joinery picture."""
    x = x0; q = lambda a, b, c, d: k.quad(mat, [[(a, y, c), (b, y, c), (b, y, d), (a, y, d)]], T=[(T[0], T[0], T[1], T[1])]) if b - a > 1e-4 and d - c > 1e-4 else None
    for cx, w, b, t, rise, fill in holes:
        l, r = cx - w / 2, cx + w / 2; q(x, l, z0, z1); q(l, r, z0, b); top = curve(cx, w, t, rise, n)
        k.quad(mat, [[(p[0], y, p[1]), (s[0], y, s[1]), (s[0], y, z1), (p[0], y, z1)][::-1] for p, s in zip(top, top[1:])]); edge = [(l, b), (r, b)] + top; edge = [p for i, p in enumerate(edge) if math.dist(p, edge[i - 1]) > 1e-6]; pairs = [(p, s) for p, s in zip(edge, edge[1:] + edge[:1]) if b > z0 + 1e-4 or p[1] + s[1] > 2 * b + 1e-4]  # no sill where the floor runs through
        k.quad(rim or mat, [[(p[0], y, p[1]), (s[0], y, s[1]), (s[0], y + depth, s[1]), (p[0], y + depth, p[1])][::-1] for p, s in pairs], T=[(.95, .95, .6, .6)[::-1]] * len(pairs))
        if FINE and isinstance(fill, tuple): joiner(k, fill, cx, w, b, t, rise, y + depth, n)
        elif fill is not None:
            pts = np.array([(p[0], y + depth, p[1]) for p in edge]); mt, rc = (JOINERY, fill) if isinstance(fill, tuple) else (fill, None); tri = np.array([(0, i, i + 1) for i in range(1, len(pts) - 1)]); u = (pts[:, 0] - l) / w; v = (pts[:, 2] - b) / (t - b); UV = np.stack([rc[0] + u * (rc[2] - rc[0]), rc[1] + v * (rc[3] - rc[1])], 1) if rc else None; k.tri(mt, pts[tri], None if UV is None else UV[tri], T=.9)
        x = r
    q(x, x1, z0, z1)
def band(k, cx, w, zt, rise, grow, width, y, mat=TRIM, n=8, out=.04, legs=0):
    """Raised line around an arch, standing out from the wall at y."""
    a = curve(cx, w + 2 * grow, zt + grow, rise + grow, n); b = curve(cx, w + 2 * (grow + width), zt + grow + width, rise + grow + width, n); f = y - out
    if legs: a = [(a[0][0], a[0][1] - legs)] + a + [(a[-1][0], a[-1][1] - legs)]; b = [(b[0][0], b[0][1] - legs)] + b + [(b[-1][0], b[-1][1] - legs)]
    k.quad(mat, [[(p[0], f, p[1]), (P[0], f, P[1]), (Q[0], f, Q[1]), (q[0], f, q[1])] for p, q, P, Q in zip(a, a[1:], b, b[1:])]); k.quad(mat, [[(P[0], f, P[1]), (P[0], y, P[1]), (Q[0], y, Q[1]), (Q[0], f, Q[1])] for P, Q in zip(b, b[1:])], T=.85)
def frieze(k, x0, x1, z, y, h=.34, out=.06):
    n = max(1, round((x1 - x0) / 1.92)); f = y - out; k.quad(FRIEZE, [[(x0, f, z), (x1, f, z), (x1, f, z + h), (x0, f, z + h)]], [[(0, 0), (n, 0), (n, 1), (0, 1)]]); k.box(TRIM, x0, x1, f - .06, y, z + h, z + h + .16, "bulr", foot=.7); k.quad(PLASTER, [[(x0, y, z), (x1, y, z), (x1, f, z), (x0, f, z)]], T=.6)
def blocks(k, cx, w, zs, y, level, size=(.34, .26), out=.035):
    """Stone blocks beside an opening."""
    if level < 2:
        for z in zs:
            for s in (-1, 1): a = cx + s * w / 2; k.box(TRIM, *sorted((a, a + s * size[0])), y - out, y, z, z + size[1], "bu" if level == 0 else "butlr", foot=.9)
def stairs(k, x0, x1, y, way):
    """Five steps up to the ground floor, ending at y. way: -1 when they start in front of it, 1 when they start behind."""
    for j in range(5): a = sorted((y + way * .34 * (5 - j), y + way * .34 * (4 - j) if j < 4 else y - way * .3)); k.box(TRIM, x0, x1, *a, 0, F0 * (j + 1) / 5 - .004, "bu" if way < 0 else "fu", foot=.8)
def finial(k, x, y, z, s=1.0, level=0):
    """Corner pedestal with a rounded stone cap."""
    k.box(TRIM, x - .34 * s, x + .34 * s, y - .34 * s, y + .34 * s, z, z + .75 * s, "u", foot=.8)
    if level < 2: k.lathe(TRIM, [(.46 * s, z + .75 * s, .8), (.46 * s, z + .88 * s), (.30 * s, z + .95 * s), (.36 * s, z + 1.12 * s), (.22 * s, z + 1.28 * s), (.05 * s, z + 1.36 * s)] if level == 0 else [(.42 * s, z + .75 * s, .8), (.05 * s, z + 1.36 * s)], 10 if level == 0 else 5, x=x, y=y, cap=False)
def balustrade(k, x0, x1, y, z, level, posts=True, h=.95, solid=False):
    if level == 2: k.box(TRIM if solid else PLASTER, x0, x1, y - .1, y + .1, z, z + h, "u"); return
    k.box(TRIM, x0, x1, y - .14, y + .14, z, z + .16, "u"); k.box(TRIM, x0, x1, y - .16, y + .16, z + h - .14, z + h, foot=.75); n = max(1, round((x1 - x0) / .42)); d = (x1 - x0) / n
    if level == 1: k.box(TRIM if solid else PLASTER, x0, x1, y - .05, y + .05, z + .16, z + h - .14, "tu", T=.85); return
    m = TRIM if solid else PLASTER
    for i in range(n): c = x0 + (i + .5) * d; k.box(m, c - .07, c + .07, y - .07, y + .07, z + .16, z + h - .14, "tu"); k.box(m, c - .13, c + .13, y - .09, y + .09, z + h - .32, z + h - .22, "", foot=.8)

# ---------------------------------------------------------------- wings
def arcade_bay(L, b):
    """One bay of a wing: an open arch below and a loggia above. The roof over the loggia is made for the whole wing."""
    k = Kit(); h = b / 2; w = b - .95; n = (10, 5, 2)[L]; t = .55
    k.box(COBBLE, -h, h, -.18, t, 0, .75, "bulr", foot=.7); k.box(TRIM, -h, h, -.22, t, .75, .92, "bulr", foot=.8); k.box(BRICK, -h, h, -.02, .30, .92, 2.0, "ulr" if L == 0 else "ulrb"); 
    if L < 2: k.box(TRIM, -w / 2, w / 2, -.08, .38, 2.0, 2.14, "ulr", foot=.8)
    wall(k, -h, h, .92, 5.55, [(0, w, 2.0, 5.0, 1.15, None)], 0, t, n=n); k.quad(PLASTER, [[(p, t, a), (q, t, a), (q, t, c), (p, t, c)][::-1] for p, q, a, c in ((-h, -w / 2, F0, 5.55), (w / 2, h, F0, 5.55))], T=.75)
    top = curve(0, w, 5.0, 1.15, n); k.quad(PLASTER, [[(p[0], t, p[1]), (s[0], t, s[1]), (s[0], t, 5.55), (p[0], t, 5.55)] for p, s in zip(top, top[1:])], T=.7)
    for s in (-1, 1):
        a = lambda p, q: sorted((s * p, s * q))
        if L < 2: k.box(TRIM, *a(w / 2 - .06, h), -.07, t + .06, 3.62, 3.86, "u" if L == 0 else "ub", foot=.8); k.box(TRIM, *a(w / 2 - .05, h), -.06, t + .05, 2.0, 2.45, "u", foot=.85); k.box(BRICK, *a(w / 2 - .015, h), -.02, t + .02, 3.44, 3.62, "tu"); k.box(BRICK, *a(w / 2 - .015, h), -.02, t + .02, 2.45, 2.63, "tu")
        # first floor pier
        k.box(PLASTER, *a(h - .30, h), .05, .60, F1 + .2, 8.75, "tu", foot=.95)
        if L < 2: k.box(TRIM, *a(h - .38, h), -.03, .68, F1 + .2, F1 + .55, "u", foot=.85); k.box(BRICK, *a(h - .33, h), .02, .63, F1 + .55, F1 + .68, "tu"); k.box(BRICK, *a(h - .33, h), .02, .63, 8.32, 8.42, "tu"); k.box(TRIM, *a(h - .42, h), -.08, .74, 8.42, 8.66, "u", foot=.7)
        if L == 0: k.box(TRIM, *a(h - .58, h), -.02, .66, 8.66, 8.85, "t", foot=.6)
    if L == 0:
        band(k, 0, w, 5.0, 1.15, .24, .07, 0, BRICK, n, .02)
        k.box(TRIM, h - .13, h, -.42, 0, 5.05, 5.24, "b", foot=.6); k.box(TRIM, -h, -h + .13, -.42, 0, 5.05, 5.24, "b", foot=.6)
    frieze(k, -h, h, 5.55, 0); k.box(TRIM, -h, h, -.14, .8, F1, F1 + .2, "ulr" if L == 0 else "ulrb", foot=.8)
    k.box(WOOD, -h, h, .18, .46, 8.85, 9.08, "lr" if L == 0 else "lrtb"); return k
def back_bay(L, b):
    """The room wall behind one bay, with a louvred door on both floors."""
    k = Kit(); h = b / 2; d = .18
    if L == 2: wall(k, -h, h, F0, 5.6); wall(k, -h, h, F1, 10.0); k.quad(JOINERY, [[(-.95, -.02, z), (.95, -.02, z), (.95, -.02, z + 3), (-.95, -.02, z + 3)] for z in (F0, F1)], [[(DOOR[0], DOOR[1]), (DOOR[2], DOOR[1]), (DOOR[2], DOOR[3]), (DOOR[0], DOOR[3])]] * 2); return k
    wall(k, -h, h, F0, 5.6, [(0, 1.9, F0, F0 + 3.3, 0, DOOR)], 0, d, T=(.8, .8)); wall(k, -h, h, F1, 10.0, [(0, 1.8, F1, F1 + 2.9, 0, DOOR)], 0, d, T=(.85, .8))
    for z, w in ((F0, 1.9), (F1, 1.8)):
        for s in (-1, 1): a = sorted((s * w / 2, s * h)); k.box(BRICK, *a, -.03, 0, z + .16, z + (1.05 if z < 2 else .55), "bulr", T=.9); k.box(TRIM, *a, -.04, 0, z, z + .16, "bulr", T=.8)
    return k
def roof_pipe(k, x, L, eave, high, down=True):
    """Rain pipe from the main gutter, over the lower roof, and down the wall."""
    if L == 2: return
    n = 6 if L == 0 else 3; rod(k, IRON, (x, 2.85, high + 1.1), (x, 2.62, high + .22), .06, n); rod(k, IRON, (x, 2.62, high + .20), (x, eave[0] + .15, eave[1] + .16), .065, n)
    if down: rod(k, IRON, (x, eave[0] + .05, eave[1]), (x, -.22, eave[1] - .55), .055, n); rod(k, IRON, (x, -.22, eave[1] - .55), (x, -.22, .1), .055, n)
def rod(k, mat, a, b, r, n=6, T=1.0):
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.linspace(0, 2 * math.pi, n + 1); N = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w; A, B = a + r * N, b + r * N; k.quad(mat, np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), None, np.stack([N[:-1], N[1:], N[1:], N[:-1]], 1), T)
def clerestory(L, b, dormer):
    """One bay of the attic wall between the lower and the main roof: three small windows, or a dormer between two stone posts."""
    k = Kit(); h = b / 2; z0, z1 = 10.7, 12.25
    if L == 2: wall(k, -h, h, z0, z1); k.quad(JOINERY, [[(-1.2, -.02, 11.2), (1.2, -.02, 11.2), (1.2, -.02, 11.95), (-1.2, -.02, 11.95)]], [[(ATTIC[0], ATTIC[1]), (ATTIC[2], ATTIC[1]), (ATTIC[2], ATTIC[3]), (ATTIC[0], ATTIC[3])]]); return k
    if not dormer: wall(k, -h, h, z0, z1, [(x, .82, 11.28, 11.92, 0, ATTIC) for x in (-1.12, 0, 1.12)], 0, .16); [k.box(TRIM, x - .50, x + .50, -.06, 0, 11.20, 11.28, "bu") for x in (-1.12, 0, 1.12)] if L == 0 else None; return k
    wall(k, -h, h, z0, z1); f = -.42; wall(k, -1.15, 1.15, z0, 12.72, [(x, .74, 11.25, 12.35, 0, GLAZED) for x in (-.48, .48)], f, .14); k.box(PLASTER, -1.15, 1.15, f + .01, 1.3, z0, 12.72, "fub"); k.box(TRIM, -1.0, 1.0, f - .08, 1.2, 12.72, 12.86, "u", foot=.7)
    if L == 0: k.box(TRIM, -.95, .95, f - .07, f, 11.15, 11.25, "b", foot=.8); k.box(TRIM, -.95, .95, f - .03, f, 12.35, 12.52, "bu")
    for s in (-1, 1): k.box(PLASTER, *sorted((s * .95, s * 1.38)), f - .14, f + .45, z0, 12.85, "u"); k.box(TRIM, *sorted((s * .90, s * 1.43)), f - .20, f + .50, 12.85, 13.05, "", foot=.7); k.box(TRIM, *sorted((s * .98, s * 1.35)), f - .11, f + .41, 13.05, 13.22, "u")
    return k
def slope(k, mat, pts, thick=.0, under=WOOD, T=1.0):
    """Flat roof surface seen from above, with its underside."""
    P = np.array(pts, float); n = sum(np.cross(P[i - 1] - P[0], P[i] - P[0]) for i in range(2, len(P))); P = P if n[2] > 0 else P[::-1]; k.fan(mat, P, T)
    if thick: k.fan(under, (P - (0, 0, thick))[::-1], .75)
def world(side, s, u, z): v = u - OFF; x, y = -.70711 * s + .70711 * v, .70711 * s + .70711 * v; return (x if side < 0 else -x, y, z)
def facade(side, face, s, u):
    turn = {"street": -45, "court": 135, "end": -135}[face]; x, y, _ = world(side, s, u, 0); return spin(x, y, 0, turn if side < 0 else -turn)
def wing(b, side):
    L = b.level; name = "north" if side < 0 else "south"; end = ENDS[side]; W_ = lambda s, u, z: world(side, s, u, z); street = (-1.45, end); court = (5.44, end); part = f"wing_{name}"; k = b.part(part); roof = b.part("roofs"); D = 3.0
    runs = [("street", *street, 0), ("court", *court, W), ("end", 0, W, None)]; pipes = Kit(); roof_pipe(pipes, 0, L, (-1.05, 8.95), 10.75)
    for face, a, c, u in runs:
        n = round((c - a) / 4.15); w = (c - a) / n; at = [a + (i + .5) * w for i in range(n)]; spot = (lambda s: facade(side, face, s, u)) if face != "end" else (lambda s: facade(side, "end", end, s)); skip = {n - 3} if face == "street" else set()
        b.copy(part, f"{name}_{face}_bay", arcade_bay(L, w), [spot(s) for i, s in enumerate(at) if i not in skip]); inner = lambda d: (lambda s: facade(side, face, s, D if face == "street" else W - D)) if face != "end" else (lambda s: facade(side, "end", end - D, s))
        good = [s for s in at if (s < end - D if face != "end" else D < s < W - D)]; b.copy(part, f"{name}_{face}_rooms", back_bay(L, w), [inner(D)(s) for s in good])
        lo = a if face != "end" else D; hi = end - D if face != "end" else W - D; first, last = good[0] - w / 2, good[-1] + w / 2  # plain wall where the bays do not reach the corner
        for p, q in ((lo, first), (last, hi)):
            if q - p > .02:
                f = Kit(); m = (p + q) / 2; j = (q - p) / 2; wall(f, -j, j, F0, 5.6, T=(.8, .8)); wall(f, -j, j, F1, 10.0, T=(.8, .8)); k.stamp(f, [inner(D)(m)], shift=False)
        odd = [s for i, s in enumerate(at) if i % 2 == 1 and good[0] <= s <= good[-1]]; even = [s for s in good if s not in odd]; b.copy(part, f"{name}_{face}_dormer", clerestory(L, w, True), [inner(D)(s) for s in odd]); b.copy(part, f"{name}_{face}_attic", clerestory(L, w, False), [inner(D)(s) for s in even])
        for p, q in ((lo, first), (last, hi)):
            if q - p > .02: f = Kit(); j = (q - p) / 2; wall(f, -j, j, 10.0, 12.25); k.stamp(f, [inner(D)((p + q) / 2)], shift=False)
        wide = Kit()  # every third pier is broad and carries a rain pipe
        if L < 2:
            wide.box(PLASTER, -.62, .62, .04, .61, F1 + .2, 8.75, "tu", foot=.95); wide.box(TRIM, -.72, .72, -.05, .70, F1 + .2, F1 + .55, "u", foot=.85); wide.box(TRIM, -.76, .76, -.10, .76, 8.42, 8.66, "u", foot=.7); wide.stamp(pipes, [spin()], shift=False); g = [a + i * w for i in range(1, n) if i % 3 == (1 if face != "end" else 2)]; b.copy(part, f"{name}_{face}_broad_pier", wide, [spot(s) for s in g if not (face == "street" and any(abs(s - at[i]) < w * .6 for i in skip))])
    # Corner piers.
    for u, face in ((0, "street"), (W, "court")):
        x, y, _ = W_(end, u, 0); c = Kit(); c.box(PLASTER, -.8, .8, -.8, .8, F1 + .2, 8.75, "tu"); c.box(PLASTER, -.85, .85, -.85, .85, .92, 5.55, "tu"); c.box(COBBLE, -1.0, 1.0, -1.0, 1.0, 0, .75, "tu", foot=.7); c.box(TRIM, -1.02, 1.02, -1.02, 1.02, .75, .92, "u"); c.box(TRIM, -.9, .9, -.9, .9, F1 + .2, F1 + .55, "u"); c.box(PLASTER, -.87, .87, -.87, .87, 5.5, 5.9, "tu"); c.box(TRIM, -.96, .96, -.96, .96, 5.89, F1 + .2, "u", foot=.7); c.box(TRIM, -.95, .95, -.95, .95, 8.42, 8.72, "u", foot=.7)
        x, y, _ = W_(end - .78, .78 if u == 0 else W - .78, 0); k.stamp(c, [spin(x, y, 0, 45)], shift=False)
    # Floors and ceilings of the galleries.
    def deck(p, z, mat, up): q = np.array([W_(s, u, z) for s, u in p]); n = np.cross(q[1] - q[0], q[2] - q[0])[2]; o = (n > 0) != up; uv = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); l = np.linalg.norm(q[2] - q[1]) / 3; uv[2:, 1] = l; q, uv = (q[::-1], uv[::-1]) if o else (q, uv); k.quad(mat, [q], [uv] if mat == FLOOR else None, T=.95 if up else .75)
    fl = FLOOR if L < 2 else TRIM
    for z, up, m in ((F0, True, fl), (F1, True, fl), (5.6, False, PLASTER)):
        for s0, s1, u0, u1 in ((street[0], end - D, 0, D + .2), (court[0], end - D, W - D - .2, W)): deck([(s0, u0), (s0, u1), (s1, u1), (s1, u0)], z, m, up)
        deck([(end - D, 0), (end, 0), (end, W), (end - D, W)], z, m, up)
        deck([(end - D - .2, D + .2), (end - D, D + .2), (end - D, W - D - .2), (end - D - .2, W - D - .2)], z, m, up)
    if L == 0:
        for s0, s1, u0 in ((street[0], end - D, 0), (court[0], end - D, W - D)):
            for s in np.arange(s0 + 1.2, s1, 2.08): f = Kit(); f.box(WOOD, -.09, .09, .5, D, 5.38, 5.6, "tbf"); k.stamp(f, [facade(side, "street" if u0 == 0 else "court", s, 0 if u0 == 0 else W)], shift=False)
    # Lower roof around the wing, then the main roof with its hip.
    e, z0, z1, o = 1.05, 8.98, 10.95, .05; A = lambda s, u: W_(s, u, z0); B = lambda s, u: W_(s, u, z1); i = D + .02
    for q in ([A(street[0], -e), A(end + e, -e), B(end - i, i), B(street[0], i)], [A(court[0], W + e), A(end + e, W + e), B(end - i, W - i), B(court[0], W - i)], [A(end + e, -e), A(end + e, W + e), B(end - i, W - i), B(end - i, i)]): slope(roof, ROOF, q, .10); rod(roof, IRON, np.array(q[0]) - (0, 0, .06), np.array(q[1]) - (0, 0, .06), .11, 8 if L == 0 else 4)
    zr, ze, v = 17.0, 12.12, 2.15; m = W / 2; g = (zr - ze) / (m - v); H = lambda s, u: W_(s, u, ze + g * (min(u, W - u) - v)); hs = end - v - (m - v) * .92; at = lambda y: (y * .70711 + 4.9 * .70711, y * .70711 - 4.9 * .70711 + OFF)  # along the hall wall x = 4.9
    slope(roof, ROOF, [H(-3.2, v), H(end - v, v), H(hs, m), H(6.93 + m - OFF, m), H(6.93 + 5.95 - OFF, 5.95), H(-3.2, 5.95)], .14)
    slope(roof, ROOF, [H(end - v, W - v), H(5.44, W - v), H(5.44, 5.44 - 6.93 + OFF), H(6.93 + m - OFF, m), H(hs, m)], .14); slope(roof, ROOF, [W_(end - v, v, ze), W_(end - v, W - v, ze), W_(hs, m, zr)], .14)
    for q in ([W_(-1.5, v, ze), W_(end - v, v, ze)], [W_(5.44, W - v, ze), W_(end - v, W - v, ze)], [W_(end - v, v, ze), W_(end - v, W - v, ze)]): rod(roof, IRON, np.array(q[0]) - (0, 0, .07), np.array(q[1]) - (0, 0, .07), .10, 8 if L == 0 else 4)
    if L < 2:  # ridge tiles
        for p, q in ((W_(6.93 + m - OFF, m, zr), W_(hs, m, zr)), (W_(hs, m, zr), W_(end - v, v, ze)), (W_(hs, m, zr), W_(end - v, W - v, ze))): rod(roof, ROOF, p, q, .15, 6 if L == 0 else 4, .85)
    vent = Kit(); vent.box(JOINERY, -.75, .75, -.75, .75, 16.2, 17.55, "tu", tile=30); vent.box(WOOD, -1.25, 1.25, -1.25, 1.25, 17.5, 17.6, ""); [vent.fan(ROOF, [(1.25 * math.cos(a + .785) * 1.414, 1.25 * math.sin(a + .785) * 1.414, 17.6), (1.25 * math.cos(a + 2.356) * 1.414, 1.25 * math.sin(a + 2.356) * 1.414, 17.6), (0, 0, 18.35)]) for a in (0, 1.5708, 3.1416, 4.7124)]
    n = round((hs - 3) / 9.0); b.copy("roofs", f"{name}_ventilator", vent, [spin(*W_(3 + (j + .6) * (hs - 3) / n, m, 0)[:2], 0, 45) for j in range(n)])
    # Projecting block on the street side.
    n = round((street[1] - street[0]) / 4.15); w = (street[1] - street[0]) / n; r = Kit(); h = w / 2 + .35; f = -.75; T_ = 10.05
    r.box(COBBLE, -h, h, f - .15, .6, 0, .75, "bu", foot=.7); wall(r, -h, h, .75, 5.55, [(-1.1, 1.05, 1.9, 4.3, .5, ARCHED), (1.1, 1.05, 1.9, 4.3, .5, ARCHED)], f, .2, n=6); frieze(r, -h, h, 5.55, f); wall(r, -h, h, 6.05, T_, [(x, .95, 7.0, 9.2, 0, SASH) for x in (-1.45, 0, 1.45)], f, .2); blocks(r, 0, 4.1, (7.0, 8.9), f, L)
    for s in (-1, 1): p = [(s * h, f, .75), (s * h, 4.2, .75), (s * h, 4.2, T_), (s * h, f, T_)]; r.quad(PLASTER, [p if s > 0 else p[::-1]])
    r.quad(PLASTER, [[(h, 4.2, .75), (-h, 4.2, .75), (-h, 4.2, T_), (h, 4.2, T_)]]); r.box(TRIM, -h - .1, h + .1, f - .1, 4.3, T_, T_ + .2, foot=.7); balustrade(r, -h + .3, h - .3, f + .15, T_ + .2, L)
    for s in (-1, 1): finial(r, s * (h - .2), f + .2, T_ + .2, .85, L); finial(r, s * (h - .2), 2.6, T_ + .2, .85, L)
    b.copy(part, f"{name}_block", r, [facade(side, "street", street[0] + (n - 2.5) * w, 0)])
    # Steps from the courtyard into the arcade.
    st = Kit(); stairs(st, -1.9, 1.9, -.25, -1) if L < 2 else st.box(TRIM, -1.9, 1.9, -1.2, .3, 0, .8, "bu"); b.copy("steps", f"{name}_steps", st, [facade(side, "court", 5.44 + 4.2 * 2.5, W)])

# ---------------------------------------------------------------- towers
def tower(L):
    k = Kit(); a = 2.8; n = (10, 6, 3)[L]
    for i in range(4):
        f = Kit(); f.box(COBBLE, -a - .1, a + .1, -.12, 0, 0, .75, "bulr", foot=.7); f.box(TRIM, -a - .12, a + .12, -.14, 0, .75, .92, "bulr"); wall(f, -a, a, .92, 5.55, [(0, 1.6, 1.3, 4.5, .8, ARCHED)], 0, .28, n=n); blocks(f, 0, 1.6, (3.35, 3.61), 0, L); frieze(f, -a, a, 5.55, 0)
        wall(f, -a, a, 6.05, 10.15, [(-.52, .84, 6.75, 9.0, .42, ARCHED), (.52, .84, 6.75, 9.0, .42, ARCHED)], 0, .22, n=n)
        if L < 2: band(f, 0, 2.3, 9.55, 1.15, .06, .16, 0, PLASTER, n, .08, 1.6); band(f, 0, 2.3, 9.55, 1.15, .28, .05, 0, BRICK, n, .03); f.box(TRIM, -a, a, -.05, 0, 6.05, 6.55, "bulr"); f.box(TRIM, -1.3, 1.3, -.16, 0, 6.55, 6.72, "bu", foot=.7); f.box(TRIM, -.11, .11, -.05, 0, 6.72, 8.5, "bu"); blocks(f, 0, 2.3, (8.25,), 0, L, (.45, .28))
        # blind arcade under the cornice
        m = 7; g = 2 * a / m; wall(f, -a - .1, a + .1, 10.2, 11.45, [(-a + (j + .5) * g, g * .62, 10.42, 11.25, g * .31, PLASTER) for j in range(m)] if L == 0 else [], -.1, .1, TRIM if L else TRIM, 5, rim=PLASTER)
        if L: f.quad(PLASTER, [[(-a + .1, -.12, 10.42), (a - .1, -.12, 10.42), (a - .1, -.12, 11.2), (-a + .1, -.12, 11.2)]])
        if L < 2: f.quad(FRIEZE, [[(-a, -.09, 9.96), (a, -.09, 9.96), (a, -.09, 10.2), (-a, -.09, 10.2)]], [[(0, 0), (3, 0), (3, 1), (0, 1)]])
        k.stamp(f, [spin(turn=90 * i) @ spin(0, -a)], shift=False)
        s = Kit(); c = 2.3; e = c - .72; wall(s, -e, e, 12.0, 17.2, [(x, .42, 14.75, 16.5, 0, SLIT) for x in (-.78, 0, .78)], 0, .2)
        if L < 2: s.box(TRIM, -1.12, 1.12, -.05, 0, 16.5, 16.72, "bu"); s.box(TRIM, -1.12, 1.12, -.08, 0, 14.6, 14.75, "bu", foot=.8); s.box(TRIM, -e, -e + .5, -.05, 0, 12.0, 13.7, "bul"); s.box(TRIM, e - .5, e, -.05, 0, 12.0, 13.7, "bur")
        k.stamp(s, [spin(turn=90 * i) @ spin(0, -c)], shift=False); p, q = np.array((e, -c)), np.array((c, -e)); d = Kit(); d.quad(PLASTER, [[(*p, 12.0), (*q, 12.0), (*q, 17.2), (*p, 17.2)]]); k.stamp(d, [spin(turn=90 * i)], shift=False)
    k.box(TRIM, -a - .25, a + .25, -a - .25, a + .25, 11.45, 11.7, foot=.6); k.box(TRIM, -a - .12, a + .12, -a - .12, a + .12, 11.7, 12.0, "u")
    for x in (-1, 1):
        for y in (-1, 1): finial(k, x * (a - .3), y * (a - .3), 12.0, 1.0, L)
    # bands, the stepped shoulder, and the belfry
    ring = lambda c, z, cut=.31: [(x, y, z) for x, y in ((c - c * cut, -c), (c, -c + c * cut), (c, c - c * cut), (c - c * cut, c), (-c + c * cut, c), (-c, c - c * cut), (-c, -c + c * cut), (-c + c * cut, -c))]
    def rings(mat, levels, T=1.0): R = [ring(*q) for q in levels]; [k.quad(mat, [[A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]] for i in range(8)], T=T) for A, B in zip(R, R[1:])]
    rings(PLASTER, [(2.3, 17.2), (2.3, 17.55)]); rings(TRIM, [(2.3, 17.0), (2.42, 17.05), (2.42, 17.25), (2.3, 17.3)] if L < 2 else [(2.31, 17.0), (2.31, 17.3)]); rings(TRIM, [(2.36, 17.5), (2.62, 17.7), (2.62, 18.0), (2.45, 18.02, .31)]); rings(ROOF, [(2.45, 18.0), (2.05, 18.75, .4)]); rings(TRIM, [(2.12, 18.7, .4), (2.12, 19.15, .45), (1.95, 19.2, .5), (1.95, 19.55, .5858)])
    if L == 0:
        for i in range(8): t = math.radians(22.5 + 45 * i); k.lathe(TRIM, [(.24, 18.0, .8), (.30, 18.25), (.22, 18.5), (.02, 18.62)], 8, x=2.42 * math.cos(t), y=2.42 * math.sin(t), cap=False)
    ap = 1.82; side = ap * math.tan(math.pi / 8)
    for i in range(8):
        f = Kit(); wall(f, -side, side, 19.5, 22.6, [(0, .30, 20.1, 21.65, 0, SLIT)], 0, .16); hood = i % 2 == 0
        if L < 2:
            f.box(TRIM, -side - .03, -side + .17, -.10, 0, 19.5, 22.2, "bu"); f.box(TRIM, side - .17, side + .03, -.10, 0, 19.5, 22.2, "bu"); f.box(TRIM, -.28, .28, -.05, 0, 21.65, 21.95, "bu"); f.box(TRIM, -.25, .25, -.06, 0, 19.98, 20.1, "bu")
            f.box(TRIM, -side - .12, side + .12, -.32, 0, 22.15, 22.42, "b", foot=.6)
            if hood: pts = curve(0, 1.36, 23.25, .68, n); f.fan(PLASTER, [(-.68, -.30, 22.42), (.68, -.30, 22.42)] + [(x, -.30, z) for x, z in pts]); band(f, 0, 1.36, 23.25, .68, 0, .16, .25, TRIM, n, .62)
        k.stamp(f, [spin(turn=45 * i) @ spin(0, -ap)], shift=False)
    seg = (24, 12, 6)[L]; line = [(1.96, 22.40, .7), (1.99, 22.8), (1.93, 23.35), (1.74, 23.95), (1.40, 24.5), (.92, 24.95), (.42, 25.22), (.16, 25.36)]; k.lathe(COPPER, line if L < 2 else line[::2] + line[-1:], seg, cap=False)
    if L == 0:
        for i in range(8):
            t = math.radians(22.5 + 45 * i)
            for (r, z, *_), (R, Z, *_) in zip(line, line[1:]): rod(k, COPPER, (r * math.cos(t), r * math.sin(t), z), (R * math.cos(t), R * math.sin(t), Z), .035, 4, .8)
        for r, z in ((1.985, 23.0), (1.72, 24.0)): k.lathe(COPPER, [(r, z - .03, .75), (r + .025, z, .75), (r - .01, z + .03, .75)], seg, cap=False)
    k.lathe(COPPER, [(.17, 25.33), (.10, 25.55), (.06, 25.75), (.13, 25.88), (.12, 26.0), (.04, 26.08), (.02, 26.35)] if L < 2 else [(.15, 25.3), (.02, 26.35)], (10, 6, 3)[L], cap=False)
    return k

# ---------------------------------------------------------------- hall between the wings
def segment(k, p, q, make):
    """Builds a wall facing outwards between two points of a plan (outside on the right), in its own frame."""
    f = Kit(); l = math.dist(p, q); make(f, l / 2); k.stamp(f, [spin((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))], shift=False)
def crest(L):
    """Dark carved block on top of the gable: a drum of leaves with a winged wheel, seen here only as a rough relief."""
    if L == 2: return Kit().lathe(IRON, [(.60, 0), (.66, 1.5), (.3, 2.0)], 6)
    c = Clay().cone((0, 0, .45), (0, 0, 1.40), .56, .60, .02).cone((0, 0, .1), (0, 0, .2), .60, .58, .03).cone((0, -.40, 1.0), (0, -.52, 1.0), .30, .24, .02).pair((.25, -.42, 1.05), (.55, -.20, 1.35), .12, .07, .03).cone((0, 0, 1.75), (0, 0, 1.92), .34, .16, .05)
    return c.kit(1400 if L == 0 else 200, .03, 0.0, lambda x, y, z: -.045 * np.sin(np.arctan2(y, x) * 9) * np.sin(z * 11), .4, FIGURE if FINE else IRON)
def hall(b):
    L = b.level; n = (16, 8, 4)[L]; g = b.part("front_hall"); yf = -21.0; h = 4.9; roof = b.part("roofs")
    # Gabled front with the great arch.
    f = Kit(); wall(f, -h, h, F1, 6.3, [], 0); w3 = 1.45; xs = (-2.05, 0, 2.05); wall(f, -3.35, 3.35, 6.3, 10.3, [(x, w3, 6.3, 9.75, w3 / 2, ARCHED) for x in xs], .35, .25, n=max(4, n // 2)); top = curve(0, 6.7, 13.0, 3.35, n)
    for s in (-1, 1): a = sorted((s * 3.35, s * h)); f.quad(PLASTER, [[(a[0], 0, 6.3), (a[1], 0, 6.3), (a[1], 0, 12.0), (a[0], 0, 12.0)]])
    ap = 15.9; ez = 12.0; line = lambda x: ap - (ap - ez) * abs(x) / h
    f.quad(PLASTER, [[(p[0], 0, max(p[1], 9.65)), (q[0], 0, max(q[1], 9.65)), (q[0], 0, line(q[0])), (p[0], 0, line(p[0]))][::-1] for p, q in zip(top, top[1:])]); f.fan(PLASTER, [(-3.35, .35, 10.3), (3.35, .35, 10.3)] + [(x, .35, z) for x, z in top if z > 10.3]); f.tri(PLASTER, [[(s * 3.35, 0, 12.0), (s * h, 0, 12.0), (s * 3.35, 0, line(3.35))][::s] for s in (-1, 1)])
    ring = [(3.35, 6.3)] + top + [(-3.35, 6.3)]; f.quad(PLASTER, [[(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .35, q[1]), (p[0], .35, p[1])][::-1] for p, q in zip(ring, ring[1:])], T=.8)
    if L < 2:
        band(f, 0, 6.7, 13.0, 3.35, .0, .22, 0, PLASTER, n, .10, 3.3); band(f, 0, 6.7, 13.0, 3.35, .34, .12, 0, PLASTER, n, .06, 3.3); band(f, 0, 6.7, 13.0, 3.35, .24, .05, 0, BRICK, n, .03, 3.3); band(f, 0, 5.9, 12.6, 2.95, 0, .05, .35, BRICK, n, .02)
        for x in (-3.05, -1.025, 1.025, 3.05): f.box(TRIM, x - (.3 if abs(x) < 2 else .28), x + (.3 if abs(x) < 2 else .28), .29, .35, 8.55, 9.15, "bu")
        for x in xs: band(f, x, w3, 9.75, w3 / 2, .02, .16, .35, TRIM, max(4, n // 2), .05); [f.box(BRICK, *sorted(e), .32, .35, 8.42, 8.5, "bu") for e in (((x - w3 / 2 - .12, x - w3 / 2), (x + w3 / 2, x + w3 / 2 + .12)) if FINE else ((x - w3 / 2 - .12, x + w3 / 2 + .12),))]
        f.box(TRIM, -h, -3.45, -.04, 0, 8.2, 8.75, "bu"); f.box(TRIM, 3.45, h, -.04, 0, 8.2, 8.75, "bu")
        for i in range(7):  # stepped frieze under the gable
            for s in (-1, 1): x = .45 + .62 * i; z = line(x) - 1.42; f.box(PLASTER, *sorted((s * (x - .31), s * (x + .31))), -.10, 0, z, z + .30, "b", foot=.65); f.box(PLASTER, *sorted((s * (x - .13 + .18), s * (x + .13 + .18))), -.10, 0, z - .30, z, "bt", foot=.7)
        f.box(TRIM, -.62, .62, -.12, .3, 14.3, 16.3, "b")
    for s in (-1, 1): p = lambda x, z, y: (s * x, y, z); f.quad(TRIM, [[p(0, ap + .25, -.18), p(h + .35, ez - .03, -.18), p(h + .35, ez - .45, -.18), p(0, ap - .25, -.18)][::-s], [p(0, ap + .25, -.18), p(0, ap + .25, .4), p(h + .35, ez - .03, .4), p(h + .35, ez - .03, -.18)][::-s], [p(0, ap - .25, -.18), p(h + .35, ez - .45, -.18), p(h + .35, ez - .45, 0), p(0, ap - .25, 0)][::-s]], T=[(1,) * 4, (1,) * 4, (.6,) * 4]); f.box(PLASTER, *sorted((s * (h - .55), s * (h + .3))), -.2, .7, 11.0, 12.1, "u"); finial(f, s * (h - .12), .25, 12.1, 1.0, L); f.box(TRIM, *sorted((s * (h - .62), s * (h + .36))), -.26, .76, 11.55, 11.8, "", foot=.7)
    f.box(TRIM, -.72, .72, -.25, .95, 16.1, 16.9, "u", foot=.85); f.box(TRIM, -.85, .85, -.38, 1.08, 16.9, 17.08, foot=.7); f.stamp(crest(L), [spin(0, .35, 17.06)], .30, shift=False)
    g.stamp(f, [spin(0, yf)], shift=False)
    for s in (-1, 1): segment(g, *(((h, yf), (h, -10.5)) if s > 0 else ((-h, -10.5), (-h, yf))), lambda k, a: wall(k, -a, a, 0, 12.05)); slope(roof, ROOF, [(0, yf + .3, 15.6), (0, -11.0, 15.6), (s * (h + .25), -10.4, 11.75), (s * (h + .25), yf + .3, 11.75)], .1)
    # Tall hall: an eight-sided lantern in front and the stair bay behind.
    t = b.part("stair_hall"); top_ = 17.3; plan = [(-2.03, -13.6), (2.03, -13.6), (4.9, -10.73), (4.9, 2.8), (1.7, 6.0), (-1.7, 6.0), (-4.9, 2.8), (-4.9, -10.73)]
    for i, (p, q) in enumerate(zip(plan, plan[1:] + plan[:1])):
        bay = i in (3, 4, 5); mid = i == 4; long_ = i in (2, 6)
        def make(k, a, bay=bay, mid=mid, long_=long_, i=i):
            slits = [(x, .42, 14.75, 16.3, 0, SLIT) for x in ((-1.05, -.35, .35, 1.05) if bay else (-.8, 0, .8) if not long_ else [c + d for c in (-4.3, 0, 4.3) for d in (-.7, 0, .7)])]; lo = 9.4 if bay else 9.0
            if mid:
                wall(k, -a, a, 0, 5.55, [(0, 1.9, F0, 4.55, 0, DOOR)], 0, .3); frieze(k, -a, a, 5.55, 0); k.box(COBBLE, -a, a, -.1, 0, 0, .75, "bulr"); k.box(TRIM, -1.25, 1.25, -.06, 0, 4.55, 4.85, "bu")
                for z0, z1, v0, v1 in ((6.05, 14.2, 0, 1),): wall(k, -a, a, z0, z1, [(0, 2.4, 6.75, 12.75, 1.2, GLASS)], 0, .28, n=n)
            elif bay: wall(k, -a, a, 0, 8.0); wall(k, -a, a, 8.0, 14.2, [(0, 2.3, 9.35, 12.75, 1.15, GLASS)], 0, .28, n=n)
            else: wall(k, -a, a, 0, 14.2)
            if bay:  # the picture spans the whole window
                P, UV, N, T = k.data[GLASS][-1]; b0, b1 = (6.75, 12.75) if mid else (9.35, 12.75); w = 2.4 if mid else 2.3; UV = np.stack([(P[..., 0] / w + .5) * .5 + (0 if mid else .5), (P[..., 2] - b0) / (b1 - b0)], -1); k.data[GLASS][-1] = (P, UV, N, T)
                if L < 2:
                    for x in (-w / 6, w / 6): k.box(IRON, x - .03, x + .03, .20, .28, b0, b1 - .28, "btu", T=.25)
                    m = 5 if mid else 3
                    for j in range(1, m): z = b0 + (b1 - b0) * j / m; k.box(IRON, -w / 2, w / 2, .20, .28, z - (.03 if not (mid and j == 3) else .10), z + .03, "blr", T=.25)
                    band(k, 0, w, b1, w / 2, .02, .10, 0, TRIM, n, .03); blocks(k, 0, w + .1, [b0 + .3 + 1.05 * j for j in range(5 if mid else 3)], 0, L, (.36, .24)); k.box(TRIM, -w / 2 - .3, w / 2 + .3, -.12, 0, b0 - .2, b0, "bu", foot=.7); k.box(TRIM, -.14, .14, -.07, 0, b1 + .02, b1 + .42, "bu")
            wall(k, -a, a, 14.2, top_, slits, 0, .2)
            if L < 2:
                for c, w in (((0, 2.9),) if bay else ((0, 2.3),) if not long_ else ((-4.3, 2.1), (0, 2.1), (4.3, 2.1))): k.box(TRIM, c - w / 2, c + w / 2, -.05, 0, 16.3, 16.58, "bu"); k.box(TRIM, c - w / 2, c + w / 2, -.09, 0, 14.58, 14.75, "bu", foot=.75)
                k.box(TRIM, -a - .05, -a + .22, -.06, .0, 14.2, top_, "bu"); k.box(TRIM, a - .22, a + .05, -.06, .0, 14.2, top_, "bu")
            k.box(TRIM, -a - .08, a + .08, -.16, .25, top_, top_ + (.28 if i not in (2, 3, 4, 5, 6) else .55), "", foot=.7)
        segment(t, p, q, make)
        if mid: c = Kit(); arc = [(1.7 * x, top_ + .55 + .75 * math.sqrt(max(0, 1 - x * x))) for x in np.linspace(1, -1, n + 1)]; c.fan(PLASTER, [(-1.7, 0, top_ + .55), (1.7, 0, top_ + .55)] + [(x, 0, z) for x, z in arc[1:-1]]); c.fan(PLASTER, ([(-1.7, .3, top_ + .55), (1.7, .3, top_ + .55)] + [(x, .3, z) for x, z in arc[1:-1]])[::-1]); c.quad(TRIM, [[(p_[0], -.1, p_[1]), (p_[0], .4, p_[1]), (q_[0], .4, q_[1]), (q_[0], -.1, q_[1])] for p_, q_ in zip(arc, arc[1:])]); c.quad(TRIM, [[(p_[0], -.1, p_[1] - .16), (p_[0], -.1, p_[1]), (q_[0], -.1, q_[1]), (q_[0], -.1, q_[1] - .16)] for p_, q_ in zip(arc, arc[1:])]); t.stamp(c, [spin(0, 6.0, 0, 180)], shift=False)
    e = 5.45; k8 = [(e * x, -8.7 + e * y) for x, y in ((-.414, -1), (.414, -1), (1, -.414), (1, .414), (.414, 1), (-.414, 1), (-1, .414), (-1, -.414))]
    for p, q in zip(k8, k8[1:] + k8[:1]): slope(roof, ROOF, [(*p, 17.5), (*q, 17.5), (0, -8.7, 21.0)], .1); rod(roof, ROOF, (*p, 17.5), (0, -8.7, 21.0), .12, 5, .85) if L == 0 else None
    roof.lathe(COPPER, [(.28, 20.8), (.10, 21.2), (.07, 21.6), (.14, 21.75), (.04, 21.95), (.02, 22.3)] if L < 2 else [(.2, 20.8), (.02, 22.3)], (8, 5, 3)[L], y=-8.7, cap=False)
    slope(roof, IRON, [(x, y, 17.42) for x, y in ((-4.9, -4), (4.9, -4), (4.9, 2.8), (1.7, 6), (-1.7, 6), (-4.9, 2.8))])
    # Low blocks with a balustrade between the hall and the towers.
    for s in (-1, 1):
        p, q = ((4.9, -20.5), (8.3, -18.1)) if s > 0 else ((-8.3, -18.1), (-4.9, -20.5))
        def make(k, a): wall(k, -a, a, .75, 5.55, [(0, 1.3, 1.3, 4.4, .65, ARCHED)], 0, .25, n=max(4, n // 2)); k.box(COBBLE, -a, a, -.1, 0, 0, .75, "bulr"); blocks(k, 0, 1.3, (3.3, 3.56), 0, L); frieze(k, -a, a, 5.55, 0); wall(k, -a, a, 6.05, 9.9, [(0, 1.35, 6.95, 9.15, 0, SASH)], 0, .2); k.box(TRIM, -.95, .95, -.05, 0, 9.15, 9.45, "bu"); k.box(TRIM, -.9, .9, -.1, 0, 6.8, 6.95, "bu", foot=.7); k.box(TRIM, -a - .05, a + .05, -.14, .4, 9.9, 10.1, "u", foot=.7); balustrade(k, -a, a, .1, 10.1, L)
        segment(g, p, q, make); slope(g, TRIM, [(s * 4.8, -20.5, 9.95), (s * 8.4, -18.1, 9.95), (s * 8.4, -12, 9.95), (s * 4.8, -9, 9.95)]); u = 5.95
        x0, y0, _ = world(s, -3.2, u, 0); x1, y1, _ = world(s, 6.93 + u - OFF, u, 0); zt = 12.12 + (17 - 12.12) / (W / 2 - 2.15) * (u - 2.15); r = [(x0, y0, 9.9), (x1, y1, 9.9), (x1, y1, zt), (x0, y0, zt)]; g.quad(PLASTER, [r if s > 0 else r[::-1]])
    # Porch with a balcony.
    p = b.part("porch"); w, y0, y1, z = 5.45, yf - 4.6, yf, 5.55; A = [(x, 2.45, F0, 4.75, 1.22, None) for x in (-3.05, 0, 3.05)]
    for (a, c), holes in ((((-w, y0), (w, y0)), A), (((w, y0), (w, y1)), [(-.35, 2.45, F0, 4.75, 1.22, None)]), (((-w, y1), (-w, y0)), [(.35, 2.45, F0, 4.75, 1.22, None)])):
        def make(k, a, holes=holes):
            wall(k, -a, a, F0, z, holes, 0, .6, n=max(4, n // 2)); q = Kit(); wall(q, -a, a, F0, z, [(-h_[0], *h_[1:]) for h_ in holes[::-1]], 0, .01, n=max(4, n // 2), T=(.75, .75)); k.stamp(q, [spin(0, .6, 0, 180)], shift=False); k.box(COBBLE, -a, a, -.06, 0, 0, .75, "bulr"); k.box(TRIM, -a, a, -.1, .1, .75, F0, "bulr"); frieze(k, -a, a, z, 0)
            for h_ in holes:
                if L < 2: band(k, h_[0], h_[1], h_[3], h_[4], .22, .06, 0, BRICK, max(4, n // 2), .02); blocks(k, h_[0], h_[1], (3.3,), 0, L, (.30, .26), .06)
        segment(p, a, c, make)
    slope(p, TRIM, [(-w, y0, F0), (w, y0, F0), (w, y1, F0), (-w, y1, F0)]); p.box(TRIM, -w - .05, w + .05, y0 - .05, y1, 5.9, 6.06, "", foot=.75); f = Kit(); wall(f, -h, h, F0, 5.9, [(x, 1.7, F0, 4.5, .85, ARCHED) for x in (-3.05, 0, 3.05)], 0, .25, n=max(4, n // 2), T=(.8, .75)); p.stamp(f, [spin(0, yf)], shift=False)
    for (a, c) in (((-w + .35, y0 + .25), (w - .35, y0 + .25)), ((w - .25, y0 + .35), (w - .25, y1)), ((-w + .25, y1), (-w + .25, y0 + .35))): segment(p, a, c, lambda k, a: balustrade(k, -a, a, 0, 6.06, L, solid=True))
    for s in (-1, 1): finial(p, s * (w - .25), y0 + .25, 6.06, 1.05, L)
    st = b.part("steps"); stairs(st, -w + .1, w - .1, y0 - .1, -1) if L < 2 else st.box(TRIM, -w, w, y0 - 1.2, y0, 0, .8, "bu"); stairs(st, -2.6, 2.6, 6.1, 1) if L < 2 else st.box(TRIM, -2.6, 2.6, 5.9, 7.2, 0, .8, "fu")
def build(b):
    wing(b, -1); wing(b, 1); hall(b); b.copy("towers", "tower", tower(b.level), [spin(s * 8.2, -14.3, 0, 45) for s in (-1, 1)])
if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--") + 1]; last = []
    def make(level): last[:] = [House(level)]; return last[0]
    export_landmark(out, "lawang_sewu", build, dict(title="Lawang Sewu (building A), Semarang", style="1907 railway head office in the Indies style", rights="Finished in 1907. Its architects J.F. Klinkhamer, B.J. Ouëndag, and Cosman Citroen died in 1928, 1932, and 1935, more than 70 years ago.", location=dict(lat=-6.98394, lon=110.41042, heading_deg=272)), make=make, small=True,
        photo_=((0, 2, 1.02, (0, -14, 12.5)), (-34, 10, 1.15, (-5, 0, 9)), (178, 8, .95, (-3, 4, 8)), (152, 40, 1.35, (-5, 8, 4))), eyes=(((21, 30, 7.5), (1.0, 2.0, 9.6), 32), ((-25.85, 2.43, 2.95), (-47.1, 23.6, 2.7), 22), ((10.5, -40, 1.7), (2.5, -14, 12), 30)))
    last[0].save(f"{out}/landmarks/lawang_sewu/lawang_sewu.blend", "lawang_sewu")
