"""The hero head of an East Asian woman in her twenties: fair skin, a flat fold above the eyes, and hair of a few millimetres, so that every hairstyle fits. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#cfa088", hair="#0f0b0a", age=.04, lines=.25, pores=.85, freckles=.12, moles=.07, crease=.40, lips=(.06, .52), blush=.72, brow=dict(many=.74, wide=.50, hair=.74, thick=.80, arch=-.002, tip=.003), lash=1.0, lashes=1.15, buzz=5.5, down=.9, iris=("#130a07", "#44250f"), rest={"smile": .12},
    sculpt=((0, .600, .028, .028, (0, .2, .5)), (0, .43, .060, .038, (0, .5, 0)), (.24, .63, .07, .055, (.3, .7, 0)), (.135, .755, .070, .022, (0, .6, 0)), (.112, .442, .030, .030, (0, 0, .8))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .086, 1.06), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .070, .235)
if __name__ == "__main__": release_head("head_woman_02", "f", LOOK)
