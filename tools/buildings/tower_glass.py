"""Office tower with a full glass front and a setback."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from towers import *
clear_scene()
tower("tower_glass", "Glass office tower", "glass", 32, 26, 30, 3.9, "aluminium", "glass_blue", (22, .78))
