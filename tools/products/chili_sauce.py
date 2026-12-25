"""Chilli sauce bottle"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("chili_sauce", chili_bottle, dict(category="products", title="Chilli sauce bottle", brand="Garunga"), ((14, 10), (200, 10)), .72, True)
