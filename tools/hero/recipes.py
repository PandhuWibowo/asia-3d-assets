"""What each material is made of and what use does to it. sort() finds the kind of a material by its name and values, and every kind has a recipe that adds
grain, scratches, dust, and dirt to the colour the asset already has. Lengths are metres; g.k makes the pattern finer on small things."""
import copy, re
from nodes import G, X, lin
DUST, GRIME, HAZE = "#98907f", "#211e1a", "#a9a49a"
RULES = [  # the first line that fits decides
    ("leaf", r"^(leaf|rice_(green|ripe|growing|seedling)|panicle|spray_|bakso_carving)"), ("mirror", r"^mirror"), ("tyre", r"^tyre"), ("water", r"(_water$|^water$|^water_ripples)"),
    ("liquid", r"^(tea|broth|soy_black|vinegar|milk_tea|tea_brown|frying_oil|chili|fish_amber|sambal|coffee_dark)$"), ("gilt", r"^(gilt|gold|cap_gold|brass|bronze|copper)"),
    ("paper", r"(paper|folder|card)"), ("print", r"(label|sign$|sign_|_menu|poster|totem|banner|_art$|print|panel$|livery|plate$|plate_text|pump_face|keypad|calendar|notice|whiteboard|screen_sheet|phone_home|bakso_(alu|wood|rooster)|kilato_(sign|pole)|delman_(side|front|back)|band_|^frieze|pole_(danger|drain|number|room))"),
    ("fruit", r"^(tomato|lime|lemon|orange_fruit|mangosteen|avocado|calyx)$"), ("food", r"^(bakso|chicken|cabbage|coconut|cracker$|cream$|cucumber|dumpling|greens|lele|liver|long_bean|meatball|noodle_(white|yellow)|pearl$|tempeh|tofu|basil|banana|lily|lavender|rice_grain|violet|chili_red|food)"),
    ("rotor", r"^(brake_)?disc$"), ("lens", r"^(red|orange|lamp_(red|amber|green)(_bus)?|amber)$"), ("glass", r"(glass|^pane_|^screen|^lens$|lamp_lens|eye_dark|spandrel)"), ("chrome", r"^(chrome|lamp_chrome|tin$|pot_steel|bus_rim|phone_frame|steel_bright)"),
    ("stone", r"^(rustic|roof_(felt|slab|tiles|rusty)|volcano|carving|flaked|harbour|ochre|post_grey|smooth_white|shaft|track_red)"), ("fur", r"^(horse_hide|horse_hair|fur_)"), ("rust", r"(rust|^pin_iron)"),
    ("cloth", r"(cloth|fabric|^felt|^tie_|burlap|carpet|cord_|rope|tarp|umbrella|canvas|canopy|lining|hood$|pompom|bus_seat|fringe|cushion|closure|straw|rein)"), ("leather", r"(leather|vinyl|becak_seat|^seat$|drum_skin|skin_worn|strap)"),
    ("laminate", r"(laminate_(white|grey|black|beige)|melamine|formica)"),
    ("wood", r"(wood|timber|planks|teak|lacquer|laminate|door_|^frame$|joinery|rattan|trough|boards|basket_weave|parquet|bamboo|beam_)"),
    ("net", r"^mesh_"), ("rubber", r"(rubber|cable|arch_dark|bus_floor)"), ("bare", r"^(steel$|metal$|aluminium|lead$|engine|iron$|wok|reflective|lightning)"),
    ("stone", r"(concrete|plaster|wall|stone|marble|tiles|tile|brick|asphalt|cobble|pavement|paving|granite|andesite|slab|floor|ceiling|terra|porcelain|ceramic|pot_clay|soil|mud|rock|laterite|dust|skirting|shingles|thatch|bark|bone|hoof|grass|hedge)"),
    ("paint", r"(paint|powder|steel_|metal_|iron_|pole_|frame_white|delman|bus_(roof|black|inner)|rim|gas_green|cart_|box_|rail_|shutter|shelf|mast|kilato|cladding|dish|dome|enamel|pearl_white|becak|roof_|tube_black|plastic_smooth|phone_back|line_white|seat_(red|white))"),
]
def sort(name, metal, alpha, glow, cut):
    """leaf = picture with holes, lamp = shines by itself, clear = see-through"""
    if cut: return "leaf"
    if glow > .3: return "lamp"
    if alpha < 1 and not re.search(r"_water$|water_ripples|tea_brown", name): return "clear"
    for kind, rule in RULES:
        if re.search(rule, name): return kind
    return "bare" if metal > .6 else "plastic"
# How much a kind of thing is used: 0 = from the shop, 1 = years in the street. dirt = dust and mud from outside.
USE = dict(vehicles=(.5, .55), street=(.65, .6), market=(.7, .55), buildings=(.6, .5), instruments=(.28, .12), furniture=(.32, .15), interiors=(.22, .12), gear=(.25, .15), products=(.12, .05), landmarks=(.5, .4), nature=(.3, .3), parts=(.30, .16), textiles=(.06, .02))
OWN = dict(luxury_mpv=(.06, .10), electric_suv=(.05, .08), maxi_scooter_elegant=(.14, .13), maxi_scooter_sport=(.14, .13), underbone_motorcycle=(.32, .35), motor_yacht=(.05, .05), becak=(.62, .6), delman=(.42, .4), city_bus=(.4, .55), intercity_bus=(.35, .5), pickup_truck=(.5, .5), gas_cylinder=(1., .45), water_gallon=(.35, .1), office_desk=(.14, .05), office_chair=(.2, .1), meeting_table=(.12, .05),
    filing_cabinet=(.4, .12), plastic_chair=(.45, .35), plastic_stool=(.45, .35), wooden_crate=(.8, .5), delivery_bag=(.45, .35), ojol_helmet=(.35, .2), desktop_computer=(.18, .1), smartphone=(.1, .02), feature_phone=(.5, .1), bubble_tea_stand=(.2, .15), downhill_bike=(.55, .50))
class Thing:
    """Masks that all recipes of one model share. low = height up to which the road splashes."""
    def __init__(s, name, category, size, low, high): s.wear, s.dirt = OWN.get(name, USE.get(category, (.4, .3))); s.outside = category in ("vehicles", "street", "market", "buildings", "landmarks", "nature"); s.k = min(max((2.2 / size) ** .6, 1.), 6.); s.low, s.high, s.size = low, high, size; own = settings(name); s.k = own.get("fine", max(s.k, 2.6) if category == "parts" else s.k); s.spots = own.get("spots", ()); s.stones = own.get("stones", 0.); s.discs = ()  # discs = (middle, axis, radius) of every brake disc, from asset.py
    def masks(s, g):
        def make():
            g.k = s.k; z = g.sep(g.pos())[2]; nz = g.sep(g.nrm())[2]; big, mid, fine = g.fine(2.1, 3, gain=1.8), g.fine(10, 5, .6, gain=1.7), g.fine(80, 4, .65, gain=1.5); cav = g.ss(g.ao(.05), .88, .36); wide = g.ss(g.ao(.5), .75, .15); up = g.ss(nz, .3, .95); down = g.ss(nz, -.3, -.9); side = g.ss(nz.abs(), .55, .2); h = (z - s.low) / max(s.high - s.low, 1e-3); splash = g.ss(z, s.low + .75, s.low + .12) if s.outside else 0. * z
            edge = g.edge() * (1. - cav); foot = g.ss(h, .16, .02); run = g.ss(g.fine(15, 4, .62, stretch=(1, 1, .055), seed=14, gain=1.9), .60, .92) * side; prone = (foot * .75 + edge * .55 + cav * .25).clamp(); spot = 0.
            for (x, y, height), r, k in s.spots: away = g.node("VectorMath", operation="DISTANCE"); g.put(away.inputs[0], g.pos()); g.put(away.inputs[1], (x, y, height)); q = g.ss(X(g, away.outputs["Value"]), r, r * .25) * k; spot = q if not isinstance(spot, X) else spot.max(q)
            if s.stones: spot = (g.ss(nz, -.05, -.60) * s.stones).max(spot)
            return dict(z=z, big=big, mid=mid, fine=fine, cav=cav, wide=wide, up=up, down=down, side=side, h=h, splash=splash, edge=edge, foot=foot, run=run, prone=prone, spot=spot)
        return g.once("shared", make)
