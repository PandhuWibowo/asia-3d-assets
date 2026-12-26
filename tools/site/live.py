"""Renders the moving street at the top of the README: real assets at one scale, by day and by night, in a loop without a visible end.
    blender -b --factory-startup -P tools/site/live.py -- <day|night> <pixels per metre> <output folder> [frame,frame,...]
Writes one transparent PNG per frame. tools/site/live.sh renders both and packs them into docs/live-day.webp and docs/live-night.webp."""
import bpy, glob, math, os, random, sys, time
from mathutils import Matrix, Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); args = sys.argv[sys.argv.index("--") + 1:]
NIGHT, SCALE, OUT = args[0] == "night", float(args[1]), args[2]
LOOP, FPS = 30, 12  # seconds, pictures per second
WIDE, LOW, HIGH, TILT = 40.0, -1.35, 12.65, math.radians(9)
LEFT, RIGHT = -90, 90  # turns that make a front look along the street
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene; view = scene.view_layers[0]; scene.render.fps = 24
moves = []  # functions that put things in place for a moment of the loop, in seconds

def load(name, x=0, y=0, turn=0, z=0, scale=(1, 1, 1), level=""):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(f"{ROOT}/assets/*/{name}/{name}{level}.glb")[0]); new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if o.name.startswith("Icosphere")]: new.remove(o); bpy.data.objects.remove(o)
    root = bpy.data.objects.new(name + "_place", None); scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.rotation_euler.z = math.radians(turn); root.location = (x, y, z); root.scale = scale; root["parts"] = [o.name for o in new]; return root
def parts(root): return [bpy.data.objects[n] for n in root["parts"]]
def clip(root, name, rate=1.0, phase=0.0):
    """Plays one animation of a character, stretched a little so that a whole number of cycles fits into the loop."""
    for o in parts(root):
        if not o.animation_data: continue
        o.animation_data.action = None
        for t in o.animation_data.nla_tracks:
            t.mute = not t.name.startswith(name)
            if t.mute: continue
            s = t.strips[0]; length = s.action_frame_end - s.action_frame_start; cycles = max(1, round(LOOP * 24 * rate / length)); s.scale = LOOP * 24 / cycles / length; s.repeat = cycles + 2; s.frame_start = -length * s.scale * (1 + phase % 1)
def person(name, x, y, turn, what="idle", rate=1.0, phase=0.0): p = load(name, x, y, turn); clip(p, what, rate, phase); return p
def walker(name, y, way, start):
    """Crosses the whole street once per loop. way is -1 to the left, 1 to the right."""
    span = WIDE + 2.4; p = person(name, 0, y, LEFT if way < 0 else RIGHT, "walk", span / LOOP / 1.24, start * 3.7); moves.append(lambda s: setattr(p.location, "x", -1.2 + (start + way * s / LOOP) % 1 * span)); return p
def roll(root, axis, sign):
    wheels = [o for o in parts(root) if "wheel" in o.name]
    for w in wheels: w.rotation_mode = "XYZ"
    radius = {w: max(w.matrix_world.translation.z, .2) for w in wheels}
    return lambda way: [w.rotation_euler.__setitem__(axis, sign * way / radius[w]) for w in wheels]
def headlamp(root, z, y, power, side=0):
    if not NIGHT: return
    d = bpy.data.lights.new("headlamp", "SPOT"); d.energy = power; d.color = (1, .93, .8); d.spot_size = math.radians(70); d.spot_blend = .8; d.shadow_soft_size = .06; d.use_shadow = False; d.use_custom_distance = True; d.cutoff_distance = 12; o = bpy.data.objects.new("headlamp", d); scene.collection.objects.link(o); o.parent = root; o.location = (side, y, z); o.rotation_euler = (math.radians(76), 0, math.radians(180))
def ride(root, y, way, speed, start):
    """Drives through once per loop: comes in at `start` seconds."""
    spin = roll(root, 0, 1); root.rotation_euler.z = math.radians(LEFT if way < 0 else RIGHT); root.location.y = y; root.location.z = ROAD
    def move(s): d = (s - start) % LOOP * speed; root.location.x = -7 + d if way > 0 else WIDE + 7 - d; spin(d)
    moves.append(move)
def ojol(bike):
    root = load(bike); rider = person("ojol_rider", 0, 0, 0, "sit"); rider.parent = root; headlamp(root, .8, -.75, 260); return root

