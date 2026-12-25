"""Characters: based on Microsoft Rocketbox (MIT); colours, clothing, and gear are made here.
blender -b --factory-startup -P character.py -- NAME SOURCES_FOLDER ASSETS_FOLDER"""
import bpy, bmesh, sys, os, glob, json, time
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/../lib"]; import motion
name, SOURCES, OUT = sys.argv[sys.argv.index("--") + 1:][:3]; t0 = time.time()
# source: Rocketbox folder. skin/hair/top/bottom/head_main: target colour (None = original). batik: part -> (motif colour, scale).
PEOPLE = {
    "ojol_rider": dict(title="Ojol rider", source="Male_Adult_10", height=1.69, skin="#a97049", hair="#1a1512", top="#0c8a3d", bottom="#22242a", face="Male_Adult_17", jacket=1, helmet=1, sit=1),
    "farmer": dict(title="Farmer", source="Gardener_Male_01", height=1.63, skin="#8f5c3a", face="Wood_Male_01", top="#6d7f8e", bottom="#4a4238", conical_hat=1, sarong=1, towel=1),
    "shopkeeper": dict(title="Shopkeeper", source="Female_Adult_14", height=1.57, skin="#aa744c", hair="#1d1613", face="Female_Adult_06", top="#d8cfbd", bottom="#33384a", bare=("top",), apron="#7a1f24"),
}
from people import DRESSED; PEOPLE.update(DRESSED)
C = PEOPLE[name]; N = 2048; ASSETS = OUT; OUT = f"{ASSETS}/characters/{name}"; TMP = f"{SOURCES}/character_{name}"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True); IMAGES = {}
DARKEN = .9  # sunlight in games is bright; skin and fabric colours are lowered slightly
def hexa(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
AK = lambda n, *s: [f"{n}{x}" for x in (s or ("",))]
# Our expressions = blends of ARKit shapes (AK_) and visemes (AA_).
RECIPES = {"smile": {"MouthSmileLeft": .8, "MouthSmileRight": .8, "CheekSquintLeft": .5, "CheekSquintRight": .5, "EyeSquintLeft": .25, "EyeSquintRight": .25},
        "pout": {"MouthFrownLeft": .9, "MouthFrownRight": .9, "BrowInnerUp": .7, "MouthShrugLower": .35, "EyeSquintLeft": .1, "EyeSquintRight": .1},
        "angry": {"BrowDownLeft": 1, "BrowDownRight": 1, "NoseSneerLeft": .4, "NoseSneerRight": .4, "MouthFrownLeft": .4, "MouthFrownRight": .4, "MouthPressLeft": .5, "MouthPressRight": .5, "EyeSquintLeft": .3, "EyeSquintRight": .3},
        "blink": {"EyeBlinkLeft": 1, "EyeBlinkRight": 1}, "brows": {"BrowInnerUp": .8, "BrowOuterUpLeft": .9, "BrowOuterUpRight": .9, "EyeWideLeft": .25, "EyeWideRight": .25},
        "look_left": {"EyeLookOutLeft": 1, "EyeLookInRight": 1}, "look_right": {"EyeLookInLeft": 1, "EyeLookOutRight": 1}, "look_up": {"EyeLookUpLeft": 1, "EyeLookUpRight": 1}, "look_down": {"EyeLookDownLeft": 1, "EyeLookDownRight": 1},
        "v_a": {"_aa": 1}, "v_i": {"_I": 1}, "v_u": {"_U": 1}, "v_e": {"_E": 1}, "v_o": {"_O": 1}, "v_m": {"_PP": 1}, "v_f": {"_FF": 1}, "v_s": {"_SS": 1}, "v_n": {"_DD": 1}}

# ---------- Load the model ----------
bpy.ops.wm.read_factory_settings(use_empty=True); D = f"{SOURCES}/rb/{C['source']}"
bpy.ops.import_scene.fbx(filepath=glob.glob(D + "/*_facial.fbx")[0], use_anim=False)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); o = next(o for o in bpy.data.objects if o.type == "MESH")
for x in list(bpy.data.objects):
    if x not in (rig, o): bpy.data.objects.remove(x)
bpy.context.view_layer.update(); sk = o.data.shape_keys.key_blocks; n = len(o.data.vertices)
def ko(k): a = np.empty(n * 3, np.float32); k.data.foreach_get("co", a); return a.reshape(-1, 3)
M = np.array(o.matrix_world); based_on = ko(sk[0]); delta = {}
for e, r in RECIPES.items():
    d = np.zeros_like(based_on)
    for k, w in r.items(): d += w * (ko(next(s for s in sk if s.name.startswith("AK_" if k[0] != "_" else "AA_") and s.name.split("_")[-1] == k.strip("_"))) - based_on)
    delta[e] = d @ M[:3, :3].T
