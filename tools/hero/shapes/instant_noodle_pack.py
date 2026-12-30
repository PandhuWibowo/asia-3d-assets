"""A pack of instant fried noodles: a sleeve of thin film, welded at both ends and folded shut along its back, that was really blown up and laid around the block of noodles by a small simulation (tools/lib/film.py), so every pleat follows from the film.
The print is drawn as sharp as the picture allows, and the plate of noodles on the front is a photograph of a dish that is modelled here strand by strand. The brand is invented."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from film import filled
from printed import *
from ground import Plan, SHARP, flat_uv, lit, piece, skin
from solid import LEVEL, bag, pick
from release import release
WIDE, HIGH, WELD, BLEED, FIN = .1350, .1010, .0070, .0015, .0100
ROW = HIGH + 2 * BLEED; LONG = .2200; PLAN = Plan(LONG * 632 / 1024, LONG); PX = 1024 * SHARP / LONG  # front, back, and the strip of the fold below each other in one picture
# ---------------------------------------------------------------- the dish for the photograph
def stuff(name, stops, scale=60., rough=.35, soft=0., warm=(1, .35, .1), bump=0., corners=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b, link = N.nodes["Principled BSDF"], N.links.new; b.inputs["Roughness"].default_value = rough; b.inputs["Subsurface Weight"].default_value = soft; b.inputs["Subsurface Radius"].default_value = warm; b.inputs["Subsurface Scale"].default_value = .004
    if corners: v = N.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Color"; link(v.outputs[0], b.inputs["Base Color"])
    else:
        co, t, r = (N.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexNoise", "ValToRGB")); t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, 4; link(co.outputs["Object"], t.inputs["Vector"]); link(t.outputs[0], r.inputs[0]); E = r.color_ramp.elements
        for i, (a, h) in enumerate(stops): e = E[i] if i < 2 else E.new(a); e.position = a; e.color = (*(np.asarray(hexa(h), float) ** 2.2), 1)
        link(r.outputs[0], b.inputs["Base Color"])
        if bump: q = N.nodes.new("ShaderNodeBump"); q.inputs["Distance"].default_value = bump; link(t.outputs[0], q.inputs["Height"]); link(q.outputs[0], b.inputs["Normal"])
    return m
def mound(x, y): r = np.hypot(x, y * 1.04) / .087; return .0400 * np.maximum(1 - r ** 2.1, 0) + .0065
def grid_mesh(sc, P, mat, colors=None, wrap=False):
    """A mesh from a grid of points; colors = one for every point."""
    n, m = P.shape[:2]; j = np.arange(n * m).reshape(n, m); k = np.concatenate([j, j[:, :1]], 1) if wrap else j; F = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new("dish"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(mat)
    if colors is not None: c = np.ones((n * m, 4), F32); c[:, :3] = np.asarray(colors, F32).reshape(-1, 3) ** 2.2; me.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
    o = bpy.data.objects.new("dish", me); sc.collection.objects.link(o); return o
def strands(sc, paths, r, mat):
    k = bpy.data.curves.new("dish", "CURVE"); k.dimensions = "3D"; k.bevel_depth, k.bevel_resolution, k.use_fill_caps = r, 3, True; k.materials.append(mat)
    for p in paths: s = k.splines.new("POLY"); s.points.add(len(p) - 1); s.points.foreach_set("co", np.c_[p, np.ones(len(p))].astype(F32).ravel()); s.use_smooth = True
    o = bpy.data.objects.new("dish", k); sc.collection.objects.link(o)
def dish(sc):
    """Fried noodles in dark soy sauce with an egg, chili, spring onion, crisp shallots, and mustard greens on a white plate."""
    g = np.random.default_rng(11); from mathutils import Vector; t = np.linspace(0, 2 * np.pi, 161)[:-1]
    # the plate
    line = np.array([(0, .0040), (.050, .0040), (.066, .0052), (.080, .0098), (.106, .0186), (.1165, .0212), (.1190, .0222), (.1205, .0218), (.1200, .0202), (.104, .0150), (.078, .0050), (.060, .0004), (.052, 0), (0, 0)]); s = np.linspace(0, len(line) - 1, 170); L = np.stack([np.interp(s, np.arange(len(line)), line[:, i]) for i in (0, 1)], 1); w = np.hanning(9); w /= w.sum(); K = np.stack([np.convolve(np.pad(L[:, i], 4, mode="edge"), w, "valid") for i in (0, 1)], 1); red = (ss(K[:, 0], .1085, .1090) * ss(K[:, 0], .1120, .1115) * (np.arange(len(K)) < 90))[:, None]; tint = hexa("#f6f2ea") * (1 - red) + hexa("#b8261b") * red; grid_mesh(sc, np.stack([K[:, :1] * np.cos(t), K[:, :1] * np.sin(t), np.broadcast_to(K[:, 1:], (len(K), len(t)))], -1)[::-1], stuff("plate", (), rough=.12, corners=True), np.broadcast_to(tint[:, None], (len(K), len(t), 3))[::-1], True)
    # what lies under the strands: sauce in the dark
    r = np.linspace(.0001, .086, 40)[:, None]; x, y = r * np.cos(t), r * np.sin(t); grid_mesh(sc, np.stack([x, y, mound(x, y) - .0075 + .0008 * np.sin(x * 900) * np.sin(y * 800)], -1), stuff("sauce", ((.3, "#2c1206"), (.7, "#5d2c0d")), 120, .25), None, True)
    kinds = [stuff(f"noodle{i}", c, 34, .17, .16, (1, .45, .12)) for i, c in enumerate((((.32, "#6e3209"), (.50, "#ad6416"), (.70, "#d39234")), ((.30, "#5a2806"), (.52, "#985212"), (.72, "#bd7823")), ((.30, "#8c4a10"), (.50, "#c27d22"), (.72, "#e2ab48"))))]
    for k, mat in enumerate(kinds):
        paths = []
        for _ in range(78):
            n = int(g.integers(110, 230)); step = .0019; a = g.uniform(0, 6.283); rad = .080 * math.sqrt(g.random()); p = np.array((rad * math.cos(a), rad * math.sin(a))); way = g.uniform(0, 6.283); bend, out = 0., []; lev = 1 - .42 * g.random() ** 1.6; ph, wl = g.uniform(0, 6.283, 3), g.uniform(120, 260, 3)
            for i in range(n):
                bend = .93 * bend + g.normal(0, .034); rr = math.hypot(*p); home = math.atan2(-p[1], -p[0]); turn_ = math.sin(home - way) * max(0, rr - .062) * 22; way += bend + turn_; p = p + step * np.array((math.cos(way), math.sin(way))); s_ = i * step; out.append((p[0], p[1], mound(p[0], p[1]) * lev - .0012 + .0017 * math.sin(s_ * wl[0] + ph[0]) + .0011 * math.sin(s_ * wl[1] + ph[1])))
            q = np.array(out); f = np.ones(7) / 7; q = np.stack([np.convolve(np.pad(q[:, i], 3, mode="edge"), f, "valid") for i in range(3)], 1); q[:, 2] = np.maximum(q[:, 2], .0062); paths.append(q)
        strands(sc, paths, .00112, mat)
    # fried egg
    ex, ey = .030, -.012; u = np.linspace(.0002, 1, 90)[:, None]; R = .0370 * (1 + .09 * np.sin(3 * t + 1.1) + .055 * np.sin(5 * t + .4) + .03 * np.sin(9 * t) + .015 * np.sin(17 * t + 2)); x, y = u * R * np.cos(t), u * R * np.sin(t); d = np.hypot(x + .004, y - .003) / .0138; yolk = np.sqrt(np.maximum(1 - d ** 2, 0)); rough_ = np.sin(x * 640 + 2) * np.sin(y * 710) + .6 * np.sin(x * 1500 + y * 900); h = .0034 * (1 - u ** 7) + .0011 * np.exp(-((d - 1.15) / .4) ** 2) + .00042 * rough_ * ss(d, .95, 1.5) + .0017 * np.sin(13 * t + 3 * np.sin(4 * t)) * u ** 9; h = np.maximum(h, .0032 + .0092 * yolk ** .9 * (d < 1)); base = mound(ex + x, ey + y); base = .55 * base + .45 * mound(ex, ey) + .0014
    brown = np.clip(ss(u + .05 * rough_ + .05 * np.sin(7 * t) + .02 * np.sin(23 * t), .80, 1.0), 0, 1)[..., None]; c = np.broadcast_to(hexa("#f8f3e6"), (*x.shape, 3)) * (1 - brown) + hexa("#8e4c14") * brown; on = ss(d, 1.03, .93)[..., None]; c = c * (1 - on) + (hexa("#ee7a08") * (1 - .25 * d[..., None]) + hexa("#ffb428") * .25 * d[..., None]) * on; grid_mesh(sc, np.stack([ex + x, ey + y, base + h], -1), stuff("egg", (), rough=.20, soft=.22, warm=(1, .6, .3), corners=True), c, True)
    egg = lambda x, y: (np.hypot((x - ex) / .040, (y - ey) / .040) < 1)
    def ring(x, y, z, r, wall, high, tilt, turn_, mat, squash=1.):
        a, b = np.linspace(0, 2 * np.pi, 37)[:-1], np.linspace(0, 2 * np.pi, 13)[:-1]; A, B = np.meshgrid(a, b, indexing="ij"); q = r + wall * np.cos(B); P = np.stack([q * np.cos(A), q * squash * np.sin(A), high * np.sin(B)], -1); c, s_ = math.cos(tilt), math.sin(tilt); P = P @ np.array(((1, 0, 0), (0, c, s_), (0, -s_, c))); c, s_ = math.cos(turn_), math.sin(turn_); P = P @ np.array(((c, s_, 0), (-s_, c, 0), (0, 0, 1))); n, m = P.shape[:2]; P = np.concatenate([P, P[:1]], 0); grid_mesh(sc, P + (x, y, z), mat, None, True)
    chili, leek, leek2, seed = stuff("chili", ((.35, "#a80f0a"), (.65, "#dc2a14")), 90, .14, .15), stuff("leek", ((.35, "#4f8f28"), (.65, "#8fc04c")), 90, .30, .25, (.4, 1, .2)), stuff("leek2", ((.35, "#a9cf74"), (.65, "#e4efc4")), 90, .30, .3, (.5, 1, .3)), stuff("seed", ((.3, "#ecd9a4"), (.7, "#f7ebc6")), 60, .4)
    n = 0
    while n < 58:
        a, q = g.uniform(0, 6.283), .074 * math.sqrt(g.random()); x, y = q * math.cos(a), q * math.sin(a)
        if egg(x, y) and g.random() < .93: continue
        z = float(mound(x, y)) + .0012; slope = g.uniform(-.5, .5); n += 1
        if n < 17:
            r = g.uniform(.0040, .0056); ring(x, y, z + .0008, r, .0012, .0012, slope, a, chili, g.uniform(.8, 1.))
            for _ in range(3): v = g.uniform(0, 6.283); ring(x + r * .45 * math.cos(v), y + r * .45 * math.sin(v), z + .0008, .0005, .0004, .0003, slope, v, seed)
        else: r = g.uniform(.0026, .0044); ring(x, y, z, r, .00042, .0014, slope, a, leek if n % 3 else leek2, g.uniform(.7, 1.)); ring(x, y, z, r * .62, .00035, .0012, slope, a, leek2, g.uniform(.7, 1.))
    crisp = stuff("crisp", ((.30, "#6f3210"), (.52, "#a4581c"), (.72, "#cf8a3c")), 260, .38, bump=.0004)
    for _ in range(64):  # crisp fried shallots
        a, q = g.normal(2.4, .75), .062 * math.sqrt(g.random()); x, y = q * math.cos(a) - .004, q * math.sin(a) + .008
        if egg(x, y): continue
        r = g.uniform(.0035, .0075); k = np.linspace(0, g.uniform(2.2, 5.2), 26); wob = g.uniform(0, 6.283); c = np.stack([r * np.cos(k), r * g.uniform(.5, .9) * np.sin(k), .0010 * np.sin(k * 2 + wob)], 1); half = .0010 * np.sin(np.linspace(.25, np.pi - .15, 26)) * g.uniform(.8, 1.3); P = np.stack([c + (0, 0, 1) * half[:, None], c * (1.05, 1.05, 1) + (0, 0, .2) * half[:, None], c - (0, 0, 1) * half[:, None]], 1); tilt, turn_ = g.uniform(-1.1, 1.1), g.uniform(0, 6.283); cc, s_ = math.cos(tilt), math.sin(tilt); P = P @ np.array(((1, 0, 0), (0, cc, s_), (0, -s_, cc))); cc, s_ = math.cos(turn_), math.sin(turn_); P = P @ np.array(((cc, s_, 0), (-s_, cc, 0), (0, 0, 1))); grid_mesh(sc, P + (x, y, float(mound(x, y)) + .0022 + g.uniform(0, .0012)), crisp)
    for x0, y0, way, long, wide_ in ((-.046, .034, 2.55, .058, .026), (-.060, .012, 2.95, .052, .024), (-.028, .052, 2.05, .054, .025), (.030, .058, 1.25, .046, .022)):  # mustard greens at the back
        v, w_ = np.linspace(0, 1, 44)[:, None], np.linspace(-1, 1, 23)[None]; half = wide_ / 2 * np.sin(np.pi * np.clip(v, .02, 1) ** .72) ** .7; a = w_ * half + .0012 * np.sin(v * 21 + 3 * w_); b = v * long; z = .0055 * np.sin(v * 2.4) + .0028 * np.abs(w_) ** 1.5 + .0011 * np.sin(v * 30 + 5 * np.abs(w_)) * np.abs(w_); X, Y = x0 + b * math.cos(way) - a * math.sin(way), y0 + b * math.sin(way) + a * math.cos(way); rib = np.exp(-(w_ / .09) ** 2) + .5 * np.exp(-((np.abs(np.mod(v * 7 - np.abs(w_) * 1.6, 1) - .5)) / .07) ** 2); rib = np.clip(np.broadcast_to(rib, X.shape), 0, 1)[..., None]; c = hexa("#2f6a1c") * (1 - rib * .6) + hexa("#a9cc7a") * rib * .6; grid_mesh(sc, np.stack([X, Y, mound(X, Y) * .9 + .0020 + z], -1), stuff("greens", (), rough=.26, soft=.15, warm=(.3, 1, .2), corners=True), c)
    w = bpy.data.worlds.new("dish"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, .95, .88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42
    for (a, u), d, size, watts, tint in (((-140, 42), .75, .34, 9.0, (1, .95, .86)), ((120, 34), .80, .22, 3.2, (1, .98, .95)), ((-20, 62), .85, .60, 3.4, (1, .97, .92))): q = bpy.data.lights.new("dish", "AREA"); q.size, q.energy, q.color = size, watts, tint; o = bpy.data.objects.new("dish", q); sc.collection.objects.link(o); a, u = math.radians(a), math.radians(u); v = Vector((math.sin(a) * math.cos(u), -math.cos(a) * math.cos(u), math.sin(u))); o.location = v * d; o.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
# ---------------------------------------------------------------- the print
def paper(y0, face):
    """The ground of a side: orange that turns red below, on the front with rays around the plate."""
    def f(X, Y):
        t = (Y - y0) / HIGH; c = mix(hexa("#dc3d17"), hexa("#f8b81c"), ss(t + .05 * np.cos((X / WIDE - .5) * 3), .06, .86)) if face else mix(hexa("#cf3514"), hexa("#e45a1c"), ss(t, 0, 1))
        if face: x, y = X - .088, Y - y0 - .0385; a, r = np.arctan2(y, x), np.hypot(x, y); k = ss(np.sin(a * 24 + 1.2), -.10, .10) * ss(r, .012, .050); c = mix(c, hexa("#ffd95e"), k * .42); c = mix(c, hexa("#ffe9a0"), np.exp(-(r / .050) ** 2) * .55)
        return c
    return f
def bands(s, y0):
    x = np.linspace(-.002, WIDE + .003, 60)
    for low, off, col in ((True, .0016, "#f7c531"), (True, 0, "#b81a14"), (False, -.0016, "#f7c531"), (False, 0, "#b81a14")): y = (y0 + .0165 + .0022 * np.sin(x / WIDE * 7 + .6) + off) if low else (y0 + HIGH - .0125 + .0016 * np.sin(x / WIDE * 6 + 2) + off); end = y0 - BLEED - .001 if low else y0 + HIGH + BLEED + .001; s.fill(closed(np.r_[np.c_[x, y], [(x[-1], end), (x[0], end)]]), col)
def brand(s, x, y, size, fit, edge=1.):
    how = dict(shear=.13, fit=fit, arc=size * .16); s.write("GORIMBA", x + size * .055, y - size * .085, size, "#5e0a08", grow=size * .125 * edge, alpha=.9, **how); s.write("GORIMBA", x, y, size, "#ffd23c", grow=size * .165 * edge, **how); s.write("GORIMBA", x, y, size, "#b01710", grow=size * .128 * edge, **how); s.write("GORIMBA", x, y, size, lambda X, Y: mix(hexa("#ffe6ad"), hexa("#ffffff"), ss(Y, y - size * .45, y + size * .1)), grow=size * .044, **how)
def chili(s, x, y, long, turn):
    t = np.linspace(0, 1, 40); c, q = math.cos(turn), math.sin(turn); a = t * long; b = long * (.34 * t ** 2 - .10 * t); w = long * .115 * np.sqrt(np.clip(1 - t, 0, 1)) * ss(t, -.12, .16); P = np.r_[np.c_[a, b + w], np.c_[a, b - w][::-1]]; R = np.array([[c, q], [-q, c]]); s.fill(closed(P @ R + (x, y)), "#ffffff", grow=long * .045); s.fill(closed(P @ R + (x, y)), "#d3170f"); s.fill(closed(np.r_[np.c_[a[4:30], b[4:30] + w[4:30] * .55], np.c_[a[4:30], b[4:30] + w[4:30] * .25][::-1]] @ R + (x, y)), "#ff8d73", alpha=.7); s.fill(path(np.array([(-.16, .10), (-.06, .02), (.03, 0)]) * long @ R + (x, y), long * .055), "#3e7d22", grow=long * .012)
def front(s, y0):
    s.fill(rect(-.001, y0 - BLEED - .0002, WIDE + .002, y0 + HIGH + BLEED), paper(y0, True)); bands(s, y0); s.fill(oval(.0905, y0 + .0245, .043, .0135), "#7a1a08", alpha=.42, soft=.009 * s.px); s.picture(photographed(dish, .0920, .0670, s.px, (0, 47), (0, -.0045, .0075), .668, int(os.environ.get("DISH", 128)), exposure=.02, rich=1.22), .0440, y0 + .0118, .0920)
    brand(s, WIDE / 2, y0 + .0760, .0172, .112); s.write("MI GORENG", .0152, y0 + .0588, .0062, "#8c120d", grow=.00038, align="left", fit=.0366); s.write("mi instan rasa pedas manis", .0154, y0 + .0531, .0026, "#8c120d", grow=.00010, align="left", fit=.0352)
    s.fill(star(.0268, y0 + .0345, .0138, .0116, 18), "#ffffff", grow=.0005); s.fill(star(.0268, y0 + .0345, .0138, .0116, 18), "#c51a13"); s.write("PEDAS", .0268, y0 + .0318, .0042, "#ffffff", grow=.00022, turn=9, fit=.0190); chili(s, .0199, y0 + .0375, .0135, .12)
    s.write("Berat bersih 85 g", .0085, y0 + .0112, .0026, "#ffffff", grow=.00008, align="left"); s.write("Saran penyajian", WIDE - .0085, y0 + .0112, .0019, "#ffe3c4", align="right")
def back(s, y0):
    s.fill(rect(-.001, y0 - BLEED, WIDE + .002, y0 + HIGH + BLEED + .0002), paper(y0, False)); bands(s, y0); ink = "#4a1a0e"; brand(s, .0335, y0 + .0815, .0062, .046)
    s.fill(rect(.0065, y0 + .0190, .0605, y0 + .0745, .0022), "#fff4dd"); s.write("CARA MEMASAK", .0095, y0 + .0706, .0026, "#b01710", grow=.00012, align="left"); y = y0 + .0655
    for i, t in enumerate(("Rebus mi dalam 400 ml air mendidih selama 3 menit sambil diaduk.", "Tuang bumbu, minyak, dan kecap ke atas piring, lalu aduk rata.", "Angkat mi, tiriskan airnya sampai kering, dan campur dengan bumbu.", "Taburi bawang goreng. Lebih enak dengan telur dan sayuran segar.")): s.fill(oval(.0116, y - .0004, .0021), "#c51a13"); s.write(str(i + 1), .0116, y - .0004, .0022, "#ffffff", grow=.0001); y = s.wrapped(t, .0154, y, .0425, .00198, ink) - .0042
    s.fill(rect(.0095, y0 + .0221, .0575, y0 + .02225), "#d8b98f"); s.write("Simpan di tempat kering, jauh dari sinar matahari.", .0095, y0 + .0207, .00150, ink, align="left", fit=.048)
    x0, x1 = .0805, .1290; s.fill(rect(x0, y0 + .0480, x1, y0 + .0865, .0016), "#ffffff"); s.write("INFORMASI NILAI GIZI", x0 + .0020, y0 + .0838, .0022, ink, grow=.00010, align="left"); s.write("Takaran saji 85 g, 1 sajian per kemasan", x0 + .0020, y0 + .0806, .0015, ink, align="left"); s.fill(rect(x0 + .0020, y0 + .0784, x1 - .0020, y0 + .0789), ink); y = y0 + .0766
    for i, (a, b, c) in enumerate((("Energi total", "390 kkal", ""), ("Lemak total", "17 g", "25%"), ("Lemak jenuh", "8 g", "40%"), ("Protein", "8 g", "13%"), ("Karbohidrat total", "52 g", "16%"), ("Serat pangan", "3 g", "10%"), ("Gula", "7 g", ""), ("Garam (natrium)", "970 mg", "65%"))):
        s.write(a, x0 + .0020 + (.0015 if a == "Lemak jenuh" else 0), y, .00165, ink, align="left", grow=.00005 if i in (0, 1, 3, 4) else 0); s.write(b, x1 - .0125, y, .00165, ink, align="right"); s.write(c, x1 - .0020, y, .00165, ink, align="right"); y -= .00325; s.fill(rect(x0 + .0020, y + .00155, x1 - .0020, y + .00163), "#cfa98f")
    s.write("KOMPOSISI", x0, y0 + .0452, .0021, "#ffe39a", grow=.0001, align="left"); s.wrapped("Mi: tepung terigu, minyak nabati, tepung tapioka, garam. Bumbu: gula, garam, bawang putih, cabai, penguat rasa. Kecap manis, minyak bawang, bawang goreng.", x0, y0 + .0422, .0478, .00150, "#fff0dc"); s.write("Mengandung gandum dan kedelai.", x0, y0 + .0322, .00150, "#ffe39a", grow=.00006, align="left")
    s.bars(x1 - .0240, y0 + .0118, .0225, .0112, 7); s.write("Buanglah sampah", x0, y0 + .0262, .0016, "#fff0dc", align="left"); s.write("pada tempatnya", x0, y0 + .0236, .0016, "#fff0dc", align="left"); mono = "DejaVuSansMono.woff2"; s.fill(rect(.0065, y0 + .0112, .0605, y0 + .0168, .0010), "#fff4dd"); s.write("BB 14 11 27", .0095, y0 + .0140, .0021, "#1c1514", align="left", font=mono, alpha=.86); s.write("G2 L3 08:42", .0350, y0 + .0140, .0021, "#1c1514", align="left", font=mono, alpha=.86)
def strip(s, y0):
    """The fold on the back, lying down in the picture: bare film with the marks of the printer."""
    s.fill(rect(-.001, y0, WIDE + .002, LONG + .001), "#cf3a15")
    for i, c in enumerate(("#b81a14", "#f7c531", "#1c1514", "#fff4dd", "#3e7d22", "#f08a1a")): s.fill(oval(.0140 + .0036 * i, y0 + .0062, .0012), c)
    s.write("GORIMBA MG 85", .0520, y0 + .0062, .0020, "#ffd9a8", align="left")
def paint():
    s = Sheet(PLAN.wide, LONG, PX, "#cf3514"); front(s, BLEED); back(s, ROW + BLEED); strip(s, 2 * ROW)
    def f(v):
        n = v.noise; X, Y = v.X + PLAN.wide / 2, v.Y + LONG / 2; fold = Y > 2 * ROW; y = np.where(fold, .05, np.where(Y < ROW, Y, Y - ROW) - BLEED); weld = np.maximum(ss(y, WELD + .0002, WELD - .0002), ss(y, HIGH - WELD - .0002, HIGH - WELD + .0002)) * ~fold; near = np.exp(-np.minimum(y - WELD, HIGH - WELD - y).clip(0) / .012) + .6 * np.exp(-np.minimum(X, WIDE - X).clip(0) / .010)
        a, b = n(.017, 1, 4, .62), n(.0075, 2, 4, .62, 1.6); crease = ss(np.abs(a), .050, 0) * ss(n(.03, 5, 2), -.3, .8) + .6 * ss(np.abs(b), .06, 0) * np.clip(near, 0, 1); h = (.000020 * crease * (.35 + near) + .000016 * n(.0042, 3, 3, .55) * (.4 + near)) * (1 - weld) * ~fold + .0000010 * n(.0007, 4, 2)
        rib = np.sin(X * 2 * np.pi / .00115); h = h + weld * (.000085 * np.sign(rib) * np.abs(rib) ** .55 + .000010 * n(.004, 6, 2)) + fold * .000050 * np.sin(X * 2 * np.pi / .00095); q = np.s_[1:-1, 1:-1]; ro = .155 + .025 * n(.02, 7, 3) + .05 * weld + .10 * fold; return lit(h, v.px).astype(F32), np.dstack([1 + 0 * h, np.clip(ro, .05, 1), 0 * h])[q].astype(F32)
    n, o = PLAN.paint(PX, f); skin("noodle_label", s.a, n, o)
# ---------------------------------------------------------------- the film
def build():
    b = filled(WIDE, HIGH, WELD, (.0480, .0120, .0300, .0070), seed=3, air=.10); X = b.X.astype(float); n, m = X.shape[:2]; dx, dz = b.dx, b.dz; N = b.normals().astype(float); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-15; X = X + N * .00007; cut = .0012 * np.abs(((np.arange(n) / 4) % 1) * 2 - 1); rows = np.arange(m) * dz; out = []
    X = np.concatenate([X[:, :1] - (X[:, 1:2] - X[:, :1]) / dz * cut[:, None, None], X, X[:, -1:] + (X[:, -1:] - X[:, -2:-1]) / dz * cut[:, None, None]], 1); N = np.concatenate([N[:, :1], N, N[:, -1:]], 1)  # the edge that the knife has cut in teeth
    def sheet_(idx, u, y0, P=None, back_=False):
        P = X[idx] if P is None else P; k, r = P.shape[:2]; v = np.concatenate([-cut[idx][:, None], np.broadcast_to(rows, (k, m)), HIGH + cut[idx][:, None]], 1) + y0; U = np.stack([np.broadcast_to(u[:, None], (k, r)) / PLAN.wide, v / LONG], -1); j = np.arange(k * r).reshape(k, r); T = np.concatenate([np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:]], -1).reshape(-1, 3), np.stack([j[:-1, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 3)]); return P, T, U
    half = n // 2; i = np.arange(half + 1); P, T, U = sheet_(i, i * dx, BLEED); out.append(piece(P.reshape(-1, 3), T, "noodle_label", N[i].reshape(-1, 3), U.reshape(-1, 2))); k = (i + half) % n; P, T, U = sheet_(k, i * dx, ROW + BLEED); out.append(piece(P.reshape(-1, 3), T, "noodle_label", N[k].reshape(-1, 3), U.reshape(-1, 2)))
    w = int(round(FIN / dx)); c = np.arange(w + 1); k = half + half // 2 + c; free = 1 - np.exp(-np.minimum(np.arange(m + 2), np.arange(m + 2)[::-1]) * dz / .012); lift = .00022 + (.0016 * (c / w)[:, None] ** 2.2 * free[None]) * (1 + .5 * np.sin(np.arange(m + 2) * dz * 95 + 1)[None]); P = X[k] + N[k] * lift[..., None]; U = np.stack([np.broadcast_to(np.r_[0, rows, HIGH][None] + .002, P.shape[:2]) / PLAN.wide, np.broadcast_to((2 * ROW + .0008 + c * dx)[:, None], P.shape[:2]) / LONG], -1); j = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); T = np.concatenate([np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:]], -1).reshape(-1, 3), np.stack([j[:-1, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 3)]); out += [piece(P.reshape(-1, 3), T, "noodle_label", None, U.reshape(-1, 2), 60), piece((P - N[k] * .00008).reshape(-1, 3), T[:, ::-1], "noodle_label", None, U.reshape(-1, 2), 60)]
    p = bag(*out); p.P[..., 2] -= p.P[..., 2].min(); return p
LOOKS = ((18, 16), (200, 14))
if __name__ == "__main__": release("instant_noodle_pack", "products", "Instant noodle pack", paint, build, LOOKS, brand="Gorimba")
