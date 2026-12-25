"""Sporty maxi scooter, 155 cc class. Original shape, unbranded."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from scooter import *; from exporter import *
clear_scene(); OUT = sys.argv[sys.argv.index("--") + 1]; SF, SR = .67, -.67; RF, RR = .243, .256
bodywork = []; black = []
# --- Front shield and nose ---
front_side = panel("front_side", [(.60, .985, .085), (.70, .90, .12), (.795, .80, .10), (.80, .755, .075), (.735, .69, .10), (.60, .635, .16), (.50, .56, .19), (.44, .42, .205), (.40, .27, .185), (.30, .215, .17), (.26, .26, .18), (.30, .45, .20), (.33, .64, .205), (.36, .80, .20), (.43, .945, .15)], contents=[(.62, .82, .165), (.50, .74, .205), (.42, .55, .215)], border=.42, r=.07, sharp=(3,), relief=lambda s, z: .012 * np.exp(-((z - .70 - (s - .5) * .55) / .02) ** 2) - .010 * np.exp(-((z - .62 - (s - .5) * .5) / .025) ** 2))
lamp = extract(front_side, "lamp", [(.022, .835), (.075, .875), (.150, .905), (.158, .885), (.120, .815), (.060, .765), (.020, .755)], "s", .55, .95, "screen", mirror=True, sharp=(2, 6, 0))
brows = extract(lamp, "brows", [(.030, .846), (.080, .871), (.148, .899), (.150, .892), (.084, .858), (.034, .833)], "s", .5, .95, "led", gap=.0005, mirror=True, sharp=(0, 2, 3, 5))
bodywork.append(brows)
turn_signal = extract(front_side, "turn_signal", [(.128, .795), (.166, .862), (.176, .862), (.150, .792), (.134, .775)], "s", .5, .95, "orange", mirror=True, sharp=(1, 4))
nose = extract(front_side, "nose", [(-.052, .745), (-.016, .765), (-.018, .845), (0, .86), (.018, .845), (.016, .765), (.052, .745), (.03, .69), (-.03, .69)], "s", .5, .95, "plastic_smooth")
bottom = extract(front_side, "slat", [(.505, .60), (.47, .50), (.445, .38), (.415, .27), (.37, .245), (.385, .36), (.41, .48), (.44, .585)], "x", .05, .4, "plastic", mirror=True)
inside = extract(front_side, "deck_inner", [(.24, .20), (.24, .60), (.31, .80), (.40, .97), (.462, .97), (.405, .80), (.372, .62), (.345, .42), (.31, .20)], "x", -.4, .4, "plastic", rough=True)
groove(front_side, [(.36, .70), (.50, .715), (.62, .76), (.74, .80)], "x", .003, .01, .05, .4, mirror=True)
for i, (x, z) in enumerate(((.050, .803), (.088, .832))): bodywork.append(revolve("projector", [(.0, .012), (.010, .009), (.0165, 0), (.019, -.004), (.019, -.03)], (.772 - i * .024, x, z), (1, .12, 0), "led", 24, mirror=True))
bodywork += [front_side, lamp, turn_signal, nose, bottom, inside]
# --- Windscreen (visor) ---
kis = []
for i in range(9):
    t = i / 8; b = []
    for j in range(15): u = -1 + j / 7; w = .125 + .012 * math.sin(t * 2.6) - .035 * t ** 3; b.append((.655 - .20 * t - (.060 + .02 * t) * u * u - .03 * t * t, u * w, .935 + .245 * t * (1 - .10 * abs(u) ** 3)))
    kis.append(b)
visor = sheet("visor", kis, "glass", .003); bodywork.append(visor); bodywork.append(panel("visor_mount", [(.685, .925, .09), (.60, 1.02, .10), (.50, 1.06, .09), (.45, .99, .11), (.52, .935, .12)], "plastic", border=.6, r=.03))
# --- Deck: centre tunnel, footboards, lower wings ---
bodywork += [panel("tunnel", [(.36, .66, .08), (.20, .635, .10), (.02, .665, .115), (-.12, .68, .13), (-.12, .28, .13), (.10, .24, .12), (.34, .24, .11)], "plastic", border=.55, r=.05),
         panel("fuel_cap", [(.29, .665, .045), (.13, .645, .05), (.11, .615, .055), (.30, .62, .05)], "paint2", border=.6, r=.015),
         panel("footboard", [(.47, .50, .045), (.44, .505, .05), (.33, .345, .055), (.22, .318, .06), (-.09, .325, .055), (-.10, .285, .05), (.24, .275, .06), (.37, .31, .05)], "plastic", cx=.165, mirror=True, border=.85, r=.012, sharp=(4, 5), relief=None)]
for i in range(9): bodywork.append(box("footrest_rubber", (.20 - i * .031, .165, .3215), (.016, .075, .006), "rubber", .002, mirror=True))
wing = panel("wing", [(.40, .285, .195), (.20, .285, .222), (-.08, .30, .222), (-.24, .335, .20), (-.20, .235, .185), (.02, .165, .165), (.28, .165, .15), (.40, .215, .17)], border=.7, r=.045, sharp=(3,), relief=lambda s, z: -.012 * np.exp(-((z - .235) / .014) ** 2)); groove(wing, [(-.21, .275), (.05, .215), (.34, .20)], "x", .004, .01, .05, .4, mirror=True); bodywork.append(wing)
# --- Rear bodywork ---
tail_part = panel("tail_part", [(.03, .665, .125), (-.20, .70, .155), (-.42, .765, .160), (-.66, .835, .125), (-.86, .895, .060), (-.90, .875, .045), (-.84, .80, .075), (-.66, .665, .125), (-.46, .56, .160), (-.28, .475, .180), (-.10, .36, .185), (-.03, .38, .17), (-.02, .52, .14)], contents=[(-.30, .60, .185), (-.55, .70, .16)], border=.55, r=.055, sharp=(4, 9), relief=lambda s, z: .012 * np.exp(-((z - .665 + (s + .35) * .42) / .02) ** 2) - .012 * np.exp(-((z - .60 + (s + .35) * .42) / .03) ** 2))
belly = extract(tail_part, "belly", [(-.02, .53), (-.16, .545), (-.32, .575), (-.52, .655), (-.72, .74), (-.80, .74), (-.60, .58), (-.30, .44), (-.10, .33), (.02, .33)], "x", .03, .4, "plastic", mirror=True, sharp=(5, 8, 9))
brake = extract(tail_part, "brake_light", [(-.76, .845), (-.84, .905), (-.98, .93), (-.98, .82), (-.86, .81), (-.79, .81)], "x", -.3, .3, "red", rough=True); groove(tail_part, [(-.05, .60), (-.25, .635), (-.5, .72), (-.76, .82)], "x", .003, .01, .05, .4, mirror=True); bodywork += [tail_part, belly, brake]
bodywork += [panel("brake_strip_led", [(-.875, .893, .046), (-.905, .876, .04), (-.89, .85, .048), (-.87, .86, .056)], "brake_light_on", border=.8, r=.004), revolve("turn_signal_rear", [(0, .016), (.012, .013), (.019, 0), (.019, -.02)], (-.84, .062, .79), (-1, .5, 0), "orange", 20, mirror=True)]
# --- Two-level seat ---
seat = panel("seat", [(.075, .705, .075), (.07, .738, .08), (-.02, .765, .115), (-.16, .762, .150), (-.30, .775, .160), (-.385, .835, .150), (-.46, .862, .145), (-.62, .872, .125), (-.755, .885, .085), (-.77, .865, .07), (-.62, .815, .125), (-.42, .755, .155), (-.20, .690, .150), (-.02, .665, .11)], "seat", contents=[(-.3, .74, .165)], border=.42, r=.045, res=.011, relief=lambda s, z: -.006 * np.exp(-((s + .385 - (z - .8) * .6) / .008) ** 2)); bodywork.append(seat)
for d in (.012,): bodywork.append(tube("stitch", [(.05, .07, .735), (-.10, .126, .744), (-.30, .148, .765), (-.40, .138, .82), (-.60, .113, .848), (-.74, .07, .87)], .0016, "grey", 5, mirror=True))
bodywork.append(tube("grab_handle", [(-.50, .150, .775), (-.60, .165, .835), (-.74, .150, .875), (-.86, .105, .915), (-.905, .04, .925), (-.905, 0, .925)], [.011, .014, .0145, .014, .014, .014], "grey", 12, mirror=True))
engine = scooter_engine()
# --- Rear fender and plate ---
bodywork += [panel("fender_rear", [(-.72, .69, .075), (-.83, .78, .06), (-.90, .72, .06), (-1.00, .53, .06), (-1.005, .47, .055), (-.985, .47, .055), (-.93, .58, .06), (-.80, .67, .07)], "plastic", border=.8, r=.012), plate("plate_rear", -.985, .600, 22)]
kem = scooter_steering(SF, RF)
rd = put(wheel("wheel_front", RF, .110, .170, n=5, brake_disc=.115), SF, 0, RF); rb = put(wheel("wheel_rear", RR, .130, .170, n=5, brake_disc=.115), SR, 0, RR)
obs = [merge_parts("bodywork", bodywork), merge_parts("engine", engine), merge_parts("steering", kem), rd, rb]
steering_pivot(obs[2])
export_asset(f"{OUT}/vehicles/maxi_scooter_sport", "maxi_scooter_sport", obs, dict(title="Maxi scooter, sport", category="vehicles", style="155 cc class, unbranded"), color={"paint": "#1f3f8f"})