P = based_on @ M[:3, :3].T + M[:3, 3]; RM = rig.matrix_world.copy(); f = C["height"] / (P[:, 2].max() - P[:, 2].min()); base_fill = P[:, 2].min()
# Caps and tall hair are included in the height; the difference is small.
P = (P - np.array((0, 0, base_fill))) * f
o.shape_key_clear(); o.parent = None; o.matrix_world = Matrix(); o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
S = Matrix.Scale(f, 4) @ Matrix.Translation((0, 0, -base_fill)) @ RM; rig.parent = None; rig.matrix_world = Matrix(); rig.name = "Armature"; o.name = "Body"

# ---------- Skeleton: bone names and directions matched to motion.py ----------
T = {"Pelvis": "pelvis", "Spine": "spine_01", "Spine1": "spine_02", "Spine2": "spine_03", "Neck": "neck_01", "Head": "head"}
for s, z in (("L", "l"), ("R", "r")):
    T.update({f"{s} Clavicle": f"clavicle_{z}", f"{s} UpperArm": f"upperarm_{z}", f"{s} Forearm": f"lowerarm_{z}", f"{s} Hand": f"hand_{z}", f"{s} Thigh": f"thigh_{z}", f"{s} Calf": f"calf_{z}", f"{s} Foot": f"foot_{z}", f"{s} Toe0": f"ball_{z}"})
    for i, j in enumerate(("thumb", "index", "middle", "ring", "pinky")): T.update({f"{s} Finger{i}": f"{j}_01_{z}", f"{s} Finger{i}1": f"{j}_02_{z}", f"{s} Finger{i}2": f"{j}_03_{z}"})
bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); E = rig.data.edit_bones
for b in E: b.use_connect = False
head_main = {b.name: (S @ b.head).copy() for b in E}
for b in E:
    b.head = head_main[b.name]; b.tail = b.head + Vector((0, 0, 0.03)); b.roll = 0
for a, b in T.items(): E["Bip01 " + a].name = b
for a, b in [("pelvis", "spine_01"), ("spine_01", "spine_02"), ("spine_02", "spine_03"), ("spine_03", "neck_01"), ("neck_01", "head")]: E[a].tail = E[b].head
E["head"].tail = E["head"].head + Vector((0, 0, C["height"] - E["head"].head.z))
for z in "lr":
    for a, b in [("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"), ("hand", "middle_01"), ("thigh", "calf"), ("calf", "foot"), ("foot", "ball")]: E[f"{a}_{z}"].tail = E[f"{b}_{z}"].head
    E[f"ball_{z}"].tail = E[f"ball_{z}"].head + Vector((0, -0.06, 0))
    for j in ("thumb", "index", "middle", "ring", "pinky"):
        for k in (1, 2): E[f"{j}_0{k}_{z}"].tail = E[f"{j}_0{k + 1}_{z}"].head
        E[f"{j}_03_{z}"].tail = E[f"{j}_03_{z}"].head * 2 - E[f"{j}_02_{z}"].head
bpy.ops.object.mode_set(mode="OBJECT")
for g in o.vertex_groups:
    if g.name.startswith("Bip01 ") and g.name[6:] in T: g.name = T[g.name[6:]]
for m in list(o.modifiers): o.modifiers.remove(m)
m = o.modifiers.new("Armature", "ARMATURE"); m.object = rig; o.parent = rig
print("leg", rig.data.bones["foot_l"].head_local, "head_main", rig.data.bones["head"].head_local, "facing -Y:", P[:, 1].min(), P[:, 1].max())

# ---------- Body parts: each UV island follows its dominant bone ----------
me = o.data; KINDS = [("hand_part", ("hand", "thumb", "index", "middle", "ring", "pinky")), ("arm_part", ("upperarm", "lowerarm")), ("bottom", ("thigh", "calf")), ("leg", ("foot", "ball")), ("top", ("pelvis", "spine", "clavicle", "neck")), ("front_side", ("head", "Bip01"))]
gn = [next((i for i, (_, p) in enumerate(KINDS) if g.name.startswith(p)), 5) for g in o.vertex_groups]; main_part = np.array([gn[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices])
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); me.calc_loop_triangles()
key_name = {}; par = []
def root_dir(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
lid = np.empty(len(me.loops), int)
for p in me.polygons:
    r = None
    for l in p.loop_indices:
        k = (p.material_index, me.loops[l].vertex_index, round(float(uv[l, 0]), 4), round(float(uv[l, 1]), 4))
        if k not in key_name: key_name[k] = len(par); par.append(len(par))
        lid[l] = key_name[k]; a = root_dir(lid[l]); r = a if r is None else r; par[a] = root_dir(r)
island = {}
for l in range(len(lid)): island.setdefault(root_dir(lid[l]), []).append(l)
UPPER = ("spine_02", "spine_03", "clavicle"); chest = [g.name.startswith(UPPER) for g in o.vertex_groups]; chest = np.array([chest[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices])
def choose(ls):
    """Dominant part; a long shirt that covers the thighs still counts as a top."""
    vi = [me.loops[l].vertex_index for l in ls]; j = int(np.bincount(main_part[vi], minlength=6).argmax()); return 4 if j == 2 and chest[vi].mean() > .06 else j
votes = {k: choose(v) for k, v in island.items()}
def map_img(mi, index_no=False):
    """Image of part numbers in UV space (1024), -1 outside."""
    R = 1024; A = np.full((R, R), -1, np.int32)
    for t in me.loop_triangles:
        if t.material_index != mi: continue
        q = uv[list(t.loops)] * R; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, R)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = q; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        A[y0:y1, x0:x1][(w1 > -.05) & (w2 > -.05) & (w1 + w2 < 1.05)] = root_dir(lid[t.loops[0]]) if index_no else votes[root_dir(lid[t.loops[0]])]
    for _ in range(6):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): B = np.roll(A, s, ax); A = np.where(A < 0, B, A)
    return A.repeat(2, 0).repeat(2, 1)

