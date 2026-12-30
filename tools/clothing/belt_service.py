"""A wide black service belt with a plate buckle and an invented badge, as the police officer of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import belt, release_worn
from uniform import crest
def make(): return belt("#141210", high=.044, buckle="plate", picture=lambda c: crest(c, "#e2bd5c", "#6d4a16", "#c79c3c"))
if __name__ == "__main__": release_worn("belt_service", "Service belt with plate buckle", make, ((-28, 24), (24, 8), (150, 26), (0, 62)), style="wide black leather, the badge on the buckle is invented")
