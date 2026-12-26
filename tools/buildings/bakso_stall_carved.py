"""Standing bakso stall of dark teak with openwork carving and a hipped roof."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from foodcart import *
clear_scene()
def make(m, a=1.05, b=.40, zc=.92, zt=1.78):
    W = "teak_dark"; posts(m, W, a, b, .08, zt, .06); [ring(m, W, a, b, z, .045) for z in (.13, .74, zc - .02, 1.52, zt - .02)]; m.box(W, (0, 0, .12), (2 * a - .06, 2 * b - .06, .02), along="x")
    for x in (-1, 1):
        for y in (-1, 1): rbox(m, W, (x * (a - .04), y * (b - .04), .045), (.12, .12, .09), .02, seg=2)
    def carved(x0, x1, z0, z1, d): u = (x1 - x0) / (z1 - z0) / 4; board(m, "bakso_carving", (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, -d + .018, uv=(0, 0, max(.5, round(u * 2) / 2), 1))
    for turn, w, d in around(a, b):
        with m.at(turn=turn):
            h = w / 2 - .06; n = 4 if turn % 180 == 0 else 2; W_ = 2 * h / n
            for i in range(n): x = -h + W_ * i; framed(m, W, W, x, x + W_, .15, .72, d, .035, handle=x + (W_ - .06 if i % 2 == 0 else .06) if turn == 180 else None); carved(x + .02, x + W_ - .02, .765, .88, d); m.box(W, (x, -d + .02, .82), (.04, .03, .12), 1)
            if n == 4:
                for s in (-1, 1): carved(-h if s < 0 else .36, -.36 if s < 0 else h, 1.55, 1.735, d); m.box(W, (s * .36, -d + .025, 1.64), (.045, .035, .24)); m.box(W, (s * .36, -d + .025, 1.22), (.045, .035, .60)); carved(-h if s < 0 else .385, -.385 if s < 0 else h, 1.39, 1.50, d)
                m.box(W, (0, -d + .025, 1.64), (.68, .02, .19), along="x"); m.text("gold_dome", "BAKSO & MIE AYAM", .082, -d + .010, 1.64, 0, .006, 2) if turn == 0 or m.level == 0 else None
            else: carved(-h, h, 1.55, 1.735, d); carved(-h, h, 1.39, 1.50, d)
    counter(m, W, a - .01, zc, -b - .02, b + .02, (.68, .04, .19)); cabinet(m, "teak", -.335, .335, b - .05, zc, 1.50, 1, False); pot(m, .68, .04, zc); bowls(m, -.86, -.20, zc, 7); bowls(m, -.66, -.20, zc, 5); bowls(m, -.86, .02, zc, 6); condiments(m, -.62, .20, zc); jar(m, "jar_orange", -.56, 0, zc); cutlery(m, -.46, -.22, zc); [lamp(m, x, 0, 1.52) for x in (-.68, .68)]
    m.hip_roof("teak_shingle", 2 * a, 2 * b, zt + .06, .42, 1.62, .11, .03, W, False); m.tube(W, [(-.84, 0, zt + .485), (.84, 0, zt + .485)], .025, 10)
    for turn, w, d in around(a + .11, b + .11):
        with m.at(turn=turn): scallops(m, W, w / 2, d + .03, zt - .02, .06, .05)
SURFACES["teak_shingle"] = ("weathered_planks", 1.1, "#7a4826", dict(white=True))
export_scenery("bakso_stall_carved", make, dict(category="buildings", title="Carved bakso stall"), ((28, 9), (205, 12), (1, 5)), .95)
save_blend("buildings", "bakso_stall_carved", make)
