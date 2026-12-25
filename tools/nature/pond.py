"""Small pond with reeds and lily pads."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("pond", pond, dict(category="nature", title="Pond"), ((32, 20), (200, 40)), 1.1, ground=-0.8)
