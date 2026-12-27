"""Concrete road that the ground pushed up: tilted slabs over a hollow, cracks full of sand and dry leaves."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from broken_road import *
#         corners, middle (x, y, height), turn, tilt (front to back, left to right) in degrees
SLABS = [([(-.78, -.55), (.62, -.62), (.80, .28), (.20, .60), (-.70, .52)], (-1.72, .62, .165), 6, (-3, -10)), ([(-.72, -.44), (.70, -.50), (.78, .30), (-.10, .46), (-.74, .40)], (-.62, 1.32, .150), -4, (-7, 4)), ([(-1.05, -.52), (.30, -.66), (1.12, -.30), (.96, .30), (-.20, .55), (-.98, .30)], (-.30, .22, .235), -7, (-9, 5)),
         ([(-.55, -.50), (.50, -.46), (.62, .30), (-.40, .52)], (-1.30, -.62, -.085), 10, (12, 9)), ([(-.30, -.20), (.26, -.24), (.30, .16), (-.22, .24)], (.78, 1.12, .055), 24, (6, -9)), ([(-.36, -.22), (.30, -.28), (.38, .20), (-.24, .26)], (-.10, -.62, -.150), -20, (-6, 7))]
class Slabs(Road):
    def extra(r):
        hole = lambda x, y: np.where(look(r.m["T"], r.px, r.plan, np.stack([x, y], 1)) < -.02, .25 + .75 * ss(look(r.m["soft"], r.px, r.plan, np.stack([x, y], 1)), .5, .0), .012)
        return [r.slab(jag(g, .024, i + 2), at, turn, tilt, .17, (.2 * i - .5, .4 - .15 * i)) for i, (g, at, turn, tilt) in enumerate(SLABS)] + [r.litter(900, 5, hole), r.weeds(30, (.06, .18))]
HOLES = [(-.62, .12, 1.35, .82, -4, .25, None), (-1.15, -.75, .60, .45, 0, .23, None), (1.35, 2.85, .30, .24, 0, .20, None)]
make("broken_concrete_road", "Broken concrete road (jalan beton pecah)", "slabs pushed up by the ground, sand, and dry leaves", lambda: Slabs(HOLES, kind="concrete", thick=.17, cracks=1.2, tired=.0, age=.2, dust=.12, damp=.0, gap=.036, loose=5., step=.013, plate=.98, bend=.045, mosaic=.40, spread=.50, sink=.02, fill=.40, rough=2.4, sandy=(-.2, 2.8), gravel=.8, grass=.22, mud=("#7d6a50", "#ab9778"), seed=4), views=((24, 26), (-14, 18, -.7, .2, .05, 4.0), (0, 40), (160, 22)))
