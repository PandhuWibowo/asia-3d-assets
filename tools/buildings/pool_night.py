"""Small house pool for the evening: dark blue mosaic with lamps under water, a rim of black granite, a steel ladder, and a curved balustrade above a line of light.
The ground lies at the height 0 and the basin goes 1.40 m down, so the terrain of a game needs a hole of 7.6 x 5.3 m. The water stands 0.10 m below the deck.
Nodes: ground (basin, bed, rim, pavers) > water, deck, ladder, balustrade, wall_left, wall_back, lamps, plants. The lamps only glow; the lights of the pictures are not in the files.
    blender -b -P tools/buildings/pool_night.py -- assets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pool import *
NAME, FLOOR, LOW, LEVEL_ = "pool_night", -1.40, -1.60, -.10
OUT = box2(-3.3, 4.3, -2.35, 2.95)
POOL = np.array([(2.9, -1.15), (2.9, 1.15), (-1.3, 1.15), (-1.3, .75), (-2.9, .75), (-2.9, -1.15)])
WALL_LAMPS = (((-2.55, -2.30, 1.75), (0, 1, 0)), ((1.75, -2.30, 1.75), (0, 1, 0)), ((-3.25, -.10, 1.75), (1, 0, 0)))  # place and the way out of the wall
WATER_LAMPS = ((-2.0, -1.149, 1), (-2.0, .749, -1), (1.3, -1.149, 1), (1.3, 1.149, -1))                                # place along the pool, side, and the way they shine
SPOTS = (-2.0, -.9, .2, 1.3)                                                                                # places of the small lamps between the pots
POTS = (-2.55, -1.45, -.35, .75, 1.85)
t_ = np.linspace(0, np.pi / 2, 25); CURB = np.vstack([[(-1.32, 1.31)], [(s, 1.31) for s in np.linspace(-1., 2.3, 12)], np.c_[2.3 + 1.05 * np.sin(t_), 2.36 - 1.05 * np.cos(t_)][1:], [(3.35, 2.93)]])  # the low wall under the balustrade, seen from above
def pictures_():
    if bpy.data.materials.get("mosaic_cobalt"): return
    tones = ("#1238b4", "#1a47c9", "#0d2a94", "#2355d8", "#0f309f", "#1b3fb8", "#0a2380"); mosaic("mosaic_cobalt", tones, "#3557b5", n=24, pitch=.05, seed=2, vary=.07); mosaic("mosaic_cobalt_floor", tones, "#3557b5", n=48, pitch=.05, seed=3, vary=.07, light=.32)
    stone("granite_black", "#222426", grain=.30, rough=.30, seed=5); stone("andesite", "#5b5e60", grain=.16, pits=.9, rough=.9, seed=6); stone("paver_sand", "#a3978a", bands=.6, grain=.09, seed=8); stone("pot_stone", "#4a4540", wide=.5, grain=.2, pits=.7, rough=.88, seed=9)
    decking("deck_amber", "#9a5a30", ribs=0, grey=.04, seed=11); decking("slats_dark", "#4e3829", ribs=0, seed=12); decking("wood_rail", "#8a4a25", ribs=0, grey=0., seed=13); leaf_picture("leaf_broad", ("#cfdc8a", "#a9c765", "#5f9440", "#3f7a34"), "#2f6a2e", wide=.10, veins=11, seed=14); stone("bark_green", "#7c8a4d", wide=.3, seed=15)
    from ground import stone_tiles; stone_tiles("pebble_grey", ("#8d8a86", "#6f6d6b", "#a5a19b", "#7b7672", "#5c5b5b", "#958c82"), rough=.7)
def rim_(s0, s1, x0, x1, along_s, n, seed, z=.06, thick=.10):
    """Slabs of black granite side by side with hair joints."""
    q = np.linspace(s0 if along_s else x0, s1 if along_s else x1, n + 1); return [cut(((a + b) / 2, (x0 + x1) / 2, z - thick / 2) if along_s else ((s0 + s1) / 2, (a + b) / 2, z - thick / 2), (b - a - .003, x1 - x0, thick) if along_s else (s1 - s0, b - a - .003, thick), "granite_black", 1.2, .005, seed=seed + i) for i, (a, b) in enumerate(zip(q, q[1:]))]
def ground_():
    p = [basin(POOL, FLOOR, "mosaic_cobalt", below="mosaic_cobalt_floor"), earth(OUT, [POOL], LOW)]
    p += rim_(-2.9, 2.93, -1.58, -1.135, True, 7, 10) + rim_(-3.3, -2.885, -1.58, 1.24, False, 3, 30) + rim_(-2.9, -1.285, .735, 1.24, True, 2, 40)
    # the black step beside the deep end, and a bench along the back
    p += [cut((.822, 1.215, -.055), (4.224, .164, .16), "granite_black", 1.2, .004, seed=51), step(-2.92, -2.45, -1.17, .77, -.55, FLOOR, "mosaic_cobalt")]
    # pavers between the rim and the wall, with a bed of pebbles in front
    p += [cut((-3.05 + .50 * i, -1.965 + .19 * (1 if j else -1), .005), (.494, .374, .07), "paver_sand", 1.2, .005, seed=60 + i * 2 + j) for i in range(11) for j in range(2)] if LEVEL[0] < 3 else [cut((-.55, -1.965, .005), (5.5, .75, .07), "paver_sand", 1.2, .005)]
    bed = box2(2.21, 2.93, -2.34, -1.59); p += [level_([bed], -.012, "soil_dark"), pebbles(bed, -.012, 150, (.045, .10), seed=3)]
    for i, s in enumerate(POTS): t = np.linspace(0, 6.283, 14, endpoint=False); g = np.c_[s + .30 * np.cos(t), -2.03 + .255 * np.sin(t)]; hole = np.c_[s + .135 * np.cos(t), -2.03 + .135 * np.sin(t)]; p.append(pebbles(g, .040, 46, (.04, .085), seed=20 + i, holes=[hole]))
    for s, x, e in WATER_LAMPS: p.append(fitting((s, x, -.48), (0, e, 0), "light"))
    p += [fitting((s, -.1, FLOOR), (0, 0, 1), "drain") for s in (-1.2, 1.4)] + [fitting((s, -1.149, -.36), (0, 1, 0)) for s in (-.4, 2.2)]; return bag(*p)
def deck_():
    """Boards that run towards the house: laid along s, so the deck is drawn across and then turned."""
    def spans(a, b):
        m = (a + b) / 2  # x of the board; what comes back are places along s
        if m < 1.16: return [(2.93 if m > -1.58 else 2.95, 4.3)]
        return [(-3.28, 4.3)] if m > 1.42 else [(2.93, 4.3)]
    p = deck(-2.33, 2.95, spans, wide=.118, gap=.005, mat="deck_amber", seed=4, longest=2.3); return bag(p.to(a=(0, 1, 0), b=(1, 0, 0)), tiled(block_((4.312, .30, -.05), (.022, 5.30, .10), "deck_edge", .003), 2.4), tiled(block_((.50, 2.962, -.05), (7.6, .022, .10), "deck_edge", .003), 2.4))
def curb():
    q = np.c_[CURB, np.zeros(len(CURB))]; box = lambda w, h, r: rounded2([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 3); p = [sweep(q + (0, 0, .105), 0, "wall_white", section=box(.17, .15, .010), smooth=40), sweep(q + (0, 0, .015), 0, "trim_black", section=box(.10, .06, .002), smooth=30)]
    n = np.gradient(q, axis=0); n = unit(np.c_[n[:, 1], -n[:, 0], 0 * n[:, 0]]); side = n if n[0, 1] > 0 else -n
    for e in ((1, -1) if LEVEL[0] < 2 else (1,)): p.append(sweep((q + side * .058 * e + (0, 0, .022))[2 if e < 0 else 0:], 0, "lamp_strip", section=box(.010, .008, .001)))
    return bag(*p, balustrade(q + (0, 0, .18), .92))
def wall_left():
    """Rough slabs of andesite, and between them a field of dark boards."""
    p = [tiled(slab_(box2(-3.3, 2.95, -2.47, -2.35), -.03, 2.62, "wall_white", .004), 2.)]; r = np.random.default_rng(3); rows = np.linspace(0, 2.60, pick(7, 7, 7, 2))
    for s0, s1 in ((-3.3, -1.75), (.95, 2.95)):
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            q = np.r_[s0, np.sort(s0 + (s1 - s0) * (np.arange(1, 3) / 3 + (.12 if j % 2 else -.12))), s1] if LEVEL[0] < 3 else np.array((s0, s1))
            p += [cut(((u + v) / 2, -2.352 + (d := float(r.uniform(.020, .042))) / 2, (a + b) / 2), (v - u - .004, d + .03, b - a - .004), "andesite", 1.2, .005, seed=100 + j * 9 + i) for i, (u, v) in enumerate(zip(q, q[1:]))]
    n = 14 if LEVEL[0] < 3 else 3; h = 2.60 / n; p += [bag(board(0, -1.35, 1.35, h - .010, 0, .024, "slats_dark", k=i)).to(a=(0, 0, 1), b=(1, 0, 0), c=(0, 1, 0)).move(-.40, -2.325, h * (i + .5)) for i in range(n)]; p.append(tiled(block_((-.40, -2.345, 1.30), (2.70, .012, 2.60), "trim_black", 0), 1.)); return bag(*p)
def wall_back(): return bag(tiled(slab_(box2(-3.42, -3.3, -2.47, 2.95), -.03, 2.62, "wall_white", .004), 2.), tiled(block_((-3.36, .24, 2.645), (.17, 5.48, .05), "granite_black", .005), 1.2))
def plants(): return bag(*(bag(pot((s, -2.03, .04)), broad((s, -2.03, .25), seed=30 + i)) for i, s in enumerate(POTS)))
def build():
    o = (2.93, 0, 0); return [("ground", None, ground_(), (0, 0, 0)), ("water", "ground", water(POOL, LEVEL_, seed=6, tall=.004), (0, 0, 1000 * LEVEL_)), ("deck", "ground", deck_(), (0, 0, 0)), ("ladder", "deck", ladder(o), tuple(1000 * np.array(o))), ("balustrade", "ground", curb(), (0, 0, 0)),
        ("wall_left", "ground", wall_left(), (0, 0, 0)), ("wall_back", "ground", wall_back(), (0, 0, 0)), ("lamps", "ground", bag(*(wall_lamp(o, w) for o, w in WALL_LAMPS), *(uplight((s, -2.12, .03), (-.35, -.18, 1)) for s in SPOTS)), (0, 0, 0)), ("plants", "ground", plants(), (0, 0, 0))]
SHOTS = ((24, 30), (6, 17, dict(at=(.9, .10, .30), far=8.6)), (52, 24), (36, 22, dict(at=(2.5, 1.3, .35), far=5.6)), (28, 16, dict(at=(-.6, -1.9, .55), far=5.4)), (30, 34, dict(day=True)))
def evening(size, low, res=(1200, 800)):
    """The light of the pictures after sunset: a blue sky, and real lights where the lamps glow."""
    cam = outdoors(size, low, res); sc = bpy.context.scene; bpy.data.objects["_sun"].hide_render = True; bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); [sc.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value, bg.inputs[1].default_value = (.045, .075, .17, 1), 1.0; sc.view_settings.exposure = .55; sc.cycles.samples = max(sc.cycles.samples, 24 if FAST else 160); made = []
    def light(kind, at, to, power, color, **k):
        L = bpy.data.lights.new("_night", kind); L.energy, L.color = power, color; [setattr(L, a, b) for a, b in k.items()]; o = bpy.data.objects.new("_night", L); o.location = (at[1], -at[0], at[2]); d = Vector((to[1], -to[0], to[2])); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); made.append(o)
    warm, cold = (1, .70, .38), (.50, .76, 1)
    for o, w in WALL_LAMPS:
        for e in (1, -1): light("SPOT", np.array(o) + np.array(w) * .08 + (0, 0, e * .10), np.array(w) * .06 + (0, 0, e), 62, warm, spot_size=1.75, spot_blend=.9, shadow_soft_size=.03)
    for s, x, e in WATER_LAMPS: light("SPOT", (s, x + e * .06, -.48), (0, e, -.10), 95, cold, spot_size=2.5, spot_blend=.8, shadow_soft_size=.06)
    for s in SPOTS: light("SPOT", (s - .03, -2.13, .12), (-.35, -.18, 1), 9, warm, spot_size=1.5, spot_blend=.9, shadow_soft_size=.02)
    for a, b in zip(CURB, CURB[1:]):
        d = b - a; n = unit(np.array((-d[1], d[0])))
        for e in (1, -1): light("AREA", (*((a + b) / 2 + n * .10 * e), .06), (n[0] * .5 * e, n[1] * .5 * e, -1), (3.2 if n[1] * e > 0 else 1.2) * float(np.linalg.norm(d)), warm, shape="RECTANGLE", size=float(np.linalg.norm(d)), size_y=.02)
    return cam, made
VIEWS, STAGE = ((24, 30, .06, -.49, .67, 22.68),), lambda size, res: evening(size, LOW, res)[0]  # for the pictures of the hero version
CLOSE = 22, 26, 1.0, -1.0, .1, 7.0
if __name__ == "__main__": finish(NAME, "House pool for the evening", "dark blue mosaic, lamps under water, black granite, steel ladder, curved balustrade, basin 1.40 m deep", build, SHOTS, pictures_, LOW, evening)
