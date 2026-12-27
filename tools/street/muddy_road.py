"""What is left of a road after years of trucks and rain: ridges of asphalt between muddy pools."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from broken_road import *
class Muddy(Road):
    def extra(r): return [r.chunk((.15, -2.05, .035), .30, 3, 25, (9, -6)), r.chunk((-1.9, 1.15, .02), .17, 5, 70, (-12, 8)), r.chunk((1.35, .95, .015), .13, 8, 10, (6, 14)), r.litter(20)]
#            x     y    half w half l turn depth water
HOLES = [(.55, -2.0, 1.45, .95, -6, .21, .030), (-2.25, -1.75, .75, 1.05, 8, .17, .034), (1.95, .15, .80, .75, 12, .16, .036), (-.55, .42, .85, .42, -10, .13, .030), (-2.05, 1.45, .62, .55, 0, .13, .032), (.55, 1.75, 1.15, .48, 5, .15, .034), (2.25, 2.55, .45, .55, 0, .11, None), (-.95, 2.85, .95, .36, -4, .12, .030), (-1.0, -.75, .38, .30, 20, .10, None), (1.05, 3.15, .42, .22, 0, .10, .028)]
make("muddy_road", "Muddy road (jalan hancur)", "pools of mud between the last ridges of asphalt", lambda: Muddy(HOLES, cracks=.35, tired=1.0, age=.55, dust=.62, damp=.52, mud=("#5b4a3a", "#93806a"), water="#8c7860", gravel=1.7, spread=.62, sink=.05, crumbs=1.5, seed=2), views=((28, 24), (10, 16, .3, -1.6, 0, 4.6), (0, 40), (160, 22)))
