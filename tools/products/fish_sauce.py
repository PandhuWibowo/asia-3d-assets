"""Fish sauce bottle"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("fish_sauce", fish_bottle, dict(category="products", title="Fish sauce bottle", brand="Vịnh Ngà"), ((14, 10), (200, 10)), .72, True)
