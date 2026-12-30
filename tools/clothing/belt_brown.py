"""A brown leather belt with a steel frame buckle, as the tax officer of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import belt, release_worn
def make(): return belt("#3a2418", metal="#c4bfb2")
if __name__ == "__main__": release_worn("belt_brown", "Leather belt, brown", make, ((-28, 24), (24, 8), (150, 26), (0, 62)), style="buckled, with keeper and a steel frame buckle")
