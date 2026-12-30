"""Single things that the people of folk.py wear, as assets of their own: shoes, belts, hats, cards. They come out of the same code as on the person, so they fit the people as well.
make() gives [(name of the object, [(material, points, triangles, corners in the picture)], pictures)] in metres, z upwards, the front towards -y. release_worn writes the normal version with two lighter ones and photos or, with HERO=folder, the hero with pictures in 8K, 4K, 2K, and 1K."""
import json, sys
from mathutils import Matrix
from exporter import *
from ground import HERO, PICTURES, SHARP, TMP, ss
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
        at = np.cumsum([0] + [len(x[1]) for x in parts]); V, M = np.concatenate([x[1] for x in parts]), np.concatenate([np.full(len(x[2]), kinds.index(x[0])) for x in parts]); out.append(folk.mesh(title, V, folk.seamless(V, np.concatenate([x[2] + a for x, a in zip(parts, at)]), M, kinds), np.concatenate([x[3] for x in parts]).clip(0, 1), [mats[k] for k in kinds], M))
    return out
def write(file, things, **how): bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in things]; bpy.ops.export_scene.gltf(filepath=file, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_animations=False, **how)
def save_hero(name, things):
    from pack import split, swap
    plain = f"{TMP}/plain.glb"; write(plain, things, export_tangents=True, export_copyright="PandhuWibowo, CC BY 4.0"); kept = {im["name"] for im in split(plain)[0]["images"]}; out = {}; n = sum(map(triangles, things))
    for i, files in enumerate(PICTURES): k = f"{SHARP >> i}k"; out[k] = swap(plain, f"{HERO}/{name}_hero_{k}.glb", {n_: files[n_] for n_ in kept if n_ in files})
    json.dump(dict(name=name, triangles=n, bytes=out), open(f"{HERO}/{name}_hero.json", "w"), indent=1); print("HERO GLB", name, n, {k: f"{v / 1e6:.1f} MB" for k, v in out.items()}, flush=True)
def release_worn(name, title, make, views, lod=(.42, .14), **info):
    """views: (around, up) or (around, up, x, y, z, distance). OVER=1 turns the thing upside down, to look inside."""
    folder = f"{sys.argv[sys.argv.index('--') + 1]}/clothing/{name}"; os.makedirs(folder, exist_ok=True); parts = make(); clear_scene(); things = built(name, parts, 1024 * SHARP)
    if HERO: sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hero")); return save_hero(name, things)
    [o.data.transform(Matrix.Rotation(math.pi, 4, "X")) for o in things if os.environ.get("OVER")]; X = np.concatenate([[v.co for v in o.data.vertices] for o in things]); lo, hi = X.min(0), X.max(0); d = hi - lo; B = float(np.linalg.norm(d)); counts = [sum(map(triangles, things))]; write(f"{folder}/{name}.glb", things, export_jpeg_quality=88)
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
    u = dresser(lift=.026 if kind == "rubber" else .014 if kind == "flat" else .024); s = Shoes(u.p.b, u.map, kind, socks=None, **how); pics = s.pictures(); pics["shoe"] = lambda n: s.picture(n); one = s.empty(); A = np.concatenate([V for _, V, _, _ in one]); x0, y = A[:, 0].min(), (A[:, 1].min() + A[:, 1].max()) / 2; low = A[:, 2].min(); pair = []
    # the big toe side of the left shoe looks towards the other one
    inner = -1 if s.F[0] > 0 else 1; x0 = A[:, 0].min() if inner < 0 else -A[:, 0].max()
    for side, title in ((1, "left"), (-1, "right")):
        parts = []
        for name, V, T, U in one: X = np.column_stack([(-inner * V[:, 0] - x0 + apart) * side, -(V[:, 1] - y), V[:, 2] - low]); flip = (-inner * side) > 0; parts.append((name, X, T[:, ::-1] if flip else T, U[:, ::-1] if flip else U))
        pair.append((title, parts, pics))
    return pair
def sandals(sole="#e8e6dd", under="#2f6fa8", strap="#2f6fa8", apart=.014):
    """A pair of rubber sandals, side by side, the toes to the front."""
    from trims import Sandals
    u = dresser(lift=.014); s = Sandals(u.p.b, u.map, sole=sole, under=under, strap=strap); P = [(a, np.asarray(V, float), T, U) for a, V, T, U, _ in s.parts()]; n = len(P) // 2; f = u.map.fy; pics = dict(sandal=lambda size: s.picture(max(1024, size // 2)), sandal_strap=lambda size: s.strap_picture(max(1024, size // 2))); out = []
    for title, parts, k in (("left", P[:n], 1), ("right", P[n:], -1)): t = math.atan2(f[0] * k, -f[1]); c, q = math.cos(t), math.sin(t); turn = np.array(((c, -q, 0), (q, c, 0), (0, 0, 1))); parts = [(a, V @ turn, T, U) for a, V, T, U in parts]; A = np.vstack([x[1] for x in parts]); lo, hi = A.min(0), A.max(0); o = np.array((-lo[0] + apart / 2 if k > 0 else -hi[0] - apart / 2, -(lo[1] + hi[1]) / 2, -lo[2])); out.append((title, [(a, V + o, T, U) for a, V, T, U in parts], pics))
    return out
