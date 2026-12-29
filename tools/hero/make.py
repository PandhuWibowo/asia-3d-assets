"""Makes a hero model from the normal build of an asset: rounds the shape, lays it out flat, paints it by the kind of each material (recipes.py), and writes a GLB for every texture size.
    blender -b --factory-startup -P make.py -- gas_cylinder source.glb info.json work out 8192"""
import bpy, json, math, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
NAME, SOURCE, INFO, WORK, OUT, K = sys.argv[sys.argv.index("--") + 1:][:6]; K = int(K); os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True); os.environ.update(HERO=OUT, SHARP=str(K // 1024))  # before the imports: ground.py reads the size when it is loaded
from asset import Asset
from bake import as_image, corners, fill, flat, masks, normals, say
from nodes import G, X
from pack import half, split, swap, textures, write
import green, large, recipes, shape
A = Asset(NAME, SOURCE, INFO); green.shrink(A); BIG = large.prepare(A, A.own); SHADE = []; sc = bpy.context.scene; own, LOOKS, nodes, first, parts, lo, hi, D, low, high, thing = A.own, A.looks, A.nodes, A.first, A.parts, A.lo, A.hi, A.size, A.low, A.high, A.thing; radius, near, far = A.radius, A.near, A.far
for g in ("main", "clear") if BIG else ():  # a strip of twenty metres would not fit into the shared picture in one piece
    ids = [i for i, l in enumerate(LOOKS) if l.group == g]; long = .5 * math.sqrt(max(sum(large.flats(q)[2][np.isin(q["M"], ids)].sum() for q in parts.values()), .04))
    for me, q in parts.items():
        on = np.isin(q["M"], ids)
        if on.any(): a = large.finer({k: v[on] for k, v in q.items()}, lambda p: np.full(p.shape[:-1], long), int(on.sum()) * 4 + 20000); parts[me] = {k: np.concatenate([v[~on], a[k]]) for k, v in q.items()}
stand = [bpy.data.materials.new(l.name + "_stand") for l in LOOKS]; W = {}
for me, q in parts.items(): o = bpy.data.objects.new(first[me].name + "_hero", shape.build(me.name + "_hero", q, stand)); sc.collection.objects.link(o); W[me] = o
for o in nodes: o.hide_render = o.data in first and first[o.data] == o; o.hide_set(True)
if own.get("ground", True): bpy.ops.mesh.primitive_plane_add(size=D * 12, location=(*((lo + hi) / 2)[:2], low - D * 1e-4)); bpy.context.object.name = "ground"
# ---------------------------------------------------------------- textures, one set for all that is solid, one for what is clear, and the shade on what has repeating pictures
SETS, sizes, laid = {}, {}, {me: {} for me in parts}
def tilts(c):
    """How the directions of the old texture layout lie in the new one."""
    def frame(u): e1, e2 = c["P"][:, 1] - c["P"][:, 0], c["P"][:, 2] - c["P"][:, 0]; d1, d2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]; return shape.unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det), shape.unit((e2 * d1[:, :1] - e1 * d2[:, :1]) / det)
    (a, b), (t, s) = frame(c["UVMap"].astype(float)), frame(c["Hero"].astype(float)); z = np.zeros(len(a)); return [np.repeat(np.stack([shape.dot(a, x), shape.dot(b, x), z], 1)[:, None], 3, 1) for x in (t, s)]