# ---------- Textures ----------
def bare(j, n=2048, d=D):
    f = glob.glob(f"{d}/*_{j}.tga")
    if not f: return None
    im = bpy.data.images.load(f[0]); im.colorspace_settings.name = "Non-Color"
    if tuple(im.size) != (n, n): im.scale(n, n)
    a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(n, n, 4)
def save_image(a, nm, n=2048, png=False):
    k = 2048 // n
    if k > 1: a = a.reshape(n, k, n, k, 4).mean((1, 3))
    im = bpy.data.images.new(nm, n, n, alpha=png); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); im.filepath_raw = f"{TMP}/{nm}.{'png' if png else 'jpg'}"; im.file_format = "PNG" if png else "JPEG"; im.save(quality=90)
    x = bpy.data.images.load(im.filepath_raw); x.colorspace_settings.name = "sRGB" if nm in ("head_main", "body_main", "strands") else "Non-Color"; IMAGES[nm] = x; bpy.data.images.remove(im)
def flat(a, r):
    a = a.astype(np.float64); s = a.ndim == 2; a = a[..., None] if s else a
    for ax in (0, 1):
        m = a.shape[ax]; c = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(r), ax)], ax), ax); a = (np.take(c, range(2 * r + 1, 2 * r + 1 + m), ax) - np.take(c, range(m), ax)) / (2 * r + 1)
    return a[..., 0] if s else a
def fine(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lum(c): return c @ np.array((.3, .59, .11))
def skin_look(c):
    """0..1: how close to a skin colour."""
    mx, mn = c.max(-1), c.min(-1); s = (mx - mn) / np.maximum(mx, 1e-4); h = (c[..., 1] - c[..., 2]) / np.maximum(mx - mn, 1e-4)
    return fine(mx, .34, .52) * fine(s, .16, .28) * fine(h, .05, .15) * (1 - fine(h, .72, .85)) * (c[..., 0] >= mx - 1e-4)
def colorize(c, m, target_color, strong=1.0, contrast_amt=1.0):
    """Change the colour inside mask m, keeping the original light and dark."""
    if m.sum() < 50: return c
    L = lum(c); r = np.average(L, weights=m); t = hexa(target_color) * DARKEN * np.clip((L / max(r, .02)) ** contrast_amt, 0, 2.6)[..., None]
    return c + (np.clip(t, 0, 1) - c) * (m * strong)[..., None]
def make_skin(c, m, target_color):
    """Shift the skin tone to the target colour; lips, cheeks, and pores shift along."""
    r = np.average(c.reshape(-1, 3), axis=0, weights=m.ravel()); return c * (1 + (hexa(target_color) * DARKEN / r - 1) * m[..., None])
def level_out(c, m, target_color, r=40):
    """Remove shadows baked into the photo: the local average becomes the target colour, pores stay."""
    b = flat(m, r); b = np.stack([flat(c[..., i] * m, r) for i in range(3)], -1) / np.maximum(b, 1e-3)[..., None]
    return c + (c * hexa(target_color) * DARKEN / np.maximum(b, .03) - c) * m[..., None]
def kawung(scale_by):
    y, x = np.mgrid[0:2048, 0:2048] / 2048 * scale_by; cx, cy = x % 1 - .5, y % 1 - .5; dx, dy = np.abs(cx + cy) * .7071, np.abs(cx - cy) * .7071
    e = np.minimum(np.hypot((dx - .25) / .19, dy / .105), np.hypot(dx / .105, (dy - .25) / .19)); return np.maximum(fine(-e, -1.06, -.94) * fine(e, .42, .54), np.maximum(fine(-e, -.24, -.12), fine(-np.hypot(cx, cy) / .045, -1.1, -.8)))
MI = {j: next((i for i, m in enumerate(me.materials) if m.name.endswith(j)), -1) for j in ("head", "body", "opacity")}
V, U = np.mgrid[0:2048, 0:2048] / 2048
def write_action(c, m, j, na, sp, metal=None, gloss=None):
    """Colour, normal, and ORM (green = roughness) for a standard PBR material."""
    one = np.ones((2048, 2048, 1)); save_image(np.concatenate([c, one], -1), j); q = na.copy(); q[..., 3] = 1; save_image(q, j + "_normal", 1024); L = lum(sp[..., :3]); m = np.clip(m, 0, 1); r = np.clip(.95 - L * .55, .45, .95) * (1 - m) + np.clip(.64 - L * .45, .40, .64) * m; 
    if metal is not None: r = np.clip(r - .25 * gloss - .4 * metal, .25, .95)
    save_image(np.stack([np.ones_like(r), r, np.zeros_like(r) if metal is None else metal, np.ones_like(r)], -1), j + "_orm", 1024)
def position_map(mi):
    """Body position (x, y, z) for every texture pixel."""
    R = 1024; A = np.zeros((R, R, 3), np.float32); ada = np.zeros((R, R), bool)
    for t in me.loop_triangles:
        if t.material_index != mi: continue
        q = uv[list(t.loops)] * R; p = P[list(t.vertices)]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, R)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = q; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; k = (w1 > -.08) & (w2 > -.08) & (w1 + w2 < 1.08); A[y0:y1, x0:x1][k] = (p[0] * (1 - w1 - w2)[..., None] + p[1] * w1[..., None] + p[2] * w2[..., None])[k]; ada[y0:y1, x0:x1] |= k
    for _ in range(5):
        for ax, s_ in ((0, 1), (0, -1), (1, 1), (1, -1)): B, b = np.roll(A, s_, ax), np.roll(ada, s_, ax); k = b & ~ada; A[k] = B[k]; ada |= k
    return A.repeat(2, 0).repeat(2, 1)
