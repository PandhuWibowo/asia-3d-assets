"""Becak, the Javanese cycle rickshaw: the passengers sit in front, the driver pedals behind."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from bus import *
clear_scene()
PLAIN.update(becak_paint=("#1f7a70", 0, .3, dict(coat=1)), becak_trim=("#e0a92c", 0, .35, {}), becak_seat=("#a3281e", 0, .5, {}), becak_hood=("#d8902a", 0, .75, {}), tube_black=("#17191c", .2, .35, {}))
def art():
    c = Canvas(768, 384, "#1f7a70"); c.rect(16, 16, 752, 368, "#f0e3c0"); c.rect(24, 24, 744, 360, "#1f7a70"); c.fan([(24, 24), (744, 24), (744, 110), (24, 110)], "#2f8f4a"); c.oval(384, 250, 70, 70, "#f2b632"); [c.fan([(x, 110), (x + w, 110), (x + w / 2, 110 + h)], k) for x, w, h, k in ((60, 300, 170, "#2c5f8c"), (400, 330, 190, "#2c5f8c"), (270, 240, 120, "#3d7aa8"))]; c.text("SUMBER REJEKI", 384, 62, 44, "#f6ecd0", .03, fit=620); return c
label("becak_panel", art, .3)
class Trike: R = .33; scale = 1.0; coach = False; width = 1.0; axles = (0, 0)
def wheel(m):
    """Spoked wheel around the origin, outside facing +x."""
    R = Trike.R; t = np.linspace(0, 2 * np.pi, (49, 29, 15)[m.level])
    with m.at(roll=90): m.tube("tyre", [((R - .018) * math.cos(a), (R - .018) * math.sin(a), 0) for a in t], .019, 10, caps=False); m.tube("chrome_leg", [((R - .042) * math.cos(a), (R - .042) * math.sin(a), 0) for a in t], .011, 6, caps=False); m.lathe("chrome_leg", [(0, -.045), (.022, -.044), (.018, -.01), (.018, .01), (.022, .044), (0, .045)], 14)
    n = (28, 14, 8)[m.level]
    with m.at(roll=90): [m.tube("aluminium", [(.02 * math.cos(a), .02 * math.sin(a), .03 * (-1) ** i), ((R - .04) * math.cos(a + .25 * (-1) ** (i // 2)), (R - .04) * math.sin(a + .25 * (-1) ** (i // 2)), 0)], .0016 if m.level == 0 else .003, 4) for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False))]
def body(m):
    R = Trike.R; T = lambda pts, r=.016, mat="tube_black", d=0: m.tube(mat, pts, r, 10, d)
    side = [(-.62, .22), (-.98, .30), (-1.12, .52), (-1.02, .60), (-.62, .74), (-.40, 1.02), (-.32, 1.02), (-.32, .30)]  # outline of the side panel in (y, z)
    for s in (-1, 1):
        x = s * .47; V = [(x, y, z) for y, z in side]; W = [(x - s * .022, y, z) for y, z in side]
        m.mesh("becak_panel", (V if s < 0 else V[::-1])[::-1], [range(len(V))], [((1 - (p[1] + 1.12) / .8) if s < 0 else (p[1] + 1.12) / .8, (p[2] - .22) / .8) for p in (V if s < 0 else V[::-1])[::-1]]); m.mesh("becak_paint", (W if s < 0 else W[::-1]), [range(len(W))], [(p[1], p[2]) for p in (W if s < 0 else W[::-1])]); T([(x - s * .011, y, z) for y, z in side + side[:1]], .016, "becak_trim"); T([(x, -.62, .33), (x + s * .12, -.62, .33)], .014)
        T([(s * .59, -.62 - .42 * math.cos(a), .33 + .42 * math.sin(a)) for a in np.linspace(.35, 2.8, 12)], .008, "becak_trim", 1); m.box("becak_paint", (s * .59, -.62, .755), (.13, .52, .012), 0)
    m.box("becak_paint", (0, -.62, .30), (.92, .66, .025)); rbox(m, "becak_seat", (0, -.55, .56), (.90, .46, .11), .035); m.box("becak_paint", (0, -.55, .42), (.90, .44, .18)); rbox(m, "becak_seat", (0, -.345, .80), (.90, .07, .44), .03); m.box("becak_paint", (0, -.30, .66), (.94, .02, .74)); rbox(m, "becak_paint", (0, -1.09, .40), (.92, .03, .20), .01); T([(-.47, -1.12, .54), (.47, -1.12, .54)], .016, "becak_trim")
    P2 = [(-.98, 1.36), (-.90, 1.50), (-.66, 1.60), (-.40, 1.58), (-.24, 1.46)]; f = lambda u, v: (.52 * (1 - 2 * u), np.interp(v, np.linspace(0, 1, 5), [p[0] for p in P2]), np.interp(v, np.linspace(0, 1, 5), [p[1] for p in P2]) + .03 * np.sin(np.pi * np.clip(u, 0, 1)))
    sheet(m, "becak_hood", f, 8, 12, .006); [T([(s * .52, y, z) for y, z in P2], .010, "tube_black") for s in (-1, 1)]; [T([(s * .47, -.32, 1.0), (s * .52, y, z)], .009, "chrome_leg") for s in (-1, 1) for y, z in (P2[0], P2[2], P2[4])]
    # rear frame, pedals, and saddle
    T([(0, -.30, .42), (0, .12, .40), (0, .30, .33)], .021); T([(0, -.30, .92), (0, .20, .74), (0, .34, .40)], .018); T([(0, .12, .38), (0, .30, 1.0)], .017)
    for s in (-1, 1): T([(s * .05, .33, .38), (s * .05, 1.02, .33)], .011); T([(s * .02, .26, .84), (s * .05, 1.02, .33)], .010)
    for i, z in ((1, 0),): T([(-.38, -.27, .98), (.38, -.27, .98)], .013, "chrome_leg"); [rbox(m, "plastic_black", (s * .42, -.27, .98), (.12, .032, .032), .014) for s in (-1, 1)]
    def saddle(p): q = p.copy(); w = np.clip((p[:, 1] + .14) / .28, 0, 1); q[:, 0] *= .35 + .75 * w; return q
    rbox(m, "plastic_black", (0, .30, 1.04), (.19, .28, .065), .028, sub=4, warp=saddle)
    with m.at(-.075, .12, .37, roll=90): m.lathe("chrome_leg", [(.0, -.004), (.095, -.004), (.095, .004), (0, .004)], 32)
    for s in (-1, 1): T([(s * .09, .12, .37), (s * .10, .12 + s * .11, .37 - s * .13)], .010, "chrome_leg"); rbox(m, "plastic_black", (s * .15, .12 + s * .11, .37 - s * .13), (.10, .07, .022), .006)
    [T([(-.075, .12, .37 + e * .093), (-.075, 1.02, .33 + e * .035)], .005, "tube_black", 1) for e in (-1, 1)]; T([(0, 1.02 - .37 * math.cos(a), .33 + .37 * math.sin(a)) for a in np.linspace(.2, 2.9, 14)], .012, "becak_trim"); T([(-.10, 1.02, .33), (.10, 1.02, .33)], .010, "chrome_leg")
    with m.at(.30, -.29, 1.02): m.lathe("chrome_leg", [(.0, 0), (.028, 0), (.028, .012), (.014, .026), (0, .028)], 16, 1)
b = Trike(); b.body = body; b.cabin = lambda m: None; b.wheel = lambda m, dual=False: wheel(m); b.wheel_places = (("wheel_left_front", (.545, -.62, .33)), ("wheel_right_front", (-.545, -.62, .33)), ("wheel_rear", (0, 1.02, .33)))
export_bus("becak", b, lambda m: None, dict(title="Becak", category="vehicles", style="Javanese cycle rickshaw"), ((40, 12), (-140, 14), (0, 8), (90, 6)))
