"""The hero head of a Southeast Asian man in his twenties: skin with pores, wet eyes, single lashes and brows, and hair of a few millimetres. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#a57d5e", hair="#0f0c0b", age=.12, lines=.5, shadow=.9, pores=1.2, freckles=.4, moles=.12, lips=(.18, .20), blush=.36, brow=dict(many=.80, wide=.68, hair=.86, thick=.94, tip=.012), lash=.86, iris=("#150b07", "#54301a"),
    sculpt=((0, .665, .030, .050, (0, -.5, 0)), (0, .43, .085, .055, (0, .5, 0)), (.27, .36, .07, .07, (.6, 0, 0)), (.11, .793, .10, .022, (0, .5, 0)), (.135, .760, .055, .016, (0, -.6, 0)), (.112, .442, .030, .030, (.2, 0, .8))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .092, 1.10), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_01", "m", LOOK)
