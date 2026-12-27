"""The drop of every icon: a round belly and a sharp tip, with small bubbles inside, above slow rings."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from water import *
SEA = Sea(.08, [(.009, .0046, .170), (-.010, .0044, .118), (.009, .0042, .068), (-.004, .0042, .024)], uneven=.006, seed=2)
def paint(): clear("water", bump=SEA.map(), thick=.012)
def build():
    t = np.linspace(0, np.pi, pick(150, 72, 36, 18)); r = .0172 * np.sin(t) * np.sin(t / 2) ** 1.75; z = .0465 + .0255 * np.cos(t); hollows = balls([(.0030, .0042, .0318), (.0024, .0058, .0350), (.0030, .0034, .0368), (.0030, -.0050, .0372), (.0025, -.0036, .0400), (.0015, .0012, .0545), (-.001, -.0008, .0575), (.0040, -.0012, .0288)], [.0017, .0009, .0005, .0010, .0005, .0005, .0004, .0007], inside=True, fine=.0002); return bag(SEA.pool(), lathe(r, z), hollows)
VIEWS, STAGE = ((0, 13, 0, 0, .034, .235), (0, 20)), studio
if __name__ == "__main__": release("water_teardrop", "water", "Teardrop of water", paint, build, VIEWS, stage=STAGE)
