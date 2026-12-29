"""Step 3: what the van is made of and what the street did to it. Lengths are metres. dress() gives every material its
colour, roughness, metal, relief, and opacity; bake.py turns those into textures."""
from nodes import *
import math, json
DUST, MUD, GRIME = "#98907f", "#6a5f51", "#211e1a"
def masks(g, low=.80, amount=1.):
    P = g.pos(); x, y, z = g.sep(P); nz = g.sep(g.nrm())[2]; big, mid, fine = g.noise(2.3, 3, gain=1.8), g.noise(11, 5, .6, gain=1.7), g.noise(85, 4, .65, gain=1.5); cav = g.ss(g.ao(.05), .86, .34); splash = g.ss(z, low, .20); up = g.ss(nz, .3, .95); side = g.ss(nz.abs(), .5, .2)
    d, r = g.dots(95, 1.7); d2, r2 = g.dots(230, 4.1); spots = (g.ss(d, .30, .18) * g.ss(splash * .55 + (big - .5) * .25 - r, 0., .02)).max(g.ss(d2, .33, .22) * g.ss(splash * .60 + (big - .5) * .3 - r2, 0., .02)) * side
    mud = g.ss(splash * .55 + (mid - .5) * .55 + (fine - .5) * .28 + cav * .10, .58, .80); film = (splash * .42 + up * (.20 + big * .28) + (mid - .45) * .22 + big * .10).clamp()
    return dict(x=x, y=y, z=z, big=big, mid=mid, fine=fine, cav=cav, splash=splash, up=up, spots=spots * amount, mud=mud * amount, film=film * amount)
def soil(g, m, q, dust=1., mud=1., cav=.6):
    """Dust, then splashed drops, then mud, on top of whatever is there."""
    c, r, t, h = q["color"], q["rough"], q["metal"], q["height"]; f = ((m["film"] * .62).max(m["cav"] * cav) * dust).clamp(); w = (m["mud"] * .88 * mud).max(m["spots"] * .80 * mud).clamp()
    q["color"] = g.mix(w, g.mix(f * (.78 + (m["fine"] - .5) * .5), c, DUST), g.mix(m["fine"], "#51483c", "#7d7262")); q["rough"] = g.lerp(w, g.lerp(f.min(.9), r, .78), .92); q["metal"] = t * (1. - w) * (1. - f * .8) if isinstance(t, X) or t else 0.; q["height"] = h + w * (.00035 + m["fine"] * .0006); return q
