"""Open market stall: slanted display table, crates, and a tarp on bamboo poles."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
if FINE: PLAIN.update(tomato=("#b9230f", 0, .30, {}), lime=("#5a7d1c", 0, .40, {}), orange_fruit=("#df6c0f", 0, .40, {}), lemon=("#dcb51c", 0, .38, {}), mangosteen=("#35101f", 0, .46, {}), avocado=("#26401a", 0, .44, {}), calyx=("#4d7a28", 0, .62, {}))
FRUIT = dict(  # outline (radius, height) in units of the size, how far it lies on its side, what it wears on top
    tomato=([(.001, -.80), (.36, -.84), (.74, -.60), (.97, -.18), (1, .08), (.88, .46), (.60, .71), (.30, .75), (.12, .67), (.001, .61)], 25, "star"), lime=([(.001, -1.16), (.12, -1.06), (.46, -.84), (.84, -.44), (.96, 0), (.84, .44), (.46, .84), (.13, 1.04), (.001, 1.10)], 90, None),
    orange_fruit=([(.001, -.90), (.10, -.93), (.45, -.84), (.82, -.50), (.98, -.10), (.98, .12), (.80, .54), (.44, .84), (.12, .92), (.001, .86)], 40, "button"), lemon=([(.001, -1.26), (.10, -1.22), (.17, -1.08), (.50, -.80), (.84, -.40), (.93, 0), (.84, .42), (.50, .82), (.20, 1.06), (.12, 1.16), (.001, 1.18)], 90, None),
    mangosteen=([(.001, -.90), (.40, -.86), (.78, -.56), (.97, -.12), (.98, .14), (.82, .54), (.48, .82), (.001, .88)], 20, "cap"), avocado=([(.001, -1.02), (.36, -.94), (.74, -.64), (.92, -.20), (.84, .26), (.60, .68), (.42, .98), (.24, 1.18), (.001, 1.24)], 90, None))
def fruit(m, kind, R, r, seg):
    line, lie, top = FRUIT[kind]
    with m.at(0, 0, 0, r.uniform(0, 360), lie + r.uniform(-22, 22)):
        s = R * r.uniform(.92, 1.06); m.lathe(kind, [(a * s, z * s) for a, z in line], seg)
        if not top or seg < 14: return
        if top == "button": m.tube("calyx", [(0, 0, .84 * s), (0, 0, .885 * s)], [.085 * s, .06 * s], 8); return
        n, long, wide, z = (5, .62, .13, .69) if top == "star" else (4, .56, .26, .86); m.tube("calyx", [(0, 0, (z - .06) * s), (.03 * s, .02 * s, (z + .20) * s)], [.07 * s, .055 * s], 7)
        for i in range(n):  # sepals, thin and bent
            t = 2 * math.pi * i / n + r.uniform(-.15, .15); u, v = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0)); q = [(0, .6), (.35, 1.), (.7, .72), (1, .04)]; lift = lambda a: z + .02 + (.10 * a - .30 * a * a if top == "star" else -.10 * a * a); pts = [tuple(s * (u * long * a + v * wide * w * k + np.array((0, 0, lift(a) + (.05 if top == "cap" else .02) * (k == 0))))) for a, w in q for k in (-1, 0, 1)]
            m.mesh("calyx", pts, [f for j in range(3) for f in ((j * 3, j * 3 + 3, j * 3 + 4, j * 3 + 1), (j * 3 + 1, j * 3 + 4, j * 3 + 5, j * 3 + 2))][::1], [(p[0], p[1]) for p in pts], 0, None, True); m.mesh("calyx", [(p[0], p[1], p[2] - .035 * s) for p in pts], [f[::-1] for j in range(3) for f in ((j * 3, j * 3 + 3, j * 3 + 4, j * 3 + 1), (j * 3 + 1, j * 3 + 4, j * 3 + 5, j * 3 + 2))], [(p[0], p[1]) for p in pts], 0, None, True)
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
            R = .05 if k % 2 else .042
            if FINE:
                kind = tuple(FRUIT)[k]; m.box("timber", (cx, cy, .035), (w - .03, d - .03, .02), along="x")
                for low, seg in ((.075, 12), (.128, 20)):
                    for i, x in enumerate(np.arange(-w / 2 + .055 + (.5 * R if low < .1 else 0), w / 2 - .045, R * 1.94)):
                        for y in np.arange(-d / 2 + .06 + (R * .9 if i % 2 else 0) * (low > .1), d / 2 - .045, R * 1.94):
                            with m.at(cx + x + r.normal(0, .004), cy + y + r.normal(0, .004), low + (.05 * math.cos(x / w * 3) * math.cos(y / d * 3) + r.uniform(0, .010)) * (low > .1)): fruit(m, kind, R, r, seg)
                continue
            m.box(colours[k], (cx, cy, .08), (w - .03, d - .03, .06))
            for x in np.arange(-w / 2 + .06, w / 2 - .04, R * 1.9):
                for y in np.arange(-d / 2 + .06, d / 2 - .04, R * 1.9): e = m.at(cx + x + r.normal(0, .006), cy + y + r.normal(0, .006), .13 + .05 * math.cos(x / w * 3) * math.cos(y / d * 3) + r.uniform(0, .015), r.uniform(0, 360), r.uniform(-30, 30)); e.__enter__(); m.lathe(colours[k], [(.001, -R), (R * .7, -R * .7), (R, 0), (R * .75, R * .65), (.001, R * .82)], 10, 1); e.__exit__(None, None, None)
    m.tube("metal_dark", [(0, 0, 2.38), (0, 0, 1.95)], .005, 6, 1); m.tube("bulb", [(0, 0, 1.95), (0, 0, 1.88), (0, 0, 1.82)], [.015, .04, .01], 10, 1)
    m.tube("tank_orange", [(.75, .95, 0), (.75, .95, .28)], [.13, .16], 16, 1)
export_scenery("market_stall", make, dict(category="buildings", title="Market stall"))
