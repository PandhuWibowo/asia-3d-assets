"""Terrazzo floor, a slab that repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
paint_terrazzo()
export_scenery("floor_terrazzo", lambda m: floor_slab(m, "terrazzo", 3.0, 3.0), dict(category="interiors", title="Terrazzo floor"), ((30, 30), (0, 65)), 1.25, True, exposure=-.45)