def rust(g): n = g.noise(150, 5, .7, gain=1.6); return g.mix(g.noise(38, 4, .6, gain=1.8), g.mix(n, "#2c150c", "#6e3517"), g.mix(n, "#5a2a13", "#a4602c"))
def paint(g, im, color, skin=False, roof=0.):
    m = masks(g); zero = 0.
    if skin: a, scratch = g.tex(im["hero_relief"]); tall, gap, run = g.rgb(a); b, wet = g.tex(im["hero_wear"]); prone, _, rivet = g.rgb(b); prone = prone + rivet * .25; col = g.tex(im["hero_livery"], smooth="Cubic")[0]
    else: tall = gap = run = scratch = wet = zero; prone = g.ss(m["z"], .30, .205); col = color
    big, mid, fine = m["big"], m["mid"], m["fine"]; fade = (big * .30 + m["up"] * .42 + g.ss(m["z"], 1.0, 1.8) * .16 - .06).clamp(); col = g.mix(fade * .46, col, g.mix(.55, col, "#c9cfc2")); col = g.mix(((g.noise(5.5, 2, seed=3, gain=2) - .5) * .5).abs(), col, "#0d2b22")
    chip = g.noise(34, 6, .72, gain=1.35) + prone * .115 + g.edge(.0035) * (1. - m["cav"]) * .13 + (g.noise(6, 2, seed=2, gain=1.6) - .5) * .16; bare, core = g.ss(chip, .752, .766), g.ss(chip, .776, .800)
    stain = g.ss(prone * .55 + (mid - .5) * .75 + (fine - .5) * .3 + run * .22, .50, .92) if skin else 0.
    if skin: col = g.mix(stain * .62, col, g.mix(fine, "#5e3317", "#93602f")); col = g.mix(scratch * .75, col, "#c3c8bd")
    col = g.mix(bare, col, "#a7a392"); col = g.mix(core, col, rust(g)); r = .23 + (mid - .5) * .10 + fade * .20
    if skin: r = r + scratch * .3 + run * .22 + stain * .35; col = g.mix(gap * .92, col, "#0a0a09"); col = g.mix(run * .46, col, GRIME); r = r + gap * .5
    r = g.lerp(bare, r, .62); r = g.lerp(core, r, .90); wave = g.noise(150, 2, seed=5) * .000035 + g.noise(16, 2, seed=6) * .00030; h = tall + wave - bare * .00013 + core * (g.noise(260, 3, seed=7) * .0003 - .0001)
    if skin: m["film"] = (m["film"] + run * .10 + wet * .22).clamp(); m["spots"] = (m["spots"] + 0.).clamp(); m["mud"] = (m["mud"] + g.ss(wet * .66 + (mid - .5) * .7 + (fine - .5) * .4, .60, .84)).clamp()
    return soil(g, m, dict(color=col, rough=r, metal=0., height=h), .66, .80, .50)
def trim(g, color="#141516", rough=.46, grain=.00006, gray="#4c4d4b", dust=1., low=.52):
    """Black plastic and rubber: turns grey in the sun, first on top."""
    m = masks(g, low); f = (m["up"] * .45 + m["big"] * .32 + g.edge(.004) * .30 - .12).clamp(); scuff = g.ss(g.noise(17, 4, .6, stretch=(1, 1, 2.4), seed=4, gain=1.7, warp=.8), .82, .92); c = g.mix(f * .55, color, gray); c = g.mix(scuff * .14, c, "#6f6f6b"); return soil(g, m, dict(color=c, rough=rough + f * .22 + (m["mid"] - .5) * .16, metal=0., height=g.noise(900, 2, seed=1) * grain - scuff * .00005), .40 * dust, .45, .34)
def metal(g, color="#b6b9bb", rough=.30, pits=1., low=.7, shine=1., rusty=0.):
    m = masks(g, low); p = g.ss(g.noise(70, 6, .75, gain=1.6) + m["cav"] * .16 + rusty * .2, .70, .80) * pits; c = g.mix(p * .7, color, "#5d5a52"); r = rough + (m["mid"] - .5) * .20 + p * .35
    q = dict(color=c, rough=r, metal=shine * (1. - p * .55), height=g.noise(420, 3, stretch=(1, .15, 1)) * .00002 - p * .00008)
    if rusty: k = g.ss(g.noise(24, 6, .7, seed=3, gain=1.7) + m["cav"] * .25 + rusty * .3, .72, .86); q["color"] = g.mix(k, q["color"], rust(g)); q["rough"] = g.lerp(k, q["rough"], .9); q["metal"] = q["metal"] * (1. - k)
    return soil(g, m, q, .8, .7, .7)
