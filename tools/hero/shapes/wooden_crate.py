"""Fruit crate: thin rough boards nailed to four corner posts."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "lib"))
from crafted import *
def crate(m, w=.62, d=.46, h=.294):
    R = np.random.default_rng(12); k = 100
    for x in (-1, 1):
        for y in (-1, 1): plank(m, "planks_old", (x * (w / 2 - .032), y * (d / 2 - .032), h / 2), (.036, .036, h - .004 + R.uniform(-.004, .003)), "z", k, r=.0022, worn=2.5, saw=.0003); k += 1
    wide = (d - .034) / 6
    for i in range(6): plank(m, "planks_warm", (R.uniform(-.003, .003), -d / 2 + .017 + wide * (i + .5) + R.uniform(-.0015, .0015), .0165), (w - .030, wide - R.uniform(.006, .012), .011), "x", k, r=.0013, cup=R.uniform(-.0012, .0012), bow=R.uniform(-.002, .002), worn=2.5, saw=.0004); k += 1
    for j in range(3):
        z = .052 + j * .0945
        for s in (-1, 1):
            t = R.uniform(-.0022, .0022); H = R.uniform(.074, .083); plank(m, "planks_warm", (R.uniform(-.002, .002), s * (d / 2 - .0068), z + t), (w + R.uniform(-.004, .003), .0125, H), "x", k, r=.0014, cup=R.uniform(-.0008, .0014) * -s, twist=R.uniform(-.012, .012), skew=R.uniform(-.0015, .0015), worn=3., saw=.0005); k += 1
            for x in (-1, 1):
                for q in (-1, 1): nail(m, (x * (w / 2 - .032 + R.uniform(-.006, .006)), s * (d / 2 - .0004), z + t + q * H * R.uniform(.22, .34)), (0, s, 0), .0034, .0002, k * 9 + x * 3 + q)
            t = R.uniform(-.0022, .0022); H = R.uniform(.074, .083); plank(m, "planks_warm", (s * (w / 2 - .0068), R.uniform(-.0015, .0015), z + t), (.0125, d - .029, H), "y", k, r=.0014, cup=R.uniform(-.0008, .0014) * -s, twist=R.uniform(-.012, .012), worn=3., saw=.0005); k += 1
            for y in (-1, 1):
                for q in (-1, 1): nail(m, (s * (w / 2 - .0004), y * (d / 2 - .034 + R.uniform(-.004, .004)), z + t + q * H * R.uniform(.22, .34)), (s, 0, 0), .0034, .0002, k * 9 + y * 3 + q)
clear_scene()
export_scenery("wooden_crate", crate, dict(category="market", title="Wooden crate"), ((32, 20), (205, 16)), 1.0)