def badges(name="BAYU P.", ground="#17171a", strap="#2a1f16", bars=2, light="#e2bd5c", dark="#5a1519"):
    """The small things of a uniform, laid out on a table: name plate, pin, sleeve badge, two shoulder straps with their buttons, and four spare buttons."""
    from kit import drawn, ranked, rounded, slab
    from shoes import metal
    from uniform import crest, name_face
    fine = LEVEL[0] == 0; ring = lambda w, h, k=1., n=48: (lambda a: np.column_stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** k * w, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** k * h]) / 2)(np.arange(n if fine else 24) / (n if fine else 24) * 2 * math.pi); out = []
    def lay(what, mat, O, thick, bevel, size, at, turn=0., bow=0., rings=()):
        V, T = slab(O, thick, bevel, back=True, rings=rings); U = (V[:, :2] / size + .5).clip(.002, .998); V = V + np.column_stack([0 * V[:, :2], bow * (1 - (V[:, 1] / size[1] * 2) ** 2)]); q = math.radians(turn); c, s = math.cos(q), math.sin(q); return what, (mat, V @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) + (*at, 0), T, U[T])
    w, h, long = .074, .018, .125; edge = np.array([(.023, -long / 2), (.0225, long / 2 - .020), (.0050, long / 2), (-.0050, long / 2), (-.0225, long / 2 - .020), (-.023, -long / 2)]); step = .004 if fine else .012; O = np.concatenate([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / step)), endpoint=False)[:, None] for a, b in zip(edge, np.roll(edge, -1, 0))])
    out += [lay("name_plate", "name_plate", rounded(w, h, .0012), .0016, .0004, (w, h), (-.066, -.048), 4), lay("pin", "pin", ring(.024, .024), .0018, .0005, (.024, .024), (-.013, -.077), -14), lay("sleeve_badge", "badge", ring(.062, .070, .62), .0018, .0006, (.062, .070), (-.066, .018), 7, .0016, (.92, .8, .64, .48, .32, .16))]
    knob = np.array([(1., 0.), (1.02, .25), (.94, .55), (.72, .86), (.40, 1.), (.0001, 1.05)]); m = 28 if fine else 12; a = np.arange(m) / m * 2 * math.pi
    for title, x, turn in (("shoulder_strap_1", .010, -5), ("shoulder_strap_2", .068, 6)):
        from trims import grid
        what, body = lay(title, "strap", O, .0020, .0005, (.046, long), (x, .010), turn, .0045, (.9, .75, .55, .35, .18)); q = math.radians(turn); y = long / 2 - .016; c = np.array((x - y * math.sin(q), .010 + y * math.cos(q), .0020 + .0045 * (1 - (y / long * 2) ** 2) - .0003)); V = np.concatenate([c + np.column_stack([np.cos(a) * .0055 * r, np.sin(a) * .0055 * r, np.full(m, z * .0030)]) for r, z in knob]); T = grid(len(knob), m); f = V[T]; T = T if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0 else T[:, ::-1]; out.append((what, body, ("strap_button", V, T, np.full((len(T), 3, 2), .5))))
    one = [("strap_button", np.concatenate([np.column_stack([x + np.cos(a) * .0055 * r, y + np.sin(a) * .0055 * r, np.full(m, z * .0030)]) for r, z in knob]), T, np.full((len(T), 3, 2), .5)) for x, y in ((.006, -.068), (.022, -.061), (.036, -.070), (.050, -.063))]
    out.append(("buttons", *one)); pics = dict(name_plate=drawn(name_face(name, ground, "#f2eee2", h), round(w * 4000), round(h * 4000), .30, 0., .12, .5, mm=w * 1000), pin=drawn(lambda c: crest(c, light, dark, light), 200, 200, .28, .9, .35, mm=24.), badge=drawn(lambda c: crest(c, light, dark, dark), 248, 280, .82, 0., .25, 0., mm=62., thread=1), strap=ranked(strap, bars), strap_button=lambda n: metal("strap_button", "#a98a4a", .34))
    return [(what, parts, pics) for what, *parts in out]
