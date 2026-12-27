"""Village road with a deep pothole full of rain, and half a tyre in it as a warning."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from broken_road import *
class Potholed(Road):
    def extra(r): return [half_tyre((-.62, .42, -.055), 14), r.litter(36)]
#            x     y    half w half l turn depth water
HOLES = [(-.10, -.35, 1.75, .92, -4, .19, .022), (-1.75, 2.35, .62, .30, 10, .11, .018), (1.55, 2.75, .70, .26, -8, .10, .020), (2.15, -2.45, .30, .42, 20, .09, None), (.55, 3.05, .26, .18, 0, .09, .025)]
make("potholed_road", "Potholed road (jalan berlubang)", "rain in the holes, half a tyre as a warning", lambda: Potholed(HOLES, cracks=.15, tired=.55, age=.15, dust=.34, damp=.42, ditch=.13, crumbs=.6, seed=1), views=((28, 24), (6, 15, 0, -.6, .02, 4.2), (0, 40), (160, 22)))
