"""Full-length mirror on a wooden stand."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("standing_mirror", standing_mirror, dict(category="furniture", title="Standing mirror"), ((28, 8), (205, 10)), 1.0)
