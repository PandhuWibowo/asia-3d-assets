"""Utility poles and overhead cables. Same coordinates as scenery.py: x = along the street, y = back, z = up; the road is at -Y.
Every cable is symmetrical around the pole and level at half a span, so copies of a pole join up when they stand SPAN metres apart along x."""
from foodcart import *
SPAN, H, TX, TY = 30.0, 9.0, .44, .13  # distance between poles, height of the concrete pole, place of the steel pole
PLAIN.update(cable_black=("#141517", 0, .55, {}), cable_grey=("#3b3e42", 0, .6, {}), closure=("#1b1d1f", 0, .7, {}), pole_steel=("#3d4144", .5, .6, {}), pole_rust=("#5b4638", .3, .8, {}), box_grey=("#b9bcb8", 0, .5, {}), tag_yellow=("#e0a11b", 0, .5, {}), cap_blue=("#2b6f86", 0, .5, {}), lamp_led=("#fff2d2", 0, .3, dict(glow=2.2)), porcelain=("#6b3a26", 0, .2, dict(coat=1)))
rp = lambda z: .150 - .062 * z / H  # radius of the concrete pole
def art_drain(): c = Canvas(300, 400, "#f4c92b"); c.rect(10, 10, 290, 390, "#1d3f8f"); c.rect(18, 18, 282, 382, "#f4c92b"); c.text("SEDOT", 150, 310, 66, "#c3241b", .05, fit=240); c.text("WC", 150, 205, 100, "#c3241b", .05, fit=220); c.text("MAMPET?", 150, 115, 34, "#1d3f8f", .04, fit=230); c.text("08XX-XXXX-XXXX", 150, 58, 26, "#1d3f8f", .03, fit=236); return c
def art_room(): c = Canvas(300, 220, "#f1eee4"); c.text("TERIMA KOS", 150, 160, 44, "#16181a", .05, fit=260); c.text("PUTRA / PUTRI", 150, 104, 30, "#16181a", .03, fit=230); c.text("08XX-XXXX-XXXX", 150, 48, 26, "#a82c1b", .03, fit=250); return c
def art_danger(): c = Canvas(300, 300, "#f2c21c"); c.fan([(20, 30), (280, 30), (150, 262)], "#16181a"); c.fan([(46, 46), (254, 46), (150, 232)], "#f2c21c"); c.fan([(158, 192), (118, 118), (148, 122)], "#16181a"); c.fan([(142, 128), (186, 136), (138, 58)], "#16181a"); return c
def art_number(): c = Canvas(200, 260, "#e9e7df"); c.text("TR", 100, 190, 60, "#16181a", .04); c.text("07 / 12", 100, 90, 44, "#16181a", .04, fit=170); return c
for n, f in dict(drain=art_drain, room=art_room, danger=art_danger, number=art_number).items(): label("pole_" + n, f, .7)
def sticker(m, mat, z, w, h, turn=0, tilt=0):
    """Paper glued around the concrete pole; turn = 0 faces the road."""
    n = 6 if m.level == 0 else 3; r = rp(z) + .003; a = np.linspace(-w / 2, w / 2, n + 1) / r + math.radians(turn); V = [(r * math.sin(q), -r * math.cos(q), z + s * h / 2 + (q - math.radians(turn)) * r * math.tan(math.radians(tilt))) for s in (-1, 1) for q in a]; m.mesh(mat, V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], [(i / n, v) for v in (0, 1) for i in range(n + 1)], 1)
def band(m, z, mat="aluminium", h=.020, x=0, y=0, r=None, detail=1):
    with m.at(x, y, z): q = (r or rp(z)) + .0025; m.lathe(mat, [(q - .003, -h / 2), (q, -h / 2), (q, h / 2), (q - .003, h / 2)], 20, detail)
@part("poles")
def poles(m):
    m.lathe("concrete", [(.30, 0), (.30, .06), (.22, .10), (rp(.1), .10)], 24); m.lathe("concrete", [(rp(z), z) for z in (.10, 2.5, 5, 7.5, H)] + [(0, H + .012)], 28)
    m.lathe("tarp_blue", [(rp(.12) + .002, .12), (rp(.9) + .002, .9)], 28, 1); m.lathe("cart_white", [(rp(.9) + .002, .9), (rp(1.25) + .002, 1.25)], 28, 1)
    with m.at(TX, TY, 0, 0, .6, -.5):
        m.lathe("concrete", [(.16, 0), (.16, .05), (.06, .07)], 18, 1); m.lathe("pole_steel", [(.062, .04), (.062, 2.6), (.056, 2.64), (.056, 5.0), (.048, 5.04), (.048, 7.1)], 18); m.lathe("tag_yellow", [(.050, 7.02), (.050, 7.12), (0, 7.14)], 18, 1)
    with m.at(-.36, .20, 0, 0, 1.0, 1.1): m.lathe("pole_rust", [(.044, 0), (.044, 6.2), (0, 6.21)], 14); m.lathe("cap_blue", [(.047, 6.12), (.047, 6.22), (0, 6.23)], 14, 1)
