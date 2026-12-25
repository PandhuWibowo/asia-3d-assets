"""Steel filing cabinet with four drawers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
export_scenery("filing_cabinet", filing_cabinet, dict(category="furniture", title="Filing cabinet"), ((30, 12), (0, 5)), 1.0, True, exposure=-.1)
