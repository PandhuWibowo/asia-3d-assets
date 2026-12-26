"""One bell-shaped stupa of Borobudur for close views, taken down to the first rows so that the Buddha shows."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from candi import *
def build(b):
    b.part("stupa").stamp(stupa(max(0, b.level - 1), fine=b.level == 0, open_=True), [spin()], shift=False)
    b.part("buddha").stamp(buddha(b.pick(9000, 2200, 500), "chest", b.pick(.0075, .012, .02), curls=b.level == 0), [spin(0, 0, .955)], shift=False)
out = sys.argv[sys.argv.index("--") + 1]; last = []
def make(level): last[:] = [Temple(level)]; return last[0]
export_landmark(out, "borobudur_stupa_open", build, dict(title="Opened stupa of Borobudur, with its Buddha in view", style="9th-century Buddhist temple of andesite, Sailendra dynasty", rights="Built in the 9th century, so nobody holds a copyright in it."), make=make, small=True, photo_=((24, 24), (0, 9), (62, 40), (205, 14)), spacing=2.1)
last[0].save(f"{out}/landmarks/borobudur_stupa_open/borobudur_stupa_open.blend", "borobudur_stupa_open")
