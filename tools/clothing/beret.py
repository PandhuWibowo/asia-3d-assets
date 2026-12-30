"""A green beret of felted wool with a leather edge, a ribbon, and an invented badge, as the soldier of this pack wears it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import hat, release_worn
from uniform import crest
def make(): return hat("Beret", "beret", "#16181a", colour="#24402c", badge=lambda c: crest(c, "#d9b04a", "#24402c", "#24402c"))
if __name__ == "__main__": release_worn("beret", "Beret, green", make, ((-24, 16), (40, 14), (160, 20), (0, 62)), style="felted wool with a leather edge, the badge is invented")
