"""The hero head of an East Asian man in his twenties: light skin, eyes with a flat fold, and a short haircut. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#cc9e80", hair="#0e0b0a", age=.08, lines=.45, shadow=.45, pores=1.05, freckles=.15, moles=.09, crease=.18, lips=(.10, .30), blush=.52, brow=dict(many=.95, wide=.78, hair=.92, thick=1.0, arch=-.002, tip=.006), lash=.72, buzz=6.5, iris=("#120a07", "#41230f"),
    sculpt=((0, .600, .030, .030, (0, .3, .4)), (0, .43, .080, .050, (0, .3, 0)), (.24, .63, .07, .055, (.5, .6, 0)), (.135, .755, .070, .022, (0, .9, 0)), (.112, .442, .030, .030, (0, 0, .6))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .092, 1.10), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_02", "m", LOOK)
