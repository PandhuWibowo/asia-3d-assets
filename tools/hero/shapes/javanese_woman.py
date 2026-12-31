"""The hero version of a woman in the dress of Central Java: a green kebaya kutubaru with golden twigs and its panel in front, a batik cloth with the parang pattern, black hair in a bun with a golden pin, and a fine chain. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from folk import CLOSE, WHOLE, Folk, standing
from cast import person
from kit import metal
from limbs import Map
from shoes import Shoes
from tailor import hidden
from wardrobe import drape_wrap, filled, wrap
import nusantara
FACE, LOOK = person("javanese_woman", "head_woman_01", age=.30, lines=.45, hair="#120e0c", hairline=[(0, 2), (25, 3), (45, 9), (58, 12), (70, 6), (80, 0), (180, 0)])
def dressed():
    p = Folk("javanese_woman", "f", FACE, "woman_slim", LOOK, tall=1.56, lift=.016); f = p.f; hip = float(p.b.j[p.at["pelvis"]][2]); p.hair = ("low_bun", "#120e0c"); s = Shoes(p.b, Map(p.b, p.look, 3), "flat", "#5a3a26", back=.030, side=.036, socks=None); feet = s.solid(); p.shod = True; p.extra.append(("shoes", lambda p, l: s.parts(), s.pictures()))
    w = wrap(f, top=hip + .085, low=.055, over=.36, name="wrap"); g = drape_wrap(f, w, inner=[*feet]); k = p.wear(g, "wrap", turned=[("wrap", "hem", .012), ("wrap", "end", .012)], hem=.010, thick=.0007); k["paint"] = dict(pattern=nusantara.parang(), thread=.34, slub=.2, crumple=.10, rough=.82, seed=5)
    c = nusantara.kebaya(p, filled(g.X, w.m), "#2c5a44", long=.62, pattern=nusantara.edged(nusantara.sprigs("#24523d", "#a9b98a", "#c9a86a"), "#c2a05c", "#1e4634", over=("#173a2b",)), band=.050, pin="#d0a24a"); hidden(k, c)
    chain = nusantara.necklace(p, [c]) + nusantara.hair_pin(p); p.extra.append(("jewellery", lambda p, l: chain, {n: (lambda q, n=n: metal(n, "#d6a748", .22)) for n in ("necklace", "hair_pin")})); return p
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
