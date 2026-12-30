"""Black combat boots, as the soldier wears them: laces through ten pairs of eyelets, a thick sole, and some dust of the road."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, shoes
def make(): return shoes("boot", colour="#12100f", shine=.55, dust=.35, apart=.016)
if __name__ == "__main__": release_worn("combat_boots", "Combat boots", make, ((-32, 18), (150, 16), (-90, 6), (0, 58)), style="pair of laced boots with lining and insole, no insignia")
