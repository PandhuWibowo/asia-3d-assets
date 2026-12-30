"""The hero head of a South Asian woman in her thirties: brown skin, large eyes, full brows, and hair of a few millimetres, so that every hairstyle fits. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#946a50", hair="#0d0908", age=.18, lines=.5, pores=1.05, freckles=.3, moles=.12, crease=1.1, lips=(.24, .30), blush=.52, brow=dict(many=.88, wide=.60, hair=.84, thick=.88, arch=.006, tip=.005), lash=1.2, lashes=1.3, buzz=5.5, down=1.1, iris=("#140a06", "#50301a"), rest={"smile": .13},
    sculpt=((.135, .757, .055, .018, (0, -.9, 0)), (0, .43, .066, .042, (0, .6, 0)), (.25, .62, .07, .055, (.3, .5, 0)), (.112, .442, .030, .030, (0, 0, .8))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .086, 1.06), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .070, .235)
if __name__ == "__main__": release_head("head_woman_03", "f", LOOK)
