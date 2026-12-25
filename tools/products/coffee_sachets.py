"""Strip of coffee sachets"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("coffee_sachets", lambda m: [light(m, coffee_sachet, 0, x=(i - 2) * .0375, z=.112 * j) for i in range(5) for j in range(2)], dict(category="products", title="Strip of coffee sachets", brand="Larung"), ((18, 16), (200, 14)), 1, True)