GLYPHS = {"O": "01110 10001 10001 10001 10001 10001 01110", "J": "00111 00010 00010 00010 00010 10010 01100", "L": "10000 10000 10000 10000 10000 10000 11111"}
def lettering(text, u, v):
    """5x7 text mask, u to the right 0..1, v up 0..1."""
    G_ = np.zeros((7, len(text) * 6 - 1)); 
    for i, h in enumerate(text):
        for j, b in enumerate(GLYPHS[h].split()): G_[6 - j, i * 6:i * 6 + 5] = [int(x) for x in b]
    a, b = (u * G_.shape[1]).astype(int), (v * 7).astype(int); k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); m = np.zeros(u.shape); m[k] = G_[b[k], a[k]]; return m
def decorate_jacket(c, G):
    """Ojol jacket pattern: dark shoulders and cuffs, reflective trim, OJOL text on the back."""
    X = position_map(MI["body"]); X = np.stack([flat(X[..., i], 2) for i in range(3)], -1); x, y, z = np.abs(X[..., 0]), X[..., 1], X[..., 2]; h = C["height"]; shirt = flat((G("top") | G("arm_part")).astype(float), 1); L = lum(c); bright = np.clip(L / max(np.average(L, weights=shirt), .02), .25, 1.7)[..., None]
    line = .775 * h + .10 * np.clip(.10 - x, 0, .1); torso = G("top")
    def paint(c, m, w, k=1.0): return c + (np.clip(hexa(w) * DARKEN * bright, 0, 1) - c) * (flat(m.astype(float), 1) * shirt * k)[..., None]
    c = paint(c, torso & (z > line), "#1b1d20"); c = paint(c, G("arm_part") & (x > .36 * h), "#1b1d20")
    for a, b in ((line - .022, line - .002), (np.full_like(z, .595 * h), np.full_like(z, .612 * h))): c = paint(c, torso & (z > a) & (z < b), "#e4e6e2")
    c = paint(c, G("arm_part") & (x > .343 * h) & (x < .36 * h), "#e4e6e2")
    return paint(c, (lettering("OJOL", (.105 - X[..., 0]) / .21, (z - .655 * h) / .085) > 0) & (y > 0) & torso, "#e4e6e2")
