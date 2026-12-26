"""Pecel lele night stall: a tarpaulin tent behind a hand-painted banner."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from pecel_lele import *
clear_scene()
export_scenery("pecel_lele_tent", pecel_lele_tent, dict(category="buildings", title="Pecel lele tent", style="Javanese night food stall"), ((24, 7), (66, 10), (205, 10)), 1.3)
WARM, COOL = (1, .72, .42), (.86, .94, 1)
if not os.environ.get("NOPHOTO"): night_photo(f"{sys_assets()}/buildings/pecel_lele_tent", 3, (34, 5), [((x, y, z - .09), 55, WARM) for x, y, z in LAMPS] + [((NEON[0], NEON[1] - .1, NEON[2] - .08), 60, COOL)])
save_blend("buildings", "pecel_lele_tent", pecel_lele_tent)