def fine(g, scale, *a, **q): return g.noise(scale * g.k, *a, **q)
G.fine = fine
def board(g):
    """(long direction of the part, its random number, metres along it, what is left across it)"""
    def frame(): a = g.attr("axis"); r = g.attr("part", "Fac"); p = g.pos(); s = g.dot(p, a); rest = g.shifted_by(p, a, s); return a, r, s, rest
    return g.once("grain", frame)
def grain(g, across=90., along=3.5, seed=0., **q):
    """Noise stretched along the long side of the part, for wood and brushed metal."""
    a, r, s, rest = board(g); at = g.shifted_by(g.scaled(rest, (across * g.k,) * 3), a, s * (-along * g.k)); n = g.node("VectorMath", operation="ADD"); g.put(n.inputs[0], at); g.put(n.inputs[1], g.vec(r * 91., r * 37., r * 53. + seed)); return g.noise(1., at=X(g, n.outputs[0]), **q)
def shifted_by(g, p, a, s):
    """p - a * s"""
    n = g.node("VectorMath", operation="SCALE"); g.put(n.inputs[0], a); g.put(n.inputs["Scale"], s); m = g.node("VectorMath", operation="SUBTRACT"); g.put(m.inputs[0], p); g.put(m.inputs[1], X(g, n.outputs[0])); return X(g, m.outputs[0])
G.shifted_by = shifted_by
def light(g, c): return g.dot(c, (.2126, .7152, .0722))
def sun(g, c, k=1.4, grey=.15):
    """What years in the sun do to a colour: the same colour, lighter and a little duller. Mixing white into it would make dark red wood and tarpaulins look like chalk."""
    b = g.mix(1., c, (k, k, k, 1.), "MULTIPLY"); l = light(g, b); return g.mix(grey, b, g.vec(l, l, l))
def soiled(g, m, q, t, film=1., mud=1., cav=.6):
    """Dust that lies in patches on top and in hollows, streaks that the rain draws, then what the road throws up."""
    d = t.dirt; top = g.ss(m["up"] * .42 + (m["big"] - .5) * .30 + (m["mid"] - .5) * .24, .14, .84); f = ((top * .34 + m["splash"] * .30).clamp() * film).max(m["cav"] * cav * g.ss(m["mid"], .12, .62)) * min(d * 1.35, 1.); w = 0.
    if t.outside: x, r = g.dots(95 * t.k ** .5, 1.7); y, r2 = g.dots(230 * t.k ** .7, 4.1); rag = (g.fine(160, 3, .7, seed=15) - .5) * .42; x, y = x + rag, y + rag; spots = (g.ss(x, .30, .18) * g.ss(m["splash"] * .55 + (m["big"] - .5) * .25 - r, 0., .02)).max(g.ss(y, .33, .22) * g.ss(m["splash"] * .60 + (m["big"] - .5) * .3 - r2, 0., .02)) * m["side"]; crust = g.ss(m["splash"] * .55 + (m["mid"] - .5) * .55 + (m["fine"] - .5) * .28 + m["cav"] * .10, .60, .82); w = ((crust * .85).max(spots * .75) * mud * min(d * 1.5, 1.)).clamp()
    f = f.clamp(); run = m["run"] * g.ss(m["big"], .35, .7) * min(d * .9 + t.wear * .25, .8) * film; c = g.mix(run * .40, q["color"], GRIME); c = g.mix(f * (.62 + (m["fine"] - .5) * .5), c, DUST); r = g.lerp(f.min(.9), q["rough"] + run * .12, .80); h = q["height"]; k = q["metal"]; k = k * (1. - f * .8) if isinstance(k, X) or k else 0.
    if t.outside: c = g.mix(w, c, g.mix(m["fine"], "#51483c", "#7d7262")); r = g.lerp(w, r, .92); h = h + w * (.00030 + m["fine"] * .0005); k = k * (1. - w) if isinstance(k, X) else 0.
    return {**q, "color": c, "rough": r, "metal": k, "height": h}
def rusty(g): n = g.fine(150, 5, .7, gain=1.6); return g.mix(g.fine(38, 4, .6, gain=1.8), g.mix(n, "#2c150c", "#6e3517"), g.mix(n, "#5a2a13", "#a4602c"))
def scratches(g, amount, seed=0):
    """Thin lines in a few directions, in groups where something rubbed along. Some are long and deep, most are hair-thin."""
    out = 0.
    for i, (a, b, c, wide_, dense) in enumerate(((.8, .5, .3, 420., 7.), (-.4, .9, .2, 640., 11.), (.3, -.5, .8, 520., 9.), (.6, .7, -.4, 260., 4.))):
        s = g.dot(g.pos(), (a, b, c)); u = g.sep(g.pos()); bend = (g.fine(3., 2, seed=21 + i + seed) - .5) * .05 / g.k; n = g.noise(1., 2, .5, at=g.vec((s + bend) * wide_ * g.k, (u[i % 3] + u[(i + 1) % 3]) * dense * g.k, i * 9.7 + seed), gain=1.); line = g.ss(n, .700, .735) * g.ss(g.fine(4.5, 3, seed=11 + i + seed, gain=1.9), .42, .78) * g.ss(g.fine(15., 2, seed=31 + i + seed, gain=1.8), .40, .62); out = line if i == 0 else out.max(line * (1. if i < 3 else .9))
    return (out * amount).clamp()

def marks(w, least, more):
    """How strong the scratches are: a thing from the shop has hardly any, and with years of use they grow slowly."""
    return min(least + w * more, w * 2.)
def paint(g, t, b, under="#9b988b", iron=1., plastic_=False):
    """Paint on metal: faded in patches, scratched, chipped to the primer and the bare sheet, with rust that starts at the foot and the rims. iron = 0 for aluminium, which does not rust, plastic_ = True for plastic below the paint."""
    m = t.masks(g); w = t.wear; c0 = b["color"]; fade = g.ss(m["up"] * .42 + (m["big"] - .5) * .30 + (m["mid"] - .5) * .12, .05, .90) * w; c = g.mix(fade * .55, c0, sun(g, c0, 1.30, .18)); c = g.mix((((g.fine(5.5, 2, seed=3, gain=2.) - .5) * .8).abs() * (.25 + w * .4)).clamp(), c, g.mix(.6, c0, "#0c0f0e"))
    stain = g.ss(m["prone"] * .62 + (m["mid"] - .5) * .75 + (m["fine"] - .5) * .3 + m["run"] * .22, .74 - .30 * w, 1.14 - .30 * w) * iron; c = g.mix(stain * .58, c, g.mix(m["fine"], "#5e3317", "#93602f"))
    chip = g.fine(34, 6, .72, gain=1.35) + m["edge"] * .13 + m["prone"] * .06 + m["spot"] * .16 + (g.fine(6, 2, seed=2, gain=1.6) - .5) * .16; lo = .842 - .180 * w; bare, core = g.ss(chip, lo, lo + .014), g.ss(chip, lo + .024, lo + .048); s = scratches(g, marks(w, .35, .75)); deep = g.ss(s, .55, .85) * g.ss(m["mid"], .40, .62)
    c = g.mix(s * .55, c, g.mix(.62, c0, "#d2d4cc")); c = g.mix(deep * .75, c, under); c = g.mix(bare, c, under); metal_ = rusty(g) if iron else under if plastic_ else "#a7abad"; c = g.mix(core, c, metal_); r = b["rough"] + (m["mid"] - .5) * .07 + fade * .05 + s * .20 + stain * .30; r = g.lerp(bare, r, .62); r = g.lerp(core, r, .9 if iron else .42); k = b["metal"] if isinstance(b["metal"], X) or b["metal"] else 0.; k = g.lerp(core, k, 0. if iron or plastic_ else .9)
    return soiled(g, m, dict(color=c, rough=r, metal=k, height=(g.fine(150, 2, seed=5) * .000035 + g.fine(16, 2, seed=6) * .00022 - bare * .00013 + core * (g.fine(260, 3, seed=7) * .0003 - .0001) * iron - s * .00004 - deep * .00006) / g.k), t, .8, .9, .55)
