"""Groceries of invented Southeast Asian brands. Every function builds one product standing on z = 0, front to -y."""
from labels import *
PLAIN.update(cap_red=("#c3241c", 0, .4, {}), cap_green=("#2f8f3e", 0, .4, {}), cap_gold=("#c39a3c", 1, .3, {}), cap_white=("#eeeeea", 0, .4, {}), tea=("#8a3d0c", 0, .06, {}), amber_glass=("#4a2208", 0, .05, {}), chili=("#b51c0e", 0, .1, {}), fish_amber=("#7a3208", 0, .05, {}), tin=("#c9cbcc", 1, .25, {}),
    water_blue=("#8cc4ea", 0, .05, dict(alpha=.5)), gas_green=("#6cb52d", 0, .4, {}), brass=("#b08d3e", 1, .35, {}), rubber_black=("#1a1a1b", 0, .8, {}))
def noodle_art():
    c = Canvas(1024, 384, "#f7b51c", "#e4501b")
    for x in (0, 512): c.rays(x + 256, 150, 420, 22, "#f3a01a") if x == 0 else c.rect(512, 0, 1024, 384, "#e4501b")
    c.oval(330, 92, 150, 62, "#7c1d10"); c.oval(330, 104, 150, 58, "#fff4dc"); c.oval(330, 106, 134, 48, "#c9641c")
    for i in range(9): x = np.linspace(-118, 118, 26); c.line(np.c_[330 + x, 106 + (i - 4) * 9 * np.sqrt(np.clip(1 - (x / 134) ** 2, 0, 1)) + 5 * np.sin(x / 11 + i)], 6, ("#ffd661", "#f4b93a")[i % 2])
    c.oval(385, 122, 34, 22, "#ffffff"); c.oval(388, 124, 15, 12, "#f59a16"); [c.oval(275 + 18 * i, 120 - 7 * i, 10, 4, "#3f8f2b", 30 * i) for i in range(4)]; c.oval(300, 92, 18, 9, "#c4211a", 25)
    c.text("GORIMBA", 256, 282, 76, "#ffffff", .035, "#b01d12", .06, .15, 440); c.text("MI GORENG", 150, 212, 30, "#b01d12", .03, fit=200); c.star(70, 80, 48, 38, 14, "#c4211a"); c.text("PEDAS", 70, 80, 17, "#ffffff", .02, turn=12)
    c.text("GORIMBA", 768, 320, 40, "#ffffff", .03, fit=260); c.rect(545, 90, 780, 285, "#fff4dc"); c.small_print(560, 268, 200, 15, "#8d5b3a"); c.bars(820, 110, 150, 90, 3); c.small_print(815, 280, 165, 5, "#ffd9a8"); return c
def cup_art():
    c = Canvas(1536, 384, "#d7261e", "#a3120f"); c.wave(150, 26, 512, "#f7b51c"); c.wave(120, 26, 512, "#fff4dc", .5)
    for x in (256, 768, 1280): c.text("GORIMBA", x, 285, 62, "#ffffff", .035, "#7c0d0a", .05, .15, 380); c.text("SOTO", x, 205, 34, "#ffe08a", .03)
    for i in range(3): [c.line([(x - 60 + 40 * i, 40), (x - 50 + 40 * i, 62), (x - 60 + 40 * i, 84)], 6, "#d7261e") for x in (256, 768, 1280)]
    return c
def lid_art():
    c = Canvas(384, 384, "#f7b51c"); c.oval(192, 192, 170, 170, "#d7261e"); c.text("GORIMBA", 192, 215, 44, "#ffffff", .035, shear=.15, fit=270); c.text("SOTO CUP", 192, 155, 24, "#ffe08a", .02); return c
def tea_art():
    c = Canvas(1024, 384, "#1c6b3f", "#0e4a2c"); c.wave(70, 14, 256, "#f2e7c4")
    for x in (256, 768):
        for a in range(6): t = a * 60; c.oval(x + 26 * math.cos(math.radians(t)), 318 + 26 * math.sin(math.radians(t)), 25, 13, "#ffffff", t)
        c.oval(x, 318, 11, 11, "#f3c33c"); [c.oval(x + s * 82, 312, 40, 13, "#69b04a", s * 14) for s in (-1, 1)]
    c.text("Seluna", 512, 215, 104, "#ffffff", .012, "#0a3520", .04, .25, 400); c.text("TEH MELATI", 512, 122, 28, "#f3dc8a", .02); c.text("Seluna", 90, 200, 50, "#ffffff", .012, shear=.25); c.small_print(820, 260, 160, 11, "#a9cbb2"); c.bars(830, 90, 120, 44, 5); return c
