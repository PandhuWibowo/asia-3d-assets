"""Office desk with a drawer unit."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("office_desk", office_desk, dict(category="furniture", title="Office desk"), ((30, 16), (205, 16)), 1.0, True, exposure=-.1)
