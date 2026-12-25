"""3 kg cooking gas cylinder"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("gas_cylinder", gas_cylinder, dict(category="products", title="3 kg cooking gas cylinder", brand="Baranaga"), ((24, 16), (200, 14)), 1, True)