def settled(parts, soft=()):
    """Tips something forwards or backwards until its foremost and its rearmost low points both touch the ground. soft = materials that bend instead, like a ribbon."""
    P = np.vstack([x[1] for x in parts if x[0] not in soft]); best = None
    for t in np.radians(np.arange(-25, 25.01, .25)):
        z = P[:, 1] * math.sin(t) + P[:, 2] * math.cos(t); y = P[:, 1] * math.cos(t) - P[:, 2] * math.sin(t); m = np.median(y); gap = abs(z[y < m].min() - z[y >= m].min())
        if best is None or gap < best[0]: best = gap, t
    c, s = math.cos(best[1]), math.sin(best[1]); turn = np.array(((1, 0, 0), (0, c, -s), (0, s, c))); parts = [(a, V @ turn.T, T, U) for a, V, T, U in parts]; P = np.vstack([x[1] for x in parts if x[0] not in soft]); lo, hi = P.min(0), P.max(0); at = np.array(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])); print("PARTED turned by", round(math.degrees(best[1]), 1), "degrees", flush=True); lie = lambda V: np.column_stack([V[:, 0], V[:, 1] + np.maximum(.0008 - V[:, 2], 0), np.maximum(V[:, 2], .0008)]); return [(a, lie(V - at) if a in soft else V - at, T, U) for a, V, T, U in parts]
def inside(parts, names, gap=.0012):
    """The inner side of a shell, so that a hat can also lie upside down: the same faces, turned round and a little further in. names = {material outside: material inside}."""
    out = []
    for a, V, T, U in parts:
        if a not in names: continue
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, i], n) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; out.append((names[a], V - N * gap, T[:, ::-1], U[:, ::-1]))
    return parts + out
def hat(kind, title, lining, **how):
    """A cap or a beret from hats.py, without a head. It lies on the ground."""
    import hats
    s = getattr(hats, kind)(*dresser().p.skull, **how); k = "cap" if kind == "PeakedCap" else "beret"; parts = [(a, np.asarray(V, float), T, U) for a, V, T, U in s.out]; parts = inside(parts, {f"{k}_side": "satin_side", f"{k}_top": "satin_top"})
    return [(title, settled(parts, ("beret_ribbon",)), {**s.pictures(), "satin_side": hats.bolt(lining, 640, 90, True, .4, 21, rough=.5, soft=.3), "satin_top": hats.bolt(lining, 300, 300, True, .4, 22, rough=.5, soft=.4)})]
def songkok(lining="#1c1a20", **how):
    import hats
    from trims import Songkok
    s = Songkok(*dresser().p.skull, **how); parts = [(a, np.asarray(V, float), T, U) for a, V, T, U, _ in s.parts(np.zeros(3), 0)]; wall, crown, band = parts; name = wall[0]
    return [("songkok", settled([wall, crown, band] + inside([("wall", *wall[1:]), ("crown", *crown[1:])], {"wall": "satin", "crown": "satin"}, .0016)[2:]), {name: s.picture, "satin": hats.bolt(lining, 600, 600, True, .4, 21, rough=.5, soft=.3)})]
def belt(colour, high=.036, buckle="frame", metal="#b9b4a8", picture=None, finish=(.30, 1., .35), thick=.0034, waist=(.160, .118)):
    """A buckled belt that stands on its edge. It is the belt of kit.py, around a plain form (half its width, half its depth) instead of trousers."""
    import kit
    from types import SimpleNamespace
    from shoes import metal as bright
    a = np.arange(360) / 360 * 2 * math.pi; ring = np.column_stack([waist[0] * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .92, -waist[1] * np.where(np.cos(a) > 0, 1., .90) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .86])
    class Form:
        def __init__(s, *_): s.V = np.vstack([np.column_stack([ring, np.full(len(ring), high / 2 + z)]) for z in (-.01, 0, .01)])
        def near(s, P): P = np.asarray(P, float); n = P * (1, 1, 0); return P, n / np.linalg.norm(n, axis=1, keepdims=True), np.zeros((len(P), 1))
    p = SimpleNamespace(); real = kit.Cloth, kit.rest; kit.Cloth, kit.rest = Form, lambda p, name, V, T, U, W: (name, np.asarray(V, float), T, U)
    try: parts = kit.belt(p, None, high, high, thick) + kit.buckle(p, buckle, picture=picture, size=(.046, high + .012) if buckle == "frame" else (.056, high + .006)) + (kit.keeper(p, .046) if buckle == "frame" else [])
    finally: kit.Cloth, kit.rest = real
    return [("belt", settled(parts), dict(belt=kit.leather(colour, p.way["C"], high, holes=(4, 29, 54, 79) if buckle == "frame" else ()), buckle=(lambda n: bright("buckle", metal, .26)) if not picture else kit.drawn(picture, 56, round(high * 1000 + 6), *finish, mm=56., both=1)))]
