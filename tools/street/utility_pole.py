"""Utility pole with years of tangled cables, coils, and splice boxes."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from streetwires import *
clear_scene()
export_parts("street", "utility_pole", pole, dict(title="Utility pole with tangled cables", span_m=SPAN), ((32, 1, (.3, 0, 4.45), 17.5), (18, -12, (.15, 0, 5.75), 5.2), (205, -8, (.1, 0, 5.8), 6.0), (68, 5, (0, 0, 4.5), 18)), 12)