def anodized(g, t, b):
    """Aluminium with a coloured skin: fine grain from blasting, thin bright scratches, and bare metal where stones, shoes, and hands wore the skin away."""
    m = t.masks(g); w = t.wear; s = scratches(g, marks(w, .30, .70), seed=40); at = (m["edge"] * .8 + m["spot"] * .55).clamp(); nick = g.fine(52, 6, .72, seed=8, gain=1.45) + at * .20 + (g.fine(7, 2, seed=5, gain=1.6) - .5) * .24; lo = .915 - .150 * w; gone = g.ss(nick, lo, lo + .018); rub = (g.ss(at * .9 + (m["mid"] - .5) * 1.1 + (m["big"] - .5) * .5, .42, 1.10) * w).clamp(); open_ = gone.max(s * .62)
    c = g.mix(rub * .38, b["color"], g.mix(.45, b["color"], "#a6a8aa")); c = g.mix(((g.fine(8, 3, seed=6, gain=1.8) - .5).abs() * .5).clamp(), c, g.mix(.5, c, "#050506")); c = g.mix(open_, c, g.mix(m["fine"], "#8f9193", "#c2c4c6")); k = b["metal"] if isinstance(b["metal"], X) or b["metal"] else 0.
    return soiled(g, m, dict(color=c, rough=g.lerp(gone, b["rough"] + (m["mid"] - .5) * .14 - rub * .10 + s * .08, .34), metal=g.lerp(open_, g.lerp(rub, k, .7), .95), height=(g.fine(1100, 2, seed=1) * .000028 - gone * .00007 - s * .00003) / g.k), t, .8, .9, .7)
def lacquer(g, t, b):
    """Painted plastic, as the body of a motorcycle: under a chip lies black plastic, and nothing rusts."""
    return paint(g, t, b, "#2a2b2d", 0., True)
def enamel(g, t, b):
    """The paint of a car that is washed every week: smooth and deep, with the finest waves of the spray gun, hair-thin rings from the sponge, and a breath of dust near the road."""
    m = t.masks(g); w = t.wear; ring = scratches(g, .10 + w * .5, seed=20); peel = g.fine(130, 2, .5, seed=5) * .000012 + g.fine(36, 2, .5, seed=6) * .000030; c = g.mix((m["cav"] * .35 * (t.dirt + .1)).clamp(), b["color"], GRIME); c = g.mix(ring * .10, c, g.mix(.5, b["color"], "#d8d8d6"))
    return soiled(g, m, dict(color=c, rough=(b["rough"] * .85 + ring * .10 + (m["mid"] - .5) * .03).max(.06), metal=b["metal"], height=(peel - ring * .000008) / g.k), t, .55, .8, .30)
def cast(g, t, b):
    """Aluminium from the mould: a fine pebbled skin, dull where it oxidised, bright on worn edges, with oil and road dust in the corners."""
    m = t.masks(g); w = t.wear; skin = g.fine(620, 3, .65, seed=1, gain=1.5); dull = g.ss(g.fine(14, 4, .6, seed=6, gain=1.7) * .6 + m["big"] * .4, .42, .80); s = scratches(g, .16 + w * .5, seed=50); oil = g.ss(m["cav"] * .90 + (g.fine(38, 5, .62, seed=9, gain=1.7) - .5) * .60, .34, .85) * min(.30 + t.dirt, 1.)
    c = g.mix(dull * .34, b["color"], g.mix(.5, b["color"], "#827f76")); c = g.mix((m["edge"] * .40 + s * .40).clamp(), c, g.mix(.55, b["color"], "#d8dadb")); c = g.mix(oil * .68, c, g.mix(m["fine"], "#15110d", "#3a3228")); k = b["metal"] if isinstance(b["metal"], X) or b["metal"] else .8
    return soiled(g, m, dict(color=c, rough=(b["rough"] + .05 + (skin - .5) * .16 + dull * .12 - m["edge"] * .10 + s * .06 + oil * .10).max(.15), metal=g.math("MULTIPLY", 1. - oil * .75, k), height=(skin * .00007 + g.fine(150, 2, seed=5) * .00008 - s * .00002 + oil * m["fine"] * .00010) / g.k), t, .8, .8, .7)
def grained(g, t, b):
    """Black plastic from a mould with a leather grain. The sun turns it grey, and it is never quite clean between the grains."""
    q = plastic(g, t, b); cell, _ = g.dots(780 * g.k, feature="DISTANCE_TO_EDGE"); ridge = g.ss(cell, .02, .20); return {**q, "color": g.mix((1. - ridge) * (.34 * t.dirt + .02), q["color"], DUST), "height": q["height"] + ridge * .00008 / g.k}
def slick(g, t, b):
    """Hard black legs of a fork: polished along their length, with a film of oil, a few hair-thin scratches, and hardly any dust."""
    m = t.masks(g); br = grain(g, 900., 5., detail=2.); s = scratches(g, .16 + t.wear * .22, seed=70); film = g.ss(m["big"] * .6 + m["mid"] * .4, .40, .72); c = g.mix(s * .45, b["color"], "#8c8e90"); return soiled(g, m, dict(color=c, rough=(b["rough"] + (br - .5) * .07 + film * .07 + s * .10).max(.05), metal=b["metal"], height=((br - .5) * .000006 - s * .000012) / g.k), t, .30, .35, .3)
def greasy(g, t, b):
    """Chains and gears: bright where they run, black grease with dust in it everywhere else."""
    m = t.masks(g); clean = copy.copy(t); clean.dirt = t.dirt * .30; q = bare(g, clean, b); lump = g.ss(m["cav"] * .85 + (g.fine(46, 5, .62, seed=9, gain=1.7) - .5) * .75 - m["edge"] * .45, .16, .60) * min(.45 + t.dirt, 1.); c = g.mix(lump * .92, q["color"], g.mix(m["fine"], "#0b0a09", "#2a251e")); k = q["metal"]
    return {**q, "color": c, "rough": g.lerp(lump, q["rough"], .34 + (m["fine"] - .5) * .3), "metal": k * (1. - lump * .92) if isinstance(k, X) else 0., "height": q["height"] + lump * (.00010 + m["fine"] * .00012) / g.k}
def rotor(g, t, b):
    """Brake disc: rings where the pads run, a dull laser-cut finish on the arms. Distances from the axis are shares of the radius of the disc."""
    m = t.masks(g); r = None; q = bare(g, t, b)
    if not t.discs: return q
    for middle, axis, radius in t.discs: d = g.shifted(g.pos(), [-v for v in middle]); n = g.node("VectorMath", operation="LENGTH"); g.put(n.inputs[0], g.shifted_by(d, axis, g.dot(d, axis))); far = X(g, n.outputs["Value"]) / radius; r = far if r is None else r.min(far)
    band = g.ss(r, .817, .833); line = g.noise(1., 3, .7, at=g.vec(r * 528., m["big"] * .4, 0.), gain=1.7); wide = g.noise(1., 2, .5, at=g.vec(r * 53., 0., 3.), gain=1.6); groove = g.ss(line, .58, .80)
    c = g.mix(band, g.mix(.40, q["color"], "#5b5a57"), g.mix((wide * .30 + groove * .16).clamp(), g.mix(.35, b["color"], "#d2d2d0"), g.mix(m["mid"], "#7b746a", "#8a7f86"))); return {**q, "color": g.mix(m["cav"] * .45 * t.dirt, c, "#2a2521"), "rough": g.lerp(band, q["rough"] + .12, .24 + groove * .10 + (wide - .5) * .12), "height": g.lerp(band, q["height"], (groove * -.000014 + (wide - .5) * .00002) / g.k)}
