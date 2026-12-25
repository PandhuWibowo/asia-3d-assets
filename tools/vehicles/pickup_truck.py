"""Small cab-over pickup with a wooden load bed, the usual market delivery truck."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from bus import *
clear_scene()
K = .62; Y0 = -1.55  # the cab is modelled around the origin, then moved to the front
b = Pickup(length=2.9, height=2.85, belt=1.58, top=2.46, sill=.40, front=(1.50, 2.50), axles=(.35, .35), R=.47, lean=.72, floor=.70, pitch=9, corner=.34, scale=K, coach=False)
PLAIN.update(bench_vinyl=("#3a2f2b", 0, .5, {}), bus_roof=("#2f628a", 0, .3, dict(coat=1)))
def art():
    c = Canvas(1536, 384, "#2f628a"); X = lambda s: s / b.S * 1536; Y = lambda z: z / b.height * 384; c.rect(0, Y(1.10), 1536, Y(1.16), "#e6e2d6"); c.rect(0, Y(1.19), 1536, Y(1.22), "#e6e2d6")
    for f, d in ((b.left(-b.length / 2), 1), (b.right(-b.length / 2), -1)): [c.rect(X(f + d * q), Y(.42), X(f + d * q) + 1.6, Y(1.58), "#1d4260") for q in (.62, 2.45)]
    return c
label("bus_livery", art, .3)
def shifted(make):
    def f(m):
        with m.at(0, Y0, 0): make(m)
    return f
def cabin(m):
    if m.level == 2: return
    F = b.floor; m.box("bus_floor", (0, 0, F - .03), (2.36, 2.5, .06)); rbox(m, "bench_vinyl", (0, .62, F + .52), (2.05, .80, .20), .06); rbox(m, "bench_vinyl", (0, 1.02, F + 1.0), (2.05, .16, .85), .06); rbox(m, "plastic_black", (0, -.80, 1.30), (2.2, .50, .42), .1)
    with m.at(-.60, -.28, 1.52, tilt=-32): t = np.linspace(0, 2 * np.pi, 25); m.tube("plastic_black", [(.31 * math.cos(q), .31 * math.sin(q), 0) for q in t], .022, 8, caps=False); [m.tube("plastic_black", [(0, 0, -.04), (.31 * math.cos(q), .31 * math.sin(q), 0)], .016, 6, 1) for q in (.3, 2.84, 4.71)]
def bed(m):
    y0, y1, z, w = .08, 3.55, 1.12, 2.5; m.box("arch_dark", (0, (y0 + y1) / 2, z - .16), (2.2, y1 - y0 - .1, .12))
    for i in range(8): rbox(m, "planks_old", (-w / 2 + w * (i + .5) / 8, (y0 + y1) / 2, z), (w / 8 - .012, y1 - y0, .07), .008, along="y", seg=1)
    for s in (-1, 1):
        for k in range(3): rbox(m, "planks_warm", (s * (w / 2 - .03), (y0 + y1) / 2, z + .16 + k * .235), (.05, y1 - y0, .20), .008, along="y", seg=1)
        for y in (y0 + .1, (y0 + y1) / 2, y1 - .1): m.box("bus_black", (s * (w / 2 + .012), y, z + .36), (.035, .08, .80))
    for y in (y0 + .02, y1 - .02):
        for k in range(3): rbox(m, "planks_warm", (0, y, z + .16 + k * .235), (w - .12, .05, .20), .008, along="x", seg=1)
    for s in (-1, 1): rbox(m, "lamp_red_bus", (s * 1.02, y1 - .02, z - .20), (.26, .06, .14), .02); rbox(m, "lamp_amber_bus", (s * .80, y1 - .02, z - .20), (.14, .06, .14), .02); m.box("tyre", (s * .98, y1 - .62, .52), (.36, .025, .48), 1)
    m.box("bus_black", (0, y1 - .02, z - .30), (2.3, .06, .08)); board_ = [(.23, y1 + .012, z - .27), (-.23, y1 + .012, z - .27), (-.23, y1 + .012, z - .11), (.23, y1 + .012, z - .11)]; m.mesh("bus_plate", board_, [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)])
b.cabin = shifted(cabin); body = b.body; b.body = shifted(lambda m: body(m))
def extra(m):
    with m.at(0, Y0, 0): bus_details(m, b)
    bed(m)
b_axles = b.axles; b.wheel_axles = (b_axles[0] + Y0, 2.35)
export_bus("pickup_truck", b, extra, dict(title="Pickup truck", category="vehicles", style="cab-over market pickup, unbranded"), ((38, 10), (-142, 16), (0, 6), (90, 5)))
