"""Wheel of the electric SUV with its tyre. Shape in tools/lib/alloywheel.py, pose in tools/lib/carparts.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from carparts import make
make("suv_wheel")
