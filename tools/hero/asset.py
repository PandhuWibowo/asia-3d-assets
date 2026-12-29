"""Reads the normal build of an asset for make.py and try.py: what its materials are, and its shape with the round things rounded."""
import bpy, json, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from bake import corners, say
from nodes import G, X
from pack import split
import large, recipes, shape
SOFT = "leaf", "cloth", "braided", "webbing", "knit", "net", "food", "fur", "paper", "leather"  # what bends without corners
class Look:
    """What a material looks like in the file, and what kind of thing it is."""
    def __init__(s, m, J, own):
        textured = lambda t: bpy.data.images[J["images"][J["textures"][t["index"]]["source"]]["name"]]; p, e = m.get("pbrMetallicRoughness", {}), m.get("extensions", {}); s.name = m["name"]; s.factor = p.get("baseColorFactor", [1, 1, 1, 1]); s.rough, s.metal = p.get("roughnessFactor", 1.), p.get("metallicFactor", 1.); s.color, s.arm, s.bump = (textured(t) if t else None for t in (p.get("baseColorTexture"), p.get("metallicRoughnessTexture"), m.get("normalTexture"))); s.strength = m.get("normalTexture", {}).get("scale", 1.)
        s.mode = m.get("alphaMode", "OPAQUE"); s.glow = np.array(m.get("emissiveFactor", [0, 0, 0])) * e.get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.); s.coat = e.get("KHR_materials_clearcoat", {}).get("clearcoatFactor", 0.); s.kind = own.get("kinds", {}).get(s.name) or recipes.sort(s.name, 0 if s.arm else s.metal, s.factor[3] if s.mode == "BLEND" else 1., s.glow.max(), s.mode == "MASK")
        s.group = "leaf" if s.kind == "leaf" else "clear" if s.mode == "BLEND" else "main"; s.screen = "emissiveTexture" in m; s.fuzz = own.get("fuzz", {}).get(s.name); s.finish = (tuple(np.round(s.glow, 3)), round(s.coat, 2), s.screen, *((s.fuzz,) if s.fuzz else ())) if s.group == "main" else None; s.skin = None
    def base(s, g):
        """The values the asset already has, for the recipe to work on."""
        c = tuple(s.factor[:3]) + (1.,); a = s.factor[3]
        if s.color: s.color.colorspace_settings.name = "sRGB"; t, ta = g.tex(s.color, smooth="Cubic"); c = g.mix(1., t, c, "MULTIPLY") if min(s.factor[:3]) < 1 else t; a = ta * a if s.mode == "BLEND" else a
        r, m = s.rough, s.metal
        if s.arm: s.arm.colorspace_settings.name = "Non-Color"; _, y, z = g.rgb(g.tex(s.arm, smooth="Cubic")[0]); r, m = y * r, z * m
        out = dict(color=c, rough=r, metal=m, alpha=a, height=0., picture=bool(s.color), name=s.name)
        if s.skin:  # painted by surfaces.py: sharper than any picture of the asset
            ci, ri, mean, ro = large.surface(s.skin, 2048); f = large.tint(s) / np.maximum(mean, 1e-4); h, x, _ = g.rgb(g.tex(ri, smooth="Cubic")[0]); y = s.rough
            if s.arm: q = np.empty(len(s.arm.pixels), np.float32); s.arm.pixels.foreach_get(q); y *= float(q[1::s.arm.channels].mean())
            return {**out, "color": g.mix(1., g.tex(ci, smooth="Cubic")[0], (*map(float, f), 1.), "MULTIPLY"), "rough": (x - ro) * .8 + y, "metal": 0., "height": h, "skin": y}
        if s.bump: s.bump.colorspace_settings.name = "Non-Color"; out["tilt"] = g.bumped(s.bump, s.strength)
        return out
    def dress(s, g, thing): g.shine, g.fuzz = (s.glow, s.screen), s.fuzz; b = s.base(g); g.finish({**b, **recipes.KINDS.get(s.kind, recipes.plastic)(g, thing, b)})
