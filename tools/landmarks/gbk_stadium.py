"""Gelora Bung Karno main stadium, Jakarta: raked concrete frame, two tiers of seats, and the ring roof (temu gelang)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from building import *; from plans import PLANS
P = PLANS["gbk"]
def polar(plan):
    a = sorted((math.atan2(y, x), math.hypot(x, y)) for x, y in plan); t = [v[0] for v in a]; r = [v[1] for v in a]; return lambda q: float(np.interp((q + math.pi) % (2 * math.pi) - math.pi, [t[-1] - 2 * math.pi] + t + [t[0] + 2 * math.pi], [r[-1]] + r + [r[0]]))
OUT, IN = polar(P["outer"]), polar(P["field"])
_, PITCH = max((polar(P["field"])(q) + polar(P["field"])(q + math.pi), q) for q in np.linspace(0, math.pi, 180, endpoint=False))  # long axis of the field
def build(b):
    n = b.pick(144, 72, 36); A = [2 * math.pi * i / n for i in range(n)]
    def at(q, k, z): r = IN(q) + (OUT(q) - IN(q)) * k; return (r * math.cos(q), r * math.sin(q), z)
    ring = lambda k, z: [at(q, k, z) for q in A]
    def bowl(mats, k0, z0, k1, z1, steps):
        for i in range(steps):
            a, c = i / steps, (i + 1) / steps; ka, kc = k0 + (k1 - k0) * a, k0 + (k1 - k0) * c; za, zc = z0 + (z1 - z0) * a, z0 + (z1 - z0) * c
            for j in range(n):
                p, q = A[j], A[(j + 1) % n]; m = mats[(j * 48 // n) % 6 // 3 if i < steps * .7 else 1]; b.face(m, at(p, ka, zc), at(p, kc, zc), at(q, kc, zc), at(q, ka, zc)); b.face("concrete", at(p, ka, za), at(p, ka, zc), at(q, ka, zc), at(q, ka, za))
    b.part = "field"; b.face("track_red", *ring(0, .3)); b.rings("track_red", [ring(.02, .3), ring(.03, .31)], top=False) if b.level == 0 else None
    t = PITCH; u, v = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0)); rect = lambda m, x0, x1, y0, y1, z: b.face(m, *[tuple(u * x + v * y + Vector((0, 0, z))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for i in range(10): rect("grass_pitch", -56 + i * 11.2, -56 + (i + 1) * 11.2, -37, 37, .36)
    if b.level < 2:
        for x0, x1, y0, y1 in ((-52.5, 52.5, -34, -33.8), (-52.5, 52.5, 33.8, 34), (-52.5, -52.3, -34, 34), (52.3, 52.5, -34, 34), (-.1, .1, -34, 34), (-52.5, -36, -20.2, -20), (-52.5, -36, 20, 20.2), (-36.1, -36, -20, 20), (36, 52.5, -20.2, -20), (36, 52.5, 20, 20.2), (36, 36.1, -20, 20)): rect("line_white", x0, x1, y0, y1, .42)
    b.part = "stands"; s = b.pick(12, 6, 2); b.rings("concrete", [ring(0, .3), ring(0, 2)], top=False); bowl(("seat_red", "seat_white"), .02, 2, .40, 11, s); b.rings("concrete", [ring(.40, 11), ring(.41, 14.5)], top=False); bowl(("seat_white", "seat_red"), .41, 14.5, .80, 27, s)
    b.part = "frame"  # galleries stacked behind raked columns, wider at every floor
    lean = lambda z: .86 + .10 * z / 24; Z = [0, 5, 9.6, 14.2, 18.8, 23.6]
    for i, z in enumerate(Z[1:]): b.rings("paint_white", [ring(lean(z) - .10, z - .5), ring(lean(z) + .015, z - .5), ring(lean(z) + .015, z + .75), ring(lean(z), z + .75)], top=False)
    b.rings("glass_blue", [ring(.80, .3), ring(.86, 23.4)], top=False); b.rings("paint_white", [ring(.80, 27), ring(.965, 24)][::-1], top=False)
    m = b.pick(72, 72, 36)
    for i in range(m):
        q = 2 * math.pi * i / m; d = .55 / OUT(q)
        for side in (-1, 1): b.face("paint_white", *[at(q + side * d, k, z) for k, z in ((lean(0) - .03, 0), (lean(0) + .03, 0), (lean(24) + .02, 24), (.82, 24))][::side])
        b.face("paint_white", at(q - d, lean(0) + .03, 0), at(q + d, lean(0) + .03, 0), at(q + d, lean(24) + .02, 24), at(q - d, lean(24) + .02, 24))
    if b.level < 2:
        for i in range(12):  # stairs to the upper galleries
            q = 2 * math.pi * (i + .5) / 12; w = 5 / OUT(q); b.face("concrete", at(q - w, 1.02, 0), at(q + w, 1.02, 0), at(q + w, .88, 5), at(q - w, .88, 5)); [b.face("paint_white", *[at(q + s * w, k, z) for k, z in ((1.02, 0), (.88, 0), (.88, 5))][::s]) for s in (-1, 1)]
    b.part = "ring_roof"; e = 1.0; b.rings("roof_sheet", [ring(e, 30.4), ring(e, 31.2), ring(.55, 33.2), ring(.06, 31.6), ring(.05, 30.9)], top=False)
    b.rings("cladding_grey", [ring(.05, 30.9), ring(.55, 31.9), ring(e, 30.4)][::-1], top=False) if b.level == 2 else b.rings("cladding_grey", [ring(e, 30.4), ring(.55, 32.6), ring(.05, 30.9)][::1], top=False)
    if b.level < 2:
        k = b.pick(72, 36)
        for i in range(k):  # steel trusses under the ring
            q = 2 * math.pi * (i + .5) / k; low = [(.98, 28.2), (.80, 26.6), (.60, 27.6), (.40, 28.8), (.20, 29.9), (.06, 30.8)]; r = b.pick(.16, .22)
            for a, c in zip(low, low[1:]): b.rod("steel_white", at(q, *a), at(q, *c), r, b.pick(5, 3)); m = ((a[0] + c[0]) / 2, 31.6); [b.rod("steel_white", at(q, *p), at(q, *m), r * .7, 3) for p in (a, c)] if b.level == 0 else None
            b.rod("steel_white", at(q, .80, 24), at(q, .80, 27), .3, 5); b.rod("steel_white", at(q, .96, 24), at(q, .98, 30.6), .25, 4)
        for h, z in ((.98, 28.2), (.06, 30.8)):
            for i in range(n): b.rod("steel_white", at(A[i], h, z), at(A[(i + 1) % n], h, z), .18, 3)
        for i in range(b.pick(120, 60)): q = 2 * math.pi * i / b.pick(120, 60); p = Vector(at(q, .07, 31.8)); b.box("sign_white", p.x - .5, p.x + .5, p.y - .5, p.y + .5, 31.7, 32.6)
    for t in (PITCH, PITCH + math.pi):
        p = at(t, .30, 24); keep = b.matrix; b.place(p[0], p[1], 0, math.degrees(t) - 90); b.box("steel_dark", -10, 10, -.4, .6, 21, 28, bottom=True); b.matrix = keep
export_landmark(sys.argv[sys.argv.index("--") + 1], "gbk_stadium", build, dict(title="Gelora Bung Karno main stadium, Jakarta", style="1962 stadium with a steel ring roof, renovated for the 2018 Asian Games", rights="Built by the state for the Asian Games of 1962. If the state holds the rights, they ended in 2012. The renovation for the Asian Games of 2018 may have rights of its own.", location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180)), photo_=((32, 24), (0, 5), (60, 52), (205, 14)), spacing=2.2)
