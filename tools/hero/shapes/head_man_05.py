"""The hero head of an old South Asian man in his seventies: white hair, a full white beard, grey bushy brows, and deep lines. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#694635", hair="#b9b4aa", age=1.0, shadow=.4, pores=1.5, freckles=.35, moles=.14, recede=7, crease=.9, lips=(.26, .06), blush=.35, brow=dict(grey=0.62, many=1.10, wide=1.05, hair=1.35, thick=1.10, color="#6b635b", tip=-.002), lash=.70, buzz=8.5, beard=dict(many=9000, long=11., color="#b3ada3"), iris=("#130b07", "#3c2414"), white="#bcab98", veins=1.7, rest={"smile": .12},
    sculpt=((.21, .52, .065, .075, (-.9, -1.9, 0)), (.255, .63, .06, .05, (.7, .8, 0)), (.150, .672, .055, .018, (0, 1.4, -.6)), (.150, .645, .060, .016, (0, -1.1, 0)), (.145, .752, .070, .020, (0, 1.2, -1.3)), (.11, .793, .10, .024, (0, .8, 0)), (0, .600, .034, .034, (0, .2, -.8)), (.28, .84, .06, .06, (-1.6, 0, 0))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .092, 1.10), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_05", "m", LOOK)
