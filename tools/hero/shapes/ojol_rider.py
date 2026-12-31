"""The hero version of the rider of a motorcycle taxi: a green jacket with dark shoulders, a zip, and bands that reflect light, an open helmet with its visor pushed up, dark trousers, and sneakers. An invented person, no brand."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform
from wardrobe import filled
import rider
FACE, LOOK = person("ojol_rider", "head_man_03", age=.38, lines=.5)
LONG = .67
def dressed():
    u = Uniform("ojol_rider", "m", FACE, "man_slim", LOOK, tall=1.69, lift=.026); p = u.p
    u.shoes("sneaker", "#2b2e33", sole="#d9d5cb", lace="#c9c6bd", dust=.45).trousers("#24272d", knee=.215, foot=.180); X = u.legs["g"].X; X = X[X[:, 2] > u.waist - .20].astype(float)
    u.shirt("#0c8a3d", pattern=rider.panelled(LONG, .40), twill=False, tuck=False, long=LONG, ease=.20, fit=.10, sleeve=1.03, cuff=.055, wide=.28, stand=.042, fold=0, pockets=0, rows=0, inner=[filled(X, X[:, :2].mean(0))]); u.top_["paint"].update(thread=.34, rough=.62, crumple=.16, slub=.12)
    zip_ = rider.zipper(p, u.top_, .006, LONG - .080); p.extra.append(("zip", lambda p, l: zip_, rider.zip_pictures()))
    h = rider.OpenHelmet(*p.skull, p.skin_of_head); p.look["under"] = h.under; p.extra.append(("helmet", lambda p, l: h.parts(p.eyes, p.at["head"]), h.pictures())); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
