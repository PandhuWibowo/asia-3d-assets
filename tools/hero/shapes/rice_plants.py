"""Ripe rice just before the harvest: yellow leaves and heavy ears that hang over."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from rice import *
from plants import garden
def paint(): blade_skin(RIPE); stem_skin(root=("#7d6539", "#bfa673"), middle=("#9a9440", "#d3c670"), top=("#a39a44", "#ddcf7c"), dry=.4); grain_skin()
def build(): return bag(*hills(rows(1., 1., .2, 3), "ripe", 31, 1.0))
VIEWS, STAGE = ((32, 12), (0, 30)), garden
CLOSE = (24, 6, .08, -.52, .66, .85)
if __name__ == "__main__": release("rice_plants", "nature", "Rice plants", paint, build, VIEWS)
