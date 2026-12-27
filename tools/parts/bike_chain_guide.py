"""Chain guide and skid plate of the downhill bike. Shape and pose are in tools/lib/downhill/spares.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from downhill.spares import make
make("bike_chain_guide")
