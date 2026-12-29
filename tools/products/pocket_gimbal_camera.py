"""Pocket camera on a three-axis gimbal, of an invented brand: REKALA Saku. Drawn in millimetres; mm() makes metres of them.
Design coordinates as in solid.py: s = to the front, x = to the right as seen from the front, z = up. Small parts are drawn flat: s = to the right, z = up, x = out of the surface, and
one of the frames FRONT, BACK, RIGHT, LEFT, TOP, BOTTOM puts them on their side of the camera.
Nodes: handle > screen, dial, gimbal_pan > gimbal_roll > gimbal_tilt. Every node turns around its own origin: the screen, the dial, and gimbal_roll around the axis to the front, gimbal_pan around the upright one, gimbal_tilt around the one across.
    blender -b -P tools/products/pocket_gimbal_camera.py -- assets          the camera
    blender -b -P tools/products/pocket_gimbal_camera.py -- assets street   the street on its screen, photographed from other assets of this pack"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME, STREET = "pocket_gimbal_camera", os.path.join(HERE, "pocket_gimbal_camera_street.jpg")
# ---------------------------------------------------------------- sizes, in millimetres
RING, SEAT, NECK = 41.4, 42.6, 102.4                     # lower and upper side of the bright ring, top of the neck
SCREEN, HINGE, BEHIND = (0., 78.), (-5., 73.), 16.1       # middle of the screen (x, z), its axis, and the plane behind it. Turned upright it covers the controls
CONTROLS, FLOOR = 53.6, 13.0                             # height of the buttons, and the floor they stand on
EYE = 127.; PAN, ROLL, TILT = (0, 0, 103.), (-17.2, 0, EYE), (0, 0, EYE)
# ---------------------------------------------------------------- the handle
def handle():
    fine = LEVEL[0] < 2; tall = column(); up, down = (0, 0, 1), (0, 0, -1)
    body = within(.0034, within(.0003, tall, half(mm(0, 0, SEAT), down)), half(mm(0, 0, 100.2), up)); body = join(.0010, body, rod(mm(0, 0, 90), mm(0, 0, NECK), .0129, edge=.0005)); holes = [slab(box_(27., 15.4, 5.2), -.0025, .02).to(mm(DEEP, 0, CONTROLS), *FRONT)]
    if fine:
        holes += [slab(slot(8.6, 2.8), -.0011, .01).to(mm(1.7, -WIDE, 53), *LEFT), slab(slot(3.9, 12.9), -.0012, .01).to(mm(1.7, -WIDE, 77), *LEFT), slab(box_(6.2, 18.4, 1.5), -.0011, .01).to(mm(1.7, WIDE, 74.5), *RIGHT)]
        holes += [slab(slot(1.25, 6.2, (x, 0)), -.0016, .01).to(mm(-DEEP, x_, 50.5), *BACK) for x, x_ in ((2.5 * i, 0) for i in range(-2, 3))]
    body = cut(.0004, body, *holes); seam = Field(lambda s, x, z: np.maximum(np.abs(z - .0958) - .00016, -tall(s, x, z) - .00032), tall.lo, tall.hi)  # the lid of the housing begins here
    top = solid_(cut(0, body, seam) if LEVEL[0] == 0 else body, .00042, "anodized_graphite", 60000); out = [top, weave(FOOT + .25, RING - .15)]
    out.append(band(RING, SEAT))
    base, parts = foot(); out.append(base); out.append(on(loft(outline(.7, 5), [(0, FOOT - .4), (0, FOOT + .3)], "plastic_black", top=False), TOP, 0, 0, 0))
    out.append(on(plate(rect(26.8, 15.2, 5.), 0, .0002, "plastic_black", .00005), FRONT, FLOOR, 0, CONTROLS)); out.append(on(plate(pill(9., .75), -.0003, .00012, "led_teal", .00005), FRONT, DEEP, 0, 44.4))
    out += [on(mark(7.2), BACK, -DEEP, 0, 82.5), on(record(), FRONT, FLOOR + .1, 6.9, CONTROLS), on(lathe([(12.0, 0), (12.0, 1.4)], "plastic_black", 64, 0), TOP, 0, 0, NECK - .5)]
    if fine:
        out += [on(grille(8., 5), LEFT, 1.7, -WIDE, 53), on(loft(pill(3.5, 12.5), [(0, -1.1), (0, .35), (.12, .55), (.45, .66)], "button_dark"), LEFT, 1.7, -WIDE, 77)]; out += [on(plate(pill(2., .34, (0, z)), 0, .00018, "print_white", 0), LEFT, 1.7, -WIDE - .62, 77) for z in (-1.1, 0, 1.1)]
        door = [(0, -1.0), (0, -.12), (.12, 0)]; out += [on(loft(rect(5.7, 17.9, 1.25), door, "anodized_graphite"), RIGHT, 1.7, WIDE, 74.5), on(loft(pill(3.4, 1.1), [(0, 0), (.1, .22), (.3, .28)], "anodized_black"), RIGHT, 1.7, WIDE - .02, 68.2), on(card(), RIGHT, 1.7, WIDE, 79.8)]
        out += [on(letters("Saku", 4.2, track=1.04).turn(90, (0, 1, 0)), RIGHT, 1.6, WIDE, 53.4), on(letters("REKALA", 2.9, track=1.32), BACK, -DEEP, 0, 73.4), on(plate(rect(12.6, 7., 1), -.0018, -.00145, "plastic_black", 0), BACK, -DEEP, 0, 50.5)]
        out += parts
    return bag(*out)
def card():
    G = mm([(-1.1, -1.5), (1.1, -1.5), (1.1, 1.5), (-.35, 1.5), (-1.1, .8)]); return plate([G, shrink(G, .00022)], 0, .00016, "print_white", 0)
def record():
    cap = lathe([(4.0, .3), (4.0, 1.95), (3.6, 2.2), (2.2, 2.08), (0, 2.02)], "button_dark", 56, .1); return bag(lathe([(5.5, 0), (5.5, 1.15), (4.9, 1.45), (4.9, .8)], "anodized_black", 56, .1), lathe([(4.9, .8), (4.86, 1.55), (4.18, 1.55), (4.14, .6)], "ring_teal", 56, .08), cap, *([on_flat(lathe([(1.0, 0), (1.0, .16), (0, .16)], "ring_teal", 24, .04), 0, 2.0, 0)] if LEVEL[0] < 2 else []))
def dial():
    """A knurled wheel for the zoom, with a four-way pad for the head inside it."""
    n = 44; t = np.arange(n * 4) * 2 * np.pi / (n * 4); r = np.tile((6.42, 6.42, 6.18, 6.18), n); G = mm(np.c_[r * np.cos(t), r * np.sin(t)]) if LEVEL[0] < 2 else ring2(.00635, 48); wheel = [plate([G, ring2(.0046, 48)], .0003, .0019, "anodized_black", .0001), lathe([(6.1, 1.85), (5.95, 2.15), (5.0, 2.15), (4.6, 1.7), (4.6, .3)], "anodized_graphite", 72, .1)]
    pad = [lathe([(4.35, .3), (4.35, 1.55), (4.05, 1.8), (2.0, 1.45), (1.75, 1.2), (1.75, .6)], "button_dark", 48, .1), lathe([(1.6, .5), (1.6, 1.55), (1.25, 1.78), (0, 1.86)], "button_dark", 32, .1)]
    if LEVEL[0] < 2: pad += [plate(mm([(-.55, -.32), (.55, -.32), (0, .42)]), 0, .00016, "print_white", 0).turn(-9.7, (1, 0, 0)).move(0, .00162, .00302).turn(90 * i, (0, 1, 0)) for i in range(4)]
    return on(bag(*wheel, *pad), FRONT, FLOOR + .1, -6.4, CONTROLS)
# ---------------------------------------------------------------- the screen
GLASS = (48.9, 28.9)
def screen():
    body = loft(rect(50, 30, 4.7), [(2.2, 0), (.8, .45), (.12, 1.3), (0, 1.9), (0, 3.75), (.10, 4.05), (.42, 4.25), (.60, 4.25)] if LEVEL[0] < 2 else [(1.2, 0), (0, 1.5), (0, 4.1), (.5, 4.25)], "anodized_graphite", low=True, top=False)
    front = loft(rect(*GLASS, 4.15), [(0, 4.05), (0, 4.28), (.16, 4.50), (.60, 4.62), (1.2, 4.64)] if LEVEL[0] < 2 else [(0, 4.1), (.3, 4.6)], "saku_screen").uv(lambda P, N: np.stack([P[..., 0] / (GLASS[0] * .001) + .5, P[..., 2] / (GLASS[1] * .001) + .5], -1))
    hinge = lathe([(9.2, -1.0), (9.2, .1), (8.6, .4)], "anodized_black", 56, .1).move(*mm(HINGE[0] - SCREEN[0], 0, HINGE[1] - SCREEN[1])); return on(bag(body, front, hinge), FRONT, BEHIND, *SCREEN)
FOCUS = (.578, .37)  # where the minibus drives in the picture
def interface():
    """What the screen shows: the street in front of the lens, and the signs of the camera around it. 1 unit = 1/1024 of the glass."""
    W, H = 1024, int(1024 * GLASS[1] / GLASS[0]) // 2 * 2; c = labels.Canvas(W, H, "#050607"); K = 2 * labels.SHARP; im = bpy.data.images.load(STREET); w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4)[..., :3]; bpy.data.images.remove(im)
    pw = 964; ph = pw * 9 // 16; x0, y0 = (W - pw) // 2, (H - ph) // 2; x, y = (np.arange(pw * K) + .5) / (pw * K) * w - .5, (np.arange(ph * K) + .5) / (ph * K) * h - .5
    def along(a, t, axis): i = np.clip(np.floor(t).astype(int), 0, a.shape[axis] - 2); f = np.clip(t - i, 0, 1).astype(np.float32); return np.take(a, i, axis) * (1 - f).reshape([-1, 1, 1] if axis == 0 else [1, -1, 1]) + np.take(a, i + 1, axis) * f.reshape([-1, 1, 1] if axis == 0 else [1, -1, 1])
    v = np.linspace(0, 1, ph * K, dtype=np.float32)[:, None, None]; dark = 1 - .60 * np.clip((.20 - v) / .20, 0, 1) - .72 * np.clip((v - .80) / .20, 0, 1) ** .8; c.a[y0 * K:(y0 + ph) * K, x0 * K:(x0 + pw) * K] = along(along(q, y, 0), x, 1) ** 1.18 * dark
    white, teal, font = "#f4f6f5", "#38e0cc", "Inter.woff2"; say = lambda s, x, y, size, col=white, **k: c.text(s, x, y, size, col, .004, font=font, **k); top, low = y0 + ph - 46, y0 + 42
    c.oval(x0 + 38, top, 13, 13, "#ff4a3d"); say("00:12:47", x0 + 148, top, 27); say("86%", x0 + pw - 142, top, 24)
    a = x0 + pw - 96; c.rect(a, top - 16, a + 62, top + 16, white); c.rect(a + 4, top - 12, a + 58, top + 12, "#1b2226"); c.rect(a + 8, top - 8, a + 48, top + 8, teal); c.rect(a + 62, top - 7, a + 68, top + 7, white)
    say("4K", x0 + 48, low, 29); say("50", x0 + 112, low, 29, teal); say("1/100", x0 + pw * .33, low, 22); say("ISO 100", x0 + pw * .50, low, 22); say("5200 K", x0 + pw * .675, low, 22)
    for i, on_ in enumerate((1, 1, 1, 1, 1, 0, 0)): [c.rect(x0 + pw - 138 + 16 * i, low - 14 + 15 * k, x0 + pw - 126 + 16 * i, low - 3 + 15 * k, teal if on_ and (k or i < 4) else "#66706f") for k in (0, 1)]
    X, Y, a, b, t, n = x0 + pw * FOCUS[0], y0 + ph * FOCUS[1], 90, 82, 5, 26  # the camera follows what is in this frame
    for i in (-1, 1): [c.line([(X + i * (a - n), Y + j * b), (X + i * a, Y + j * b), (X + i * a, Y + j * (b - n))], t, white) for j in (-1, 1)]
    z = x0 + pw - 54; [c.oval(z, y0 + ph * .5 + d, r, r, col) for d, r, col in ((58, 5, white), (0, 34, "#101517"), (-58, 5, white))]; say("1x", z, y0 + ph * .5, 24); return c.done()
def picture_material():
    a = interface(); k = pick(1, 1, 2, 4); h, w = a.shape[0] // k * k, a.shape[1] // k * k; a = a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3)) if k > 1 else a
    im = labels.picture("saku_screen", a); m = bpy.data.materials.new("saku_screen"); m.use_nodes = True; b = labels.link_color(m, im, "#ffffff"); b.inputs["Roughness"].default_value = .06; m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .48
# ---------------------------------------------------------------- the gimbal
def pan():
    disc = rod(mm(0, 0, 103), mm(0, 0, 108.4), .0125, edge=.0009); arm = Tube(mm([(-3, 105.7, 9.0, 2.2, 1.6), (-11, 105.8, 8.4, 2.2, 1.6), (-18, 108.0, 7.5, 2.1, 1.6), (-21.4, 113.6, 6.8, 2.0, 1.6), (-21.9, 120, 6.6, 2.0, 1.6), (-21.7, 126, 6.4, 2.0, 1.6)]), 12, end=.0005); f = join(.0022, disc, arm, rod(mm(-25.6, 0, EYE), mm(-17.8, 0, EYE), .0091, edge=.0007))
    if LEVEL[0] < 3: f = cut(.0007, f, slab(bar(mm([(0, 110.6), (0, 114.4)]), .0027), -.04, -.0135, 0, "s"))
    if LEVEL[0] == 0: f = cut(.0001, f, rod(mm(0, 0, 108.15), mm(0, 0, 111), .0106, hollow=.0101))
    out = [solid_(f, .0004, "anodized_black", 26000), on(lathe([(12.4, -.36), (12.6, -.24), (12.6, .24), (12.4, .36)], "steel_bright", 80, .05), TOP, 0, 0, 105.7), on(lathe([(6., -1.2), (6., 1.2)], "plastic_black", 40, 0), FRONT, -17.5, 0, EYE)]
    out += [on(lathe([(8.1, -.3), (8.1, .25), (7.6, .6), (7.25, .6), (7.1, .3)], "steel_bright", 64, .06), BACK, -25.6, 0, EYE), on(lathe([(7.1, .2), (6.9, .45), (3.4, .45), (3.2, .25), (0, .25)], "anodized_graphite", 64, .08), BACK, -25.6, 0, EYE)]
    if LEVEL[0] < 2: out += [hose(mm([(-14, 0, 106.4), (-19.3, 0, 109.3), (-20.9, 0, 114), (-21, 0, 119)]), .00105, "cable_black", 14)] + [screw(mm(-25.95, 5.1 * math.sin(t), EYE + 5.1 * math.cos(t)), (-1, 0, 0), .0019, .0004, "steel_bright", .5, .7, "dome", 18) for t in np.arange(3) * 2.0944]
    return bag(*out)
def roll():
    P_ = mm([(-1, -15.6, 6.4, 1.35, 1.1), (8.6, -15.6, 6.4, 1.35, 1.1), (14.0, -13.6, 6.5, 1.45, 1.1), (16.6, -8.4, 6.8, 1.6, 1.1), (16.9, -1, 7.2, 1.7, 1.1)]); arm = Tube(P_, 12, end=.0005).to((0, 0, EYE * .001), (0, 1, 0), (0, 0, 1), (1, 0, 0)); f = join(.0018, arm, rod(mm(-17.2, 0, EYE), mm(-14.6, 0, EYE), .0086, edge=.0005), rod(mm(0, 13.5, EYE), mm(0, 19.4, EYE), .0094, edge=.0008))
    if LEVEL[0] < 2: f = cut(.0005, f, slab(bar(mm([(-10.6, EYE), (-9.6, EYE)]), .0022), .012, .02))
    out = [solid_(f, .0004, "anodized_black", 22000), on(lathe([(8.5, -.3), (8.5, .3), (8.0, .65), (7.6, .65), (7.4, .3)], "steel_bright", 64, .06), RIGHT, 0, 19.4, EYE), on(lathe([(7.4, .2), (7.2, .5), (0, .5)], "anodized_graphite", 64, .08), RIGHT, 0, 19.4, EYE)]
    out.append(on(lathe([(6.4, -.6), (6.4, .6)], "plastic_black", 40, 0), RIGHT, 0, 13.1, EYE))
    out.append(on(mark(6.6), RIGHT, 0, 19.88, EYE))
    return bag(*out)
def tilt():
    r = 12.4; c = r * .586; G = mm([(r, r - c), (r - c, r), (c - r, r), (-r, r - c), (-r, c - r), (c - r, -r), (r - c, -r), (r, c - r)]); G[:, 1] += EYE * .001; fine = LEVEL[0] < 2; drum = slab(poly(G, .0062), -.0134, .0126, .0024); f = join(.0016, drum, rod(mm(3, 0, EYE), mm(14.2, 0, EYE), .0107, edge=.0008)); holes = [rod(mm(8.2, 0, EYE), mm(20, 0, EYE), .0094)]
    k = math.sqrt(.5); slope_ = ((0, -1, 0), (-k, 0, k), (k, 0, k)); vents = (-r * k, -.4, EYE + r * k)  # warm air leaves through the slanted side at the back
    if fine: holes += [slab(slot(14., .95, (0, 1.85 * i)), -.0022, .01).to(mm(*vents), *slope_) for i in (-1, 0, 1)]
    f = cut(.0004, f, *holes); seam = Field(lambda s, x, z: np.maximum(np.abs(s + .0031) - .00015, -drum(s, x, z) - .0003), drum.lo, drum.hi)  # front and back shell meet here
    out = [solid_(cut(0, f, seam) if LEVEL[0] == 0 else f, .0004, "anodized_graphite", 40000), on(lens(), FRONT, 0, 0, EYE), on(lathe([(8.0, -.3), (8.0, .18), (7.7, .38), (0, .38)], "anodized_black", 64, .08), LEFT, 0, -13.4, EYE)]
    if fine:
        out += [plate(rect(14.6, 5.2, 1), -.0024, -.00205, "plastic_black", 0).to(mm(*vents), *slope_), on(letters("REKALA", 1.75, track=1.25), LEFT, 0, -13.78, EYE)]
    return bag(*out)
def lens():
    """Bright ring, clear window, black funnel with the name of the lens, and the front element with its coating: violet outside, blue inside, black in the middle."""
    ring_ = lathe([(10.35, 14.0), (10.35, 14.45), (10.0, 14.75), (9.65, 14.75), (9.3, 14.4), (9.3, 13.2)], "steel_bright", 96, .08); glass = lathe([(9.32, 14.0), (9.0, 14.22), (6., 14.38), (3., 14.46), (0, 14.48)], "glass_window", 72, 0); steps = [(9.4, 13.2), (9.2, 12.9), (6.7, 12.7)]
    steps += [q for i in range(4) for q in ((6.55 - .42 * i, 12.6 - .62 * i), (6.45 - .42 * i, 12.05 - .62 * i))] if LEVEL[0] < 2 else []; funnel = lathe(steps + [(4.75, 10.0)], "plastic_black", 72, .04); R, top = 9.5, 11.35; rings = np.interp(np.linspace(0, 4, pick(17, 9, 5, 5)), range(5), (4.75, 3.95, 2.5, 1.35, 0)); dome = lathe([(r, top - (R - math.sqrt(R * R - r * r))) for r in rings], "coated_glass", 64, 0); far = lambda P: np.hypot(P[:, 0], P[:, 2]) * 1000
    out = [ring_, glass, funnel, dome.paint("coated_glass_violet", lambda P: (far(P) < 3.93) & (far(P) > 2.5)).paint("coated_glass_blue", lambda P: (far(P) < 2.49) & (far(P) > 1.35))]
    if LEVEL[0] < 2: out.append(letters("REKALA SAKU     20 mm  1:2.0     1-INCH", .95, around=7.9, track=1.15).move(0, .01281, 0))
    return bag(*out)
# ---------------------------------------------------------------- everything together
def build(): return [("handle", None, handle(), (0, 0, 0)), ("screen", "handle", screen(), (BEHIND, *HINGE)), ("dial", "handle", dial(), (FLOOR, -6.4, CONTROLS)), ("gimbal_pan", "handle", pan(), PAN), ("gimbal_roll", "gimbal_pan", roll(), ROLL), ("gimbal_tilt", "gimbal_roll", tilt(), TILT)]
VIEWS_ = ((-28, 13), (34, 10), (155, 20), (0, 5))
def street(size=(1920, 1080)):
    """The picture on the screen: a village street in the late afternoon, put together from other assets of the pack and photographed with the lens of this camera."""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "hero")); import large, random
    from scenery import outdoors
    clear_scene(); A = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets"); rng = random.Random(5); kept = {}
    def put(asset, x, y, turn=0., size=1., z=0.):
        """An asset at x, y; the next ones share its shape."""
        if asset not in kept: old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{A}/{asset}/{asset.split('/')[1]}.glb"); new = [o for o in bpy.data.objects if o not in old]; large.coloured([o for o in new if o.type == "MESH"]); bpy.context.view_layer.update(); kept[asset] = [(o.data, o.matrix_world.copy()) for o in new if o.type == "MESH"]; [bpy.data.objects.remove(o) for o in new]; [im.scale(*(max(1, int(x * 1024 / max(im.size))) for x in im.size)) for im in bpy.data.images if max(im.size) > 1024]  # enough for a picture this small, and it fits into the memory of a small server
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(size, 4)
        for d, w in kept[asset]: o = bpy.data.objects.new(asset, d); o.matrix_world = M @ w; bpy.context.scene.collection.objects.link(o)
    for i in range(9): put("street/country_road", 0, i * 8 + 2)
    put("vehicles/angkot", .98, 13.2, 3); put("vehicles/becak", -2.75, 9.4, 34); put("buildings/warung", -6.6, 14.5, 62); put("buildings/kampung_house", 10.2, 24, -72); put("buildings/kampung_house", -11.6, 31, 80); put("market/market_umbrella", -4.6, 8.4, 20); put("market/wooden_crate", -4.5, 7.6, 12); put("buildings/shophouse", 9.6, 43, -90); put("buildings/kampung_house", -9.8, 50, 84); put("buildings/kampung_house", 3.5, 88, 0); put("buildings/warung", 7.4, 57, -80)
    for x, y, s in ((-5.6, 22, 1.), (6.0, 16.6, .9), (-8.8, 24, 1.1), (7.2, 33, 1.05), (-6.4, 40, 1.), (6.3, 50, 1.1), (-7.2, 54, .95), (13.5, 31, 1.15), (-15, 40, 1.2), (4.9, 62, 1.), (-3.5, 80, 1.1), (-9, 84, 1.), (9.5, 80, 1.2), (-14, 70, 1.1), (15, 70, 1.)): put("nature/coconut_palm", x, y, rng.uniform(0, 360), s)
    for x, y in ((-5.0, 18.2), (5.2, 20.4), (5.4, 27.5), (-5.9, 34), (-7.4, 44), (-2, 82), (8.4, 66)): put("nature/banana_plant", x, y, rng.uniform(0, 360), rng.uniform(.8, 1.1))
    put("street/utility_pole", 4.7, 30, 90); old = set(bpy.data.materials); put("nature/volcano", 20, 3300, 20, 1.15, -40)
    for m in set(bpy.data.materials) - old:  # the air in front of the mountain
        N = m.node_tree; out = next(x for x in N.nodes if x.type == "OUTPUT_MATERIAL"); mix_, air = N.nodes.new("ShaderNodeMixShader"), N.nodes.new("ShaderNodeEmission"); mix_.inputs[0].default_value = .52; air.inputs[0].default_value = (.36, .50, .68, 1); N.links.new(out.inputs[0].links[0].from_socket, mix_.inputs[1]); N.links.new(air.outputs[0], mix_.inputs[2]); N.links.new(mix_.outputs[0], out.inputs[0])
    print("STREET stands", len(bpy.data.objects), flush=True); k = outdoors(60, size); sc = bpy.context.scene; sc.cycles.samples = int(os.environ.get("S", 128)); sc.render.resolution_x, sc.render.resolution_y = size; sun = bpy.data.objects["_sun"]; sun.rotation_euler = (math.radians(60), 0, math.radians(-38)); sun.data.color = (1, .83, .62); sun.data.energy = 5
    f = bpy.data.objects["_floor"]; f.location.z = -.12; N = f.data.materials[0].node_tree; n, c, at = N.nodes.new("ShaderNodeTexNoise"), N.nodes.new("ShaderNodeValToRGB"), N.nodes.new("ShaderNodeNewGeometry"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = .9, 12, .72; c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = .36, .66; c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (.035, .060, .012, 1), (.17, .16, .055, 1); N.links.new(at.outputs["Position"], n.inputs["Vector"]); N.links.new(n.outputs[0], c.inputs[0]); N.links.new(c.outputs[0], N.nodes["Principled BSDF"].inputs["Base Color"])
    sky = next(x for x in sc.world.node_tree.nodes if x.type == "VALTORGB").color_ramp; sky.elements[0].color, sky.elements[1].color = (.88, .80, .66, 1), (.13, .33, .70, 1); sky.elements[1].position = .75
    k.location = (-.35, .4, 1.55); k.rotation_euler = (math.radians(91.5), 0, math.radians(-1.5)); k.data.lens = 30; k.data.clip_start, k.data.clip_end = .05, 9000; sc.view_settings.exposure = .45
    r = sc.render; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 88; r.filepath = STREET; bpy.ops.render.render(write_still=True); print("STREET", os.path.getsize(STREET))
if __name__ == "__main__": street() if sys.argv[-1] == "street" else release(NAME, "Pocket gimbal camera", "three-axis gimbal, turning screen, woven grip", build, VIEWS_, picture_material)
