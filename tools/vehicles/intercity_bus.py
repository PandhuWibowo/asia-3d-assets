"""Intercity coach of an invented operator."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from bus import *
clear_scene()
b = Bus(doors=((0, 0, 0),))
b.doors = ((b.left(-5.05), .92, 0),)
def art():
    c = Canvas(3072, 384, "#f0ede4"); H = b.height; X = lambda s: s / b.S * 3072; Y = lambda z: z / H * 384
    c.rect(0, 0, 3072, Y(.62), "#1f4e5f"); c.rect(0, Y(.62), 3072, Y(.68), "#e0a030")
    for front, d in ((b.left(-b.length / 2), 1), (b.right(-b.length / 2), -1)):
        for k, col in ((0, "#1f4e5f"), (.55, "#e0a030"), (.75, "#c5502c"), (1.25, "#f0ede4")):
            T = np.linspace(0, 1, 24); lo = [(X(front + d * (5.2 + k + 4.2 * t ** 1.6)), Y(.6 + 3.0 * t)) for t in T]; [c.fan([lo[i], lo[i + 1], (X(front + d * 11.95), lo[i + 1][1]), (X(front + d * 11.95), lo[i][1])], col) for i in range(23)]
        c.text("KELANARA", X(front + d * 4.1), Y(1.22), 40, "#1f4e5f", .04, shear=.15); c.text("BUS ANTARKOTA", X(front + d * 4.1), Y(.88), 13, "#c5502c", .01)
        for y0 in (-2.55, -1.35, -.15, 1.05): a, e = X(front + d * (y0 + 6)), X(front + d * (y0 + 7.12)); a, e = min(a, e), max(a, e); [c.rect(*q, "#8d8f8c") for q in ((a, Y(.45), a + 1.5, Y(1.05)), (e - 1.5, Y(.45), e, Y(1.05)), (a, Y(1.05) - 1.5, e, Y(1.05)))]
    c.rect(0, 0, X(1.0), Y(2.0), "#1f4e5f"); c.rect(3072 - X(1.0), 0, 3072, Y(2.0), "#1f4e5f")
    return c
label("bus_livery", art, .28)
def sign():
    c = Canvas(768, 96, "#0a0a0a"); c.text("ANTARKOTA - DESA", 384, 48, 46, "#ffb02e", .01, font="DejaVuSansMono.woff2", fit=700); return c
label("bus_sign", sign, .4)
def extra(m):
    lit("bus_sign", 1.6); M = b.mid; P2 = lambda *a, **k: b.patch(m, *a, **k); bus_details(m, b); b.patch(m, "bus_sign", M - .62, M + .62, 2.99, 3.13, .012)
export_bus("intercity_bus", b, extra, dict(title="Intercity bus", category="vehicles", brand="Kelanara"))
