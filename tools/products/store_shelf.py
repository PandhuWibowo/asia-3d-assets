"""Shop shelf stocked with the products of this pack."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from shops import *
clear_scene()
export_scenery("store_shelf", lambda m: shelf(m, 1.2, 1), dict(category="products", title="Stocked shop shelf", brand="mixed"), ((24, 10), (-28, 14)), .82, True)
