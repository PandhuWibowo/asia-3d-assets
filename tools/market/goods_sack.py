"""Burlap sacks."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from market import *
clear_scene()
export_scenery("goods_sack", goods_sack, dict(category="market", title="Burlap sacks"), ((32, 14), (205, 12)), 1.0)
