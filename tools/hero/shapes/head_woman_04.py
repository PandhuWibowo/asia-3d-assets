"""The hero head of a Southeast Asian woman in her sixties: greying hair, soft lines, and a friendly face. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#a2785a", hair="#b4b0aa", pepper=.45, bunch=.0024, cards=42000, age=.70, pores=1.15, freckles=.55, moles=.16, crease=.7, lips=(.10, .24), blush=.50, brow=dict(grey=0.22, many=.42, wide=.54, hair=.80, thick=.80, color="#4d4541", tip=-.004, tail=.004), lash=.66, lashes=.85, buzz=6.0, down=1.1, iris=("#1a100b", "#4a2f1c"), white="#c6b8a9", veins=1.4, rest={"smile": .20},
    sculpt=((.20, .53, .070, .060, (.4, .6, -.9)), (.150, .672, .055, .018, (0, .9, -.4)), (.150, .645, .060, .016, (0, -.7, 0)), (.23, .33, .055, .050, (1.2, .3, -1.7)), (.145, .752, .070, .020, (0, .9, -1.0))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .086, 1.06), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .070, .235)
if __name__ == "__main__": release_head("head_woman_04", "f", LOOK)
