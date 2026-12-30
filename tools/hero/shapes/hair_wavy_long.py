"""The hero version of the long loose waves with a side part: locks and single hairs from the scalp to the tips. In the photo head_woman_03 wears it, who is not part of the file."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from hairdo import release_hair, worn
from hairstyles import STYLES
VIEWS, STAGE = ((-28, 5, 0, -.010, .030, 1.55), (-90, 3), (180, 5)), worn("head_woman_03")
CLOSE = (-30, 10, -.050, -.050, .170, .40)
if __name__ == "__main__": release_hair("hair_wavy_long", *STYLES["hair_wavy_long"][:2])
