"""Bamboo bench."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *

def bamboo_bench(m, w=1.6, d=.55, h=.45):
    for x in (-w / 2 + .12, w / 2 - .12):                                                   # legs and the bars between them
        for y in (-d / 2 + .06, d / 2 - .06): m.tube("bamboo_green", [(x, y, 0), (x, y, h - .05)], .035, 12)
        m.tube("bamboo_green", [(x, -d / 2, h - .07), (x, d / 2, h - .07)], .025, 10)
    m.tube("bamboo_green", [(-w / 2 + .12, 0, .16), (w / 2 - .12, 0, .16)], .022, 10, detail=1)   # left out of the lightest version
    n = 14
    for i in range(n):                                                                      # seat of split bamboo
        y = -d / 2 + d * (i + .5) / n; m.tube("bamboo_green", [(-w / 2, y, h - .03), (w / 2, y, h - .03)], .018, 8)

clear_scene()
export_scenery("bamboo_bench", bamboo_bench, dict(category="furniture", title="Bamboo bench", author="YOUR-NAME"), ((30, 16), (90, 4)))
