"""The hero version of the textured fringe with tapered sides: locks and single hairs from the scalp to the tips. In the photo head_man_02 wears it, who is not part of the file."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from hairdo import release_hair, worn
from hairstyles import STYLES
VIEWS, STAGE = ((-28, 7, 0, -.015, .100, 1.12), (-90, 3), (180, 5)), worn("head_man_02")
CLOSE = (-30, 10, -.050, -.050, .170, .40)
if __name__ == "__main__": release_hair("hair_textured_fringe", *STYLES["hair_textured_fringe"][:2])
