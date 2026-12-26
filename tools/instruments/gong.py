"""Gong rack with gong ageng, gong suwukan, and five kempul under two naga."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from gamelan import *
clear_scene()
export_instrument("gong", gong, "Gong and kempul", "gong ageng, gong suwukan, and five kempul")
