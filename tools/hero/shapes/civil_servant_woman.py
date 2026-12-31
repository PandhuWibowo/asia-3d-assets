"""The hero version of a civil servant with a headscarf: a long khaki tunic with cuffs and a badge on the sleeve, khaki trousers, flat black shoes, and a mustard scarf over a dark cap that falls over chest and shoulders. An invented person; the badge is invented too."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from headscarf import headscarf
from uniform import Uniform, crest
from wardrobe import filled
KHAKI = "#a08152"
FACE, LOOK = person("civil_servant_woman", "head_woman_01", age=.34, lines=.5)
def dressed():
    u = Uniform("civil_servant_woman", "f", FACE, "woman_average", LOOK, tall=1.58, lift=.014); p = u.p
    u.shoes("flat", "#17130f").trousers(KHAKI, knee=.215, foot=.185); X = u.legs["g"].X; X = X[X[:, 2] > u.waist - .34].astype(float)
    u.shirt(KHAKI, pockets=0, tuck=False, long=.94, ease=.15, fit=.35, sleeve=1.03, cuff=.055, wide=.27, button="#7a6238", rows=8, inner=[filled(X, X[:, :2].mean(0))]).badge(lambda c: crest(c, "#e0b84a", "#24406e", "#24406e"), side="l")
    headscarf(p, [u.top_], "#b98428"); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
