"""The hero head of a Southeast Asian man in his sixties: grey hair that recedes, white stubble, spots of age, and a face full of lines. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#8c644a", hair="#c2bfb9", pepper=.55, bunch=.0024, cards=40000, age=.78, shadow=.55, pores=1.4, freckles=.5, moles=.16, recede=9, crease=.75, lips=(.12, .10), blush=.42, brow=dict(grey=0.34, many=.62, wide=.76, hair=1.10, thick=1.0, color="#4a4542", tip=-.004, tail=.004), lash=.62, buzz=4.5, stubble=dict(long=.75, cheeks=.30, many=2600), iris=("#1a100b", "#4a2f1c"), white="#c2b4a4", veins=1.5, rest={"smile": .14},
    sculpt=((.21, .50, .065, .075, (-.8, -1.6, 0)), (.255, .62, .06, .05, (.6, .5, 0)), (.150, .672, .055, .018, (0, 1.1, -.4)), (.150, .645, .060, .016, (0, -.9, 0)), (.23, .33, .055, .050, (1.3, .2, -1.8)), (.145, .752, .070, .020, (0, 1.0, -1.1)), (0, .600, .032, .032, (0, 0, -.6)), (.28, .84, .06, .06, (-1.1, 0, 0))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .092, 1.10), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_04", "m", LOOK)
