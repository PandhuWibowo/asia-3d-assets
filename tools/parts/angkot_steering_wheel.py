"""Steering wheel of the angkot. Shape in tools/lib/angkotcabin.py, pose in tools/lib/carparts.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from carparts import make
make("angkot_steering_wheel")