def laminate(g, t, b):
    """Plastic-coated board: plain, with the fine pebble of the press plate, scuffs, and dark lines where two boards meet."""
    m = t.masks(g); w = t.wear; s = scratches(g, .25 + w * .8); scuff = g.ss(g.fine(12, 4, .6, stretch=(1, 2.2, 1), seed=4, gain=1.7, warp=.8), 1.02 - .30 * w, 1.12 - .30 * w); ring = g.ss(m["big"] * .6 + m["mid"] * .4, .56, .74); worn = (m["edge"] * (.25 + .5 * w) * g.ss(m["mid"], .42, .70)).clamp(); chip = g.ss(g.fine(40, 5, .7, seed=6, gain=1.4) + m["edge"] * .17, .95 - .16 * w, .965 - .16 * w) * m["edge"]
    c = g.mix(ring * .07 + w * .03, b["color"], g.mix(.6, b["color"], "#b9a57f")); c = g.mix((scuff * .20 + s * .16).clamp(), c, g.mix(.55, b["color"], "#6d6a64")); c = g.mix((m["cav"] * .72).clamp(), c, "#26221d"); c = g.mix(worn * .22, c, "#8d8577"); c = g.mix(chip, c, g.mix(m["fine"], "#8a6a45", "#b8966a"))
    return soiled(g, m, dict(color=c, rough=b["rough"] + (m["mid"] - .5) * .10 + s * .12 + scuff * .1 + chip * .3, metal=0., height=(g.fine(520, 2, seed=1) * .00006 - s * .00003 - chip * .00030) / g.k), t, .6, .4, .4)
def bare(g, t, b, shiny=0.):
    m = t.masks(g); w = t.wear; br = grain(g, 420., 5., detail=3.); pit = g.ss(g.fine(70, 6, .75, gain=1.6) + m["cav"] * .16, .90 - .20 * w, 1.0 - .20 * w); red = g.ss(g.fine(24, 6, .7, seed=3, gain=1.7) + m["cav"] * .25, 1.10 - .36 * w, 1.24 - .36 * w) * (1. - shiny); s = scratches(g, marks(w, .35, .5))
    c = g.mix((m["big"] * .22 * w).clamp(), b["color"], g.mix(.5, b["color"], "#6b675d")); c = g.mix(pit * .65, c, "#5d5a52"); c = g.mix(red, c, rusty(g)); r = b["rough"] + (m["mid"] - .5) * .16 + (br - .5) * .12 * (1. - shiny) + pit * .35 + s * .15 + m["big"] * .06 * w
    return soiled(g, m, dict(color=c, rough=g.lerp(red, r.max(.05), .9), metal=g.math("MULTIPLY", (1. - pit * .5) * (1. - red), b["metal"] if isinstance(b["metal"], X) or b["metal"] else .9), height=((br - .5) * .000025 * (1. - shiny) - pit * .00008 - s * .00002 + red * g.fine(200, 4) * .0004) / g.k), t, .8, .7, .7)
def chrome(g, t, b): return bare(g, t, b, .85)
def gilt(g, t, b):
    """Brass, bronze, and gold: bright where hands touch, brown in the hollows."""
    m = t.masks(g); w = t.wear; old = (m["cav"] * .85 + (m["mid"] - .42) * .55 * (w + .25) + m["wide"] * .3 - m["edge"] * .3).clamp(); green = g.ss(g.fine(28, 5, .65, seed=4, gain=1.8) + m["cav"] * .35, .88, 1.08) * w; c = g.mix(old * .62, b["color"], g.mix(.72, b["color"], "#2b1c0e")); c = g.mix(green * .55, c, "#5d7a66"); s = scratches(g, .5); br = grain(g, 380., 6., detail=3.)
    return soiled(g, m, dict(color=c, rough=(b["rough"] + old * .28 + (m["fine"] - .5) * .14 + s * .12).max(.06), metal=g.math("MULTIPLY", 1. - old * .25 - green * .5, b["metal"]), height=((br - .5) * .00002 + g.fine(60, 3) * .00005 - s * .00002 + b["height"]) / g.k), t, .5, .4, .35)
def rust(g, t, b): m = t.masks(g); return soiled(g, m, dict(color=g.mix(.55, b["color"], rusty(g)), rough=.82 + (m["fine"] - .5) * .2, metal=.10, height=g.fine(180, 5, .7) * .0007 / g.k), t, .6, .6, .4)
def plastic(g, t, b):
    m = t.masks(g); w = t.wear; pale = (m["up"] * .45 + m["big"] * .16 + m["edge"] * .35 - .09).clamp() * w; scuff = g.ss(g.fine(17, 4, .6, stretch=(1, 1, 2.4), seed=4, gain=1.7, warp=.8), .98 - .16 * w, 1.08 - .16 * w); s = scratches(g, marks(w, .3, .7)); c = g.mix(pale * .70, b["color"], sun(g, b["color"], 1.35, .16)); c = g.mix((scuff * .22 + s * .30).clamp(), c, g.mix(.6, b["color"], "#d6d5ce"))
    return soiled(g, m, dict(color=c, rough=b["rough"] + pale * .14 + (m["mid"] - .5) * .08 + s * .18 + scuff * .1, metal=b["metal"], height=(g.fine(900, 2, seed=1) * .00005 - scuff * .00004 - s * .00003) / g.k), t, .8, .7, .55)
def rubber(g, t, b): m = t.masks(g); f = (m["up"] * .4 + m["big"] * .3 + m["edge"] * .35 - .1).clamp() * t.wear; return soiled(g, m, dict(color=g.mix(f * .45, b["color"], "#4c4b47"), rough=b["rough"] + f * .12 + (m["mid"] - .5) * .12, metal=0., height=g.fine(700, 3) * .00010 / g.k), t, 1., .8, .7)
def tyre(g, t, b): m = t.masks(g); q = rubber(g, t, b); d = g.ss(m["mid"] + m["big"] * .3 - .15, .45, .85) * .4 * min(t.dirt * 1.8, 1.) + m["cav"] * .45 * t.dirt; return {**q, "color": g.mix(d.clamp(), q["color"], g.mix(m["fine"], "#574f44", "#857a69"))}
def sawn(g, c, h):
    """The end of a board, where it was sawn off: year rings around a heart that lies somewhere beside it, cracks that run towards the heart, and a darker tone, because open fibres drink oil and dirt. Gives colour and height."""
    a, part, s, rest = board(g); cap = g.ss(g.dot(g.nrm(), a).abs(), .80, .94); q = lambda k: (part * k).frac() - .5; off = g.shifted_by(rest, g.vec(q(7.3) * .5, q(13.7) * .5, q(29.1) * .5), 1.); n = g.node("VectorMath", operation="LENGTH"); g.put(n.inputs[0], off); u = g.node("VectorMath", operation="NORMALIZE"); g.put(u.inputs[0], off); r = X(g, n.outputs["Value"]); ray = X(g, u.outputs[0])
    turn = (r * 260. + (g.fine(9., 3, .55, seed=17, gain=1.6) - .5) * 1.6).frac(); late = g.ss(turn, .20, .90) * g.ss(turn, 1., .94); hair = g.noise(1., 2, .6, at=g.scaled(ray, (420.,) * 3), gain=1.6); crack = g.ss((g.noise(1., 2, .5, at=g.scaled(ray, (60.,) * 3), gain=1.3) - .5).abs(), .010, .002) * g.ss(g.fine(14., 2, seed=19, gain=1.8), .55, .75); dark = lambda k: g.mix(1., c, (k, k * .95, k * .88, 1.), "MULTIPLY")
    e = g.mix(late * .60, dark(.80), dark(.38)); e = g.mix(((hair - .5) * 1.8).clamp() * .5, e, dark(1.15)); e = g.mix(crack * .8, e, "#150d07"); return g.mix(cap, c, e), g.lerp(cap, h, (late * .00012 - crack * .0009 + (hair - .5) * .00016) / g.k)
