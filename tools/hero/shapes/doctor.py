"""The hero version of a doctor: a white coat with lapels, open over a light blue shirt, dark blue trousers, flat shoes, and a stethoscope around the neck. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, standing
from cast import person
from uniform import Uniform
FACE, LOOK = person("doctor", "head_woman_01", age=.24, lines=.45, hairline=[(0, 2), (25, 3), (45, 10), (58, 13), (70, 6), (80, 0), (180, 0)])
def dressed():
    u = Uniform("doctor", "f", FACE, "woman_average", LOOK, tall=1.61, lift=.014, hair=("tied_back", "#17110f")); p = u.p
    u.shoes("flat", "#3a2a22").shirt("#7fb0b8", pockets=0, button="#e6f0f0", ease=.09).trousers("#22314a", knee=.200, foot=.172)
    u.coat("#eeefee", pockets=[(1, .060, .190, .070, .235), (-1, .060, .190, .070, .235), (1, .070, .165, .470, .590)], buttons=(.52, .42, .32), over_short=True, ease=.22, wide=.27, sleeve=1.10).stethoscope(); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
