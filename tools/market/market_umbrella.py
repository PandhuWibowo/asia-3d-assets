"""Market umbrella."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from market import *
clear_scene()
export_scenery("market_umbrella", umbrella_only, dict(category="market", title="Market umbrella"), ((32, 14), (205, 12)), 1.0)
