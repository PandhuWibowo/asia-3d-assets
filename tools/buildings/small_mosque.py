"""Neighbourhood prayer house (musholla) with a dome and a small minaret."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def arch(w, h, n=10): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(t) * (1 if t < 1.571 else 1), h - w * .62 + w * .62 * math.sin(t) ** .85) for t in np.linspace(0, math.pi, n)]
def opening(m, x, z, w, h, mat="window_glass", frame="dome_green"):
    n = 14 if m.level < 2 else 6; A, B = arch(w, h, n), arch(w + .2, h + .13, n); m.mesh(mat, [(x + p[0], -.02, z + p[1]) for p in A], [range(len(A))], A); k = len(A)
    V = [(x + p[0], -.07, z + p[1]) for p in A] + [(x + p[0], -.07, z + p[1]) for p in B] + [(x + p[0], 0, z + p[1]) for p in B] + [(x + p[0], -.02, z + p[1]) for p in A]
    m.mesh(frame, V, [q for i in range(k) for j in [(i + 1) % k] for q in ((i, k + i, k + j, j), (k + i, 2 * k + i, 2 * k + j, k + j), (3 * k + i, i, j, 3 * k + j))], [(v[0], v[2]) for v in V], 0)
    if mat == "window_glass": [m.box("frame_white", (x + s * w / 6, -.035, z + h * .45), (.03, .03, h * .88), 1) for s in (-1, 1)]; [m.box("frame_white", (x, -.035, z + h * q), (w * .96, .03, .03), 1) for q in (.25, .5)]
def dome(m, r, mat): m.lathe(mat, [(r * a, r * b) for a, b in ((.97, 0), (1.03, .12), (1.06, .28), (1.03, .48), (.93, .68), (.76, .87), (.54, 1.03), (.31, 1.15), (.12, 1.24), (.035, 1.32))], 40); m.lathe("gold_dome", [(r * .03, r * 1.3), (r * .03, r * 1.42), (r * .08, r * 1.47), (r * .03, r * 1.53), (r * .055, r * 1.57), (r * .015, r * 1.62), (r * .012, r * 1.75)], 12)
def make(m):
    S, Z, H = 8.0, .5, 3.9; m.box("concrete", (0, -.6, .13), (S + 1.6, S + 2.8, .26)); m.box("floor_tiles", (0, -.7, .38), (S + .6, S + 2.0, .24)); m.box("concrete", (0, -S / 2 - 2.0, .2), (3.2, .6, .12)); m.box("concrete", (0, -S / 2 - 1.95, .07), (3.2, 1.1, .14))
    for t in range(4):
        with m.at(turn=90 * t), m.at(-S / 2, -S / 2, Z):
            m.wall("wall_white", S, H, thick=.2); m.box("wall_b", (S / 2, -.02, .35), (S + .08, .05, .7)); m.box("dome_green", (S / 2, -.05, H - .35), (S + .2, .12, .12)); [m.box("wall_white", (x, -.05, H / 2), (.35, .14, H)) for x in (.17, S - .17)]
            if t == 0: opening(m, S / 2, 0, 1.7, 2.75, "timber"); m.box("gold_dome", (S / 2, -.03, 1.2), (.03, .04, 2.3), 1)
            for x in ((1.5, S - 1.5) if t == 0 else (1.6, S / 2, S - 1.6)): opening(m, x, .95, 1.0, 1.9)
    m.box("concrete", (0, 0, Z + H + .08), (S + .9, S + .9, .18)); z = Z + H + .17
    for t in range(4):
        with m.at(turn=90 * t): m.box("wall_white", (0, -S / 2 - .25, z + .22), (S + .66, .14, .44)); [m.box("wall_white", (x, -S / 2 - .25, z + .54), (.36, .14, .22), 1) for x in np.linspace(-S / 2, S / 2, 11)]
    for s in (-1, 1): m.tube("wall_white", [(s * 2.3, -S / 2 - 1.35, Z), (s * 2.3, -S / 2 - 1.35, Z + 2.7)], .15, 20); m.box("concrete", (s * 2.3, -S / 2 - 1.35, Z + .1), (.42, .42, .2)); m.box("dome_green", (s * 2.3, -S / 2 - 1.35, Z + 2.66), (.42, .42, .1))
    m.box("wall_white", (0, -S / 2 - .8, Z + 2.85), (5.4, 1.75, .3)); m.box("dome_green", (0, -S / 2 - 1.69, Z + 2.85), (5.44, .06, .12)); m.text("sign_text", "MUSHOLLA", .01, -90, 0) if False else None
    m.tube("wall_white", [(0, 0, z), (0, 0, z + 1.0)], 2.25, 40, uv=2.5); [m.tube("dome_green", [(0, 0, z + q), (0, 0, z + q + .1)], 2.33, 40) for q in (.0, .95)]
    for k in range(12):
        with m.at(0, 0, z + .25, turn=30 * k), m.at(0, -2.235, 0): opening(m, 0, 0, .42, .62)
    with m.at(0, 0, z + 1.05): dome(m, 2.15, "dome_green")
    with m.at(S / 2 + 1.7, S / 2 - 1.2):
        m.box("concrete", (0, 0, .2), (2.1, 2.1, .4)); m.box("wall_white", (0, 0, 4.2), (1.5, 1.5, 7.7)); [m.box("dome_green", (0, 0, q), (1.6, 1.6, .12)) for q in (3.0, 5.6)]; m.box("concrete", (0, 0, 8.12), (2.3, 2.3, .18))
        for t in range(4):
            with m.at(turn=90 * t): opening(m, 0, 0, .1, .2) if False else None; e = m.at(0, -.75, 0); e.__enter__(); [opening(m, 0, q, .5, 1.1) for q in (3.7, 6.2)]; e.__exit__(None, None, None); m.box("wall_white", (0, -1.07, 8.5), (2.2, .08, .1)); [m.box("wall_white", (x, -1.07, 8.33), (.06, .06, .3), 1) for x in np.linspace(-1.03, 1.03, 9)]; m.box("wall_white", (-.5, -.5, 9.15), (.18, .18, 1.9)); m.tube("metal", [(0, -.55, 9.4), (0, -.62, 9.4), (0, -.95, 9.4)], [.05, .06, .2], 16, 1)
        m.box("concrete", (0, 0, 10.15), (1.6, 1.6, .14)); e = m.at(0, 0, 10.2); e.__enter__(); dome(m, .68, "dome_green"); e.__exit__(None, None, None)
export_scenery("small_mosque", make, dict(category="buildings", title="Neighbourhood mosque (musholla)"))
