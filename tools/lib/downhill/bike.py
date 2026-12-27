"""Puts the downhill bike together. Every part that moves is an object of its own, with its origin on the axis it turns around:
frame > swingarm > wheel_rear; frame > link, shock, chain, cranks > pedals; frame > steering > lowers > wheel_front."""
from solid import *
from shapes import MATERIALS, Matrix
from downhill import frame as F, fork as K, wheels as W, drive as V, parts as A, livery as L
def finish(colour, metal, rough): return colour, metal, rough, {}
MATERIALS.update({"frame": finish("#c5080b", 0, .24), "swingarm": finish("#131417", 0, .26), "fork_lower": finish("#131417", 0, .28), "link": finish("#1a1b1e", .35, .46), "crown": finish("#121315", .3, .36), "stanchion": finish("#0c0c0e", .4, .16), "headset": finish("#141517", .5, .3), "stem": finish("#111214", .4, .34), "handlebar": finish("#131416", .2, .36), "post": finish("#141517", .3, .42),
    "crank": finish("#1b1c1e", .3, .34), "chainring": finish("#1a1a1c", .5, .4), "cage": finish("#151618", .4, .36), "derailleur": finish("#141517", .2, .36), "hanger": finish("#16171a", .3, .55), "hub": finish("#141416", .4, .36), "rim_black": finish("#121214", 0, .30), "caliper": finish("#17181a", .3, .4), "fins": finish("#1b1c1e", .7, .4), "lever_body": finish("#151618", .2, .38), "lever_blade": finish("#1c1d20", .5, .33), "bolt": finish("#17181a", .6, .38), "shock_black": finish("#0c0c0d", .1, .24), "spring": finish("#141416", .1, .4), "spoke": finish("#1a1a1c", .7, .4), "rail": finish("#1d1e20", .9, .35),
    "tyre": finish("#1b1b1c", 0, .84), "grip": finish("#161617", 0, .82), "rubber_black": finish("#1a1a1b", 0, .8), "seal": finish("#141414", 0, .7), "neoprene": finish("#1a1b1d", 0, .9), "hose_black": finish("#101011", 0, .42), "cable_black": finish("#141415", 0, .5), "guard": finish("#1c1e20", 0, .5), "jockey": finish("#19191b", 0, .5), "saddle_base": finish("#121213", 0, .45), "saddle": finish("#1b1c1e", 0, .55), "saddle_gloss": finish("#0e0e10", 0, .18), "saddle_mark": finish("#b9bcc0", .3, .35), "saddle_seam": finish("#2c2d30", 0, .6),
    "badge": finish("#b9bcc0", 1, .28), "disc": finish("#a9abac", 1, .30), "chain": finish("#8f8a80", 1, .34), "chain_pin": finish("#a6a39b", 1, .3), "cog": finish("#a5a49c", 1, .33), "nipple": finish("#c4c6c8", 1, .3), "pedal": finish("#a3121a", .85, .32), "anodized_gold": finish("#c07a1c", .9, .3), "anodized_blue": finish("#0f63b8", .9, .3), "anodized_red": finish("#c01418", .9, .3), "pad": finish("#6a5a48", .3, .7), "strap": finish("#a9adb0", 0, .75), "bumper": finish("#c8b23a", 0, .7)})
# The game version: dark parts that look the same share one material.
SAME = dict(crown="black_gloss", headset="black_gloss", stem="black_gloss", handlebar="black_gloss", post="black_gloss", crank="black_gloss", derailleur="black_gloss", hub="black_gloss", lever_body="black_gloss", caliper="black_gloss", shock_black="black_gloss", spring="black_gloss", rim_black="black_gloss", guard="black_gloss", cage="black_gloss", saddle_base="black_gloss", saddle_gloss="black_gloss", jockey="black_gloss",
    link="black_metal", chainring="black_metal", hanger="black_metal", fins="black_metal", lever_blade="black_metal", bolt="black_metal", spoke="black_metal", rail="black_metal", tyre="black_rubber", grip="black_rubber", rubber_black="black_rubber", seal="black_rubber", neoprene="black_rubber", hose_black="black_rubber", cable_black="black_rubber",
    chain="steel_worn", chain_pin="steel_worn", cog="steel_worn", disc="steel_worn", nipple="steel_worn", badge="steel_worn", steel="steel_worn", chrome="steel_worn", steel_dark="black_metal", saddle_seam="saddle", saddle_mark="strap", anodized_gold="anodized_red", bumper="strap", pad="black_metal")