exec(open(HERE + "/paint.py").read())
def heads_():
    c = bare("head_color")[..., :3].astype(np.float64); na, sp = bare("head_normal"), bare("head_specular"); A = map_img(MI["head"])
    hat = C["source"] in ("Male_Adult_17", "Wood_Male_01"); mx, my = (.19, .285) if hat else (.263, .07); I = map_img(MI["head"], True)
    ball_shape = np.hypot(U - mx, V - my) < .03; gums = (U < .13) & (V > .1) & (V < .3); discard_set = set(np.unique(I[ball_shape])) | {k for k in np.unique(I[gums]) if k >= 0 and (U[I == k].max() < .24 and V[I == k].max() < .45)}; front_side = ~np.isin(I, list(discard_set - {-1}))
    ada = A >= 0; skin_val = skin_look(flat(c, 2)) * front_side
    # Inside the face everything is skin (brows, beard, and shadows included); outside only skin-coloured pixels.
    face = fine(1 - np.hypot((U - .5) / .16, (V - .67) / .17), 0, .35); skin_val = np.maximum(skin_val, face * front_side); skin_val = flat(skin_val, 3) * ada
    if "face" in C:
        # Another person's face photo on this head shape (same UV layout), colour-matched first.
        q = bare("head_color", d=f"{SOURCES}/rb/{C['face']}")[..., :3].astype(np.float64); w = fine(1 - np.hypot((U - .5) / .15, (V - .665) / .155), 0, .45); q *= np.average(c[w > .3], axis=0) / np.average(q[w > .3], axis=0); c += (q - c) * w[..., None]
        nt = bare("head_normal", d=f"{SOURCES}/rb/{C['face']}"); na[..., :3] += (nt[..., :3] - na[..., :3]) * w[..., None]
    if "elder" in C:
        # Wrinkles of an older face are transferred: all Rocketbox characters share the same face layout.
        T_ = f"{SOURCES}/rb/{C['elder']}"; q = lum(bare("head_color", d=T_)[..., :3]).astype(np.float64); wrinkle_ratio = np.clip(flat(q, 1) / np.maximum(flat(q, 24), .05), .55, 1.3); w = fine(1 - np.hypot((U - .5) / .2, (V - .66) / .2), 0, .4) * front_side
        # Eyes and lips stay their own.
        for x, y, a, b in ((.44, .725, .045, .022), (.56, .725, .045, .022), (.5, .595, .06, .025), (.5, .645, .045, .02)): w = w * fine(np.hypot((U - x) / a, (V - y) / b), .9, 1.5)
        c *= (1 + (wrinkle_ratio ** (.8 if name == "shade" else 1.25) - 1) * w)[..., None]; nt = bare("head_normal", d=T_); na[..., :3] += (nt[..., :3] - .5) * (w * .9)[..., None]
    c = make_skin(c, np.clip(skin_val, 1e-6, 1), C["skin"])
    others = front_side & ada
    if "fabric" in C:
        fabric = (1 - flat(skin_val, 2)) * others; c = colorize(c, fabric, C["fabric"])
    elif "hair" in C:
        r = (1 - skin_val) * others * ((V > .42) | (name in ("granny", "trim_ring", "resident3")))
        if hat: r *= (V < .74) | ((U > .32) & (U < .68))
        dark = hexa(C["hair"]).mean() < .3; c = colorize(c, r, C["hair"], .92, .8 if dark else .55)
        # Brows and beard follow the hair colour.
        if not dark: g = face * fine(-lum(c), -.30, -.16) * (np.abs(V - .725) > .018); c = c + (hexa(C["hair"]) * .8 - c) * (g * .75)[..., None]
    # Dark brown eyes.
    slice_off = fine(-np.hypot(U - mx, V - my), -.034, -.026); c = c + (lum(c)[..., None] * np.array((.46, .27, .17)) - c) * slice_off[..., None]
    write_action(c, skin_val, "head_main", na, sp); return c, skin_val
def body_():
    c = bare("body_color")[..., :3].astype(np.float64); na, sp = bare("body_normal"), bare("body_specular"); A = map_img(MI["body"]); G = lambda j: A == [x[0] for x in KINDS].index(j)
    allowed = G("hand_part") | G("leg")
    for j in C.get("bare", ()): allowed |= G(j)
    if "sarong" in C: m = flat(G("hand_part").astype(float), 1); c = colorize(c, m, C["skin"], .95, .8)
    if "neutral" in C: L = lum(c)[..., None]; purple = fine(c[..., 2] - c[..., 1], .06, .16)[..., None]; c = c + (np.clip(L * np.array((1.75, 1.72, 1.65)), 0, .8) - c) * purple
    skin_val = flat(skin_look(flat(c, 2)) * allowed, 2)
    if "top" in C.get("bare", ()) and "top" in C: skin_val *= np.where(G("top"), fine(flat(lum(c), 2), .5, .62) if name != "trim_ring" else 1, 1)
    c = make_skin(c, np.clip(skin_val, 1e-6, 1), C["skin"])
    for j, g in (("top", G("top") | G("arm_part")), ("bottom", G("bottom"))):
        m = flat(g.astype(float), 1) * (1 - skin_val)
        if j in C:
            c = colorize(c, m, C[j], 1.0, .85)
        if j in C.get("batik", {}): w, s = C["batik"][j]; c = c + (hexa(w) * (lum(c) / max(np.average(lum(c), weights=m), .02))[..., None].clip(.3, 1.5) - c) * (kawung(s) * m * .8)[..., None]
    if "jacket" in C: c = decorate_jacket(c, G)
    if "paint" in C: c, metal, gloss = paint_clothes(c, G); write_action(c, skin_val * 0 if "face" in C else skin_val, "body_main", na, sp, metal, gloss); return
    print("parts body_main", {j: round(float(G(j).mean()), 3) for j, _ in KINDS}); write_action(c, skin_val, "body_main", na, sp)
