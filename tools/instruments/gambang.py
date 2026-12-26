"""Gambang: wooden bars on a boat-shaped trough."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from gamelan import *
clear_scene()
export_instrument("gambang", gambang, "Gambang", "twenty wooden bars, slendro")
