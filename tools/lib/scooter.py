"""Parts shared by all scooters: engine and CVT, exhaust, shock absorbers, and the steering group."""
from wheel import *
def arc(R, a0, a1, w, n=26, SF=.67):
    """Fender that follows the tire, with a curved cross-section."""
    q = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); e = min(1, .55 + 3 * min(i, n - i) / n); b = []
        for j in range(13): u = -1 + j / 6; ww = w * e; rr = R + .030 - .042 * abs(u) ** 3.2 * (.7 + .3 * e); b.append((SF + math.cos(a) * rr, u * ww, R + math.sin(a) * rr))
        q.append(b)
    return q
def scooter_engine():
    # --- Frame, engine, CVT, exhaust ---
    engine = [panel("cvt", [(-.10, .33, .045), (-.16, .39, .05), (-.30, .385, .05), (-.52, .34, .048), (-.70, .335, .045), (-.765, .27, .045), (-.71, .195, .045), (-.55, .20, .05), (-.30, .205, .05), (-.14, .235, .05)], "engine", cx=.135, border=.6, r=.022), panel("cvt_cover", [(-.12, .325, .012), (-.17, .372, .012), (-.30, .365, .012), (-.52, .32, .012), (-.68, .315, .012), (-.735, .265, .012), (-.69, .215, .012), (-.54, .22, .012), (-.30, .225, .012), (-.155, .25, .012)], "steel_dark", cx=.187, border=.3, r=.014),
             panel("engine_case", [(.06, .33, .10), (-.02, .42, .10), (-.22, .43, .11), (-.40, .36, .10), (-.42, .24, .09), (-.25, .17, .10), (-.02, .19, .10)], "engine", border=.7, r=.03), panel("air_filter", [(-.36, .47, .05), (-.60, .47, .05), (-.68, .42, .045), (-.62, .36, .045), (-.40, .38, .05)], "plastic", cx=.13, border=.6, r=.03)]
    for i in range(7): engine.append(box("fin", (-.22 - i * .045, .199, .30 - i * .006), (.006, .006, .10 - i * .006), "steel_dark", .002, (0, 12, 0)))
    for s, z in ((-.13, .30), (-.24, .372), (-.24, .222), (-.45, .335), (-.45, .215), (-.66, .312), (-.70, .23)): engine.append(revolve("bolt", [(.0065, 0), (.0065, .006), (.004, .008), (0, .008)], (s, .182, z), mat="steel", seg=6))
    K0, K1 = np.array((-.34, -.165, .245)), np.array((-.93, -.185, .40)); ka = K1 - K0; kl = np.linalg.norm(ka); ka /= kl
    engine += [revolve("exhaust", [(.0, 0), (.028, 0), (.040, .03), (.053, .10), (.056, .30), (.054, kl - .06), (.046, kl - .02), (.036, kl), (.024, kl), (.024, kl - .05), (0, kl - .05)], tuple(K0), tuple(ka), "steel_dark", 40), tube("exhaust_neck", [(-.02, -.05, .20), (-.12, -.12, .165), (-.26, -.155, .20), tuple(K0 + ka * .02)], .019, "steel", 14)]
    u0, u1 = K0 + ka * .16, K0 + ka * .50; engine.append(panel("exhaust_guard", [(u0[0], u0[2] + .045, .005), (u1[0], u1[2] + .05, .005), (u1[0] - .03, u1[2] + .01, .005), (u1[0], u1[2] - .035, .005), (u0[0], u0[2] - .035, .005), (u0[0] + .03, u0[2], .005)], "grey", cx=lambda s, z: -(.182 + .058 - 6 * (z - (K0[2] + (s - K0[0]) * ka[2] / ka[0])) ** 2 - .008) + .0, border=.7, r=.01))
    engine += [spring("shock_absorber", (-.655, .148, .30), (-.50, .148, .60)), spring("shock_absorber_right", (-.655, -.128, .30), (-.50, -.128, .60)), tube("arm_part", [(-.36, -.11, .30), (-.55, -.12, .27), (-.69, -.105, .256)], [.03, .024, .024], "steel_dark", 12), tube("frame_part", [(.45, 0, .72), (.36, 0, .40), (.26, .07, .24), (-.05, .09, .22), (-.18, .10, .40), (-.45, .10, .60), (-.76, .07, .76)], .016, "steel_dark", 10, mirror=True), box("kickstand", (.0, .13, .115), (.018, .018, .24), "steel_dark", .004, (-30, 42, 0))]
    return engine
