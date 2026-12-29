"""Golf bag of the invented brand RANTARA: RANTARA Padang. White with black seams, a print of kawung, the old Javanese pattern of palm fruits, on two of its pockets, a padded strap, and a towel in lurik stripes.
Nodes: body > strap; > towel, which swings on its ring (Y axis).
    blender -b -P tools/gear/golf_bag.py -- assets"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
from luggage import *
NAME, SKIN, DARK = "golf_bag", "leather_white", "leather_black"
MATERIALS.update({SKIN: ("#dcdad2", 0, .46, {}), DARK: ("#17181a", 0, .48, {}), "velour_cloth": ("#55595c", 0, .96, {}), "print_kawung": ("#1b1c1e", 0, .5, {}), "lurik_cloth_indigo": ("#1d2a3c", 0, .92, {}), "lurik_cloth_cream": ("#d8c9a4", 0, .92, {}), "lurik_cloth_rust": ("#7c3322", 0, .92, {})})
DEEP, WIDE, BEND, TOP_ = 226., 246., 92., 812.           # the tube: from front to back, from side to side, the radius of its edges, and where the collar begins
def lean(p):
    """The upper end is cut at an angle: it is higher on the side of the strap."""
    q = p.copy(); q.P[..., 2] -= .20 * q.P[..., 0] * ease((q.P[..., 2] * 1000 - 700) / 130); return q
def ring_(z, grow=0.): G = rect(WIDE + 2 * grow, DEEP + 2 * grow, BEND + grow, n=22) * 1000; return np.stack([-G[:, 1], G[:, 0], np.full(len(G), float(z))], 1)  # once around the tube at a height, in millimetres (s, x, z)
def wall(line, mat, smooth=60, inside=False):
    """A surface around the tube: line = [(how far out, height), ...]."""
    g = np.stack([ring_(z, d) for d, z in line]); g = np.concatenate([g, g[:, :1]], 1); P = quads(g * .001)[0]; c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.array(line, float); t = np.diff(a, axis=0); out = np.c_[t[:, 1], -t[:, 0]]; k = np.repeat(np.arange(len(t)), g.shape[1] - 1); k = np.r_[k, k]; side = unit(c * (1, 1, 0)); s = (n * (side * out[k, :1] + np.array((0, 0, 1.)) * out[k, 1:])).sum() * (-1 if inside else 1); return Piece(P if s > 0 else P[:, ::-1], mat, smooth=smooth)
def tube():
    """The tube with its seams, the boot below, and the collar above."""
    heights = np.linspace(46, TOP_, pick(60, 16, 5, 2)); give = lambda z: .5 * np.sin(z / 61.) * np.sin(np.pi * (z - 46) / (TOP_ - 46)); out = [wall([(give(z) - 1.2 + 2.6 * (z / TOP_), z) for z in heights], SKIN)]
    out.append(wall(pick([(-26, 0), (-9, 0), (-4, 1.2), (0, 5), (1.8, 10), (2.4, 16), (2.4, 17.2), (3.8, 17.8), (3.8, 21), (2.4, 21.6), (2.4, 25.4), (3.8, 26), (3.8, 29.2), (2.4, 29.8), (2.4, 45), (1.8, 47.4), (.6, 48.6), (-2.5, 49)], [(-26, 0), (-8, 0), (0, 5), (2.4, 16), (3.8, 18), (3.8, 21), (2.4, 21.6), (2.4, 25.4), (3.8, 26), (3.8, 29.2), (2.4, 30), (2.4, 46), (-2.5, 49)], [(-26, 0), (-7, 0), (2.4, 14), (2.4, 47), (-2.5, 49)], [(-20, 0), (2.4, 10), (2.4, 48)]), "rubber_black", 38)); out.append(on(plate(rect(WIDE - 50, DEEP - 50, BEND - 25), -.001, 0, "rubber_black", 0), BOTTOM, 0, 0, 0))
    collar = pick([(-1, TOP_ - 14), (2.2, TOP_ - 13.4), (3.4, TOP_ - 12), (4.2, TOP_ - 4), (6.4, TOP_ + 8), (7.6, TOP_ + 22), (7.8, TOP_ + 38), (6.6, TOP_ + 45), (3.6, TOP_ + 49.4), (-.5, TOP_ + 50.6), (-4.6, TOP_ + 49.4), (-7.4, TOP_ + 45.6), (-8.6, TOP_ + 40), (-8.8, TOP_ + 12)], [(-1, TOP_ - 14), (3.4, TOP_ - 12), (4.4, TOP_ - 2), (7.6, TOP_ + 22), (7.6, TOP_ + 40), (3.6, TOP_ + 49.4), (-3.6, TOP_ + 49.4), (-8.6, TOP_ + 41), (-8.8, TOP_ + 12)], [(-1, TOP_ - 14), (7.6, TOP_ + 20), (5, TOP_ + 48), (-6, TOP_ + 48), (-8.8, TOP_ + 12)], [(0, TOP_ - 10), (7, TOP_ + 48), (-7, TOP_ + 48)]); out.append(wall(collar, "trim_dark", 50))
    if LEVEL[0] < 3:  # the seams run up beside the pockets
        for s, x in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            t = math.radians(28); c = np.array((s * (DEEP / 2 - BEND), x * (WIDE / 2 - BEND))); d = np.array((s * math.cos(t), x * math.sin(t))); out.append(hose(np.array([(*(c + d * (BEND + give(z) - .6 + 2.6 * (z / TOP_))), z) for z in np.linspace(48, TOP_ - 10, pick(40, 14, 4))]) * .001, .0024, DARK, n=pick(12, 7, 4), exact=True, smooth=60))
    return bag(*out)
HOLES = [(-62, 46, 52, 54), (0, 46, 58, 54), (62, 46, 52, 54), (-62, -14, 52, 52), (62, -14, 52, 52), (0, -14, 58, 52), (0, -66, 92, 36)]
def dividers():
    """Seven padded wells for the clubs, one of them wide for the putter."""
    G = rect(WIDE - 16, DEEP - 16, BEND - 8); holes = [rect(w, h, 13, (x, z), n=6) for x, z, w, h in HOLES]; out = [on(plate([G, *holes] if LEVEL[0] < 3 else G, -.018, 0, "velour_cloth", .0045, 60), TOP, 0, 0, TOP_ + 32)]
    if LEVEL[0] < 3:
        for H in holes: H = H if area(H) > 0 else H[::-1]; g = np.stack([np.insert(smaller(H, d * .001), 1, z * .001, axis=1) for d, z in ((-1, -12), (0, -40), (4, -330))]); g = np.concatenate([g, g[:, :1]], 1); P = quads(g)[0]; c = np.array((*H.mean(0),))[[0, 1]]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = (n[:, [0, 2]] * (c - P.mean(1)[:, [0, 2]])).sum(); out.append(on(Piece(P if s > 0 else P[:, ::-1], "velour_cloth", smooth=60), TOP, 0, 0, TOP_ + 32)); out.append(on(plate(smaller(H, .004), -.331, -.330, DARK, 0), TOP, 0, 0, TOP_ + 32))
    return bag(*out)
def bin_(w, h, deep, back, r=24., mat=SKIN):
    """A stiff pocket: drawn flat, back = how far its side walls go into the tube; black cords along its edges."""
    G = rect(w, h, r); line = pick([(0, -back), (0, deep - 15), (.5, deep - 11), (2.1, deep - 7), (4.8, deep - 3.9), (8.6, deep - 1.7), (13.6, deep - .5), (22, deep), (min(w, h) * .3, deep + 1.4)], [(0, -back), (0, deep - 14), (1.6, deep - 8), (5, deep - 3.7), (12, deep - .7), (24, deep + .2), (min(w, h) * .3, deep + 1.4)], [(0, -back), (0, deep - 13), (4, deep - 3.8), (16, deep)], [(0, -back), (2, deep)]); out = [loft(G, line, mat, smooth=62)]
    if LEVEL[0] < 3: c = shrink(G if area(G) > 0 else G[::-1], .0036); out.append(hose(np.insert(np.vstack([c, c[:1]]), 1, (deep - 4.6) * .001, axis=1), .0021, DARK, n=pick(12, 7, 4), exact=True, ends=False, smooth=60, up=(0, 1, 0)))
    return bag(*out)
def kawung(w, h, unit_, mat="print_kawung"):
    """The pattern of four palm fruits around a point, printed: lying and standing ovals that touch each other, with a line in each. Drawn flat around the middle."""
    if LEVEL[0] > 2: return bag()
    nx, nz = int(w / unit_), int(h / unit_); a, b = unit_ * .318, unit_ * .158; t = np.linspace(0, 2 * np.pi, pick(32, 20, 8, 6), endpoint=False); pointed = lambda t: np.c_[a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .94, b * np.sin(t)]; G = pointed(t) * .001; I = np.array([(-a * .56, 0), (0, .7), (a * .56, 0), (0, -.7)]) * .001; one = plate([G, I[::-1]] if LEVEL[0] < 2 else G, 0, .00022, mat, 0); out = []
    for i in range(nx):
        for k in range(nz):
            c = np.array(((i - (nx - 1) / 2) * unit_, (k - (nz - 1) / 2) * unit_))
            for q in range(4): d = np.array((math.cos(math.radians(45 + q * 90)), math.sin(math.radians(45 + q * 90)))) * unit_ * .3535; out.append(one.turn(-(45 + q * 90), (0, 1, 0)).move(*mm(c[0] + d[0], 0, c[1] + d[1])))
            if LEVEL[0] < 2: out += [plate(ring2(.0012, 10, (c + d) * .001), 0, .00022, mat, 0) for d in ((0, 0), (unit_ / 2, 0), (0, unit_ / 2)) if d == (0, 0) or (i < nx - 1 and d[0]) or (k < nz - 1 and d[1])]
    return bag(*out)
def pockets():
    """Three pockets in front, a tall one on the left, and one for drinks on the right."""
    s, x = DEEP / 2, WIDE / 2; F = lambda p, z, o=0.: on(p, FRONT, s + o, 0, z); out = [F(bin_(206, 168, 74, 40), 142), F(bin_(196, 366, 58, 38), 424), F(bin_(150, 112, 24, 22, 20), 684), on(bin_(128, 470, 40, 34), LEFT, -8, -x, 330), on(bin_(128, 230, 46, 34), RIGHT, -8, x, 210)]
    if LEVEL[0] < 3: out += [F(kawung(168, 112, 28), 126, 75.7), F(kawung(168, 224, 28), 366, 59.7), F(closure(156), 200, 75.6), F(closure(150, -1), 566, 59.5), F(closure(108), 716, 25.4), on(closure(92), LEFT, -8, -x - 41.5, 528), on(closure(92, -1), RIGHT, -8, x + 47.5, 300)]
    if LEVEL[0] < 2: out += [F(mark(44., DARK, .5), 516, 59.6), F(letters("RANTARA", 13., DARK, track=1.3, thick=.4), 490, 59.7), F(mark(36., DARK, .5), 672, 25.2), on(letters("RANTARA", 30., "print_dark", track=1.12, thick=.3).turn(90, (0, 1, 0)), RIGHT, 0, x + 1.05, 560), *(on(plate(rect(3.2, 396, 1.2), 0, .0004, "print_dark", 0), RIGHT, q, x + 1., 560) for q in (-20, 20))]
    return bag(*out)
def strap():
    """The padded strap on the back with its two rings."""
    s = -DEEP / 2; q = [(s - 5, 0, 772), (s - 22, 0, 752), (s - 62, 0, 690), (s - 90, 0, 570), (s - 74, 0, 448), (s - 26, 0, 372), (s - 5, 0, 350)]; pad = [(s - 58, 0, 710), (s - 83, 0, 640), (s - 91, 0, 570), (s - 85, 0, 500), (s - 65, 0, 434)]; out = [band(q, (0, 1, 0), 34, 2.8, DARK, 9), band(pad, (0, 1, 0), 66, 13, DARK, 9, taper=(.6, .92, 1, 1, 1, .92, .6), smooth=70), band(np.array(pad) - (5.4, 0, 0), (0, 1, 0), 40, 5, SKIN, 9, taper=(.5, .9, 1, 1, 1, .9, .5))]
    for z in (776, 346): out += [on(loft(rect(44, 40, 8), [(0, -8), (0, 1.6), (.5, 2.6)], DARK), BACK, s, 0, z), ring(44, 20, 2.6, "steel_bright").to(mm(s - 6, 0, z), (0, 1, 0), (-1, 0, 0), (0, 0, 1)), *([on(stud(4.4, mat="steel_bright"), BACK, s - 2.2, e * 14, z + 12) for e in (-1, 1)] if LEVEL[0] < 2 else [])]
    return bag(*out)
STRIPE = [("lurik_cloth_indigo", 13), ("lurik_cloth_cream", 1.6), ("lurik_cloth_indigo", 2.6), ("lurik_cloth_cream", 1.6), ("lurik_cloth_indigo", 9), ("lurik_cloth_rust", 5), ("lurik_cloth_cream", 1.4), ("lurik_cloth_rust", 5), ("lurik_cloth_indigo", 9), ("lurik_cloth_cream", 1.6)]
def towel():
    """A small towel that is pulled through a ring and falls in folds. Zero = the middle of the ring."""
    w = np.array([q for _, q in STRIPE]); edge = np.r_[0, np.cumsum(np.tile(w, 4))]; names = [m for m, _ in STRIPE] * 4; W = edge[-1]; u, m = [0.], []
    for a, b, k in zip(edge, edge[1:], names): n = max(1, int(round((b - a) / pick(2.2, 5.5, 14, 60)))); u += list(a + (b - a) * np.arange(1, n + 1) / n); m += [k] * n
    u = (np.array(u) - W / 2) / (W / 2); down = np.r_[np.linspace(0, 40, pick(14, 6, 3, 1), endpoint=False), np.linspace(40, 330, pick(44, 12, 4, 2))]; open_ = (.16 + .30 * ease(down / 190.) + .06 * (down / 330.))[:, None]; fold = (13. * ease(down / 70.))[:, None] * (1 - .35 * (down / 330.))[:, None]; x = open_ * u[None] * W / 2 * 1.12; s = fold * np.sin(u[None] * 9.4 + .6 + down[:, None] / 260.) + 3 * np.sin(down[:, None] / 48.) * (down[:, None] / 330.); g = np.stack([s, x, np.broadcast_to(-down[:, None] - 9, x.shape)], -1); out = []
    for e in (1, -1): h = g.copy(); h[..., 0] += e * 1.1; P = quads(h.transpose(1, 0, 2) * .001)[0]; k = np.repeat([solid.number(q) for q in m], len(down) - 1); k = np.r_[k, k]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); out.append(Piece(P if n[:, 0].sum() * e > 0 else P[:, ::-1], k, smooth=70))
    knot = [band([(2.4, 0, -34), (5, 0, -14), (4, 0, 2), (0, 0, 5.4), (-4, 0, 2), (-5, 0, -14), (-2.4, 0, -36)], (0, 1, 0), 30, 3, "lurik_cloth_indigo", 6)]; return bag(*out, *knot)
def build():
    body = bag(tube(), dividers(), pockets(), on(ring(30, 30, 2.6, "steel_bright"), LEFT, 62, -WIDE / 2 + 2, TOP_ - 32), on(loft(rect(24, 34, 6), [(0, -9), (0, 7), (.6, 8.4), (2, 9)], DARK), LEFT, 62, -WIDE / 2 + 13, TOP_ - 14), handle(mat=DARK, cap="trim_dark").to(mm(-DEEP / 2, 0, 200), (0, 0, 1), (-1, 0, 0), (0, 1, 0))); hang = (62, -WIDE / 2 - 2, TOP_ - 46)
    t = towel().to(mm(*hang), (0, -1, 0), (1, 0, 0), (0, 0, 1)); return [("body", None, lean(body), (0, 0, 0)), ("strap", "body", lean(strap()), (0, 0, 776)), ("towel", "body", lean(t), hang)]
VIEWS_ = ((-34, 14), (148, 14), (-10, 52), (60, 8))
if __name__ == "__main__": release(NAME, "Golf bag", "white with a kawung print, seven wells, a padded strap, and a lurik towel, invented brand", build, VIEWS_)
