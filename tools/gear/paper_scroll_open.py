"""A blank scroll between two wooden rods, open to be read."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paper import *
OPEN, TURNS, ROD, GAP = 290, 4.6, 6.8, 1.6; IN = sum((ROD + .5 + GAP * TURNS - GAP * (i + .5) / 100) * TAU / 100 for i in range(int(TURNS * 100))); PAPER = Leaf(245, OPEN + 2 * IN, seed=31, tear=1.15, crumple=1.05, tone="cream", painted=(IN - 104, IN + OPEN + 104), bites=22, stains=1.0, burn=1.1); BOOK = Album([PAPER]); WAY = Spread(PAPER, (TURNS, ROD), (TURNS, ROD), GAP)
END = [(-16, ROD - .1), (2.5, ROD - .1), (2.5, 9.6), (4.5, 10.6), (6.5, 9.6), (6.5, 7.4), (9, 6.6), (17, 7.4), (20, 9.2), (23.5, 9.4), (26, 6.5), (26.8, 0)]
def build(): return grounded(bag(leaf(PAPER, WAY, BOOK), *(rod(rounded(END), WAY.axis(k)[0], PAPER.wide / 2) for k in (0, 1))))
release("paper_scroll_open", "gear", "Open scroll between two rods", lambda: (BOOK.paint(), timber(stain="#3a2213", light="#64401f")), build, ((-20, 46, 0, 0, .01, .72), (-36, 20, 0, 0, .01, .68), (-44, 26, -.12, -.15, .015, .24), (150, 30, 0, 0, .01, .70)), style="blank, rolled up at both ends", notes="The side to write on is the first sheet in the picture, so your own map or letter can be painted there.")
