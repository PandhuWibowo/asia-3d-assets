"""The hero version of a police officer in the everyday uniform: a short-sleeved shirt with shoulder straps, dark trousers, a belt with a plate, and a peaked cap. An invented person of an invented force: name, badges, and bars belong to nobody."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform, crest
import hats, kit
SHIRT, BROWN, GOLD = "#9a8d78", "#43301f", "#d9b04a"
FACE, LOOK = person("police_officer", "head_man_01", age=.34, lines=.8, hairy=.35, tan=.18, buzz=5., fade=.7)
def dressed():
    u = Uniform("police_officer", "m", FACE, "man_fit", LOOK, tall=1.71); p = u.p
    u.shoes("derby", "#100e0d", shine=.8).shirt(SHIRT, button="#b9ad94").trousers(BROWN, knee=.218, foot=.190); u.belt("#141210", high=.044, buckle="plate", picture=lambda c: crest(c, "#e2bd5c", "#6d4a16", "#c79c3c")).straps("#2a1f16", picture=kit.ranked("#2a1f16", 2))
    u.name("BAYU P.", "#17171a", "#f2eee2").pin(lambda c: crest(c, GOLD, "#5b3b12")).badge(lambda c: crest(c, GOLD, "#4a1a1c", "#4a1a1c"), side="l")
    s = hats.PeakedCap(*p.skull, crown=BROWN, band="#6a1a1e", cord="#c9a04a", piping="#6a1a1e", badge=lambda c: crest(c, "#e2bd5c", "#5b3b12", "#c79c3c")); p.look["under"] = s.under; p.extra.append(("cap", lambda p, l: s.parts(p.eyes, p.at["head"]), s.pictures())); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
