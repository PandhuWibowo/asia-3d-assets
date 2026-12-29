"""Mount that carries the pocket camera REKALA Saku on the strap of a backpack, of the same invented brand: REKALA Sangkut ("hung up"). A sleeve of cloth closes around the strap, and an arm holds a cradle in which the camera stands.
Put the camera at the same place, 46 mm higher: its woven grip then goes on in the sides of the cradle, and its socket, its thread, and the eye for the wrist strap stay free. The sleeve fits a strap of up to 74 x 18 mm.
Nodes: mount > arm, which turns around the axis to the front; arm > wheel and cradle, which tilts around the axis of the wheel; cradle > gate, which opens around its upright pin.
    blender -b -P tools/products/camera_strap_mount.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from rekala import *
NAME = "camera_strap_mount"
MATERIALS.update(shell_graphite=("#2f3338", 0, .48, {}), wrap_cloth=("#212428", 0, .92, {}), tape_cloth=("#15171a", 0, .88, {}), felt_black=("#26282b", 0, .97, {}), thread_cord_teal=("#1c9c90", 0, .7, {}), thread_cord_grey=("#5b6066", 0, .8, {}), plate_rubber=("#191b1e", 0, .62, {}))
LIFT = 46.                                               # how much higher than the camera itself everything is drawn. All heights below count from the foot of the camera
ARM, PIVOT, FACE = 28., -35., -63.                       # height of the arm, the axis on which the cradle tilts, and the front of the plate on the cloth (s)
MIDDLE, BROAD, THICK, LOW, HIGH = FACE - 15.2, 41., 12.4, -46., 102.    # the sleeve: its axis (s), half its width and depth, its ends
HINGE = (6.2, 24.3)                                      # the pin of the gate (s, x)
# ---------------------------------------------------------------- the sleeve
_t = np.linspace(0, 2 * np.pi, 4001) - np.pi / 2; _q = np.c_[THICK * np.sign(np.sin(_t)) * np.abs(np.sin(_t)) ** (2 / 3), BROAD * np.sign(np.cos(_t)) * np.abs(np.cos(_t)) ** (2 / 3)]; _d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]; _n = unit(np.c_[_q[:, 0] / THICK ** 2, _q[:, 1] / BROAD ** 2] * np.abs(_q / (THICK, BROAD)) + 1e-9)
def sleeve(u, z, out=0.):
    """A place on the cloth and the way it looks there: u = once around, 0 to 1, from the middle of the back over the right side; z = height; out = millimetres away from it."""
    u, z, out = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(out, float)); f = (u % 1.) * _d[-1]; s, x, a, b = (np.interp(f, _d, k) for k in (*_q.T, *_n.T)); k = (z - LOW) / (HIGH - LOW); front = np.clip((s - 4) / 6, 0, 1); w, d = 1 - .075 * (1 - k), 1 + .07 * np.sin(np.pi * k)
    r = out + (1 - front) * (.55 * np.sin(4 * np.pi * u + z / 17) + .38 * np.sin(10 * np.pi * u - z / 9.5)) * np.sin(np.pi * np.clip(k, 0, 1)) ** .5; return np.stack([MIDDLE + s * d + a * r, x * w + b * r, z], -1) * .001, np.stack([a, b, np.zeros_like(a)], -1)
def sheet_(u, z, out, mat, flip=False):
    """Cloth between these places; every argument is a row, or one number for all of them."""
    U, Z = np.meshgrid(u, z, indexing="ij"); P = quads(sleeve(U, Z, out if np.ndim(out) < 1 else np.asarray(out)[:, None])[0])[0]; c = P.mean(1) - np.array((MIDDLE, 0, 0)) * .001; good = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, :2] * c[:, :2]).sum() > 0; return Piece(P if good != flip else P[:, ::-1], mat, smooth=60)
def cloth():
    fine = LEVEL[0] < 2; u = np.linspace(0, 1, pick(240, 128, 56, 28) + 1); z = np.linspace(LOW, HIGH, pick(60, 26, 7, 2)); out = [sheet_(u, z, 0, "wrap_cloth"), sheet_(u, z, -2.4, "felt_black", True)]
    for e, way in ((LOW, 1), (HIGH, -1)):
        q, n = sleeve(u, e + 3.9 * way, -1.2); out.append(hose(q, .001, "tape_cloth", section=rounded2(np.array([(-1.95, -4.5), (1.95, -4.5), (1.95, 4.5), (-1.95, 4.5)]), 1.2, pick(5, 3, 1, 1)), up=(0, 0, 1), exact=True, ends=False, smooth=50))
        if fine: out.append(stitched(*sleeve(np.linspace(0, 1, 400), e + 6.9 * way, .76), "thread_cord_grey", closed=False))
    a, b = -.215, .045; f = np.linspace(a, b, pick(60, 34, 14, 8)); h = 2.1 * np.clip((f - a) / .03, 0, 1) ** .6 + .02; y = np.linspace(LOW + 9.4, HIGH - 9.4, len(z)); out.append(sheet_(f, y, h, "wrap_cloth"))  # one end of the cloth lies over the other
    for e in (y[0], y[-1]): g = np.stack([sleeve(f, e, 0 * h - .3)[0], sleeve(f, e, h)[0]], 1); P = quads(g)[0]; out.append(Piece(P if np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0])[2] * (e - 28) > 0 else P[:, ::-1], "wrap_cloth"))
    out.append(hose(sleeve(b, y, 1.1)[0], .001, "tape_cloth", section=rounded2(np.array([(-1.5, -3.4), (1.5, -3.4), (1.5, 3.4), (-1.5, 3.4)]), .9, 3), up=(0, 1, 0), exact=True, smooth=50))
    if fine: out += [stitched(*sleeve(b + k, y, 2.62), "thread_cord_grey") for k in (-.0075, .0075)]
    return out
def eight(w, h, c, less=0.): w, h, k = w / 2 - less, h / 2 - less, c - less * .586; return mm([(-w + k, -h), (w - k, -h), (w, -h + k), (w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k)])
def pad():
    """The rubber plate that is sewn onto the cloth, with the round socket of the arm."""
    fine = LEVEL[0] < 2; G = rounded2(eight(50, 122, 13), .0032, 6); out = [loft(G, [(0, -4.2), (0, -1.1), (.35, -.35), (1.1, 0)], "plate_rubber")]
    if fine: L = rounded2(eight(50, 122, 13, 2.7), .0026, 8); out.append(stitched(np.insert(L, 1, .00002, axis=1), np.tile((0, 1., 0), (len(L), 1)), "thread_cord_teal", closed=True))
    N, R = 17, 15; put = lambda u, v, h: np.stack(np.broadcast_arrays((u / N - .5) * 35., h * .44 + .02, (v / R - .5) * 30.9), -1) * .001; P = bamboo(N, R, put) if fine else quads(put(*np.meshgrid((0, N), (0, R), indexing="ij"), .5))[0]; out.append(Piece(P if np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1].sum() > 0 else P[:, ::-1], "grip_rubber", smooth=70).move(*mm(0, 0, 36.5)))
    out += [on_flat(mark(9.5), 0, 0, -30.5), on_flat(letters("REKALA", 3.2, track=1.32), 0, 0, -43.5)]; ring_ = lathe([(17.4, -.3), (17.4, 3.0), (16.4, 4.2), (13.7, 4.2), (13.5, 3.9), (13.5, .5), (0, .5)], "anodized_graphite", 72, .15); out.append(ring_)
    if fine: out += [plate(rect(.5, 1.5, .1, (0, 15.1)), .0042, .0043, "ring_teal" if i == 0 else "print_white", 0).turn(30 * i, (0, 1, 0)) for i in range(12)]
    return on(bag(*out), FRONT, FACE, 0, ARM)
# ---------------------------------------------------------------- arm and wheel
def arm():
    f = join(.0014, rod(mm(FACE + .9, 0, ARM), mm(FACE + 4.9, 0, ARM), .0131, edge=.0007), slab(poly(eight(13.6, 13.6, 4), .0006), .002, .0168, .0008).to(mm(FACE, 0, ARM), *FRONT), block(mm(-42, 0, ARM), mm(6.5, 4.2, 5.4), .0006), rod(mm(PIVOT, -4.2, ARM), mm(PIVOT, 4.2, ARM), .0092, edge=.0006)); f = cut(.0002, f, *(block(mm(-30, x, ARM), mm(15, 10, 14), 0) for x in (14.2, -14.2)))  # flat sides, so that it turns freely in the fork
    out = [solid_(cut(.0002, f, rod(mm(PIVOT, -9, ARM), mm(PIVOT, 9, ARM), .0026)), .00042, "anodized_black", 14000)]
    if LEVEL[0] < 2: out += [on(lathe([(11.6, 4.9), (11.5, 5.05), (10.9, 5.05), (10.8, 4.9)], "steel_bright", 64, .04), FRONT, FACE, 0, ARM), on(plate(pill(1.2, 1.2, (0, 12.1)), .0049, .0050, "ring_teal", 0), FRONT, FACE, 0, ARM)]
    return bag(*out)
def wheel():
    n = 48; t = np.arange(n * 4) * 2 * np.pi / (n * 4); G = np.c_[np.cos(t), np.sin(t)] * np.tile((10.4, 10.4, 9.96, 9.96), n)[:, None] * .001 if LEVEL[0] < 2 else ring2(.0103, 48)
    out = [on(loft(G, [(.5, 10.6), (0, 11.1), (0, 15.9), (.6, 16.5)], "steel_bright", low=True, smooth=30), RIGHT, PIVOT, 0, ARM), on(lathe([(5.6, 9.2), (5.6, 10.7)], "steel_bright", 40, .1), RIGHT, PIVOT, 0, ARM), on(lathe([(2.4, -9), (2.4, 9.4)], "steel_bright", 24, 0), RIGHT, PIVOT, 0, ARM)]
    if LEVEL[0] < 2: out += [on(lathe([(6.6, 16.5), (6.5, 16.62), (6.0, 16.62), (5.9, 16.5)], "ring_teal", 48, .03), RIGHT, PIVOT, 0, ARM)]
    return bag(*out, screw(mm(PIVOT, -9.3, ARM), (0, -1, 0), .0105, .0024, "steel_bright", .5, .7, "dome"))
# ---------------------------------------------------------------- the cradle
OUT, IN = -2.9, -.45                                     # how much wider than the handle its outside and its inside are
def eightfold(less): return poly(octagon(less=less), CORNER - less * .001)
def slope_(): return half(mm(-18, 0, 48.6), (.24, 0, 1))
def cradle():
    fine = LEVEL[0] < 2; inner = slab(eightfold(IN), 0, .09, 0, "z"); wall = cut(.0004, within(.0010, slab(eightfold(OUT), -.0028, .055, .0012, "z"), slope_()), inner); wall = cut(.0006, wall, block(mm(31.5, 0, 53), mm(25, 40, 50), 0))  # the front stays open; a low sill keeps the foot in place
    if fine:
        bed = eightfold(OUT + .95); wall = cut(.0002, wall, Field(lambda s, x, z: np.maximum(np.maximum(-bed(s, x), np.abs(z - .02555) - .01595), np.maximum(s - .0036, .0098 - np.abs(x))), mm(-22, -26, 8), mm(4, 26, 43)))
        wall = cut(.0004, wall, slab(box_(16.4, 9.6, 2.6), -.01, .012).to(mm(-17, 0, 5.2), *BACK), rod(mm(0, 0, -6), mm(0, 0, 2), .0086), slab(box_(10.4, 7.2, 2.4), -.006, .012).to(mm(1.7, -21.5, 5.6), *LEFT))
    ears = join(.0010, block(mm(-21.4, 0, ARM), mm(3.4, 10.4, 10.4), .0016), *(q for x in (6.9, -6.9) for q in (rod(mm(PIVOT, x - 2.2, ARM), mm(PIVOT, x + 2.2, ARM), .0095, edge=.0005), block(mm(-28.6, x, ARM), mm(6.4, 2.2, 9.4), .0005)))); ears = cut(.0002, ears, rod(mm(PIVOT, -14, ARM), mm(PIVOT, 14, ARM), .0026), rod(mm(PIVOT, -4.7, ARM), mm(PIVOT, 4.7, ARM), .0101), slab(eightfold(OUT + .6), -.01, .09, 0, "z"))
    pins = [q for z in ((12.9, 16.8), (37.6, 41.5)) for q in (rod(mm(*HINGE, z[0]), mm(*HINGE, z[1]), .0025, edge=.0004), block(mm(HINGE[0] - 2.2, HINGE[1] - 1.7, sum(z) / 2), mm(2.2, 1.4, 1.95), .0003))]; catch = rod(mm(-4.4, -22.9, 22.6), mm(-4.4, -22.9, 31.8), .0010, edge=.0003)
    out = [solid_(join(.0008, join(.0012, wall, ears), *pins, catch), .00044, "shell_graphite", 52000), *(on(plate(rect(10, 26, 2.2), 0, .0004, "grip_rubber", .0002), way, 0, x, 25) for way, x in ((LEFT, WIDE - IN), (RIGHT, -WIDE + IN)) if fine)]
    G = rounded2(octagon(less=OUT + (.52 if fine else -.05)), CORNER - OUT * .001, 8) * 1000
    for way in (1, -1): q = G[(G[:, 0] < 3.0) & (G[:, 1] * way > 10.2)]; q = q[np.argsort(q[:, 0])]; q = np.vstack([q, (3.4, q[-1, 1])]); out.append(woven(q, 9.8, 41.3))
    if fine: out += [on(plate(pill(9., .75), -.0002, .00012, "ring_teal", .00005), BACK, -DEEP + OUT, 0, 14.4), on(lathe([(1.0, 12.4), (1.0, 42.0)], "steel_bright", 16, .1), TOP, *HINGE, 0)]
    return bag(*out)
def gate():
    """The bar in front of the grip, with a tongue that snaps over the left side of the cradle."""
    f = cut(.0003, within(.0004, slab(eightfold(OUT), .0172, .0372, .0008, "z"), half(mm(6.95, 0, 0), (-1, 0, 0))), slab(eightfold(IN), -.01, .09, 0, "z")); f = join(.0006, f, rod(mm(*HINGE, 17.2), mm(*HINGE, 37.2), .0025, edge=.0004), block(mm(HINGE[0] + 1.9, HINGE[1] - 1.7, 27.2), mm(1.1, 1.3, 9.9), .0003), block(mm(2.2, -24.35, 27.2), mm(5.8, .85, 6.4), .0006), block(mm(8.6, -23.6, 27.2), mm(1.6, 1.4, 6.4), .0005), *(rod(mm(s, -25.1, 22.6), mm(s, -25.1, 31.8), .00045) for s in (-2.4, -1.1, .2) if LEVEL[0] < 2))
    out = [solid_(f, .00042, "anodized_graphite", 22000), on(mark(8.4), FRONT, DEEP - OUT, 0, 27.2), on(plate(rect(20, 14, 2.2), 0, .0004, "grip_rubber", .0002), BACK, DEEP - IN, 0, 27.2)]
    if LEVEL[0] < 2: out.append(on(plate(pill(1.5, 1.5), -.0002, .00012, "ring_teal", .00004), LEFT, 4.2, -25.2, 27.2))
    return bag(*out)
def build():
    up = lambda p: p.move(*mm(0, 0, LIFT)); at = lambda s, x, z: (s, x, z + LIFT)
    return [("mount", None, up(bag(*cloth(), pad())), (0, 0, 0)), ("arm", "mount", up(arm()), at(FACE, 0, ARM)), ("wheel", "arm", up(wheel()), at(PIVOT, 0, ARM)), ("cradle", "arm", up(cradle()), at(PIVOT, 0, ARM)), ("gate", "cradle", up(gate()), at(*HINGE, ARM))]
VIEWS_ = ((-34, 18), (62, 14), (148, 20), (-90, 8))
if __name__ == "__main__": release(NAME, "Backpack strap mount for a pocket camera", "sewn sleeve, tilting arm with a knurled wheel, cradle with a gate", build, VIEWS_)