def neck_colour():
    """Average skin colour at the neck of the attached head."""
    m = HEAD.data; im = next(i for i in bpy.data.images if i.name == HEAD["skin_image"]); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); u = m.uv_layers[0].data; q = [tuple(u[l.index].uv) for l in m.loops if HEAD_P[l.vertex_index, 2] < -.05]; c = np.array([a[int(v % 1 * h) % h, int(x % 1 * w) % w, :3] for x, v in q]).mean(0); return "#" + "".join("%02x" % int(np.clip(x / DARKEN, 0, 1) * 255) for x in c)
def hair_():
    a = bare("opacity_color")
    if a is None or MI["opacity"] < 0: return
    c = a[..., :3].astype(np.float64)
    if "hair" in C: m = (a[..., 3] > .02).astype(float); c = colorize(c, m, C["hair"], .92, .8)
    if "fabric" in C: m = (a[..., 3] > .02).astype(float); c = colorize(c, m, C["fabric"])
    save_image(np.concatenate([c, a[..., 3:]], -1), "strands", 1024, True)
def pbr(k):
    m = bpy.data.materials.new(k); m.use_nodes = True; N_ = m.node_tree; b = N_.nodes["Principled BSDF"]; t = lambda n: N_.nodes.new("ShaderNodeTexImage"); a = t(0); a.image = IMAGES[k]; N_.links.new(a.outputs[0], b.inputs["Base Color"])
    if k == "strands": r = N_.nodes.new("ShaderNodeMath"); r.operation = "ROUND"; N_.links.new(a.outputs[1], r.inputs[0]); N_.links.new(r.outputs[0], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .55; return m
    q = t(0); q.image = IMAGES[k + "_normal"]; n = N_.nodes.new("ShaderNodeNormalMap"); N_.links.new(q.outputs[0], n.inputs[1]); N_.links.new(n.outputs[0], b.inputs["Normal"]); o_ = t(0); o_.image = IMAGES[k + "_orm"]; s_ = N_.nodes.new("ShaderNodeSeparateColor"); N_.links.new(o_.outputs[0], s_.inputs[0]); N_.links.new(s_.outputs[1], b.inputs["Roughness"]); N_.links.new(s_.outputs[2], b.inputs["Metallic"]); return m
HEAD = None
if "paint" in C and "face" in C:
    exec(open(HERE + "/attach_head.py").read()); C["skin"] = neck_colour(); print("skin", C["skin"]); body_()
else: heads_(); body_(); hair_()
if 1: print("texture", round(time.time() - t0, 1))
for j, k in (("head", "head_main"), ("body", "body_main"), ("opacity", "strands")):
    if MI[j] >= 0 and k in IMAGES: me.materials[MI[j]] = pbr(k)

# ---------- Expressions ----------
if HEAD is None: o.shape_key_add(name="Basis")
for e, d in (delta.items() if HEAD is None else ()): k = o.shape_key_add(name=e, from_mix=False); k.value = 0; k.data.foreach_set("co", (P + d * f).astype(np.float32).ravel())

# ---------- Hats and glasses ----------
objects_made = [rig, o] + ([HEAD] if HEAD else []); kp = P[(main_part == 5)]; top = kp[:, 2].max(); middle_part = kp[kp[:, 2] > top - .16]; cy = (middle_part[:, 1].min() + middle_part[:, 1].max()) / 2; width = (middle_part[:, 0].max() - middle_part[:, 0].min()) / 2; inside = (middle_part[:, 1].max() - middle_part[:, 1].min()) / 2
def plain_color(nm, w=None):
    m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; h = w or {"conical_hat": "#b08a50"}.get(nm, "#333333"); b.inputs["Base Color"].default_value = (*(hexa(h) ** 2.2), 1); b.inputs["Roughness"].default_value = .8; return m
def make(nm, bm):
    m = bpy.data.meshes.new(nm); bm.to_mesh(m); bm.free(); x = bpy.data.objects.new(nm, m); bpy.context.scene.collection.objects.link(x); m.materials.append(plain_color(nm)); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); g = x.vertex_groups.new(name="head"); g.add(range(len(m.vertices)), 1, "REPLACE"); a = x.modifiers.new("Armature", "ARMATURE"); a.object = rig; x.parent = rig; objects_made.append(x)
