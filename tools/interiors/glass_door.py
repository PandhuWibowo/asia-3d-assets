"""Glass office door, 1.2 m wide, matching glass_partition."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("glass_door", lambda m: glass_panel(m, door=True), dict(category="interiors", title="Glass door"), ((30, 8), (0, 3)), 1.0, True, exposure=-.1)
