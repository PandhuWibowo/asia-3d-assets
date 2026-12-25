"""Closed kiosk."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from market import *
clear_scene()
export_scenery("closed_kiosk", closed_kiosk, dict(category="buildings", title="Closed kiosk"), ((32, 14), (205, 12)), 1.0)
