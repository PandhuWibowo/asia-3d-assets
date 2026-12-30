"""Black leather shoes with laces, as the civil servant and the police officer wear them: folds where the foot bends, a stitched welt, a lining, and an insole."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, shoes
def make(): return shoes("derby", colour="#14110f", shine=.7, dust=.18)
if __name__ == "__main__": release_worn("leather_shoes_black", "Leather shoes, black", make, ((-32, 24), (150, 20), (-90, 8), (0, 62)), style="pair of derby shoes with laces, lining, and insole")
