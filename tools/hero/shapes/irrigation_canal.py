"""Concrete water channel, 4 m long, that joins end to end: cast against boards, stained by rain, green where the water licks it, with moss on its edges, two cross beams, and slow murky water.
The walls are one sheet that is folded along the profile: across the plan = around the profile, along the plan = along the channel."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from paddy import *
from plants import garden
LONG, HALF, THICK, HIGH, FLOOR, FOOT, LEVEL_ = 4., .40, .12, .70, .10, .28, .42  # length, half the opening at the top, wall, height, floor, half the floor, water
SIDE = 4.  # the sheet is square: 3.4 m of it are the profile, the rest holds the beams and the cut ends
CORNERS = np.array([(HALF + THICK, 0), (HALF + THICK, HIGH), (HALF, HIGH), (FOOT, FLOOR), (-FOOT, FLOOR), (-HALF, HIGH), (-HALF - THICK, HIGH), (-HALF - THICK, 0)])  # (across, up), from the outside of one wall to the outside of the other
def folded(C, r, n=7):
    """The profile with round corners: (length along it, places, directions out of the concrete, how near a corner is)."""
    P = [C[0]]
    for a, b, c in zip(C, C[1:], C[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); t = r / math.tan(math.acos(np.clip(u @ v, -1, 1)) / 2); p, q = b + u * t, b + v * t; m = b + (u + v) / np.linalg.norm(u + v) * math.hypot(t, r); a0, a1 = (math.atan2(*(x - m)[::-1]) for x in (p, q)); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; P += [m + r * np.array((math.cos(a0 + d * k), math.sin(a0 + d * k))) for k in np.linspace(0, 1, n)]
    P = np.array([*P, C[-1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = np.gradient(P, l, axis=0); N = np.stack([d[:, 1], -d[:, 0]], 1); return l, P, N / np.linalg.norm(N, axis=1, keepdims=True)
L, PROFILE, OUT = folded(CORNERS, .012); AROUND = L[-1]; U0 = -SIDE / 2  # where the profile starts on the sheet
BEND = [float(L[np.argmin(np.hypot(*(PROFILE - c).T))]) for c in CORNERS[1:-1]]  # the edges, along the profile
BEAM = .10; BEAMS = [(-1., -2.0), (1., -1.1)]  # place along the channel, and where its picture starts; .8 m long, .4 m around
BX = U0 + AROUND + .04; EX = BX + .10
PLAN = Plan(SIDE, LONG)
def profile(s): return np.stack([np.interp(s, L, PROFILE[:, k]) for k in (0, 1)], -1), np.stack([np.interp(s, L, OUT[:, k]) for k in (0, 1)], -1)
def height(w):
    """How far the surface lies above or below the plain profile: joints between the boards, holes of air bubbles, broken edges, and what rain has washed out."""
    n = w.noise; s = w.X - U0; (y, z), _ = (np.moveaxis(a, -1, 0) for a in profile(s)); wall = s < AROUND + .02; edge = np.min([np.abs(s - b) for b in BEND], 0); near = ss(edge, .055, .0) * wall; bad = ss(n(.21, 1, 4, .62) + .35 * n(.03, 2, 3), .55, 1.15); chip = near * bad * (z > .5); h = -.0135 * chip * (1 + .4 * n(.02, 3, 3)) + .0011 * n(.35, 4, 3) + .0005 * n(.05, 5, 3)
    return h.astype(F32), chip.astype(F32)
def paint_walls(w):
    n = w.noise; s = w.X - U0; P, N = profile(s); y, z = P[..., 0], P[..., 1]; h, chip = height(w); wall = s < AROUND + .02; up = np.where(wall, N[..., 1], .3); lone = ~wall; inside = np.abs(y) < HALF + .006; spot, mid, small, fine, grit = n(.62, 11, 4, .6), n(.13, 12, 4, .62), n(.030, 13, 3, .62), n(.0075, 14, 3, .6), n(.0022, 15, 2, .6)
    side = wall & (np.abs(N[..., 0]) > .5); down = np.where(y > 0, HIGH - z, HIGH - z) * 1.; board = .115; k = np.floor(down / board + 3); f = down / board + 3 - k; T = np.random.default_rng(5).random((64, 4)); own = np.where(s < AROUND / 2, 0, 20) + np.where(inside, 10, 0) + k.astype(int) % 10; tone = T[own, 0]; seam = ss(np.abs(f - np.round(f)) * board, .0032, .0005) * side; grain = n(.0055, 16, 3, .6, 26.) * .7 + n(.022, 17, 3, .6, 14.) * .6
    c = mix(hexa("#6f6b63"), hexa("#aba599"), np.clip(.50 + .13 * spot + .14 * mid + .08 * small + .06 * fine + .05 * grit + .22 * (tone - .5) * side + .07 * grain * side, 0, 1)); h = h + side * (.00055 * grain + .0010 * (tone - .5)) - .0012 * seam + .00045 * small + .00022 * fine + .00010 * grit; c = c * (1 - .28 * seam)[..., None]
    for size, seed, much in ((.017, 21, .022), (.0085, 22, .055), (.0042, 23, .10)):
        if size * w.px < 3: continue
        a, b, i, _ = w.stones(size, seed, much * (.3 + 1.6 * ss(spot + .5 * mid, -.3, 1.2)) * (1 - chip), .38, True); h = h - a * .8; c = c * (1 - .30 * ss(a, .0, size * .12))[..., None]
    a, b, i, _ = w.stones(.017, 24, ss(chip, .25, .6) * .8, .55); rough = mix(hexa("#8c8579"), hexa("#c4bcab"), np.clip(.5 + .3 * small + .25 * fine, 0, 1)); rough = mix(rough, mix(hexa("#5e5a55"), hexa("#a59a88"), i), b * .85); c = mix(c, rough, ss(chip, .15, .5)); h = h + a * .6 * (chip > .2) + .0010 * fine * chip
    crack = ss(np.abs(n(.75, 25, 5, .58, .5)), .012, .001) * ss(n(.9, 26, 2), .35, .9) * wall; c = c * (1 - .55 * crack)[..., None]; h = h - .0016 * crack; pour = ss(np.abs(np.abs(w.Y) - LONG / 2) + .0015 * small, .0055, .0015) * wall; c = c * (1 - .45 * pour)[..., None]; h = h - .0035 * pour  # the joint at both ends
    # water: rain runs down from the edge, the channel's own water leaves a dark skin, a pale line of lime, and moss
    run = n(.60, 27, 4, .60, .075) + .55 * n(.22, 28, 3, .6, .5); t = down / np.where(inside, .32, .7); crust = ss(n(.42, 36, 5, .62) + .35 * small + .5 * (up > .6) - .5 * t * side, .05, 1.05) * wall; c = mix(c, mix(hexa("#3f3f39"), hexa("#6b6a60"), np.clip(.5 + .3 * small + .3 * fine, 0, 1)), crust * .58); drip = ss(run - .75 * t, .05, 1.10) * side; c = mix(c, hexa("#37372f"), drip * .62); pale = ss(-run - .6 * t, .35, 1.4) * side; c = mix(c, hexa("#cbc4b5"), pale * .38); h = h + .0003 * crust * fine; wave = .010 * n(.35, 29, 3) + .004 * small; line = np.where(inside & wall, z - LEVEL_ + wave, 9.); lick = ss(line, .115, .030); c = mix(c, mix(hexa("#23281a"), hexa("#4c5232"), np.clip(.45 + .3 * mid + .3 * small + .15 * fine, 0, 1)), lick * np.clip(.80 + .15 * mid, 0, 1)); lime = ss(np.abs(line - .118 - .012 * mid), .016, .003) * ss(mid + .5 * small, -.5, .6); c = mix(c, hexa("#d3cdbd"), lime * .55); slime = ss(line, .035, -.02) * ss(n(.09, 30, 4, .62) + .3 * small, -.3, .8); c = mix(c, hexa("#4f6a2a"), slime * .75); h = h + .0009 * slime * (1 + fine)
    mud = ss(np.where(inside & wall, FLOOR + .05 + .02 * mid - z, -1), -.02, .03); c = mix(c, mix(hexa("#3f3525"), hexa("#6b5b41"), np.clip(.5 + .3 * mid + .2 * small, 0, 1)), mud * .9)
    lush = ss(up * .55 + .62 * n(.17, 31, 5, .64) + .50 * ss(chip, .1, .6) + .30 * crack + .9 * pour + .16 * small + .10 * fine, 1.02, 1.28) * wall * (z > LEVEL_ + .04); tuft, hair = n(.0095, 32, 3, .65), n(.0032, 33, 2, .6); green = mix(hexa("#222c12"), hexa("#66702f"), np.clip(.42 + .24 * tuft + .16 * hair + .14 * mid, 0, 1)); c = mix(c, green, lush * .96); h = h * (1 - .6 * lush) + lush * (.0042 + .0026 * tuft + .0010 * hair)
    soil = ss(z + .05 * spot + .03 * mid + .015 * small, .16, .02) * (~inside) * wall; c = mix(c, mix(hexa("#6b5338"), hexa("#9b7f59"), np.clip(.5 + .3 * small + .2 * fine, 0, 1)), soil * .72); dirt = ss(up, .8, .97) * wall * (~inside | (z > .6)) * ss(mid + .5 * small, -.5, .9); c = mix(c, hexa("#6f6a5a"), dirt * .35)
    for size, seed, colour, much in ((.030, 34, "#a9ad96", .16), (.017, 35, "#c0c2ae", .18)):
        d, b, i, _ = w.stones(size, seed, much * (z > .55) * wall * ss(up + mid, -.2, .9), .05, True); c = mix(c, hexa(colour) * (.9 + .1 * fine)[..., None], b * .55 * (1 - lush))
    under = np.where(inside & wall, np.clip((LEVEL_ - z) / .32, 0, 1), 0); c = c * (1 - .45 * under)[..., None]; ro = .88 + .05 * small - .42 * lick * (1 - lush) - .1 * drip; cave = np.where(inside & wall, .55 + .45 * np.clip((z - FLOOR) / (HIGH - FLOOR), 0, 1), 1.) * np.where(~inside & wall, .6 + .4 * ss(z, 0, .16), 1.); cave = np.where(lone, .9, cave); c = c * (.72 + .28 * cave)[..., None]
    q = ring; return c[q].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([cave, np.clip(ro, .25, 1), 0 * ro])[q].astype(np.float16)
def edge_of_water():
    """Half the width of the water at its level."""
    return FOOT + (LEVEL_ - FLOOR) / (HIGH - FLOOR) * (HALF - FOOT)
WATER = Plan(1., LONG)
def paint_water(w):
    """Slow water that carries silt: long ripples, eddies along the walls, lines of dust and foam, and a few leaves that swim along."""
    n = w.noise; b = edge_of_water(); off = b - np.abs(w.X); spot, mid, fine = n(.55, 41, 4, .6, 2.4), n(.10, 42, 4, .6, 2.2), n(.010, 43, 3, .6); deep = ss(off, 0, .15); c = mix(hexa("#59553d"), hexa("#3f4a35"), np.clip(deep * .8 + .2 * spot + .12 * mid, 0, 1)); h = .0011 * n(.16, 44, 3, .5, 1.9) + .00050 * n(.052, 45, 3, .55, 1.5) + .00013 * n(.016, 46, 2, .5, 1.3) + .0004 * n(.05, 47, 3) * ss(off, .09, .0); a = np.clip(.62 + .33 * deep + .04 * mid, 0, .96); ro = .04 + 0 * a
    dust = ss(np.abs(n(.17, 48, 5, .66, 3.4)), .055, .006) * ss(n(.5, 49, 3, .6, 2.) + .4 * mid, .1, .9); c = mix(c, hexa("#a39d84"), dust * .42); ro = ro + .25 * dust; foam, f, i, _ = w.stones(.0075, 50, np.clip(ss(off, .035, .008) * ss(n(.11, 51, 3), .1, .8) * .8 + dust * .10, 0, .8), .35, True); c = mix(c, hexa("#d9d6c8"), f * .55); h = h + foam * .5; ro = ro + .1 * f
    leaf, tone, lie = adrift(w, .24, 52, .34); c = mix(c, tone, leaf); a = np.maximum(a, leaf); ro = mix(ro, .42, leaf); h = h * (1 - leaf) + leaf * lie
    q = ring; return np.dstack([c, a])[q].astype(np.float16), lit(h, w.px).astype(np.float16), np.dstack([1 + 0 * a, np.clip(ro, .03, 1), 0 * a])[q].astype(np.float16)
def paint():
    big = 1024 * SHARP if HERO else 1024
    for name, plan, f, alpha in (("concrete", PLAN, paint_walls, False), ("canal_water", WATER, paint_water, True)): c, n, o = plan.paint(big / LONG, f); skin(name, c.astype(F32), n.astype(F32), o.astype(F32), alpha); del c, n, o
    if not LEVEL[0]: blade_skin(WILD)
def build():
    out = []; w = Window(PLAN, pick(260, 130, 60, 30), pad=0); h, _ = height(w); s_ = sorted({0., AROUND, *np.round(L, 5), *np.arange(0, AROUND, pick(.022, .09, 9, 9))}); keep = [s_[0]]
    for s in s_[1:]: keep += [s] if s - keep[-1] > .0012 or s == s_[-1] else []
    s = np.array(keep); m = pick(182, 40, 2, 1); x = np.linspace(-LONG / 2, LONG / 2, m + 1); S, X = np.meshgrid(s, x); P, N = profile(S); d = look(h, w.px, PLAN, np.stack([S.ravel() + U0, X.ravel()], 1)).reshape(S.shape); d[-1] = d[0]; q = P + N * d[..., None]; V = np.stack([X, q[..., 0], q[..., 1]], -1).reshape(-1, 3); n = len(s); k = (np.arange(m)[:, None] * n + np.arange(n - 1)[None]).ravel(); T = np.r_[np.c_[k, k + 1, k + n + 1], np.c_[k, k + n + 1, k + n]]; uv = lambda u, v: np.stack([(u + SIDE / 2) / SIDE, (v + LONG / 2) / LONG], -1); out.append(piece(V, T, "concrete", np.stack([0 * X, N[..., 0], N[..., 1]], -1).reshape(-1, 3), uv(S + U0, X).reshape(-1, 2)))
    # the cut ends: two walls and the floor between them
    for e in (-1, 1):
        for y0, k in ((1, 0), (-1, 1)): Q = np.array([(HALF, HIGH), (HALF + THICK, HIGH), (HALF + THICK, 0), (FOOT, 0), (FOOT, FLOOR)]); u = EX + .005 + Q[:, 0] - FOOT; v = .05 + (.75 if e > 0 else 0) + Q[:, 1] + k * 0; F = np.array([(0, 1, 2), (0, 2, 4), (4, 2, 3)]); V = np.c_[np.full(5, e * LONG / 2), Q[:, 0] * y0, Q[:, 1]]; F = F if e * y0 < 0 else F[:, ::-1]; out.append(piece(V, F, "concrete", None, uv(u, v)))
        Q = np.array([(-FOOT, 0), (FOOT, 0), (FOOT, FLOOR), (-FOOT, FLOOR)]); V = np.c_[np.full(4, e * LONG / 2), Q]; F = np.array([(0, 1, 2), (0, 2, 3)]); out.append(piece(V, F if e > 0 else F[:, ::-1], "concrete", None, uv(EX + .05 + Q[:, 1], -1.2 + Q[:, 0] + .3)))
    for at, start in BEAMS:  # cross beams with worn edges
        r = .008; c = np.array([(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)]); ring_ = []; k = pick(4, 2, 1, 1)
        for i, (a, b) in enumerate(c): t = np.linspace(0, 1, k + 1) * np.pi / 2 + np.pi + i * np.pi / 2; m_ = np.array((a, b)) - np.sign((a, b)) * r; ring_ += [(m_[0] + r * np.cos(j), m_[1] + r * np.sin(j), np.cos(j), np.sin(j)) for j in t]
        g = np.array(ring_ + ring_[:1]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(g[:, :2], axis=0).T))]; yy = np.linspace(-HALF - .01, HALF + .01, pick(30, 8, 2, 2)); G, Y = np.meshgrid(np.arange(len(g)), yy); q = np.random.default_rng(int(at * 7 + 40)); wob = .0025 * np.sin(Y * 9 + g[G, 0] * 80 + at) + .0015 * np.sin(Y * 31 + g[G, 1] * 60); V = np.stack([at + g[G, 0] + g[G, 2] * wob, Y, HIGH - .05 - .004 + g[G, 1] + g[G, 3] * wob * .5], -1).reshape(-1, 3); N = np.stack([g[G, 2], 0 * Y, g[G, 3]], -1).reshape(-1, 3); n = len(g); k = (np.arange(len(yy) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); T = np.r_[np.c_[k, k + n + 1, k + 1], np.c_[k, k + n, k + n + 1]]; out.append(piece(V, T, "concrete", N, uv(BX + l[G], start + (Y + HALF + .01) * .97).reshape(-1, 2)))
    b = edge_of_water() + .004; V = np.array([(-LONG / 2, -b, LEVEL_), (LONG / 2, -b, LEVEL_), (LONG / 2, b, LEVEL_), (-LONG / 2, b, LEVEL_)]); U = np.stack([.5 - V[:, 1], V[:, 0] / LONG + .5], 1); out.append(piece(V, np.array([(0, 1, 2), (0, 2, 3)]), "canal_water", UP, U))
    if not LEVEL[0]:  # weeds in the joint and at the foot of the walls
        q = np.random.default_rng(12); at = [(x_ + q.normal(0, .02), y_ + q.normal(0, .012), z_) for x_, y_, z_, k in ((-1.93, .46, HIGH - .004, 5), (-1.90, -.47, HIGH - .004, 3), (1.94, -.45, HIGH - .004, 4), (.35, .535, .0, 9), (-.7, .54, .0, 6), (1.2, .54, .0, 7), (-.2, -.54, .0, 8), (1.55, -.54, .0, 6), (-1.4, -.54, .0, 6), (.8, -.535, .0, 4)) for _ in range(k)]; at = np.array(at); at[:, 0] = np.clip(at[:, 0] + q.normal(0, .05, len(at)) * (at[:, 2] < .1), -LONG / 2 + .05, LONG / 2 - .05); out.append(tufts(at, np.where(at[:, 2] > .1, q.uniform(.05, .13, len(at)), q.uniform(.08, .24, len(at))), 5, spread=.016))
    return bag(*out)
VIEWS, STAGE = ((38, 22, 0, 0, .30, 5.7), (90, 12)), garden
CLOSE = (30, 27, .62, -.20, .56, 1.25)
if __name__ == "__main__": release("irrigation_canal", "nature", "Irrigation canal", paint, build, VIEWS)
