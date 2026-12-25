"""Open market stall: slanted display table, crates, and a tarp on bamboo poles."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    W, D = 2.6, 1.7
    for x in (-W / 2, W / 2):
        for y, h in ((-D / 2 - .35, 2.25), (D / 2, 2.6)): m.tube("bamboo", [(x, y, 0), (x + .01, y, h * .5), (x, y, h)], [.04, .038, .034], 12); [m.tube("bamboo", [(x, y, z), (x, y, z + .02)], .044, 12, 2) for z in np.arange(.35, h, .42)]
    for y, z in ((-D / 2 - .35, 2.2), (D / 2, 2.55)): m.tube("bamboo", [(-W / 2 - .3, y, z), (W / 2 + .3, y, z)], .03, 10)
    for x in (-W / 2, W / 2): m.tube("bamboo", [(x, -D / 2 - .5, 2.17), (x, D / 2 + .15, 2.57)], .028, 10, 1)
    n = 12 if m.level < 2 else 6; V, UV, F = [], [], []; a = W / 2 + .35
    for i in range(n + 1):
        for j in range(n + 1): u, v = i / n, j / n; V.append((-a + 2 * a * u, -D / 2 - .75 + v * (D + 1.1), 2.17 + .47 * v - .09 * math.sin(np.pi * ((u * 2) % 1)) * math.sin(np.pi * v) - (.05 * (1 + math.sin(u * 25)) + .05 if j == 0 else 0))); UV.append((u, v))
    for i in range(n):
        for j in range(n): q = i * (n + 1) + j; c = "tarp_blue" if i % 4 < 2 or n == 6 else "tarp_orange"; f = [V[q], V[q + n + 1], V[q + n + 2], V[q + 1]]; m.mesh(c, f, [(0, 1, 2, 3)], [(0, 0)] * 4); m.mesh(c, [(p[0], p[1], p[2] - .008) for p in f[::-1]], [(0, 1, 2, 3)], [(0, 0)] * 4)
    for x in (-W / 2 + .12, 0, W / 2 - .12): m.box("planks_old", (x, -D / 2, .31), (.07, .07, .62)); m.box("planks_old", (x, D / 2 - .35, .43), (.07, .07, .86))
    with m.at(0, -.17, .76, tilt=11):
        for i in range(7): m.box("planks_warm", (0, -.6 + i * .2, 0), (W, .185, .03), along="x")
        m.box("planks_old", (0, -.72, .05), (W, .03, .13), along="x"); colours = ("cloth_red", "leaf_grass", "tank_orange", "banana_fruit", "banana_flower", "coconut"); r = np.random.default_rng(4)
        for k in range(6):
            cx, cy = -.86 + (k % 3) * .86, -.36 + (k // 3) * .62; w, d = .76, .52
            for s in (-1, 1): m.box("timber", (cx, cy + s * d / 2, .1), (w, .018, .17), along="x"); m.box("timber", (cx + s * w / 2, cy, .1), (.018, d, .17), along="y")
            m.box(colours[k], (cx, cy, .08), (w - .03, d - .03, .06)); R = .05 if k % 2 else .042
            for x in np.arange(-w / 2 + .06, w / 2 - .04, R * 1.9):
                for y in np.arange(-d / 2 + .06, d / 2 - .04, R * 1.9): e = m.at(cx + x + r.normal(0, .006), cy + y + r.normal(0, .006), .13 + .05 * math.cos(x / w * 3) * math.cos(y / d * 3) + r.uniform(0, .015), r.uniform(0, 360), r.uniform(-30, 30)); e.__enter__(); m.lathe(colours[k], [(.001, -R), (R * .7, -R * .7), (R, 0), (R * .75, R * .65), (.001, R * .82)], 10, 1); e.__exit__(None, None, None)
    m.tube("metal_dark", [(0, 0, 2.38), (0, 0, 1.95)], .005, 6, 1); m.tube("bulb", [(0, 0, 1.95), (0, 0, 1.88), (0, 0, 1.82)], [.015, .04, .01], 10, 1)
    m.tube("tank_orange", [(.75, .95, 0), (.75, .95, .28)], [.13, .16], 16, 1)
export_scenery("market_stall", make, dict(category="buildings", title="Market stall"))
