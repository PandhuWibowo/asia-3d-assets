"""Save assets: GLB, LODs, preview photos, and size info."""
from shapes import *
import json, os
FAST = bool(os.environ.get("FAST"))  # small photos and no LODs, for quick tries
def triangles(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def uv_box(o):
    """Box-projected UVs, 1 unit = 1 metre."""
    me = o.data; u = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); n = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", n); ax = np.abs(n.reshape(-1, 3)).argmax(1); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); a = np.repeat(ax, lt); q = v[vi]
    out = np.where((a == 0)[:, None], q[:, [1, 2]], np.where((a == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]])); u.data.foreach_set("uv", out.astype(np.float32).ravel())
def studio(large, res=(1200, 800), resample=48):
    if FAST: res, resample = tuple(int(r * .63) for r in res), 20
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = resample; sc.cycles.use_denoising = True
    try:
        if os.environ.get("CPU"): raise RuntimeError("CPU=1")
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
        for d in p.devices: d.use = d.type == "METAL"
        sc.cycles.device = "GPU"
    except Exception as e: print("no GPU", e)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
    w = bpy.data.worlds.new("world_bg"); sc.world = w; w.use_nodes = True; N = w.node_tree; bg = N.nodes["Background"]; t = N.nodes.new("ShaderNodeTexEnvironment"); f = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/studiolights/world/studio.exr"); t.image = bpy.data.images.load(f); N.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
    lp = N.nodes.new("ShaderNodeLightPath"); b2 = N.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value = (.42, .43, .44, 1); mx = N.nodes.new("ShaderNodeMixShader"); N.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); N.links.new(bg.outputs[0], mx.inputs[1]); N.links.new(b2.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], N.nodes["World Output"].inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=large * 40); l = bpy.context.object; l.name = "_floor"; m = bpy.data.materials.new("_floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.42, .42, .41, 1); b.inputs["Roughness"].default_value = .55; l.data.materials.append(m)
    for pos, power, uk in (((1.3, -1.6, 1.9), 65, 1.1), ((-1.8, -.6, 1.3), 28, 1.4), ((.3, 1.8, 1.6), 45, .8)):
        L = bpy.data.lights.new("_l", "AREA"); L.energy = power * large ** 2; L.size = uk * large; x = bpy.data.objects.new("_l", L); x.location = Vector(pos) * large; x.rotation_euler = (Vector((0, 0, .3 * large)) - x.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(x)
    c = bpy.data.objects.new("_kam", bpy.data.cameras.new("_kam")); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 70; return c
def photo(cam, files, direction, target, spacing):
    """direction: (degrees around from the front, degrees up)."""
    a, e = math.radians(direction[0]), math.radians(direction[1]); t = Vector(target); cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * spacing; cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); s = bpy.context.scene; s.render.filepath = files; bpy.ops.render.render(write_still=True)
def export_asset(folder, name, obs, info, lod=(.35, .12), photo_=((38, 14), (90, 5), (0, 6), (215, 16)), repeat_every=True, color=None):
    os.makedirs(folder, exist_ok=True)
    for h, w in (color or {}).items():
        m = bpy.data.materials.get(h)
        if m: q = (*to_linear(w), 1); m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = q; m.diffuse_color = q
    root_dir = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root_dir); lo, hi = np.full(3, 9.), np.full(3, -9.); bpy.context.view_layer.update()
    for o in obs:
        restore(o); uv_box(o); o.parent = root_dir; q = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    def write_action(b):
        bpy.ops.object.select_all(action="DESELECT"); root_dir.select_set(True)
        for o in obs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=b, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_animations=False)
    n = sum(map(triangles, obs)); write_action(f"{folder}/{name}.glb"); dims = hi - lo
    info = dict(name=name, **info, size_m=dict(length=round(float(dims[1]), 3), width=round(float(dims[0]), 3), height=round(float(dims[2]), 3)), triangles=n, parts=[o.name for o in obs], material=sorted({m.name for o in obs for m in o.data.materials if m}))
    if photo_:
        B = float(np.linalg.norm(dims)) * .88; k = studio(B); c = (hi + lo) / 2
        for i, f in enumerate(photo_): photo(k, f"{folder}/preview{'' if i == 0 else '_%d' % i}.png", f, c, B * 2.55)
    for i, r in enumerate(() if FAST else lod, 1):
        for o in obs:
            # Loose parts that share a point are simplified together; normals are recomputed.
            if i == 1:
                a = o.data.attributes.get("custom_normal")
                if a: o.data.attributes.remove(a)
                bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0002); bm.to_mesh(o.data); bm.free()
            m = o.modifiers.new("lod", "DECIMATE"); m.ratio = r
        d = bpy.context.evaluated_depsgraph_get(); light = [bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d) for o in obs]; full = [o.data for o in obs]
        for o, q in zip(obs, light):
            # The edges are found after simplifying, and every point takes its normal from the large faces around it. Otherwise the long, thin triangles that are left over draw dark streaks on flat panels.
            o.modifiers.clear(); o.data = q; smooth_all(o, 35 if i == 1 else 45); w = o.modifiers.new("shade", "WEIGHTED_NORMAL"); w.mode = "FACE_AREA"; w.weight = 100; w.keep_sharp = True
        write_action(f"{folder}/{name}_lod{i}.glb"); info[f"triangles_lod{i}"] = sum(map(triangles, obs))
        for o, q, a in zip(obs, light, full): o.modifiers.clear(); o.data = a; bpy.data.meshes.remove(q)
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, n, info["size_m"])