def rusty(g, low=.6): m = masks(g, low); return soil(g, m, dict(color=rust(g), rough=.82 + (m["fine"] - .5) * .2, metal=.10, height=g.noise(180, 5, .7) * .0009), .6, .6, .4)
def picture_on(g, im, name, rough=.38): m = masks(g, .5); c = g.tex(im[name], smooth="Cubic")[0]; wear = g.ss(g.noise(60, 6, .72, gain=1.5) + g.edge(.004) * .16, .73, .77); c = g.mix((m["big"] * .30).clamp(), c, g.mix(.5, c, "#d9d2be")); return soil(g, m, dict(color=g.mix(wear * .8, c, "#97958c"), rough=rough + wear * .3 + (m["mid"] - .5) * .2, metal=0., height=wear * -.0001 + g.noise(300, 2) * .00002), .75, .7, .6)
def reflector(g): m = masks(g, .5); u, v, _ = g.sep(g.uv()); return dict(color=g.mix((m["big"] * .25).clamp(), "#e3e6e8", "#a9a593"), rough=.10 + m["mid"] * .06, metal=1., height=m["fine"] * .00004)
def wheel_space(g, place): x, y, z = g.sep(g.shifted(g.pos(), tuple(-v for v in place))); r = g.math("SQRT", y * y + z * z); return x, r, g.math("ARCTAN2", y, z) / 6.28319
def tyre(g, im, place):
    x, r, a = wheel_space(g, place); mid, fine, big = g.noise(14, 5, .6, gain=1.7), g.noise(90, 4, .65, gain=1.5), g.noise(5, 2, gain=1.7); tread = g.ss(r, .2665, .2690); wall = g.ss(r, .266, .262) * g.ss(r, .188, .194); text = g.tex(im["hero_tyre"], g.vec(a, (r - .1985) / .0520), edge="REPEAT")[0]; text = g.rgb(text)[0] * wall * g.ss(r, .1985, .2) * g.ss(r, .2505, .249)
    block = g.ss(((a * 62. + x.abs() * 13.).frac() - .5).abs(), .385, .425) * g.ss(x.abs(), .0290, .0315); sipe = g.ss(((a * 186. + x * 22.).frac() - .5).abs(), .455, .475) * g.ss(x.abs(), .0290, .0270); cut = (block + sipe * .6).clamp() * tread; ribs = ((r * 2600.).sin() * .5 + .5) * g.ss((r - .2560).abs(), .0040, .0030); cav = g.ss(g.ao(.03), .85, .35)
    dirt = (cav * .55 + cut * .85 + g.ss(mid + big * .3 - .15, .45, .85) * .42 + wall * .16).clamp() * (1. - text * .88); col = g.mix(tread * (1. - cut) * .75, "#191919", "#37352f"); col = g.mix(dirt * .56, col, g.mix(fine, "#574f44", "#857a69")); return dict(color=col, rough=.80 + dirt * .14 - text * .08, metal=0., height=text * .0016 + ribs * wall * .0005 - cut * .0045 + fine * .00025)
def rim(g, place):
    x, r, a = wheel_space(g, place); mid, fine, big = g.noise(17, 5, .62, gain=1.7), g.noise(110, 4, .65, gain=1.5), g.noise(6, 2, gain=1.7); cav = g.ss(g.ao(.030), .84, .30); e = g.edge(.003); spokes = g.noise(9, 3, at=g.vec(a.sin() * 2., r * 14., x * 6.), gain=1.6); brake = (cav * .75 + g.ss(r, .155, .06) * .20 + (spokes - .30) * .60 + (mid - .5) * .55 + .06).clamp()
    chip = g.noise(48, 6, .72, gain=1.5) + e * .13 + cav * .10; bare = g.ss(chip, .76, .80); c = g.mix(brake * .86, "#a5a8aa", g.mix(fine, "#33291f", "#6a5743")); c = g.mix(bare, c, rust(g)); w = g.ss(g.ss(r, .10, .19) * .20 + (mid - .5) * .9 + (fine - .5) * .5, .42, .62); c = g.mix(w * .72, c, g.mix(fine, "#6d5944", "#97846a")); return dict(color=c, rough=g.lerp((brake + w + bare).clamp(), .36 + (mid - .5) * .16, .86), metal=.82 * (1. - (brake * .85 + w + bare).clamp()), height=g.noise(260, 2) * .00006 - bare * .0001 + w * fine * .0004)
