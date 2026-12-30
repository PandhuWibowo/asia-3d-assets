"""The hero version of a soldier in the field uniform: an invented camouflage, a webbing belt, trousers gathered over black boots, and a green beret. An invented person of an invented army: name, pattern, and badges belong to nobody."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform, crest, pressed
import cloths, hats
CAMO = cloths.camouflage("#6b6a45", [("#b3a67c", 74., .20, 1.9), ("#3a4428", 104., .40, 1.7), ("#4a3524", 66., .24, 1.8)], cells=0)
FACE, LOOK = person("soldier", "head_man_03", age=.30, lines=.8, hairy=.45, tan=.20, buzz=3.5, fade=.8, shadow=.22); LOOK.pop("beard", None)
def dressed():
    u = Uniform("soldier", "m", FACE, "man_fit", LOOK, tall=1.72); p = u.p
    u.shoes("boot", "#12100f", shine=.55).shirt("#6b6a45", pattern=CAMO, sleeve=1.0, cuff=.062, wide=.28, button="#3b3a28").trousers("#6b6a45", pattern=CAMO, knee=.228, foot=.202, hem=.108, gather=.190); u.belt("#3a3f28", high=.046, buckle="plate", picture=pressed(), finish=(.52, .55, .55))
    u.name("ARMAN S.", "#3a3f28", "#14150f")
    s = hats.Beret(*p.skull, colour="#24402c", badge=lambda c: crest(c, "#d9b04a", "#24402c", "#24402c")); p.look["under"] = s.under; p.extra.append(("beret", lambda p, l: s.parts(p.eyes, p.at["head"]), s.pictures())); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
