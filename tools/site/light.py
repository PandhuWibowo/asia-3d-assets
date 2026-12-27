"""Makes light copies for the game in site/play: characters for the crowd, motorcycles for the traffic, and heroes for the distance.
    blender -b --factory-startup -P tools/site/light.py -- villager_man farmer
    HERO=folder/with/web/copies blender -b --factory-startup -P tools/site/light.py -- angkot_far becak_far
A character becomes one mesh of about 2,500 triangles with one picture, without fingers and face bones, so many can be drawn at once.
A motorcycle keeps its moving parts. NAME_far is made from the hero of NAME, with the same pictures on far fewer triangles, so that a thing looks the same from a distance and from close by.
The files go to site/play/light and are part of the repository, because GitHub has no Blender."""
import bpy, bmesh, json, math, os, pathlib, struct, sys
import numpy as np
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / "site/play/light"; SIDE = 1024
CLIPS = {"idle", "walk", "talk", "sit"}; LEAVE = {"seat", "glass_clear", "lashes", "plate_text", "brake_disc", "screen", "glass_lamp"}
def start(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); f = next(ROOT.glob(f"assets/*/*/{name}.glb")); raw = f.read_bytes()
    bpy.ops.import_scene.gltf(filepath=str(f), merge_vertices=True); return json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
def count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def tidy(o, leave=LEAVE):
    """No shape keys, no inner parts, no doubled points, and soft shading."""
    if o.data.shape_keys: o.shape_key_clear()
    names = [m.name.split(".")[0] if m else "" for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if names and names[f.material_index] in leave], context="FACES"); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bm.to_mesh(o.data); bm.free()
    if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
def outside(o):
    """Keeps the faces that look away from the middle: a shell has two sides, and only one is seen."""
    v = np.array([p.co for p in o.data.vertices]); mid = (v.min(0) + v.max(0)) / 2; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(f.calc_center_median() - Vector(mid)) < 0], context="FACES"); bm.to_mesh(o.data); bm.free()
