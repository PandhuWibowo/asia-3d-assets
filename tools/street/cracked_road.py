"""Asphalt with deep cracks and plates that are gone, with weeds in between."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from broken_road import *
def lines(x, y): """White lines along the edges and yellow dashes in the middle"""; soft = lambda d, w: np.clip((w / 2 - np.abs(d)) / .004 + .5, 0, 1); return soft(np.abs(x) - 2.55, .11)
def dashes(x, y): soft = lambda d, w: np.clip((w / 2 - np.abs(d)) / .004 + .5, 0, 1); return soft(x, .11) * np.clip((1.5 - np.abs((y + 4) % 8 - 4)) / .004 + .5, 0, 1)
class Cracked(Road):
    yellow = staticmethod(dashes)
    def extra(r): return [r.weeds(130), r.chunk((.75, .35, -.02), .16, 4, 40, (10, 6)), r.chunk((-1.05, -1.15, -.03), .12, 7, 80, (-8, 12)), r.litter(46)]
HOLES = [(.55, .55, .95, .55, 6, .15, None), (-.85, -1.15, .34, .75, -22, .15, None), (1.65, 2.45, .60, .34, 14, .13, None), (-1.95, 2.35, .30, .42, -10, .12, None), (1.95, -2.35, .26, .40, 24, .12, None)]
make("cracked_road", "Cracked road (jalan retak)", "deep cracks, missing plates, and weeds", lambda: Cracked(HOLES, thick=.085, cracks=.95, tired=.35, age=.25, dust=.10, damp=.02, lines=lines, gap=.026, loose=5.5, step=.010, plate=1.15, mosaic=.23, spread=.55, gravel=1.3, crumbs=.6, mud=("#4f4233", "#877560"), seed=3), views=((28, 26), (-20, 20, .4, 0, 0, 4.2), (0, 40), (160, 22)))
