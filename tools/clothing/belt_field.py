"""A wide green field belt with a plate buckle of painted steel, as the soldier of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import belt, release_worn
from uniform import pressed
def make(): return belt("#3a3f28", high=.046, buckle="plate", picture=pressed(), finish=(.52, .55, .55))
if __name__ == "__main__": release_worn("belt_field", "Field belt, green", make, ((-28, 24), (24, 8), (150, 26), (0, 62)), style="wide, with a plate buckle of painted steel")
