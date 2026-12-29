"""Long narrow lap pool in a garden: basin of green Sukabumi stone, a pale sandstone rim, white pebbles, a strip of grass, planted beds, and three stone bowls that pour water at the far end.
The ground lies at the height 0 and the basin goes 1.35 m down, so the terrain of a game needs a hole of 14.9 x 6.4 m. The water stands 0.08 m below the rim.
Nodes: ground (basin, bed, rim, pebbles) > water, lawn, wall, bowls > falls, plants, hedge, tree, lime. The falls are thin still sheets, so an engine can swap them for moving water.
    blender -b -P tools/buildings/pool_garden.py -- assets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pool import *
import paved  # not "from paved import": hero.py takes a script with that line for a road that paints itself
NAME, FLOOR, LOW, LEVEL_, RIM = "pool_garden", -1.35, -1.55, -.05, .03
OUT = box2(-7.3, 7.6, -3.3, 3.1)
POOL = box2(-6., 6., -1.3, 1.3)
BED = np.array([(-7.18, -3.12), (7.6, -3.12), (7.6, -2.12), (-6.34, -2.12), (-6.34, 1.66), (-7.18, 1.66)])  # the planted strip along the wall and behind the bowls
GRASS, FRONT, SIDE = box2(-7.3, 7.6, 2.0, 3.1), box2(6.76, 7.6, -2.1, 1.99), box2(-6.34, 6.75, 1.66, 1.99)
BOWLS, TOP = (-1.15, 0., 1.15), .78
def pictures_():
    if bpy.data.materials.get("stone_green"): return
    tones = ("#4f8f86", "#5d9c8c", "#417c78", "#6aa68f", "#4a8a8c", "#3a706e", "#79ae93"); mosaic("stone_green", tones, "#7fa79c", n=12, pitch=.10, rough=.34, seed=2, vary=.07); mosaic("stone_green_floor", tones, "#7fa79c", n=24, pitch=.10, rough=.34, seed=3, vary=.07, light=.30)
    stone("sandstone_pale", "#d9c7a8", bands=.7, grain=.08, seed=4); stone("andesite", "#55585a", grain=.16, pits=.9, rough=.9, seed=6); stone("stone_pale", "#cdc8bd", wide=.8, grain=.12, pits=.4, rough=.8, seed=7); stone("pot_stone", "#4a4540", wide=.5, grain=.2, pits=.7, rough=.88, seed=9)
    stone("bark_grey", "#a39b8d", wide=.8, bands=.5, grain=.09, seed=12); stone("bark_green", "#7c8a4d", wide=.3, seed=15); stone("turf_green", "#4f7a2c", wide=1., grain=.22, rough=.95, seed=16)
    leaf_picture("leaf_frangipani", ("#3b6a30", "#467a38", "#588a48"), None, wide=.12, veins=15, seed=9); leaf_picture("petal_white", ("#f8efc8", "#fffdf6", "#ffffff"), None, wide=.05, heart="#f2b526", rough=.55, seed=11); leaf_picture("leaf_agave", ("#8fa58a", "#7d9a83", "#6d8c78"), "#c9cf9a", wide=.12, rough=.55, seed=17); leaf_picture("leaf_red", ("#5a7a34", "#8a3a34", "#b02c3a"), None, wide=.06, seed=18)
    leaf_picture("leaf_fern", ("#4f8a2e", "#5f9c36", "#76ae44"), None, wide=.03, seed=19); leaf_picture("leaf_hedge", ("#35662a", "#477f33", "#6ea346"), None, wide=.03, rough=.32, seed=20); paved.surface("leaf_core", 1., 1., lambda w: paved.leafy(w, ("#22401a", "#2c5423", "#3a6a2c", "#4a7f36"), .046)); leaf_picture("leaf_lilyturf", ("#2f5a24", "#3f7430", "#5b9340"), None, wide=.02, seed=23); leaf_picture("leaf_lime", ("#2f6a28", "#3f8231", "#5c9a3c"), None, wide=.05, veins=9, rough=.30, seed=21); leaf_picture("leaf_grass_short", ("#3f6a22", "#5a8c2f", "#86b04a"), None, wide=.01, rough=.6, seed=22); leaf_picture("leaf_song", ("#5f8f2a", "#7fae35", "#8cbc3c"), "#e2dc6a", wide=.05, seed=7); leaf_picture("leaf_broad", ("#cfdc8a", "#a9c765", "#5f9440", "#3f7a34"), "#2f6a2e", wide=.10, veins=11, seed=14)
    aggregate("gravel_white", "#8d877c", ("#e6e1d6", "#cfc8ba", "#f2efe8", "#b9b1a3", "#d9d3c6"), wide=1.4, seed=24)
    from ground import stone_tiles; stone_tiles("pebble_white", ("#efece4", "#dcd7cb", "#f6f4ee", "#cfc8ba", "#e5dfd2", "#c4bba9"), rough=.6)
def ground_():
    p = [basin(POOL, FLOOR, "stone_green", below="stone_green_floor"), earth(OUT, [POOL], LOW)]
    p += [step(6.02 - .34 * (i + 1), 6.02 - .34 * i + (.02 if i else 0), -1.32, 1.32, LEVEL_ - .20 - .26 * i, FLOOR, "stone_green") for i in range(4)]
    # the rim: a broad path on the garden side, a narrow border towards the grass
    t = .07; z = RIM - t / 2; cuts = lambda a, b, n: list(zip(np.linspace(a, b, n + 1), np.linspace(a, b, n + 1)[1:]))
    p += [cut(((a + b) / 2, -1.69, z), (b - a - .004, .84, t), "sandstone_pale", 1.2, .006, seed=k) for k, (a, b) in enumerate(cuts(-6.0, 5.97, 14))]
    p += [cut(((a + b) / 2, 1.455, z), (b - a - .004, .37, t), "sandstone_pale", 1.2, .006, seed=20 + k) for k, (a, b) in enumerate(cuts(-6.0, 5.97, 14))]
    p += [cut((6.36, (a + b) / 2, z), (.776, b - a - .004, t), "sandstone_pale", 1.2, .006, seed=40 + k) for k, (a, b) in enumerate(cuts(-2.11, 1.64, 4))]
    for i, (g, n) in enumerate(((SIDE, 760), (FRONT, 470))): p += [level_([g], -.027, "gravel_white", uv=lambda A: A[:, ::-1] / 1.4), pebbles(g, -.028, int(abs(area(g)) * n), (.035, .070) if i == 0 else (.045, .095), "pebble_white", seed=30 + i)]
    p += [level_([BED], .0, "soil_dark"), *crumbs(BED, .0)]
    # the low wall of andesite at the far end: rough blocks under a smooth coping
    rows, r = np.linspace(-.5, TOP - .05, 6 if LEVEL[0] < 3 else 2), np.random.default_rng(8)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        q = np.linspace(-2.12, 1.64, 7 if LEVEL[0] < 3 else 2); q[1:-1] += .15 * (1 if j % 2 else -1); p += [cut((-6.16 + float(r.uniform(0, .012)), (u + v) / 2, (a + b) / 2), (.32, v - u - .004, b - a - .004), "andesite", 1.2, .006, seed=60 + j * 9 + i) for i, (u, v) in enumerate(zip(q, q[1:]))]
    p += [cut((-6.16, (a + b) / 2, TOP - .025), (.40, b - a - .003, .05), "andesite", 1.2, .006, seed=90 + k) for k, (a, b) in enumerate(cuts(-2.16, 1.68, 3))]
    for s in (-3.2, 0., 3.2): p.append(fitting((s, 1.299, -.42), (0, -1, 0)))
    for s in (-4., 0., 4.): p.append(fitting((s, -1.299, -.55), (0, 1, 0), "light"))
    p += [fitting((s, 0, FLOOR), (0, 0, 1), "drain") for s in (-3., 2.)]; return bag(*p)
def lawn_():
    """The strip of grass, edged with a dark steel band against the pebbles."""
    return bag(lawn(GRASS, .0, 1500, seed=5), tiled(slab_(GRASS, -.03, -.004, "soil_dark", 0), 1.), block_((.15, 1.997, .0), (14.9, .006, .05), "steel_black", .001))
def wall():
    """White garden wall with flat pilasters and a moulded cap, along the bed and around its far corner."""
    p = [tiled(slab_(np.array([(-7.3, -3.3), (7.6, -3.3), (7.6, -3.12), (-7.18, -3.12), (-7.18, 3.1), (-7.3, 3.1)]), -.03, 2.35, "wall_white", .004), 2.), tiled(slab_(np.array([(-7.34, -3.34), (7.64, -3.34), (7.64, -3.07), (-7.13, -3.07), (-7.13, 3.14), (-7.34, 3.14)]), 2.352, 2.42, "wall_white", .012), 2.)]
    for s in (-4.6, -1.6, 1.4, 4.4, 7.3): p += [tiled(block_((s, -3.10, 1.17), (.36, .09, 2.36), "wall_white", .006), 2.), tiled(block_((s, -3.09, .10), (.42, .11, .26), "wall_white", .008), 2.), tiled(block_((s, -3.09, 2.24), (.42, .11, .10), "wall_white", .012), 2.)]
    return bag(*p)
def bowls(): return bag(*(bag(bowl((-6.12, x, TOP)), tiled(block_((-5.875, x, TOP + .192), (.09, .115, .016), "stone_pale", .003), .8)) for x in BOWLS))
def falls(): return bag(*(fall((-5.835, x, TOP + .204), .34, TOP + .204 - LEVEL_, .10) for x in BOWLS))
def plants():
    """What grows in the bed, from the far corner to the front."""
    p = []; r = np.random.default_rng(12); y = lambda k: -2.62 + k
    for i, s in enumerate((-5.6, -2.9, .4, 3.4, 6.6)): p.append(blades((s, y(-.02), .0), 26, .66 * r.uniform(.9, 1.1), .050, seed=20 + i, mat="leaf_agave", up=80, down=4, droop=.16, fold=.30, high=.08))
    for i, (s, k) in enumerate(((-4.7, -.12), (-3.8, .1), (-.9, -.15), (1.4, .08), (4.4, -.14), (5.6, .12))): p.append(fern((s, y(k), .02), 18, .62, seed=30 + i))
    for i, (s, k) in enumerate(((-4.2, .26), (-2.1, .24), (-1.5, .30), (.9, .28), (2.3, .24), (2.7, .30), (4.9, .26), (7.2, .22))): p.append(blades((s, y(k), .0), 24, .26, .016, seed=40 + i, mat="leaf_red", up=72, down=-4, droop=.35, high=.03))
    for i, (s, k) in enumerate(((-2.0, -.22), (2.4, -.2), (6.0, -.24))): p.append(song((s, y(k), .0), 9, .80, .22, seed=50 + i))
    for i, (s, k) in enumerate(((-.2, -.2), (3.0, .18), (-3.2, .30))): p.append(broad((s, y(k), .02), .55, 5, seed=60 + i))
    for i, x in enumerate((-1.7, -.6, .55)): p.append(song((-6.76, x, .0), 10, .95, .25, seed=70 + i))
    # low grass along the path, and ferns and red leaves between the large plants
    for i, s in enumerate(np.arange(-6.15, 7.5, .27 * pick(1, 1, 1, 2.5))): p.append(blades((s + r.uniform(-.04, .04), -2.20 + r.uniform(-.025, .02), .0), pick(26, 20, 26, 22), .20 * r.uniform(.8, 1.15), .0042, seed=100 + i, mat="leaf_lilyturf", up=82, down=22, droop=.75, high=.02))
    for i, (s, k) in enumerate(((-5.1, -.26), (-1.5, -.28), (.1, .10), (2.0, -.10), (3.9, .18), (6.3, .14), (-3.35, -.30))): p.append(fern((s, y(k), .02), 13, .42, seed=140 + i))
    for i, (s, k) in enumerate(((-5.2, .16), (-2.5, .20), (1.9, .22), (3.7, -.28), (5.3, -.30), (7.0, -.18))): p.append(song((s, y(k), .0), 7, .42, .17, seed=160 + i))
    return bag(*p)
def hedge_():
    """The clipped hedge at the edge of the lawn, in one piece. The library of the roads counts across and then along, with the front at the lower end."""
    return paved.hedge(2.60, 3.04, -4.38, 6.98, 0., .43, 80, 1300, .030, (.034, .056), core="leaf_core", mat="leaf_hedge", shape=lambda v: 1 + .06 * np.sin(v * 1.9 + 1) + .04 * np.sin(v * 4.3 + 2))
def build():
    m = lambda *q: tuple(1000 * np.asarray(q, float)); tree, small = (-6.72, 1.25, .0), (5.7, 2.55, .34)
    return [("ground", None, ground_(), (0, 0, 0)), ("water", "ground", water(POOL, LEVEL_, "green_water", seed=8, tall=.006), m(0, 0, LEVEL_)), ("lawn", "ground", lawn_(), (0, 0, 0)), ("wall", "ground", wall(), (0, 0, 0)), ("bowls", "ground", bowls(), (0, 0, 0)), ("falls", "bowls", falls(), (0, 0, 0)),
        ("plants", "ground", plants(), (0, 0, 0)), ("hedge", "ground", hedge_(), (0, 0, 0)), ("tree", "ground", frangipani(tree, 2.9, seed=6, lean=(.12, .10)), m(*tree)), ("lime", "ground", bag(pot((small[0], small[1], .0), .24, .38), lime(small, 1.45, .48, seed=3)), m(small[0], small[1], 0))]
SHOTS = ((34, 27), (7, 19, dict(at=(-.6, .0, .15), far=14.)), (64, 28), (20, 15, dict(at=(-5.6, -.1, .55), far=6.4)), (38, 24, dict(at=(-1.6, -2.3, .35), far=5.6)), (22, 30, dict(at=(5.4, 1.1, .1), far=6.6)))
VIEWS, STAGE = ((34, 27, -.87, -.74, .06, 30.1),), lambda size, res: outdoors(size, LOW, res)  # for the pictures of the hero version
CLOSE = 26, 24, .4, 4.6, .1, 7.5
if __name__ == "__main__": finish(NAME, "Lap pool in a garden", "green Sukabumi stone, sandstone rim, white pebbles, grass, planted beds, three bowls that pour water, basin 1.35 m deep", build, SHOTS, pictures_, LOW)
