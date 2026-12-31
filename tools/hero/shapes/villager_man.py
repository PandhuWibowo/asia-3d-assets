"""The hero version of a village man from Java: a face with the lines of sixty years, a hand-woven lurik shirt, a checked sarong, a velvet cap, and rubber sandals. An invented person."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from person import portrait, release_head, save_person
from folk import CLOSE, WHOLE, Folk, standing
from hairdo import look_of
from tailor import ironed
from wardrobe import drape_shirt, drape_wrap, filled, shirt, wrap
import cloths, trims
LOOK = {**look_of("head_man_04"), **dict(rest={"smile": .42, "blink": .05}, crease=.42, hairy=.42, tan=.20, veins_hand=1.0, sinews=.9, rough_feet=.6)}
def dressed():
    p = Folk("villager_man", "m", "head_man_04", "man_old", LOOK, tall=1.65, lift=.014); f = p.f; hip = p.b.j[p.at["pelvis"]][2]
    w = wrap(f, top=float(hip + .06), low=.085, name="sarong"); g = drape_wrap(f, w); c = p.wear(g, "sarong", turned=[("sarong", "hem", .012), ("sarong", "end", .045)], hem=.010, thick=.0007); far = w.C * 500 / 1000 + .15
    c["paint"] = dict(pattern=cloths.checks("#5a1f28", [(0, .30, "#1c1c22"), (.115, .012, "#d8a838"), (.885, .012, "#d8a838"), (.5, .06, "#e8dcc0"), (.44, .014, "#e8dcc0"), (.56, .014, "#e8dcc0"), (.32, .03, "#d8a838"), (.68, .03, "#d8a838")], 92., (far * 1000 - 140, far * 1000 + 140, "#33101a", [(0, .2, "#5a1f28"), (.5, .05, "#e8dcc0"), (.3, .03, "#d8a838"), (.7, .03, "#d8a838")])), thread=.42, slub=.35, crumple=.10, rough=.84, seed=5)
    P, S = shirt(f, ease=.16, long=.70, sleeve=1.10, drop=.014); h = drape_shirt(f, P, S, inner=[filled(g.X, w.m), (*p.throat(), "neck")]); ironed(h, f); rows = [.600 - .092 * k for k in range(6)]
    c = p.wear(h, "shirt", arms=("sleeve",), turned=[("front", "hem"), ("back", "hem"), ("sleeve_l", "hem"), ("sleeve_r", "hem")], double=("collar",), strips=[("front", -.0135, .0135, .0010)], buttons=[("front", 0., y) for y in rows], hem=.018)
    c["paint"] = dict(pattern=cloths.lurik("#26303a", [(0, .20, "#b9a27a"), (.15, .025, "#b9a27a"), (.85, .025, "#b9a27a"), (.42, .05, "#7a2a22"), (.58, .05, "#7a2a22"), (.5, .022, "#b9a27a")], 24., "#1b222a"), thread=.60, slub=.8, crumple=.16, rough=.90, seed=9, holes=[("front", 0., y, .015, True) for y in rows]); c["button"], c["button_lift"] = "#2a221b", .0024
    s = trims.Songkok(*p.skull); LOOK_ = p.look; LOOK_["under"] = s.under; p.extra.append(("songkok", lambda p, l: s.parts(p.eyes, p.at["head"]), dict(songkok=s.picture)))
    z = []; p.extra.append(("sandals", lambda p, l: (z.append(trims.Sandals(p.b, l.map)), z[0].parts())[1], dict(sandal=lambda n: z[0].picture(max(1024, n // 4)), sandal_strap=lambda n: strap("#2f6fa8")))); return p
def strap(c):
    from person import linear, plain
    from ground import hexa
    return plain("sandal_strap", linear(hexa(c)), .42)
BOTH = True
VIEWS, STAGE = WHOLE, standing
if __name__ == "__main__": dressed().save()
