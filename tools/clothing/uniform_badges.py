"""The small things of a uniform as a set: name plate, pin, sleeve badge, two shoulder straps with ranks, and shirt buttons. Name and emblem are invented."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import badges, release_worn
if __name__ == "__main__": release_worn("uniform_badges", "Uniform badges and straps", badges, ((-14, 48, .008, -.006, 0, .40), (24, 24, .008, -.006, 0, .38), (-30, 34, -.045, -.022, .002, .19), (0, 80, .008, -.006, 0, .40)), style="name plate, pin, sleeve badge, shoulder straps, and buttons, all invented")
