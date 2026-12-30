"""A blank scroll on a turned wooden rod, half open."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paper import *
OPEN, TURNS, ROD, GAP = 255, 5, 8., 1.5; IN = sum((ROD + .5 + GAP * TURNS - GAP * (i + .5) / 100) * TAU / 100 for i in range(int(TURNS * 100))); PAPER = Leaf(380, OPEN + IN, seed=21, tear=1.05, crumple=1.0, tone="tan", painted=(0, OPEN + 112), bites=9, stains=.8); BOOK = Album([PAPER]); WAY = Spread(PAPER, (TURNS, ROD), None, GAP)
END = [(-16, ROD - .1), (3, ROD - .1), (3, 12.2), (5.5, 13.4), (8, 12.2), (8, 9.2), (10.5, 8.4), *((21.5 + 10 * math.sin(a), 13.2 * math.cos(a)) for a in np.linspace(-.86, math.pi / 2, pick(17, 9, 6, 4)))]
def build(): c, r, out = WAY.axis(0); return grounded(bag(leaf(PAPER, WAY, BOOK), rod(rounded(END), c, PAPER.wide / 2)))
release("paper_scroll_rod", "gear", "Scroll on a wooden rod", lambda: (BOOK.paint(), timber(bands=((21, 34), (86, 99)))), build, ((-14, 48, 0, 0, .01, .82), (-32, 20, 0, 0, .01, .78), (-46, 24, -.19, .10, .015, .26), (150, 28, 0, 0, .01, .80)), style="blank, half open, turned rod with brass rings")
