"""Water dispenser with a gallon bottle."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("water_dispenser", water_dispenser, dict(category="interiors", title="Water dispenser"), ((28, 8), (0, 4)), 1.0, True, exposure=-.1)
