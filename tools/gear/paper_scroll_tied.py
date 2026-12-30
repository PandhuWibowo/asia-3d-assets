"""A paper scroll tied with a jute cord. Its loose end opens to both sides of the cord."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paper import *
LONG = 455; PAPER = Leaf(285, LONG, seed=11, tear=1.0, crumple=1.05, tone="honey", painted=(LONG - 215, LONG), bites=8); BOOK = Album([PAPER]); WAY = Roll(PAPER, 12.5, 2.5, flap=46, tied=26); R = 2.5
LEAN = 1.6  # the cord is thicker than the paper: the scroll lies on it and on its longer end
def build():
    line = smooth(bound(WAY, 26, R, 3, 58, ends=((7, 5, 1), (17, 9, -8), (27, 14, -26), (36, 24, -45), (52, 34, -60), (74, 28, -60), (84, 8, -60), (70, -10, -58), (52, -4, -55), (48, 18, -53), (62, 40, -60), (88, 48, -60)), other=((-6, -7, 1), (-13, -13, 1), (-20, -20, -3), (-24, -29, -9)), seed=4), 1.); floor = -WAY.outer - 2 * R
    lean = math.tan(math.radians(LEAN)); line[:, 2] = np.maximum(line[:, 2], floor + R + (line[:, 1] + 26) * lean * (np.arange(len(line)) > len(line) * .5)); return grounded(bag(leaf(PAPER, WAY, BOOK), cord(line, R, frayed=(9, 13), seed=2)), -LEAN)
release("paper_scroll_tied", "gear", "Paper scroll tied with a cord", lambda: (BOOK.paint(), jute()), build, ((-32, 28, 0, -.02, .02, .52), (62, 16, 0, -.01, .025, .50), (-62, 14, -.12, -.01, .025, .24), (-8, 38, -.02, -.03, .02, .24)), style="jute cord with a knot and a loose end")
