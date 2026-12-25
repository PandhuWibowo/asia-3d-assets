"""Shops and stands of invented brands."""
from products import *
PLAIN.update(kilato_teal=("#00786c", 0, .4, {}), kilato_coral=("#ff6a48", 0, .4, {}), shop_glass=("#cfe4e6", 0, .04, dict(alpha=.22)), shop_wall=("#efece2", 0, .7, {}), shop_floor=("#d9d6cd", 0, .3, {}), light_panel=("#fff7e6", 0, .4, dict(glow=2.2)), violet=("#4b2e83", 0, .4, {}), amber=("#ffb000", 0, .4, {}), terracotta=("#b5522d", 0, .6, {}), cream=("#f3e7cf", 0, .6, {}),
    pink=("#f29bb5", 0, .45, {}), lavender=("#8d74c9", 0, .45, {}), shelf_white=("#e6e6e2", .1, .45, {}), menu_black=("#22201e", 0, .7, {}), coffee_dark=("#3a1e10", 0, .3, {}), milk_tea=("#c99a6b", 0, .2, {}), pearl=("#23120c", 0, .2, {}), stone=("#8b877e", 0, .9, {}))
def kilato_sign():
    c = Canvas(2048, 256, "#00786c"); c.rect(0, 0, 2048, 36, "#ff6a48"); c.oval(560, 146, 78, 78, "#ff6a48"); c.fan([(585, 215), (518, 138), (560, 138), (538, 78), (606, 158), (562, 158)], "#ffffff"); c.text("KILATO", 960, 146, 120, "#ffffff", .035, shear=.12, fit=600); c.text("24", 1400, 146, 120, "#ffd9a0", .035); c.text("JAM", 1540, 118, 44, "#ffffff", .03); return c
def kilato_pole():
    c = Canvas(384, 512, "#00786c"); c.rect(0, 0, 384, 60, "#ff6a48"); c.oval(192, 350, 110, 110, "#ff6a48"); c.fan([(228, 445), (132, 338), (192, 338), (160, 255), (258, 366), (196, 366)], "#ffffff"); c.text("KILATO", 192, 185, 58, "#ffffff", .035, shear=.12, fit=320); c.text("BUKA 24 JAM", 192, 108, 28, "#ffd9a0", .02); return c
def poster(kind):
    def draw():
        c = Canvas(256, 384, *(("#ff6a48", "#ffb14a"), ("#00786c", "#25a38f"), ("#ffd45a", "#ff9a3c"))[kind]); c.star(128, 215, 95, 72, 16, "#ffffff"); c.text(("HEMAT", "BARU", "PROMO")[kind], 128, 335, 48, "#ffffff", .035, "#7c2a14", .04, fit=220); c.text(("2+1", "KOPI", "50%")[kind], 128, 215, 52, "#c4211a", .035, fit=120); c.small_print(50, 85, 160, 5, "#ffffff", kind); return c
    return draw
def baranaga_sign():
    c = Canvas(2048, 200, "#4b2e83"); c.rect(0, 0, 2048, 30, "#ffb000"); c.oval(560, 114, 62, 62, "#ffb000"); c.fan([(560, 168), (522, 108), (536, 76), (560, 64), (584, 76), (598, 108)], "#4b2e83"); c.oval(560, 92, 16, 20, "#ffb000"); c.text("BARANAGA", 1060, 114, 92, "#ffffff", .035, fit=800); return c
def baranaga_totem():
    c = Canvas(384, 1024, "#4b2e83"); c.rect(0, 0, 384, 40, "#ffb000"); c.oval(192, 860, 105, 105, "#ffb000"); c.fan([(192, 950), (128, 850), (150, 795), (192, 775), (234, 795), (256, 850)], "#4b2e83"); c.oval(192, 825, 28, 34, "#ffb000"); c.text("BARANAGA", 192, 700, 50, "#ffffff", .035, fit=340)
    for i, (n, p, k) in enumerate((("BIRU 90", "10.000", "#2b6cb8"), ("HIJAU 92", "12.500", "#2f8f3e"), ("MERAH 95", "13.900", "#c4211a"), ("SOLAR", "11.200", "#3c3c3c"))): y = 560 - i * 135; c.rect(24, y - 50, 360, y + 55, "#f5f3ea"); c.rect(24, y - 50, 150, y + 55, k); c.text(n, 87, y, 24, "#ffffff", .02, fit=112); c.text(p, 256, y, 44, "#1b1b1b", .03, fit=190)
    return c
def pump_face():
    c = Canvas(384, 640, "#f5f3ea"); c.rect(0, 540, 384, 640, "#4b2e83"); c.text("BARANAGA", 192, 590, 40, "#ffffff", .03, fit=320); c.rect(40, 330, 344, 510, "#1d2a22"); [c.text(t, 230, y, 38, "#a7e07c", .01, font="DejaVuSansMono.woff2") for t, y in (("50.000", 465), ("4.000", 415), ("12.500", 365))]; [c.text(t, 82, y, 15, "#a7e07c", .01) for t, y in (("RUPIAH", 465), ("LITER", 415), ("HARGA/L", 365))]
    for i, k in enumerate(("#2b6cb8", "#2f8f3e", "#c4211a")): c.rect(40 + i * 104, 210, 136 + i * 104, 300, k); c.text(("90", "92", "95")[i], 88 + i * 104, 255, 44, "#ffffff", .03)
    c.rect(0, 0, 384, 60, "#ffb000"); c.small_print(60, 170, 260, 6, "#8b8577"); return c