def vinyl(g): m = masks(g, .3); crease = g.noise(24, 5, .55, stretch=(1, 2.2, 1), warp=1.2, gain=1.6); crack = g.ss((g.noise(60, 4, .6, seed=2) - .5).abs(), .012, .002) * g.ss(m["mid"], .52, .70); c = g.mix((m["big"] * .5).clamp(), "#3a2a22", "#5a4637"); c = g.mix(crack * .40, c, "#7d6a55"); c = g.mix(g.edge(.012) * .45, c, "#7a6550"); return dict(color=g.mix(m["cav"] * .55, c, "#1b1511"), rough=.44 + m["mid"] * .22 + crack * .3, metal=0., height=crease * .0016 + g.noise(700, 2) * .00006 - crack * .0004)
def lining(g, color="#b1ab9b"): m = masks(g, .9); drip = g.noise(20, 4, .6, stretch=(1, 1, .12), gain=1.8); c = g.mix((g.ss(drip, .55, .9) * .4 + m["cav"] * .55 + m["splash"] * .35).clamp(), color, "#5b4d3b"); return dict(color=c, rough=.62 + m["mid"] * .2, metal=0., height=m["fine"] * .0002)
def floor(g):
    """Rubber mat with round studs every 4 cm, worn and dusty between them."""
    m = masks(g, .3); stud = g.ss((m["x"] * 157.08).sin() * (m["y"] * 157.08).sin(), .22, .55) * m["up"]; worn = g.ss(m["big"] * .65 + m["mid"] * .35, .30, .75); dust = ((1. - stud * .75) * (.16 + worn * .40) + m["cav"] * .30 + (m["fine"] - .5) * .10).clamp(); return dict(color=g.mix(dust, g.mix(m["fine"], "#1c1e1f", "#2b2d2e"), "#80766a"), rough=.60 + dust * .32 - stud * .10, metal=0., height=stud * .0014 + m["fine"] * .00015)
def under(g): m = masks(g, 1.4); c = g.mix(m["fine"], "#1b1714", "#4a3c2e"); return dict(color=g.mix(g.ss(m["mid"], .45, .75) * .7, c, "#6f5c47"), rough=.93, metal=0., height=m["fine"] * .0015 + m["mid"] * .003)
def pane(g, im):
    m = masks(g, .9); a, _ = g.tex(im["hero_relief"]); run = g.rgb(a)[2]; b, _ = g.tex(im["hero_wear"]); wiped = g.rgb(b)[1]; s = g.tex(im["hero_stickers"], smooth="Cubic")[0]; sr, sg, sb = g.rgb(s); on = g.ss(sr.max(sg).max(sb), .015, .05); rim = g.ss(g.ao(.055, 16), .97, .60); drip = g.ss(g.noise(26, 4, .6, stretch=(1, 1, .07), seed=3, gain=1.8), .56, .86)
    f = (.045 + rim * .34 + drip * .07 + (m["mid"] - .5) * .12 + g.ss(m["z"], 1.25, .97) * .10).clamp() * (1. - wiped * .86) + wiped * .012; d, r = g.dots(210, 2.); f = (f + g.ss(d, .3, .2) * g.ss(r, .84, .86) * .35 * (1. - wiped)).clamp()
    return dict(color=g.mix(on, g.mix((f * 1.5).clamp(), "#0c1213", "#b5a78f"), s), rough=g.lerp(on, .015 + f * .75, .40), metal=0., height=on * .0002 + g.noise(5, 2) * .0002, alpha=(.36 + f * .62).max(on).clamp())
def lens(g, color, alpha, deep=None, flutes=(9., 5.), haze=1.):
    m = masks(g, .75); u, v, _ = g.sep(g.uv()); h = ((u * 6.2832 * flutes[0]).sin().abs() * .0007) + ((v * 6.2832 * flutes[1]).sin().abs() * (.0005 if deep else .00008)); f = ((m["film"] * .45 + m["cav"] * .45) * haze + m["spots"] * .6).clamp(); return dict(color=g.mix(f * .8, g.mix(m["fine"], color, deep or color), DUST), rough=(.05 + f * .75 + (m["mid"] - .5) * .05).max(.03), metal=0., height=h, alpha=(alpha + f * .55).clamp())
