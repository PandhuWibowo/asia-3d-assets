"""Foresta Business Loft unit from the first phases, with white raking fins."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from lofts import *
export_loft(sys.argv[sys.argv.index("--") + 1], "1")