def revolve(nm, line, sx, sy, seg=40):
    """Solid of revolution from a line (radius, height), with UVs around it."""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); R = [[bm.verts.new((np.sin(t) * r * sx, cy - np.cos(t) * r * sy, z)) for t in np.linspace(0, 2 * np.pi, seg, endpoint=False)] for r, z in line]
    for i in range(len(R) - 1):
        for j in range(seg):
            q = bm.faces.new((R[i][j], R[i][(j + 1) % seg], R[i + 1][(j + 1) % seg], R[i + 1][j]))
            for l, (a, b) in zip(q.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))): l[uvl].uv = (a / seg, b / (len(R) - 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); make(nm, bm)
if "conical_hat" in C: revolve("conical_hat", [(.212, top - .045), (.216, top - .04), (.155, top), (.085, top + .055), (.03, top + .095), (.004, top + .104)], 1, 1)
if "peci" in C: revolve("peci", [(.93, top - .07), (.95, top - .066), (.90, top + .012), (.87, top + .018), (.45, top + .02), (.01, top + .016)], width, inside)
if "glasses" in C:
    im = {k: rig.data.bones[f"Bip01 {k}Eye"].head_local for k in "LR"}; bm = bmesh.new()
    def rod(ti, r=.0013, cover_lid=False):
        ring = []
        for i, p in enumerate(ti):
            p = Vector(p); d = (Vector(ti[(i + 1) % len(ti)] if cover_lid or i + 1 < len(ti) else ti[i]) - Vector(ti[i - 1] if cover_lid or i else ti[0])).normalized(); a = d.cross(Vector((.1, .3, .9))).normalized(); b = d.cross(a); ring.append([bm.verts.new(p + (a * np.cos(t) + b * np.sin(t)) * r) for t in np.linspace(0, 2 * np.pi, 6, endpoint=False)])
        for i in range(len(ring) - (0 if cover_lid else 1)):
            for j in range(6): bm.faces.new((ring[i][j], ring[i][(j + 1) % 6], ring[(i + 1) % len(ring)][(j + 1) % 6], ring[(i + 1) % len(ring)][j]))
    near = P[(np.abs(P[:, 2] - im["L"].z) < .03) & (np.abs(P[:, 0]) < .02)][:, 1].min(); y = near - .001
    for k, s in (("L", 1), ("R", -1)):
        e = im[k]; rod([(e.x + .023 * np.cos(t), y + .004 * abs(np.cos(t)), e.z - .003 + .018 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)], cover_lid=True); x1 = e.x + np.sign(e.x) * .023; side = P[(np.abs(P[:, 2] - e.z) < .015) & (np.abs(P[:, 1] - e.y - .06) < .02) & (main_part == 5)]; xs = np.sign(e.x) * (min(np.abs(side[:, 0]).max() + .001, .073) if len(side) else .073)
        rod([(x1, y + .004, e.z), (xs, y + .02, e.z + .002), (xs, e.y + .085, e.z)])
    rod([(im["R"].x + .023 * np.sign(im["L"].x), y + .003, im["L"].z), (0, y - .001, im["L"].z + .004), (im["L"].x - .023 * np.sign(im["L"].x), y + .003, im["L"].z)]); make("glasses", bm)

exec(open(HERE + "/outfit.py").read())
if "wear" in C:
    if HEAD: drop_old_head()
    exec(open(HERE + "/garments.py").read())

# ---------- Motion ----------
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); info = {"height": C["height"], "eyes": float(rig.data.bones["Bip01 LEye"].head_local.z), "speed": {}}
for a, files, start, end, lo, hi, blend_in in [("walk", "07_01", 0.2, 2.6, 26, 42, 6), ("run", "09_01", 0.0, 1.24, 18, 28, 4), ("idle", "77_02", 0.5, 7.6, 120, 170, 20), ("talk", "18_08", 1.0, 13.0, 200, 280, 20)]:
    id, Tp, clip_name = motion.extract(f"{SOURCES}/bvh/{files}.bvh", start, end); s, x, nn = motion.cycle(id, clip_name[:len(clip_name) - blend_in], lo, hi); info["speed"][a] = motion.attach(rig, a, id, Tp, clip_name, (x, nn), blend_in, 0.5 if a in ("walk", "run") else 0.3, {"idle": 7, "talk": 3}.get(a, 0))
if "sit" in C:
    # Riding pose: world rotations relative to the T pose, written as a single frame.
    act = bpy.data.actions.new("sit"); act.use_fake_user = True; rig.animation_data.action = act; tl = rig.data.bones; rest = {b.name: b.matrix_local.to_3x3() for b in tl}; q = {}
    for b in tl:
        j, z = (b.name.split("_")[0], b.name[-1]); R = q[b.parent.name][1] if b.parent else Matrix.Identity(3); s_ = 1 if z == "l" else -1
        direction = {"thigh": (.30 * s_, -.92, -.18), "calf": (.02 * s_, .25, -.97), "foot": (0, -.9, -.35), "upperarm": (.28 * s_, -.62, -.72), "lowerarm": (.06 * s_, -.98, -.10), "hand": (0, -1, -.1)}.get(j)
        if b.name == "spine_01": R = Matrix.Rotation(.16, 3, "X")
        if b.name == "neck_01": R = Matrix.Rotation(-.02, 3, "X")
        if direction: R = (b.tail_local - b.head_local).normalized().rotation_difference(Vector(direction).normalized()).to_matrix()
        q[b.name] = (R @ rest[b.name], R); pb = rig.pose.bones[b.name]; pb.rotation_mode = "QUATERNION"
        Rp, rp = (q[b.parent.name][0], rest[b.parent.name]) if b.parent else (Matrix.Identity(3), Matrix.Identity(3)); pb.rotation_quaternion = ((rp.inverted() @ rest[b.name]).inverted() @ Rp.inverted() @ q[b.name][0]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=0); pb.keyframe_insert("rotation_quaternion", frame=1)
    info["speed"]["sit"] = 0; rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