MATERIALS.update(black_gloss=finish("#141518", .25, .34), black_metal=finish("#1a1b1d", .55, .42), black_rubber=finish("#1a1a1b", 0, .82), steel_worn=finish("#a09e97", 1, .32))
flat = lambda c, x=0.: np.array((c[0], x, c[1]))
def build():
    """[(name, name of the part it hangs on, surface, origin, turn)]. Parts with the same surface share one mesh, that is why tyres, rims, and pedals are made around their own middle."""
    eye = F.link_plan()[0]((431, 243))[0]; chain, pins, where, tension = V.chain(); mech, gear_end = V.derailleur(pins, where, tension); pedal, right, left = V.pedals(); front_brake, rear_brake, hose_front, hose_rear = A.brakes(); hose, cables = A.cables(hose_front, hose_rear, gear_end); rim, tyre = W.rim(), W.tyre(); bb, rw, fw = (flat(q) for q in (F.BB, F.RW, F.FW)); parts = []
    add = lambda name, on, origin, *p, turn=None: parts.append((name, on, p[0] if turn is not None else bag(*p), np.asarray(origin, float), turn)); still = Matrix.Identity(4); spin = lambda deg: Matrix.Rotation(math.radians(deg), 4, "X")
    add("frame", None, (0, 0, 0), L.frame_paint(F.main_frame()), A.seatpost(), A.seat_clamp(), A.saddle(), A.badge(), V.guide(), F.pivots()[0], cables); add("link", "frame", flat(F.NOSE), F.links().both()); add("shock", "frame", flat(eye), F.shock(eye)); add("swingarm", "frame", flat(F.MAIN), L.arm_paint(F.swingarm()), A.stay_guard(), rear_brake, V.hanger(), mech)
    add("wheel_rear", "swingarm", rw, W.rear().move(*rw), V.cassette(V.phase_of(pins, where, 1, V.RW))); add("chain", "frame", bb, chain); add("cranks", "frame", bb, V.cranks(V.phase_of(pins, where, 0, V.BB)))
    add("steering", "frame", F.leg(.078, 0, -.006), K.crowns(), K.uppers(), K.cockpit(), A.controls(), hose); add("lowers", "steering", flat(F.FW), L.fork_paint(K.lowers()), front_brake); add("wheel_front", "lowers", fw, W.front().move(*fw))
    for side, at, deg in (("front", fw, 0), ("rear", rw, 23)): add("rim_" + side, "wheel_" + side, at, rim, turn=still); add("tyre_" + side, "wheel_" + side, at, tyre, turn=still)
    add("pedal_left", "cranks", left + (0, .1500, 0), pedal, turn=spin(-5)); add("pedal_right", "cranks", right - (0, .1500, 0), pedal, turn=spin(3.5) @ Matrix.Rotation(math.pi, 4, "Z")); return parts
def objects(parts, same=SAME):
    """Blender objects of the parts. The steering stands on its axis: turn it around its own up direction. same = materials that become one, from the normal level on."""
    made, shared = {}, {}
    for name, on, p, origin, turn in parts:
        if LEVEL[0]:
            for a, b in same.items(): p.M[p.M == number(a)] = number(b)
        for i in np.unique(p.M):
            if NAMES[i] in L.PICTURES and not bpy.data.materials.get(NAMES[i]): L.picture_material(NAMES[i])
        if turn is None: o = to_object(name, p, at=origin)
        elif id(p) in shared: o = bpy.data.objects.new(name, shared[id(p)]); bpy.context.scene.collection.objects.link(o)
        else: o = to_object(name, p); shared[id(p)] = o.data; o.data.name = name.split("_")[0]
        if turn is not None: o.matrix_world = Matrix.Translation((origin[1], -origin[0], origin[2])) @ turn
        if name == "steering": lean = Matrix.Rotation(-math.asin(float(F.DOWN[0])), 4, "X"); o.data.transform(lean.inverted()); o.rotation_euler = lean.to_euler()
        made[name] = o
    bpy.context.view_layer.update()
    for name, on, *_ in parts:
        if on: o = made[name]; o.parent = made[on]; o.matrix_parent_inverse = made[on].matrix_world.inverted()
    bpy.context.view_layer.update(); return list(made.values())
