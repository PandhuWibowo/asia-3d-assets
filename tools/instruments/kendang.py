"""Kendang gending and the small ketipung."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from gamelan import *
clear_scene()
export_instrument("kendang", kendang, "Kendang and ketipung", "Javanese drums on stands")
