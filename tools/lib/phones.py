"""Phones, a drinking glass, and other small things. Metres; the front faces -Y."""
from interior import *
def outline(w, h, r, n):
    """Rounded rectangle in the xz plane, counter-clockwise seen from the front."""
    P_ = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for a in np.radians(a0 + np.linspace(0, 90, n + 1)): P_.append((cx + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a)))
    return np.array(P_)
def slab(m, w, h, t, r, edge, z, frame, front, back, detail=0):
    """Flat body with rounded corners and edges; front and back are picture or plain materials."""
    n = m.pick2(10, 5, 2); e = m.pick2(6, 3, 1); O = outline(w, h, r, n); k = len(O); V, NO, UV, F = [], [], [], []
    A = np.linspace(0, math.pi / 2, e + 1); prof = [(edge * (1 - math.sin(a)), -t / 2 + edge * (1 - math.cos(a)), math.sin(a), -math.cos(a)) for a in A] + [(edge * (1 - math.sin(a)), t / 2 - edge * (1 - math.cos(a)), math.sin(a), math.cos(a)) for a in A[::-1]]
    for inset, y, nr, ny in prof: V += [(x - nx * inset, y, z + zz - nz * inset) for x, zz, nx, nz in O]; NO += [(nx * nr, ny, nz * nr) for _, _, nx, nz in O]; UV += [(i / k, y) for i in range(k)]
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(k)]; m.mesh(frame, V, [f[::-1] for f in F], UV, detail, NO, True)
    for mat, y, s in ((front, -t / 2, 1), (back, t / 2, -1)):
        Q = [(x - nx * edge, y, z + zz - nz * edge) for x, zz, nx, nz in O]; W, H = w - 2 * edge, h - 2 * edge; m.mesh(mat, Q[::s], [range(k)], [((.5 + s * q[0] / W), .5 + (q[2] - z) / H) for q in Q[::s]], detail)
Model.pick2 = lambda self, *q: q[min(self.level, len(q) - 1)]
def home_art():
    c = Canvas(540, 1160, "#0d3b4f", "#e08a52"); [c.wave(y, a, l, k, s) for y, a, l, k, s in ((520, 38, 460, "#2d6a72", .3), (420, 30, 380, "#1f5560", 2), (300, 34, 520, "#154350", 4), (180, 20, 300, "#0e313c", 1))]; c.oval(390, 640, 52, 52, "#f6d9a0")
    c.text("09.41", 270, 1000, 82, "#ffffff", .0); c.text("Jumat, 25 Desember", 270, 925, 24, "#ffffff", 0); c.text("09.41", 74, 1126, 19, "#ffffff"); c.rect(436, 1118, 476, 1136, "#ffffff"); [c.rect(396 + i * 8, 1118, 401 + i * 8, 1123 + i * 4, "#ffffff") for i in range(4)]
    K = ("#2f9e6b", "#2d6fc4", "#d9543d", "#e8b23a", "#7a57b8", "#17a2a8", "#e27d9b", "#56606b")
    for i in range(12):
        x, y = 90 + i % 4 * 120, 470 - i // 4 * 128; k = K[(i * 3 + i // 4) % 8]; r = 20; c.rect(x - 38 + r, y - 38, x + 38 - r, y + 38, k); c.rect(x - 38, y - 38 + r, x + 38, y + 38 - r, k); [c.oval(x + a * (38 - r), y + b * (38 - r), r, r, k) for a in (-1, 1) for b in (-1, 1)]
        [lambda: c.oval(x, y, 17, 17, "#ffffff"), lambda: c.rect(x - 17, y - 11, x + 17, y + 13, "#ffffff"), lambda: c.star(x, y, 21, 9, 5, "#ffffff"), lambda: c.fan([(x - 11, y - 17), (x + 19, y), (x - 11, y + 17)], "#ffffff"), lambda: c.line([(x - 15, y - 9), (x - 4, y + 5), (x + 4, y - 4), (x + 16, y + 12)], 6, "#ffffff")][i % 5]()
    c.rect(180, 14, 360, 20, "#ffffff"); c.oval(270, 1126, 11, 11, "#05080a"); return c
def back_art():
    c = Canvas(540, 1160, "#2f4a5e", "#1b2b3a"); c.text("VELARA", 270, 380, 26, "#9fb6c6", .0); return c
label("phone_home", home_art, .08); label("phone_back_art", back_art, .2)
def smartphone(m):
    lit("phone_home", .5); t = .0082; h = .160; w = .0745; z = h / 2; slab(m, w, h, t, .0105, .0022, z, "phone_frame", "plastic_black", "phone_back_art"); O = outline(w - .0075, h - .0075, .0075, m.pick2(8, 4, 2)); m.mesh("phone_home", [(x, -t / 2 - .00006, z + q) for x, q, _, _ in O], [range(len(O))], [(.5 + x / (w - .0075), .5 + q / (h - .0075)) for x, q, _, _ in O])
    with m.at(-.0205, t / 2, z + .0515, turn=180):
        slab(m, .024, .044, .0032, .008, .0012, 0, "phone_back", "phone_back", "phone_back")
        for q in (.0105, -.0105):
            with m.at(0, -.0014, q, tilt=90): m.lathe("phone_frame", [(.0088, 0), (.0088, .0014), (.0074, .0016)], 32, 1); m.lathe("lens", [(.0074, .0013), (.004, .00135), (0, .0014)], 32, 1)
    with m.at(.004, t / 2, z + .062, tilt=-90): m.lathe("lamp_panel", [(.0032, 0), (.0032, .0004), (0, .0005)], 16, 2)
    rbox(m, "phone_frame", (w / 2, 0, z + .024), (.0012, .0026, .010), .0005, 1); rbox(m, "phone_frame", (w / 2, 0, z + .044), (.0012, .0026, .020), .0005, 1); rbox(m, "plastic_black", (0, 0, .0001), (.0088, .003, .0006), .0002, 2); [m.box("plastic_black", (.014 + i * .0027, 0, .00005), (.0014, .0014, .0004), 2) for i in range(5)]
