"""Dual-crown fork of the downhill bike. The lower legs are a part of their own and slide along the stanchions. Shape and pose are in tools/lib/downhill/spares.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from downhill.spares import make
make("bike_fork")
