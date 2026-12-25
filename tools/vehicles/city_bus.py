"""Low-floor city bus of an invented operator."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from bus import *
clear_scene()
b = Bus(height=3.1, belt=1.22, top=2.55, sill=.30, front=(.98, 2.50), axles=(-3.2, 2.9), floor=.42, lean=.12, pitch=1.75, city=True, corner=.30)
b.doors = ((b.left(-5.0), 1.15, 0), (b.left(-.1), 1.35, 0))
def art():
    c = Canvas(3072, 384, "#eef0ea"); H = b.height; X = lambda s: s / b.S * 3072; Y = lambda z: z / H * 384
    c.rect(0, 0, 3072, Y(.62), "#1d6b52"); c.rect(0, Y(.62), 3072, Y(.70), "#f2c230")
    for front, d in ((b.left(-b.length / 2), 1), (b.right(-b.length / 2), -1)):
        c.text("LINTARAYA", X(front + d * 4.28), Y(.95), 22, "#1d6b52", .04); [c.oval(X(front + d * (9.9 + i * .34)), Y(1.0), 11 - i * 2, 11 - i * 2, k) for i, k in enumerate(("#1d6b52", "#f2c230", "#d8512f"))]
    c.rect(X(b.mid - 1.3), Y(.70), X(b.mid + 1.3), Y(.74), "#1d6b52")
    return c
label("bus_livery", art, .28)
def sign():
    c = Canvas(768, 96, "#0a0a0a"); c.text("01 PASAR - TERMINAL", 384, 48, 46, "#ffb02e", .01, font="DejaVuSansMono.woff2", fit=700); return c
label("bus_sign", sign, .4)
def extra(m):
    lit("bus_sign", 1.6); M = b.mid; P2 = lambda *a, **k: b.patch(m, *a, **k); bus_details(m, b); b.patch(m, "bus_sign", M - .85, M + .85, 2.55, 2.76, .012)
export_bus("city_bus", b, extra, dict(title="City bus", category="vehicles", brand="Lintaraya"))
