"""Pool on a patio at dusk: a rim of basalt in a bed of black pebbles, two panels of split slate with a red line of light, sun beds on a raised deck, a parasol, and a glass fence.
The ground lies at the height 0 and the basin goes 1.45 m down, so the terrain of a game needs a hole of 10.2 x 6.9 m. The water stands 0.10 m below the rim.
Nodes: ground (basin, bed, rim, paving) > water, deck > sunbed_left, sunbed_right; feature, fence, wall, planters, plants, parasol, chair_left, chair_right. The lamps only glow; the lights of the pictures are not in the files.
    blender -b -P tools/buildings/pool_patio.py -- assets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pool import *
NAME, FLOOR, LOW, LEVEL_, RIM = "pool_patio", -1.45, -1.65, -.07, .03
OUT = box2(-4.8, 5.4, -3.3, 3.6)
POOL = rounded2(box2(-3.2, 3.2, -1.45, 1.45), .10, 4)
EDGE, PEBBLES = box2(-3.62, 3.62, -1.87, 1.87), box2(-3.90, 3.90, -2.14, 2.14)
FEATURE = ((-.95, -.06), (-.06 + .09, .92))   # the two panels, places along the pool
BOXES = ((-2.35, -2.68), (1.95, -2.68))       # the tall planters
YUCCA = ((2.85, -2.75, 1.05, 21), (3.45, -2.62, .80, 22), (-3.55, -2.75, .85, 23), (-4.15, -2.70, .95, 24), (-4.35, -1.75, .70, 25))
WATER_LAMPS = ((-1.6, 1.449, -1), (1.6, 1.449, -1))
def pictures_():
    if bpy.data.materials.get("basalt"): return
    stone("basalt", "#4a4a4c", grain=.20, pits=.7, rough=.78, seed=4); stone("pool_plaster", "#4fbbe4", grain=.03, rough=.30, seed=5); stone("pool_plaster_floor", "#4fbbe4", grain=.03, rough=.30, seed=6); stone("slate", "#6a6158", bands=.8, grain=.16, rough=.86, wide=.6, seed=7); stone("paver_pale", "#c9bfae", grain=.08, pits=.3, seed=8)
    decking("deck_red", "#7a4028", ribs=0, grey=.05, seed=9); leaf_picture("leaf_yucca", ("#8d9a5a", "#5d7a3c", "#4c6c38"), None, wide=.05, seed=10); leaf_picture("leaf_dragon", ("#a8a95c", "#7e8f45", "#8a5a3c"), None, wide=.04, seed=11); stone("bark_grey", "#a39b8d", wide=.8, bands=.5, grain=.09, seed=12); wicker(); wicker("sling_black", "#1d2026", 24, .10); aggregate("aggregate_sand"); aggregate("gravel_black", "#141415", ("#2a292a", "#383535", "#1f1f21", "#423c3a", "#302d2b"), wide=1.4, seed=24)
    px = 512; w = noise(px, px, 2.2, 90, 3) + noise(px, px, 90, 2.2, 4); drawn("canvas_navy", hexa("#1c3f66") * (1 + .10 * w)[..., None], .4, .4, .85, .0002 * w)
    from ground import stone_tiles; stone_tiles("pebble_black", ("#2c2b2c", "#3a3737", "#1f1f21", "#453f3c", "#332f30"), rough=.42); stone_tiles("pebble_rose", ("#c9b3a3", "#b89a8a", "#d8cabb", "#a58c80", "#e2d8cb"), rough=.7)
def caustic_floor():
    """The painted floor of the basin with the net of light that the water throws on it."""
    if bpy.data.materials.get("pool_floor_light"): return
    px = 1024; f = noise(px, px, 3, 3, 9); drawn("pool_floor_light", np.clip(hexa("#4fbbe4") * ((1 + .03 * f) * caustics(px, strength=.26, seed=7))[..., None], 0, 1), 2.4, 2.4, .3, .00004 * f)
def before(): pictures_(); caustic_floor()
def ground_():
    p = [basin(POOL, FLOOR, "pool_plaster", below="pool_floor_light"), earth(OUT, [POOL], LOW)]
    # steps in both far corners, as cast basins have them, and a bench along the left side
    for i in range(3): p += [step(-3.22, -2.72 + .28 * i, e * 1.47, e * (.97 - .24 * i), LEVEL_ - .22 - .28 * i, FLOOR + .01 * i, "pool_plaster") for e in (1, -1)]
    p.append(step(-1.90, 3.22, -1.47, -1.08, -.55, FLOOR, "pool_plaster"))
    # the rim: slabs of basalt with a joint at every corner
    cuts = lambda a, b, n: list(zip(np.linspace(a, b, n + 1), np.linspace(a, b, n + 1)[1:])); t = .07; z = RIM - t / 2
    for k, (a, b) in enumerate(cuts(-3.62, 3.62, 9)): p += [cut(((a + b) / 2, e * 1.645, z), (b - a - .004, .45, t), "basalt", 1.2, .006, seed=k + (20 if e > 0 else 0)) for e in (1, -1)]
    for k, (a, b) in enumerate(cuts(-1.415, 1.415, 4)): p += [cut((e * 3.395, (a + b) / 2, z), (.45, b - a - .004, t), "basalt", 1.2, .006, seed=50 + k + (20 if e > 0 else 0)) for e in (1, -1)]
    # the channel around it, filled with black pebbles
    for i, g in enumerate((box2(-3.9, 3.9, 1.875, 2.14), box2(-3.9, 3.9, -2.14, -1.875), box2(3.625, 3.9, -1.87, 1.87), box2(-3.9, -3.625, -1.87, 1.87))): p += [level_([g], -.029, "gravel_black", uv=lambda A: A[:, ::-1] / 1.4)]; p.append(pebbles(g, -.030, int(area(g) * 640), (.035, .075), "pebble_black", seed=30 + i))
    # pale washed concrete on the other side, large slabs with open joints
    def slabs(s0, s1, x0, x1, n, m): return [tiled(block_(((a + b) / 2, (c + d) / 2, -.02), (b - a - .008, d - c - .008, .07), "aggregate_sand", .005), 1.) for a, b in cuts(s0, s1, n) for c, d in cuts(x0, x1, m)]
    p += slabs(-3.9, 5.4, 2.14, 3.6, 6, 1) + slabs(-4.8, -3.9, -1.2, 3.6, 1, 3) + slabs(3.9, 5.4, 1.12, 2.14, 1, 1)
    # beds of rose pebbles under the yuccas, and pale slabs under the planters
    for i, (s0, s1) in enumerate(((2.42, 3.9), (-4.8, -2.95))): g = box2(s0, s1, -3.28, -2.15) if i == 0 else np.array([(-4.8, -3.28), (-2.95, -3.28), (-2.95, -2.15), (-3.9, -2.15), (-3.9, -1.2), (-4.8, -1.2)]); p += [level_([g], -.02, "soil_dark"), pebbles(g, -.02, int(abs(area(g)) * 250), (.05, .11), "pebble_rose", seed=40 + i)]
    p += [cut(((a + b) / 2, -2.715, .005), (b - a - .005, 1.13, .09), "paver_pale", 1.2, .008, seed=80 + i) for i, (a, b) in enumerate(cuts(-2.95, 2.42, 6))]
    for s, x, e in WATER_LAMPS: p.append(fitting((s, x, -.50), (0, e, 0), "light"))
    p += [fitting((s, .15, FLOOR), (0, 0, 1), "drain") for s in (-1.2, 1.4)] + [fitting((s, 1.449, -.38), (0, -1, 0)) for s in (-2.6, 0, 2.6)]; return bag(*p)
def deck_():
    """A platform one step high, with a line of small lamps in its front."""
    a, b, x0, x1, z = 3.92, 5.385, -3.135, 1.10, .24; p = [bag(deck(x0, x1, lambda u, v: [(a, b)], .118, .005, z, "deck_red", seed=6)).to(a=(0, 1, 0), b=(1, 0, 0))]
    p += [bag(board(0, x0, x1, .10, 0, .022, "deck_red", k=70 + i)).to(a=(0, 0, 1), b=(0, 1, 0), c=(1, 0, 0)).move(s, 0, .052 + .104 * j) for i, s in enumerate((a + .012, b)) for j in range(2)] + [bag(board(0, a + .02, b - .02, .10, 0, .022, "deck_red", k=80 + j)).to(a=(0, 0, 1), b=(1, 0, 0), c=(0, 1, 0)).move(0, x1, .052 + .104 * j) for j in range(2)]
    if LEVEL[0] < 3: p += [turned([(.026, 0), (.026, .004), (.020, .006), (0, .006)], "lamp_wall", 18, 0).aim((s, x1 + .001, .13), (0, 1, 0)) for s in (4.25, 4.66, 5.07)]
    return bag(*p)
def feature():
    """Two panels of split slate in steel frames, a red line of light in each, over a trough of basalt with water."""
    p = [cut((-.015, -2.60, .20), (2.30, .06, .34), "basalt", 1.2, .008, seed=90), cut((-.015, -2.94, .20), (2.30, .06, .34), "basalt", 1.2, .008, seed=91), *(cut((s, -2.77, .20), (.06, .278, .34), "basalt", 1.2, .008, seed=92 + i) for i, s in enumerate((-1.135, 1.105))), cut((-.015, -2.77, .07), (2.24, .34, .04), "basalt", 1.2, .002, seed=95), water(box2(-1.106, 1.076, -2.911, -2.629), .315, seed=9, tall=.0016)]
    for i, (a, b) in enumerate(FEATURE):
        m = (a + b) / 2; p += [ledges(a + .03, m - .035, -2.975, .33, 1.92, seed=5 + i), ledges(m + .035, b - .03, -2.975, .33, 1.92, seed=8 + i), block_((m, -2.985, 1.14), (b - a - .02, .05, 1.68), "trim_black", 0), block_((m, -2.952, 1.24), (.030, .012, 1.05), "lamp_red", .004)]
        p += [block_((s, -2.96, 1.13), (.03, .11, 1.68), "steel_black", .004) for s in (a + .005, b - .005)] + [block_((m, -2.96, 1.955), (b - a + .02, .11, .03), "steel_black", .004)]
        if LEVEL[0] < 3: p += [uplight((s, -2.86, .30)) for s in (m - .20, m + .20)]
    return bag(*p)
def wall():
    """A rendered garden wall with piers and flat caps."""
    p = [tiled(slab_(box2(-4.8, 5.4, -3.30, -3.14), -.03, 1.62, "wall_sand", .004), 2.), tiled(block_((.3, -3.22, 1.645), (10.2, .22, .05), "wall_sand", .008), 2.)]
    for s in (-4.62, -2.9, -1.32, 1.30, 2.95, 5.22): p += [tiled(block_((s, -3.20, .87), (.34, .28, 1.80), "wall_sand", .008), 2.), tiled(block_((s, -3.20, 1.80), (.44, .38, .06), "wall_sand", .012), 2.), tiled(block_((s, -3.20, 1.85), (.36, .30, .05), "wall_sand", .012), 2.)]
    return bag(*p)
def planters(): return bag(*(box_planter((s, x, .05), .58, .74, .38) for s, x in BOXES))
def plants(): return bag(*(dragon((s, x, .73), 1.75, seed=3 + i) for i, (s, x) in enumerate(BOXES)), *(blades((s, x, -.02), 52, .62 * k, .015, seed=q, trunk=.10) for s, x, k, q in YUCCA), *(blades((s + a, x + b, .728), 16, .24, .008, seed=60 + i, mat="leaf_dragon", droop=.24, down=40) for i, ((s, x), (a, b)) in enumerate((q, w) for q in BOXES for w in ((.16, .15), (-.17, .12), (.13, -.16)))))
def build():
    m = lambda *q: tuple(1000 * np.asarray(q, float)); bed, chair_ = sunbed((0, 0, 0)), bistro_chair((0, 0, 0)); u = (-4.33, 1.30, .015)
    return [("ground", None, ground_(), (0, 0, 0)), ("water", "ground", water(POOL, LEVEL_, seed=5, tall=.0035), m(0, 0, LEVEL_)), ("deck", "ground", deck_(), (0, 0, 0)), ("sunbed_left", "deck", bed, m(4.62, -2.15, .24), 74), ("sunbed_right", "deck", bed, m(4.66, -.45, .24), 80),
        ("feature", "ground", feature(), (0, 0, 0)), ("fence", "ground", fence([(-3.9, 2.32, .015), (1.0, 2.32, .015)]), (0, 0, 0)), ("wall", "ground", wall(), (0, 0, 0)), ("planters", "ground", planters(), (0, 0, 0)), ("plants", "ground", plants(), (0, 0, 0)),
        ("parasol", "ground", parasol(u), m(*u)), ("chair_left", "ground", chair_, m(-4.35, .35, .015), 20), ("chair_right", "ground", chair_, m(-4.35, 2.35, .015), -24)]
SHOTS = ((30, 28), (28, 17, dict(at=(.4, -.7, .45), far=10.5)), (58, 26), (34, 14, dict(at=(.2, -2.7, .95), far=5.4)), (24, 24, dict(at=(4.4, -.9, .35), far=6.2)), (32, 30, dict(day=True)))
def evening(size, low, res=(1200, 800)):
    """The light of the pictures: a dusk sky, and real lights where the lamps glow."""
    cam = outdoors(size, low, res); sc = bpy.context.scene; sun = bpy.data.objects["_sun"]; sun.data.energy, sun.data.color, sun.data.angle = .35, (1, .62, .45), .6; bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); [sc.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value, bg.inputs[1].default_value = (.17, .24, .42, 1), 1.0; sc.view_settings.exposure = .55; sc.cycles.samples = max(sc.cycles.samples, 24 if FAST else 128); warm, cold = (1, .62, .30), (.55, .80, 1); made = []
    def light(kind, at, to, power, color, **k):
        L = bpy.data.lights.new("_night", kind); L.energy, L.color = power, color; [setattr(L, a, b) for a, b in k.items()]; o = bpy.data.objects.new("_night", L); o.location = (at[1], -at[0], at[2]); o.rotation_euler = Vector((to[1], -to[0], to[2])).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); made.append(o)
    for a, b in FEATURE:
        m = (a + b) / 2; light("AREA", (m, -2.93, 1.24), (0, 1, 0), 2.2, (1, .06, .02), shape="RECTANGLE", size=.03, size_y=1.0)
        for s in (m - .20, m + .20): light("SPOT", (s, -2.85, .39), (0, -.10, 1), 42, warm, spot_size=.95, spot_blend=.9, shadow_soft_size=.02)
    for s, x, e in WATER_LAMPS: light("SPOT", (s, x + e * .06, -.50), (0, e, -.12), 60, cold, spot_size=2.5, spot_blend=.8, shadow_soft_size=.06)
    for s, x, k, _ in YUCCA[:3]: light("SPOT", (s + .30, x + .22, .10), (-.42, -.35, 1), 24, warm, spot_size=1.5, spot_blend=.9, shadow_soft_size=.03)
    for s, x in BOXES: light("SPOT", (s + .42, x + .32, .10), (-.30, -.30, 1), 38, warm, spot_size=1.3, spot_blend=.9, shadow_soft_size=.03)
    for s in (4.25, 4.66, 5.07): light("SPOT", (s, 1.13, .13), (0, .8, -.5), 5, warm, spot_size=2.2, spot_blend=.9, shadow_soft_size=.02)
    light("AREA", (.6, 4.3, 2.3), (0, -.62, -1), 90, (1, .74, .50), shape="RECTANGLE", size=5., size_y=.6); return cam, made
VIEWS, STAGE = ((30, 28, -.5, -.59, -.01, 24.16),), lambda size, res: evening(size, LOW, res)[0]  # for the pictures of the hero version
CLOSE = 30, 22, -1.2, -.6, .3, 8.0
if __name__ == "__main__": finish(NAME, "Pool on a patio", "basalt rim, black pebbles, slate panels with a line of light, sun beds, parasol, glass fence, basin 1.45 m deep", build, SHOTS, before, LOW, evening)
