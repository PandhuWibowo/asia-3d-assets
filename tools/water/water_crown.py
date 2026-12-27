"""The crown that stands around a crater for a moment: a thin wall of water, fingers with beads at their ends, and flying drops."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
SEA = Sea(.08, [(.0125, .0105, .024), (.024, .0028, .082), (.010, .006, .050)], uneven=.03, seed=21)
def paint(): clear("water", bump=SEA.map())
def build():
    wall, ends, ways = crown(.0118, .0088, 17, 5, .46, .0011, .00042, .00088, z0=-.0004); P, r = spray(ends, ways, 120, .0011); return bag(SEA.pool(*wall, rc=.0165, h=.00017, count=560000, blend=.0012), balls(P, r, wobble=.5, flat=.15, seed=3, fine=.00018))
VIEWS, STAGE = ((8, 14, 0, 0, .009, .145), (8, 26)), studio
if __name__ == "__main__": release("water_crown", "water", "Crown splash", paint, build, VIEWS, stage=STAGE)
