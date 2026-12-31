"""The hero version of a rice farmer: a hat plaited from bamboo, a washed blue work shirt over brown trousers, a towel around the neck, and yellow rubber boots. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform
from wardrobe import filled
import cloths, nusantara
FACE, LOOK = person("farmer", "head_man_04", age=.60, lines=.85, tan=.32, hairy=.45, veins_hand=1.0, sinews=.8)
WASHED = cloths.lurik("#6f93ab", [(0, .5, "#7b9eb5")], 1.6, "#a9bfcc")
def dressed():
    u = Uniform("farmer", "m", FACE, "man_slim", LOOK, tall=1.66); p = u.p
    u.shoes("rubber", "#c08d2c", sole="#a8782a", lining="#7a5c2a", shine=.35, dust=.75).trousers("#55483a", knee=.235, foot=.215, hem=.185, gather=.240); X = u.legs["g"].X; X = X[X[:, 2] > u.waist - .20].astype(float)
    u.shirt("#6f93ab", pattern=WASHED, twill=False, tuck=False, long=.665, ease=.17, fit=.15, sleeve=1.04, cuff=.060, wide=.29, fold=.046, button="#e6e0d0", flaps=False, pockets=1, inner=[filled(X, X[:, :2].mean(0))])
    parts, wide, long = nusantara.neck_towel(p, [u.top_]); p.extra.append(("towel", lambda p, l: parts, dict(towel=nusantara.towelling(wide=wide, long=long))))
    h = nusantara.Caping(*p.skull, p.skin_of_head); p.look["under"] = h.under; p.extra.append(("caping", lambda p, l: h.parts(p.eyes, p.at["head"]), h.pictures())); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