@part("hardware")
def hardware(m):
    r = np.random.default_rng(3)
    for z in list(np.arange(3.9, 6.9, .13) + r.normal(0, .03, len(np.arange(3.9, 6.9, .13)))): band(m, z, h=.018, detail=1 if r.random() < .6 else 2)
    for z in (5.30, 5.66, 6.02, 6.38, 6.72):  # hooks and clamps that carry the telecom cables
        for s in (-1, 1): rbar(m, "metal", (0, s * rp(z), z), (0, s * (rp(z) + .10), z), .03, .045, .004); m.box("metal_dark", (0, s * (rp(z) + .10), z), (.11, .02, .07), 1)
        m.beam("metal", (0, rp(z), z - .02), (TX, TY - .05, z - .02), .03, .012, 1)
    for z in (7.75, 8.35):  # suspension clamps of the power line
        band(m, z, h=.04, detail=0); band(m, z - .09, h=.025); m.tube("metal", [(0, -rp(z), z), (0, -rp(z) - .13, z + .02), (0, -rp(z) - .17, z - .05)], .012, 8); rbox(m, "closure", (0, -rp(z) - .17, z - .085), (.16, .05, .08), .012)
    for i in range(3): e = m.at(-.13 + .13 * i, 0, 8.83); e.__enter__(); m.lathe("porcelain", [(0, 0), (.03, 0), (.045, .02), (.025, .035), (.045, .055), (.025, .07), (.03, .09), (0, .10)], 14, 1); e.__exit__(None, None, None)
    m.box("metal", (0, 0, 8.80), (.42, .05, .05), 0)
@part("boxes")
def boxes(m):
    """Cabinets, splice closures, and tags."""
    z = 4.45; rbox(m, "box_grey", (0, -rp(z) - .10, z), (.30, .17, .42), .015); m.box("metal", (0, -rp(z) - .187, z), (.25, .004, .36), 1); rbox(m, "metal_dark", (.10, -rp(z) - .195, z), (.02, .02, .05), .004, 2); m.box("metal", (0, -rp(z), z), (.10, .05, .30), 1); [m.tube("cable_black", [(x, -rp(z) - .10, z - .20), (x * 1.1, -rp(z) - .10, z - .34), (x * .7, -rp(z) - .02, z - .30), (x * .5, -rp(z) - .015, z + .35)], .008, 6, 1) for x in (-.09, -.03, .05)]
    z = 3.3; rbox(m, "closure", (rp(z) + .06, 0, z), (.11, .20, .30), .02); band(m, z, detail=2)
    with m.at(TX, TY - .13, 3.95): rbox(m, "box_grey", (0, 0, 0), (.24, .14, .30), .02); m.box("metal_dark", (0, .09, 0), (.05, .06, .2), 1); m.quad("pole_number", (-.06, -.072, -.08), (.06, -.072, -.08), (.06, -.072, .08), (-.06, -.072, .08), 1)
    def closure(x, y, z, l=.42, r=.075, turn=0, roll=90):
        with m.at(x, y, z, turn, 0, roll): m.lathe("closure", [(0, -l / 2), (r * .5, -l / 2), (r * .6, -l * .42), (r, -l * .38), (r, l * .38), (r * .6, l * .42), (r * .5, l / 2), (0, l / 2)], 16); [m.lathe("closure", [(r, q - .006), (r + .010, q - .004), (r + .010, q + .004), (r, q + .006)], 16, 2) for q in np.linspace(-l * .32, l * .32, 7)]
    closure(.95, -.20, 6.02, .52, .085, 3, 86); closure(-1.05, -.22, 5.60, .44, .07, -4, 95); closure(-.62, .24, 6.30, .36, .06, 0, 93); closure(1.7, .22, 5.52, .40, .065, 2, 87); closure(TX + .10, TY - .10, 5.05, .40, .07, 0, 0)
    rbox(m, "tag_yellow", (.20, -.235, 6.36), (.10, .05, .075), .012, 1); rbox(m, "tag_yellow", (-.33, -.22, 5.32), (.07, .04, .06), .010, 1); rbox(m, "cap_blue", (-.16, -.21, 6.0), (.08, .05, .05), .010, 1)
