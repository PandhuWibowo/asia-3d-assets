"""Bundle of harvested rice."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("rice_sheaf", rice_sheaf, dict(category="nature", title="Rice sheaf"), ((32, 10), (120, 25)))
