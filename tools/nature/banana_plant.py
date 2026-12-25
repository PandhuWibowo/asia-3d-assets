"""Clump of banana plants with a hanging bunch of fruit."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def leaf(m, base, yaw, pitch, L, W, bend):
    n, k = (16 >> m.level), (6, 4, 2)[m.level]; p = np.array(base, float); a = pitch; d = np.array([math.cos(yaw), math.sin(yaw), 0]); s = np.array([-math.sin(yaw), math.cos(yaw), 0]); V, UV, F = [], [], []; stalk = [p.copy()]
    for j in range(4): p = p + (d * math.cos(a) + np.array([0, 0, 1]) * math.sin(a)) * L * .05; stalk.append(p.copy()); a -= bend * .04
    m.tube("banana_stem", stalk, np.linspace(.05, .022, 5), 8, 0, False)
    for j in range(n + 1):
        t = j / n; up = np.array([0, 0, 1]) * math.cos(a) - d * math.sin(a); f = .16 + .1 * math.sin(t * 6)
        for i in range(k + 1): q = i / k * 2 - 1; V.append(p + s * q * W / 2 * math.cos(abs(q) * f * 2) + up * (abs(q) * W * .5 * .3 - q * q * W * .22 * t) + (0, 0, .015 * math.sin(j * 2.1) * abs(q))); UV.append((i / k, t))
        p = p + (d * math.cos(a) + np.array([0, 0, 1]) * math.sin(a)) * L / n; a -= bend / n
    m.mesh("leaf_banana", V, [(j * (k + 1) + i, (j + 1) * (k + 1) + i, (j + 1) * (k + 1) + i + 1, j * (k + 1) + i + 1) for j in range(n) for i in range(k)], UV, smooth=False)
def make(m):
    r = m.rng
    for x, y, H, n in ((0, 0, 3.0, 9), (.75, .5, 2.1, 7), (-.65, .55, 1.4, 6), (-.4, -.65, .7, 4)):
        lean = r.normal(0, .07, 2); T = [(x + lean[0] * t * H, y + lean[1] * t * H, H * t) for t in np.linspace(0, 1, 7)]; q = .1 + H * .02; m.tube("banana_stem", T, [q * 1.3, q * 1.1, q, q * .95, q * .9, q * .8, q * .55], 14)
        for i in range(n): k = i / n; leaf(m, T[-1], i * 2.39996 + r.normal(0, .2) + x * 3, 1.42 - .95 * k, (1.0 + H * .42) * r.uniform(.85, 1.1), .32 + H * .1, 1.0 + 1.1 * k + r.uniform(-.1, .2))
        if H == 3.0:
            top = np.array(T[-1]); B = [top, top + (.25, -.3, .12), top + (.42, -.5, -.12), top + (.46, -.55, -.6), top + (.46, -.55, -1.15)]; m.tube("banana_stem", B, [.045, .04, .035, .03, .02], 8)
            for h in range(6):
                c = top + (.46, -.55, -.32 - h * .115); R = .15 - h * .012
                for i in range(13): a = i / 13 * 6.283 + h * .3; o = np.array([math.cos(a), math.sin(a), 0]); m.tube("banana_fruit", [c + o * .03, c + o * R * .85 + (0, 0, .005), c + o * R * 1.1 + (0, 0, .07), c + o * R * 1.08 + (0, 0, .13)], [.012, .02, .02, .006], 6, 1)
            e = m.at(*(top + (.46, -.55, -1.42))); e.__enter__(); m.lathe("banana_flower", [(.001, -.14), (.05, -.07), (.085, .06), (.07, .18), (.02, .27)], 14); e.__exit__(None, None, None)
export_scenery("banana_plant", make, dict(category="nature", title="Banana plants"))
