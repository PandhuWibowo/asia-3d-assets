"""Renders the street of the wiki and the gallery: real assets side by side at one scale, on a kerb painted in blocks of exactly one metre.
    blender -b --factory-startup -P tools/site/street.py -- <pixels per metre> <output folder>
Writes street.png (transparent) and street.json with the place of every asset in metres."""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); args = sys.argv[sys.argv.index("--") + 1:]; SCALE, OUT = float(args[0]), args[1]
SIDE = -90  # turn that shows a vehicle from the side, driving to the left
STREET = [("coconut_palm", 0), ("villager_woman", 12), ("bakso_cart", 0), ("ojol_rider", -14), ("underbone_motorcycle", SIDE), ("delman", SIDE), ("javanese_man", 8), ("becak", SIDE), ("pecel_lele_tent", 0), ("angkot", SIDE), ("banana_plant", 0), ("warung", 0), ("javanese_woman", 10), ("joglo", 0), ("police_officer", -10), ("city_bus", SIDE), ("split_gate", 0), ("balinese_woman", 0), ("small_mosque", 0), ("maxi_scooter_sport", SIDE), ("farmer", 10), ("bamboo_clump", 0), ("guard_post", 0)]
GAP, TOP, TILT = .55, 12.2, 5.0
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene; view = scene.view_layers[0]; folder = {a["name"]: a for a in json.load(open(f"{ROOT}/assets/catalog.json"))}
def bounds(objects):
    deps = bpy.context.evaluated_depsgraph_get(); lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objects:
        if o.type != "MESH" or o.hide_render: continue
        e = o.evaluated_get(deps); m = e.to_mesh()
        for v in m.vertices: p = e.matrix_world @ v.co; lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        e.to_mesh_clear()
    return lo, hi
x, spots = GAP, []
for name, turn in STREET:
    a = folder[name]; before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{ROOT}/{a['folder']}/{name}.glb"); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.startswith("Icosphere"): o.hide_render = True
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = not t.name.startswith("idle")
            o.animation_data.action = None
    root = bpy.data.objects.new(name + "_place", None); scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.matrix_world = Matrix.Rotation(math.radians(turn), 4, "Z"); scene.frame_set(20); view.update(); lo, hi = bounds(new)
    root.matrix_world = Matrix.Translation((x - lo.x, -lo.y, 0)) @ root.matrix_world; view.update(); w = hi.x - lo.x; spots.append(dict(name=name, title=a["title"], x=round(x, 3), width=round(w, 3), height=round(hi.z, 3))); x += w + GAP
length = math.ceil(x)
def paint(name, colour, rough=.7): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough; return m
black, white = paint("kerb_black", (.012, .012, .013)), paint("kerb_white", (.80, .80, .78))
for i in range(length):  # the kerb: one block is one metre
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i + .5, -.55, -.16)); o = bpy.context.object; o.scale = (.988, .30, .32); o.data.materials.append(black if i % 2 else white); bpy.ops.object.modifier_add(type="BEVEL"); o.modifiers[0].width = .02; o.modifiers[0].segments = 3
bpy.ops.mesh.primitive_plane_add(size=1, location=(length / 2, 7.6, 0)); floor = bpy.context.object; floor.scale = (length + 40, 16, 1); floor.is_shadow_catcher = True
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.6; sun.data.angle = math.radians(4); sun.rotation_euler = (math.radians(48), 0, math.radians(-32)); scene.collection.objects.link(sun)
world = bpy.data.worlds.new("sky"); scene.world = world; world.use_nodes = True; world.node_tree.nodes["Background"].inputs[0].default_value = (.80, .88, 1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = .85
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam; t = math.radians(TILT); low = -.42; high = TOP; mid = (low + high) / 2
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(length, high - low); cam.data.clip_end = 300; cam.location = (length / 2, -60 * math.cos(t), mid + 60 * math.sin(t)); cam.rotation_euler = (math.pi / 2 - t, 0, 0)
r = scene.render; r.engine = "CYCLES"; r.film_transparent = True; r.resolution_x, r.resolution_y = round(length * SCALE), round((high - low) * SCALE); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"; scene.cycles.samples = 64; scene.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; scene.cycles.device = "GPU"
except Exception as e: print("CPU:", e)
os.makedirs(OUT, exist_ok=True); json.dump(dict(length=length, low=low, high=high, assets=spots), open(f"{OUT}/street.json", "w"), indent=1, ensure_ascii=False); r.filepath = f"{OUT}/street.png"; bpy.ops.render.render(write_still=True); print("STREET LENGTH", length, "m", len(spots))