def worn_wood(g, t, b):
    """Wood that surfaces.py has painted: here comes only what use does to it. Rubbed edges get a lighter tone of the same wood, not grey."""
    m = t.masks(g); w = t.wear; coated = max(0., min(1., (.62 - b["skin"]) / .2)); more = lambda k: g.mix(1., b["color"], (k, k * .97, k * .90, 1.), "MULTIPLY"); worn = (m["edge"] * (.30 + .5 * w) * g.ss(m["mid"], .30, .62) + g.ss(g.fine(9, 5, .65, seed=5, gain=1.7), 1.02 - .22 * w, 1.16 - .22 * w)).clamp() * (1. - coated * .5); dent = g.ss(g.fine(48, 3, seed=8, gain=1.7), .97 - .12 * w, 1.05 - .12 * w); s = scratches(g, .25 + w * .45)
    part = board(g)[1]; tone = 1. + ((part * 7.13).frac() - .5) * .34; warm = 1. + ((part * 17.9).frac() - .5) * .10; b = {**b, "color": g.mix(1., b["color"], g.vec(tone * warm, tone, tone * (2. - warm)), "MULTIPLY")}; c0, h0 = sawn(g, b["color"], b["height"]); b = {**b, "color": c0, "height": h0}  # no two boards have the same tone
    c = g.mix((m["big"] - .5).abs() * .5, b["color"], more(.72)); c = g.mix(worn * .8, c, more(1.75)); c = g.mix((m["cav"] * .55 + dent * .3).clamp(), c, "#1c120b"); c = g.mix(s * .45, c, more(1.9)); return soiled(g, m, dict(color=c, rough=b["rough"] + worn * .18 + s * .1 + (m["mid"] - .5) * .08, metal=0., height=b["height"] * (1. - coated * .75) - (dent * .00025 + s * .00005 + worn * .00008) / g.k), t, .8 - coated * .5, .6, .5)
def wood(g, t, b):
    """Year rings around an axis that runs along the board, so wide faces show arches and narrow ones lines; then fibres, and pores as short dark strokes."""
    if b.get("skin"): return worn_wood(g, t, b)
    m = t.masks(g); w = t.wear; coated = g.ss(b["rough"], .62, .42) if isinstance(b["rough"], X) else max(0., min(1., (.62 - b["rough"]) / .2)); a, part, s, rest = board(g); show = .55 if b["picture"] else 1.; k = g.k ** .5
    off = g.shifted_by(rest, g.vec(part * .9 + .18 + (g.noise(1., 2, at=g.vec(s * 1.3 * k, part * 40.)) - .5) * .10, (part * 7.3).frac() * .5 - .2 + (g.noise(1., 2, at=g.vec(s * 1.7 * k, part * 90. + 5.)) - .5) * .08, .11), 1.); n = g.node("VectorMath", operation="LENGTH"); g.put(n.inputs[0], off); r_ = X(g, n.outputs["Value"]); turn = (r_ * 185. * k + (g.fine(4.5, 3, .55, seed=7, gain=1.6) - .5) * 1.3).frac(); late = g.ss(turn, .30, .90) * g.ss(turn, 1., .955)
    fib = grain(g, 420., 5., detail=5., rough=.62); band = grain(g, 34., .7, seed=7., detail=2.); pore = g.ss(grain(g, 900., 26., seed=3., detail=2., gain=1.3), .66, .78) * (.35 + late * .65); dark = g.mix(.62, b["color"], "#241206"); pale = g.mix(.45, b["color"], "#f0d2a4")
    c = g.mix((late * .50 * show).clamp(), b["color"], dark); c = g.mix(((band - .42) * 1.6).clamp() * .30 * show, c, pale); c = g.mix(((.47 - band) * 2.2).clamp() * .34 * show, c, dark); c = g.mix(((fib - .5) * 2.4).abs().clamp() * .24 * show, c, dark); c = g.mix(pore * .55 * show, c, g.mix(.8, b["color"], "#140a04")); c = g.mix(.10 * show, c, g.mix(part, "#2a1508", "#f0cd9c"))
    worn = (m["edge"] * (.35 + .5 * w) * g.ss(m["mid"], .30, .62) + g.ss(g.fine(9, 5, .65, seed=5, gain=1.7), 1.02 - .22 * w, 1.16 - .22 * w)).clamp() * (1. - coated * .6); dent = g.ss(g.fine(48, 3, seed=8, gain=1.7), .97 - .12 * w, 1.05 - .12 * w); s_ = scratches(g, .3 + w * .5); c = g.mix(worn * .5, c, g.mix(.5, b["color"], "#d9b98c")); c = g.mix((m["cav"] * .55 + dent * .3).clamp(), c, "#1c120b"); c = g.mix(s_ * .3, c, g.mix(.5, b["color"], "#e6cfa8"))
    return soiled(g, m, dict(color=c, rough=b["rough"] + (fib - .5) * .16 + late * .05 + pore * .14 + worn * .22 + s_ * .1, metal=0., height=(b["height"] + (fib - .5) * .00020 * (1. - coated * .7) - late * .00006 - pore * .00020 * (1. - coated * .6) - dent * .00025 - s_ * .00005) / g.k), t, .8 - coated * .5, .6, .5)
def threads(g, t, pitch):
    """A plain weave in the box texture coordinates of the asset, which are metres: (height 0..1, tone of the thread around 0.5)."""
    u, v, _ = g.sep(g.uv()); a, b_ = u / pitch, v / pitch; i, j = a.floor(), b_.floor(); x, y = (a.frac() - .5) * 2., (b_.frac() - .5) * 2.; over = ((i + j) * .5).frac() * 2.; warp, weft = (1. - x * x) * (1. - y * y * .75), (1. - y * y) * (1. - x * x * .75); h = g.lerp(over, weft, warp)
    tone = g.lerp(over, g.noise(1., 2, .6, at=g.vec(u * 55. , j * .71, 3.), gain=1.7), g.noise(1., 2, .6, at=g.vec(i * .71, v * 55., 9.), gain=1.7)); return h, tone
def cloth(g, t, b, pitch=None, gap=.62, deep=1.):
    """Woven cloth: threads that go over and under each other, each with its own tone, soft folds, fuzz, and pale spots where it is worn."""
    m = t.masks(g); w = t.wear; new = .3 if b["picture"] else 1.; pitch = pitch or min(max(t.size * .0010, .0008), .0026); h, tone = threads(g, t, pitch); fold = g.fine(7, 4, .5, gain=1.5, warp=.8); fuzz = g.fine(420, 4, .7); stain = g.ss(g.fine(5, 5, .6, seed=9, gain=1.8), .92 - .2 * w, 1.15 - .2 * w); pale = (m["up"] * .4 + m["big"] * .3 - .1 + m["edge"] * .3).clamp() * w; show = .5 if b["picture"] else 1.; k = b["color"]; light = .15 + .27 * min((k[0] * .21 + k[1] * .72 + k[2] * .07) / .12, 1.) if isinstance(k, tuple) else .42  # pale threads in dark cloth would look like lint
    c = g.mix(((tone - .5) * 1.5 * show).clamp() * .55, b["color"], g.mix(light, b["color"], "#e9e6df")); c = g.mix(((.5 - tone) * 1.5 * show).clamp() * .55, c, g.mix(.55, b["color"], "#07080a")); c = g.mix(g.ss(h, .55, .05) * gap, c, g.mix(.86, b["color"], "#020202")); c = g.mix(pale * .70 * new, c, sun(g, c, 1.32, .16)); c = g.mix(stain * .26 * new, c, g.mix(.6, b["color"], "#4d3f2c")); c = g.mix((m["cav"] * .45).clamp(), c, g.mix(.7, b["color"], "#0b0908"))  # a picture has its own stains and has faded already
    return soiled(g, m, dict(color=c, rough=(b["rough"] + .06 + (fuzz - .5) * .15).max(.42), metal=0., height=h * pitch * .16 * deep + (fold * .0016 + fuzz * .00010) / g.k), t, .45 * new, .5, .4)
def knit(g, t, b): return cloth(g, t, b, .0008, .40, .8)
def net(g, t, b): return cloth(g, t, b, min(max(t.size * .0019, .0016), .0040), .97, 1.5)
def braided(g, t, b, many=12.):
    """Threads of a braided sleeve or a woven strap, each a bundle of nylon filaments. The texture coordinates of the asset tell the place across the threads (from one whole number to the next) and along them (metres)."""
    m = t.masks(g); u, v, _ = g.sep(g.uv()); r = (g.attr("part", "Fac") + u.floor() * .377).frac(); u = u.frac(); wave = g.noise(1., 2, .6, at=g.vec(v * 620., r * 83., 1.), gain=1.6) - .5; x = u * many + wave * .9; i = x.floor(); f = (x.frac() - .5) * 2.; bow = (1. - f * f).max(0.).pow(.5)
    tone = g.noise(1., 1, .5, at=g.vec(i * 3.71 + r * 57., v * 210., 4.), gain=1.9); fray = g.noise(1., 2, .6, at=g.vec(u * 26. + v * 500., v * 2600., r * 29.), gain=1.7); rim = g.ss((u - .5).abs(), .38, .50)
    c = g.mix(((tone - .5) * 1.3).clamp() * .40, b["color"], g.mix(.20, b["color"], "#ccd2da")); c = g.mix(((.5 - tone) * 1.3).clamp() * .4, c, g.mix(.6, b["color"], "#050506")); c = g.mix((1. - bow) * .55, c, g.mix(.85, b["color"], "#020203")); c = g.mix((rim * .55 + m["cav"] * .40).clamp(), c, g.mix(.8, b["color"], "#030304"))
    return soiled(g, m, dict(color=c, rough=(b["rough"] * .62 + (1. - bow) * .22 + (tone - .5) * .12 + rim * .14).max(.34), metal=0., height=(bow * .09 / many + (tone - .5) * .08 / many + (fray - .5) * .02 / many) * .001), t, .22, .25, .2)
