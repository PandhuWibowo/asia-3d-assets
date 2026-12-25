"""Instant noodle pack"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("instant_noodle_pack", noodle_pack, dict(category="products", title="Instant noodle pack", brand="Gorimba"), ((18, 16), (200, 14)), 1.0, True)