def spline(K, n):
    """A smooth way through the points K, with n steps of the same length."""
    K = np.asarray(K, float); E = np.vstack([2 * K[0] - K[1], K, 2 * K[-1] - K[-2]]); t = np.linspace(0, len(K) - 1 - 1e-9, n * 8); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = E[i], E[i + 1], E[i + 2], E[i + 3]; P = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, far[-1], n); return np.stack([np.interp(q, far, P[:, k]) for k in range(K.shape[1])], 1), q
def staff_card(ribbon, name, role, stripes=(), wide=.0155, size=(.056, .088)):
    """A staff card with its ribbon, put down on a table: where the ribbon turns it stands up on its edge, because a woven band does not bend sideways."""
    from kit import drawn, rounded, slab, webbing
    from shoes import metal, outwards, tube
    from trims import grid
    from uniform import staff_face
    fine = LEVEL[0] == 0; n = 241 if fine else 97; C, far = spline([(.0036, 0), (.011, .045), (.040, .130), (.074, .222), (.064, .305), (.008, .345), (-.054, .318), (-.083, .240), (-.050, .140), (-.013, .048), (-.0036, 0)], n); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); bend = np.abs(np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0])), far)); end = np.minimum(far, far[-1] - far); bend = np.convolve(np.pad(bend, 12, mode="edge"), np.hanning(27)[1:-1] / np.hanning(27).sum(), "valid"); bank = np.radians(66) * ss(bend, 3.5, 11.) * ss(end, .03, .09)
    inner = np.column_stack([-t[:, 1], t[:, 0]]); mid = C.mean(0); inner *= np.sign(((mid - C) * inner).sum()); half = wide / 2 * np.interp(end, (0, .006, .030), (.52, .56, 1)); across = np.column_stack([inner * np.cos(bank)[:, None], np.sin(bank)]); along = np.column_stack([t, 0 * bank]); M = np.cross(along, across); M *= np.sign(M[:, 2:]); wave = .0026 * (.5 - .5 * np.cos(far * 47 + .6 * np.sin(far * 19))) * ss(end, .02, .08) * np.cos(bank); z = half * np.sin(bank) + .0007 + wave + .0011 * ss(far, .05, .012); O = np.column_stack([C, z]); v = np.linspace(-1, 1, 5)
    H = (O[:, None] + across[:, None] * (v[None, :, None] * half[:, None, None])); up, low = H + M[:, None] * .00035, H - M[:, None] * .00035; up, low = up.reshape(-1, 3), low.reshape(-1, 3); G = grid(n, 5, closed=False); q = up[G]; G = G if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else G[:, ::-1]; k = n * 5; rim = []
    for e, turn in ((0, 1), (4, -1)): j = np.arange(n - 1) * 5 + e; R = np.vstack([np.stack([j, j + 5, j + 5 + k], 1), np.stack([j, j + 5 + k, j + k], 1)]); V = np.vstack([up, low]); q = V[R]; good = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (across[0] * -turn)).sum(1)[:4].sum() > 0; rim.append(R if good else R[:, ::-1])
    V = np.vstack([up, low]); T = np.vstack([G, G[:, ::-1] + k, *rim]); U = np.tile(np.column_stack([np.tile((v + 1) / 2 * .96 + .02, n), np.repeat(far / far[-1] * .98 + .01, 5)]), (2, 1)); parts = [("ribbon", V, T, U[T])]
    X, F = slab(rounded(.0128, .0125, .0018), .0042, .0008, back=True); parts.append(("hook", X + (0, .0022, 0), F, np.full((len(F), 3, 2), .5)))
    W, _ = spline([(0, -.0035, .0021), (0, -.0070, .0022), (.0034, -.0112, .0028), (.0030, -.0180, .0037), (.0004, -.0220, .0014), (-.0030, -.0180, .0037), (-.0034, -.0112, .0028), (-.0002, -.0074, .0030)], 65 if fine else 27); X, F = tube(W, .0011, 10 if fine else 6); parts.append(("hook", X, F, np.full((len(F), 3, 2), .5)))
    O = rounded(*size, .004, 8 if fine else 5); X, F = slab(O, .0024, .0007, back=True); u = np.column_stack([X[:, 0] / size[0] * .97 + .5, X[:, 1] / size[1] * .97 + .5]).clip(.002, .998)[F]; u[-len(O):] = (.10, .55); parts.append(("card", X + (0, -.0165 - size[1] / 2, 0), F, u)); Y = np.vstack([x[1] for x in parts]); lo, hi = Y.min(0), Y.max(0); at = np.array(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    return [("staff_card", [(a, X - at, F, u) for a, X, F, u in parts], dict(ribbon=webbing(ribbon, stripes, long=float(far[-1]) * 1000), hook=lambda n: metal("hook", "#a9a69e", .30), card=drawn(staff_face(ribbon, name, role, slot=True), 224, 352, .22, 0., 0., .7, mm=56.)))]
