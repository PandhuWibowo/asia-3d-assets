"""Smartphone of an invented brand."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from phones import *
clear_scene()
export_scenery("smartphone", smartphone, dict(category="products", title="Smartphone", brand="Velara"), ((-28, 8), (152, 8)), 1, True)
