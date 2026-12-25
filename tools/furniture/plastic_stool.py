"""Stackable plastic stool."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("plastic_stool", plastic_stool, dict(category="furniture", title="Plastic stool"), ((30, 22), (0, 4)), 1.0, True, exposure=-.1)
