"""Rain tree (trembesi) with a wide umbrella crown."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
from trees import tree
export_scenery("rain_tree", lambda m: tree(m, 9.5, 2.6, 1.5, (7.5, 1.7, 7.4), "leaf_fine", 1.15, .35, 4, 3, .42, (2, 1, 1)), dict(category="nature", title="Rain tree"))
