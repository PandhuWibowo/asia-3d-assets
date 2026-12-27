"""A round drop hangs above the rings that the drop before it left."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
SEA = Sea(.08, [(.014, .0095, .105), (.016, .0027, .090), (-.010, .0024, .048), (.004, .0021, .020)], uneven=.02, seed=4)
def paint(): clear("water", bump=SEA.map())
def build(): return bag(SEA.pool(), free(drop((0, 0, .034), .0044, .03, .02), .00025))
VIEWS, STAGE = ((0, 16, 0, 0, .013, .185), (0, 24)), studio
if __name__ == "__main__": release("water_drop", "water", "Water drop above its rings", paint, build, VIEWS, stage=STAGE)
