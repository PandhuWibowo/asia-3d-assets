"""A black leather belt with a gold frame buckle, as the civil servant of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import belt, release_worn
def make(): return belt("#15120f", metal="#c9b06a")
if __name__ == "__main__": release_worn("belt_black", "Leather belt, black", make, ((-28, 24), (24, 8), (150, 26), (0, 62)), style="buckled, with keeper and a brass frame buckle")
