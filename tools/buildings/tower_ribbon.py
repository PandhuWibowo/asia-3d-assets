"""Office block with bands of windows."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from towers import *
clear_scene()
tower("tower_ribbon", "Office block with window bands", "ribbon", 30, 20, 14, 3.9, "wall_white", "glass_green")
