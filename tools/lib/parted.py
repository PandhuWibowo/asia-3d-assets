"""Single things that the people of folk.py wear, as assets of their own: shoes, belts, hats, cards. They come out of the same code as on the person, so they fit the people as well.
make() gives [(name of the object, [(material, points, triangles, corners in the picture)], pictures)] in metres, z upwards, the front towards -y. release_worn writes the normal version with two lighter ones and photos or, with HERO=folder, the hero with pictures in 8K, 4K, 2K, and 1K."""
import json, sys
from exporter import *
from ground import HERO, PICTURES, SHARP, TMP
from solid import LEVEL
import folk
def built(name, things, size):
    """The meshes. Things that use the same material name share it."""
    mats, out = {}, []
    for title, parts, pictures in things:
        kinds = list(dict.fromkeys(x[0] for x in parts))
        for k in kinds:
            if k in mats: continue
            q = pictures[k](size); mats[k] = folk.skin(k, *q[:3]) if isinstance(q, tuple) else q
            for a, v in (q[3] if isinstance(q, tuple) and len(q) > 3 else {}).items(): mats[k].node_tree.nodes["Principled BSDF"].inputs[a].default_value = v
        at = np.cumsum([0] + [len(x[1]) for x in parts]); out.append(folk.mesh(title, np.concatenate([x[1] for x in parts]), np.concatenate([x[2] + a for x, a in zip(parts, at)]), np.concatenate([x[3] for x in parts]).clip(0, 1), [mats[k] for k in kinds], np.concatenate([np.full(len(x[2]), kinds.index(x[0])) for x in parts])))
    return out
def write(file, things, **how): bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in things]; bpy.ops.export_scene.gltf(filepath=file, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_animations=False, **how)
def save_hero(name, things):
    from pack import split, swap
    plain = f"{TMP}/plain.glb"; write(plain, things, export_tangents=True, export_copyright="PandhuWibowo, CC BY 4.0"); kept = {im["name"] for im in split(plain)[0]["images"]}; out = {}; n = sum(map(triangles, things))
    for i, files in enumerate(PICTURES): k = f"{SHARP >> i}k"; out[k] = swap(plain, f"{HERO}/{name}_hero_{k}.glb", {n_: files[n_] for n_ in kept if n_ in files})
    json.dump(dict(name=name, triangles=n, bytes=out), open(f"{HERO}/{name}_hero.json", "w"), indent=1); print("HERO GLB", name, n, {k: f"{v / 1e6:.1f} MB" for k, v in out.items()}, flush=True)
def release_worn(name, title, make, views, lod=(.42, .14), **info):
    """views: (around, up) or (around, up, x, y, z, distance)."""
    folder = f"{sys.argv[sys.argv.index('--') + 1]}/clothing/{name}"; os.makedirs(folder, exist_ok=True); parts = make(); clear_scene(); things = built(name, parts, 1024 * SHARP)
    if HERO: sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); return save_hero(name, things)
    X = np.concatenate([[v.co for v in o.data.vertices] for o in things]); lo, hi = X.min(0), X.max(0); d = hi - lo; B = float(np.linalg.norm(d)); counts = [sum(map(triangles, things))]; write(f"{folder}/{name}.glb", things, export_jpeg_quality=88)
    if not os.environ.get("NOPHOTO"):
        import scenery
        views = [tuple(map(float, v.split(","))) for v in os.environ["VIEWS"].split(";")] if os.environ.get("VIEWS") else views
        k = scenery.outdoors(B); bpy.data.objects["_floor"].location.z = lo[2] - .0005; bpy.context.scene.view_settings.exposure = .25; bpy.data.objects["_sun"].rotation_euler = (math.radians(50), 0, math.radians(-50))
        for i, f in enumerate(views): photo(k, f"{folder}/preview{f'_{i}' if i else ''}.png", f[:2], f[2:5] if len(f) > 2 else (lo + hi) / 2, f[5] if len(f) > 2 else B * 2.2)
    for i, r in enumerate(() if FAST else lod, 1):
        for im in bpy.data.images:
            if im.size[0] >= 512 and im.name[0] != "_": im.scale(im.size[0] // 2, im.size[1] // 2); im.pack()
        for o in things: m = o.modifiers.new("lod", "DECIMATE"); m.ratio = r
        write(f"{folder}/{name}_lod{i}.glb", things, export_jpeg_quality=86); g = bpy.context.evaluated_depsgraph_get(); n = 0
        for o in things: e = o.evaluated_get(g).data; e.calc_loop_triangles(); n += len(e.loop_triangles); o.modifiers.clear()
        counts.append(n)
    json.dump(dict(name=name, title=title, category="clothing", **info, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[0], **{f"triangles_lod{i}": c for i, c in enumerate(counts[1:], 1)}, parts=[o.name for o in things], material=sorted({m.name for o in things for m in o.data.materials})), open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, counts, d.round(3), flush=True)

def dresser(body="man_average", tall=1.70, lift=.024):
    """Somebody to measure shoes and hats on. Nothing of them gets into the file."""
    from cast import person
    from uniform import Uniform
    face, look = person("civil_servant_man", "head_man_01"); return Uniform("measure", "m", face, body, look, tall=tall, lift=lift)
def shoes(kind, apart=.012, **how):
    """A pair, side by side, the toes to the front."""
    from shoes import Shoes
    u = dresser(lift=.026 if kind == "rubber" else .014 if kind == "flat" else .024); s = Shoes(u.p.b, u.map, kind, **how); pics = s.pictures(); pics["shoe"] = lambda n: s.picture(n); one = s.empty(); A = np.concatenate([V for _, V, _, _ in one]); x0, y = A[:, 0].min(), (A[:, 1].min() + A[:, 1].max()) / 2; low = A[:, 2].min(); pair = []
    # the big toe side of the left shoe looks towards the other one
    inner = -1 if s.F[0] > 0 else 1; x0 = A[:, 0].min() if inner < 0 else -A[:, 0].max()
    for side, title in ((1, "left"), (-1, "right")):
        parts = []
        for name, V, T, U in one: X = np.column_stack([(-inner * V[:, 0] - x0 + apart) * side, -(V[:, 1] - y), V[:, 2] - low]); flip = (-inner * side) > 0; parts.append((name, X, T[:, ::-1] if flip else T, U[:, ::-1] if flip else U))
        pair.append((title, parts, pics))
    return pair
