"""Saves something that builds and paints itself: all levels of detail with previews, or, with HERO=folder, the hero with pictures in 8K, 4K, 2K, and 1K.
LEVEL[0] tells the shape how fine it has to be: 0 = hero, 1 = normal, 2 and 3 = lighter versions."""
import json, sys
from exporter import *
from solid import *
from ground import HERO, PICTURES, SHARP, TMP
SIZE = 1024 * SHARP
def shaded(o):
    """Blender shows the colours of the corners only if the materials ask for them. Returns how they are exported."""
    if not o.data.color_attributes: return "NONE"
    for m in o.data.materials:
        N = m.node_tree; b = N.nodes["Principled BSDF"]
        if m.get("shaded") or not b.inputs["Base Color"].links: continue
        l = b.inputs["Base Color"].links[0]; s = l.from_socket; N.links.remove(l); x, v = N.nodes.new("ShaderNodeMix"), N.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Color"; x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; N.links.new(s, x.inputs[6]); N.links.new(v.outputs[0], x.inputs[7]); N.links.new(x.outputs[2], b.inputs["Base Color"]); m["shaded"] = True
    return "ACTIVE"
def save_hero(name, o):
    """Writes one GLB for every size of the pictures. tools/hero/hero.py starts this and takes the photos."""
    from pack import split, swap
    tint = shaded(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); plain = f"{TMP}/plain.glb"; bpy.ops.export_scene.gltf(filepath=plain, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_tangents=True, export_vertex_color=tint, export_copyright="PandhuWibowo, CC BY 4.0"); kept = {im["name"] for im in split(plain)[0]["images"]}; out = {}
    for i, files in enumerate(PICTURES): k = f"{SIZE // 1024 >> i}k"; out[k] = swap(plain, f"{HERO}/{name}_hero_{k}.glb", {n: files[n] for n in kept if n in files})
    json.dump(dict(name=name, triangles=triangles(o), bytes=out), open(f"{HERO}/{name}_hero.json", "w"), indent=1); print("HERO GLB", name, triangles(o), {k: f"{v / 1e6:.1f} MB" for k, v in out.items()}, flush=True)
def parts(level, o): k = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get("material_index", k); print("PARTS", level, *(f"{m.name}={c}" for m, c in sorted(zip(o.data.materials, np.bincount(k)), key=lambda x: -x[1])))
def release(name, category, title, paint, build, views, lift=.5, stage=None, **info):
    """paint() makes the materials, build() the shape for the level in LEVEL[0]. views: (around, up) or (around, up, x, y, z, distance); lift = height of the middle of the picture; stage(size) builds the place for the photos and gives its camera."""
    folder = f"{sys.argv[sys.argv.index('--') + 1]}/{category}/{name}"; os.makedirs(folder, exist_ok=True); clear_scene(); first = LEVEL[0]; counts = {}; paint()
    if HERO: o = to_object(name, build()); parts(0, o); return save_hero(name, o)
    for level in ((first,) if FAST else (1, 2, 3)):
        LEVEL[0] = level
        if level > first:  # smaller pictures for the lighter versions
            for im in bpy.data.images:
                if im.size[0] >= 512 and im.name[0] != "_": im.scale(im.size[0] // 2, im.size[1] // 2); im.pack()
        o = to_object(name, build()); counts[level] = triangles(o); parts(level, o); tint = shaded(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{f'_lod{level - 1}' if level > first else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color=tint, export_jpeg_quality=88)
        if level == first:
            v = np.array([p.co for p in o.data.vertices]); lo, hi = v.min(0), v.max(0); d = hi - lo; B = float(np.linalg.norm(d)); mats = [m.name for m in o.data.materials]
            if os.environ.get("PHOTO") or not FAST and not os.environ.get("NOPHOTO"):
                import scenery
                if stage: k = stage(B)
                else: k = scenery.outdoors(B); bpy.data.objects["_floor"].location.z = lo[2] - .002; bpy.context.scene.view_settings.exposure = .25; bpy.data.objects["_sun"].rotation_euler = (math.radians(50), 0, math.radians(-50))
                for i, f in enumerate(views): photo(k, f"{folder}/preview{f'_{i}' if i else ''}.png", f[:2], np.array(f[2:5]) if len(f) > 2 else (lo + hi) / 2 * (1, 1, lift), f[5] if len(f) > 2 else B * 1.25)
        bpy.data.objects.remove(o)
    json.dump(dict(name=name, title=title, category=category, **info, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[first], **{f"triangles_lod{k - 1}": c for k, c in counts.items() if k > first}, parts=[name], material=mats), open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, counts, d.round(3), flush=True)
