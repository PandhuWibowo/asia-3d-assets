"""The hero version of a woman who keeps a small shop: a white blouse, a red cotton apron with a pocket and a bow at the back, blue jeans, flat shoes, and short hair. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform
from wardrobe import filled
import workwear
FACE, LOOK = person("shopkeeper", "head_woman_01", age=.42, lines=.55)
def dressed():
    u = Uniform("shopkeeper", "f", FACE, "woman_stout", LOOK, tall=1.57, lift=.014, hair=("hair_bob", "#15110f")); p = u.p
    u.shoes("flat", "#2a2422").trousers("#34507a", pattern=workwear.denim(), knee=.200, foot=.172); X = u.legs["g"].X; X = X[X[:, 2] > u.waist - .20].astype(float)
    u.shirt("#e9e5dc", pockets=0, twill=False, tuck=False, long=.64, ease=.12, fit=.45, sleeve=.80, wide=.27, button="#d9d2c4", inner=[filled(X, X[:, :2].mean(0))])
    parts, wide, long = workwear.apron(p, [u.top_, u.legs]); p.extra.append(("apron", lambda p, l: parts, dict(apron=workwear.apron_cloth("#a02330", "#e6c9b8", wide, long), apron_band=workwear.apron_cloth("#8a1c28", "#8a1c28", .013, .5)))); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
