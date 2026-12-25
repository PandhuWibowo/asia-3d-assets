"""A 1 m patch of freshly planted rice."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("rice_seedlings", lambda m: tufts(m, "rice_seedling", rows(m, 1, 1, .2), .30, .26), dict(category="nature", title="Rice seedlings"), ((32, 16), (0, 30)), 1.5)
