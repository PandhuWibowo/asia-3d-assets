"""Hydraulic cement tiles with a flower drawn for this pack."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from floors import *
VIEWS, STAGE = ((30, 34), (0, 55), (22, 9, 0, .2, .02, 1.6)), room
CLOSE = (28, 26, .12, -.45, .02, .95)
if __name__ == "__main__": f = Cement(3.2, 3.2); release("floor_cement_tile", "interiors", "Patterned cement tile floor", f.paint, f.build, VIEWS, stage=room)
