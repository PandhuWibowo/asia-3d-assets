"""Mango tree with a dense round crown."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
from trees import tree
export_scenery("mango_tree", lambda m: tree(m, 6.8, 1.7, .8, (3.0, 2.3, 4.5), "leaf_round", .95, .9, 4, 8, .24, (2, 1, 1)), dict(category="nature", title="Mango tree"))
