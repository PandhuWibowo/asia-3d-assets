"""Fine shape of the intercity bus, put together from its spare parts (tools/lib/coach.py, tools/lib/wholebus.py). Invented operator.
The wheels keep the names and the axes of the normal model, so the two can be swapped; the doors, the flaps, the engine door, and the steering wheel turn on their own axes."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from wholebus import fine_shape
fine_shape("intercity_bus", "Intercity bus", "Kelanara")
