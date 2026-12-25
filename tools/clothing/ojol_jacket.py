"""Five ojol jacket designs on top of jacket_pattern.blend. No brand logos: the logo areas read OJOL.
blender -b --factory-startup -P ojol_jacket.py -- NAME ASSETS_FOLDER
LOGO=/path/image.png replaces the OJOL text with your own image (dark or opaque areas become the logo)."""
import sys, os, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../lib")
from shapes import *; import exporter as K, json, time
from mathutils.kdtree import KDTree
name, ASSETS = sys.argv[sys.argv.index("--") + 1:][:2]; t0 = time.time(); R = 1024 if K.FAST else 2048
TITLES = {"ojol_jacket_bomber": "Ojol jacket, green bomber", "ojol_jacket_panel": "Ojol jacket, black with green panels", "ojol_jacket_chevron": "Ojol jacket, green chevron", "ojol_jacket_windbreaker": "Ojol jacket, windbreaker", "ojol_jacket_night": "Ojol jacket, black with white trim"}
clear_scene()
with bpy.data.libraries.load(HERE + "/jacket_pattern.blend") as (a, b): b.objects = a.objects
for o in b.objects: bpy.context.scene.collection.objects.link(o)
rig = next(o for o in b.objects if o.type == "ARMATURE"); j = next(o for o in b.objects if o.name.startswith("jacket_pattern")); body_main = next(o for o in b.objects if o.name.startswith("body_main")); me = j.data; tl = rig.data.bones
def read_attr(n, k=1): a = np.empty(len(me.vertices) * k, np.float32); me.attributes[n].data.foreach_get("vector" if k == 3 else "value", a); return a.reshape(-1, k) if k > 1 else a
P0, wl, wk, wh, wm = read_attr("pattern", 3), read_attr("arm_weight"), read_attr("collar"), read_attr("hem"), read_attr("cuff"); P2 = np.array([tuple(v.co) for v in me.vertices])
# ---------- UV: front, back, sleeve, and collar pieces ----------
F = [tuple(p.vertices) for p in me.polygons]; region = []
for f in F:
    c = P0[list(f)].mean(0); region.append(5 if wk[list(f)].mean() > .5 else ((3 if c[0] > 0 else 4) if wl[list(f)].mean() > .5 else (1 if c[1] < -.005 else 2)))
ek = {}
for i, p in enumerate(me.polygons):
    for e in p.edge_keys: ek.setdefault(e, []).append(i)
H_ = np.array(tl["upperarm_l"].head_local); E_ = np.array(tl["lowerarm_l"].head_local); W_ = np.array(tl["hand_l"].head_local)
def arm_coords(p):
    """(distance from the shoulder, angle around the arm: 0 = outer side, + = towards the front, distance from the axis)."""
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); result = None
    for a, b, t in ((H_, E_, 0), (E_, W_, np.linalg.norm(E_ - H_))):
        d = (b - a) / np.linalg.norm(b - a); o_ = np.array((0, 0, 1.)) - d * d[2]; o_ /= np.linalg.norm(o_); f_ = np.cross(d, o_); f_ = f_ if f_[1] < 0 else -f_; v = q - a; s_ = v @ d; r = v - s_[..., None] * d; x = (t + s_, np.arctan2(r @ f_, r @ o_), np.linalg.norm(r, axis=-1))
        if result is None: result, s0 = x, s_
        else: k = s_ > 0; result = tuple(np.where(k, n, l) for l, n in zip(result, x))
    return result