def scooter_steering(SF, RF, fender=(46, 172, .080), caliper="gold"):
    # --- Steering group: turns on its own ---
    steering_group = []; A0 = np.array((SF, .092, RF)); rake = np.array((-.47, 0, 1)); steering_group += [tube("fork", [tuple(A0), tuple(A0 + rake * .20)], .021, "steel_dark", 18, mirror=True), tube("fork_axle", [tuple(A0 + rake * .18), tuple(A0 + rake * .42)], .0155, "chrome", 16, mirror=True), tube("triangles_bottom", [(SF - .175, -.10, RF + .385), (SF - .175, .10, RF + .385)], .022, "steel_dark", 12), tube("wheel_axle", [(SF, -.115, RF), (SF, .115, RF)], .009, "steel", 10), tube("steering_stem", [(.485, 0, .62), (.385, 0, .985)], .017, "steel_dark", 12)]
    steering_group += [sheet("fender_front", arc(RF, *fender, SF=SF), "paint", .004), tube("fender_mount", [(.665, .092, .33), (.60, .085, .47)], .013, "plastic", 8, mirror=True)]
    steering_group += [tube("handlebar", [(.385, 0, .985), (.392, .09, 1.02), (.375, .20, 1.045), (.33, .335, 1.03)], .0115, "steel_dark", 12, mirror=True), tube("grip", [(.356, .262, 1.04), (.322, .368, 1.026)], .0168, "rubber", 18, mirror=True), revolve("bar_end", [(0, .03), (.012, .03), (.0175, .022), (.0175, 0)], (.320, .369, 1.026), (-.32, 1, -.12), "steel", 20, mirror=True),
            panel("headlight_shell", [(.47, .985, .07), (.475, 1.03, .10), (.43, 1.075, .12), (.36, 1.085, .11), (.325, 1.03, .11), (.36, .965, .07)], "plastic", border=.45, r=.035), box("speedometer", (.375, 0, 1.092), (.085, .165, .02), "plastic_smooth", .009, (0, 32, 0)), box("speedometer_screen", (.3735, 0, 1.103), (.062, .13, .004), "screen", .0015, (0, 32, 0)),
            box("switchgear", (.365, .235, 1.044), (.04, .05, .042), "plastic_smooth", .010, (0, 0, -14), mirror=True), tube("lever", [(.392, .225, 1.04), (.415, .26, 1.038), (.40, .32, 1.03), (.368, .385, 1.02)], [.008, .0075, .006, .0065], "steel", 8, mirror=True, flatten_z=.6), box("brake_cylinder", (.405, .205, 1.066), (.05, .055, .028), "plastic_smooth", .006, (0, 0, -10), mirror=True)]
    steering_group += [tube("mirror_stem", [(.395, .195, 1.055), (.43, .235, 1.13), (.42, .29, 1.20)], .0065, "plastic", 10, mirror=True), panel("mirror_housing", [(.0, .0, .02), (.065, .012, .02), (.075, .055, .02), (.03, .083, .02), (-.05, .075, .02), (-.075, .04, .02), (-.055, .008, .02)], "plastic_smooth", border=.25, r=.03, res=.008)]
    sp = steering_group.pop(); cm = panel("mirror", [(.0, .008, .001), (.058, .018, .001), (.067, .053, .001), (.028, .075, .001), (-.045, .068, .001), (-.067, .04, .001), (-.05, .014, .001)], "mirror", border=.8, r=.004, res=.02)
    for k, ob in ((0, sp), (-.0185, cm)):
        for m in (1, -1): c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Translation(P(.415 + k, .335 * m, 1.175)) @ Matrix.Rotation(math.radians(-90 + 10 * m), 4, "Z")); steering_group.append(c)
    bpy.data.objects.remove(sp); bpy.data.objects.remove(cm)
    steering_group += [panel("caliper", [(.045, .035, .02), (.055, -.04, .02), (.015, -.055, .02), (-.005, .03, .02)], caliper, cx=-.062, border=.7, r=.012, res=.01)]; steering_group[-1].data.transform(Matrix.Translation(P(SF - .135, 0, RF + .03)))
    return steering_group
def steering_pivot(o):
    """Pivot on the steering axis so the steering can be turned."""
    pv = P(.485, 0, .62); o.data.transform(Matrix.Translation(-pv)); o.location = pv; return o
