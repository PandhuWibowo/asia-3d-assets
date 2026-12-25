"""Paddy field hut."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from market import *
clear_scene()
export_scenery("paddy_hut", paddy_hut, dict(category="buildings", title="Paddy field hut"), ((32, 14), (205, 12)), 1.0)