def export_asset(folder, nm, obs, motion_=True):
    bpy.ops.object.select_all(action="DESELECT")
    for x in obs: x.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{nm}.glb", export_format="GLB", use_selection=True, export_animations=motion_, export_animation_mode="ACTIONS", export_morph=True, export_morph_normal=False, export_image_format="AUTO", export_yup=True, export_force_sampling=False)
def tri(obs): return sum(sum(len(p.vertices) - 2 for p in x.data.polygons) for x in obs if x.type == "MESH")
for a in bpy.data.actions: a.use_fake_user = True
rig.animation_data.action = None; export_asset(OUT, name, objects_made)
if "jacket" in C:
    # Version without the jacket, to pair with assets/clothing/ojol_jacket_*.
    saved_ = o.data; o.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f, p in zip(bm.faces, saved_.polygons) if p.material_index == MI["body"] and votes[root_dir(lid[p.loop_start])] in (1, 4)], context="FACES"); bm.to_mesh(o.data); bm.free(); export_asset(OUT, name + "_no_jacket", objects_made); o.data = saved_
json.dump(dict(name=name, title=C["title"], category="characters", based_on="Microsoft Rocketbox " + C["source"] + " (MIT)", triangles=tri(objects_made), motion=sorted(info["speed"]), speed_m_per_s={k: round(v, 2) for k, v in info["speed"].items()}, expressions=[k.name for k in (HEAD or o).data.shape_keys.key_blocks[1:]], **({"region": C["region"]} if "region" in C else {}), parts=[x.name for x in objects_made if x.type == "MESH"], eye_height_m=round(info["eyes"], 3)), open(f"{OUT}/info.json", "w"), indent=2, ensure_ascii=False)
# ---------- Photos ----------
import exporter as K_
def portrait(folder, suffix, act, f0, target, spacing, direction):
    rig.animation_data.action = act
    if act and act.slots: rig.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(f0); K_.photo(cam, f"{folder}/preview{suffix}.png", direction, target, spacing)
cam = K_.studio(1.7, (800, 1000)); cam.data.lens = 85
if "wear" in C: bpy.context.scene.render.engine = "BLENDER_EEVEE"; bpy.context.scene.eevee.taa_render_samples = 16 if os.environ.get("FAST") else 64
h = C["height"]; A_ = bpy.data.actions
if os.environ.get("FAST"): portrait(OUT, "", A_["idle"], 10, (0, 0, h * .53), 5.2, (28, 6)); portrait(OUT, "_1", A_["idle"], 10, (0, -.05, h * .90), 1.7, (22, 4)); portrait(OUT, "_3", A_["walk"], 8, (0, 0, h * .53), 5.2, (200, 5)); print("DONE", name, round(time.time() - t0, 1), "sec"); sys.exit()
portrait(OUT, "", A_["idle"], 10, (0, 0, h * .53), 5.2, (28, 6)); portrait(OUT, "_1", A_["idle"], 10, (0, -.05, h * .90), 1.7, (22, 4)); portrait(OUT, "_2", A_["idle"], 10, (0, 0, h * .53), 5.2, (200, 8)); portrait(OUT, "_3", A_["walk"], 8, (0, 0, h * .53), 5.2, (75, 5))
if "jacket" in C:
    # The jacket pieces are saved as pattern material for tools/clothing/jacket_pattern.py.
    j = o.copy(); j.data = o.data.copy(); bpy.context.scene.collection.objects.link(j); j.name = "base_jacket"; j.shape_key_clear(); bm = bmesh.new(); bm.from_mesh(j.data); bm.faces.ensure_lookup_table(); discard_set = [f for f, p in zip(bm.faces, me.polygons) if p.material_index != MI["body"] or votes[root_dir(lid[p.loop_start])] not in (1, 4)]; bmesh.ops.delete(bm, geom=discard_set, context="FACES"); bm.to_mesh(j.data); bm.free(); bpy.data.libraries.write(f"{SOURCES}/base_jacket.blend", {j, rig})
print("DONE", name, round(time.time() - t0, 1), "sec")
