"""Kopi Larung, an invented coffee kiosk with a flap window."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from shops import *
clear_scene()
def make(m):
    W, D, H, Z = 3.6, 2.2, 2.6, .18; m.box("concrete", (0, -.3, Z / 2), (W + .5, D + 1.3, Z)); m.box("planks_warm", (0, 0, Z + .02), (W - .12, D - .12, .04), along="x")
    with m.at(-W / 2, -D / 2, Z): m.wall("terracotta", W, H, [(.35, 1.05, W - .35, 2.2)], .1); m.box("cream", (W / 2, -.01, .55), (W - .5, .02, .7), 1); [m.box("planks_warm", (.35 + i * .145, -.025, .55), (.12, .02, .68), 2) for i in range(21)]
    for x, t in ((W / 2, 90), (-W / 2, -90)):
        with m.at(x, -D / 2 if t > 0 else D / 2, Z, turn=t): m.wall("terracotta", D, H, [(1.0, 0, 1.8, 2.05)] if t < 0 else (), .1); m.door(1.0, 1.8, 2.05, "coffee_dark", "timber", 1) if t < 0 else board(m, "larung_menu", D / 2, 1.5, 1.0, 1.25, -.02, 0)
    with m.at(W / 2, D / 2, Z, turn=180): m.wall("terracotta", W, H, thick=.1)
    m.box("coffee_dark", (0, 0, Z + H + .06), (W + .25, D + .25, .14)); m.quad("cream", (-W / 2, D / 2 - .11, Z), (W / 2, D / 2 - .11, Z), (W / 2, D / 2 - .11, Z + H), (-W / 2, D / 2 - .11, Z + H)); sign(m, "larung_sign", 0, Z + H + .48, 3.3, .58, "coffee_dark", -D / 2 - .05, .14); [m.box("metal_dark", (x, -D / 2 + .05, Z + H + .17), (.05, .05, .2), 1) for x in (-1.2, 1.2)]
    m.box("planks_warm", (0, -D / 2 - .12, Z + 1.05), (W - .4, .5, .05), along="x")
    with m.at(0, -D / 2 - .02, Z + 2.24, tilt=-68 + 90): m.box("coffee_dark", (0, -.58, 0), (W - .7, 1.16, .04), along="x"); m.box("cream", (0, -.58, -.024), (W - .85, 1.05, .01), along="x")
    [m.tube("metal", [(s * 1.35, -D / 2 - .02, Z + 1.75), (s * 1.35, -D / 2 - .85, Z + 1.92)], .012, 8, 1) for s in (-1, 1)]
    with m.at(-.75, -.55, Z + 1.05):  # espresso machine
        m.box("shelf_white", (.25, .1, -.06), (2.0, .6, .05), along="x"); m.box("metal", (0, 0, .22), (.72, .42, .3)); m.box("metal_dark", (0, -.06, .05), (.72, .5, .06)); m.box("terracotta", (0, -.215, .3), (.6, .01, .1), 1); [m.tube("metal_dark", [(x, -.25, .17), (x, -.36, .15)], .016, 8, 1) for x in (-.18, .18)]; [m.tube("cap_white", [(-.27 + i * .11, .02, .37), (-.27 + i * .11, .02, .44)], [.03, .038], 12, 1) for i in range(6)]
    for i in range(3): e = m.at(.75 + i * .13, -D / 2 - .1, Z + 1.075); e.__enter__(); m.lathe("cream", [(.03, 0), (.041, .1)], 18, 1); m.lathe("coffee_dark", [(.043, .1), (.043, .112), (.036, .118), (0, .118)], 18, 1); m.lathe("terracotta", [(.0345, .03), (.0385, .07)], 18, 1); e.__exit__(None, None, None)
    [light(m, coffee_sachet, 1, x=-1.35 + i * .038, y=-D / 2 + .02, z=Z + 2.02 - .11 * j) for i in range(6) for j in range(3)] if m.level < 2 else None
    for x in (-1.0, 0, 1.0): e = m.at(x, -D / 2 - .78, Z); e.__enter__(); m.lathe("timber", [(0, .7), (.17, .7), (.17, .74), (0, .745)], 20); [m.beam("metal_dark", (.1 * math.cos(a), .1 * math.sin(a), .7), (.19 * math.cos(a), .19 * math.sin(a), 0), .022) for a in (.8, 2.36, 3.93, 5.5)]; m.tube("metal_dark", [(.16 * math.cos(a), .16 * math.sin(a), .25) for a in np.linspace(0, 6.283, 17)], .008, 6, 1); e.__exit__(None, None, None)
    for x in (-1.1, 0, 1.1): m.tube("metal_dark", [(x, -.2, Z + 2.6), (x, -.2, Z + 2.35)], .006, 6, 1); m.tube("bulb", [(x, -.2, Z + 2.35), (x, -.2, Z + 2.27), (x, -.2, Z + 2.21)], [.015, .042, .01], 12, 1)
export_scenery("coffee_kiosk", make, dict(category="buildings", title="Coffee kiosk", brand="Kopi Larung"), ((28, 7), (205, 12)), 1.05)
