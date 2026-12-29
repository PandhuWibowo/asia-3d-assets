"""Bakso cart of aluminium profiles and white panels on four casters."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from foodcart import *
clear_scene()
def body(m, a=.72, b=.36, z0=.13, zc=.88, zt=1.90):
    A, W = "aluminium", "cart_white"; posts(m, A, a, b, z0, zt, .04); m.box("metal_dark", (0, 0, z0 - .01), (2 * a, 2 * b, .03)); [ring(m, A, a, b, z, .04) for z in (zc - .023, 1.66, zt - .02)]
    for turn, w, d in around(a, b):
        with m.at(turn=turn):
            h = w / 2 - .04; [m.box(A, (0, -d + .012 - .003 * (i % 2), z0 + .02 + .018 * i), (2 * h, .02, .017), 1 if i else 0) for i in range(5)]; lo, hi = z0 + .11, zc - .04
            if turn == 0: framed(m, A, W, -h, .16, lo, hi - .17, d, .03); framed(m, A, W, -h, -.10, hi - .17, hi, d, .025); framed(m, A, W, -.10, .16, hi - .17, hi, d, .035, handle=.03); framed(m, A, W, .16, h, lo, hi, d, .035, handle=.22)
            elif turn == 180: framed(m, A, W, -h, 0, lo, hi, d, .03, handle=-.06); framed(m, A, W, 0, h, lo, hi, d, .03, handle=.06)
            else: framed(m, A, W, -h, h, lo, hi, d, .03)
            if turn: m.box(W, (0, -d + .02, zc + .06), (2 * h, .010, .12)); m.box(A, (0, -d + .02, zc + .125), (2 * h, .025, .015), 0, "x")
    counter(m, W, a - .005, zc, -b + .005, b - .005, (-.36, 0, .19)); pot(m, -.36, 0, zc)
    # tower of shelves on the right, a drawer in the middle
    x0, x1 = .30, a - .04; cx, w = (x0 + x1) / 2, x1 - x0; m.box(W, (x0, .05, (zc + 1.64) / 2), (.012, 2 * b - .16, 1.64 - zc)); m.box("cart_grey", (cx, b - .05, (zc + 1.64) / 2), (w, .01, 1.64 - zc)); [m.box(W, (cx, .05, z), (w, 2 * b - .16, .014)) for z in (1.14, 1.36)]
    with m.at(cx, 0, 0): framed(m, A, W, -w / 2, w / 2, 1.14, 1.36, b - .12, .03, handle=0)
    dumplings(m, x0 + .02, x1 - .01, -.18, .24, 1.367, 2); bowls(m, cx - .08, -.10, zc, 7); bowls(m, cx + .09, -.10, zc, 5); [noodles(m, k, -.06 + .16 * i, .20, zc + .012, .068, i) for i, k in enumerate(("noodle_yellow", "noodle_white"))]; m.box("basket_green", (.02, .20, zc + .008), (.33, .17, .016)); condiments(m, -.02, -.26, zc); jar(m, "jar_orange", .20, -.14, zc); cutlery(m, .02, -.10, zc)
    signs(m, "alu", "cart_grey", a, b, 1.68, zt - .04); rbox(m, W, (0, 0, zt + .015), (2 * a + .24, 2 * b + .24, .03), .008, seg=1); ring(m, A, a + .125, b + .125, zt + .015, .034, .012); lamp(m, -.36, 0, 1.68)
    for x in (-1, 1):
        for y in (-1, 1): X, Y = x * (a - .07), y * (b - .06); m.box("metal", (X, Y, .108), (.06, .05, .008), 1); [m.box("metal", (X, Y + s * .021, .076), (.026, .004, .066), 1) for s in (-1, 1)]
export_cart("bakso_cart_aluminium", "Aluminium bakso cart", "aluminium profiles and white panels, casters", body, caster, tuple((f"wheel_{n}", (x * .65, y * .30, .05)) for n, x, y in (("front_left", -1, -1), ("front_right", 1, -1), ("back_left", -1, 1), ("back_right", 1, 1))))
