"""Desktop screen, keyboard, and mouse."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("desktop_computer", desktop_computer, dict(category="interiors", title="Desktop computer"), ((24, 14), (205, 14)), 1.0, True, exposure=-.1)