def webbing(g, t, b): return braided(g, t, b, 6.)
def leather(g, t, b):
    m = t.masks(g); w = t.wear; cell, _ = g.dots(420 * g.k, feature="DISTANCE_TO_EDGE"); fold = g.fine(24, 5, .55, stretch=(1, 2.2, 1), warp=1.2, gain=1.6); crack = g.ss((g.fine(60, 4, .6, seed=2) - .5).abs(), .012, .002) * g.ss(m["mid"], .72 - .2 * w, .90 - .2 * w); rub = (m["edge"] * .5 + g.ss(m["big"], .45, .8) * .4 * m["up"]).clamp() * w
    c = g.mix(rub * .45, b["color"], g.mix(.55, b["color"], "#b49a7c")); c = g.mix(crack * .4, c, "#7d6a55"); c = g.mix(m["cav"] * .5, c, g.mix(.75, b["color"], "#0a0705")); return soiled(g, m, dict(color=c, rough=b["rough"] - rub * .12 + (m["mid"] - .5) * .16 + crack * .3, metal=0., height=(g.ss(cell, 0., .12) * .00009 + fold * .0011 - crack * .0004) / g.k), t, .7, .5, .4)
def hide(g, t, b):
    """Leather of a bag that is nearly new: small soft grains side by side, a darker line between them, and hardly a crease."""
    m = t.masks(g); cell, _ = g.dots(640 * g.k, feature="DISTANCE_TO_EDGE"); top = g.ss(cell, .0, .17); rub = (m["edge"] * t.wear).clamp(); soft = g.fine(14, 4, .5, gain=1.4)
    c = g.mix((1. - top) * .20, b["color"], g.mix(.6, b["color"], "#17100b")); c = g.mix(rub * .30, c, g.mix(.5, b["color"], "#b49a7c")); c = g.mix((m["cav"] * .40).clamp(), c, g.mix(.7, b["color"], "#0a0705"))
    return soiled(g, m, dict(color=c, rough=b["rough"] + (1. - top) * .12 + (m["mid"] - .5) * .08 - rub * .08, metal=0., height=(top * .00011 + soft * .00035 + g.fine(1500, 2, seed=4) * .00002) / g.k), t, .35, .40, .3)
def printed(g, t, b):
    m = t.masks(g); w = t.wear; gone = g.ss(g.fine(60, 6, .72, gain=1.5) + m["edge"] * .16, 1.02 - .28 * w, 1.06 - .28 * w); s = scratches(g, .2 + w * .7); c = g.mix((m["big"] * .14 * w).clamp(), b["color"], g.mix(.5, b["color"], "#d9d2be")); c = g.mix((gone * .8 + s * .35).clamp(), c, g.mix(.7, b["color"], "#d2d0c8")); return soiled(g, m, dict(color=c, rough=b["rough"] + gone * .3 + (m["mid"] - .5) * .16 + s * .15, metal=b["metal"], height=(g.fine(300, 2) * .00002 - gone * .00008) / g.k), t, .8, .7, .55)
def paper(g, t, b): m = t.masks(g); fib = g.fine(380, 5, .75); return soiled(g, m, dict(color=g.mix((m["big"] * .2 + m["edge"] * .3).clamp(), g.mix((fib - .5).abs() * .3, b["color"], "#8d7f63"), g.mix(.6, b["color"], "#c9b48c")), rough=b["rough"], metal=0., height=(fib * .00012 + g.fine(9, 3) * .0006) / g.k), t, .4, .2, .3)
def food(g, t, b): m = t.masks(g); n = g.fine(60, 5, .6, gain=1.7); return dict(color=g.mix(((n - .5) * 1.4).abs().clamp() * .45, g.mix(m["cav"] * .45, b["color"], g.mix(.65, b["color"], "#1d0d05")), g.mix(.5, b["color"], "#f1dcb0")), rough=b["rough"] + (m["fine"] - .5) * .30, metal=0., height=(b["height"] + n * .0008 + m["fine"] * .0003) / g.k)
def fruit(g, t, b):
    """Fruit on a market: no two have the same colour, one side is riper than the other, the skin has pores and a shine like wax, and here and there is a bruise."""
    m = t.masks(g); r = g.attr("part", "Fac"); k = (r * 7.31).frac(); cloud = g.noise(17., 4, .6, gain=1.7); d, x = g.dots(620.); pore = g.ss(d, .42, .10); bruise = g.ss(g.noise(26., 4, .6, seed=5, gain=1.8), .80, .95) * g.ss(r, .55, .75); c = g.mix(k * .55, b["color"], g.mix(1., b["color"], (.70, .66, .72, 1), "MULTIPLY")); c = g.mix((cloud - .45).clamp() * .75 * r, c, g.mix(1., c, (1.35, 1.75, .95, 1), "MULTIPLY")); c = g.mix(pore * .22, c, g.mix(1., c, (1.45, 1.4, 1.25, 1), "MULTIPLY")); c = g.mix(bruise * .65, c, "#3a2413"); c = g.mix(m["cav"] * .35, c, g.mix(.7, c, "#120a05"))
    return dict(color=c, rough=b["rough"] + (cloud - .5) * .12 + bruise * .25 + pore * .05, metal=0., height=(b["height"] - pore * .00010 + cloud * .0004 - bruise * .0004))
def liquid(g, t, b): m = t.masks(g); return dict(color=g.mix((m["mid"] - .4).clamp() * .3, b["color"], g.mix(.6, b["color"], "#e0a860")), rough=(b["rough"] * .6 + (m["mid"] - .5) * .04).max(.02), metal=0., height=g.fine(14, 2) * .0002 / g.k)
def stone(g, t, b):
    m = t.masks(g); w = t.wear; pit = g.ss(g.fine(130, 5, .7, gain=1.5), .74, .86); run = g.ss(g.fine(9, 4, .6, stretch=(1, 1, .10), seed=3, gain=1.8), .66, .96) * m["side"] * w; crack = g.ss((g.fine(3.2, 6, .62, seed=6, warp=.6) - .5).abs(), .0045, .0010) * g.ss(m["big"], .55, .8) * w
    c = g.mix(((m["mid"] - .5) * .7).abs().clamp() * .35, b["color"], g.mix(.6, b["color"], "#4d473d")); c = g.mix(run * .32, c, g.mix(.7, b["color"], "#2d2a24")); c = g.mix((m["cav"] * .55 + pit * .25 + crack * .8).clamp(), c, g.mix(.75, b["color"], "#16130f")); c = g.mix(m["edge"] * .3 * w, c, g.mix(.5, b["color"], "#d8d2c4")); return soiled(g, m, dict(color=c, rough=b["rough"] + (m["fine"] - .5) * .12 + run * .05, metal=0., height=(b["height"] + m["fine"] * .0004 - pit * .0005 - crack * .0018 + g.fine(12, 3) * .0006) / g.k), t, .8, .8, .6)
def film(g, t):
    """Dust on glass: along the frame, where nobody wipes, and faint arcs of the cloth in between. Clouds in the middle of a pane would look like brown water."""
    def make(): m = t.masks(g); rim = g.ss(g.ao(.05), .975, .58) * (.55 + m["mid"] * .45); arc = g.ss(grain(g, 60., 1.6, seed=31., detail=4., rough=.6, gain=1.5), .56, .95) * g.ss(m["big"], .30, .80); return ((rim * .34 + m["up"] * .12 * (.6 + m["mid"] * .4) + arc * .035) * t.dirt * 1.4).clamp()
    return g.once("film", make)
