"""Foresta Business Loft 5 unit in tan stone with a roof garden."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from lofts import *
export_loft(sys.argv[sys.argv.index("--") + 1], "5")
