"""Rippled water, 10 x 10 m, repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
paint_water()
export_scenery("water_surface", lambda m: water_sheet(m, "water_ripples", 10, 10), dict(category="nature", title="Water surface"), ((32, 14), (0, 50)), 1.2, ground=-.4)