rest = sum((large.flats(q)[2] * ~q["H"] * np.isin(q["M"], [i for i, l in enumerate(LOOKS) if l.group == "main"])).sum() for q in parts.values()); KM = min(K, 2 ** math.ceil(math.log2(max(K * .40 * math.sqrt(rest / .5), 256)))) if BIG else K  # what is left gets the same sharpness, not more
for group, size in (("main", KM), ("clear", K // 2), ("tile", K // 2)):
    ids = [i for i, l in enumerate(LOOKS) if l.group == group]; use = {}
    for me, o in W.items():
        keep = np.isin(parts[me]["M"], ids)
        if keep.any(): q = {k: a[keep] for k, a in parts[me].items()}; x = bpy.data.objects.new(f"{o.name}_{group}", shape.build(f"{o.name}_{group}", q, stand)); sc.collection.objects.link(x); use[me] = x
    if not use: continue
    for o in W.values(): o.hide_render = True
    others = [o for o in sc.objects if o.name.endswith("_other")]; [bpy.data.objects.remove(o) for o in others]
    for me, o in W.items():  # the rest of the same part still throws its shade
        rest = ~np.isin(parts[me]["M"], ids) & ~np.isin(parts[me]["M"], [i for i, l in enumerate(LOOKS) if l.group not in ("main", "tile")])
        if rest.any(): x = bpy.data.objects.new(f"{o.name}_other", shape.build(f"{o.name}_other", {k: a[rest] for k, a in parts[me].items()}, stand)); sc.collection.objects.link(x)
    obs = list(use.values()); sharp = np.array([recipes.SHARPER.get(l.kind, 1.) * own.get("sharper", {}).get(l.name, 1.) for l in LOOKS])
    def weight(o): c = corners(o, ()); hide = np.concatenate([parts[me]["H"][np.isin(parts[me]["M"], ids)] for me, x in use.items() if x == o]); n = shape.unit(np.cross(c["P"][:, 1] - c["P"][:, 0], c["P"][:, 2] - c["P"][:, 0]).astype(float)); under = (n[:, 2] < -.7) & (c["P"][:, :, 2].mean(1) < low + (high - low) * .35); return sharp[c["M"]] * np.where(under, .5, 1.) * np.where(hide, .15, 1.)
    if group == "tile":
        shape.unwrap(obs, weight); hollows, _ = masks(obs, size, radius, min(max(D * .012, .03), .15), min(max(D * .12, .3), 1.6), edges=False); a = hollows[..., 1:2].astype(np.float32) * (.55 + .45 * hollows[..., :1]); a = fill(a, hollows.max(2, keepdims=True) > 0); del hollows
        for me, x in use.items():
            q = parts[me]; on = np.isin(q["M"], ids); t = {k: v[on] for k, v in q.items() if k != "D"}; t["V"] = shape.get(x).astype(np.float32); t, lift = large.carved(t, BIG); r = large.finer({k: v[~lift] for k, v in t.items()}, lambda p: np.where(p[..., 2] - low < 1.1, .32, 1.) * max(D / 16, .5) ** .5, int((~lift).sum()) + 60000); lift, t = np.r_[np.zeros(len(r["P"]), bool), np.ones(int(lift.sum()), bool)], {k: np.concatenate([r[k], t[k][lift]]) for k in t}; t["C"] = large.soil(t, large.sample(a[..., 0], t["V"]), thing); t = large.raised(t, lift, BIG); n = int((~on).sum()); parts[me] = {k: np.concatenate([q[k][~on] if k in q else (np.ones if k == "C" else np.zeros)((n, *t[k].shape[1:]), np.float32), t[k]]) for k in t}
        for i in range(4): SHADE.append(write(f"{WORK}/shade_{i}", np.repeat(a, 3, 2), 93)); a = half(a)
        [bpy.data.objects.remove(x) for x in use.values()]; continue
    shape.unwrap(obs, weight); hollows, rounded = masks(obs, size, radius, near, far); G.masks = as_image("masks", hollows); C = [corners(o) for o in obs]; axis, part = (np.concatenate(x) for x in zip(*(shape.traits(dict(P=c["P"])) for c in C))); tilted = any(LOOKS[i].bump for i in ids); extra = [("axis", np.repeat(axis[:, None], 3, 1)), ("part", np.repeat(np.repeat(part[:, None, None], 3, 1), 3, 2))]
    if tilted: tx, ty = zip(*(tilts(c) for c in C)); extra += [("tilt_x", np.concatenate(tx)), ("tilt_y", np.concatenate(ty))]
    for i in ids: LOOKS[i].dress(G(stand[i]), thing)
    R = flat(C, stand, size, extra=extra, tilt=tilted); bpy.data.images.remove(G.masks); n = normals(rounded, R["height"], R["scale"], R["cover"], R.get("tilt")); del rounded; ks = [size >> i for i in range(4)]
    SETS[group] = textures(group, WORK, R["color"], R["orm"], n, R["cover"], hollows[..., 1:2], ks, alpha=group == "clear"); sizes[group] = ks; del R, n, hollows
    for me, x in use.items(): laid[me][group] = shape.get(x)
    for x in use.values(): bpy.data.objects.remove(x)
# ---------------------------------------------------------------- the finished model
if "glTF Material Output" not in bpy.data.node_groups: g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); g.nodes.new("NodeGroupInput")
def stuff(group, finish, title):
    """A material with stand-in pictures. swap() exchanges them for the real ones of every size."""
    m = bpy.data.materials.new(title); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; L = N.links.new; T = []
    for k in "color", "orm", "normal":
        key = f"{group}_{k}"; im = bpy.data.images.get(key)
        if not im: im = bpy.data.images.load(write(f"{WORK}/{key}", np.full((4, 4, 4 if k == "color" and group == "clear" else 3), .5))); im.name = key; im.colorspace_settings.name = "sRGB" if k == "color" else "Non-Color"
        t = N.nodes.new("ShaderNodeTexImage"); t.image = im; T.append(t)
    p, n, g = N.nodes.new("ShaderNodeSeparateColor"), N.nodes.new("ShaderNodeNormalMap"), N.nodes.new("ShaderNodeGroup"); g.node_tree = bpy.data.node_groups["glTF Material Output"]; L(T[0].outputs[0], b.inputs["Base Color"]); L(T[1].outputs[0], p.inputs[0]); L(p.outputs[1], b.inputs["Roughness"]); L(p.outputs[2], b.inputs["Metallic"]); L(p.outputs[0], g.inputs[0]); L(T[2].outputs[0], n.inputs[1]); L(n.outputs[0], b.inputs["Normal"]); m.use_backface_culling = True
    if group == "clear": L(T[0].outputs[1], b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
    if finish and max(finish[0]) > 0: top = max(max(finish[0]), 1.); b.inputs["Emission Color"].default_value = (*(v / top for v in finish[0]), 1); b.inputs["Emission Strength"].default_value = top
    if finish and finish[2]: L(T[0].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = max(finish[0])  # a screen glows with its own picture
    if finish and finish[1] > 0: b.inputs["Coat Weight"].default_value = finish[1]; b.inputs["Coat Roughness"].default_value = .06
    if finish and len(finish) > 3: b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value, b.inputs["Sheen Tint"].default_value = 1., .45, (*finish[3], 1)  # the soft light on cloth, from the finest hairs
    return m
final, slot = [], {}; green.redraw(A)
if BIG:
    shade = bpy.data.images.load(write(f"{WORK}/shade", np.full((4, 4, 3), .5))); shade.name = "shade"; shade.colorspace_settings.name = "Non-Color"
    large.same_tone(parts, LOOKS, BIG)
    for m in list(bpy.data.materials): m.name += "_before" if any(m.name == LOOKS[i].name for i in BIG) else ""
for i, l in enumerate(LOOKS):
    key = (l.group, l.name) if l.group in ("leaf", "tile") else (l.group, l.finish)
    if key not in slot: slot[key] = len(final); plain_ = l.group != "main" or l.finish == ((0., 0., 0.), 0., False); final.append(next(m for m in bpy.data.materials if m.name == l.name) if l.group == "leaf" else large.dressed(l, BIG[i], K // 4, shade) if l.group == "tile" else stuff(l.group, l.finish, f"{NAME}_{l.group if plain_ else l.name}"))
    l.slot = slot[key]
for me, q in parts.items():
    M = q["M"]; U = q["U"].astype(np.float32).copy()
    for group, u in laid[me].items(): U[np.isin(M, [i for i, l in enumerate(LOOKS) if l.group == group])] = u
    o = first[me]; inv = np.array(o.matrix_world.inverted()); lin = np.array(o.matrix_world)[:3, :3]; P = q["P"].astype(float) @ inv[:3, :3].T + inv[:3, 3]; N = shape.unit(q["N"].astype(float) @ lin); new = shape.build(me.name, dict(P=P.astype(np.float32), N=N.astype(np.float32), U=U, M=np.array([l.slot for l in LOOKS])[M]), final)
    if "C" in q: new.uv_layers["Hero"].uv.foreach_set("vector", q["V"].ravel()); c = new.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); c.data.foreach_set("color", np.dstack([q["C"], np.ones(q["C"].shape[:2], np.float32)]).ravel()); new.color_attributes.active_color = c; new.color_attributes.render_color_index = 0
    else: new.uv_layers.remove(new.uv_layers["Hero"])
    for x in nodes:
        if x.data == me: x.data = new
plants = green.grown(A); nodes += [plants] if plants else []
for o in list(sc.objects):
    if o not in nodes and o.type == "MESH": bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in sc.objects: o.hide_set(False); o.hide_render = False; o.select_set(True)
plain = f"{WORK}/plain.glb"; bpy.ops.export_scene.gltf(filepath=plain, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_tangents=True, export_vertex_color="ACTIVE" if BIG else "NONE", export_copyright="PandhuWibowo, CC BY 4.0"); out = {}
kept = {im["name"] for im in split(plain)[0].get("images", [])}
from ground import PICTURES
more = lambda i: {n: f for n, f in {**PICTURES[i], **({"shade": SHADE[i]} if BIG else {})}.items() if n in kept}
for i in range(max(1, min(4, (K // 1024).bit_length()))): k = f"{K // 1024 >> i}k"; out[k] = swap(plain, f"{OUT}/{NAME}_hero_{k}.glb", {f"{s}_{c}": SETS[s][sizes[s][i]][c] for s in SETS for c in ("color", "orm", "normal") if f"{s}_{c}" in kept} | more(i))
json.dump(dict(name=NAME, triangles=sum(len(o.data.polygons) for o in nodes), bytes=out), open(f"{OUT}/{NAME}_hero.json", "w"), indent=1); say("GLB", {k: f"{v / 1e6:.1f} MB" for k, v in out.items()})
