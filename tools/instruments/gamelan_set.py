"""The whole gamelan, laid out as in a pendopo with the gongs at the back."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from gamelan import *
clear_scene()
export_instrument("gamelan_set", gamelan_set, "Gamelan set", "slendro set as laid out in a pendopo", ((24, 24), (205, 26), (1, 16)), 1.2)
