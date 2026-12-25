"""Concrete water channel, 4 m long."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("irrigation_canal", irrigation_canal, dict(category="nature", title="Irrigation canal"), ((38, 24), (90, 12)))
