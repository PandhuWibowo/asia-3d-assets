"""The hero head of a Southeast Asian man in his twenties: skin with pores, wet eyes, single lashes and brows, and hair of a few millimetres. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head
LOOK = dict(skin="#a57d5e", hair="#0f0c0b", age=.12, shadow=.9, pores=1.15, freckles=.4, moles=.12, lips=(.18, .20), blush=.36, brow=dict(many=.72, wide=.66, hair=.86, thick=.92, tip=.012), lash=.86,
    sculpt=((.060, .566, .026, .030, (1.5, .3, 0)), (0, .665, .030, .050, (0, -1.1, 0)), (0, .600, .030, .030, (0, -.4, -.3)), (0, .43, .085, .055, (0, .9, 0)), (.255, .62, .07, .06, (.9, .4, 0)), (.27, .36, .07, .07, (1.4, 0, 0)), (.11, .793, .10, .022, (0, 1.1, 0)), (.135, .760, .055, .016, (0, -.8, 0)), (.112, .442, .030, .030, (.3, 0, 1.0))))
VIEWS, STAGE = ((-24, 3, 0, -.045, .062, .80), (90, 3)), portrait
CLOSE = (-14, 2, -.030, -.10, .078, .235)
if __name__ == "__main__": release_head("head_man_01", "m", LOOK)
