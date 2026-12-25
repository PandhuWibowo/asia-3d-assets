"""Elegant maxi scooter, 160 cc class: flowing lines, wide lamps, chrome accents. Original shape, unbranded."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from scooter import *; from exporter import *
clear_scene(); OUT = sys.argv[sys.argv.index("--") + 1]; SF, SR, RF, RR = .665, -.65, .254, .256; bodywork = []
# --- Front shield: wide and round ---
front_side = panel("front_side", [(.56, 1.0, .10), (.66, .945, .14), (.765, .865, .15), (.80, .80, .135), (.775, .735, .13), (.69, .665, .15), (.585, .60, .185), (.50, .52, .21), (.44, .40, .215), (.40, .27, .195), (.31, .215, .175), (.27, .27, .19), (.30, .45, .21), (.33, .64, .215), (.37, .82, .215), (.42, .95, .17)], contents=[(.60, .84, .20), (.50, .74, .225), (.68, .80, .185)], border=.55, r=.085, relief=lambda s, z: .010 * np.exp(-((z - .735 - (s - .5) * .30) / .018) ** 2))
lamp = extract(front_side, "lamp", [(.0, .842), (.07, .862), (.140, .905), (.196, .945), (.200, .925), (.172, .855), (.12, .805), (.05, .785), (0, .782), (-.05, .785), (-.12, .805), (-.172, .855), (-.200, .925), (-.196, .945), (-.140, .905), (-.07, .862)], "s", .45, .95, "screen", sharp=(3, 13))
brows = extract(lamp, "brows", [(.012, .834), (.072, .852), (.138, .892), (.188, .932), (.188, .922), (.140, .879), (.076, .840), (.012, .823)], "s", .45, .95, "led", gap=.0005, mirror=True, sharp=(0, 3, 4, 7)); bodywork.append(brows)
for i, (x, z, s) in enumerate(((.045, .806, .792), (.088, .818, .782), (.128, .842, .758))): bodywork.append(revolve("projector", [(0, .010), (.009, .008), (.0145, 0), (.017, -.004), (.017, -.04)], (s, x, z), (1, .25 * i, .05), "led" if i < 2 else "chrome", 24, mirror=True))
chrome = extract(front_side, "chrome_line", [(0, .772), (.06, .775), (.13, .795), (.185, .845), (.188, .838), (.134, .782), (.062, .761), (0, .758), (-.062, .761), (-.134, .782), (-.188, .838), (-.185, .845), (-.13, .795), (-.06, .775)], "s", .4, .95, "chrome", sharp=(3, 4, 10, 11))
turn_signal = extract(front_side, "turn_signal", [(.150, .735), (.196, .785), (.200, .770), (.165, .718)], "s", .4, .95, "orange", mirror=True, sharp=(0, 1, 2, 3))
grille = extract(front_side, "grille", [(-.075, .715), (.075, .715), (.055, .675), (-.055, .675)], "s", .4, .95, "plastic", sharp=(0, 1, 2, 3))
bottom = extract(front_side, "slat", [(.52, .565), (.475, .47), (.445, .36), (.415, .27), (.375, .245), (.39, .36), (.415, .46), (.455, .55)], "x", .05, .4, "plastic", mirror=True)
inside = extract(front_side, "deck_inner", [(.24, .20), (.24, .60), (.31, .82), (.36, .99), (.45, .99), (.41, .82), (.377, .62), (.345, .42), (.31, .20)], "x", -.4, .4, "plastic", rough=True)
bodywork += [front_side, lamp, chrome, turn_signal, grille, bottom, inside]
kis = []
for i in range(10):
    t = i / 9; b = []
    for j in range(15): u = -1 + j / 7; w = .150 + .02 * math.sin(t * 2.4) - .055 * t ** 3; b.append((.625 - .235 * t - (.075 + .02 * t) * u * u + .03 * math.sin(t * 3), u * w, .960 + .255 * t * (1 - .14 * abs(u) ** 3)))
    kis.append(b)
bodywork += [sheet("visor", kis, "glass", .003), panel("visor_mount", [(.655, .955, .11), (.59, 1.015, .12), (.50, 1.06, .10), (.45, 1.0, .12), (.52, .945, .14)], "plastic_smooth", border=.6, r=.03)]
# --- Deck ---
bodywork += [panel("tunnel", [(.36, .60, .085), (.20, .575, .10), (.02, .63, .115), (-.12, .67, .13), (-.12, .28, .13), (.10, .24, .12), (.34, .24, .11)], "plastic", border=.55, r=.05), panel("fuel_cap", [(.27, .600, .045), (.13, .588, .05), (.11, .56, .055), (.28, .565, .05)], "chrome", border=.6, r=.012),
         panel("footboard", [(.47, .48, .045), (.44, .485, .05), (.33, .335, .06), (.22, .305, .066), (-.13, .312, .06), (-.14, .272, .055), (.24, .262, .066), (.37, .30, .05)], "plastic", cx=.172, mirror=True, border=.85, r=.012, sharp=(4, 5))]
for i in range(11): bodywork.append(box("footrest_rubber", (.20 - i * .029, .172, .3085), (.014, .085, .006), "rubber", .002, mirror=True))
wing = panel("wing", [(.41, .275, .20), (.20, .272, .232), (-.10, .29, .232), (-.27, .325, .20), (-.24, .235, .185), (.00, .165, .165), (.28, .160, .15), (.41, .21, .175)], border=.7, r=.05, sharp=(3,)); line_s = extract(wing, "wing_line", [(.36, .238), (.1, .228), (-.2, .268), (-.2, .256), (.1, .214), (.36, .225)], "x", .05, .4, "chrome", mirror=True, sharp=(0, 2, 3, 5)); bodywork += [wing, line_s]
# --- Rear bodywork: one flowing line ---
tail_part = panel("tail_part", [(.04, .64, .13), (-.18, .69, .16), (-.42, .745, .165), (-.66, .805, .140), (-.84, .855, .085), (-.915, .86, .06), (-.90, .815, .07), (-.80, .725, .105), (-.62, .60, .145), (-.44, .50, .170), (-.26, .41, .185), (-.10, .34, .185), (-.03, .37, .17), (-.02, .50, .145)], contents=[(-.30, .58, .195), (-.55, .68, .172)], border=.55, r=.06, sharp=(5,), relief=lambda s, z: .010 * np.exp(-((z - .60 + (s + .35) * .34) / .022) ** 2))
belly = extract(tail_part, "belly", [(-.02, .46), (-.16, .455), (-.32, .485), (-.52, .575), (-.70, .67), (-.72, .60), (-.50, .46), (-.20, .33), (-.02, .31)], "x", .03, .4, "plastic", mirror=True, sharp=(4, 5, 8))
brake = extract(tail_part, "brake_light", [(-.73, .795), (-.86, .835), (-.98, .845), (-.98, .77), (-.85, .77), (-.80, .765)], "x", -.3, .3, "red", rough=True); acc = extract(tail_part, "tail_line", [(-.06, .585), (-.30, .635), (-.55, .715), (-.70, .765), (-.70, .757), (-.55, .704), (-.30, .622), (-.06, .575)], "x", .03, .4, "chrome", mirror=True, sharp=(0, 3, 4, 7)); bodywork += [tail_part, belly, brake, acc]
bodywork.append(revolve("turn_signal_rear", [(0, .016), (.012, .013), (.019, 0), (.019, -.02)], (-.855, .075, .745), (-1, .5, 0), "orange", 20, mirror=True))
seat = panel("seat", [(.08, .675, .08), (.07, .712, .085), (-.03, .745, .12), (-.17, .748, .158), (-.32, .762, .168), (-.42, .812, .160), (-.50, .834, .155), (-.66, .843, .130), (-.79, .848, .09), (-.80, .83, .075), (-.64, .785, .13), (-.42, .735, .16), (-.18, .678, .155), (-.02, .638, .115)], "seat", contents=[(-.3, .73, .172)], border=.42, r=.05, res=.011); bodywork.append(seat)
bodywork += [tube("stitch", [(.05, .078, .708), (-.10, .134, .722), (-.32, .155, .752), (-.43, .147, .797), (-.62, .120, .820), (-.77, .07, .836)], .0016, "grey", 5, mirror=True), tube("grab_handle", [(-.54, .155, .75), (-.64, .170, .800), (-.77, .152, .845), (-.88, .108, .885), (-.925, .04, .895), (-.925, 0, .895)], [.010, .013, .014, .0135, .0135, .0135], "chrome", 12, mirror=True)]
engine = scooter_engine()
bodywork += [panel("fender_rear", [(-.72, .66, .085), (-.85, .755, .07), (-.92, .70, .065), (-1.00, .53, .06), (-1.005, .47, .055), (-.985, .47, .055), (-.93, .57, .06), (-.80, .64, .08)], "plastic", border=.8, r=.012), plate("plate_rear", -.987, .595, 22)]
kem = scooter_steering(SF, RF, (30, 174, .086), "steel")
obs = [merge_parts("bodywork", bodywork), merge_parts("engine", engine), merge_parts("steering", kem), put(wheel("wheel_front", RF, .112, .180, n=7, brake_disc=.11), SF, 0, RF), put(wheel("wheel_rear", RR, .130, .170, n=7, brake_disc=.11), SR, 0, RR)]; steering_pivot(obs[2])
export_asset(f"{OUT}/vehicles/maxi_scooter_elegant", "maxi_scooter_elegant", obs, dict(title="Maxi scooter, elegant", category="vehicles", style="160 cc class, unbranded"), color={"paint": "#ddd9d0"})
