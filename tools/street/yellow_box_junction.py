"""A crossing of two one-way city streets with three lanes: a yellow box with its diagonals, dotted lines for people on foot, stop lines and arrows, manhole covers, and four rounded corners with black and white kerb stones, pavers, and tactile tiles. Its arms fit the city roads whose kerbs are 11 m apart."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from paved import *
KERB, R, END, BACK = 5.50, 4.50, 15., 8.20  # half an arm, the radius of the corners, half the length of the piece, and the back of the footpaths
C, IN = KERB + R, .155
road = lambda P: -.015 * np.minimum(np.abs(P[:, 0]), np.abs(P[:, 1]))
Z = -.015 * KERB + .150  # top of the kerb
def from_kerb(P):
    """How far a place on the footpath is away from the back of the kerb."""
    u, v = np.abs(P[:, 0]), np.abs(P[:, 1]); return np.where((u < C) & (v < C), R - IN - np.hypot(C - u, C - v), np.minimum(u, v) - KERB - IN)
walk = lambda P: Z - .002 + .012 * np.clip(from_kerb(P), 0, 3)
K = dict(wear=.42, show=.55, dust=.16, tar=("#3b3a39", "#5c5a55"), film="#4a4946", sizes=((.0140, .16), (.0098, .42), (.0068, .68), (.0045, .85)), seed=83)
HOLES = [(3.35, -8.55), (-3.2, 1.1)]
def shades():
    a, b = (traffic((-3.45, 0., 3.45), 2 * END, 2 * END, 91 + i, .09, .10) for i in (0, 1)); m, n = patches(2 * END, 2 * END, 1.3, 95, 4), patches(2 * END, 2 * END, .16, 96, 3)
    def asphalt_(P): v = ss(np.abs(P[:, 1]) - np.abs(P[:, 0]), -3., 3.)[:, None]; Q = np.c_[P[:, 1], P[:, 0], P[:, 2]]; edge = ss(np.minimum(np.abs(P[:, 0]), np.abs(P[:, 1])), KERB - .7, KERB); return (a(P) * v + b(Q) * (1 - v)) * np.clip(1 - .15 * ss(m(P), .1, 1.1) - .22 * edge - .04 * n(P), .3, 1)[:, None] * (1, .995, .985)
    SHADE.update(asphalt=asphalt_, pavers=lambda P: np.clip(.93 - .13 * m(P) - .06 * n(P) - .16 * ss(from_kerb(P), .35, 0), .3, 1)[:, None] * (1, .99, .96), tactile=lambda P: np.clip(.94 - .10 * m(P) - .06 * n(P), .3, 1)[:, None] * np.ones(3))
def paint():
    lay("asphalt", **K); stripe("road_white", "#e2e2de", .26, .0018, .45, **K); stripe("road_yellow", "#e7ad1b", .26, .0020, .45, **K); cast("kerb_white", 1., 2., "#dcd9d0", flake=.34, scrape=.55, old=.75, seed=3); cast("kerb_black", 1., 2., "#2a2a2b", flake=.30, scrape=.5, old=.55, seed=5); cast("mortar", 1., 1., tones=("#4b4740", "#6c665c"), worn=.1, dirt=.5, seed=7)
    surface("pavers", 2.4, 2.4, lambda w: pavers(w, (.4, .4), tones=("#a59f92", "#c9c3b5"), worn=.42, dirt=.42, stain="#6b6656", pore=.9, seed=8)); surface("tactile", 1., 1., lambda w: cement(w, ("#c0902a", "#dbb04a"), .22, .36, pore=.8, stain="#6d5a30", seed=12), 1024 * SHARP / 2); surface("pit", .5, .5, lambda w: cement(w, ("#1b1a18", "#2c2a27"), .1, .8, seed=9), 512 * SHARP / 4); metal("iron", "#4a4643", rust=.40, dirt=.55, metal=.6, seed=2); cut_skin(); earth(); leaf_skins(); shades()
def corner(r): a = np.radians(np.linspace(180, 270, pick(40, 14, 6, 3))); return np.c_[C + r * np.cos(a), C + r * np.sin(a)]
def lines(k):
    """The white and yellow paint of one arm, drawn for the arm towards -y. Drivers come in from the south and the east."""
    dots = lambda y, n: [[box2(i * .62 - .16, y - .065, i * .62 + .16, y + .065)] for i in range(-n, n + 1)]; white = dots(-7.5, 9) + dots(-9.6, 8) + [[box2(x - .055, -6.9, x + .055, -5.8)] for x in (-1.72, 1.72)]; yellow = [[box2(x - .05, -END, x + .05, -10.35)] for x in (-5.16, -4.93, 4.93, 5.16)]
    if k < 2: white += [[box2(-4.75, -10.65, 4.75, -10.35)]] + [[box2(x - .055, -END, x + .055, -10.80)] for x in (-1.72, 1.72)] + arrow((-3.32, -14.5), 3.3, "straight left") + arrow((0., -14.5), 3.3, "straight") + arrow((3.32, -14.5), 3.3, "straight right")
    else: white += [[box2(x - .055, -13., x + .055, -11.)] for x in (-1.72, 1.72)]
    f = SPIN[k]; return [[f(l) for l in g] for g in white], [[f(l) for l in g] for g in yellow]
def kerbs(k, na, nb):
    """One corner: a straight row, the arc, and another straight row; na, nb = the number of their stones, so that black and white go on in the next piece."""
    long, arc = END - C, math.pi / 2 * R; bw, wb = ("kerb_black", "kerb_white"), ("kerb_white", "kerb_black"); o = dict(z=Z - .150, high=.150); return bag(kerb(KERB, 1, C, END, bw, long / na, seed=k * 9 + 1, **o), rounded(kerb(0, 1, 0, arc, wb, arc / 14, seed=k * 9 + 2, **o), (C, C), R, 180, -1), kerb(KERB, 1, -END, -C, wb if nb % 2 else bw, long / nb, seed=k * 9 + 3, **o).turn(90, (0, 0, 1))).turn(90 * k, (0, 0, 1))
def build():
    ring = np.concatenate([np.r_[f([(-KERB, -END), (KERB, -END)]), f(np.c_[corner(R)[:, 0], -corner(R)[:, 1]])] for f in SPIN]); d = Deck(ring, "asphalt", road, (M, M), pick(.18, .45, 1.2, 4.), (END, END), [round_(x, y, .345) for x, y in HOLES])
    b, w, s = 5.0, .20, .125; k = b - w; d.mark([[np.array([(-b, -b), (b, -b), (b, b), (-b, b)], float), *(f([(-k + s, -k), (k - s, -k), (0, -s)])[::-1] for f in SPIN)]], "road_yellow", (1., M))
    for i in range(4): white, yellow = lines(i); d.mark(white, "road_white", (1., M)); d.mark(yellow, "road_yellow", (1., M))
    out = [d.build(), *(manhole(x, y, road, turn=t) for (x, y), t in zip(HOLES, (15, 52)))]; out += [kerbs(i, *n) for i, n in enumerate(((11, 10), (10, 10), (10, 11), (11, 11)))]
    for i, f in enumerate(SPIN):
        P = lambda e: f(np.r_[[(BACK, END), (KERB + e, END)], corner(R - e), [(END, KERB + e), (END, BACK), (BACK, BACK)]]); spots = [(6.3, 7.9, 2, 5), (7.9, 6.3, 5, 2)]; holes = [f(box2(x, y, x + .3 * nx, y + .3 * ny)) for x, y, nx, ny in spots]; out += [Deck(P(IN), "pavers", walk, (2.4, 2.4), pick(.16, .45, 1.2, 4.), (END, END), holes).build(), Deck(P(IN - .05), "mortar", lambda Q: walk(Q) - .022, (1., 1.), 1.5, (END, END)).build()]
        for h in holes: lo, hi = h.min(0), h.max(0); nx, ny = np.round((hi - lo) / .3).astype(int); out.append(tactile(lo[0], lo[1], nx, ny, walk, seed=i))
        out += [cut(f([(END, BACK), (BACK, BACK), (BACK, END)]), walk, "soil_cut", -.55)] + [cut(f([(a, -END), (c, -END)]), h, m, -.55) for a, c, h, m in ((-BACK, -KERB - .15, walk, "soil_cut"), (-KERB - .15, -KERB, lambda Q: 0 * Q[:, 0] + Z - .249, "road_cut"), (-KERB, KERB, road, "road_cut"), (KERB, KERB + .15, lambda Q: 0 * Q[:, 0] + Z - .249, "road_cut"), (KERB + .15, BACK, walk, "soil_cut"))]
    q = np.random.default_rng(6); n = pick(150, 70, 16, 4); a = np.radians(q.uniform(180, 270, n)); r = R + q.uniform(.03, .35, n); F = np.c_[C + r * np.cos(a), C + r * np.sin(a)]; F = np.concatenate([f(p) for f, p in zip(SPIN, np.array_split(F, 4))]); out.append(fallen(np.c_[F, road(F)], 4, (.03, .065))); return bag(*out)
def street(long=12.):
    """The street goes on behind the crossing: only for the photos."""
    LEVEL[0] = 1; d = Deck(box2(-KERB, END, KERB, END + long), "asphalt", road, (M, M), .45, (KERB, 99.)); d.mark([[box2(x - .055, END + a, x + .055, END + a + 2)] for x in (-1.72, 1.72) for a in (2., 8.)], "road_white", (1., M)); d.mark([[box2(x - .05, END, x + .05, END + long)] for x in (-5.16, -4.93, 4.93, 5.16)], "road_yellow", (1., M)); return bag(d.build(), *(kerb(s * KERB, s, END, END + long, z=Z - .150, high=.150, seed=5 + s) for s in (-1, 1)), *(Deck(box2(a, END, b, END + long), "pavers", walk, (2.4, 2.4), .45, (99., 99.)).build() for a, b in ((-BACK, -KERB - IN), (KERB + IN, BACK))))
def STAGE_(size, wh):
    k = horizon(size, wh, crossing=True, clouds=.60, light=.34); shades(); s = street()
    for i in range(4): o = to_object(f"_street{i}", s); o.rotation_euler.z = math.pi / 2 * i; again(o, 24, 0, 12.)
    z = float(walk(np.array([(BACK, 12.)]))[0]) - .004; m = country("_land", ("#77794f", "#a09a74")); [ground("_land", (min(a, b), min(c, d), max(a, b), max(c, d)), z, m) for a, b in ((BACK - .02, 3000.), (-BACK + .02, -3000.)) for c, d in ((BACK - .02, 3000.), (-BACK + .02, -3000.))]; import large; large.coloured([o for o in bpy.context.scene.objects if o.name.startswith("_street")]); return k
VIEWS, STAGE = ((15, 15, .3, 2., 0, 24), (28, 24)), STAGE_
CLOSE = (12, 30, 3.2, -8.45, 0, 2.)
if __name__ == "__main__":
    from release import release
    release("yellow_box_junction", "street", "Yellow box junction (persimpangan kotak kuning)", paint, build, ((24, 34, 0, 0, 0, 52), (0, 26, 0, 0, 0, 48), (0, 62, 0, 0, 0, 52), (-38, 28, 6.4, 6.4, 0, 9)), style="a yellow box, guide lines, arrows, rounded kerbs, pavers, tactile tiles, and manhole covers")
