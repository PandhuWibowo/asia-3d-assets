"""A 1 m patch of green rice."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("rice_growing", lambda m: tufts(m, "rice_growing", rows(m, 1, 1, (.2, .2, .3333)[m.level]), .68, .66), dict(category="nature", title="Growing rice"), ((32, 12), (0, 30)), 1.5)
