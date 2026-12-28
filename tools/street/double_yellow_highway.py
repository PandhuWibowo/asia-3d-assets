"""Four lanes through open country: a double yellow line in the middle, white dashes, grass and a fence beside it."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
HALF, EDGE, LONG = 7.2, 9.4, 8.
road = lambda P: -.018 * np.abs(P[:, 0])
bank = lambda P: road(P) - .035 * ss(np.abs(P[:, 0]), HALF, HALF + .35) - .05 * (np.abs(P[:, 0]) - HALF)
K = dict(wear=.30, show=.45, dust=.10, tar=("#383735", "#5b5955"), film="#474542", seed=3)
def paint():
    lay("asphalt", **K); stripe("road_white", worn=.16, old=.22, **K); stripe("road_yellow", "#e9b108", .12, .0018, .22, **K); turf("verge", green=.92, dry=.30, seed=2); cut_skin(); earth(); grass()
    SHADE.update(asphalt=traffic((-5.45, -1.85, 1.85, 5.45), 2 * HALF, LONG, 1, .10, .10))
def build():
    d = Deck(box2(-HALF, -LONG / 2, HALF, LONG / 2), "asphalt", road, (M, M)); d.mark(line(-.19, LONG, .17) + line(.19, LONG, .17), "road_yellow", (1., M)); [d.mark(dashes(x, LONG, 3., 5., .13), "road_white", (1., M)) for x in (-3.65, 3.65)]
    return bag(d.build(), verge(-EDGE, -HALF, -LONG / 2, LONG / 2, bank, 1, tall=(.07, .22), edge=.03), verge(HALF, EDGE, -LONG / 2, LONG / 2, bank, 2, tall=(.07, .22), edge=.03), sides([(-EDGE, -HALF, bank, "soil_cut"), (-HALF, HALF, road, "road_cut"), (HALF, EDGE, bank, "soil_cut")], LONG))
VIEWS, STAGE = ((0, 4.5, 0, 4.5, .35, 11), (28, 24)), horizon
CLOSE = (14, 26, .25, -.6, 0, 1.5)
if __name__ == "__main__":
    from release import release
    release("double_yellow_highway", "street", "Double yellow highway (jalan raya)", paint, build, ((28, 24, 0, 0, -.1, 29), (0, 13, 0, 0, -.1, 27), (0, 40, 0, 0, -.1, 29), (22, 24, .4, -.6, 0, 3.)), style="four lanes, a double yellow line, grass on both sides")
