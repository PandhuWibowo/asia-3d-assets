"""Bakso cart painted black and orange, wrapped in printed flames, with a scalloped fringe."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from foodcart import *
clear_scene()
def body(m, a=.80, b=.35, z0=.30, zc=.95, zt=1.97):
    K, O = "cart_black", "cart_orange"; posts(m, K, a, b, z0, zt, .055, feet=(1,)); [ring(m, K, a, b, z, .05) for z in (z0 + .03, zc - .02, 1.62)]; m.box(K, (0, 0, z0 + .01), (2 * a - .06, 2 * b - .06, .016))
    for turn, w, d in around(a, b):
        with m.at(turn=turn): wide = turn % 180 == 0; h = w / 2 - .055; z1 = zc - .045; framed(m, O, O, -h, h, z0 + .055, z1, d, .022); board(m, "bakso_print_body" if wide else "bakso_print_end", 0, (z0 + .055 + z1) / 2, 2 * h - .044, z1 - z0 - .055 - .044, -d + .012, uv=(0, 0, 1, 1) if wide else (0, .04, 1, .96))
    counter(m, K, a, zc, -b + .02, b - .02, (.42, .08, .19)); rbox(m, O, (0, -b - .05, zc - .015), (2 * a, .12, .03), .006, along="x", seg=1)
    cabinet(m, O, -a + .055, .10, b - .008, zc, 1.60, 2, False); signs(m, "print", K, a, b, 1.64, 1.83); ring(m, K, a, b, 1.89, .13); pot(m, .42, .08, zc)
    with m.at(turn=270): board(m, "bakso_menu", 0, 1.30, .20, .27, -a - .004)
    m.box(K, (-a + .001, 0, 1.30), (.008, .21, .28)); condiments(m, .18, -b - .05, zc); jar(m, "jar_orange", .42, -b - .05, zc); jar(m, "rim_blue", .53, -b - .05, zc); cutlery(m, .66, -b - .05, zc); bowls(m, .20, .16, zc, 7)
    gable(m, O, K, a, b, zt, .10, .11, fringe="cart_fringe"); handles(m, O, a, b, .84); axle(m, -.26, b); [m.box("metal_dark", (-.26, s * (b - .03), .306), (.07, .03, .09)) for s in (-1, 1)]; lamp(m, .42, 0, 1.65)
export_cart("bakso_cart_printed", "Printed bakso cart", "black and orange with printed panels", body, cycle_wheel, (("wheel_front", (-.26, -.41, .33)), ("wheel_back", (-.26, .41, .33))))
