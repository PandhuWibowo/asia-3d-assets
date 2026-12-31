"""Uniforms: a shirt with a folded collar, tucked into trousers, with a belt, leather shoes, and everything that is sewn or pinned to it. One line of a recipe puts on one piece.
Names, cards, and badges are invented; none of them belongs to an authority, an army, or a company."""
import math
import numpy as np
import cloths, kit
from folk import Folk
from kit import Cloth, drawn, leather, metal, rounded, twilled, webbing
from limbs import Map
from shoes import Shoes
from solid import LEVEL
from tailor import beneath, cleared, coat, drape_coat, ironed, lapels, righted, without_sleeves
from wardrobe import drape_shirt, drape_trousers, filled, folded_in, four, hull, shirt, ss, trousers
def crest(c, light, dark, ground=None):
    """An invented emblem: a rising sun over three waves, inside a ring."""
    w, h = c.w, c.h; x, y = w / 2, h / 2; r = min(w, h) / 2; ground and c.rect(0, 0, w, h, ground); c.oval(x, y, r * .97, r * .97, light); c.oval(x, y, r * .86, r * .86, dark); c.rays(x, y - r * .05, r * .74, 11, light); c.oval(x, y - r * .05, r * .36, r * .36, dark); c.oval(x, y - r * .05, r * .28, r * .28, light)
    t = np.linspace(-math.pi + math.asin(.30 / .86), -math.asin(.30 / .86), 60); c.fan(np.c_[x + r * .86 * np.cos(t), y + r * .86 * np.sin(t)], dark)  # the sea, in front of the lower rays
    for k in range(3): low = .37 + .145 * k; wide = math.sqrt(.76 ** 2 - low ** 2); c.line([(x + r * a, y - r * low + r * .026 * math.cos(a * 15 + math.pi * k)) for a in np.linspace(-wide, wide, 60)], r * .05, light)
def pressed(light="#7b7c69", dark="#5c5d4e"):
    """The face of a plain plate buckle of painted steel: a raised rim, two ribs, and a rivet in every corner."""
    def draw(c):
        w, h = c.w, c.h; c.rect(0, 0, w, h, light); c.rect(4, 4, w - 4, h - 4, dark)
        for y in (.39, .61): c.line([(11, h * y), (w - 11, h * y)], 3.4, light)
        for x in (8.5, w - 8.5): [c.oval(x, y, 1.9, 1.9, light) for y in (9, h - 9)]
    return draw
def name_face(text, ground="#17171a", ink="#f2eee2", h=.018): return lambda c: (c.rect(0, 0, c.w, c.h, ground), c.rect(3, 3, c.w - 3, c.h - 3, ink), c.rect(4, 4, c.w - 4, c.h - 4, ground), c.text(text, c.w / 2, c.h / 2, 40 * h / .018, ink, .02, fit=c.w * .86))
def staff_face(ribbon, name, role, slot=False):
    """What is printed on a staff card. slot = the hole for the hook."""
    def draw(c): w, h = c.w, c.h; c.rect(0, 0, w, h, "#f6f4ee"); c.rect(0, h * (.79 if slot else .80), w, h, ribbon); c.text("KARTU STAF", w / 2, h * (.862 if slot else .90), h * .062, "#ffffff", .02, fit=w * .8); x0, x1, y0, y1 = w * .29, w * .71, h * .40, h * .75; c.rect(x0, y0, x1, y1, "#c9d6df"); c.oval(w / 2, y0 + (y1 - y0) * .60, (x1 - x0) * .20, (y1 - y0) * .22, "#a87f5f"); c.oval(w / 2, y0 + (y1 - y0) * .72, (x1 - x0) * .22, (y1 - y0) * .13, "#1b1512"); c.fan([(x0 + 4, y0), (x1 - 4, y0), (x1 - 14, y0 + (y1 - y0) * .26), (w / 2, y0 + (y1 - y0) * .36), (x0 + 14, y0 + (y1 - y0) * .26)], "#a08152"); c.text(name, w / 2, h * .315, h * .052, "#1a1a1c", .03, fit=w * .84); c.text(role, w / 2, h * .235, h * .040, "#555555", .0, fit=w * .7); c.bars(w * .24, h * .06, w * .52, h * .09, 5); slot and c.rect(w * .39, h * .926, w * .61, h * .952, "#3b3b3e")
    return draw
