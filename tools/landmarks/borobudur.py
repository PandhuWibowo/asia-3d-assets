"""Borobudur, Magelang: five square terraces with 432 Buddha niches, three round terraces with 72 pierced stupas, and the main stupa.
The plan follows the outlines in OpenStreetMap; heights follow the published 4 m base and 35.4 m top."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from candi import *
Z = (0, 4.0, 6.9, 10.6, 13.8, 16.8, 19.6)  # ground, processional path, floors of the four galleries, square plateau
# Half outline of each balustrade: distance of the three wall faces from the centre, where they step back, and the niches on each face (one eighth of the ring).
RINGS = [((49.0, 45.4, 42.4), (13.2, 29.4), (4, 5, 4)), ((45.0, 41.4, 39.0), (9.4, 25.5), (3, 5, 5)), ((41.2, 37.9, 35.1), (5.6, 22.8), (1, 6, 4)), ((37.8, 34.3, 31.2), (2.4, 17.9), (0, 5, 4)), ((30.3, 27.2), (14.6,), (4, 4))]
DISCS = [(26.1, 19.6, 21.3, 23.6, 32), (20.1, 21.3, 23.0, 17.0, 24), (13.4, 23.0, 24.7, 11.35, 16)]  # terrace radius, foot, floor, radius of the ring of stupas, number of stupas
HANDS = ("earth", "raised", "lap", "give")  # east (front), north, west, south
def quarter(faces, breaks, gap):
    """Outline of one quarter, from the stair on the +X side to the stair on the +Y side."""
    a = [(faces[0], gap)]
    for i, b in enumerate(breaks): a += [(faces[i], b), (faces[i + 1], b)]
    a.append((faces[-1], faces[-1])); return a + [(y, x) for x, y in a[-2::-1]]
def turned(path, q):
    for _ in range(q): path = [(-y, x) for x, y in path]
    return path
def build(b):
    L = b.level; stairs, gates, copy = b.part("stairs"), None, b.copy; face0 = kala(56 if L == 0 else 24); face1 = kala(700) if L == 0 else kala(60); buddhas = {}
    # Base: a low step, then the broad processional path.
    base = b.part("base"); out = quarter((60.0, 57.1, 54.2), (24.0, 41.6), 1.5)
    for q in range(4):
        p = turned(out, q)
        base.sweep(p, [(0, 0, .55), (0, .25, .9), (0, 1.35), (.12, 1.42, .75), (.12, 1.62), (-2.1, 1.62), (-2.1, 1.62, .55), (-2.1, 1.84), (-2.35, 1.95, .8), (-2.35, 3.35), (-2.2, 3.45, .7), (-2.05, 3.62), (-2.05, 4.0), (-2.4, 4.0)] if L == 0 else [(0, 0, .6), (0, 1.62), (-2.2, 1.62, .8), (-2.2, 4.0)] if L == 1 else [(0, 0, .7), (0, 1.62), (-2.2, 1.62), (-2.2, 4.0)])
    ring = lambda path4, d: [q for k in range(4) for q in shift(turned(path4, k), d)]
    base.fan(ANDESITE, [(x, y, 4.0) for x, y in ring(out, -2.4 if L == 0 else -2.2)], T=.92, tile=14)
    # Five balustrades. Each carries reliefs on both sides and a row of niches.
    for i, (faces, breaks, counts) in enumerate(RINGS):
        zb, zf = Z[i + 1], Z[i + 2]; H = zf - zb; w = b.part(f"terrace_{i + 1}"); path = quarter(faces, breaks, 1.4); top = zf + 1.15; tall = H > 3.4; s = 2 if i == 0 else i % 2
        if L == 0:
            body = [(.42, 0, .5), (.42, .22, .85), (.30, .30, .7), (.34, .42), (.16, .56, .8), (.10, .62, .6), (0, .66, .6), (0, 1.62), (.12, 1.68, .7), (.12, 1.88), (0, 1.94, .6)] + ([(0, 2.86), (.10, 2.90, .7), (.10, 3.02), (0, 3.08, .6)] if tall else [])
            body += [(0, H - .52 if H > 2.9 else 2.34), (.18, H - .42, .7), (.32, H - .30, .75), (.32, H - .06), (.12, H, .8), (.12, H + .10, .6), (.12, H + .82), (.24, H + .90, .7), (.24, H + 1.10), (.16, H + 1.15)]; bands = {6: s, 9 if not tall else 10: 1 - s if tall and s < 2 else 0 if tall else 3, len(body) - 5: 3}
            if tall: bands = {6: s, 10: 1 - s, len(body) - 5: 3}
            inner = [(-1.30, H + 1.15), (-1.42, H + 1.10, .8), (-1.42, H + .98, .7), (-1.34, H + .92, .7), (-1.34, H + .12), (-1.44, H + .08, .7), (-1.44, H, .5)]; n = len(body); prof = body + inner; bands[n + 3] = 1 - i % 2
        else: prof = [(.35, 0, .55), (0, .62, .9), (0, 1.62), (.05, H - .5), (.32, H - .25, .8), (.12, H + .08, .8), (.12, H + .82), (.2, H + 1.15), (-1.35, H + 1.15), (-1.40, H, .6)] if L == 1 else [(.2, 0, .6), (0, H - .2), (.15, H + 1.15), (-1.4, H + 1.15), (-1.4, H, .6)]; bands = {1: s, 5: 3} if L == 1 else {0: s}
        prof = [((*p, 1.0)[:3]) for p in prof]
        for q in range(4): w.sweep(turned(path, q), [(d, zb + z, t) for d, z, t in prof], strips=bands)
        if L < 2:  # low wall between the niches
            for q in range(4):
                for piece in between(path, [p for f, a in niches(faces, breaks, counts) for p in ((f, a), (a, f))], .86): w.sweep(shift(turned(piece, q), -.16), [(0, top, .6), (0, top + .72, 1), (.08, top + .78, .8), (.08, top + .92, 1), (-.75, top + .92, 1), (-.68, top + .78, .8), (-.68, top, .7)], strips={0: 2})
        w.fan(ANDESITE, [(x, y, zf) for x, y in ring(path, -1.44 if L == 0 else -1.4)], T=.9, tile=14)
        # Niches, evenly spaced on every wall face, and the pinnacles on the corners.
        spots, corners = [], []; eighth = niches(faces, breaks, counts)
        for q in range(4):
            for x, y in eighth:
                for (u, v), t in (((x, y), 90), ((y, x), 180)): u, v = turned([(u, v)], q)[0]; spots.append((u, v, t + 90 * q))
            corners += shift(turned(path, q), -.6)[1:-1]
        N = niche(L, face0); put = [spin(x - .05 * math.sin(math.radians(t)), y + .05 * math.cos(math.radians(t)), top, t) for x, y, t in spots]; r = np.random.default_rng(i); copy(f"niches_{i + 1}", f"niche_{i + 1}", N, put, r.uniform(.82, 1.0, len(put)))
        copy(f"niches_{i + 1}", f"pinnacle_{i + 1}", pinnacle(L, True), [spin(x, y, top + (.92 if L < 2 else 0), 0, .95) for x, y in corners], r.uniform(.8, 1, len(corners)))
        if L == 0:
            for d in range(4):
                h = "raised" if i == 4 else HANDS[d]; buddhas.setdefault(h, buddha(170, h)); here = [m @ spin(0, .36, .16, 0, .86) for m, (_, _, t) in zip(put, spots) if t % 360 == (90 * d) % 360]; copy("buddhas", f"buddha_{i + 1}_{('east', 'north', 'west', 'south')[d]}", buddhas[h], here, np.random.default_rng(9 + d).uniform(.8, 1, len(here)))
        # Stairs and gates on the four axes.
        r0 = faces[0]; G = gate(L, H, face1) if i in (2, 3) else posts(L, H); copy("gates", f"gate_{i + 1}", G, [spin(*turned([(0, -r0)], q)[0], zf, 90 * q) for q in range(4)]); f = Kit(); run = 2.6 if i == 0 else 1.2
        flight(f, -r0 - run, zb, -r0 + 1.44, zf, 1.9, L)
        for a in (-1, 1): cheek(f, *sorted((a * .95, a * 1.45)), -r0 - run - .15, zb, -r0 - .3, zb + H * .62 * (1.0 if i else .9), L, .26 if i else .36, .35)
        copy("stairs", f"stair_{i + 1}", f, [spin(turn=90 * q) for q in range(4)])
    # Stairs up the base, with sea monsters at the ground and lions on the path.
    f = Kit(); flight(f, -62.45, 0, -60.0, 1.62, 3.0, L); flight(f, -60.0, 1.62, -57.6, 4.0, 3.0, L)
    for a in (-1, 1): cheek(f, *sorted((a * 1.46, a * 2.16)), -62.75, 0, -60.05, 1.5, L, .45, .45); cheek(f, *sorted((a * 1.5, a * 2.1)), -60.3, 1.62, -57.65, 3.7, L, .45, .3)
    copy("stairs", "stair_base", f, [spin(turn=90 * q) for q in range(4)])
    if L < 2:
        four = lambda pts: [spin(turn=90 * q) @ m for q in range(4) for m in pts]; copy("guardians", "makara", makara(1300 if L == 0 else 220), four([spin(a * 1.81, -62.85, 0, 0, .95) for a in (-1, 1)])); copy("guardians", "lion", lion(1700 if L == 0 else 260), four([spin(a * 2.7, -56.9, 4.0) for a in (-1, 1)] + [spin(a * 3.3, -50.3, 4.0, 0, .9) for a in (-1, 1)]))
    # Three round terraces.
    for i, (r, z0, z1, at, n) in enumerate(DISCS):
        d = b.part("round_terraces"); seg = b.pick(96, 48, 24); d.lathe(ANDESITE, [(r + .12, z0, .55), (r + .12, z0 + .22), (r, z0 + .28, .8), (r, z1 - .30), (r + .14, z1 - .24, .75), (r + .14, z1)] if L == 0 else [(r, z0, .6), (r + .1, z1)], seg, cap=False); d.fan(ANDESITE, [((r + .14) * math.cos(t), (r + .14) * math.sin(t), z1) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)], T=.95, tile=14)
        f = Kit(); flight(f, -r - 1.7, z0, -r - .05, z1, 1.9, L)
        for a in (-1, 1): cheek(f, *sorted((a * .95, a * 1.3)), -r - 1.85, z0, -r, z1 - .35, L, .24, .3)
        copy("stairs", f"stair_round_{i + 1}", f, [spin(turn=90 * q) for q in range(4)]); ang = [(k + .5) * 360 / n for k in range(n)]; put = [spin(at * math.sin(math.radians(a)), -at * math.cos(math.radians(a)), z1, a, .94 if i == 2 else 1) for a in ang]; rr = np.random.default_rng(40 + i)
        if i == 0: bare = put.pop(3); copy(f"stupas_{i + 1}", "stupa_open", stupa(L, open_=True), [bare])
        copy(f"stupas_{i + 1}", f"stupa_{i + 1}", stupa(L, square=i == 2), put, rr.uniform(.84, 1.0, len(put)))
        if L == 0: buddhas.setdefault("chest", buddha(260, "chest")); copy("buddhas", f"buddha_round_{i + 1}", buddhas["chest"], [m @ spin(0, 0, .95) for m in put]); i or copy("buddhas", "buddha_open", buddha(1500, "chest", .015), [bare @ spin(0, 0, .95)])
        elif L == 1 and i == 0: copy("buddhas", "buddha_open", buddha(200, "chest"), [bare @ spin(0, 0, 1.0)])
    # Main stupa.
    m = b.part("main_stupa"); seg = b.pick(72, 32, 12); z = 24.7
    m.lathe(ANDESITE, [(8.6, z, .55), (8.6, z + .32), (8.15, z + .34, .7), (8.15, z + .62), (7.75, z + .64, .7), (7.85, z + .86), (7.6, z + 1.06), (7.2, z + 1.10, .7), (7.25, z + 1.32), (6.95, z + 1.52), (6.5, z + 1.55, .7), (6.5, z + 1.80), (6.05, z + 1.92), (5.72, z + 1.95, .65), (5.72, z + 2.25), (5.62, z + 2.32, .85), (5.68, z + 3.4), (5.72, z + 3.95), (5.92, z + 4.02, .8), (5.92, z + 4.32), (5.70, z + 4.38, .8), (5.42, z + 4.95), (4.85, z + 5.45), (4.0, z + 5.80), (2.6, z + 6.0, .8)] if L == 0 else [(8.6, z, .6), (7.8, z + .7), (6.6, z + 1.6), (5.72, z + 1.95, .75), (5.72, z + 4.0), (5.92, z + 4.2), (5.4, z + 4.95), (4.0, z + 5.80), (2.6, z + 6.0, .85)] if L == 1 else [(8.6, z, .65), (5.75, z + 1.95), (5.8, z + 4.3), (4.0, z + 5.8), (2.6, z + 6.0)], seg, cap=False)
    m.lathe(ANDESITE, [(2.85, z + 5.95, .7), (2.85, z + 6.45), (2.70, z + 6.52), (2.70, z + 7.05), (2.0, z + 7.06, .8)] if L == 0 else [(2.85, z + 5.95, .7), (2.7, z + 7.05), (2.0, z + 7.06, .8)], 8, 22.5, flat=True, cap=False); m.lathe(ANDESITE, [(2.05, z + 7.05, .7), (1.92, z + 7.75), (1.22, z + 10.7)], 8, 22.5, flat=True)
    if L < 2: b.part("lightning_rod").lathe(ROD, [(.05, z + 10.6), (.045, z + 13.6), (.012, z + 14.6)], b.pick(6, 3), cap=False)
def niches(faces, breaks, counts):
    """Centre of each niche on one eighth of a ring, as (distance of the wall face, position along it)."""
    ends = [1.95, *breaks, faces[-1]]; return [(f, a + (z - .1 - a) * (j + .5) / n) for f, a, z, n in zip(faces, ends, ends[1:], counts) for j in range(n)]
def between(path, spots, half):
    """Cuts an outline into the pieces left between niches of the given half width."""
    cuts = []; s = 0; at = [0]
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        l = math.dist((ax, ay), (bx, by)); u, v = (bx - ax) / l, (by - ay) / l
        for x, y in spots:
            t = (x - ax) * u + (y - ay) * v
            if abs((x - ax) * v - (y - ay) * u) < .01 and 0 < t < l: cuts.append((s + t - half, s + t + half))
        s += l; at.append(s)
    def point(t): i = max(i for i in range(len(path) - 1) if at[i] <= t + 1e-9); f = (t - at[i]) / (at[i + 1] - at[i]); return tuple(p + (q - p) * f for p, q in zip(path[i], path[i + 1]))
    edge = [0] + [t for c in sorted(cuts) for t in c] + [s]; return [[point(a)] + [p for p, t in zip(path, at) if a + .02 < t < b - .02] + [point(b)] for a, b in zip(edge[::2], edge[1::2]) if b - a > .08]
def shift(path, d):
    """Moves an open outline with square corners outwards by d."""
    p = np.array(path, float); e = np.diff(p, axis=0); n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]; k = np.concatenate([n[:1], (n[:-1] + n[1:]) / (1 + (n[:-1] * n[1:]).sum(1))[:, None], n[-1:]]); return [tuple(map(float, q)) for q in p + k * d]
if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--") + 1]; last = []
    def make(level): last[:] = [Temple(level)]; return last[0]
    export_landmark(out, "borobudur", build, dict(title="Borobudur, Magelang", style="9th-century Buddhist temple of andesite, Sailendra dynasty", rights="Built in the 9th century, so nobody holds a copyright in it.", location=dict(lat=-7.607955, lon=110.203815, heading_deg=90)), make=make, small=True,
        photo_=((38, 24, 1.32, (0, 0, 8)), (0, 5, 1.42, (0, 0, 14)), (45, 50, 1.4, (0, 0, 5))), eyes=(((15.5, -21.2, 23.0), (-3, 0, 25.2), 26), ((4.6, -70, 1.7), (-.4, -50, 8.6), 28), ((24.6, -42.8, 8.55), (13, -43.0, 8.75), 21), ((9, -58, 9.6), (4.5, -48.5, 9.4), 48)))
    last[0].save(f"{out}/landmarks/borobudur/borobudur.blend", "borobudur")