# ---------------------------------------------------------------- the ground
def paint(name, colour, rough=.8): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = rough; return m
def slab(x0, x1, y0, y1, z0, z1, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material)
    if bevel: m = o.modifiers.new("round", "BEVEL"); m.width = bevel; m.segments = 3
    return o
ROAD, BACK, FLOOR = -.16, 15.0, .54; black, white = paint("kerb_black", (.012, .012, .013), .6), paint("kerb_white", (.80, .80, .78), .6); asphalt, paving, grass, line = paint("asphalt", (.052, .054, .058), .85), paint("paving", (.36, .345, .32)), paint("grass", (.115, .19, .045)), paint("line", (.7, .7, .66))
for i in range(int(WIDE)): slab(i + .006, i + .994, -.3, 0, -.5, 0, black if i % 2 else white, .02)  # the kerb: one block is one metre
slab(-20, WIDE + 20, -30, -.3, -.6, ROAD, asphalt); slab(-20, WIDE + 20, 0, 2.7, -.5, -.01, paving); slab(-20, WIDE + 20, 2.7, BACK, -.5, -.02, grass)
for i in range(-1, 14): slab(i * 3 + .4, i * 3 + 2.0, -3.46, -3.34, ROAD - .1, ROAD + .003, line)

# ---------------------------------------------------------------- the sky is the page itself, with a sun or a moon and stars on it
def glow(name, colour, power=1): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*colour, 1); e.inputs[1].default_value = power; t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); return m
def disc(x, up, radius, material, y=70): bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="NGON", location=(x, y, (up - y * math.sin(TILT)) / math.cos(TILT)), rotation=(math.pi / 2 - TILT, 0, 0)); o = bpy.context.object; o.data.materials.append(material); o.visible_shadow = False
if NIGHT:
    disc(9.6, 10.3, .95, glow("moon", (.95, .90, .74), 1.6)); star = glow("star", (.75, .84, 1), 1.1); dice = random.Random(7)
    for i in range(70): disc(dice.uniform(0, WIDE), dice.uniform(6.5, HIGH), dice.choice((.022, .03, .045)), star, 75)
# The sun is added by live.sh, behind everything, so that its yellow stays exact.

# ---------------------------------------------------------------- what stands there
far = load("volcano", 13.5, 46, scale=(.0165, .003, .0145), z=-(46 - BACK) * math.tan(TILT) - .6)
for o in parts(far):  # the air in front of a mountain that is far away
    for m in o.data.materials:
        t = m.node_tree; end = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); skin = end.inputs[0].links[0].from_socket; air = t.nodes.new("ShaderNodeEmission"); air.inputs[0].default_value = (.016, .026, .052, 1) if NIGHT else (.42, .56, .66, 1); mix = t.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = .8; t.links.new(skin, mix.inputs[1]); t.links.new(air.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], end.inputs[0])
load("coconut_palm", 1.9, 6.6); load("warung", 5.4, 5.3); load("banana_plant", 8.7, 9.2); load("pecel_lele_tent", 12.6, 5.6); load("bamboo_clump", 17.6, 12.0); load("joglo", 24.2, 9.6); load("gamelan_set", 24.2, 8.9, z=FLOOR); load("guard_post", 32.4, 5.6); load("mango_tree", 37.4, 11.2); load("delman", 37.0, 3.9, LEFT)
for x in (-12.4, 17.6, 47.6): pole = load("utility_pole", x, 2.1)
person("shopkeeper", 5.2, 5.2, 0, "idle", 1, .2); person("javanese_woman", 20.3, 3.3, 62, "talk", 1, .1); person("balinese_woman", 21.25, 3.35, -70, "idle", 1, .5); person("police_officer", 30.2, 3.5, -12, "idle", 1, .8)
# ---------------------------------------------------------------- what moves: traffic keeps left, so the lane at the kerb goes to the right
walker("villager_woman", 1.5, 1, .12); walker("javanese_man", 2.2, -1, .93); walker("farmer", 2.0, 1, .55); walker("minang_woman", 1.2, -1, .46)
ride(ojol("underbone_motorcycle"), -1.7, 1, 7.2, 1.0); van = load("angkot"); headlamp(van, .65, -1.95, 420, .5); headlamp(van, .65, -1.95, 420, -.5); ride(van, -4.6, -1, 6.4, 6.5)
ride(ojol("maxi_scooter_sport"), -1.9, 1, 7.8, 15.0); truck = load("pickup_truck"); headlamp(truck, .65, -2.0, 420, .5); headlamp(truck, .65, -2.0, 420, -.5); ride(truck, -4.6, -1, 6.6, 19.0); ride(ojol("maxi_scooter_elegant"), -4.9, -1, 7.6, 27.0)
cart = load("bakso_cart", 0, -6.35, 0, ROAD); spin = roll(cart, 1, -1); seller = person("villager_man", 1.62, 0, LEFT, "walk", (WIDE + 5) / LOOP / 1.24); seller.parent = cart; view.update(); rig = next(o for o in parts(seller) if o.type == "ARMATURE")
for side, y in (("l", .27), ("r", -.27)):  # his hands stay on the handles
    hold = bpy.data.objects.new("hold_" + side, None); scene.collection.objects.link(hold); hold.parent = cart; hold.location = (1.13, y, .97); c = rig.pose.bones["lowerarm_" + side].constraints.new("IK"); c.target = hold; c.chain_count = 2
