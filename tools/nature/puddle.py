"""Rain puddle with a wet edge."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from fields import *
clear_scene()
export_scenery("puddle", puddle, dict(category="nature", title="Puddle"), ((32, 22), (0, 50)))
