"""House pool with light blue mosaic and a dark wooden deck, below a garden wall with a long planter and a frangipani tree.
The ground lies at the height 0 and the basin goes 1.40 m down, so the terrain of a game needs a hole of 9.8 x 6.3 m. The water stands 0.12 m below the deck.
Nodes: ground (basin, bed, fittings) > water, deck, planter > plants, tree, and wall, chair_left, chair_right, table. Hide what you do not need.
    blender -b -P tools/buildings/pool_deck.py -- assets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pool import *
NAME, FLOOR, LOW, LEVEL_ = "pool_deck", -1.40, -1.60, -.12
OUT = box2(-5.2, 4.6, -2.72, 3.6)                                                                           # the piece of ground
POOL = np.array([(3.4, -.55), (3.4, 1.6), (-3.8, 1.6), (-3.8, -1.05), (-3.25, -1.05), (-3.25, -1.6), (2.4, -1.6), (2.4, -.55)])  # the basin, with room for the tree at the back and a paved corner in front
def pictures_():
    """The materials that are pictures."""
    if bpy.data.materials.get("mosaic_sky"): return
    mosaic("mosaic_sky", ("#5fb9e2", "#7accee", "#48a5d6", "#8fd6f0", "#3a93c9", "#6cc3e8", "#a9e0f3"), "#cfe6ee", seed=2); mosaic("mosaic_sky_floor", ("#5fb9e2", "#7accee", "#48a5d6", "#8fd6f0", "#3a93c9", "#6cc3e8", "#a9e0f3"), "#cfe6ee", n=96, seed=3, light=.24); decking("deck_dark", "#5d3a29"); stone("paver_grey", "#7d7c79", grain=.13, pits=.6, seed=8)
    leaf_picture("leaf_song", ("#5f8f2a", "#7fae35", "#8cbc3c"), "#e2dc6a", wide=.05, seed=7); leaf_picture("leaf_frangipani", ("#3b6a30", "#467a38", "#588a48"), None, wide=.12, veins=15, seed=9); leaf_picture("petal_white", ("#f8efc8", "#fffdf6", "#ffffff"), None, wide=.05, heart="#f2b526", rough=.55, seed=11); stone("bark_grey", "#a39b8d", wide=.8, bands=.5, grain=.09, seed=12); stone("bark_green", "#7c8a4d", wide=.3, seed=13); wicker()
def ground_():
    p = [basin(POOL, FLOOR, "mosaic_sky", below="mosaic_sky_floor"), earth(OUT, [POOL], LOW)]
    # three steps between the paved corner and the deck, and a bench at the far end
    p += [step(3.42 - .34 * (i + 1), 3.42 - .34 * i + (.02 if i else 0), -.57, 1.62, LEVEL_ - .22 - .26 * i, FLOOR, "mosaic_sky") for i in range(3)] + [step(-3.82, -3.36, -1.07, 1.62, -.62, FLOOR, "mosaic_sky")]
    # the ledge under the planter, along which the water runs off, and the raised rim around the paved corner
    p += [tiled(block_((-.425, -1.672, -.10), (5.67, .176, .20), "mosaic_sky", .006), 1.2), tiled(block_((2.90, -.652, .03), (1.16, .228, .30), "mosaic_sky", .006), 1.2), tiled(block_((2.502, -1.66, .03), (.228, 1.78, .30), "mosaic_sky", .006), 1.2)]
    p.append(tiled(block_((-3.829, -1.399, -.05), (1.182, .722, .10), "mosaic_sky", .006), 1.2))
    # grey pavers inside that corner, on their bed
    p += [cut((3.02 + .30 * (i - .5) * 1.0, -2.40 + .305 * j, .075), (.294, .299, .05), "paver_grey", 1.2, .004, seed=i * 9 + j) for i in range(3) for j in range(6)] if LEVEL[0] < 3 else [cut((3.05, -1.62, .075), (.88, 1.84, .05), "paver_grey")]
    # what belongs to every pool: nozzles, lamps, the drain, and the mouth of the skimmer
    for s in (-2.2, .2, 2.0): p.append(fitting((s, 1.599, -.42), (0, -1, 0)))
    for s in (-1.0, 1.4): p.append(fitting((s, -1.599, -.62), (0, 1, 0), "light"))
    p += [fitting((s, 0, FLOOR), (0, 0, 1), "drain") for s in (-2.3, .3)]
    if LEVEL[0] < 3: g = rounded2([(-.12, -.075), (.12, -.075), (.12, .075), (-.12, .075)], .02, 4); p += [plate([g, smaller(g, .022)], 0, .010, "plastic_white", .002).aim((-3.799, .55, -.14), (1, 0, 0)), plate(smaller(g, .018), .0015, .003, "trim_black", 0).aim((-3.799, .55, -.14), (1, 0, 0))]
    return bag(*p)
def deck_():
    def spans(a, b):
        m = (a + b) / 2
        if m > 3.4: return [(-2.70, 3.6)]
        if m > -3.8: return [(1.59, 3.6)]
        return [(-1.03, 3.6)] if m > -4.42 else [(-2.55, 3.6)]
    edge = [tiled(block_((-.2, 3.612, -.05), (9.8, .022, .10), "deck_edge", .003), 2.4)]; return bag(deck(-5.2, 4.6, spans, seed=3), screws(-5.2, 4.6, (1.75, 3.45)), *edge)
def planter():
    """The long trough hangs a little over the ledge, so a dark gap stays below it. Behind the pool it grows into a square box for the tree."""
    t = .07; g = np.array([(3.30, -2.52), (3.30, -1.74), (-3.22, -1.74), (-3.22, -1.02), (-4.42, -1.02), (-4.42, -2.52)]); hole = smaller(g[::-1], t) if area(g) < 0 else smaller(g, t); G = g[::-1] if area(g) < 0 else g
    body = [tiled(slab_([G, hole], .06, .46, "planter_grey", .008), 1.), level_([hole], .40, "soil_dark"), tiled(slab_(smaller(G, .10), -.03, .07, "trim_black", 0), 1.)]
    if LEVEL[0] < 3: body += [cut((0, 0, 0), (.001, .001, .001), "soil_dark")][:0] + crumbs(hole, .40)
    return bag(*body)
def plants(): return bag(*(song((s, -2.12 + .05 * math.sin(s * 7), .39), 9, .46, .24, seed=20 + i) for i, s in enumerate(np.linspace(-2.75, 2.95, 11))))
def wall():
    """Dark panels with open joints on a rendered wall."""
    p = [tiled(slab_(box2(-5.2, 4.6, -2.72, -2.60), -.03, 2.62, "wall_dark", .004), 2.)]; joint = .012; rows = [(0., .98), (.98, 1.52), (1.52, 2.62)]; cuts = [(-5.2, -3.1, -.9, 1.5, 3.2, 4.6), (-5.2, -4.0, -2.0, .4, 2.6, 4.6), (-5.2, -2.6, -.2, 2.0, 4.6)]
    for (z0, z1), c in zip(rows, cuts): p += [tiled(block_(((a + b) / 2, -2.585, (z0 + z1) / 2), (b - a - joint, .03, z1 - z0 - joint), "wall_dark", .003), 2.) for a, b in zip(c, c[1:])]
    p.append(tiled(block_((-.3, -2.655, 2.65), (9.8, .17, .06), "planter_grey", .006), 1.)); return bag(*p)
def build():
    m = lambda *q: tuple(1000 * np.asarray(q, float)); chair_ = bistro_chair((0, 0, 0)); a, b, t = (-4.62, .60, 0), (-4.55, 2.35, 0), (-4.66, 1.50, 0)
    return [("ground", None, ground_(), (0, 0, 0)), ("water", "ground", water(POOL, LEVEL_, seed=4), m(0, 0, LEVEL_)), ("deck", "ground", deck_(), (0, 0, 0)), ("planter", "ground", planter(), (0, 0, 0)), ("plants", "planter", plants(), (0, 0, 0)), ("tree", "planter", frangipani((-3.80, -1.78, .40)), m(-3.80, -1.78, .40)), ("wall", "ground", wall(), (0, 0, 0)),
        ("chair_left", "deck", chair_, m(*a), 62), ("chair_right", "deck", chair_, m(*b), -58), ("table", "deck", bistro_table(t), m(*t))]
SHOTS = ((36, 27), (12, 20, dict(at=(-.4, .3, .1), far=11.5)), (62, 34), (150, 30), (30, 16, dict(at=(-3.4, .2, .55), far=8.)), (28, 38, dict(at=(2.3, -.2, -.1), far=6.5)))
VIEWS, STAGE = ((36, 27, .06, -.12, .51, 25.03),), lambda size, res: outdoors(size, LOW, res)  # for the pictures of the hero version
CLOSE = 24, 26, .0, -1.4, .1, 8.0
if __name__ == "__main__": finish(NAME, "House pool with a wooden deck", "light blue mosaic, dark hardwood, planter and frangipani tree, basin 1.40 m deep", build, SHOTS, pictures_, LOW)
