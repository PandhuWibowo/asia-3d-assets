# Puts a finished head from assets/heads (and optionally hair) on the body. Run from character.py.
def take(kind, nm, lod=""):
    """Import a head or hairstyle; its origin is the head bone."""
    old = set(bpy.data.objects); pics = set(bpy.data.images); bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/{kind}/{nm}/{nm}{lod}.glb"); new = [x for x in bpy.data.objects if x not in old]; x = next(q for q in new if q.type == "MESH" and q.data.materials); w = x.matrix_world.copy(); x.parent = None; x.modifiers.clear(); x.matrix_world = Matrix()
    for q in new:
        if q is not x: bpy.data.objects.remove(q)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    # Pictures are kept at 1024, enough for a full body.
    for im in [q for q in bpy.data.images if q not in pics]:
        if im.size[0] > 1024: im.scale(1024, 1024)
        alpha = im.depth == 32 and np.array(im.pixels[3::4]).min() < .99; ext = "png" if alpha else "jpg"; im.filepath_raw = f"{TMP}/{nm}_{len(IMAGES)}_{bpy.path.clean_name(im.name)}.{ext}"; im.file_format = "PNG" if alpha else "JPEG"; im.save(); space = im.colorspace_settings.name; k = im.name; path = im.filepath_raw; y = bpy.data.images.load(path); y.colorspace_settings.name = space; im.user_remap(y); bpy.data.images.remove(im); y.name = k
    x.data.transform(w, shape_keys=True); return x
_hb = rig.data.bones["head"].head_local.copy(); _to = Matrix.Translation(_hb) @ Matrix.Scale(f, 4); HEAD = take("heads", C["face"]); HEAD.name = "Head"; HEAD_P = np.array([tuple(v.co) for v in HEAD.data.vertices])
from mathutils.bvhtree import BVHTree as _B
HEAD_TREE = _B.FromPolygons([Vector(p) for p in HEAD_P], [tuple(p.vertices) for p in HEAD.data.polygons])
for _m in HEAD.data.materials:
    _b = next(q for q in _m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); _l = _b.inputs["Base Color"].links
    if _m.name.startswith("skin"):
        _q = [_l[0].from_node]
        while _q[-1].type != "TEX_IMAGE": _q.append(next(i.links[0].from_node for i in _q[-1].inputs if i.links))
        HEAD["skin_image"] = _q[-1].image.name
def _wear(x): x.data.transform(_to, shape_keys=True); a = x.modifiers.new("Armature", "ARMATURE"); a.object = rig; x.parent = rig; return x
_wear(HEAD); HAIR = None
if "hair" in C: HAIR = _wear(take("hair", C["hair"], "_lod1")); HAIR.name = "Hair"; HAIR.vertex_groups.clear(); HAIR.vertex_groups.new(name="head").add(range(len(HAIR.data.vertices)), 1, "REPLACE")
HB_Z = _hb.z; NECK_Y = rig.data.bones["neck_01"].head_local.y
def skin_plain():
    m = bpy.data.materials.new("neck"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*((hexa(C["skin"]) * DARKEN) ** 2.2), 1); b.inputs["Roughness"].default_value = .6; return m
def drop_old_head():
    """Remove the original head and hair from the body, after the measurements are done. The base of the neck stays."""
    low = HB_Z - .058 * f; me.materials.append(skin_plain()); slot = len(me.materials) - 1
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.material_index == MI["opacity"] or (q.material_index == MI["head"] and (min(v.co.z for v in q.verts) > low or max(v.co.y for v in q.verts) > NECK_Y + .025))], context="FACES_ONLY")
    for q in bm.faces:
        if q.material_index == MI["head"]: q.material_index = slot
    bm.to_mesh(me); bm.free()
    if HAIR: objects_made.append(HAIR)
