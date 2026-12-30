"""Wheel of the angkot: pressed steel rim, van tyre, four nuts, hub cap. Shape in tools/lib/roadwheel.py, pose in tools/lib/carparts.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from carparts import make
make("angkot_wheel")
