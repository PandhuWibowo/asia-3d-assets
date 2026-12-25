"""Condensed milk can"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("condensed_milk", milk_can, dict(category="products", title="Condensed milk can", brand="Lembaya"), ((24, 16), (200, 14)), 1, True)