HIGH = .100  # how far the waistband lies above the joints of the hips
def trunk(g):
    """The points of a shirt that belong to the body, not to a sleeve."""
    k = np.zeros(g.n, bool); k[g.who[np.isin(g.piece, [i for i, x in enumerate(g.pieces) if x.name.startswith(("front", "back"))])]] = True; return k
def tucked(f, g, waist, off=.0035):
    """The part of a shirt that is inside the trousers lies flat on the body."""
    S = f.b.S[f.arm < .3]; zs = np.arange(waist - .16, waist + .02, .01); mid = S[np.abs(S[:, 2] - waist) < .02][:, :2].mean(0); a = np.linspace(-math.pi, math.pi, 181); R = []
    for z in zs: h = hull(S[np.abs(S[:, 2] - z) < .014][:, :2]) - mid; h = np.vstack([h, h[:1]]); q = np.concatenate([h[i] + (h[i + 1] - h[i]) * np.linspace(0, 1, 24)[:, None] for i in range(len(h) - 1)]); w = np.arctan2(q[:, 0], -q[:, 1]); o = np.argsort(w); R.append(np.interp(a, w[o], np.hypot(*q[o].T), period=2 * math.pi))
    R = np.array(R); X = g.X.astype(float); d = X[:, :2] - mid; r = np.hypot(*d.T); w = np.arctan2(d[:, 0], -d[:, 1]); u = np.clip((w + math.pi) / (2 * math.pi) * 180, 0, 179.999); v = np.clip((X[:, 2] - zs[0]) / .01, 0, len(zs) - 1.001); i, j = v.astype(int), u.astype(int); p, q = v - i, u - j; own = (R[i, j] * (1 - q) + R[i, j + 1] * q) * (1 - p) + (R[i + 1, j] * (1 - q) + R[i + 1, j + 1] * q) * p; low = (X[:, 2] < waist) & trunk(g); k = ss(X[:, 2], waist + .001, waist - .012) * low; goal = np.minimum(r, own + off + .0015 * (np.sin(w * 40) * .5 + .5)); new = r + (goal - r) * k; g.X[:, :2] = (mid + d * (new / np.maximum(r, 1e-6))[:, None]).astype(g.X.dtype)
