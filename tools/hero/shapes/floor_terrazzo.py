"""Marble chips of many sizes, ground flat."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from floors import *
VIEWS, STAGE = ((30, 34), (0, 55), (22, 9, 0, .2, .02, 1.6)), room
CLOSE = (28, 26, .12, -.45, .02, .95)
if __name__ == "__main__": f = Terrazzo(3., 3.); release("floor_terrazzo", "interiors", "Terrazzo floor", f.paint, f.build, VIEWS, stage=room)
