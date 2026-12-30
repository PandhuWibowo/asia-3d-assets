"""The hero version of a civil servant: a khaki office uniform with two chest pockets, shoulder straps, a staff card on its ribbon, a black belt, and leather shoes. An invented person; name, card, and badges are invented too."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform, crest
KHAKI = "#a08152"
FACE, LOOK = person("civil_servant_man", "head_man_01", age=.22, lines=.6, hairy=.35, tan=.10, buzz=8., fade=.75, fade_mm=44.)
def dressed():
    u = Uniform("civil_servant_man", "m", FACE, "man_average", LOOK, tall=1.69, hair=("side_part", "#17110e")); p = u.p
    u.shoes("derby", "#14110f").shirt(KHAKI, button="#7a6238").trousers(KHAKI, knee=.218, foot=.190); u.belt("#15120f", buckle="frame", metal="#c9b06a").straps(KHAKI)
    u.name("HENDRA W.", "#17171a", "#f2eee2").pin(lambda c: crest(c, "#c49a3c", "#5b3b12")).badge(lambda c: crest(c, "#e0b84a", "#24406e", "#24406e"), side="l").card("#27446f", "HENDRA W.", "STAFF"); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
