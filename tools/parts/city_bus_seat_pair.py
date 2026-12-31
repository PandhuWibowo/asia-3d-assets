"""Double seat of the city bus. Shape in tools/lib/buscabin.py, pose in tools/lib/carparts.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from carparts import make
make("city_bus_seat_pair")
