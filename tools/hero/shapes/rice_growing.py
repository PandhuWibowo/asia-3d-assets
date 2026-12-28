"""Green rice two months after planting: dense hills with blades that arch to all sides."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from rice import *
from plants import garden
def paint(): blade_skin(GREEN); stem_skin()
def build(): return bag(*hills(rows(1., 1., .2, 2), "green", 21, 1.03))
VIEWS, STAGE = ((32, 12), (0, 30)), garden
CLOSE = (26, 10, .10, -.50, .42, 1.0)
if __name__ == "__main__": release("rice_growing", "nature", "Growing rice", paint, build, VIEWS)
