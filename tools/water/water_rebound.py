"""A ball of water stands on a short neck in the middle of a crater: the water springs back after a drop fell in."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
lean = murmur(31, 5, .085); second = murmur(37, 6, .06)
def walls(s, x): r, th = np.hypot(s, x), np.arctan2(x, s); a, b = r - .0185 * (1 + lean(th)), r - .0335 * (1 + second(th)); return .0027 * np.exp(-(a / np.where(a < 0, .0024, .0046)) ** 2) + .0013 * np.exp(-(b / np.where(b < 0, .0026, .0050)) ** 2)
SEA = Sea(.08, [(.011, .010, .070), (.020, .0029, .120), (.012, .0034, .080)], uneven=.05, seed=12, extra=walls)
def paint(): clear("water", bump=SEA.map())
def build(): return bag(SEA.pool(column([(.0060, -.0020), (.0036, .0010), (.0022, .0038), (.0017, .0062), (.0019, .0080)], sway=.0003, seed=8), drop((.0004, .0003, .0118), .0047, .05, .02, 40, 8), rc=.0125, h=.00020, count=170000, blend=.0016), balls([(-.021, .006, .017), (.012, -.019, .013), (.004, .025, .021)], [.0008, .0006, .0005], fine=.0002))
VIEWS, STAGE = ((20, 24, 0, 0, .005, .155), (14, 36)), studio
if __name__ == "__main__": release("water_rebound", "water", "Water springing back", paint, build, VIEWS, stage=STAGE)
