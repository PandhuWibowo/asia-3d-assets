"""A thin jet shoots up where a drop fell in, with a ball of water at its tip and a second one above it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
SEA = Sea(.08, [(.010, .008, .040), (.022, .0026, .135), (-.014, .0024, .092)], uneven=.018, seed=7)
def paint(): clear("water", bump=SEA.map())
def build():
    jet = column([(.0064, .0005), (.0046, .0042), (.0031, .0072), (.0024, .0108), (.0021, .0160), (.0020, .0212), (.0016, .0246), (.0011, .0268)], sway=.00022, seed=5); tip = drop((.0001, .0002, .0293), .0029, -.05, .05)
    return bag(SEA.pool(jet, tip, collar(.0018, .0098, .0083, .0024, .00028, 3, 1.5), rc=.017, h=.00020, count=230000, blend=.0014), free(drop((.0003, -.0004, .0432), .0032, .06, .03, 20, 15), .0002), balls([(.0002, .0003, .0367)], [.0006], fine=.0002))
VIEWS, STAGE = ((0, 13, 0, 0, .020, .195), (0, 24)), studio
if __name__ == "__main__": release("water_jet", "water", "Water jet with two drops", paint, build, VIEWS, stage=STAGE)
