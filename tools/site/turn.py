"""Turns one asset of every category once around, for the table in the README.
    blender -b --factory-startup -P tools/site/turn.py -- <output folder> [category,category,...]
Writes transparent PNGs, one folder per category. tools/site/turn.sh renders them and packs them into docs/turn/."""
import bpy, glob, math, os, sys
from mathutils import Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); args = sys.argv[sys.argv.index("--") + 1:]; OUT = args[0]
FRAMES, FPS, SIZE = 60, 10, (400, 300)
# category: (asset, turn at the start, how far the camera looks down, lens, share of the picture that it fills)
SHOW = dict(landmarks=("lawang_sewu", 20, 13, 60, 1.05), buildings=("colonial_corner_building", 0, 9, 60, .95), vehicles=("bakso_cart", 25, 8, 60, .93), characters=("balinese_woman", 0, 4, 80, .97), instruments=("gamelan_set", 180, 16, 60, 1.02), street=("traffic_light", 20, 4, 70, .97), nature=("coconut_palm", 0, 4, 70, .97), water=("water_pour", 0, 6, 70, .90),
    products=("instant_noodle_cup", 0, 10, 70, .86), market=("market_umbrella", 0, 6, 70, .94), furniture=("plastic_chair", 25, 12, 70, .9), interiors=("potted_plant", 0, 8, 70, .95), heads=("head_man_02", 0, 3, 80, .9), hair=("hair_bob", 0, 5, 80, .92), clothing=("ojol_jacket_chevron", 0, 4, 80, .9), gear=("ojol_helmet", 20, 6, 80, .86), parts=("bike_pedal", 35, 24, 70, .92))
def scene_for(cat):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; name, start, down, lens, fill = SHOW[cat]; sc.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=glob.glob(f"{ROOT}/assets/{cat}/{name}/{name}.glb")[0])
    if cat == "hair": bpy.ops.import_scene.gltf(filepath=glob.glob(f"{ROOT}/assets/heads/head_woman_02/head_woman_02.glb")[0])  # it hangs in the air without a head
    for o in [o for o in sc.objects if o.name.startswith("Icosphere")]: bpy.data.objects.remove(o)
    root = bpy.data.objects.new("turn", None); sc.collection.objects.link(root)
    for o in list(sc.objects):
        if o.parent is None and o is not root: o.parent = root
        if o.animation_data:  # people walk on the spot, in whole steps, so that the end meets the beginning
            o.animation_data.action = None
            for t in o.animation_data.nla_tracks:
                t.mute = not t.name.startswith("walk")
                if not t.mute: s = t.strips[0]; n = s.action_frame_end - s.action_frame_start; steps = max(1, round(FRAMES / FPS * 24 / n)); s.scale = FRAMES / FPS * 24 / steps / n; s.repeat = steps + 2; s.frame_start = 0
    sc.frame_set(30); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in sc.objects:
        if o.type == "MESH": e = o.evaluated_get(dg); me = e.to_mesh(); step = max(1, len(me.vertices) // 4000); pts += [e.matrix_world @ me.vertices[i].co for i in range(0, len(me.vertices), step)]; e.to_mesh_clear()
    lo, hi = min(p.z for p in pts), max(p.z for p in pts); mid = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2, (min(p.y for p in pts) + max(p.y for p in pts)) / 2, 0)); far = max((p - mid).xy.length for p in pts); high = hi - lo
    for o in root.children: o.location -= mid
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = SIZE; sc.render.image_settings.color_mode = "RGBA"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
    c = bpy.data.cameras.new("cam"); c.lens = lens; cam = bpy.data.objects.new("cam", c); sc.collection.objects.link(cam); sc.camera = cam; half = math.atan(18 / lens); v = half * SIZE[1] / SIZE[0]; d = math.radians(down)
    dist = max(far / math.sin(half), (high / 2 * math.cos(d) + far * math.sin(d)) / math.tan(v) + far * .6) / fill; aim = Vector((0, 0, (lo + hi) / 2)); cam.location = aim + Vector((0, -math.cos(d), math.sin(d))) * dist; cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler(); c.clip_start, c.clip_end = dist / 100, dist * 10
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .82, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    for power, turn, tilt in ((3.6, -38, 48), (1.0, 60, 65), (1.6, 165, 55)): l = bpy.data.lights.new("sun", "SUN"); l.energy = power; l.angle = .08; o = bpy.data.objects.new("sun", l); o.rotation_euler = (math.radians(tilt), 0, math.radians(turn)); sc.collection.objects.link(o)
    if cat == "water":  # light has to go through it, and the page has to shine through it, too
        sys.path.append(f"{ROOT}/tools/lib"); import water; water.studio(high, SIZE); sc.camera = cam; sc.cycles.samples = 64; sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True; sc.render.image_settings.color_mode = "RGBA"
    os.makedirs(f"{OUT}/{cat}", exist_ok=True)
    for i in range(FRAMES): root.rotation_euler.z = math.radians(start + 360 * i / FRAMES); f = 30 + i / FPS * 24; sc.frame_set(int(f), subframe=f % 1); sc.render.filepath = f"{OUT}/{cat}/{i:03}.png"; bpy.ops.render.render(write_still=True)
    print("TURNED", cat)
for cat in (args[1].split(",") if len(args) > 1 else SHOW): scene_for(cat)
