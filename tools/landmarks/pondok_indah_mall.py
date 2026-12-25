"""Pondok Indah Mall, Jakarta: malls 1, 2, and 3, the street gallery, the two skywalks, and four office towers."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["pondok_indah"]
def roof_gear(b, plan, z, seed, count):
    """Air handling units and plant rooms, kept well inside the outline."""
    if b.level > 1: return
    r = np.random.default_rng(seed)
    for x, y in spots(plan, b.pick(count, count // 3), 5, seed): w, d, h = r.uniform(1.5, 5), r.uniform(1.5, 4), r.uniform(1.2, 3); b.box("cladding_grey", x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h)
def skylight(b, a, c, half, z, rise):
    """Arched glass roof over the main hall, from a to c."""
    A, C = Vector((*a, z)), Vector((*c, z)); d = (C - A).normalized(); n = Vector((-d.y, d.x, 0)); s = b.pick(8, 5, 3); arc = [n * (half * math.cos(t)) + Vector((0, 0, rise * math.sin(t))) for t in np.linspace(0, math.pi, s + 1)]
    for p, q in zip(arc, arc[1:]): b.face("glass_blue", A + p, C + p, C + q, A + q)
    b.face("steel_white", *[A + p for p in arc]); b.face("steel_white", *[C + p for p in arc][::-1])
    if b.level == 0:
        k = int((C - A).length / 5)
        for i in range(k + 1): o = A + (C - A) * i / k; [b.rod("steel_white", o + p, o + q, .12, 4) for p, q in zip(arc, arc[1:])]
def mall(b, plan, height, mat, floors, base="glass_blue"):
    b.prism(mat, plan, 0, height, "roof_slab"); b.strip(base, plan, .4, 4.6, .15); b.strip("paint_white", plan, 4.8, 5.4, .8); b.strip("paint_white", plan, height - .2, height + 1.1, .25); b.prism("roof_slab", offset(plan, -.4), height - .1, height + .55)
    if b.level < 2:
        for i in range(1, floors): z = 5 + i * (height - 5) / floors; b.strip("cladding_grey", plan, z, z + .22, .1)
def tower(b, plan, floors, mat, crown=4):
    h = floors * 4.0 + 6; b.prism("glass_blue", plan, 0, h, "roof_slab"); step = b.pick(1, 1, 4)
    for i in range(0, floors, step): b.strip(mat, plan, 5.6 + i * 4, 6.7 + i * 4 + (step - 1) * 1.2, .22)
    b.strip(mat, plan, h - .4, h + crown, .3); b.prism("roof_slab", offset(plan, -.6), h - .2, h + crown - 1.2); c = middle(plan); b.box("cladding_grey", c[0] - 7, c[0] + 7, c[1] - 5, c[1] + 5, h, h + crown + 3)
    if b.level == 0:
        for p, q in edges(plan):  # slim fins between the window bands
            L = math.dist(p, q)
            for i in range(int(L / 3)): t = (i + .5) / int(L / 3); x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; b.box("steel_white", x - .14, x + .14, y - .14, y + .14, 5.6, h)
def panels(b, a, c, z0, z1, count, mats, out=.35):
    """Row of large poster frames on a wall whose outside lies to the right of a to c."""
    A, C = Vector((*a, 0)), Vector((*c, 0)); d = (C - A).normalized(); n = Vector((d.y, -d.x, 0)); L = (C - A).length / count
    for i in range(count):
        p, q = A + d * (i + .12) * L + n * out, A + d * (i + .88) * L + n * out; b.face(mats[i % len(mats)], p + Vector((0, 0, z0)), q + Vector((0, 0, z0)), q + Vector((0, 0, z1)), p + Vector((0, 0, z1)))
        b.face("steel_white", p + Vector((0, 0, z1)), q + Vector((0, 0, z1)), q - n * out + Vector((0, 0, z1)), p - n * out + Vector((0, 0, z1)))
def build(b):
    b.part = "mall_1"; q = P["pim1"]; mall(b, q, 17, "cladding_light", 3); skylight(b, (150, -150), (150, 40), 9, 17.4, 5.5); roof_gear(b, q, 17.4, 1, 26)
    lo = min(x for x, y in q); west = [(p, r) for p, r in edges(q, 14) if max(p[0], r[0]) < lo + 34]
    for p, r in west: panels(b, p, r, 6.5, 14.5, max(1, int(math.dist(p, r) / 9)), ("sign_blue", "cladding_brown", "paint_yellow", "paint_teal"))
    b.text("sign_white", "PONDOK INDAH MALL", (min(x for x, y in q if abs(y + 60) < 40) - .6, -60, 13.6), 2.6, -90)
    b.part = "mall_2"; q = P["pim2"]; mall(b, q, 25, "cladding_brown", 5); skylight(b, (-20, -170), (-14, -40), 10, 25.4, 6); roof_gear(b, q, 25.4, 2, 30)
    hi = max(x for x, y in q); drum = min(q, key=lambda p: math.hypot(p[0] - hi, p[1] + 98)); x, y = drum[0] - 10, drum[1]
    b.lathe("cladding_light", [(15, 0), (15, 28)], x, y, b.pick(48, 28, 14)); b.lathe("glass_blue", [(15.2, 6), (15.2, 22)], x, y, b.pick(48, 28, 14), top=False)
    b.lathe("wood_warm", [(9, 27.5), (11.5, 29), (16.5, 32), (20.5, 35.5), (21, 36.6), (19.5, 36.8)], x, y, b.pick(56, 32, 16)); b.text("sign_blue", "PONDOK INDAH MALL", (x + 15.6, y, 23), 2.2, 90)
    for p, r in edges(q, 18):
        if min(p[0], r[0]) > hi - 26: panels(b, p, r, 8, 21, max(1, int(math.dist(p, r) / 7)), ("sign_white", "seat_red", "steel_dark", "sign_white", "wood_warm"))
    b.part = "street_gallery"; q = P["gallery"]; b.prism("glass_blue", q, 0, 14.4, "roof_slab")
    for z in (4.4, 9.2, 14): b.strip("wood_warm" if z < 14 else "paint_white", q, z, z + .8, 2.2 if z < 14 else 3)
    b.part = "mall_3"; q = P["pim3"]; mall(b, q, 27, "cladding_light", 5); roof_gear(b, q, 27.4, 3, 24); skylight(b, (-172, 88), (-60, 118), 9, 27.4, 6)
    for i, z in enumerate((9.4, 13.8, 18.2, 22.6)): b.strip("glass_blue", q, z, z + 1.7, .2)
    south = max(edges(q, 6), key=lambda e: -(e[0][1] + e[1][1])); m = middle(south); a = math.degrees(math.atan2(south[1][1] - south[0][1], south[1][0] - south[0][0])); b.text("sign_blue", "PONDOK INDAH MALL", (m[0], m[1] - 1, 24.6), 2.4, a)
    b.part = "skywalks"
    for y0 in (-138, -28):  # covered bridges across Jalan Metro Pondok Indah
        x0 = max(x for x, y in P["pim2"] if abs(y - y0) < 45) - 6; x1 = min(x for x, y in P["pim1"] if abs(y - y0) < 45) + 8
        b.box("paint_white", x0, x1, y0 - 6, y0 + 6, 6, 7, bottom=True); b.box("glass_blue", x0, x1, y0 - 5.6, y0 + 5.6, 7, 15.4); b.box("paint_white", x0, x1, y0 - 6, y0 + 6, 11, 11.6, bottom=True); b.box("paint_white", x0, x1, y0 - 6.4, y0 + 6.4, 15.4, 16.2, bottom=True)
        for x in np.linspace(x0 + 8, x1 - 8, 2): b.lathe("concrete", [(1, 0), (1, 6)], float(x), y0, b.pick(16, 8, 5), top=False)
    y0 = 24; b.box("glass_blue", -66, -50, y0 - 8, y0 + 34, 8, 16); b.box("paint_white", -67, -49, y0 - 8, y0 + 34, 7, 8, bottom=True); b.box("hedge", -66, -50, y0 - 6, y0 + 32, 16, 16.7)
    b.part = "offices"
    for k, n, m in (("office1", 14, "cladding_light"), ("office2", 17, "cladding_light"), ("office3", 23, "steel_white"), ("office5", 27, "cladding_grey")): tower(b, P[k], n, m)
export_landmark(sys.argv[sys.argv.index("--") + 1], "pondok_indah_mall", build, dict(title="Pondok Indah Mall 1, 2, and 3, Jakarta", style="shopping district with skywalks and office towers", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((40, 26), (90, 12), (150, 34), (215, 26)), spacing=2.0)