def push(s): d = (s / LOOP + .30) % 1 * (WIDE + 5); cart.location.x = WIDE + 1.5 - d; spin(d)
moves.append(push)

# ---------------------------------------------------------------- light
def lamp(kind, place, power, colour, size=.1, shadow=False, reach=9):
    d = bpy.data.lights.new("lamp", kind); d.energy = power; d.color = colour; d.shadow_soft_size = size; d.use_shadow = shadow; d.use_custom_distance = True; d.cutoff_distance = reach; o = bpy.data.objects.new("lamp", d); scene.collection.objects.link(o); o.location = place
    if kind == "SPOT": d.spot_size = math.radians(118); d.spot_blend = .7
    return o
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(46), 0, math.radians(-34)); sun.data.angle = math.radians(2); world = bpy.data.worlds.new("sky"); scene.world = world; world.use_nodes = True; sky = world.node_tree.nodes["Background"]
if NIGHT:
    sun.data.energy = .95; sun.data.color = (.55, .70, 1); sky.inputs[0].default_value = (.16, .24, .46, 1); sky.inputs[1].default_value = .5; warm, tube = (1, .70, .38), (.86, .95, 1)
    lamp("POINT", (5.3, 4.1, 2.3), 130, warm); lamp("POINT", (5.3, 2.9, 2.1), 60, warm)
    for x in (10.4, 12.6, 14.8): lamp("POINT", (x, 5.2, 2.35), 120, tube if x == 12.6 else warm)
    for x in (21.6, 24.2, 26.8): lamp("POINT", (x, 7.6, 2.9), 190, warm)
    lamp("POINT", (32.4, 4.8, 2.3), 90, warm); lamp("SPOT", (17.6, .1, 6.9), 2600, (1, .86, .62), .12, True, 16)
    for m in bpy.data.materials:  # bulbs and tubes in the assets glow by themselves
        b = m.node_tree and m.node_tree.nodes.get("Principled BSDF")
        if b and any(k in m.name for k in ("bulb", "neon", "lamp_led", "led", "glass_lamp", "headlight")): b.inputs["Emission Color"].default_value = (*(tube if "neon" in m.name else (1, .82, .55)), 1); b.inputs["Emission Strength"].default_value = 14
else: sun.data.energy = 3.9; sun.data.color = (1, .95, .87); sky.inputs[0].default_value = (.74, .86, 1, 1); sky.inputs[1].default_value = .85

# ---------------------------------------------------------------- camera and pictures
mid = (LOW + HIGH) / 2; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = WIDE; cam.data.clip_end = 300; cam.location = (WIDE / 2, -60 * math.cos(TILT), mid + 60 * math.sin(TILT)); cam.rotation_euler = (math.pi / 2 - TILT, 0, 0)
r = scene.render; r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in r.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"; r.film_transparent = True; r.resolution_x, r.resolution_y = round(WIDE * SCALE), round((HIGH - LOW) * SCALE); r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 5
scene.eevee.taa_render_samples = 16; scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"; scene.view_settings.exposure = .35 if NIGHT else 0
os.makedirs(OUT, exist_ok=True)
for f in ([int(n) for n in args[3].split(",")] if len(args) > 3 else range(LOOP * FPS)):
    began = time.time(); s = f / FPS; scene.frame_set(round(s * 24)); [m(s) for m in moves]; view.update(); r.filepath = f"{OUT}/{f:04d}.png"; bpy.ops.render.render(write_still=True); print(f"FRAME {f} {time.time() - began:.2f} s", flush=True)
print("STREET DONE", r.resolution_x, r.resolution_y)