def thin(o, most):
    n = count(o)
    if n <= most: return
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new("thin", "DECIMATE"); m.ratio = most / n; m.use_symmetry = False
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name)
def save(name, things, **more):
    OUT.mkdir(parents=True, exist_ok=True); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in things]
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), export_format="GLB", use_selection=True, export_yup=True, export_morph=False, **more)
    print("LIGHT", name, sum(count(o) for o in things if o.type == "MESH"), "triangles", (OUT / f"{name}.glb").stat().st_size // 1024, "kB")

# ---------- Characters ----------
def bone_for(n):
    """Fingers count as the hand, the face as the head, and toes as the foot."""
    if n.startswith("Bip01"): return "head"
    if n[:4] in ("inde", "midd", "ring", "pink", "thum"): return "hand" + n[-2:]
    return "foot" + n[-2:] if n.startswith("ball") else n
def weights(o):
    names = {g.index: bone_for(g.name) for g in o.vertex_groups}; table = []
    for v in o.data.vertices:
        w = {}
        for g in v.groups:
            if g.weight > 0: w[names[g.group]] = w.get(names[g.group], 0) + g.weight
        best = sorted(w.items(), key=lambda x: -x[1])[:4]; s = sum(x for _, x in best) or 1; table.append([(b, x / s) for b, x in best])
    o.vertex_groups.clear(); groups = {b: o.vertex_groups.new(name=b) for b in sorted({b for t in table for b, _ in t})}
    for i, t in enumerate(table): [groups[b].add([i], x, "REPLACE") for b, x in t]
def linear(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def screen(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def picture(mat):
    """The picture behind the base colour of a material."""
    todo = [l.from_node for l in mat.node_tree.links if l.to_socket.name == "Base Color"]
    while todo:
        n = todo.pop()
        if n.type == "TEX_IMAGE": return n.image
        todo += [l.from_node for s in n.inputs for l in s.links]
def room(images):
    """Where each picture goes: three large places, then smaller ones."""
    h, q = SIDE // 2, SIDE // 4; places = [(0, 0, h), (h, 0, h), (0, h, h), (h, h, q), (h + q, h, q), (h, h + q, q), *((h + q + i * q // 2, h + q, q // 2) for i in range(2))]; assert images <= len(places); return places
def atlas(parts, looks):
    """One picture for everything, and texture coordinates that fit it."""
    big = np.ones((SIDE, SIDE, 4), np.float32); big[..., :3] = .5; use = {}
    for o in parts:
        uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2) if len(uv) else np.zeros((0, 2))
        for p in o.data.polygons:
            m = o.data.materials[p.material_index]; use.setdefault(m, [0, []]); use[m][0] += p.area; use[m][1].append((o, p.loop_start, p.loop_total))
        o["uv"] = 0; o.data["_uv"] = 0; UV[o.name] = uv
    order = {"body_main": 0, "head_main": 1, "skin": 1}; shown = sorted((m for m in use if picture(m)), key=lambda m: (order.get(m.name.split(".")[0], 2), -use[m][0])); places = room(len(shown)); cells = 0
    for m in use:
        look = looks.get(m.name.split(".")[0], {}); tint = np.array(look.get("baseColorFactor", (1, 1, 1, 1))[:3]); image = picture(m); spans = use[m][1]
        if not image:
            x, y, s = SIDE // 2 + SIDE // 4 + (cells % 8) * 32, SIDE - 128 + (cells // 8) * 32, 32; cells += 1; big[y:y + s, x:x + s, :3] = screen(tint)
            for o, a, n in spans: UV[o.name][a:a + n] = ((x + 16) / SIDE, (y + 16) / SIDE)
            continue
        x, y, s = places[shown.index(m)]; all_ = np.concatenate([UV[o.name][a:a + n] for o, a, n in spans]); lo, hi = np.floor(all_.min(0) + 1e-3), np.ceil(all_.max(0) - 1e-3); turns = np.maximum(hi - lo, 1).astype(int)
        copy = image.copy(); w, h = max(8, s // turns[0]), max(8, s // turns[1]); copy.scale(int(w), int(h)); px = np.empty(int(w * h) * 4, np.float32); copy.pixels.foreach_get(px); px = np.tile(px.reshape(int(h), int(w), 4), (turns[1], turns[0], 1)); px = np.pad(px, ((0, max(0, s - px.shape[0])), (0, max(0, s - px.shape[1])), (0, 0)), "edge")[:s, :s]
        big[y:y + s, x:x + s, :3] = screen(linear(px[..., :3]) * tint); real = np.array((w * turns[0], h * turns[1])); edge = 2
        for o, a, n in spans: UV[o.name][a:a + n] = (np.array((x, y)) + edge + (UV[o.name][a:a + n] - lo) / turns * (np.minimum(real, s) - 2 * edge)) / SIDE
    for o in parts: o.data.uv_layers[0].data.foreach_set("uv", UV[o.name].astype(np.float32).ravel())
    img = bpy.data.images.new("crowd", SIDE, SIDE); img.pixels.foreach_set(np.clip(big, 0, 1).ravel()); img.pack(); return img
UV = {}
def person(name):
    d = start(name); looks = {m["name"]: m.get("pbrMetallicRoughness", {}) for m in d["materials"]}; rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); parts = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    for o in list(parts):
        if "visor" in o.name: parts.remove(o); bpy.data.objects.remove(o); continue
        tidy(o, LEAVE | {"plastic", "plastic_smooth"} if "helmet" in o.name else LEAVE); weights(o); whole = any(m and m.name.startswith("head_main") for m in o.data.materials)
        if "helmet" in o.name: outside(o)
        thin(o, 1900 if whole else 1000 if o.name.startswith("Body") else 700 if "head_" in o.name else 950 if "cloth_1" in o.name else 420 if "cloth" in o.name else 260)
    parts = [o for o in parts if count(o)]; image = atlas(parts, looks)
    m = bpy.data.materials.new("crowd"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .85; b.inputs["Metallic"].default_value = 0
    for o in parts:
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)[1:]]; o.data.uv_layers[0].name = "UVMap"; [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = "person"
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); [rig.data.edit_bones.remove(e) for e in list(rig.data.edit_bones) if bone_for(e.name) != e.name]; bpy.ops.object.mode_set(mode="OBJECT")
    for a in list(bpy.data.actions):
        if a.name.split("_")[0].split(".")[0] not in CLIPS: bpy.data.actions.remove(a)
    save(name, [rig, o], export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True, export_image_format="JPEG", export_image_quality=88, export_normals=True, export_tangents=False)

# ---------- Motorcycles ----------
def bike(name):
    start(name); parts = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in parts:
        tidy(o, LEAVE - {"seat"}); thin(o, {"bodywork": 1300, "engine": 420, "steering": 520}.get(o.name, 300))
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); bm = bmesh.new(); bm.from_mesh(o.data); [setattr(e, "smooth", e.calc_face_angle(0) < .7) for e in bm.edges]; bm.to_mesh(o.data); bm.free()
    save(name, [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY")], export_animations=False)

# ---------- Heroes seen from a distance ----------
def mean(image, channel):
    """The usual value of one channel, over the part of the picture that is in use."""
    a = np.empty(image.size[0] * image.size[1] * 4, np.float32); image.pixels.foreach_get(a); a = a.reshape(-1, 4); used = a[:, :3].max(1) > .02; return float(np.median(a[used, channel])) if used.any() else .5
def flat(o, angle=2.2):
    """Flat panels become large faces first. There the pictures stay exactly in place, and lettering and stripes stay straight."""
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new("flat", "DECIMATE"); m.decimate_type = "DISSOLVE"; m.angle_limit = math.radians(angle); m.delimit = {"MATERIAL", "UV", "SEAM"}; t = o.modifiers.new("three", "TRIANGULATE")
    with bpy.context.temp_override(object=o, active_object=o): [bpy.ops.object.modifier_apply(modifier=n) for n in (m.name, t.name)]
def far(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(HERO / f"{name}_hero_web.glb"), merge_vertices=True); parts = [o for o in bpy.data.objects if o.type == "MESH"]
    v = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in parts]); most = min(14000, 900 + 4600 * float(np.linalg.norm(v.max(0) - v.min(0)))); inner = lambda o: all(m and m.name.endswith("_inner") for m in o.data.materials)
    weight = {o: math.sqrt(sum(p.area for p in o.data.polygons)) * (.45 if inner(o) else 1) for o in parts}; total = sum(weight.values())
    for m in {m for o in parts for m in o.data.materials if m}:
        t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); orm = next((n.image for n in t.nodes if n.type == "TEX_IMAGE" and "_orm" in n.image.name), None); clear = m.name.endswith("glass")
        rough, metal = (mean(orm, 1), mean(orm, 2)) if orm else (b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value); keep = picture(m); alpha = float(np.median(np.array(keep.pixels[:])[3::4])) if clear and keep else 1.
        glow = b.inputs["Emission Strength"].default_value; t.links.clear(); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.links.new(b.outputs[0], out.inputs[0]); b.inputs["Roughness"].default_value = max(rough, .12); b.inputs["Metallic"].default_value = metal if metal > .5 else 0; b.inputs["Emission Strength"].default_value = glow
        if clear: c = np.array(keep.pixels[:]).reshape(-1, 4) if keep else np.array([[.1, .1, .1, .3]]); b.inputs["Base Color"].default_value = (*linear(np.median(c[:, :3], 0)), 1); b.inputs["Alpha"].default_value = min(max(alpha, .18), .6)
        elif keep:
            n = next(n for n in t.nodes if n.type == "TEX_IMAGE" and n.image == keep); t.links.new(n.outputs["Color"], b.inputs["Base Color"])
            if max(keep.size) > 512: keep.scale(512 * keep.size[0] // max(keep.size), 512 * keep.size[1] // max(keep.size))
    same = {}
    for o in parts:
        if o.data.name in same: o.data = same[o.data.name]; continue  # four wheels stay one
        first = o.data.name; o.data = same[first] = o.data.copy(); flat(o); thin(o, int(most * weight[o] / total))
        if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); bm = bmesh.new(); bm.from_mesh(o.data); [setattr(e, "smooth", e.calc_face_angle(0) < .7) for e in bm.edges]; bm.to_mesh(o.data); bm.free()
    save(f"{name}_far", [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY")], export_animations=False, export_image_format="WEBP", export_image_quality=86)
HERO = pathlib.Path(os.environ.get("HERO", ROOT / "dist/hero-web"))
for n in sys.argv[sys.argv.index("--") + 1:]: far(n[:-4]) if n.endswith("_far") else (bike if (ROOT / "assets/vehicles" / n).exists() else person)(n)
