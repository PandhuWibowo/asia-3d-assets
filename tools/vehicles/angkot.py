"""Angkot, the shared minivan taxi of Indonesian towns, with an open side door and two benches."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from bus import *
clear_scene()
K = .6  # modelled as a small bus, then scaled down
b = Bus(length=6.3, height=3.1, belt=1.62, top=2.62, sill=.34, front=(1.50, 2.66), axles=(-2.05, 1.95), R=.47, lean=.95, floor=.62, pitch=1.9, corner=.34, scale=K, open_doors=True, coach=False); b.doors = ((b.left(.05), 1.35, 0),)
PLAIN.update(bench_vinyl=("#3a2f2b", 0, .5, {}))
def art():
    c = Canvas(2048, 384, "#1f7f63"); X = lambda s: s / b.S * 2048; Y = lambda z: z / b.height * 384; c.rect(0, Y(1.02), 2048, Y(1.30), "#f2c230"); c.rect(0, Y(.97), 2048, Y(1.0), "#f3ead2")
    for front, d in ((b.left(-b.length / 2), 1), (b.right(-b.length / 2), -1)):
        c.text("ANGKOT 07", X(front + d * 5.05), Y(1.16), 24, "#1b2a26", .03); c.text("PASAR - TERMINAL", X(front + d * 3.45), Y(.86), 13, "#f3ead2", .02)
        for y in (-.98, -2.72) if d > 0 else (.75, -.98, -2.72): q = X(front + d * (y + b.length / 2)); c.rect(q, Y(.40), q + 1.6, Y(1.62), "#15543f")
    c.text("07", X(b.S / 2), Y(1.16), 30, "#1b2a26", .03); return c
label("bus_livery", art, .3)
def sign(): c = Canvas(768, 96, "#f3ead2"); c.text("07  PASAR - TERMINAL", 384, 48, 44, "#a3281e", .03, fit=700); return c
label("bus_sign", sign, .4); PLAIN["bus_roof"] = ("#1f7f63", 0, .3, dict(coat=1))
def cabin(m):
    if m.level == 2: return
    F = b.floor; m.box("bus_floor", (0, .2, F - .03), (2.36, 5.4, .06))
    for s, y0, y1 in ((-1, -.75, 2.75), (1, .95, 2.75)): rbox(m, "bench_vinyl", (s * .92, (y0 + y1) / 2, F + .58), (.50, y1 - y0, .16), .05); m.box("powder_black", (s * .98, (y0 + y1) / 2, F + .25), (.34, y1 - y0 - .1, .5), 1); rbox(m, "bench_vinyl", (s * 1.14, (y0 + y1) / 2, F + 1.0), (.08, y1 - y0, .45), .03, 1)
    for x in (-.60, .60): rbox(m, "bench_vinyl", (x, -1.25, F + .55), (.86, .80, .20), .06); rbox(m, "bench_vinyl", (x, -.86, F + 1.05), (.86, .16, .95), .06)
    rbox(m, "plastic_black", (0, -2.45, 1.32), (2.2, .50, .42), .1); m.tube("aluminium", [(0, -.6, 2.86), (0, 2.6, 2.86)], .02, 8, 1)
    with m.at(-.60, -1.98, 1.50, tilt=-32): t = np.linspace(0, 2 * np.pi, 25); m.tube("plastic_black", [(.31 * math.cos(q), .31 * math.sin(q), 0) for q in t], .022, 8, caps=False); [m.tube("plastic_black", [(0, 0, -.04), (.31 * math.cos(q), .31 * math.sin(q), 0)], .016, 6, 1) for q in (.3, 2.84, 4.71)]
b.cabin = cabin
def extra(m):
    bus_details(m, b); b.patch(m, "bus_sign", b.mid - .72, b.mid + .72, 2.70, 2.90, .02)
    for e in (-1, 1): b.patch(m, "bus_black", b.left(.05) + e * .675 - .03, b.left(.05) + e * .675 + .03, b.sill, b.top, .012, .06, (1, 10))
    b.patch(m, "aluminium", b.left(.05) - .66, b.left(.05) + .66, b.sill, b.sill + .05, .03, .30, (3, 1))
export_bus("angkot", b, extra, dict(title="Angkot", category="vehicles", style="shared minivan taxi, unbranded"), ((38, 9), (-142, 12), (0, 6), (90, 5)))
