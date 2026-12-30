"""A peaked service cap with a red band, a gold cord, and an invented sun badge, as the police officer of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import hat, release_worn
from uniform import crest
def make(): return hat("PeakedCap", "cap", "#2b2320", crown="#43301f", band="#6a1a1e", cord="#c9a04a", piping="#6a1a1e", badge=lambda c: crest(c, "#e2bd5c", "#5b3b12", "#c79c3c"))
if __name__ == "__main__": release_worn("peaked_cap", "Peaked cap", make, ((-30, 16), (28, 8), (150, 18), (0, 55)), style="service cap with visor and cord, the badge is invented")
