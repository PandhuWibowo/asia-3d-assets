"""Glass of iced tea with a straw."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from phones import *
clear_scene()
export_scenery("iced_tea_glass", drinking_glass, dict(category="products", title="Glass of iced tea"), ((25, 14), (0, 40)), 1.0, True, exposure=-.6)