def energy_art():
    c = Canvas(1024, 512, "#e9b721"); c.rect(0, 0, 1024, 120, "#b3151b"); c.rect(0, 420, 1024, 512, "#b3151b"); c.star(512, 285, 118, 82, 18, "#b3151b"); c.star(512, 285, 104, 74, 18, "#fff1c4"); c.fan([(535, 380), (455, 275), (508, 275), (485, 190), (572, 305), (520, 305)], "#b3151b")
    c.text("TORAXA", 512, 60, 62, "#ffffff", .035, fit=380); c.text("เครื่องดื่มชูกำลัง", 512, 466, 48, "#ffe9a0", .01, fit=360, font="NotoSansThai-VariableFont_wdth,wght.woff2"); c.text("150 ml", 705, 150, 26, "#7a0e12", .02)
    for x in (130, 894): c.text("TORAXA", x, 465, 34, "#ffffff", .03, fit=200)
    c.small_print(50, 390, 190, 20, "#7a5a10"); c.bars(815, 170, 160, 90, 8); c.small_print(815, 390, 160, 9, "#7a5a10", 4); return c
def coffee_art():
    c = Canvas(256, 512, "#5a2c14", "#2b1208"); c.oval(128, 150, 96, 96, "#d9a55c"); c.oval(128, 150, 84, 84, "#fbf0dc"); c.oval(128, 138, 56, 34, "#7c1d10"); c.oval(128, 156, 56, 20, "#fbf0dc"); c.oval(128, 156, 48, 15, "#4a2411"); [c.line([(104 + 24 * i, 180), (110 + 24 * i, 194), (104 + 24 * i, 208)], 4, "#a98a68") for i in range(3)]
    c.text("LARUNG", 128, 385, 44, "#ffffff", .035, fit=216); c.text("KOPI SUSU", 128, 330, 21, "#f3c97c", .02); c.rect(0, 440, 256, 456, "#d9a55c"); c.text("3 in 1", 128, 40, 24, "#f3c97c", .02); return c
def chili_art():
    c = Canvas(1024, 512, "#fbe9c6"); c.rect(0, 400, 1024, 512, "#c4211a"); c.rect(0, 0, 1024, 90, "#2e7d32"); c.oval(512, 205, 120, 100, "#f4b92a")
    for a, s in ((25, -1), (-15, 1), (70, 1)):
        q = math.radians(a); P_ = [(512 + s * 20 + math.cos(q) * t * 95 - math.sin(q) * 18 * math.sin(t * 2.6), 200 + math.sin(q) * t * 95 + 18 * math.cos(q) * math.sin(t * 2.6)) for t in np.linspace(-1, 1, 70)]; [c.oval(*p, 19 - 16 * i / 69, 19 - 16 * i / 69, "#d0261c") for i, p in enumerate(P_)]; c.line([P_[0], (P_[0][0] - 16, P_[0][1] + 18)], 8, "#2e7d32")
    c.text("GARUNGA", 512, 455, 58, "#ffffff", .035, fit=380); c.text("SAMBAL ASLI", 512, 350, 34, "#c4211a", .03); c.text("PEDAS MANIS", 512, 44, 32, "#ffffff", .02); c.small_print(60, 370, 210, 22, "#8a6a48"); c.bars(790, 180, 170, 90, 9); c.text("GARUNGA", 875, 455, 34, "#ffffff", .03); return c
def fish_art():
    c = Canvas(1024, 512, "#f4e3b4", "#e8c877"); c.rect(0, 470, 1024, 512, "#0f4c75"); c.rect(0, 0, 1024, 60, "#0f4c75"); c.oval(512, 235, 150, 92, "#0f4c75"); c.oval(512, 235, 140, 82, "#cfe6ee"); c.oval(500, 238, 78, 28, "#3f7e9e"); c.triangles([((566, 238), (612, 272), (612, 204)), ((480, 262), (520, 290), (530, 258))], "#3f7e9e"); c.oval(452, 245, 7, 7, "#ffffff"); c.oval(451, 245, 4, 4, "#10202a"); [c.line([(490 + 18 * i, 254), (484 + 18 * i, 238), (490 + 18 * i, 222)], 3, "#cfe6ee") for i in range(4)]
    c.text("VỊNH NGÀ", 512, 400, 60, "#a3151a", .02, "#fff7e0", .04, fit=340); c.text("NƯỚC MẮM", 512, 118, 40, "#0f4c75", .02, fit=240); c.text("40°N", 700, 118, 34, "#a3151a", .03); c.small_print(60, 420, 210, 26, "#8a6a30"); c.bars(790, 170, 170, 90, 10); return c
