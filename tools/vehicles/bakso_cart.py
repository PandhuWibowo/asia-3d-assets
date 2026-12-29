"""Bakso cart of varnished wood on two bicycle wheels, the kind pushed around a neighbourhood."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from foodcart import *
clear_scene()
def body(m, a=.75, b=.33, z0=.30, zc=.93, zt=1.86):
    W = "teak"; posts(m, W, a, b, z0, zt, feet=(1,)); ring(m, W, a, b, z0 + .03); ring(m, W, a, b, zc - .055); ring(m, W, a, b, 1.60, .04); m.box(W, (0, 0, z0 + .01), (2 * a - .06, 2 * b - .06, .016), along="x")
    for s in (-1, 1): m.box(W, (a - .025, 0, .14), (.03, 2 * b - .1, .035), 1, "y")
    z1 = zc - .08
    for turn, w, d in around(a, b):
        with m.at(turn=turn):
            h = w / 2 - .05
            if turn == 0: framed(m, W, "roof_metal", -h, .12, z0 + .055, z1, d); framed(m, W, W, .12, h, z0 + .055, z1 - .15, d, handle=.18); framed(m, W, W, .12, h, z1 - .15, z1, d, .025); m.tube("chrome_leg", [(.33, -d, z1 - .075), (.34, -d - .025, z1 - .075), (.44, -d - .025, z1 - .075), (.45, -d, z1 - .075)], .005, 6, 1)
            elif turn == 180: framed(m, W, W, -h, 0, z0 + .055, z1, d, handle=-.06); framed(m, W, W, 0, h, z0 + .055, z1, d, handle=.06)
            else: framed(m, W, W, -h, h, z0 + .055, z1, d)
    counter(m, W, a + .03, zc, -b - .17, b + .03, (.38, .06, .19)); [m.beam(W, (x, -b, zc - .14), (x, -b - .13, zc - .035), .025, .03, 1) for x in (-.62, .10, .62)]
    cabinet(m, W, -a + .05, .02, b - .005, zc, 1.58); signs(m, "wood", W, a, b, 1.62, zt - .01); pot(m, .38, .06, zc); bowls(m, -.10, -b - .085, zc); bowls(m, -.29, -b - .085, zc, 4); condiments(m, .06, -b - .09, zc); jar(m, "jar_orange", .33, -b - .09, zc); jar(m, "jar_orange", .45, -b - .09, zc); cutlery(m, .62, -b - .08, zc)
    gable(m, "roof_metal", W, a, b, zt, .13); handles(m, W, a, b, .80); axle(m, -.28, b); [m.box("metal_dark", (-.28, s * (b - .03), .306), (.07, .03, .09)) for s in (-1, 1)]; lamp(m, .38, 0, 1.63); crackers(m, .27, b - .04, 1.58)
export_cart("bakso_cart", "Bakso cart", "varnished wood, bicycle wheels", body, cycle_wheel, (("wheel_front", (-.28, -.39, .33)), ("wheel_back", (-.28, .39, .33))))
