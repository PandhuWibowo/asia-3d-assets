"""Flooded rice plot, 6 x 6 m."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("paddy_field", paddy_field, dict(category="nature", title="Paddy field"), ((32, 16), (0, 38)), 1.15, ground=-0.3)
