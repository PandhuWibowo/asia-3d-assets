"""The hero head of a South Asian man in his thirties: a straight nose, strong brows, and a short dark beard. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#8e6548", hair="#0c0908", age=.30, lines=.8, shadow=.8, pores=1.3, freckles=.25, moles=.10, crease=1.05, lips=(.30, .16), blush=.45, brow=dict(many=1.15, wide=.96, hair=1.0, thick=1.05, tip=.004, gap=-.006), lash=1.05, buzz=5.5, beard=dict(many=6200, long=4.2), iris=("#140a06", "#4a2a14"),
    sculpt=((.11, .793, .10, .024, (0, .6, 0)), (.135, .757, .055, .018, (0, -1.0, 0)), (.21, .50, .07, .07, (-.5, -.7, 0)), (0, .29, .07, .05, (0, .4, 0)), (.112, .442, .030, .030, (0, 0, .6))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .092, 1.10), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_03", "m", LOOK)
