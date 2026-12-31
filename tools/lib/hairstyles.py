"""The eleven hairstyles: who wears them, how they grow, and their title. The same cuts as the normal hairstyles in tools/heads/hair.py."""
from strands import Style
LONG = dict(edge=260, rows=22, wisps=3300, loose=4200, wide=.0050)
STYLES = {
    "hair_curtain": ("m", Style(comb="part", part=.0, top=[(0, 0), (60, 8), (75, 34), (180, 44)], cut=[(0, .016), (40, .008), (75, -.004), (110, .0), (180, -.012)], length=.19, lift=.62, volume=.017, gravity=.34, clump=.5, lock=.30, layered=.034, tip=.4), "Centre-part curtain hair"),
    "hair_textured_fringe": ("m", Style(comb="crown", top=[(0, 0), (55, 6), (75, 30), (120, 32), (180, 40)], cut=[(0, .030), (40, .026), (75, .012), (110, .012), (180, -.012)], length=.15, lift=.34, volume=.019, gravity=.26, clump=.8, lock=.55, messy=.18, jitter=.008, layered=.02, blend=3., tip=.35), "Textured fringe with tapered sides"),
    "hair_side_swept": ("m", Style(comb="swept", part=-.036, top=[(0, 0), (50, 4), (75, 36), (180, 46)], cut=[(0, .034), (45, .026), (80, .022), (115, .014), (180, -.004)], length=.125, lift=.62, volume=.025, gravity=.15, clump=.55, lock=.35, messy=.07, layered=.03, tip=.4), "Side-swept undercut"),
    "hair_brush_up": ("m", Style(comb="up", top=[(0, -1), (50, 4), (75, 24), (180, 34)], cut=None, length=.030, lift=.66, volume=.002, gravity=.0, clump=.35, lock=.30, messy=.12, jitter=.0, grade=.38, blend=5., rows=8, steps=20, wide=.0030, wisps=6000, loose=15000, tip=.4), "Short brush-up with a fade"),
    "hair_curly_fringe": ("m", Style(comb="crown", top=[(0, 0), (55, 4), (75, 26), (120, 28), (180, 32)], cut=[(0, .022), (40, .018), (75, .006), (110, .006), (180, -.02)], length=.15, lift=.42, volume=.028, gravity=.22, clump=.85, lock=.68, messy=.16, jitter=.012, curl=(.0062, 21), blend=3., rows=26, wisps=2600, loose=4200), "Curly fringe"),
    "hair_bowl": ("m", Style(comb="crown", top=[(0, 0), (60, 2), (75, 22), (120, 22), (180, 24)], cut=[(0, .031), (45, .030), (80, .020), (110, .010), (180, -.012)], length=.18, lift=.22, volume=.015, gravity=.40, clump=.30, jitter=.0025), "Bowl cut"),
    "hair_long_straight": ("f", Style(comb="part", part=.0, cut=[(0, -.30), (180, -.33)], length=.52, lift=.36, volume=.014, gravity=.50, clump=.35, lock=.15, jitter=.010, layered=.05, **LONG), "Long straight, centre part"),
    "hair_long_bangs": ("f", Style(comb="part", part=.0, cut=[(0, -.28), (180, -.31)], length=.50, lift=.34, volume=.014, gravity=.50, clump=.35, lock=.15, jitter=.010, layered=.04, bangs=(44, .026), **LONG), "Long straight with bangs"),
    "hair_bob": ("f", Style(comb="part", part=-.026, cut=[(0, -.092), (90, -.092), (180, -.080)], length=.30, lift=.40, volume=.020, gravity=.46, clump=.32, jitter=.003, tuck=.35, edge=160, rows=18, wide=.0048, wisps=3300, loose=5400), "Chin-length bob, side part"),
    "hair_ponytail": ("f", Style(comb="tie", tie=(0, .178, .028), cut=None, length=.30, lift=.10, volume=.005, gravity=.0, clump=.25, edge=420, tail=(1500, .30), wisps=2600, loose=4200), "Ponytail"),
    "hair_wavy_long": ("f", Style(comb="part", part=-.022, cut=[(0, -.24), (180, -.28)], length=.50, lift=.44, volume=.022, gravity=.42, clump=.6, lock=.35, messy=.08, jitter=.025, layered=.05, curl=(.0075, 6.), edge=260, rows=34, wide=.0056, wisps=2400, loose=2600), "Long loose waves, side part"),
}
# Cuts that only the characters wear so far.
NEAT = dict(cut=None, gravity=.10, blend=2.4, rows=10, steps=22, jitter=.0, tip=.4)
STYLES_OF_PEOPLE = {
    "side_part": ("m", Style(comb="neat", part=-.034, top=[(0, 0), (52, 1), (72, 12), (100, 20), (180, 24)], length=.062, lift=.58, volume=.013, clump=.46, lock=.34, messy=.10, grade=.10, ramp=(0, 84), short=.012, wide=.0032, wisps=4600, loose=9000, **{**NEAT, "blend": 7.}), "Short side parting with tapered sides"),
    "tied_back": ("f", Style(comb="tie", tie=(0, .178, .020), cut=None, length=.30, lift=.13, volume=.007, gravity=.0, clump=.10, edge=1500, tail=(2300, .27), wide=.0027, wisps=5200, loose=9000, blend=2.6, messy=.05), "Tied back, soft at the hairline"),
    "low_bun": ("f", Style(comb="tie", tie=(0, .172, -.004), cut=None, length=.30, lift=.13, volume=.007, gravity=.0, clump=.10, edge=1500, bun=(.040, .030, 2600, 2.6), wide=.0027, wisps=5200, loose=9000, blend=2.6, messy=.05), "Low bun, soft at the hairline"),
}
