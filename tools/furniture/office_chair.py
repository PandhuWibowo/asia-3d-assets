"""Swivel chair with a mesh back."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("office_chair", office_chair, dict(category="furniture", title="Office chair"), ((30, 14), (210, 14)), 1.0, True, exposure=-.1)
