"""Wooden crate."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from market import *
clear_scene()
export_scenery("wooden_crate", wooden_crate, dict(category="market", title="Wooden crate"), ((32, 14), (205, 12)), 1.0)
