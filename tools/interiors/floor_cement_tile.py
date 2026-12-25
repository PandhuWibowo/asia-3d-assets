"""Patterned cement tile floor, a slab that repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
paint_pattern()
export_scenery("floor_cement_tile", lambda m: floor_slab(m, "cement_tile", 3.2, 3.2), dict(category="interiors", title="Patterned cement tile floor"), ((30, 30), (0, 65)), 1.25, True, exposure=-.45)
