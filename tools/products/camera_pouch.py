"""Soft pouch for the pocket camera REKALA Saku and what belongs to it, of the same invented brand: REKALA Kantong. Its ends have eight sides like the handle of the camera, and the strips of the grip return along its front, in twice the size.
Nodes: pouch > slider, which runs along the zip (X axis), > puller, which turns around the eye of the slider (X axis).
    blender -b -P tools/products/camera_pouch.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_pouch"
MATERIALS.update(pouch_cloth=("#24272b", 0, .90, {}), tape_cloth=("#15171a", 0, .88, {}), cord_piping=("#17191c", 0, .8, {}), zip_teeth=("#101113", 0, .42, {}), thread_cord_teal=("#1c9c90", 0, .7, {}), thread_cord_grey=("#5b6066", 0, .8, {}))
HALF, TALL = 101., 100.                                  # half the length, and the height
SLOT, SLIDER = 5.4, 74.                                  # half the gap in the cloth above the zip, and where the slider stands (x)
_g = rounded2(mm([(17, TALL), (33, 84), (43, 13), (31, 0), (-31, 0), (-43, 13), (-33, 84), (-17, TALL)]), .010, 12) * 1000; _g = _g if area(_g) < 0 else _g[::-1]; _k = int(np.argmax(np.where(np.abs(_g[:, 1] - TALL) < .01, _g[:, 0], -99))); _g = np.vstack([(0, TALL), np.roll(_g, -_k, 0), (0, TALL)])
_d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_g, axis=0), axis=1))]; ROUND_ = _d[-1]; _u = np.linspace(0, ROUND_, 2400); _p = np.stack([np.interp(_u, _d, _g[:, i]) for i in (0, 1)], 1); _e = np.gradient(_p, axis=0); _w = unit(np.c_[-_e[:, 1], _e[:, 0]]); _w = _w if _w[len(_w) // 4, 0] > 0 else -_w
for _ in range(40): _w[1:-1] = unit(_w[1:-1] * 2 + _w[:-2] + _w[2:])
_front = _p[:, 0] > 30; U_AT = lambda z: float(np.interp(-z, -_p[_front, 1], _u[_front]))  # how far around the front of the cloth reaches this height
def skin(u, x, out=0.):
    """A place on the cloth, in metres: u = millimetres around it, from the middle of the top over the front; x = along it; out = millimetres away from it."""
    u, x, out = np.broadcast_arrays(np.asarray(u, float), np.asarray(x, float), np.asarray(out, float)); f = u % ROUND_; s, z, a, b = (np.interp(f, _u, k) for k in (*_p.T, *_w.T)); e = 1 - np.minimum(np.abs(x) / HALF, 1) ** 2.4; k = np.clip(z / TALL, 0, 1)
    fold = .75 * np.sin(x / 23 + u / 41 + .6) * np.sin(u / 29) + .42 * np.sin(x / 11.5 - u / 17) + .30 * np.sin(x / 7.1 + u / 23 + 2); near = np.minimum(np.abs(x) / HALF, 1); fold = fold * (.45 + .55 * e) + 1.15 * near ** 5 * np.sin(u / 6.2) * (1 - near ** 30) - .8 * np.exp(-((near - .93) / .035) ** 2)
    r = out + fold * np.clip(k * 9, 0, 1) * np.where(z > 95, .35, 1); return np.stack([s * (1 + .065 * e * np.sin(np.pi * np.clip(k, .02, 1)) ** .8) + a * r, x, np.maximum(z * (1 - .034 * e * k ** 2) + b * r, 0)], -1) * .001
def away(P, mat, smooth=60):
    """A Piece whose triangles look away from the middle of the pouch."""
    c = P.mean(1) - (0, 0, .05); c[:, 1] = 0; return Piece(P if (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * c).sum() > 0 else P[:, ::-1], mat, smooth=smooth)
def cloth(u, x, out, mat, smooth=60): U, X = np.meshgrid(u, x, indexing="ij"); return away(quads(skin(U, X, out if np.ndim(out) < 1 else np.asarray(out)[:, None]))[0], mat, smooth)
def lying(p, u, x):
    """A flat thing laid onto the cloth: its middle comes to the place (u, x), its upper side towards the zip."""
    q = p.P * 1000; return dressed(skin(u - q[..., 2], x + q[..., 0], q[..., 1] + .16), p)
def dressed(P, p): q = Piece(P, "print_white", smooth=30); q.M = p.M.copy(); return q
def seam(u, x, mat, out=.10, **k):
    """A seam along the cloth."""
    a, b = skin(u, x, out), skin(u, x, out + 1); return stitched(a, b - a, mat, **k)
def body():
    fine = LEVEL[0] < 2; x = np.linspace(-HALF, HALF, pick(120, 58, 24, 10) + 1); n = pick(200, 104, 44, 20); u = np.r_[np.linspace(SLOT, ROUND_ - SLOT, n)]; lip = [(SLOT + .5, -1.7), (SLOT + .05, -1.2), (SLOT - .1, -.6), (SLOT + .05, -.15)]
    a = np.r_[[q[0] for q in lip], u[1:-1], [ROUND_ - q[0] for q in lip[::-1]]] if fine else u; h = np.r_[[q[1] for q in lip], np.zeros(n - 2), [q[1] for q in lip[::-1]]] if fine else np.zeros(n); out = [cloth(a, x, h, "pouch_cloth")]
    for e in (-1, 1):  # the ends: cushions with eight sides, and a cord sewn in around them
        f = np.linspace(0, ROUND_, pick(200, 104, 44, 20) + 1); rim_ = skin(f, e * HALF, 0) * 1000; c = np.array((0, 0, 47.)); r = np.array(pick((1, .97, .92, .84, .72, .56, .38, .19, 0), (1, .95, .86, .70, .45, .2, 0), (1, .7, 0), (1, 0))); P = c + (rim_ - c)[:, None] * r[None, :, None]; P[..., 1] = e * (HALF + 6.2 * (1 - r ** 2.6)[None] + .9 * np.sin(P[..., 0] / 12 + e) * np.sin(P[..., 2] / 15 + .4) * (1 - r ** 4)[None]); P = quads(P * .001)[0]; k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1].sum() * e
        out += [Piece(P if k > 0 else P[:, ::-1], "pouch_cloth", smooth=60), hose(np.vstack([skin(f[:-1], e * HALF, .5), skin(f[:1], e * HALF, .5)]), .0017, "cord_piping", 10, exact=True, ends=False)]
    out += strips() + zip_() + loop(); return out
def strips():
    """The pattern of the grip along the lower front, with a teal cord above it."""
    fine = LEVEL[0] < 2; low, high = U_AT(16.) + 1.5, U_AT(47.); N, R = 49, 8; put = lambda u, v, h: skin(low + (high - low) * v / R, (u / N * 2 - 1) * (HALF - 1.2), .12 + h * .85); P = bamboo(N, R, put) if fine else quads(put(*np.meshgrid(np.linspace(0, N, 13), np.array((0., 4., R)), indexing="ij"), .6))[0]; out = [away(P, "grip_rubber", 70)]
    x = np.linspace(-HALF + .8, HALF - .8, pick(110, 60, 24, 10)); out.append(hose(skin(high - 1.4, x, .35), .00085, "thread_cord_teal", 8, exact=True)); return out
def zip_():
    fine = LEVEL[0] < 2; x = np.linspace(-HALF + 1, HALF - 1, pick(80, 40, 16, 6)); out = [cloth(np.array((-7.4, 0, 7.4)), x, np.array((-1.75, -1.75, -1.75)), "tape_cloth")]
    if fine:
        n = 86; at = (np.arange(n) - (n - 1) / 2) * 2.1; tooth = plate(mm([(-3.0, -.62), (-.3, -.62), (.35, -1.0), (1.05, -.55), (1.05, .55), (.35, 1.0), (-.3, .62), (-3.0, .62)]), -.0004, .0011, "zip_teeth", .00022 if LEVEL[0] < 1 else 0)
        out += [dressed(skin(way * q.P[..., 0] * 1000, k + q.P[..., 2] * 1000, -1.4 + q.P[..., 1] * 1000)[:, :: way], q) for i, k in enumerate(at) for way, q in (((1, -1)[i % 2], tooth),)]
        for e in (-1, 1): out += [seam(e * (SLOT + 2.2), np.linspace(-HALF + 3, HALF - 3, 120), "thread_cord_grey", pitch=3.4, long=2.5, thick=.36)]
    else: out.append(cloth(np.array((-2.6, -2.2, 2.2, 2.6)), x, np.array((-1.7, -.4, -.4, -1.7)), "zip_teeth"))
    for e in (-1, 1):  # patches over both ends of the zip
        q = np.linspace(HALF - 15, HALF - .3, 7) * e; w = np.array((-10.6, -10.4, -5, 0, 5, 10.4, 10.6)); out.append(cloth(w, q, np.array((0, 1.1, 1.0, .75, 1.0, 1.1, 0)), "tape_cloth")); k = skin(w, q[0], np.array((0, 1.1, 1.0, .75, 1.0, 1.1, 0))); g = np.stack([k, skin(w, q[0], -1.2)], 1); P = quads(g)[0]; out.append(Piece(P if np.cross(P[2, 1] - P[2, 0], P[2, 2] - P[2, 0])[1] * -e > 0 else P[:, ::-1], "tape_cloth"))
        if fine: out += [seam(np.linspace(-9, 9, 24), e * (HALF - y), "thread_cord_teal", .95) for y in (12.9, 3.6)]
    return out
def loop():
    """A loop of strong tape at the right end, for a finger or a hook."""
    q = curve_part(np.array([(HALF + 4.6, 62), (HALF + 6.8, 73), (HALF + 14, 81), (HALF + 27, 80), (HALF + 36, 68), (HALF + 35.5, 53), (HALF + 26, 43), (HALF + 14, 43.5), (HALF + 7.4, 50), (HALF + 6.6, 60)], float), False, pick(10, 6, 3, 2)); out = [hose(np.stack([0 * q[:, 0], q[:, 0], q[:, 1]], 1) * .001, .001, "tape_cloth", section=rounded2(np.array([(-.85, -10.5), (.85, -10.5), (.85, 10.5), (-.85, 10.5)]), .7, 3), up=(1, 0, 0), exact=True, smooth=50)]
    if LEVEL[0] < 2: k = lathe([(4.6, -.2), (4.6, .5), (4.2, .95), (3.4, 1.05), (3.1, .7), (1.2, .7), (0, .95)], "steel_bright", 40, .08); out.append(k.to(mm(0, HALF + 7.6, 57.5), (1, 0, 0), (0, 1, .12), (0, -.12, 1)))
    return out
def pouch(): return bag(*body(), lying(mark(15), U_AT(69.5), 62), lying(letters("REKALA", 5.2, track=1.3), U_AT(56.5), 62))
def slider():
    """The slider of the zip: two steel plates and the bridge with the eye."""
    z = float(skin(0, SLIDER)[2]) * 1000; G = rounded2(mm([(-3.4, -6.2), (3.4, -6.2), (4.5, 1.5), (4.3, 6.4), (1.4, 7.4), (-1.4, 7.4), (-4.3, 6.4), (-4.5, 1.5)]), .0012, 5); out = [plate(G, .0002, .0014, "steel_bright", .0003).to(mm(0, SLIDER, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))]
    q = curve_part(np.array([(-4.6, 1.3), (-4.0, 3.6), (-1.5, 4.7), (1.8, 4.7), (4.2, 3.6), (4.8, 1.3)], float), False, 5); out.append(hose(mm(np.c_[0 * q[:, 0], q[:, 0] + SLIDER, q[:, 1] + z]), .001, "steel_bright", section=rounded2(np.array([(-.5, -1.3), (.5, -1.3), (.5, 1.3), (-.5, 1.3)]), .35, 2), up=(1, 0, 0), exact=True)); return bag(*out)
def eye_(): return 0., SLIDER + .2, float(skin(0, SLIDER)[2]) * 1000 + 3.3
def puller():
    """A braided cord through the eye, held by a rubber tab with the sign on it. It lies over the front edge."""
    s, x, z = eye_(); line = [(0, 0), (3.2, .55), (9, -.2), (15.5, -2.6), (21.5, -7.2)]; q = curve_part(np.array(line, float), False, 6); side = np.interp(q[:, 0], (0, 2, 7, 21.5), (.2, 1.4, 1.9, 1.3)); a = np.c_[s + q[:, 0], x + side, z + q[:, 1]]; b = np.c_[s + q[:, 0], x - side, z + q[:, 1]]; turn_ = np.array([(s - .9, x, z + .1)]); cord = np.vstack([a[::-1], turn_, b]); cord = curve_part(cord, False, 2)
    d = unit(np.array(line[-1], float) - line[-2]); n = np.array((-d[1], d[0])); up = (-d[0], 0, -d[1]); out = [braid(mm(cord), .85, "cord_black", 4, .8, .12)]; G = rounded2(eight_(9.4, 25, 2.6), .001, 4); tab = [plate(G, -.0014, .0014, "grip_rubber", .0006), on_flat(mark(6), 0, 1.4, -6.2), on_flat(plate(rect(5.6, .7, .2), 0, .00012, "ring_teal", 0), 0, 1.4, 6.8)]
    m = np.array((s + line[-1][0], x, z + line[-1][1])) + np.array((d[0], 0, d[1])) * 11.2; out.append(bag(*tab).to(mm(m), (0, 1, 0), (n[0], 0, n[1]), up)); return bag(*out)
def eight_(w, h, c): w, h = w / 2, h / 2; return mm([(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)])
def build(): return [("pouch", None, pouch(), (0, 0, 0)), ("slider", "pouch", slider(), (0, SLIDER, eye_()[2] - 3.3)), ("puller", "slider", puller(), eye_())]
VIEWS_ = ((24, 22), (-32, 16), (62, 30), (155, 20))
if __name__ == "__main__": release(NAME, "Pouch for a pocket camera", "soft pouch with eight-sided ends, woven strips, a zip, and a loop", build, VIEWS_)
