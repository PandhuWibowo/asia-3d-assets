"""An old sheet of paper on the ground, torn all around, with two corners that curl up."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paper import *
SHEET = Leaf(300, 420, seed=3, tear=1.25, crumple=1.25, tone="tan", bites=13); BOOK = Album([SHEET]); WAY = Curled(SHEET, [(150, 342, 68, 27, 15), (-150, 60, 243, 26, 16)])
def build(): return grounded(leaf(SHEET, WAY, BOOK))
release("paper_sheet", "gear", "Old sheet of paper", BOOK.paint, build, ((-24, 42, 0, 0, .01, .84), (28, 16, 0, 0, .01, .80), (-20, 34, -.09, -.13, .02, .34), (155, 24, 0, 0, .01, .82)), style="blank, torn edges, two curled corners", notes="The side to write on fills the left half of the picture, so your own map or letter can be painted there.")
