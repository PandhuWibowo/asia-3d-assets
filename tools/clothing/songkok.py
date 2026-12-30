"""A black velvet songkok, the cap for prayers, weddings, and official days in Indonesia and Malaysia."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, songkok
def make(): return songkok(colour="#121116")
if __name__ == "__main__": release_worn("songkok", "Songkok", make, ((-30, 18), (20, 8), (150, 20), (0, 60)), style="black velvet cap", region="Indonesia and Malaysia")
