"""Instant noodle cup"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from products import *
clear_scene()
export_scenery("instant_noodle_cup", noodle_cup, dict(category="products", title="Instant noodle cup", brand="Gorimba"), ((24, 16), (200, 14)), 1, True)