def fluted(g):
    """The glass of a headlight: upright flutes that spread the light, crossed by a few flat prisms, clear between them and milky along every edge."""
    m = masks(g, .75); u, v, _ = g.sep(g.uv()); x, y = (u * 15.).frac() * 2. - 1., (v * 6.).frac() * 2. - 1.; edge, step = g.ss(x.abs(), .74, .98), g.ss(y.abs(), .90, .99); rim = g.ss((u * 2. - 1.).abs().max((v * 2. - 1.).abs()), .93, .985); f = ((m["film"] * .45 + m["cav"] * .45) * .30 + m["spots"] * .6).clamp()
    return dict(color=g.mix(f * .8, g.mix(edge.max(step), "#dfe7ea", "#f4f7f8"), DUST), rough=(.05 + f * .75 + (m["mid"] - .5) * .05).max(.03), metal=0., height=(1. - x * x) * .0011 + step * -.0005, alpha=(.07 + edge * .20 + step * .16 + rim * .25 + f * .55).clamp())
def mirror(g): m = masks(g, .3); f = (m["cav"] * .5 + m["mid"] * .10).clamp(); return dict(color=g.mix(f, "#e4e8ea", DUST), rough=.02 + f * .6, metal=1. - f, height=0.)
def recipes(im, place):
    return {"bus_livery": lambda g: paint(g, im, None, True), "bus_roof": lambda g: paint(g, im, "#1f7f63", roof=1.), "paint_green": lambda g: paint(g, im, "#1c755b"), "bus_black": trim, "plastic_black": lambda g: trim(g, "#151617", .55, .00012), "powder_black": lambda g: trim(g, "#18191a", .5), "rubber_seal": lambda g: trim(g, "#121212", .72, .00010, "#3b3a37", 1.15), "aluminium": metal, "bus_rim": lambda g: rim(g, place), "steel_rusty": rusty, "lead": lambda g: metal(g, "#85888b", .6), "tyre": lambda g: tyre(g, im, place),
        "bus_plate": lambda g: picture_on(g, im, "hero_bus_plate"), "bus_sign": lambda g: picture_on(g, im, "hero_bus_sign", .45), "lamp_reflector": reflector, "bulb_frost": lambda g: dict(color="#e2ddcf", rough=.25, metal=0., height=0.), "mirror_glass": mirror, "bus_inner": lining, "bus_floor": floor, "bench_vinyl": vinyl, "arch_dark": under,
        "bus_glass": lambda g: pane(g, im), "lamp_glass": fluted, "lens_amber": lambda g: lens(g, "#e06a08", .78, "#b84a04", (12., 10.)), "lens_red": lambda g: lens(g, "#a80d09", .80, "#6f0605", (12., 10.))}
def dress(folder):
    """Rebuilds every material as a graph for the flat picture. Returns the names."""
    im = {}
    for n in ("hero_relief", "hero_wear", "hero_tyre", "hero_livery", "hero_stickers", "hero_bus_plate", "hero_bus_sign"): e = "exr" if n in ("hero_relief", "hero_wear", "hero_tyre") else "png"; k = im[n] = bpy.data.images.load(f"{folder}/{n}.{e}", check_existing=True); k.colorspace_settings.name = "Non-Color" if e == "exr" else "sRGB"; k.alpha_mode = "CHANNEL_PACKED"
    place = json.load(open(f"{folder}/hero.json"))["places"]["wheel_left_front"]; out = []
    for name, make in recipes(im, place).items():
        m = bpy.data.materials.get(name)
        if m: g = G(m); g.finish(make(g)); out.append(name)
    return out
