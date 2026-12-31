"""The hero version of a man in the dress of Yogyakarta: a black jacket with a stand-up collar and brass buttons, a long batik cloth with the parang pattern, a belt woven with gold thread, a folded head cloth, and a keris at the back. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, Folk, standing
from cast import person
from kit import Cloth, belt, buckle, drawn, fine, metal
from shoes import Shoes
from limbs import Map
from tailor import ironed
from uniform import trunk
from wardrobe import drape_shirt, drape_wrap, filled, shirt, wrap
import cloths, nusantara
FACE, LOOK = person("javanese_man", "head_man_04", age=.55, lines=.75)
def dressed():
    p = Folk("javanese_man", "m", FACE, "man_average", LOOK, tall=1.68, lift=.016); f = p.f; hip = float(p.b.j[p.at["pelvis"]][2]); top = hip + .105; s = Shoes(p.b, Map(p.b, p.look, 3), "flat", "#17130f", back=.030, side=.036, socks=None); feet = s.solid(); p.shod = True; p.extra.append(("shoes", lambda p, l: s.parts(), s.pictures()))
    P, S = shirt(f, ease=.13, long=.66, sleeve=1.08, drop=.014, stand=.034, fit=.25); h = drape_shirt(f, P, S, inner=[(*p.throat(), "neck")]); ironed(h, f); rows = [.560 - .070 * k for k in range(7)]
    c = p.wear(h, "shirt", arms=("sleeve",), turned=[("front", "hem"), ("back", "hem"), ("sleeve_l", "hem"), ("sleeve_r", "hem")], double=("collar",), strips=[("front", -.0135, .0135, .0010)], buttons=[("front", 0., y) for y in rows], hem=.018)
    c["paint"] = dict(pattern=cloths.even_colour("#17161a"), thread=.45, twill=True, slub=.25, crumple=.12, rough=.86, seed=9, holes=[("front", 0., y, .013, True) for y in rows]); c["button"], c["button_lift"] = "#c79a45", .0024
    w = wrap(f, top=top, low=.055, over=.36, name="wrap"); g = drape_wrap(f, w, inner=[filled(h.X[(h.X[:, 2] > top - .20) & trunk(h)].astype(float), w.m), *feet]); k = p.wear(g, "wrap", turned=[("wrap", "hem", .012), ("wrap", "end", .012)], hem=.010, thick=.0007); k["paint"] = dict(pattern=nusantara.parang(), thread=.34, slub=.2, crumple=.10, rough=.82, seed=5)
    high = .072; parts = belt(p, k, top + .006, high, .0040); size = (.074, high - .008); parts += buckle(p, "plate", picture=nusantara.clasp, size=size); nusantara.shorn(k, top + .003); p.extra.append(("belt", lambda p, l: parts, dict(belt=nusantara.brocade("#23402c", long=p.way["C"], high=high), buckle=drawn(nusantara.clasp, 74, 64, .34, 1., .5, mm=74., both=1))))
    blade = nusantara.keris(p, Cloth(c, k), top - .006); p.extra.append(("keris", lambda p, l: blade, dict(keris_wood=nusantara.timber("#7a4a22"), keris_gold=lambda n: metal("keris_gold", "#d0a24a", .24))))
    b = nusantara.Blangkon(*p.skull, nusantara.parang("#4a2c1a", "#140d0a", "#c9a06a", 27.)); p.look["under"] = b.under; p.extra.append(("blangkon", lambda p, l: b.parts(p.eyes, p.at["head"]), dict(blangkon=b.picture))); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
