"""Office plant in a clay pot."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("potted_plant", pot_plant, dict(category="interiors", title="Potted plant"), ((28, 10), (0, 24)), 1.0, True, exposure=-.1, one_sided=("leaf_palm",))