def glass(g, t, b): d = film(g, t) + .008; return dict(color=g.mix((d * 1.3).clamp(), b["color"], HAZE), rough=(b["rough"] + d * .55).min(.9), metal=b["metal"], height=b["height"] / g.k)
def clear(g, t, b): q = glass(g, t, b); s = scratches(g, t.wear * .5); d = q["rough"] - b["rough"]; return {**q, "alpha": (b["alpha"] + d * .55 + s * .10).clamp(), "rough": q["rough"] + s * .08}
def water(g, t, b): q = liquid(g, t, b); return {**q, "alpha": b["alpha"]}
def lens(g, t, b): m = t.masks(g); h = (g.sep(g.pos())[0] * 900.).sin() * (g.sep(g.pos())[2] * 900.).sin(); s = scratches(g, t.wear * .6); return soiled(g, m, dict(color=g.mix((h * .5 + .5) * .22, b["color"], g.mix(.6, b["color"], "#200000")), rough=(b["rough"] * .7 + s * .2 + (m["mid"] - .5) * .05).max(.03), metal=0., height=h * .00012 / g.k), t, .5, .6, .4)
def fur(g, t, b): m = t.masks(g); n = g.fine(520, 3, .6, stretch=(1, 1, .14)); c = g.mix(((n - .5) * 1.8).abs().clamp() * .35, b["color"], g.mix(.6, b["color"], "#120905")); return dict(color=g.mix(m["cav"] * .4, c, g.mix(.7, b["color"], "#0a0503")), rough=(b["rough"] + (n - .5) * .25).max(.3), metal=0., height=(n * .0005 + g.fine(30, 3) * .0008) / g.k)
def mirror(g, t, b): f = film(g, t) * .7; return dict(color=g.mix(f, b["color"], HAZE), rough=.02 + f * .45, metal=1. - f, height=0.)
def leaf(g, t, b): return {**b, "metal": 0.}
def alloy(g, t, b): return paint(g, t, b, "#8f9294", 0.)
KINDS = dict(lacquer=lacquer, enamel=enamel, cast=cast, grained=grained, anodized=anodized, slick=slick, greasy=greasy, rotor=rotor, paint=paint, alloy=alloy, laminate=laminate, bare=bare, chrome=chrome, gilt=gilt, rust=rust, plastic=plastic, rubber=rubber, tyre=tyre, wood=wood, cloth=cloth, knit=knit, net=net, leather=leather, hide=hide, braided=braided, webbing=webbing, print=printed, paper=paper, food=food, fruit=fruit, liquid=liquid, stone=stone, glass=glass, clear=clear, water=water, mirror=mirror, leaf=leaf, lens=lens, fur=fur)
# Signs, plates, and labels get finer texture than the rest, dark insides less.
SHARPER = dict(print=1.7, paper=1.2, glass=.7, clear=.8, mirror=.6, stone=.8, liquid=.6)
# Settings of single assets for make.py: kinds = {material: kind}, sharper = {material: factor}, budget = triangles, reach, tol, keep_hidden, ground,
# surfaces = {material: repeating picture for large assets}, keep = materials that never get a repeating picture
OWN_SHAPE = {
    "ampera_bridge": dict(surfaces=dict(paint_red="coated", paint_teal="coated")), "pedestrian_bridge": dict(surfaces=dict(paint_red="coated")),
    "market_stall": dict(budget=420000),
    "warung": dict(kinds=dict(cloth_red="paint", tarp_blue="plastic")), "fuel_station": dict(kinds=dict(violet="paint", amber="paint")), "bubble_tea_stand": dict(kinds=dict(lavender="paint")),
    "coffee_kiosk": dict(kinds=dict(coffee_dark="paint", cream="paint", terracotta="paint"), surfaces=dict(cream="coated", terracotta="coated")), "coffee_shop_corner": dict(kinds=dict(sign_white="paint")), "coffee_shop_glass": dict(kinds=dict(sign_white="paint")),
    "downhill_bike": dict(fine=2.6, stones=.75, tol=.0001, budget=1150000, reach=.12,
        spots=[((.026, -.288, .885), .030, 1.), ((-.026, -.288, .885), .030, 1.), ((.030, -.245, .790), .035, .8), ((-.030, -.245, .790), .035, .8), ((-.090, .155, .352), .070, 1.), ((.090, .165, .372), .070, 1.), ((-.055, .330, .345), .070, .8), ((.055, .330, .345), .070, .8), ((-.060, .035, .535), .050, .8), ((.060, .035, .535), .050, .8), ((0, .163, .320), .075, 1.), ((.395, -.235, 1.03), .050, 1.), ((-.395, -.235, 1.03), .050, 1.), ((-.105, .600, .310), .080, 1.)],
        kinds=dict({k: "alloy" for k in ("livery_frame", "livery_arm", "livery_fork", "frame", "swingarm", "fork_lower", "spring", "shock_black")}, **{k: "anodized" for k in ("link", "crown", "headset", "stem", "handlebar", "post", "crank", "crank_label", "chainring", "cage", "derailleur", "derailleur_label", "hanger", "hub", "rim_black", "rim_label", "caliper", "caliper_label", "fins", "lever_body", "lever_label", "lever_blade", "shifter_label", "bolt", "spoke", "pedal", "anodized_gold", "anodized_blue", "anodized_red", "rail")},
            stanchion="slick", stanchion_label="slick", chain="greasy", chain_pin="greasy", cog="greasy", disc="rotor", steel="bare", steel_dark="bare", nipple="bare", badge="bare", chrome="chrome", tyre="tyre", tyre_print="tyre", grip="rubber", rubber_black="rubber", seal="rubber", hose_black="rubber", cable_black="rubber", neoprene="knit", strap="knit", saddle="leather", saddle_gloss="plastic", saddle_mark="print", saddle_seam="rubber", saddle_base="plastic", guard="plastic", jockey="plastic", bumper="plastic", pad="stone", shock_label="print")),
}
UNDERBONE = dict({k: "lacquer" for k in ("paint", "paint_black", "paint_silver")}, **{k: "cast" for k in ("cast_silver", "cast_dark", "engine_fin")}, **{k: "plastic" for k in ("plastic", "meter_black", "meter_white", "lamp_green", "lamp_blue", "button_yellow", "button_grey", "plate_white", "plate_black")}, **{k: "bare" for k in ("steel", "zinc", "bolt")}, **{k: "rubber" for k in ("rubber", "rubber_grip", "hose_rubber", "cable_black", "vinyl_seam")},
    plastic_grain="grained", wheel_alloy="alloy", steel_black="paint", exhaust_black="paint", chrome="chrome", lamp_chrome="chrome", disc="rotor", tyre="tyre", vinyl_seat="leather", glass_lamp="clear", glass_meter="clear", red="lens", orange="lens", mirror="mirror")
