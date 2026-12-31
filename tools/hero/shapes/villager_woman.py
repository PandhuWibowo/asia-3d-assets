"""The hero version of a village woman from Java: a plain dark kebaya, a batik cloth with the kawung pattern, a checked carrying cloth over the shoulder, grey hair in a bun, and sandals. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, Folk, standing
from cast import person
from ground import hexa
from person import linear, plain
from tailor import hidden
from wardrobe import drape_wrap, filled, wrap
import cloths, nusantara, trims
FACE, LOOK = person("villager_woman", "head_woman_04", age=.62, hairline=[(0, 2), (25, 3), (45, 9), (58, 12), (70, 6), (80, 0), (180, 0)], hair="#8a857d")
def dressed():
    p = Folk("villager_woman", "f", FACE, "woman_old", LOOK, tall=1.55, lift=.014); f = p.f; hip = float(p.b.j[p.at["pelvis"]][2]); p.hair = ("low_bun", "#8a857d")
    w = wrap(f, top=hip + .085, low=.095, over=.36, name="wrap"); g = drape_wrap(f, w); k = p.wear(g, "wrap", turned=[("wrap", "hem", .012), ("wrap", "end", .012)], hem=.010, thick=.0007); k["paint"] = dict(pattern=nusantara.kawung(), thread=.34, slub=.2, crumple=.12, rough=.84, seed=5); c = nusantara.kebaya(p, filled(g.X, w.m), "#23263a"); hidden(k, c)
    parts, wide, long = nusantara.shoulder_cloth(p, [k, c]); p.extra.append(("shoulder_cloth", lambda p, l: parts, dict(shoulder_cloth=nusantara.spread_out(cloths.checks("#b8566a", [(0, .40, "#e9e4da"), (.5, .15, "#2c3f6a"), (.28, .025, "#7a2c40"), (.72, .025, "#7a2c40")], 86.), wide, long))))
    z = []; p.extra.append(("sandals", lambda p, l: (z.append(trims.Sandals(p.b, l.map, sole="#4a3626", under="#241a14", strap="#5a3a26")), z[0].parts())[1], dict(sandal=lambda n: z[0].picture(max(1024, n // 4)), sandal_strap=lambda n: plain("sandal_strap", linear(hexa("#5a3a26")), .5)))); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
