"""Plain wooden chair: a hollowed seat of four boards, three bent slats, and pegged joints."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lib"))
from crafted import *
def chair(m, W=.42, D=.42, H=.45):
    R = np.random.default_rng(8); cut = np.r_[0, np.cumsum(R.uniform(.93, 1.07, 4))]; cut = -D / 2 + D * cut / cut[-1]
    for i in range(4):
        a, b = cut[i], cut[i + 1]; mid = (a + b) / 2
        def hollow(l, w, t, mid=mid): y = w + mid; k = np.exp(-((np.abs(l) - .085) / .075) ** 2) * np.clip(1 - ((y - .015) / .19) ** 2, 0, 1) * .0075; return l, w, t - k * np.clip(t / .012, 0, 1) - .0035 * np.clip(-(y + D / 2 - .035) / .035, 0, 1) ** 2 * np.clip(t / .012, 0, 1)
        plank(m, "planks_warm", (R.uniform(-.0008, .0008), mid, H - .012), (W, b - a - .0024, .024), "x", 60 + i, r=.0038, cup=R.uniform(-.0005, .0005), worn=1.8, shape=hollow, step=.010)
        for s in (-1, 1): peg(m, "timber", (s * .186, mid, H + .0001), (0, 0, 1), .0050, .0006, i * 5 + s)
    back = lambda z: .19 + (z - H) * .16
    for i, s in enumerate((-1, 1)):
        bar(m, "timber", (s * .185, -.18, 0), (s * .185, -.18, H - .0245), .040, r=.0036, seed=70 + i, taper=.82, worn=2.)
        def rear(l, w, t): z = l + .461; q = np.clip((z - H) / .05 + .5, 0, 1); return l, w, t
        bar(m, "timber", (s * .185, .200, 0), (s * .185, .190, H - .0245), .040, r=.0036, seed=72 + i, taper=.84, worn=2.); bar(m, "timber", (s * .185, .190, H - .030), (s * .185, back(.922), .922), .040, .032, r=.0052, seed=74 + i, worn=2.)
        plank(m, "timber", (s * .185, .005, H - .049), (.022, .345, .050), "y", 78 + i, r=.003, worn=.8); plank(m, "timber", (s * .185, .008, .205), (.021, .350, .031), "y", 80 + i, r=.0036, worn=2.2)
        for y, z in ((-.18, H - .040), (-.18, H - .060), (.19, H - .049), (.193, .205)): peg(m, "planks_warm", (s * .2051, y, z), (s, 0, 0), .0036, .0005, i + 4)
    for i, (y, z, h) in enumerate(((-.18, H - .049, .050), (.19, H - .049, .050), (.004, .205, .031))): plank(m, "timber", (0, y, z), (.338, .021, h), "x", 84 + i, r=.003, worn=1.2)
    for i, (z, h) in enumerate(((.878, .078), (.705, .052), (.565, .052))):  # bent to the shape of a back
        def bent(l, w, t): return l, w, t + .013 * (1 - (l / .165) ** 2)
        with m.at(0, back(z), z, 0, -9.1): plank(m, "timber", (0, 0, 0), (.338, .017, h), "x", 90 + i, r=.0050 if i == 0 else .0036, worn=1.8, shape=bent, step=.010)
        for s in (-1, 1): peg(m, "planks_warm", (s * .185, back(z) - .0160, z), (0, -1, .16), .0036, .0005, i + 6)
clear_scene()
export_scenery("wooden_chair", chair, dict(category="furniture", title="Wooden chair"), ((30, 14), (210, 14)), 1.0, True, exposure=-.1)
