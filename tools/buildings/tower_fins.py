"""Office tower with vertical fins."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from towers import *
clear_scene()
tower("tower_fins", "Office tower with vertical fins", "fins", 27, 27, 24, 3.9, "wall", "glass_bronze")