def milk_art():
    c = Canvas(1280, 384, "#2464a8", "#7fb8e0"); c.rect(0, 0, 1280, 70, "#e7b92f"); c.fan([(0, 60), (1280, 60), (1280, 110), (0, 110)], "#5fa544")
    for x in (0, 640, 1280): c.triangles([((x - 210, 110), (x - 60, 240), (x + 60, 110)), ((x - 20, 110), (x + 110, 215), (x + 230, 110))], "#3c7d8c"); c.oval(x, 190, 120, 90, "#ffffff"); c.oval(x, 190, 108, 79, "#2464a8"); c.oval(x, 200, 26, 42, "#ffffff"); c.triangles([((x - 24, 212), (x + 24, 212), (x, 256))], "#ffffff")
    for x in (0, 640, 1280): c.text("LEMBAYA", x, 325, 58, "#ffffff", .035, "#143c69", .05, fit=430); c.text("SUSU KENTAL MANIS", x, 35, 30, "#143c69", .02, fit=390)
    c.bars(905, 130, 110, 90, 12); c.small_print(270, 300, 110, 16, "#dcecf7"); return c
def water_art():
    c = Canvas(2048, 256, "#1d6fb8", "#0c4a87"); c.wave(60, 14, 256, "#7fd0f0"); c.wave(38, 14, 256, "#ffffff", 1); c.text("Tirtala", 1024, 162, 100, "#ffffff", .012, shear=.2, fit=520); c.text("AIR MINERAL", 1024, 84, 26, "#ffffff", .02); c.small_print(300, 215, 260, 11, "#a9d4ef"); c.bars(1560, 100, 180, 90, 14); return c
def gas_art():
    c = Canvas(2048, 160, "#6cb52d"); c.rect(800, 8, 1248, 152, "#f5f3ea"); c.text("BARANAGA", 1024, 112, 44, "#4b2e83", .035, fit=400); c.text("LPG 3 KG", 1024, 46, 48, "#c4211a", .03); return c
label("noodle_label", noodle_art, .28, True); label("cup_label", cup_art, .45, True); label("lid_label", lid_art, .4); label("tea_label", tea_art, .3, True); label("energy_label", energy_art, .4, True); label("coffee_label", coffee_art, .3, True); label("chili_label", chili_art, .4, True); label("fish_label", fish_art, .5, True); label("milk_label", milk_art, .35, True); label("water_label", water_art, .4, True); label("gas_label", gas_art, .45, True)

def noodle_pack(m):
    with m.at(z=.047): pillow(m, "noodle_label", .135, .094, .032)
def noodle_cup(m):
    wrap(m, "cup_label", [(.0345, .003), (.0475, .1)]); m.lathe("cap_white", [(.031, 0), (.0345, .003)], 32, 1); m.lathe("cap_white", [(.0475, .1), (.0498, .1012), (.0505, .1032), (.0495, .105), (.047, .1055)], 40); disc(m, "lid_label", .0478, .1054)
def tea_bottle(m):
    m.lathe("tea", [(.012, .004), (.024, 0), (.0305, .006), (.0305, .03), *[(r, .036 + i * .011 + d) for i in range(3) for r, d in ((.0305, 0), (.0288, .003), (.0288, .005), (.0305, .008))], (.0305, .072)], 36); wrap(m, "tea_label", [(.0309, .072), (.0309, .128)]); m.lathe("tea", [(.0305, .128), (.0305, .137), (.028, .15), (.021, .168), (.0145, .18), (.0125, .186), (.0125, .189)], 36); m.lathe("cap_white", [(.0125, .188), (.0165, .189), (.0165, .191), (.0125, .192)], 28, 1); m.lathe("cap_green", [(.0142, .193), (.0146, .194), (.0146, .207), (.0135, .2085)], 28); disc(m, "cap_green", .0136, .2084, 28)
def energy_bottle(m):
    m.lathe("amber_glass", [(.018, .002), (.022, 0), (.0255, .004), (.0255, .016)], 32); wrap(m, "energy_label", [(.0258, .016), (.0258, .08)]); m.lathe("amber_glass", [(.0255, .08), (.0255, .086), (.0235, .097), (.016, .108), (.0115, .114), (.0112, .121)], 32); m.lathe("cap_gold", [(.0128, .118), (.0132, .119), (.0132, .131), (.0122, .133)], 28); disc(m, "cap_gold", .0123, .1329, 28)
