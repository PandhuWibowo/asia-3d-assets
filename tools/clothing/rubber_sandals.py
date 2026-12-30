"""Rubber sandals with a strap between the toes, as people wear them everywhere in the kampung: a pale foam sole on a blue layer, worn where the heel and the ball of the foot stand."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, sandals
if __name__ == "__main__": release_worn("rubber_sandals", "Rubber sandals, blue", sandals, ((-32, 26), (150, 20), (-90, 8), (0, 70)), style="pair of sandals with a strap between the toes, worn soles")
