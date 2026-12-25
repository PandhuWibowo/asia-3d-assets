"""Glass office wall, 1.2 m wide."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("glass_partition", glass_panel, dict(category="interiors", title="Glass partition"), ((30, 8), (0, 3)), 1.0, True, exposure=-.1)
