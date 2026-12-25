"""Plain wooden chair."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("wooden_chair", wooden_chair, dict(category="furniture", title="Wooden chair"), ((30, 14), (210, 14)), 1.0, True, exposure=-.1)
