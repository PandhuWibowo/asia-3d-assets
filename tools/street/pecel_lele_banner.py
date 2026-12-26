"""Hand-painted cloth banner (spanduk) of a pecel lele stall, to hang on any stall."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from pecel_lele import *
clear_scene()
export_scenery("pecel_lele_banner", pecel_lele_banner, dict(category="street", title="Pecel lele banner", style="Hand-painted cloth banner"), ((0, 2), (20, 4), (200, 4)), 1.08, ground=-.7)
save_blend("street", "pecel_lele_banner", pecel_lele_banner)
