"""The hero head of a Southeast Asian woman in her twenties: warm skin, a few freckles, and hair of a few millimetres, so that every hairstyle fits. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#b78864", hair="#110d0b", age=.05, lines=.3, pores=.9, freckles=.35, moles=.10, crease=.85, lips=(.10, .50), blush=.66, brow=dict(many=.68, wide=.50, hair=.76, thick=.80, arch=.004, tip=.006), lash=1.12, lashes=1.25, buzz=5.5, down=.9, iris=("#150b07", "#4e2b16"), rest={"smile": .14},
    sculpt=((0, .600, .030, .030, (0, -.2, .4)), (0, .43, .070, .042, (0, .9, 0)), (.20, .54, .075, .070, (.4, .9, 0)), (.112, .442, .030, .030, (0, 0, .8))))
VIEWS, STAGE = ((-24, 3, 0, -.020, .086, 1.06), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .070, .235)
if __name__ == "__main__": release_head("head_woman_01", "f", LOOK)
