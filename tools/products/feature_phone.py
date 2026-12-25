"""Keypad phone."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from phones import *
clear_scene()
export_scenery("feature_phone", feature_phone, dict(category="products", title="Keypad phone"), ((-28, 8), (152, 8)), 1.0, True)