def larung_sign():
    c = Canvas(1536, 256, "#b5522d"); c.oval(330, 128, 92, 92, "#f3e7cf"); c.oval(330, 128, 44, 64, "#3a1e10", 25); c.line([(330 + 9 * math.sin(t * 3) + 26 * -t, 128 + 60 * t) for t in np.linspace(-1, 1, 24)], 7, "#f3e7cf"); c.text("KOPI LARUNG", 870, 128, 100, "#f3e7cf", .02, fit=820); return c
def menu(title, items, back, ink, accent):
    def draw():
        c = Canvas(512, 640, back); c.text(title, 256, 570, 48, accent, .02, fit=400); c.rect(40, 520, 472, 525, accent)
        for i, (n, p) in enumerate(items): y = 465 - i * 62; c.text(n, 170, y, 25, ink, .008, fit=min(260, len(n) * 21)); c.text(p, 430, y, 25, accent, .01)
        return c
    return draw
def boboru_sign():
    c = Canvas(1536, 256, "#8d74c9"); [c.oval(x, y, r, r, "#a78fdd") for x, y, r in ((120, 60, 50), (1400, 190, 70), (260, 210, 30), (1250, 40, 34))]; c.text("BOBORU", 768, 145, 130, "#ffffff", .05, "#4d3591", .05, fit=760); c.text("ชานมไข่มุก", 768, 38, 36, "#ffe3ec", .008, font="NotoSansThai-VariableFont_wdth,wght.woff2"); return c
def cup_print():
    c = Canvas(1024, 256, "#c99a6b", "#b07f52"); r = np.random.default_rng(3); [c.oval(x, y, 15, 15, "#23120c") for x in range(16, 1024, 32) for y in (16, 44, 72) for _ in (0,) if r.random() < .85]; c.oval(512, 165, 84, 62, "#ffffff"); c.text("BOBORU", 512, 165, 32, "#8d74c9", .04, fit=130); return c
for n, d in dict(kilato_sign=kilato_sign, baranaga_sign=baranaga_sign, larung_sign=larung_sign, boboru_sign=boboru_sign).items(): label(n, d, .4, True)
for n, d in dict(kilato_pole=kilato_pole, poster_a=poster(0), poster_b=poster(1), poster_c=poster(2), baranaga_totem=baranaga_totem, pump_face=pump_face, cup_print=cup_print,
    larung_menu=menu("MENU", (("Kopi Tubruk", "12"), ("Kopi Susu", "18"), ("Es Kopi Aren", "20"), ("Teh Tarik", "15"), ("Cokelat", "18"), ("Roti Bakar", "16"), ("Pisang Goreng", "14")), "#22201e", "#f3e7cf", "#e08a4f"),
    boboru_menu=menu("MENU", (("Thai Tea", "45"), ("Taro", "50"), ("Matcha", "55"), ("Brown Sugar", "60"), ("Mango", "55"), ("Lychee", "50"), ("Extra Boba", "10")), "#fff4f7", "#4d3591", "#e0567f")).items(): label(n, d, .45)
def sign(m, mat, x, z, w, h, body, y=0, depth=.12, back=False):
    m.box(body, (x, y + depth / 2, z), (w, depth, h)); board(m, mat, x, z, w - .02, h - .02, y - .004)
    if back:
        with m.at(x, y + depth, 0, turn=180): board(m, mat, 0, z, w - .02, h - .02, -.004)
def shelf(m, w=1.2, level=2):
    """Stocked shelf; the products face -y."""
    H = 1.6; m.box("shelf_white", (0, .2, H / 2), (w, .03, H)); [m.box("shelf_white", (s * w / 2, .02, H / 2), (.03, .38, H)) for s in (-1, 1)]; R = m.rng; plain = m.level + level > 3 or m.level == 2; rows = ((gallon_row, .08), (chili_bottle, .48), (milk_can, .8), (noodle_pack, 1.05), (tea_bottle, 1.3))
    for i, (make, z) in enumerate(rows):
        m.box("shelf_white", (0, .01, z - .012), (w - .02, .36, .024)); m.box("kilato_coral", (0, -.175, z - .012), (w - .02, .01, .035), 1)
        if make is gallon_row: [light(m, water_gallon if k % 2 else gas_cylinder, level, x=(k - 1.5) * .29, y=0, z=z) for k in range(4)] if not plain else None; continue
        step = {chili_bottle: .072, milk_can: .082, noodle_pack: .15, tea_bottle: .07}[make]; n = int((w - .08) / step); kinds = {chili_bottle: (chili_bottle, fish_bottle), milk_can: (milk_can, noodle_cup), noodle_pack: (noodle_pack, noodle_pack), tea_bottle: (tea_bottle, energy_bottle)}[make]
        if plain: m.box(("cap_red", "gas_green", "amber", "tea")[i - 1], (0, -.05, z + .07), (w - .1, .1, .13)); continue
        for k in range(n): light(m, kinds[0] if k < n * .6 else kinds[1], level, x=(k - (n - 1) / 2) * step, y=-.11 + R.uniform(-.006, .006), z=z, turn=R.uniform(-8, 8))
def gallon_row(): pass