def feature_art():
    c = Canvas(320, 256, "#9fb8d8", "#dfe8f2"); c.rect(0, 224, 320, 256, "#28466e"); [c.rect(10 + i * 9, 230, 16 + i * 9, 235 + i * 4, "#ffffff") for i in range(4)]; c.rect(280, 232, 308, 248, "#ffffff"); c.text("09.41", 160, 150, 54, "#1b2c47", .02); c.text("Jumat 25/12", 160, 90, 22, "#1b2c47"); c.rect(0, 0, 320, 34, "#28466e"); c.text("Menu", 45, 17, 16, "#ffffff"); c.text("Kontak", 268, 17, 16, "#ffffff"); return c
label("feature_screen", feature_art, .15)
KEYS = ("1", "2 abc", "3 def", "4 ghi", "5 jkl", "6 mno", "7pqrs", "8 tuv", "9wxyz", "*", "0 +", "#")
def keypad_art():
    c = Canvas(480, 480, "#c9ced4")
    for i, k in enumerate(KEYS): x, y = 80 + i % 3 * 160, 420 - i // 3 * 120; a, b = k[0], k[1:].strip(); c.text(a, x - (34 if b else 0), y, 44, "#1a2230", .03); b and c.text(b, x + 34, y, 24, "#1a2230", .0)
    return c
label("keypad", keypad_art, .45)
def feature_phone(m):
    """Keypad phone, still common in villages."""
    lit("feature_screen", .4); w, h, t = .050, .112, .0145; z = h / 2; y = -t / 2; slab(m, w, h, t, .010, .004, z, "phone_navy", "phone_navy", "phone_navy")
    with m.at(0, y, z + .0265): slab(m, .042, .040, .0012, .004, .0005, 0, "lens", "lens", "lens"); board(m, "feature_screen", 0, -.001, .036, .029, -.00065)
    rbox(m, "phone_key", (0, y, z - .0035), (.013, .002, .011), .0009); [rbox(m, "phone_key", (s * .0145, y, z - .0005), (.011, .0018, .0045), .0008) for s in (-1, 1)]; rbox(m, "folder_green", (-.0145, y, z - .0068), (.011, .0018, .0045), .0008); rbox(m, "folder_red", (.0145, y, z - .0068), (.011, .0018, .0045), .0008)
    for i in range(12):
        c, r = i % 3, i // 3; x, q = (c - 1) * .0145, z - .0155 - r * .0092; rbox(m, "phone_key", (x, y, q), (.0132, .0018, .0076), .0008, seg=2); board(m, "keypad", x, q, .0118, .0064, y - .00095, 1, (c / 3, 1 - (r + 1) / 4, (c + 1) / 3, 1 - r / 4))
    [m.box("plastic_black", ((i - 2) * .003, y - .0001, z + .051), (.0018, .0004, .0008), 2) for i in range(5)]
    with m.at(0, t / 2, z + .035, tilt=-90): m.lathe("phone_frame", [(.0052, 0), (.0052, .0008), (.0042, .001)], 24, 1); m.lathe("lens", [(.0042, .0007), (0, .0008)], 24, 1)
def drinking_glass(m, fill="tea"):
    """Straight warung glass with iced tea."""
    PLAIN.update(glass_thin=("#8fa3a1", 0, .03, dict(alpha=.09)), tea=("#8a3c08", 0, .3, dict(alpha=.96)), ice=("#eef6f8", 0, .08, dict(alpha=.45))); R0, R1, H = .029, .036, .125; at = lambda z: R0 + (R1 - R0) * z / H; g = "glass_thin"
    m.lathe(g, [(0, .0004), (R0 - .003, 0), (R0, .003), (at(.06), .06), (R1, H - .001), (R1 - .001, H), (R1 - .0022, H - .001), (at(.06) - .0022, .06), (R0 - .0022, .012), (0, .010)], 40); top = .098; m.lathe(fill, [(0, .0106), (R0 - .003, .0126), (at(top) - .0027, top), (0, top + .0002)], 40)
    for x, y, z, a in ((-.011, -.006, .092, 20), (.013, .004, .094, 50), (.0, .016, .089, 75)):
        with m.at(x, y, z, turn=a, tilt=14): rbox(m, "ice", (0, 0, 0), (.018, .018, .018), .003, 1)
    [m.lathe(g, [(at(z), z - .0012), (at(z) + .0008, z), (at(z), z + .0012)], 40, 1) for z in (.018, .024, .030)]; m.tube("plastic_red", [(-.012, .008, .014), (.022, -.008, .172)], .0028, 12)
