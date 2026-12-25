"""19-litre water gallon"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("water_gallon", water_gallon, dict(category="products", title="19-litre water gallon", brand="Tirtala"), ((14, 10), (200, 10)), .72, True)
