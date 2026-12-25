"""Ceramic tile floor, a slab that repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
paint_ceramic()
export_scenery("floor_ceramic", lambda m: floor_slab(m, "ceramic", 3.6, 3.6), dict(category="interiors", title="Ceramic tile floor"), ((30, 30), (0, 65)), 1.25, True, exposure=-.45)
