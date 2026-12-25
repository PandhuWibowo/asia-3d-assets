"""Dressed characters: traditional clothing of Indonesia, village clothes, and work uniforms.
source: Rocketbox body. face: head from assets/heads. paint: function in paint.py. wear: pieces from garments.py, as (function, settings).
Emblems, ranks, and name tags on the uniforms are invented; the people are fictional."""
MAN, TUNIC, SUIT, SHORT, LADY = "Male_Adult_08", "Male_Adult_15", "Business_Male_05", "Male_Adult_11", "Female_Adult_03"
GOLD, SILVER = "#d9a941", "#c9ccd4"
DRESSED = {
    # ---------- Traditional clothing ----------
    "melayu_man": dict(title="Malay man, teluk belanga and songket samping", region="Riau and the Malay coast", source=TUNIC, height=1.70, face="head_man_01", paint="tunic", colours=("#1c2740",),
        wear=[("skirt", dict(top=.605, hem=.30, cloth=("songket", dict(base="#232c44", gold=SILVER)), fold=1)), ("songkok", {})]),
    "batak_toba_man": dict(title="Batak Toba man, ulos and pointed cap", region="North Sumatra", source=SUIT, height=1.69, face="head_man_03", paint="suit", colours=("#17161a", "#17161a", "#e8e4da"),
        wear=[("skirt", dict(top=.60, hem=.25, cloth=("ulos_wrap", dict(base="#5a1018")))), ("drape", dict(side=1, cloth=("ulos", dict(base="#5a1018")))), ("belt", dict(at=.60, high=.05)), ("toba_cap", {})]),
    "batak_toba_woman": dict(title="Batak Toba woman, ulos and gold headband", region="North Sumatra", source=LADY, height=1.58, face="head_woman_01", paint="bodice", colours=("#141216",), neckline=.09, trim=GOLD,
        wear=[("skirt", dict(top=.615, hem=.04, cloth=("songket", dict(base="#a8431c")))), ("drape", dict(side=1, cloth=("ulos", dict(base="#1a1216", stripes=("#0e0c10", "#e9e1d0", "#a31d22"), gold=GOLD)))), ("belt", dict(at=.615, high=.045)), ("bun", {}), ("headband", {}), ("necklace", dict(rows=2)), ("bracelets", {})]),
    "simalungun_man": dict(title="Simalungun man, gotong cap and hiou cloth", region="North Sumatra", source=SUIT, height=1.71, face="head_man_01", paint="suit", colours=("#1d1a1c", "#1d1a1c", "#e8e4da"), tie="#7a1420",
        wear=[("skirt", dict(top=.60, hem=.27, cloth=("ulos_wrap", dict(base="#1f2f4a", stripes=("#10131c", "#d8d2c0", "#8a5a2a"))))), ("drape", dict(side=1, cloth=("ulos", dict(base="#3a2410", stripes=("#140e0c", "#c9a24a", "#7a1c1c"), gold=GOLD)))), ("gotong", {})]),
    "simalungun_woman": dict(title="Simalungun woman, kebaya and folded bulang", region="North Sumatra", source=LADY, height=1.57, face="head_woman_02", paint="bodice", colours=("#e6d8bc",), lace="#c9b283", neckline=.11, trim="#c9a86a",
        wear=[("skirt", dict(top=.615, hem=.04, cloth=("songket", dict(base="#6a1218")))), ("drape", dict(side=1, cloth=("ulos", dict(base="#7a1218", stripes=("#2a0c10", "#d9b04a", "#a8202a"), gold=GOLD)))), ("bun", dict(size=.6)), ("bulang", {}), ("necklace", dict(rows=1))]),
    "minang_man": dict(title="Minangkabau groom, embroidered jacket and saluak", region="West Sumatra", source=TUNIC, height=1.70, face="head_man_01", paint="embroidered", colours=("#141318",),
        wear=[("skirt", dict(top=.60, hem=.33, cloth=("songket", dict(base="#7a1420")), fold=1)), ("belt", dict(at=.60, high=.05)), ("keris", {}), ("saluak", {})]),
    "minang_woman": dict(title="Minangkabau bride, suntiang crown", region="West Sumatra", source=LADY, height=1.58, face="head_woman_02", paint="bodice", colours=("#7a1420",), lace=GOLD, gold_lace=True, neckline=.06, trim=GOLD,
        wear=[("skirt", dict(top=.615, hem=.04, cloth=("songket", dict(base="#7a1420")))), ("belt", dict(at=.615, high=.045)), ("bun", dict(size=.8)), ("suntiang", {}), ("necklace", dict(rows=4)), ("bracelets", dict(rows=3))]),
    "javanese_man": dict(title="Javanese man, black jacket, parang batik, and blangkon", region="Yogyakarta", source=TUNIC, height=1.68, face="head_man_04", paint="tunic", colours=("#17161a", "#3a2a1e"),
        wear=[("skirt", dict(top=.575, hem=.045, cloth=("batik_parang", {}), fold=1, pleats=1)), ("belt", dict(at=.59, high=.075, cloth=("gold_bands", dict(base="#3a5a3a")))), ("keris", dict(back=1)), ("blangkon", {})]),
    "javanese_woman": dict(title="Javanese woman, kutubaru kebaya and batik", region="Central Java and Yogyakarta", source=LADY, height=1.56, face="head_woman_03", paint="bodice", colours=("#2c5a44",), lace="#6f9a6a", neckline=.15, trim="#c9a86a", panel="#2c5a44",
        wear=[("skirt", dict(top=.615, hem=.04, cloth=("batik_parang", {}), fold=1, pleats=1)), ("bun", dict(size=1.15, pin=1)), ("necklace", dict(rows=1))]),
    "balinese_man": dict(title="Balinese man, udeng and poleng cloth", region="Bali", source=MAN, height=1.70, face="head_man_01", paint="tunic", colours=("#e9e6de", "#4a1812"), waist=.60,
        wear=[("skirt", dict(top=.59, hem=.06, cloth=("batik_kawung", dict(base="#5a1c14", light="#d9a941", dot="#a8431c")), fold=1)), ("skirt", dict(top=.60, hem=.27, cloth=("poleng", {}), out=.019, fold=1)), ("belt", dict(at=.60, high=.04, cloth=("gold_bands", dict(base="#c8902a")))), ("udeng", {})]),
    "balinese_woman": dict(title="Balinese woman, gold flower crown", region="Bali", source=LADY, height=1.58, face="head_woman_01", paint="bodice", colours=("#e8c23a",), lace="#f3e2a0", neckline=.13, trim=GOLD,
        wear=[("skirt", dict(top=.60, hem=.04, cloth=("songket", dict(base="#5a1f6a")), fold=1)), ("belt", dict(at=.615, high=.09, cloth=("gold_bands", dict(base="#a81c3a")))), ("bun", dict(size=.9)), ("payas", {}), ("necklace", dict(rows=1)), ("bracelets", dict(rows=2))]),
    # ---------- Village clothes ----------
    "villager_man": dict(title="Village man, lurik shirt and checked sarong", region="Java", source=TUNIC, height=1.65, face="head_man_04", paint="tunic", colours=("#26303a",), lurik=("#26303a", [(0, .3, "#b9a27a"), (.4, .08, "#7a2a22")]),
        wear=[("skirt", dict(top=.56, hem=.075, cloth=("checks", dict(base="#5a1f28", colours=[(0, .3, "#1c1c22"), (.5, .08, "#e8dcc0"), (.3, .04, "#d8a838")])), fold=1)), ("songkok", {})]),
    "villager_woman": dict(title="Village woman, plain kebaya and carrying cloth", region="Java", source=LADY, height=1.55, face="head_woman_04", paint="bodice", colours=("#23263a",), neckline=.12, trim="#3a3f58",
        wear=[("skirt", dict(top=.615, hem=.09, cloth=("batik_kawung", {}), fold=1)), ("drape", dict(side=1, front=.60, back=.66, cloth=("checks", dict(base="#b8566a", colours=[(0, .4, "#e9e4da"), (.5, .15, "#2c3f6a")]), ), fringe=0)), ("bun", dict(size=.9, grey=1))]),
    # ---------- Work uniforms ----------
    "civil_servant_man": dict(title="Civil servant, khaki office uniform", source=SHORT, height=1.69, face="head_man_01", hair="hair_side_swept", paint="shirt", colours=("#a8895a", "#a8895a"), sleeve="short", name_tag=1, badges=("#d9b04a", "#2a4a7a"), button="#7a6038",
        wear=[("belt", dict(at=.60, high=.034, plain="#17161a")), ("epaulettes", dict(colour="#a08250")), ("id_card", {}), ("pin", dict(side=1))]),
    "civil_servant_woman": dict(title="Civil servant with hijab, khaki office uniform", source="Female_Adult_06", height=1.58, skin="#b98560", fabric="#c08a2a", hijab=1, paint="hijab_uniform", colours=("#a8895a", "#a8895a"), badges=("#d9b04a", "#2a4a7a"), wear=[]),
    "soldier": dict(title="Soldier, camouflage field uniform", source=MAN, height=1.72, face="head_man_03", paint="camouflage", colours=("#6b6a45", "#3a4428", "#4a3524", "#b3a67c"), waist=.59,
        wear=[("belt", dict(at=.60, high=.05, plain="#3a3f28", buckle="#22241a")), ("beret", dict(colour="#24402c"))]),
    "police_officer": dict(title="Police officer, daily service uniform", source=SHORT, height=1.71, face="head_man_01", paint="shirt", colours=("#9a8d78", "#43301f"), sleeve="short", name_tag=1, badges=("#d9b04a", "#4a1a1c"), button="#cfc6b0",
        wear=[("belt", dict(at=.60, high=.045, plain="#17161a", buckle=GOLD)), ("epaulettes", dict(colour="#2a1f16", bars=2)), ("pin", dict(side=1)), ("peaked_cap", dict(crown="#43301f", band="#6a1a1e"))]),
    "tax_officer": dict(title="Tax officer, navy shirt and staff card", source=MAN, height=1.70, face="head_man_02", hair="hair_textured_fringe", paint="shirt", colours=("#1f2f52", "#a79a82"), name_tag=1, pocket=False, button="#e8e4da",
        wear=[("belt", dict(at=.60, high=.034, plain="#3a2418")), ("id_card", dict(strap="#d8a420"))]),
    "doctor": dict(title="Doctor, white coat and stethoscope", source="Female_Adult_09", height=1.61, face="head_woman_01", hair="hair_ponytail", paint="white_coat", colours=("#eeefee", "#22314a", "#7fb0b8"), wear=[("stethoscope", {})]),
    "pilot": dict(title="Airline pilot, navy uniform and cap", source=SUIT, height=1.75, face="head_man_01", paint="suit", colours=("#161c2e", "#161c2e", "#f0f0ee"), tie="#111216", stripes=4,
        wear=[("pin", dict(side=1, wings=1)), ("peaked_cap", dict(crown="#161c2e", band="#0e1018", wings=1))]),
}
