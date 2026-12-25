"""Office carpet floor, a slab that repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
paint_carpet()
export_scenery("floor_carpet", lambda m: floor_slab(m, "carpet", 3.0, 3.0), dict(category="interiors", title="Office carpet floor"), ((30, 30), (0, 65)), 1.25, True, exposure=-.45)
