"""Tyre of the angkot, without its rim. Shape in tools/lib/roadwheel.py, pose in tools/lib/carparts.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from carparts import make
make("angkot_tyre")