@part("posters")
def posters(m):
    sticker(m, "pole_danger", 3.62, .19, .19, 0); sticker(m, "pole_drain", 1.86, .21, .28, 12, 2); sticker(m, "pole_room", 1.50, .20, .147, -38, -4); sticker(m, "pole_drain", 2.16, .18, .24, 128, -3); sticker(m, "pole_number", 2.62, .12, .156, 0)
@part("lamp")
def lamp_arm(m):
    z = 7.25; [band(m, q, h=.04, detail=0) for q in (z, z + .35)]; m.tube("pole_steel", [(0, -rp(z), z), (0, -.45, z + .28), (0, -1.0, z + .46), (0, -1.75, z + .56)], .028, 12); m.tube("pole_steel", [(0, -rp(z), z + .35), (0, -.62, z + .345)], .016, 8, 1)
    with m.at(0, -2.02, z + .575, tilt=-6): rbox(m, "box_grey", (0, 0, 0), (.24, .62, .07), .03); m.box("lamp_led", (0, -.06, -.038), (.17, .36, .006))
def span_points(m, y0, z0, sag, drift, n=None):
    """Whole cable from half a span before the pole to half a span after it."""
    n = n or (14, 8, 4)[m.level]; s = (np.linspace(0, 1, n + 1)) ** 1.25; s = np.r_[-s[:0:-1], s]; u = np.abs(s); return np.c_[s * SPAN / 2, y0 + drift * u * u * (3 - 2 * u), z0 - sag * (1 - (1 - u) ** 2)]
@part("power_line")
def power_line(m):
    """Low-voltage line: insulated conductors twisted around each other."""
    for z, sag, y in ((8.265, .55, -rp(8.35) - .17), (7.665, .62, -rp(7.75) - .17)):
        if m.level == 2: m.tube("cable_black", span_points(m, y, z, sag, 0), .022, 4); continue
        n = 220 if m.level == 0 else 90; x = np.linspace(-SPAN / 2, SPAN / 2, n + 1); u = np.abs(x) / (SPAN / 2); turns = SPAN / (1.0 if m.level == 0 else 2.0)
        for k in range(3): q = 2 * np.pi * (turns * (x / SPAN + .5) + k / 3); m.tube("cable_black", np.c_[x, y + .0135 * np.cos(q), z - sag * (1 - (1 - u) ** 2) + .0135 * np.sin(q)], .0125, 5, 0)
@part("telecom_cables")
def telecom(m):
    """The bundle that has grown over the years: many cables, few hooks."""
    r = np.random.default_rng(11); hooks = (5.30, 5.66, 6.02, 6.38, 6.72)
    for i in range(44):
        z = hooks[i % 5] + r.normal(0, .035); s = -1 if r.random() < .62 else 1; y = s * (rp(z) + .06 + r.uniform(0, .07)); sag = r.uniform(.35, .85) + (.60 if r.random() < .25 else 0); thick = r.choice([.0045, .006, .008, .011], p=[.3, .3, .25, .15])
        m.tube("cable_grey" if r.random() < .15 else "cable_black", span_points(m, y, z, sag, r.normal(0, .32)), max(thick, .007) if m.level == 2 else thick, 5 if m.level == 0 else 4, 0 if i % 2 == 0 else 1)
    for i in range(6):  # strays that jump from one hook to another
        a, b = r.choice(hooks, 2, replace=False); y = -rp(6) - .10 - .02 * i; x = np.linspace(-3.2, 3.2, 15); u = (x + 3.2) / 6.4; m.tube("cable_black", np.c_[x, np.full(15, y) + .05 * np.sin(u * 5 + i), a + (b - a) * u * u * (3 - 2 * u) - .10 * np.abs(x) - .10 * np.sin(np.pi * u)], .005, 5, 1)
