"""Parquet floor, a slab that repeats without a visible join."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from interior import *
clear_scene()
paint_parquet()
export_scenery("floor_parquet", lambda m: floor_slab(m, "parquet", 3.92, 3.92), dict(category="interiors", title="Parquet floor"), ((30, 30), (0, 65)), 1.25, True, exposure=-.45)
