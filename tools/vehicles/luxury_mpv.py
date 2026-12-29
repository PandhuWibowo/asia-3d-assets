"""Luxury MPV: a large passenger van with a wide grille and sliding doors. Original shape, unbranded."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from car import *; from exporter import *
clear_scene(); OUT = sys.argv[sys.argv.index("--") + 1]; SF, SR, R = 1.53, -1.47, .37
G = lambda x, m, w: np.exp(-((x - m) / w) ** 2)
def bump(s, z):
    d = G(z, .985, .035) * .014 - G(z, .905, .06) * .012 + G(z, .60, .13) * .010 - G(z, .40, .07) * .014
    for c in (SF, SR): r = math.hypot(s - c, z - R); d += .020 * G(r, .435, .055)
    return d
I = [(.19, 2.30, -2.38, .82, .60, 2.6, .30, 3.2), (.23, 2.41, -2.44, .875, .62, 2.6, .32, 3.4), (.34, 2.455, -2.465, .898, .64, 2.7, .33, 3.6), (.55, 2.47, -2.475, .908, .66, 2.8, .33, 3.8), (.78, 2.462, -2.475, .912, .68, 2.8, .32, 4), (.93, 2.425, -2.465, .910, .70, 2.7, .31, 4), (1.01, 2.34, -2.460, .905, .74, 2.6, .30, 4), (1.055, 2.18, -2.457, .900, .74, 2.6, .30, 4), (1.09, 1.99, -2.453, .895, .66, 2.7, .30, 4), (1.13, 1.83, -2.45, .888, .60, 2.8, .30, 4), (1.22, 1.68, -2.44, .872, .60, 2.8, .30, 4), (1.40, 1.44, -2.42, .838, .62, 2.8, .30, 3.8), (1.60, 1.17, -2.385, .794, .64, 2.7, .30, 3.6), (1.73, .96, -2.35, .758, .64, 2.6, .32, 3.3), (1.81, .74, -2.30, .720, .64, 2.5, .36, 3), (1.865, .42, -2.20, .655, .60, 2.4, .42, 2.8), (1.90, .02, -2.03, .54, .55, 2.3, .5, 2.6), (1.918, -.35, -1.80, .36, .5, 2.2, .5, 2.4), (1.924, -.70, -1.5, .15, .35, 2, .35, 2)]
I = [q for i, q in enumerate(curve_part(I, False, 8)) if i % 2 == 0 or q[0] < .84]  # finer where the wheel arches flare out
b = skin(body_main("bodywork", I, bump, fine=1, more=((0, .30), (.66, 1))), .028); O = []; K = []
# --- Wheel arches: the lining ends 14 mm inside the bodywork, wherever that is, and leaves an even lip of paint ---
smooth = bpy.data.objects[b["origin"]].data; smooth = BVHTree.FromPolygons([v.co for v in smooth.vertices], [tuple(p.vertices) for p in smooth.polygons])
def lining(s, z, m): hit = smooth.ray_cast(P(s, m * 1.5, z), Vector((-m, 0, 0)))[0]; return min(abs(hit.x) if hit else .9, .93) - .014
for c in (SF, SR):
    for m in (1, -1): punch(b, prism([(c + math.cos(t) * .412, max(R + math.sin(t) * .412, -.1)) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], "x", *((.50, 1.2) if m > 0 else (-1.2, -.50))))
    bm = bmesh.new()
    for m in (1, -1):
        q = [[bm.verts.new(P(c + math.cos(t) * .4105, m * (x or lining(c + math.cos(t) * .4105, R + math.sin(t) * .4105, m)), R + math.sin(t) * .4105)) for t in np.linspace(-.42, math.pi + .42, 64)] for x in (.55, None)]
        for j in range(63): bm.faces.new((q[0][j], q[0][j + 1], q[1][j + 1], q[1][j]))
        bm.faces.new(q[0])
    O.append(obj_part("wheel_well", bm, "plastic"))
# --- Windows ---
front = extract(b, "glass_front", [(0, 1.735), (.40, 1.72), (.60, 1.685), (.665, 1.62), (.775, 1.25), (.79, 1.155), (.70, 1.135), (.40, 1.120), (0, 1.115), (-.40, 1.120), (-.70, 1.135), (-.79, 1.155), (-.775, 1.25), (-.665, 1.62), (-.60, 1.685), (-.40, 1.72)], "s", .2, 2.2, "glass", .003, sharp=(5, 11))
ribbon = extract(b, "glass_side", [(1.40, 1.16), (1.22, 1.36), (.98, 1.60), (.80, 1.70), (.40, 1.745), (-.60, 1.755), (-1.60, 1.735), (-2.02, 1.695), (-2.13, 1.62), (-2.08, 1.40), (-1.96, 1.235), (-1.60, 1.185), (-.60, 1.160), (.60, 1.140)], "x", .3, 1.2, "glass_dark", .003, mirror=True, sharp=(0, 8, 10))
for s0, s1, w in ((1.02, .93, .045), (-.10, -.12, .055), (-1.30, -1.36, .05)): O.append(extract(ribbon, "pillar", [(s0 + w, 1.05), (s1 + w, 1.85), (s1 - w, 1.85), (s0 - w, 1.05)], "x", .3, 1.2, "plastic_smooth", .0015, mirror=True, rough=True))
rear_window = extract(b, "glass_rear", [(0, 1.70), (.52, 1.685), (.64, 1.62), (.70, 1.27), (.62, 1.20), (0, 1.185), (-.62, 1.20), (-.70, 1.27), (-.64, 1.62), (-.52, 1.685)], "s", -2.9, -1.9, "glass_dark", .003)
O += [front, ribbon, rear_window, extract(b, "window_trim", [(1.46, 1.128), (1.44, 1.146), (.60, 1.126), (-.60, 1.146), (-1.60, 1.171), (-1.99, 1.222), (-2.15, 1.42), (-2.18, 1.42), (-2.01, 1.205), (-1.60, 1.150), (-.60, 1.127), (.60, 1.107)], "x", .3, 1.2, "chrome", .001, mirror=True, sharp=(0, 1, 6, 7))]
# --- Front: large grille, slim lamps, bumper ---
grille = extract(b, "grille", [(0, .945), (.42, .945), (.56, .925), (.60, .86), (.53, .62), (.44, .42), (.34, .375), (0, .365), (-.34, .375), (-.44, .42), (-.53, .62), (-.60, .86), (-.56, .925), (-.42, .945)], "s", 1.6, 2.8, "plastic_smooth", .002, sharp=(3, 11))
grille_cells = []
for i in range(13):
    z = .405 + i * .0415; w = .37 + .19 * ((z - .40) / .5)
    for j in range(-6, 7):
        x = (j + (.5 if i % 2 else 0)) * .092
        if abs(x) + .038 < w: grille_cells.append([(x - .040, z), (x - .032, z + .024), (x + .032, z + .024), (x + .040, z), (x + .032, z + .007), (x - .032, z + .007)])
slat = extract_many(grille, "grille_slat", grille_cells, "s", 1.6, 2.8, "chrome"); slat.data.transform(Matrix.Translation(P(.010, 0, 0)))
O += [grille, slat, extract(b, "grille_frame", [(0, .972), (.44, .972), (.60, .945), (.635, .865), (.56, .61), (.47, .39), (.36, .347), (0, .337), (-.36, .347), (-.47, .39), (-.56, .61), (-.635, .865), (-.60, .945), (-.44, .972)], "s", 1.6, 2.8, "chrome", .001, sharp=(3, 11))]
lamp = extract(b, "headlight", [(.655, .958), (.78, .965), (.99, .985), (.99, .905), (.80, .865), (.650, .850)], "s", 1.55, 2.8, "screen", .002, mirror=True, sharp=(0, 1, 2, 3, 4, 5)); O += [lamp, extract(lamp, "drl", [(.66, .950), (.78, .957), (.99, .977), (.99, .964), (.78, .943), (.66, .936)], "s", 1.5, 2.8, "led", .0005, mirror=True, rough=True), extract(lamp, "turn_signal", [(.665, .872), (.80, .883), (.99, .920), (.99, .912), (.80, .873), (.665, .862)], "s", 1.5, 2.8, "orange", .0005, mirror=True, rough=True)]
for s, x, way in ((2.2785, .70, (.73, .53, .43)), (2.2184, .765, (.62, .69, .38)), (2.1348, .825, (.48, .83, .29))): O += [revolve("lamp_ring", [(.0215, .0005), (.0205, .0045), (.0175, .0050), (.0165, -.004)], (s, x, .912), way, "chrome", 32, mirror=True), revolve("lamp_eye", [(0, .0050), (.007, .0043), (.013, .0018), (.0168, -.003), (.0168, -.02)], (s, x, .912), way, "led", 32, mirror=True)]
O += [extract(b, "bumper_opening", [(.62, .52), (.70, .60), (.80, .62), (.79, .43), (.66, .36), (.56, .36)], "s", 1.5, 2.8, "plastic", .002, mirror=True, sharp=(2, 3)), extract(b, "bumper_lip", [(-1, .275), (1, .275), (1, .15), (-1, .15)], "s", 1.98, 2.9, "plastic", .002, rough=True)]
O.append(extract(b, "bumper_trim", [(.555, .345), (.68, .345), (.83, .42), (.83, .405), (.69, .328), (.55, .328)], "s", 1.5, 2.8, "chrome", .001, mirror=True, rough=True))
# --- Rear ---
brake = extract(b, "taillight", [(.0, 1.115), (.55, 1.125), (.70, 1.17), (.74, 1.44), (.92, 1.44), (.95, 1.08), (.80, .93), (.62, .98), (.52, 1.045), (.0, 1.050), (-.52, 1.045), (-.62, .98), (-.80, .93), (-.95, 1.08), (-.92, 1.44), (-.74, 1.44), (-.70, 1.17), (-.55, 1.125)], "s", -2.9, -2.235, "red", .002, rough=True); O += [brake, extract(brake, "brake_strip", [(.0, 1.093), (.56, 1.102), (.735, 1.16), (.775, 1.41), (.80, 1.41), (.765, 1.14), (.57, 1.078), (0, 1.069), (-.57, 1.078), (-.765, 1.14), (-.80, 1.41), (-.775, 1.41), (-.735, 1.16), (-.56, 1.102)], "s", -2.9, -2.2, "brake_light_on", .0005, rough=True)]
O += [extract(b, "trim_rear", [(-.50, 1.042), (.50, 1.042), (.50, 1.012), (-.50, 1.012)], "s", -2.9, -2.1, "chrome", .001, rough=True), extract(b, "bumper_lower", [(-1, .40), (1, .40), (1, .1), (-1, .1)], "s", -2.9, -2.06, "plastic", .002, rough=True), box("reflector_plate", (-2.452, .66, .47), (.02, .20, .03), "red", .005, mirror=True)]
groove(b, [(-.76, 1.80), (-.80, 1.45), (-.70, .97), (-.72, .60), (-.60, .52), (.60, .52), (.72, .60), (.70, .97), (.80, 1.45), (.76, 1.80)], "s", .006, .03, -2.9, -2.1)
# --- Door and bonnet seams ---
groove(b, [(1.42, 1.14), (1.20, 1.00), (1.12, .80), (1.075, .45), (1.055, .33), (.975, .275), (-.08, .275), (-.10, .40), (-.10, 1.17)], "x", .006, .03, .5, 1.2, mirror=True); groove(b, [(-.10, .275), (-.95, .275), (-1.03, .45), (-1.12, .76), (-1.33, .92), (-1.34, 1.19)], "x", .006, .03, .5, 1.2, mirror=True); groove(b, [(-1.34, 1.055), (-2.10, 1.068)], "x", .010, .03, .5, 1.2, mirror=True)
groove(b, [(1.70, .82), (1.95, .79), (2.10, .655), (2.42, .62)], "z", .006, .03, .955, 1.3); groove(b, [(1.70, -.82), (1.95, -.79), (2.10, -.655), (2.42, -.62)], "z", .006, .03, .955, 1.3)
O.append(extract(b, "fuel_cap", [(-1.70, .98), (-1.86, .985), (-1.87, .85), (-1.71, .845)], "x", .5, 1.2, "paint", .004, mirror=False))
O.append(extract(b, "trim_lower", [(1.06, .262), (-1.02, .262), (-1.02, .236), (1.06, .236)], "x", .3, 1.2, "chrome", .001, mirror=True, rough=True)); O.append(extract(b, "threshold", [(1.10, .234), (-1.05, .234), (-1.05, .10), (1.10, .10)], "x", .3, 1.2, "plastic", .001, mirror=True, rough=True))
# --- Door handles, mirrors, wipers, antenna, plates ---
for s in (.06, -.27): O += [panel("handle", [(s + .095, 1.005, .010), (s + .02, 1.012, .015), (s - .095, 1.005, .010), (s - .095, .985, .010), (s + .02, .980, .015), (s + .095, .985, .010)], "chrome", cx=.922, mirror=True, border=.4, r=.012, res=.009)]
sp = panel("side_mirror", [(-.10, 0, .055), (-.115, .06, .06), (-.09, .125, .055), (.02, .145, .055), (.105, .12, .05), (.12, .05, .05), (.09, .0, .05), (0, -.015, .055)], "paint", border=.35, r=.05, res=.012); cm = panel("mirror", [(-.085, .012, .001), (-.095, .06, .001), (-.075, .11, .001), (.02, .125, .001), (.088, .10, .001), (.098, .05, .001), (.07, .012, .001)], "mirror", border=.8, r=.004, res=.02)
for m in (1, -1):
    for k, ob in ((0, sp), (-.054, cm)): c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Translation(P(1.17 + k, 1.0 * m, 1.135)) @ Matrix.Rotation(math.radians(-90 + 8 * m), 4, "Z")); O.append(c)
bpy.data.objects.remove(sp); bpy.data.objects.remove(cm); O.append(tube("mirror_stalk", [(1.17, .87, 1.125), (1.17, .95, 1.145), (1.17, .97, 1.17)], [.035, .024, .022], "plastic_smooth", 12, mirror=True, flatten_z=.6))
O += [tube("wiper", [(1.835, .62, 1.137), (1.86, .30, 1.142), (1.865, -.08, 1.14)], .008, "plastic", 6), tube("wiper2", [(1.865, -.12, 1.142), (1.845, -.45, 1.142), (1.79, -.68, 1.15)], .008, "plastic", 6), panel("roof_fin", [(-1.72, 1.905, .022), (-1.82, 1.955, .012), (-1.90, 1.965, .007), (-1.91, 1.885, .024)], "paint", border=.5, r=.02, res=.01), panel("spoiler", [(-2.16, 1.865, .56), (-2.40, 1.845, .57), (-2.44, 1.825, .57), (-2.40, 1.81, .57), (-2.24, 1.80, .57)], "paint", border=.93, r=.03, res=.02), extract(b, "glass_roof", [(.25, .42), (-.55, .42), (-.55, -.42), (.25, -.42)], "z", 1.8, 2.1, "glass_dark", .003, rough=True)]
O += [plate("plate_front", 2.497, .46, 0, .40, .125, front=True), plate("plate_rear", -2.492, .80, 0, .40, .125)]
# --- Cabin ---
K += [box("floor", (-.45, 0, .40), (3.6, 1.62, .06), "fabric", .02), panel("dashboard", [(1.62, 1.09, .76), (1.25, 1.12, .76), (1.02, 1.05, .74), (1.00, .85, .70), (1.12, .62, .66), (1.55, .60, .60), (1.66, .85, .70)], "plastic", border=.92, r=.05, res=.03), box("center_screen", (1.035, 0, 1.06), (.02, .30, .17), "screen", .01, (0, 14, 0)), panel("console", [(1.10, .82, .11), (.70, .74, .12), (.30, .72, .12), (.28, .45, .12), (1.10, .45, .12)], "plastic_smooth", border=.85, r=.03, res=.03)]
for s, w in ((.42, .27), (-.62, .30), (-1.52, .27)): K += [panel("mount", [(s + .30, .80, w), (s + .27, .87, w), (s, .84, w), (s - .18, .85, w), (s - .20, .62, w), (s + .22, .60, w)], "seat_leather", cx=.42, mirror=True, border=.7, r=.06, res=.03), panel("backrest", [(s - .08, .82, w), (s - .16, 1.12, w * .98), (s - .26, 1.40, w * .8), (s - .34, 1.42, w * .78), (s - .33, 1.12, w * .95), (s - .24, .78, w)], "seat_leather", cx=.42, mirror=True, border=.65, r=.06, res=.03), panel("headrest", [(s - .24, 1.44, .14), (s - .26, 1.60, .13), (s - .34, 1.61, .13), (s - .35, 1.44, .14)], "seat_leather", cx=.42, mirror=True, border=.6, r=.04, res=.025)]
K += [revolve("steering_wheel", [(.185 + .014 * math.cos(t), .014 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], (.86, -.42, 1.06), (-1, 0, .42), "plastic_smooth", 40, cover_lid=True), tube("steering_column", [(1.10, -.42, .95), (.87, -.42, 1.055)], .035, "plastic", 12), tube("steering_spoke", [(.86, -.60, 1.06), (.875, -.42, 1.05), (.86, -.24, 1.06)], .02, "plastic_smooth", 8)]
# The floor and the seats of the last row make room for the wheel wells.
for o in K:
    q = np.array([o.matrix_world @ v.co for v in o.data.vertices]); lo, hi = q.min(0), q.max(0)
    for c in (SF, SR):
        for m in (1, -1):
            if max(m * lo[0], m * hi[0]) > .545 and lo[1] < -c + .413 and hi[1] > -c - .413 and lo[2] < R + .413: punch(o, prism([(c + math.cos(t) * .4125, R + math.sin(t) * .4125) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], "x", *((.547, 1.2) if m > 0 else (-1.2, -.547))))
O.append(box("underbody", (0, 0, .235), (4.3, 1.30, .07), "plastic", .02))
rod = [put(wheel(n, R, .235, .258, n=10, mat="steel", brake_disc=.18, seg=96), s, 0, R) for n, s in (("wheel_left_front", SF), ("wheel_left_rear", SR))]
for o in list(rod):
    x = o.copy(); x.data = o.data.copy(); x.name = x.data.name = o.name.replace("left", "right"); bpy.context.scene.collection.objects.link(x); x.location.x = -.775; rod.append(x)
    # The outside of a wheel looks to the left. On the right it is turned round, so that the brake discs are behind the spokes on both sides.
    x.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.location.x = .775
bodywork = merge_parts("bodywork", [b] + O); export_asset(f"{OUT}/vehicles/luxury_mpv", "luxury_mpv", [bodywork, merge_parts("cabin", K)] + rod, dict(title="Luxury MPV", category="vehicles", style="premium passenger van, unbranded"), color={"paint": "#e9e7e2"}, photo_=((36, 10), (90, 4), (0, 6), (212, 12)))