fa = arm_coords(P0)[1]
for e in me.edges:
    i = ek[tuple(sorted(e.vertices))]; v = list(e.vertices); s_ = len(i) == 2 and region[i[0]] != region[i[1]]
    if len(i) == 2 and not s_:
        if region[i[0]] in (3, 4) and abs(fa[v[0]] - fa[v[1]]) > 3: s_ = True
        if region[i[0]] in (3, 4) and not s_: a, b_ = [np.mean([math.cos(fa[q]) for q in F[k]]) for k in i]; c_, d_ = [np.mean([math.sin(fa[q]) for q in F[k]]) for k in i]; s_ = a < 0 and b_ < 0 and (c_ > 0) != (d_ > 0)
        if region[i[0]] == 5: a, b_ = [P0[list(F[k])].mean(0) for k in i]; s_ = a[1] > 0 and b_[1] > 0 and (a[0] > 0) != (b_[0] > 0)
    e.use_seam = bool(s_)
for u in list(me.uv_layers): me.uv_layers.remove(u)
me.uv_layers.new(name="UVMap"); me.vertices.foreach_set("co", P0.astype(np.float32).ravel()); bpy.context.view_layer.objects.active = j; j.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.006, rotate=True); bpy.ops.object.mode_set(mode="OBJECT"); me.vertices.foreach_set("co", P2.astype(np.float32).ravel())
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); me.calc_loop_triangles(); TV = np.array([t.vertices[:] for t in me.loop_triangles]); TL = np.array([t.loops[:] for t in me.loop_triangles])
def area_of(q): a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; return np.linalg.norm(np.cross(a, b), axis=1) if q.shape[2] == 3 else np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
PM = float(np.sqrt(area_of(uv[TL]).sum() / area_of(P0[TV].astype(float)).sum())) * R; print("CHECK pixels per meter", round(PM), "uv", uv.min(0), uv.max(0))
# ---------- Position map: every pixel knows where it sits on the pattern ----------
AT = np.concatenate([P0, wl[:, None], wk[:, None], wh[:, None], wm[:, None]], 1); Q = np.zeros((R, R, AT.shape[1]), np.float32); ada = np.zeros((R, R), bool)
for tv, tu in zip(TV, uv[TL] * R):
    x0, y0 = np.maximum(np.floor(tu.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(tu.max(0)).astype(int) + 2, R); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = tu; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(d) < 1e-9: continue
    w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; k = (w1 > -1e-3) & (w2 > -1e-3) & (w1 + w2 < 1.001); q = AT[tv]; Q[y0:y1, x0:x1][k] = (q[0] + w1[..., None] * (q[1] - q[0]) + w2[..., None] * (q[2] - q[0]))[k]; ada[y0:y1, x0:x1] |= k
original = ada.copy()
for _ in range(max(4, R // 256)):
    for ax, s_ in ((0, 1), (0, -1), (1, 1), (1, -1)): Bq, b = np.roll(Q, s_, ax), np.roll(ada, s_, ax); k = b & ~ada; Q[k] = Bq[k]; ada |= k
x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; ax_ = np.abs(x); LG, KR, KL, MS = Q[..., 3], Q[..., 4], Q[..., 5], Q[..., 6]; t, fi, rr = arm_coords(Q[..., :3].astype(np.float64)); front = y < -.005; left = x > 0; arc = fi * .062; ARM = LG > .5; TORSO = ~ARM & (KR < .5); px = 1 / PM
# ---------- Brushes ----------
rng = np.random.default_rng(7)
def cloud_noise(n, seed): g = np.random.default_rng(seed).random((n, n)); i = np.linspace(0, n, R, endpoint=False); a = i.astype(int); f = i - a; f = f * f * (3 - 2 * f); b = (a + 1) % n; q = g[a][:, a] * (1 - f) + g[a][:, b] * f; w = g[b][:, a] * (1 - f) + g[b][:, b] * f; return q * (1 - f)[:, None] + w * f[:, None]
color = np.zeros((R, R, 3)); rough = np.full((R, R), .6); metal = np.zeros((R, R)); height = np.zeros((R, R))
def h_(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .80  # studio lights and sunlight are bright
def aa(sd): return np.clip(.5 - sd / (1.3 * px), 0, 1)
def paint(sd, w, r=None, lg=0, raise_by=0.0, di=True, stitch=None):
    """Fill the area where sd < 0 (metres). raise_by = layer thickness, stitch = thread colour along the edge."""
    global color, rough, metal, height
    m = aa(sd) * di; color = color + (h_(w) - color) * m[..., None]; metal = metal + (lg - metal) * m; height = height + raise_by * m
    if r is not None: rough = rough + (r - rough) * m
    if stitch:
        g = np.exp(-((sd + .0032) / .0006) ** 2) * di * (np.sin((x + z * 1.3 + y) * 2 * np.pi / .0042) > -.35); color = color + (h_(stitch) - color) * (g * .8)[..., None]; height = height + g * .0003 - np.exp(-(sd / .0014) ** 2) * di * .0006
def seam(sd, di=True, w=None):
    """Seam line between pieces."""
    global color, height
    g = np.exp(-(sd / .0011) ** 2) * di; height = height - g * .0009; color = color * (1 - .42 * g)[..., None]; k = np.exp(-((np.abs(sd) - .0045) / .0005) ** 2) * di * (np.sin((x * 1.3 + z + y) * 2 * np.pi / .004) > -.3); height = height - k * .00035; color = color * (1 - .16 * k)[..., None]
def segment_sdf(p, q, a, b): a, b = np.array(a), np.array(b); d = b - a; s_ = np.clip(((p - a[0]) * d[0] + (q - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(p - a[0] - s_ * d[0], q - a[1] - s_ * d[1])
def rect_sdf(u, v, w, h, r=0.0): a, b = np.abs(u) - w / 2 + r, np.abs(v) - h / 2 + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
def text_mask(text, slant=0.0):
    c = bpy.data.curves.new("t", "FONT"); c.body = text; c.size = 1; c.shear = slant; c.space_character = 1.04
    for f in ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f): c.font = bpy.data.fonts.load(f); break
    ob = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); v = np.array([tuple(q.co)[:2] for q in m.vertices]); m.calc_loop_triangles(); lo, hi = v.min(0), v.max(0); S = 420 / (hi[1] - lo[1]); v = (v - lo) * S; A = np.zeros((int(v[:, 1].max()) + 2, int(v[:, 0].max()) + 2), np.float32)
    for q in m.loop_triangles:
        a, b, c_ = v[list(q.vertices)]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c_)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c_)).astype(int) + 1; X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); d = (b[0] - a[0]) * (c_[1] - a[1]) - (c_[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        w1 = ((X - a[0]) * (c_[1] - a[1]) - (c_[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; s_ = A[y0:y1, x0:x1]; s_[((w1 >= -.002) & (w2 >= -.002) & (w1 + w2 <= 1.002))[:s_.shape[0], :s_.shape[1]]] = 1
    return A
def logo_mask():
    f = os.environ.get("LOGO")
    if not f: return text_mask("OJOL")
    im = bpy.data.images.load(f); w, h = im.size; a = np.array(im.pixels[:], np.float32).reshape(h, w, 4); m = a[..., 3] if a[..., 3].min() < .5 else 1 - a[..., :3].mean(-1); q = m > .3; ys, xs = np.where(q.any(1))[0], np.where(q.any(0))[0]; return m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
LOGO_MASK = logo_mask()
def stamp(M, u, v, width, w, di=True, raise_by=.0004, r=.5, lg=0, line=False):
    """Print mask M centred at (0,0) on coordinates (u right, v up) in metres."""
    global color, rough, height, metal
    hh, ww = M.shape; n = max(int(ww / (width * PM) / 2), 0)
    if n: q = np.pad(M, n); q = np.cumsum(np.cumsum(q, 0), 1); k = 2 * n + 1; q = np.pad(q, ((1, 0), (1, 0))); M = (q[k:, k:] - q[:-k, k:] - q[k:, :-k] + q[:-k, :-k]) / k ** 2 if q.shape[0] > k else M; hh2, ww2 = M.shape
    hh2, ww2 = M.shape; a = (u / width + .5) * ww2; b = (v / (width * hh / ww) + .5) * hh2; k = (a >= 0) & (a < ww2 - 1) & (b >= 0) & (b < hh2 - 1) & di; m = np.zeros((R, R)); ia, ib = a[k].astype(int), b[k].astype(int); fa_, fb = a[k] - ia, b[k] - ib; m[k] = (M[ib, ia] * (1 - fa_) + M[ib, ia + 1] * fa_) * (1 - fb) + (M[ib + 1, ia] * (1 - fa_) + M[ib + 1, ia + 1] * fa_) * fb; color = color + (h_(w) - color) * m[..., None]; rough = rough + (r - rough) * m; height = height + raise_by * m; metal = metal + (lg - metal) * m
def reflective(sd, di=True, w="#c4c8cc"):
    paint(sd, w, .34, .55, .0005, di)
    global color; color = color * (1 - .07 * ((np.sin((x + t) * 2 * np.pi / .003) > .3) & (sd < 0) & di))[..., None]
def flag(u, v, w=.052, di=True): paint(rect_sdf(u, v, w, w * .64), "#d01724", .6, 0, .0007, di); paint(np.maximum(rect_sdf(u, v, w, w * .64), v), "#f1f0ec", .6, 0, 0, di); seam(rect_sdf(u, v, w - .004, w * .64 - .004), di)
def rib(m, w):
    """Elastic ribbing on the collar, cuffs, or hem."""
    global height, color
    color = color + (h_(w) - color) * m[..., None]; s_ = np.where(ARM, fi * .042, np.arctan2(x, -(y - .012)) * np.where(KR > .3, .078, .150)); g = np.sin(s_ * 2 * np.pi / .0052); height = height + g * .0007 * m; color = color * (1 + .10 * g * m)[..., None]
def zipper(ribbon_color, teeth="#2a2b2d", bw=.0075, top=1.47):
    di = front & ~ARM; paint(ax_ - bw, ribbon_color, .7, 0, .0006, di & (z < top), None); paint(ax_ - .0026, teeth, .35, .7, .0008, di & (z < top)); global height, color; g = (np.sin(z * 2 * np.pi / .0030) * np.sign(x) > 0) & (ax_ < .0026) & di; height = height - .0009 * g; color = color * (1 - .4 * g)[..., None]; seam(ax_ - bw - .001, di & (z < top))
POCKETS = []
def pocket(a, b, ribbon_color, w=.0055):
    for s_ in (1, -1): d = segment_sdf(x * s_, z, a, b); di = front & ~ARM; paint(d - w, ribbon_color, .6, 0, .0006, di); paint(d - .0016, "#111214", .35, .6, -.0008, di); seam(d - w - .001, di); POCKETS.append((s_ * a[0], a[1]))
def base_fill(w, r): paint(np.full((R, R), -1.), w, r)
def pattern_seams():
    seam((LG - .5) * .05, KR < .5); seam((KL - .5) * .03, ~ARM); seam((MS - .5) * .02, ARM); seam((KR - .5) * .03)
GREEN, BLACK, WHITE = "#0b8a2f", "#191a1d", "#eceeec"
tip_l = float(np.linalg.norm(E_ - H_) + np.linalg.norm(W_ - E_)); SHOULDER = 1.335
def arm_logo(di, t0_, width, w):
    # Reads from shoulder to wrist.
    s_ = np.where(left, -1, 1); stamp(LOGO_MASK, (t - t0_), s_ * arc, width, w, ARM & di)
# ---------- The five designs ----------
if name == "ojol_jacket_bomber":
    base_fill("#0a7d1c", .56); pattern_seams(); seam(np.abs(z - 1.30) - 0, TORSO & ~front)
    for m in (np.clip(KR * 2 - .5, 0, 1), np.clip(KL * 2 - .5, 0, 1) * ~ARM, np.clip(MS * 2 - .5, 0, 1) * ARM): rib(m, "#26272b")
    zipper("#26272b"); pocket((.085, 1.035), (.118, .930), "#26272b")
    for a, b in ((.075, .165), (.255, .345)):
        for o_ in (-.011, .011): paint(np.maximum(np.abs(arc - o_) - .0055, np.abs(t - (a + b) / 2) - (b - a) / 2), WHITE, .5, 0, .0004, ARM & left)
    arm_logo(left, .210, .062, WHITE); reflective(np.abs(t - .285 - arc * .55) - .012, ARM & ~left)
    stamp(LOGO_MASK, -x, z - 1.205, .175, WHITE, TORSO & ~front); stamp(text_mask("Driver"), -x, z - 1.128, .125, WHITE, TORSO & ~front)
    flag(x - .078, z - 1.235, .050, TORSO & front)
    # Motorcycle badge: a pin with a simple motorcycle silhouette.
    u, v = x - .078, z - 1.165; bl = np.minimum(np.hypot(u / 1.12, v) - .021, np.maximum(np.abs(u) + (v + .034) * -.55 - .001, np.maximum(-v - .034, v + .012))); paint(bl - .0032, "#9bd03c", .5, 0, .0004, TORSO & front); paint(bl, "#111314", .5, 0, 0, TORSO & front)
    mt = np.minimum.reduce([np.abs(np.hypot(u - .0105, v + .006) - .0045) - .0011, np.abs(np.hypot(u + .0105, v + .006) - .0045) - .0011, segment_sdf(u, v, (-.0105, -.002), (.004, -.004)) - .0022, segment_sdf(u, v, (-.012, .0035), (-.003, .003)) - .0018, segment_sdf(u, v, (.0105, -.006), (.0065, .010)) - .0012, segment_sdf(u, v, (.0065, .010), (.003, .011)) - .0011]); paint(mt, "#f4f6f2", .5, 0, 0, TORSO & front); stamp(text_mask("OJOL BIKE"), u, z - 1.121, .062, WHITE, TORSO & front)
elif name == "ojol_jacket_panel":
    HJ = "#12a653"; base_fill(BLACK, .72); pattern_seams()
    paint(np.maximum(-(LG - .5) * .06, np.abs(arc + .004) - .050), HJ, .7, 0, .0005, KR < .5); rg = (1.392 - z) - (ax_ - .075) * .62 + .010; paint(np.maximum(rg, (LG - .5) * .06), HJ, .7, 0, .0005, KR < .5); reflective(np.abs(rg) - .0022, TORSO, "#b9a98e"); reflective(np.abs(np.abs(arc + .004) - .050) - .0018, ARM, "#b9a98e")
    sp = .135 - .030 * np.clip((1.16 - z) / .28, 0, 1) - ax_ + .012; paint(np.maximum(sp, z - 1.175 - (ax_ - .12) * .8), "#17b352", .7, 0, .0004, TORSO); seam(sp, TORSO & (z < 1.17))
    di = front & ~ARM & (KR < .6); paint(ax_ - .030, "#aeb2b4", .4, .45, .0005, di); paint(ax_ - .0245, HJ, .7, 0, .0004, di); seam(ax_ - .031, di); zipper(BLACK)
    reflective(np.abs(t - .135 + np.abs(arc) * .35) - .020, ARM & (np.abs(arc + .004) < .050)); paint(segment_sdf(x, z, (-.125, 1.190), (-.055, 1.196)) - .0022, "#0c0d0e", .8, 0, -.0008, TORSO & front); seam(segment_sdf(x, z, (-.125, 1.190), (-.055, 1.196)) - .006, TORSO & front)
    stamp(LOGO_MASK, x - .088, z - 1.195, .070, "#35c96a", TORSO & front, .0009, .6); stamp(LOGO_MASK, -x, z - 1.215, .180, "#35c96a", TORSO & ~front); reflective(np.abs(z - 1.110) - .010, TORSO & ~front); pocket((.082, 1.02), (.104, .925), BLACK)
    paint(np.maximum(np.abs(t - tip_l + .062) - .010, np.abs(arc - .045) - .022), "#0d0e10", .9, 0, .0011, ARM)
elif name == "ojol_jacket_chevron":
    base_fill("#0b9a38", .66); pattern_seams(); zc = 1.120 + ax_ * .36; paint(np.abs(zc - z + .030) - .042, "#07692a", .66, 0, 0, TORSO); paint(np.abs(t - .075) - .052, "#07692a", .66, 0, 0, ARM)
    for o_ in (.012, -.072): seam(zc - z + o_ - .0, TORSO)
    reflective(np.abs(t - .140) - .008, ARM); reflective(np.abs(t + .012) - .0035, ARM & (np.abs(arc) < .06)); zipper("#0a7d2e", "#0c6b29", .007); pocket((.090, 1.030), (.118, .930), "#0a7d2e")
    stamp(LOGO_MASK, x - .085, z - 1.265, .078, WHITE, TORSO & front); flag(np.where(left, 1, -1) * arc, -(t - .030), .046, ARM & ~left); arm_logo(True, .245, .130, WHITE); stamp(LOGO_MASK, -x, z - 1.250, .170, WHITE, TORSO & ~front)
    seam(np.abs(t - tip_l + .058), ARM)
elif name == "ojol_jacket_windbreaker":
    base_fill("#06592f", .52); pattern_seams(); seam(z - 1.165 - .012 * np.cos(x * 9), TORSO & front); height += .0009 * aa(1.165 + .012 * np.cos(x * 9) - z) * (TORSO & front); seam(z - 1.325, TORSO & ~front)
    zipper("#c8102e", "#a30d26", .0062); pocket((.092, 1.020), (.124, .905), "#232428", .0065); paint(-(t - tip_l + .042), "#26272b", .8, 0, .0004, ARM)
    stamp(LOGO_MASK, x - .085, z - 1.215, .080, WHITE, TORSO & front); flag(np.where(left, 1, -1) * arc - .004, -(t - .095), .052, ARM & left); stamp(LOGO_MASK, -x, z - 1.225, .170, WHITE, TORSO & ~front)
else:
    base_fill("#141518", .74); pattern_seams(); zc = 1.105 + ax_ * .42; paint(np.abs(zc - z) - .0085, WHITE, .45, .25, .0006, TORSO); seam(np.abs(zc - z) - .0105, TORSO); paint(np.abs(t - .095) - .0085, WHITE, .45, .25, .0006, ARM)
    for o_ in (-.006, .006): paint(np.maximum(np.abs(np.where(ARM, arc, y - .012) - o_) - .0016, np.where(ARM, t - .035, -.1)), WHITE, .5, 0, .0004, (KR < .4) & (ARM | (z > 1.30)))
    zipper("#101114", "#33353a"); pocket((.088, 1.025), (.112, .930), "#0f1012")
    for m in (np.clip(KL * 2 - .5, 0, 1) * ~ARM, np.clip(MS * 2 - .5, 0, 1) * ARM): rib(m, "#101113")
    stamp(LOGO_MASK, x - .082, z - 1.225, .078, WHITE, TORSO & front); arm_logo(True, .235, .185, WHITE); flag(np.where(left, 1, -1) * arc, -(t - .050), .040, ARM & ~left); stamp(LOGO_MASK, -x, z - 1.250, .180, WHITE, TORSO & ~front)
# ---------- Fabric weave, fading, and normal map ----------
yy, xx = np.mgrid[0:R, 0:R] * px; weave = np.sin(xx * 2 * np.pi / .0016 * (R / 2048)) * np.sin(yy * 2 * np.pi / .0016 * (R / 2048)); wrinkle_noise = (cloud_noise(24, 1) - .5) * .6 + (cloud_noise(70, 2) - .5) * .4 + (cloud_noise(200, 3) - .5) * .25; color = color * (1 + .05 * wrinkle_noise + .018 * weave + .012 * (rng.random((R, R)) - .5))[..., None]; rough = np.clip(rough + .08 * wrinkle_noise, .2, .95); height += .00006 * weave + .0011 * (cloud_noise(60, 5) - .5) + .0006 * (cloud_noise(140, 6) - .5)
dy, dx = np.gradient(height, px); dx, dy = np.clip(dx, -1.2, 1.2), np.clip(dy, -1.2, 1.2); n = np.stack([-dx, -dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n[~ada] = (0, 0, 1)
TMP = os.path.join(bpy.app.tempdir or "/tmp", name); os.makedirs(TMP, exist_ok=True)
def save_image(a, nm, srgb):
    im = bpy.data.images.new(nm, R, R); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((R, R, 1))], -1).astype(np.float32).ravel()); im.filepath_raw = f"{TMP}/{nm}.jpg"; im.file_format = "JPEG"; im.save(quality=92); y_ = bpy.data.images.load(im.filepath_raw); y_.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; return y_
I = save_image(color, "color", True), save_image(n * .5 + .5, "normal", False), save_image(np.stack([np.ones((R, R)), rough, metal], -1), "orm", False)
m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree; bs = N_.nodes["Principled BSDF"]; T_ = [N_.nodes.new("ShaderNodeTexImage") for _ in I]
for a, b in zip(T_, I): a.image = b
nn = N_.nodes.new("ShaderNodeNormalMap"); sp_ = N_.nodes.new("ShaderNodeSeparateColor"); L_ = N_.links.new; L_(T_[0].outputs[0], bs.inputs["Base Color"]); L_(T_[1].outputs[0], nn.inputs[1]); L_(nn.outputs[0], bs.inputs["Normal"]); L_(T_[2].outputs[0], sp_.inputs[0]); L_(sp_.outputs[1], bs.inputs["Roughness"]); L_(sp_.outputs[2], bs.inputs["Metallic"])
me.materials.clear(); me.materials.append(m); me.materials.append(BL := bpy.data.materials.new("lining"))
BL.use_nodes = True; BL.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .013, .014, 1); BL.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85; me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
for a in ("pattern", "arm_weight", "snug", "collar", "hem", "cuff"): me.attributes.remove(me.attributes[a])
s_ = j.modifiers.new("thickness", "SOLIDIFY"); s_.thickness = .0035; s_.offset = -1; s_.material_offset = 1; bpy.ops.object.modifier_apply(modifier="thickness")
# ---------- Zipper pulls ----------
kd = KDTree(len(P2)); [kd.insert(Vector(p), i) for i, p in enumerate(P2)]; kd.balance(); dp = P0[:, 1] < -.005
def on_fabric(px_, pz_): k = np.where(dp & (wl < .5))[0]; i = k[np.argmin(np.hypot(P0[k, 0] - px_, P0[k, 2] - pz_))]; return P2[i]
be = []
for (a, b, uk) in [(0, 1.425, 1.0)] + [(sx, sz, .8) for sx, sz in POCKETS]:
    p = on_fabric(a, b); q = [box("k", (-p[1] + .004, p[0], p[2]), (.007, .010 * uk, .012 * uk), "steel", .002), box("k", (-p[1] + .007, p[0], p[2] - .019 * uk), (.0025, .0065 * uk, .027 * uk), "plastic_smooth", .001), tube("k", [(-p[1] + .008, p[0] - .003, p[2] - .002), (-p[1] + .010, p[0], p[2] - .008), (-p[1] + .008, p[0] + .003, p[2] - .002)], .0009, "steel", 6)]; be += q
kr = merge_parts("zipper_pull", be); K.uv_box(kr)
for v in kr.data.vertices:
    _, i, _ = kd.find(v.co)
    for g in j.data.vertices[i].groups: n_ = j.vertex_groups[g.group].name; (kr.vertex_groups.get(n_) or kr.vertex_groups.new(name=n_)).add([v.index], g.weight, "REPLACE")
j.name = me.name = name; obs = [j, kr]
for o in obs: o.parent = rig; a = o.modifiers.new("Armature", "ARMATURE"); a.object = rig
# ---------- Save ----------
F_ = f"{ASSETS}/clothing/{name}"; os.makedirs(F_, exist_ok=True); body_main.hide_render = True
def export_asset(b):
    bpy.ops.object.select_all(action="DESELECT")
    for o in [rig] + obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=b, export_format="GLB", use_selection=True, export_animations=False, export_yup=True, export_image_format="AUTO", export_apply=False)
def tri(): return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs)
rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update(); export_asset(f"{F_}/{name}.glb"); info = dict(name=name, title=TITLES[name], category="clothing", based_on="body pattern from Microsoft Rocketbox Male_Adult_10 (MIT)", triangles=tri(), notes="Uses the same skeleton as ojol_rider. No brand logos.")
cam = K.studio(1.1, (1000, 1000)); cam.data.lens = 85; rig.hide_render = True
for i, a in enumerate((26, 0, 180)): K.photo(cam, f"{F_}/preview{'' if not i else '_%d' % i}.png", (a, 6), (0, 0, 1.165), 3.3)
# Worn by the character: the original jacket is shrunk so it does not poke through.
tk = f"{ASSETS}/characters/ojol_rider/ojol_rider.glb"
if os.path.exists(tk):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=tk); fresh = [o for o in bpy.data.objects if o not in old]; rb = next(o for o in fresh if o.type == "ARMATURE"); kb = KDTree(len(body_main.data.vertices)); [kb.insert(v.co, v.index) for v in body_main.data.vertices]; kb.balance(); bpy.context.view_layer.update()
    for o in fresh:
        if o.type != "MESH" or "helmet" in o.name: continue
        M_ = o.matrix_world.copy(); Mi = M_.inverted(); g = [(v.index, (Mi.to_3x3() @ ((M_.to_3x3() @ v.normal).normalized() * .016))) for v in o.data.vertices if kb.find(M_ @ v.co)[2] < .002]
        for dt in ([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [o.data.vertices]):
            for i, d in g: dt[i].co = dt[i].co - d
        ids = {i for i, _ in g}; bz = bmesh.new(); bz.from_mesh(o.data); bmesh.ops.delete(bz, geom=[f for f in bz.faces if all(v.index in ids for v in f.verts) and max((M_ @ v.co).z for v in f.verts) < 1.44], context="FACES"); bz.to_mesh(o.data); bz.free()
        for k in (o.data.shape_keys.key_blocks[1:] if o.data.shape_keys else ()): k.value = 0
    for o in obs: o.modifiers["Armature"].object = rb; o.parent = None
    ac = next(a for a in bpy.data.actions if a.name.startswith("idle")); rb.animation_data_create(); [rb.animation_data.nla_tracks.remove(t_) for t_ in list(rb.animation_data.nla_tracks)]; rb.animation_data.action = ac; rb.animation_data.action_slot = ac.slots[0]; bpy.context.scene.frame_set(10); bpy.context.scene.render.resolution_y = int(bpy.context.scene.render.resolution_x * 1.25)
    K.photo(cam, f"{F_}/preview_3.png", (24, 5), (0, 0, 1.22), 3.6); K.photo(cam, f"{F_}/preview_5.png", (80, 6), (0, 0, 1.22), 3.6); K.photo(cam, f"{F_}/preview_4.png", (205, 6), (0, 0, 1.22), 3.6)
    for o in obs: o.modifiers["Armature"].object = rig; o.parent = rig
if not K.FAST:
    for o in obs[:1]: d = o.modifiers.new("lod", "DECIMATE"); d.ratio = .25; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier="lod", index=0); bpy.ops.object.modifier_apply(modifier="lod")
    export_asset(f"{F_}/{name}_lod1.glb"); info["triangles_lod1"] = tri()
json.dump(info, open(f"{F_}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], round(time.time() - t0, 1), "sec")