class Uniform:
    def __init__(u, name, group, face, body, look, tall, lift=.024, hair=None):
        p = u.p = Folk(name, group, face, body, look, tall=tall, lift=lift); p.hair = hair; u.f = p.f; u.hip = float(p.b.j[p.at["pelvis"]][2]); u.waist = u.hip + HIGH; u.map = Map(p.b, p.look, 3); u.feet, u.under = [], []
    def add(u, title, parts, pictures): u.p.extra.append((title, lambda p, l: parts, pictures)); return u
    def shoes(u, kind="derby", colour="#14110f", **how): s = Shoes(u.p.b, u.map, kind, colour, **how); u.feet = s.solid(); u.seen = [(u.p.b.there(V, *four(W)), T) for _, V, T, _, W in s.parts()]; u.p.shod = u.seen if s.how["front"] < 0 else True; return u.add("shoes", s.parts(), s.pictures())
    def shirt(u, colour, ease=.110, sleeve=.42, wide=.375, cuff=0., fold=.044, stand=.030, pockets=2, flaps=True, button="#d8d2c2", tuck=True, pattern=None, twill=True, rows=6, placket=0., fit=.70, blouse=.017, inner=(), **how):
        p, f = u.p, u.f; P, S = shirt(f, ease=ease, fit=fit, sleeve=sleeve, wide=wide, cuff=cuff, stand=stand, fold=fold, drop=.024, tuck=u.waist if tuck else None, blouse=blouse, **how); g = drape_shirt(f, P, S, inner=[*inner, (*p.throat(), "neck")]); ironed(g, f); righted(g, f); e = g.step; net = lambda v: round(v / e) * e; L = P[0].L; ends = [("sleeve_l", "hem"), ("sleeve_r", "hem")] if not cuff else [("cuff_l", "low"), ("cuff_r", "low")]; low = net(placket); band, more, lines, holes = [("front", -net(.0135), net(.0135), .0010, *((low, L) if placket else ()))], [], [], []; y1, x0, x1 = net(L - .172), net(.040), net(.148); top = L - .078; at = [("front", 0., top - .012 - .088 * k) for k in range(rows)]; at = [b for b in at if b[2] > max(.050, low + .015)]; lines += [("front", [(s * .0105, low + .003 * (low > 0)), (s * .0105, top)]) for s in (-1, 1)]; lines += [("front", [(-.0105, low + q), (.0105, low + q)]) for q in (.003, .020)] if placket else []; holes += [(a, b, c, .015, True) for a, b, c in at]
        for s in (1, -1)[:pockets]:
            a, b = sorted((s * x0, s * x1)); y0 = y1 - net(.126); band.append(("front", a, b, .0012, y0, y1)); lines.append(("front", [(a + .002, y1), (a + .002, y0 + .002), (b - .002, y0 + .002), (b - .002, y1)]))
            if flaps: v0, v1 = y1 - net(.028), y1 + net(.018); band.append(("front", a, b, .0026, v0, v1)); lines.append(("front", [(a + .003, v1 - .002), (a + .003, v0 + .003), (b - .003, v0 + .003), (b - .003, v1 - .002), (a + .003, v1 - .002)])); at.append(("front", (a + b) / 2, v0 + .011, .0026)); holes.append(("front", (a + b) / 2, v0 + .011, .013, True))
            else: lines.append(("front", [(a + .002, y1 - .020), (b - .002, y1 - .020)]))
        stiff = [q for q in ("collar", "fall", "cuff_l", "cuff_r") if q in [x.name for x in P]]; tuck and tucked(f, g, u.waist); c = p.wear(g, "shirt", arms=("sleeve", "cuff"), turned=[*([] if tuck else [("front", "hem"), ("back", "hem")]), *([] if cuff else ends)], double=stiff, strips=band, buttons=at, hem=.022); fold and lines.append(("fall", _inset(P, "fall", .0055))); lines += [(q, _inset(P, q, .0045)) for q in stiff if q.startswith("cuff")]; c["paint"] = dict(pattern=pattern or cloths.even_colour(colour), thread=.42, twill=twill, slub=.25, crumple=.13, rough=.86, seed=7, holes=holes, stitches=lines); c["button"], c["button_lift"] = button, .0024; u.top_, u.pocket = c, (x0, x1, y1, L)
        if tuck: X = g.X[(g.X[:, 2] < u.waist + .03) & trunk(g)]; k = (f.arm < .3) & (np.abs(p.b.S[:, 2] - u.waist) < .02); u.under.append(filled(X[np.abs(X[:, 0]) < .30].astype(float), p.b.S[k][:, :2].mean(0)))
        return u
    def trousers(u, colour, pattern=None, twill=True, hem=.050, thread=.50, **how):
        p, f = u.p, u.f; how.setdefault("shoes", how.get("gather") or (.100 if u.feet else 0.)); P, S = trousers(f, top=HIGH, hem=hem, **how); g = drape_trousers(f, P, S, inner=[*u.under, *u.feet]); u.feet and cleared(g, f, u.seen, hold=folded_in(g)); lines = []
        for s, sg in (("l", 1), ("r", -1)): fr = [x for x in P if x.name == f"front_{s}"][0]; w = fr.edges[fr.names.index("waist")]; o = fr.edges[fr.names.index("out")]; o = o if o[0, 1] > o[-1, 1] else o[::-1]; top = o[0]; low = o[np.argmin(np.abs(o[:, 1] - (top[1] - .165)))]; inn = np.sign(w[:, 0].mean() - top[0]) or -sg; lines += [(fr.name, [top + (inn * .030, -.004), low + (inn * .002, 0)]), (fr.name, [top + (inn * .036, -.004), low + (inn * .008, 0)])]
        c = p.wear(g, "trousers", turned=[(x.name, "hem") for x in P], hem=.030); c["paint"] = dict(pattern=pattern or cloths.even_colour(colour), thread=thread, twill=twill, slub=.25, crumple=.14, rough=.88, seed=11, stitches=lines); u.legs = c; return u
    def belt(u, colour="#15120f", high=.036, buckle="frame", metal="#b9b4a8", picture=None, finish=(.30, 1., .35), loops=True, thick=.0034):
        from kit import belt, buckle as clasp, keeper
        from shoes import metal as bright
        p = u.p; parts = belt(p, u.legs, u.waist - .004, high, thick); parts += clasp(p, buckle, picture=picture, size=(.046, high + .012) if buckle == "frame" else (.056, high + .006)); parts += keeper(p, .046) if buckle == "frame" else []; loops and kit.loops(p, u.legs); return u.add("belt", parts, dict(belt=leather(colour, p.way["C"], high, holes=(4, 29, 54, 79) if buckle == "frame" else ()), buckle=(lambda n: bright("buckle", metal, .26)) if not picture else drawn(picture, 56, round(high * 1000 + 6), *finish, mm=56., both=1)))
    def straps(u, colour, picture=None, wide=.046): parts = kit.straps(u.p, u.top_, wide); spots = [x[5] for x in parts]; s = [kit.stud(u.p, q, .0055, "strap_button") for q in spots]; return u.add("straps", [x[:5] for x in parts] + s, dict(strap=picture or twilled(colour, wide * 1000), strap_button=lambda n: metal("strap_button", "#a98a4a", .34)))
    def name(u, text, ground="#17171a", ink="#f2eee2", side=-1, w=.074, h=.018):
        x0, x1, y1, L = u.pocket; a = kit.plate(u.p, Cloth(u.top_), "front", side * (x0 + x1) / 2, y1 + .030 + h / 2, w, h, "name_plate", .0016); draw = name_face(text, ground, ink, h); return u.add("name_plate", [a], dict(name_plate=drawn(draw, round(w * 4000), round(h * 4000), .30, 0., .12, .5, mm=w * 1000)))
    def pin(u, draw, side=1, size=.024): x0, x1, y1, L = u.pocket; t = np.linspace(0, 2 * math.pi, 41)[:-1] if LEVEL[0] == 0 else np.linspace(0, 2 * math.pi, 17)[:-1]; a = kit.plate(u.p, Cloth(u.top_), "front", side * (x0 + x1) / 2, y1 + .030 + size / 2, size, size, "pin", .0018, outline=np.column_stack([np.cos(t), np.sin(t)]) / 2); return u.add("pin", [a], dict(pin=drawn(draw, 200, 200, .28, .9, .35, mm=size * 1000)))
    def badge(u, draw, side="l", size=(.062, .070), down=.085, shape=None):
        """A sewn badge on the upper sleeve."""
        t = np.linspace(0, 2 * math.pi, 49)[:-1] if LEVEL[0] == 0 else np.linspace(0, 2 * math.pi, 21)[:-1]; s = [x for x in u.top_["g"].pieces if x.name == f"sleeve_{side}"][0]; top = max(e[:, 1].max() for e in s.edges); e = lambda v: np.sign(v) * np.abs(v) ** .62; O = np.column_stack([e(np.cos(t)) * size[0], e(np.sin(t)) * size[1]]) / 2 if shape is None else shape; a = kit.patch(u.p, Cloth(u.top_), f"sleeve_{side}", 0., top - down, O, "badge", .0016); return u.add(f"badge_{side}", [a], {"badge": drawn(draw, round(size[0] * 4000), round(size[1] * 4000), .82, 0., .25, 0., mm=size[0] * 1000, thread=1)})
    def card(u, ribbon, name, role, stripes=((.5, .10, "#e9e4d6"),), long=.36):
        parts = kit.card(u.p, u.top_, long=long); return u.add("staff_card", parts, dict(ribbon=webbing(ribbon, stripes), hook=lambda n: metal("hook", "#a9a69e", .30), card=drawn(staff_face(ribbon, name, role), 224, 352, .22, 0., 0., .7, mm=56.)))
    def stethoscope(u, colour="#1b2433"):
        from person import linear, plain
        from ground import hexa
        lying = [x for title, get, _ in u.p.extra if title == "lapels" for x in get(None, None)]; parts = kit.stethoscope(u.p, u.p.cloth[:1] + u.p.cloth[2:], lying); return u.add("stethoscope", parts, dict(rubber_tube=lambda n: plain("rubber_tube", linear(hexa(colour)), .38), ear_tip=lambda n: plain("ear_tip", linear(hexa("#17181b")), .45), steel=lambda n: metal("steel", "#c9ccd0", .20)))
    def coat(u, colour, twill=False, pockets=(), buttons=(), button="#e8e4da", closed=False, thread=.50, wide_lapel=.074, stitched=True, rough=.86, seed=15, over_short=False, pattern=None, **how):
        """A coat over everything that is worn so far. pockets = [(side, x0, x1, y0, y1)] on the fronts, metres from the middle and from the hem; buttons = heights from the hem; closed = the first of them holds the fronts together. over_short = the shirt below has short sleeves, which the coat hides."""
        p, f = u.p, u.f; worn = list(p.cloth); [without_sleeves(c) for c in worn if over_short and c["name"] == "shirt"]; P, S = coat(f, **how); g = drape_coat(f, P, S, worn, closed=buttons[:1] if closed else ()); e = g.step; net = lambda v: round(v / e) * e; band, lines = [], []
        for side, x0, x1, y0, y1 in pockets: q = "front_l" if side > 0 else "front_r"; a, b = sorted((side * net(x0), side * net(x1))); y0, y1 = net(y0), net(y1); band.append((q, a, b, .0014, y0, y1)); lines += [(q, [(a + .003, y1), (a + .003, y0 + .003), (b - .003, y0 + .003), (b - .003, y1)]), (q, [(a + .003, y1 - .022), (b - .003, y1 - .022)])]
        at = [("front_l", 0., y) for y in buttons]; edge = [("front_l", "open", .055), ("front_r", "open", .055), ("front_l", "vee", .055), ("front_r", "vee", .055)]; c = p.wear(g, "coat", arms=("sleeve",), turned=[("front_l", "hem"), ("front_r", "hem"), ("back", "hem"), ("sleeve_l", "hem"), ("sleeve_r", "hem"), *edge], strips=band, buttons=at, hem=.030, thick=.0012); c["paint"] = dict(pattern=pattern or cloths.even_colour(colour), thread=thread, twill=twill, slub=.2, crumple=.12, rough=rough, seed=seed, stitches=lines, holes=[(q, x, y, .018, False) for q, x, y in at]); c["button"], c["button_lift"] = button, .0026; u.over = c; [beneath(x, c) for x in worn]
        return u.add("lapels", lapels(p, c, worn, wide=wide_lapel), dict(coat_trim=twilled(colour, 80., 520., stitched=stitched, seed=seed, thread=thread)))
def _inset(P, name, d):
    """A line d metres inside the free edges of a collar or a cuff."""
    p = [x for x in P if x.name == name][0]; E = dict(zip(p.names, p.edges)); L = np.vstack([E["end_b"][::-1] if False else E["end_a"][::-1], E["low"][::-1], E["end_b"][::-1]]); c = L.mean(0); from garb import away; out = []
    for q in L: v = c - q; v = v / max(np.linalg.norm(v), 1e-9); out.append(q)
    L = np.array(out); lo, hi = np.vstack(p.edges).min(0), np.vstack(p.edges).max(0); return [(float(np.clip(x, lo[0] + d + .004, hi[0] - d - .004)), float(max(y, lo[1] + d) + (d if y < hi[1] - .02 else 0))) for x, y in L[:: max(1, len(L) // 24)]]