def limit(v, a, b): return min(max(v, a), b)
class Asset:
    def __init__(s, name, source, info):
        s.name = name; s.info = json.load(open(info)); own = s.own = recipes.settings(name); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=source); sc = bpy.context.scene; bpy.context.view_layer.update(); J = split(source)[0]; s.looks = L = [Look(m, J, own) for m in J["materials"]]; say(name, {l.name: l.kind for l in L})
        s.nodes = [o for o in bpy.data.objects if o.type == "MESH"]; s.first = {}; [s.first.setdefault(o.data, o) for o in s.nodes]; box = np.array([o.matrix_world @ Vector(c) for o in s.nodes for c in o.bound_box]); s.lo, s.hi = box.min(0), box.max(0); D = s.size = float(np.linalg.norm(s.hi - s.lo)); s.low, s.high = s.lo[2], s.hi[2]
        s.radius, s.near, s.far = limit(D * .0012, .0003, .004), limit(D * .012, .003, .05), limit(D * .14, .05, .6); s.thing = recipes.Thing(name, s.info["category"], D, s.low, s.high); s.thing.discs = s.discs(); tol = own.get("tol", D / 12000); budget = min(own.get("budget", 260000), 220000 if "TWIN" in os.environ else 1e9); total = sum(len(me.loop_triangles) for me in s.first if not me.calc_loop_triangles()); s.parts = {}; before = after = moved = 0; clear = [i for i, l in enumerate(L) if l.group != "main"]
        for me, o in s.first.items():
            t = o.modifiers.new("t", "TRIANGULATE"); t.keep_custom_normals = True; d = bpy.context.evaluated_depsgraph_get(); flat = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d); o.modifiers.remove(t); x = bpy.data.objects.new("tmp", flat); x.matrix_world = o.matrix_world
            if not flat.uv_layers: flat.uv_layers.new(name="UVMap")
            flat.uv_layers[0].name = "UVMap"; c = corners(x, ("UVMap",)); slots = np.array([next(i for i, l in enumerate(L) if m.name in (l.name, l.name + ".001")) for m in flat.materials] or [0]); q = shape.clean(dict(P=c["P"], N=c["N"], U=c["UVMap"], M=slots[np.minimum(c["M"], len(slots) - 1)])); q, k = large.apart(q, limit(D * 1e-4, .00015, .0015)); moved += k; before += len(c["P"])
            see = np.isin(q["M"], clear); P = q["P"][~see].reshape(-1, 3).astype(float); q["H"] = shape.hidden(q, BVHTree.FromPolygons([Vector(p) for p in P], [(i, i + 1, i + 2) for i in range(0, len(P), 3)]), D * own.get("reach", .3)) & ~see if len(P) else np.zeros(len(q["P"]), bool)
            q["S"] = np.isin(q["M"], [i for i, l in enumerate(L) if l.kind in SOFT]); s.parts[me] = q = shape.rounded(shape.eased(q), tol, max(int(budget * len(q["P"]) / max(total, 1)), len(q["P"]))); after += len(q["P"]); bpy.data.objects.remove(x)
        say(f"triangles {before} -> {after}, size {D:.2f} m, arcs within {tol * 1000:.3f} mm, {moved} overlaps moved apart, never seen {sum(int(q['H'].sum()) for q in s.parts.values())}")
    def discs(s):
        """Middle, axis, and radius of every brake disc. Its pattern repeats all around, so the middle of its surface lies on the axis."""
        out = []
        for o in s.nodes:
            c = corners(o, ()); names = [m.name.split(".")[0] if m else "" for m in o.data.materials]; on = np.isin(c["M"], [i for i, n in enumerate(names) if any(l.name == n and l.kind == "rotor" for l in s.looks)])
            if not on.any(): continue
            P = c["P"][on].astype(float); w = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); m = (P.mean(1) * w[:, None]).sum(0) / w.sum(); d = P.reshape(-1, 3) - m; axis = np.linalg.eigh(np.einsum("n,ni,nj->ij", np.repeat(w, 3), d, d))[1][:, 0]; out.append((tuple(m), tuple(axis), float(np.linalg.norm(d - np.outer(d @ axis, axis), axis=1).max())))
        say("brake discs", [(np.round(m, 3).tolist(), round(r, 4)) for m, _, r in out]) if out else None; return out