@part("cable_coils")
def coils(m):
    """Spare lengths left hanging from the poles, and loose ends."""
    r = np.random.default_rng(5)
    def coil(x, y, z, R, turns, thick, detail=0, flat=1.0, turn=0):
        a, b, c, d = r.uniform(0, 6.28, 4); n = int(turns * (26, 14, 8)[m.level]); q = np.linspace(0, 2 * np.pi * turns, n); k = R * (1 + .13 * np.sin(q * .37 + a) + .08 * np.sin(q * .61 + b))
        with m.at(x, y, z, turn): m.tube("cable_black", np.c_[k * np.sin(q) + .07 * np.sin(q * .13 + c), .055 * np.sin(q * .23 + d), -R + k * np.cos(q) * flat + .06 * np.sin(q * .19 + a)], thick if m.level < 2 else thick * 1.6, 5, detail)
    coil(TX + .22, -.10, 5.74, .46, 9 if m.level < 2 else 4, .0085); coil(TX + .10, -.17, 5.62, .36, 7 if m.level < 2 else 3, .007, 1, 1.05, 6); coil(-.36, -.24, 6.10, .27, 11 if m.level < 2 else 4, .007, 0, 1, -8); coil(-.30, -.27, 5.42, .33, 8 if m.level < 2 else 3, .012, 0, 1, 4); coil(.10, .27, 5.95, .38, 7, .007, 1, 1.1, 180); coil(-.52, .16, 5.20, .24, 6, .006, 1)
    hooks = (5.30, 5.66, 6.02, 6.38, 6.72)  # loose ends start and stop on the cable bundles
    for i in range(16):  # loose loops
        x0, x1 = r.uniform(-1.1, .1), r.uniform(.05, 1.4); z0, z1 = r.choice(hooks) - .075 * abs(x0), r.choice(hooks) - .075 * abs(x1); s = -1 if r.random() < .7 else 1; y = s * r.uniform(.17, .34); low = min(z0, z1) - r.uniform(.15, .95); t = np.linspace(0, 1, 17)[:, None]; P_ = [np.array(p) for p in ((x0, s * .17, z0), (x0 + r.normal(0, .3), y, low), (x1 + r.normal(0, .3), y, low), (x1, s * .17, z1))]; m.tube("cable_black", (1 - t) ** 3 * P_[0] + 3 * t * (1 - t) ** 2 * P_[1] + 3 * t * t * (1 - t) * P_[2] + t ** 3 * P_[3], r.choice([.003, .0045, .006]), 5, 1 if i % 2 else 2)
    for i in range(7):  # cut ends that dangle
        x, y, l = r.uniform(-.5, .8), -r.uniform(.17, .21), r.uniform(.5, 1.6); z = r.choice(hooks[:4]) - .075 * abs(x); t = np.linspace(0, 1, 9); m.tube("cable_black", np.c_[x + .10 * np.sin(t * 4 + i) * t, y - .05 * t, z - l * t], .004, 5, 1 if i % 2 else 2)
    for i in range(6):  # risers strapped to the poles
        x = .05 * (i - 2.5); z = np.linspace(.35 if i < 2 else 2.9, 5.5, 14); m.tube("cable_black", [(x + .008 * math.sin(q * 3 + i), -math.sqrt(max(1e-5, (rp(q) + .008) ** 2 - x * x)) if i % 2 else math.sqrt(max(1e-5, (rp(q) + .008) ** 2 - x * x)), q) for q in z], .008, 5, 1)
def pole(m): poles(m); hardware(m); boxes(m); posters(m); lamp_arm(m); power_line(m); telecom(m); coils(m)
def export_parts(category, name, body, info, views, large):
    """GLB with one object per part. views: (degrees around, degrees up, target, distance)."""
    folder = f"{sys_assets()}/{category}/{name}"; os.makedirs(folder, exist_ok=True); counts = []
    for level in ((0,) if FAST else (2, 1, 0)):
        m = Parts(); m.level = level; body(m); m.groups["frame"] = m.parts; root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); obs = []
        for n, p in m.groups.items():
            if p: m.parts = p; o = m.finish(n); o.name = n; o.parent = root; obs.append(o)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs + [root]]; bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{'_lod%d' % level if level else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_image_format="AUTO", export_vertex_color="NONE"); counts.insert(0, sum(map(triangles, obs)))
        if level: [bpy.data.objects.remove(o) for o in obs + [root]]
    v = np.array([tuple(q.co) for o in obs for q in o.data.vertices]); d = v.max(0) - v.min(0); info = dict(name=name, **info, category=category, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=counts[0], **{f"triangles_lod{i}": c for i, c in enumerate(counts) if i}, parts=[o.name for o in obs], material=sorted({x.name for o in obs for x in o.data.materials}))
    json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("PARTS", {o.name: triangles(o) for o in obs}); k = outdoors(large)
    for i, (a, e, target, far) in enumerate(views): photo(k, f"{folder}/preview{'_%d' % i if i else ''}.png", (a, e), target, far)
    print("ASSETS", name, counts, info["size_m"]); save_blend(category, name, body)