def coffee_sachet(m):
    with m.at(z=.055): pillow(m, "coffee_label", .036, .11, .01, ((0, 0, 1, 1), (0, 0, 1, 1)), .07, 10)
def chili_bottle(m):
    m.lathe("chili", [(.02, .003), (.026, 0), (.031, .005), (.031, .02)], 36); wrap(m, "chili_label", [(.0314, .02), (.0314, .098)]); m.lathe("chili", [(.031, .098), (.031, .106), (.029, .118), (.021, .138), (.015, .15), (.014, .156)], 36); m.lathe("cap_green", [(.0162, .153), (.0166, .154), (.0166, .172), (.0145, .174), (.008, .177), (.0055, .194), (.0035, .2), (.0005, .2)], 28)
def fish_bottle(m):
    m.lathe("fish_amber", [(.022, .004), (.028, 0), (.033, .006), (.033, .035)], 36); wrap(m, "fish_label", [(.0334, .035), (.0334, .125)]); m.lathe("fish_amber", [(.033, .125), (.033, .145), (.031, .162), (.021, .186), (.0145, .2), (.013, .228), (.014, .232), (.013, .236)], 36); m.lathe("cap_red", [(.0152, .23), (.0156, .231), (.0156, .254), (.0145, .256)], 28); disc(m, "cap_red", .0146, .2559, 28)
def milk_can(m):
    wrap(m, "milk_label", [(.0372, .004), (.0372, .076)]); [m.lathe("tin", L, 40, 0 if z else 1) for z, L in ((0, [(.036, 0), (.0384, .0005), (.0384, .003), (.0372, .0042)]), (1, [(.0372, .0758), (.0384, .077), (.0384, .0795), (.0365, .08), (.0355, .0775)]))]; disc(m, "tin", .0356, .0777); m.lathe("tin", [(.027, .0777), (.0275, .0786), (.028, .0777)], 36, 2)
def water_gallon(m):
    R = .135; m.lathe("water_blue", [(.05, .012), (.1, 0), (.128, .004), (R, .02), (R, .06), (.128, .066), (.128, .074), (R, .08), (R, .125), (.128, .131), (.128, .139), (R, .145), (R, .19)], 44); wrap(m, "water_label", [(R + .001, .19), (R + .001, .3)]); m.lathe("water_blue", [(R, .3), (R, .345), (.128, .37), (.1, .405), (.06, .432), (.034, .446), (.028, .455), (.028, .47)], 44); m.lathe("cap_white", [(.029, .462), (.0315, .464), (.0315, .488), (.029, .491)], 28); disc(m, "cap_white", .0292, .4908, 28)
def gas_cylinder(m):
    R = .13; m.lathe("gas_green", [(.095, .0), (.1, .003), (.1, .035), (.094, .04)], 40); m.lathe("gas_green", [(.0, .022), (.06, .026), (.1, .048), (.122, .075), (R, .1)], 44); wrap(m, "gas_label", [(R, .1), (R, .165)]); m.lathe("gas_green", [(R, .165), (.122, .192), (.1, .218), (.06, .24), (.0, .245)], 44); m.lathe("gas_green", [(R, .13), (R + .0025, .1315), (R, .133)], 44, 1); m.lathe("brass", [(.017, .24), (.017, .262), (.011, .264), (.011, .285), (0, .287)], 20); m.tube("brass", [(0, 0, .274), (0, -.026, .274)], .007, 12); m.tube("rubber_black", [(0, 0, .286), (0, 0, .297)], .015, 14)
    a = np.linspace(-.35, 2 * math.pi - 2.79, 26 >> m.level); Q = [(math.cos(t) * .078, math.sin(t) * .078) for t in a]; V = [(x, y, z) for z in (.225, .31) for x, y in Q]; k = len(Q); N = [(x / .078, y / .078, 0) for z in (0, 1) for x, y in Q]; F = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]; m.mesh("gas_green", V, F, [(v[0], v[2]) for v in V], 0, N, True); m.mesh("gas_green", np.array(V) * (.97, .97, 1), [f[::-1] for f in F], [(v[0], v[2]) for v in V], 0, -np.array(N), True); m.tube("gas_green", [(x * .985, y * .985, .31) for x, y in Q], .0045, 8, 0)
def light(m, make, level=2, **at):
    """A product in a cheaper version, for shelves."""
    old = m.level; m.level = min(3, old + level)
    with m.at(**at): make(m)
    m.level = old
