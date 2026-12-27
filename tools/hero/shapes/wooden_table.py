"""Plank dining table: five boards that have shrunk apart a little, pegged to a frame with aprons and an H stretcher."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lib"))
from crafted import *
def table(m, w=1.4, d=.8, h=.75):
    R = np.random.default_rng(3); cut = np.r_[0, np.cumsum(R.uniform(.92, 1.08, 5))]; cut = -d / 2 + d * cut / cut[-1]; gap = .0026
    for i in range(5):
        a, b = cut[i], cut[i + 1]; top = 0 if i in (0, 4) else 1; plank(m, "planks_warm", (R.uniform(-.001, .001), (a + b) / 2, h - .018), (w + R.uniform(-.002, .001), b - a - gap, .036), "x", i, r=.0035, cup=R.uniform(-.0008, .0008), bow=R.uniform(-.0009, .0009), worn=1.4)
        for s in (-1, 1):
            for y in (a + (b - a) * .27, b - (b - a) * .27): peg(m, "timber", (s * (w / 2 - .10), y, h + .0001), (0, 0, 1), .0062, .0007, i * 7 + s)
    X, Y = w / 2 - .08, d / 2 - .07
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        bar(m, "timber", (x * X, y * Y, 0), (x * X, y * Y, h - .0365), .064, r=.0042, seed=20 + i, taper=.80, worn=1.6)
        for z in (h - .060, h - .098): peg(m, "planks_warm", (x * (X + .0315), y * Y, z), (x, 0, 0), .0045, .0005, i + 3); peg(m, "planks_warm", (x * X, y * (Y + .0315), z - .010), (0, y, 0), .0045, .0005, i + 9)
    for s in (-1, 1):
        plank(m, "timber", (0, s * (Y - .002), h - .0815), (2 * X - .060, .024, .090), "x", 30 + s, r=.003, bow=.0008 * s, worn=.8); plank(m, "timber", (s * (X - .002), 0, h - .0815), (.024, 2 * Y - .060, .090), "y", 34 + s, r=.003, worn=.8)
        plank(m, "timber", (s * X * .993, 0, .165), (.032, 2 * Y - .044, .046), "y", 40 + s, r=.004, worn=2.2); plank(m, "planks_warm", (s * (X * .993 + .0165), 0, .165), (.010, .030, .020), "x", 50 + s, r=.0015, worn=0)  # the tenon of the long stretcher comes through
    plank(m, "timber", (0, 0, .165), (2 * X * .993 - .030, .044, .032), "x", 44, r=.004, bow=-.0015, worn=2.4)
clear_scene()
export_scenery("wooden_table", table, dict(category="furniture", title="Wooden table"), ((30, 16), (90, 4)), 1.0, True, exposure=-.1)