OWN_SHAPE["underbone_motorcycle"] = dict(kinds=UNDERBONE, tol=.0001, budget=900000, reach=.12, fine=1.6)
SCOOTER = dict(paint="enamel", paint2="enamel", plastic="grained", plastic_smooth="plastic", grey="plastic", engine="cast", rim="alloy", steel="bare", steel_dark="paint", gold="anodized", seat="leather", brake_disc="rotor", plate="plastic", plate_text="plastic", rubber="tyre", screen="plastic")
for n in "elegant", "sport": OWN_SHAPE[f"maxi_scooter_{n}"] = dict(kinds=SCOOTER, tol=.0002, budget=340000, reach=.12, fine=1.6)
OWN_SHAPE["luxury_mpv"] = dict(kinds=dict(paint="enamel", plastic="grained", plastic_smooth="plastic", screen="plastic", brake_disc="rotor", steel="alloy", plate="plastic", plate_text="plastic", rubber="tyre", fabric="cloth", seat_leather="leather"), tol=.0004, budget=420000)
OWN_SHAPE["electric_suv"] = dict(kinds=dict(paint="enamel", plastic="grained", trim_dark="grained", plastic_smooth="plastic", screen="plastic", brake_disc="rotor", silver="alloy", fins="paint", plate="plastic", plate_text="plastic", rubber="tyre", seat_leather="leather", piping="leather", seat_belt="cloth", buckle="plastic"), tol=.0004, budget=520000)
for n in "suitcase_river", "suitcase_horizon", "suitcase_anyaman", "suitcase_terrace", "suitcase_doors", "suitcase_lurik", "leather_weekender", "golf_bag": OWN_SHAPE[n] = dict(kinds=dict(trim_dark="grained", thread_cream="cloth", lurik_cloth_rust="cloth", **{f"leather_{k}": "hide" for k in ("white", "black", "tan", "brown", "dark")}), budget=420000)
OWN_SHAPE["motor_yacht"] = dict(kinds=dict(paint_bronze="alloy", steel_satin="bare", steel_dark="bare", plastic_black="grained", trim_black="plastic", raft_white="plastic", life_orange="plastic", flag_cloth_red="cloth", flag_cloth_white="cloth", leaf_green="plastic", leather_cognac="hide", leather_cream="hide"),
    surfaces=dict(paint_white="gelcoat", paint_navy="gelcoat", ceiling_white="gelcoat", stone_white="gelcoat", raft_white="gelcoat", antifouling_paint="coated", teak_deck="teak_deck", teak_margin="teak_margin"), keep=("wood_varnish", "wood_walnut", "chrome", "steel_satin", "steel_dark", "paint_bronze", "bronze", "trim_black", "plastic_black", "life_orange"), tol=.0008, budget=700000)
OWN_SHAPE["usb_c_cable"] = dict(kinds=dict(cord_black="braided", tie_teal="webbing"), budget=450000, fuzz=dict(cord_black=(.03, .033, .036), tie_teal=(.02, .11, .10)))
POOL = dict(kinds=dict({k: "stone" for k in ("pebble_grey", "pebble_white", "pebble_black", "pebble_rose", "basalt", "slate", "aggregate_sand", "gravel_white", "gravel_black", "paver_grey", "paver_sand", "paver_pale")}, **{k: "wood" for k in ("deck_dark", "deck_amber", "deck_red", "slats_dark", "deck_edge")}, sling_black="cloth", petal_white="leaf", planter_black="paint", trim_black="plastic", fruit_lime="fruit", green_water="water"),
    surfaces=dict({k: k for k in ("mosaic_sky", "mosaic_sky_floor", "mosaic_cobalt", "mosaic_cobalt_floor", "stone_green", "stone_green_floor", "andesite", "basalt", "gravel_white", "gravel_black")}, granite_black="granite", sandstone_pale="sandstone", slate="slate_split", paver_grey="paver", paver_sand="paver", paver_pale="paver", pool_plaster="render_pool", pool_floor_light="render_pool_floor", aggregate_sand="washed_sand", soil_dark="soil", deck_dark="deck_ribbed", deck_amber="deck_flat", deck_red="deck_flat", slats_dark="deck_flat", wood_rail="deck_flat", deck_edge="timber", turf_green="grass", planter_grey="plaster_clean"),
    keep=("pebble_grey", "pebble_white", "pebble_black", "pebble_rose", "bark_grey", "bark_green", "pot_stone", "stone_pale", "wicker_black", "sling_black", "canvas_navy", "trim_black", "steel_black", "planter_black", "plastic_white", "chrome", "rubber_black", "fruit_lime", "petal_white", "lamp_wall"), tol=.0008, budget=900000)  # the light of the water on the floor and the tones of the small tiles belong to the pictures
for n in "deck", "night", "patio", "garden": OWN_SHAPE[f"pool_{n}"] = POOL; OWN[f"pool_{n}"] = .12, .10
ANGKOT = {**UNDERBONE, **{f"van_{k}": "enamel" for k in ("green", "yellow", "cream", "ink")}, **{f"van_{k}": "plastic" for k in ("black", "key", "face", "dial", "needle", "white")}, **{f"van_{k}": "grained" for k in ("plastic", "trim", "dash", "dashlow", "grip", "lining")}, **{f"van_{k}": "rubber" for k in ("rubber", "mat")}, **{f"van_{k}": "leather" for k in ("vinyl", "piping", "pad")}, **{f"van_{k}": "paint" for k in ("under", "frame", "steelleaf", "sump", "tank", "orange")},
    "van_alloy": "alloy", "van_steel": "bare", "van_pipe": "bare", "van_engine": "cast", "van_core": "cast", "van_lamp": "chrome"}
for n, most in dict(body=1100000, chassis=900000, door_front=520000, door_sliding=520000, tailgate=620000, windscreen=260000, window_side=260000, window_rear=260000, window_long=260000, headlight=420000, tail_light=420000, mirror=260000, seat_front=420000, bench_long=520000, bench_short=420000, steering_wheel=260000, dashboard=620000).items(): OWN_SHAPE[f"angkot_{n}"] = dict(kinds=ANGKOT, budget=most)
BUS = {**ANGKOT, **{f"bus_{k}": "enamel" for k in ("white", "green", "yellow", "orange", "black", "rail", "filter")}, **{f"bus_{k}": "grained" for k in ("dark", "lining", "dash", "shell")}, **{f"bus_{k}": "plastic" for k in ("print", "board", "button", "go")}, **{f"bus_{k}": "cloth" for k in ("seat", "seatred", "cloth", "strap")}, **{f"bus_{k}": "rubber" for k in ("floor", "air", "hose")}, **{f"bus_{k}": "paint" for k in ("under", "grey", "frame", "paint", "engine")}, "bus_cast": "cast", "bus_core": "cast", "bus_pipe": "bare", "bus_tank": "alloy"}
for n, most in dict(city_bus_body=1200000, city_bus_chassis=1100000, city_bus_door_front=420000, city_bus_door_middle=420000, city_bus_windscreen=320000, city_bus_sign=420000, city_bus_window=260000, city_bus_window_driver=260000, city_bus_window_corner=200000, city_bus_window_rear=200000, city_bus_engine_door=420000, city_bus_headlight=420000, city_bus_tail_light=320000, city_bus_bumper_front=260000, city_bus_bumper_rear=260000, city_bus_mirror=260000, city_bus_seat_pair=420000, city_bus_dashboard=620000, city_bus_handrails=700000, bus_seat_driver=520000, bus_steering_wheel=260000, bus_air_conditioner=520000).items(): OWN_SHAPE[n] = dict(kinds=BUS, budget=most)
COACH = {**BUS, **{f"coach_{k}": "enamel" for k in ("teal", "yellow", "red")}, "coach_cloth": "cloth", "coach_head": "cloth", "coach_rack": "grained"}
for n, most in dict(body=1200000, chassis=1100000, door=520000, luggage_door=320000, windscreen=320000, sign=420000, window=260000, window_driver=260000, window_corner=200000, window_rear=200000, engine_door=420000, headlight=420000, tail_light=320000, bumper_front=260000, bumper_rear=260000, mirror=260000, seat_pair=520000, dashboard=620000, luggage_rack=520000).items(): OWN_SHAPE[f"intercity_bus_{n}"] = dict(kinds=COACH, budget=most)
OWN_SHAPE["city_bus"], OWN_SHAPE["intercity_bus"] = dict(kinds=BUS, budget=1600000), dict(kinds=COACH, budget=1600000)  # put together from their parts, see shapes
SUV_PART = {**OWN_SHAPE["electric_suv"]["kinds"], "door_paint": "enamel", "frame_black": "enamel", **{k: "plastic" for k in ("grille_black", "latch_dark", "switch_black", "switch_mark")}, **{k: "grained" for k in ("trim_dark", "trim_soft")}, "trim_leather": "leather", "seal_rubber": "rubber", "trim_silver": "alloy", "hinge_steel": "bare"}  # door_ and frame_ would be wood by their names
for n, most in dict(body=900000, door_front=520000, door_rear=520000).items(): OWN_SHAPE[f"suv_{n}"] = dict(kinds=SUV_PART, tol=.0004, budget=most); OWN[f"suv_{n}"] = .05, .08
def settings(name):
    """What OWN_SHAPE says about an asset. The spare parts of the bike take the kinds of the bike."""
    return OWN_SHAPE.get(name) or (dict(kinds=OWN_SHAPE["downhill_bike"]["kinds"], budget=520000) if name.startswith("bike_") else {})
