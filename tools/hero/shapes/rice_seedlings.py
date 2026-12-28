"""Rice a week after planting: thin, bright green, a few leaves to every plant."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from rice import *
from plants import garden
def paint(): blade_skin(YOUNG); stem_skin(root=("#a7a36a", "#e2ddb4"), middle=("#7da237", "#c0d678"), top=("#6b9a2c", "#acca58"), dry=.05)
def build(): return bag(*hills(rows(1., 1., .2, 4), "young", 11, 1.12))
VIEWS, STAGE = ((32, 14), (0, 30)), garden
CLOSE = (28, 9, .12, -.40, .11, .55)
if __name__ == "__main__": release("rice_seedlings", "nature", "Rice seedlings", paint, build, VIEWS)
