"""The hero version of a tax officer: a navy shirt with long sleeves, sand-coloured trousers, a brown belt, leather shoes, and a staff card on a yellow ribbon. An invented person; the name and the card are invented too."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform
FACE, LOOK = person("tax_officer", "head_man_02", age=.20, lines=.55, hairy=.30, buzz=7., fade=.35)
def dressed():
    u = Uniform("tax_officer", "m", FACE, "man_average", LOOK, tall=1.70, hair=("hair_textured_fringe", "#15100e")); p = u.p
    u.shoes("derby", "#3a2416", sole="#241810", shine=.6).shirt("#1f2f52", sleeve=1.0, cuff=.060, wide=.27, pockets=0, button="#e8e4da").trousers("#a79a82", knee=.214, foot=.186); u.belt("#3a2418", buckle="frame", metal="#c4bfb2")
    u.card("#d8a420", "KEVIN L.", "PETUGAS PAJAK", stripes=()); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
