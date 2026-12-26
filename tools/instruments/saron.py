"""Saron barung, the bronze metallophone that carries the melody."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from gamelan import *
clear_scene()
export_instrument("saron", saron, "Saron barung", "seven bronze bars, slendro")
