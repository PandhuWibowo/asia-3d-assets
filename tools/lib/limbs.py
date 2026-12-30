"""Hands, arms, legs, and feet for a close camera, on the body of tools/lib/body.py. Only what the clothes leave free is made.
The skin is painted like that of the faces (complexion.py): folds over the joints, the lines of the palm, the ridges of the fingertips, veins, sinews, and hard skin are functions of the place on the hand or foot. Nails are thin plates of their own, and the hairs on arms, legs, and fingers are single hairs.
Metres in the rest pose of the body; painting counts in millimetres. The right side is painted as the mirror image of the left one, with other chances."""
import math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import triangles
from ground import F32, SHARP, hexa, mix, ss
from complexion import *
from person import plain, point_normals, ribbons, sky, subdivided
from solid import LEVEL
FINGERS = ("thumb", "index", "middle", "ring", "pinky")
PLATES = [[9039, 9038, 9036, 9037], [9085, 8364, 8365, 9084, 8362, 8363], [8550, 9122, 9123, 8551, 8549, 8548, 8546, 8547], [8736, 9160, 9161, 8737, 8735, 8734, 8732, 8733], [8922, 9198, 8921, 8918, 9199, 8923, 8920, 8919],
    [12876, 12601, 12685, 12604], [12366, 12648, 12308, 12647, 12450, 12644], [12890, 12697, 12702, 12912], [12794, 12795, 12796, 12939, 12490, 12934], [13072, 13073, 13074, 13112, 13030, 13105]]  # the faces of the nails on the left hand and foot
ISLANDS = dict(hand_l=(.57, .011, .193, .186), hand_r=(.361, .011, .193, .186), foot_l=(.198, .010, .169, .160), foot_r=(.022, .010, .169, .160))  # where they lie in the picture of the body: left, bottom, width, height
ROOM = dict(hand_l=(.004, .537, 2.44), hand_r=(.514, .537, 2.44), foot_l=(.004, .212, 1.98), foot_r=(.344, .212, 1.98), arm_l=(.690, .214, .150, .312), arm_r=(.846, .214, .150, .312), leg_l=(.004, .004, .492, .200), leg_r=(.504, .004, .492, .200))  # where they lie in the new one: left, bottom, and enlargement (or width and height)

# ---------------------------------------------------------------- what is where
def parts_of(body):
    """The part of every face of the body: hand_l ... leg_r, or an empty word. Elbows and knees belong to arms and legs."""
    part = np.full(len(body.Q), "", dtype="U6"); mid = body.V[body.Q].mean(1); up = np.arange(len(body.UV))  # hands and feet are pieces of their own in the picture of the body
    while True:
        low = up[body.C].min(1); new = up.copy(); [np.minimum.at(new, body.C[:, k], low) for k in range(4)]
        if (new == up).all(): break
        up = new
    piece = up[body.C[:, 0]]; twin = lambda i: int(np.argmin(np.linalg.norm(mid - mid[i] * (-1, 1, 1), axis=1)))
    for n, i in (("hand_l", PLATES[1][0]), ("foot_l", PLATES[5][0]), ("hand_r", twin(PLATES[1][0])), ("foot_r", twin(PLATES[5][0]))): part[piece == piece[i]] = n
    big = part == ""; own = body.bone[body.Q][:, :, 0]; at = body.rig.at
    for s in "lr":
        for n, bones in (("arm", ("lowerarm", "upperarm", "hand")), ("leg", ("calf", "thigh", "foot"))): part[big & (np.isin(own, [at[f"{b}_{s}"] for b in bones]).sum(1) >= 2)] = f"{n}_{s}"
        A, B, C = (body.J[at[f"{x}_{s}"]] for x in ("upperarm", "lowerarm", "hand")); high = ((mid - B) @ unit(B - A) < -.62 * np.linalg.norm(B - A)) & ((mid - B) @ unit(C - B) < 0); part[(part == f"arm_{s}") & high] = ""; knee = body.J[at[f"calf_{s}"]]; part[(part == f"leg_{s}") & (mid[:, 2] > knee[2] + .09)] = ""  # short sleeves and trousers to the knee leave no more than this free
    return np.where((part != "") & (np.where(mid[:, 0] > 0, "l", "r") == np.array([p[-1:] or "l" for p in part])), part, "")
def nail_frames(body):
    """Middle, way to the tip, way across, and way outwards of the twenty nails, with width and length. Order: left hand, left foot, right hand, right foot."""
    V, Q = body.V, body.Q; mid = V[Q].mean(1); out = []
    for side in (1, -1):
        for k, f in enumerate(PLATES):
            f = np.array(f) if side > 0 else np.array([int(np.argmin(np.linalg.norm(mid - mid[i] * (-1, 1, 1), axis=1))) for i in f]); q = Q[f]; n = np.cross(V[q[:, 2]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 1]]); n = unit(n.sum(0)); s = "l" if side > 0 else "r"; at = body.rig.at
            if k < 5: a = body.J[at[f"{FINGERS[k]}_03_{s}"]] - body.J[at[f"{FINGERS[k]}_02_{s}"]]
            else: a = (body.J[at[f"ball_{s}"]] - body.J[at[f"foot_{s}"]]) * (1, 1, 0); t = (-.10, 0, .06, .16, .30)[k - 5] * side; a = np.array((a[0] * math.cos(t) + a[1] * math.sin(t), -a[0] * math.sin(t) + a[1] * math.cos(t), 0))
            a = unit(a - n * (a @ n)); c = np.cross(a, n) * side; P = V[np.unique(q)]; m = (P.max(0) + P.min(0)) / 2; x, y = (P - m) @ c, (P - m) @ a; m = m + c * (x.max() + x.min()) / 2 + a * (y.max() + y.min()) / 2; out.append((m, a, c, n, float(np.ptp(x)), float(np.ptp(y))))
    return out
class Map:
    """Measures the left hand and foot of one body, in millimetres, and says for places on them what is there."""
    def __init__(m, body, look, seed):
        J, at = body.J * 1000, body.rig.at; j = lambda n: J[at[n + "_l"]]; m.look, m.age, m.seed = look, look.get("age", 0.), seed; N = nail_frames(body); m.nails = N[:10]; H = m.H = j("hand"); m.z = unit(j("middle_01") - H); x = j("index_01") - j("pinky_01"); m.wide = float(np.linalg.norm(x)); m.x = unit(x - m.z * (x @ m.z)); d = np.cross(m.z, m.x); m.d = d * np.sign(d @ N[2][3]); m.long = float(np.linalg.norm(j("middle_01") - H)); m.f = []
        for k, f in enumerate(FINGERS):
            a, b, c = (j(f"{f}_0{i}") for i in (1, 2, 3)); mid, way, across, out, w, l = N[k]; tip = c + unit(c - b) * (float((mid * 1000 - c) @ unit(c - b)) + l * 500 + 2.); m.f.append((np.array([a, b, c, tip]), out, across, w * 1000, l * 1000))
        a, b = j("foot"), j("ball"); m.F = np.array((a[0], a[1], 0)); y = unit((b - a) * (1, 1, 0)); m.fy, m.fx = y, np.array((y[1], -y[0], 0.)) * np.sign((np.array((y[1], -y[0], 0.)) @ (N[5][0] - N[9][0]))); m.foot = float(((N[6][0] * 1000 - m.F) @ y)); m.arm = [j(b) for b in ("upperarm", "lowerarm", "hand")]; m.leg = [j(b) for b in ("thigh", "calf", "foot")]; m.palm, m.back, m.top = m.lines()
    def lines(m):
        """The lines of the palm, the veins and sinews of the hand, and those of the foot: (points, width, depth in millimetres). Hand: across from the little finger (0) to the forefinger (1), up from the wrist (0) to the knuckles (1). Foot: across from the little toe (-1) to the big one (1), from the ankle (0) to the toes (1)."""
        r = np.random.default_rng(m.seed + 5); L, age = m.look, m.age; o = lambda p, j=.018: curve(np.array(p, float) + r.normal(0, j, (len(p), 2)), 44); k = L.get("palm_lines", 1.)
        palm = [(o([(-.06, .80), (.20, .74), (.46, .80), (.66, .94), (.74, 1.04)]), 1.0, .42 * k), (o([(1.12, .84), (.84, .74), (.52, .62), (.22, .50), (.08, .44)]), 1.0, .40 * k), (o([(1.12, .82), (.90, .66), (.74, .44), (.64, .22), (.62, .02)]), 1.15, .48 * k), (o([(.46, .12), (.48, .40), (.52, .66), (.56, .90)], .03), .8, .20 * k), (o([(.20, .30), (.26, .52), (.28, .72)], .04), .7, .13 * k)]
        palm.append((o([(-.05, .06), (.25, .045), (.55, .045), (.95, .07)], .006), .9, .30 * k))
        for _ in range(int(16 * k)): x, y, a, l = r.uniform(.05, .95), r.uniform(.08, .95), r.uniform(0, math.pi), r.uniform(.06, .20); palm.append((o([(x, y), (x + l * .5 * math.cos(a), y + l * .5 * math.sin(a)), (x + l * math.cos(a), y + l * math.sin(a))], .012), .45, r.uniform(.05, .13) * k))
        v = L.get("veins_hand", .55 + .5 * age) * (1. if L.get("man") else .6); back = [(o(p, .03), w, -h * v) for p, w, h in (([(.95, .05), (.86, .28), (.80, .50), (.74, .74), (.80, .95)], 2.5, .42), ([(.40, -.15), (.44, .16), (.50, .40), (.56, .62), (.50, .84), (.52, .98)], 2.7, .48), ([(.02, .02), (.12, .26), (.16, .50), (.22, .74), (.16, .94)], 2.3, .40), ([(.50, .40), (.36, .56), (.22, .70)], 2.1, .34), ([(.80, .50), (.66, .54), (.55, .61)], 2., .32), ([(.86, .28), (.66, .20), (.46, .18)], 2.1, .26), ([(.22, .74), (.32, .86), (.34, .98)], 1.8, .30))]
        s = L.get("sinews", .55 + .45 * age); back += [(o([(.42 + .10 * (x - .5), .12), (.42 + (x - .42) * .45, .48), (x, .80), (x, 1.0)], .010), 2.6, -.42 * s) for x in (.99, .66, .34, .02)]
        top = [(o(p, .03), w, -h * v) for p, w, h in (([(.35, .02), (.42, .30), (.30, .55), (.42, .80)], 2.6, .42), ([(-.10, .20), (.05, .42), (.30, .55)], 2.3, .34), ([(-.55, .35), (-.40, .60), (-.10, .72), (.30, .70), (.55, .78)], 2.4, .40), ([(-.40, .60), (-.55, .82)], 2., .30), ([(.05, .42), (-.10, .72)], 2., .28))] + [(o([(.12 + .10 * x, .10), (.10 + .55 * x, .50), (x * .92, .86)], .012), 2.8, -.36 * s) for x in (.80, .30, -.10, -.45, -.78)]
        return palm, back, top
    def height(m, lines, u, v, scale):
        h = np.zeros(u.shape, F32)
        for q, wide, deep in lines:
            d, s = to_line(u * F32(scale), v * F32(scale), q * scale, wide * 4.5); t = d / F32(wide)
            if d.min() < 9: h += np.where(t < 4.5, F32(deep) * ((.26 * bell((t - 1.9) / .95) if deep > 0 else 0) - bell(t)) * np.sin(np.pi * np.clip(s * .9 + .05, 0, 1)) ** .6, 0)
        return h
    def nail_near(m, P, k):
        """Millimetres from the edge of nail k, positive on the nail, and how far along it (0 = root, 1 = tip)."""
        c, a, x, n, w, l = m.nails[k]; q = [p - F32(o * 1000) for p, o in zip(P, c)]; s = sum(p * F32(o) for p, o in zip(q, x)); t = sum(p * F32(o) for p, o in zip(q, a)); h = sum(p * F32(o) for p, o in zip(q, n)); w, l = w * 500, l * 500; t0 = t / l; round_ = w * (1 - .42 * np.clip((-t0 - .35) / .65, 0, 1) ** 2); d = np.minimum(round_ - np.abs(s), l - np.abs(t)); d = np.where((h < -5.5) | (np.abs(t) > l + 14) | (np.abs(s) > w + 9), -30, d); return d, (t0 + 1) / 2
    def hand(m, P, N):
        """P and N = place and direction outwards (three arrays each). Gives melanin, blood, height, distance from the middle and the last joint, way across a finger, how much finger, palm, nail distance, and hair."""
        L, age = m.look, m.age; q = [p - F32(o) for p, o in zip(P, m.H)]; dot = lambda a, v: sum(p * F32(o) for p, o in zip(a, v)); X, Z = dot(q, m.x), dot(q, m.z); up = dot(N, m.d); u, v = X / F32(m.wide) + F32(.5), Z / F32(m.long); best = np.full(X.shape, 1e9, F32); along, lat, turn, l1, l2, big = (np.zeros(X.shape, F32) for _ in range(6)); nail = np.full(X.shape, -30, F32)
        for k, (J, out, across, w, l) in enumerate(m.f):
            seg = np.diff(J, axis=0); long = np.linalg.norm(seg, axis=1); base = 0.
            for i in range(3):
                a = unit(seg[i]); p = [x - F32(o) for x, o in zip(P, J[i])]; t = dot(p, a); t_ = np.clip(t, 0 if i else -8, long[i] if i < 2 else long[i] + 6); r = [x - t_ * F32(o) for x, o in zip(p, a)]; d2 = sum(x * x for x in r); near = d2 < best; o = unit(out - a * (out @ a)); c = np.cross(a, o); c = c * np.sign(c @ across); y, z = dot(r, c), dot(r, o); best = np.where(near, d2, best); along = np.where(near, base + t_, along); ang = np.arctan2(y, z); lat = np.where(near, ang * np.sqrt(d2), lat); turn = np.where(near, z / np.sqrt(np.maximum(d2, 1e-6)), turn); l1, l2, big = np.where(near, F32(long[0]), l1), np.where(near, F32(long[0] + long[1]), l2), np.where(near, F32(k == 0), big); base += long[i]
            nail = np.maximum(nail, m.nail_near(P, k)[0])
        thumb = big > .5; finger = ss(along, l1 * np.where(thumb, .30, .30), l1 * np.where(thumb, .62, .52)) * ss(np.sqrt(best), 20., 15.); hand_ = ss(v, .02, .17); palm = ss(-up, -.05, .45) * (1 - finger) * hand_ + ss(-turn, .0, .45) * finger; s2, s3 = along - l1, along - l2
        h = m.height(m.palm, u, v, m.wide) * ss(-up, .0, .35) * (1 - finger) + m.height(m.back, u, v, m.wide) * ss(up, .15, .55) * (1 - finger); back = 1 - palm; joint = finger * back * np.where(thumb, 1.1 * bell((s3 + 1) / 5.5), .95 * bell((s2 - .5) / 6.5) + .55 * bell((s3) / 4.5)); knuckle = (1 - finger) * ss(up, .2, .6) * sum(bell((u - x) / .13) for x in (.0, .34, .67, 1.)) * bell((v - 1.0) / .12); tip = finger * palm * ss(s3, 3., 12.)
        wrist = (1 - hand_) * ss(-up, .0, .7); m_ = -wrist * (.75 * L.get("tan", .16) + .12) + back * (L.get("tan", .16) + .30 * joint + .16 * knuckle) - palm * L.get("palm", .52) - .04 * tip; b = palm * (.16 + .10 * tip) + .10 * joint + .10 * knuckle + .30 * bell((nail + 1.0) / 1.3) + .06 * back; fold = np.clip(-h / .45, 0, 1); m_ = m_ + .34 * fold * palm; b = b + .10 * fold * palm; vein = np.clip(h / .4, 0, 1) * back * (1 - finger); m_ = m_ - .06 * vein; b = b - .16 * vein
        hair = back * (.9 * finger * bell((along - l1 * .62) / 9.) * (1 - .8 * big) + .30 * (1 - finger) * ss(up, .1, .6) * (.35 + .65 * ss(u, .45, .05)) + .9 * (1 - ss(v, -.30, -.12))); return m_, b, h, s2, s3, lat, finger, palm, nail, hair, big, tip
    def foot_(m, P, N):
        """The same for a foot. The toes are measured from their nails, because the skeleton has none."""
        L, age = m.look, m.age; q = [p - F32(o) for p, o in zip(P, m.F)]; dot = lambda a, v: sum(p * F32(o) for p, o in zip(a, v)); X, Y, Z = dot(q, m.fx), dot(q, m.fy), P[2]; up = N[2]; u, v = X / F32(46.), Y / F32(m.foot * .76); nail = np.full(X.shape, -30, F32); s2, s3, lat, finger, big = (np.zeros(X.shape, F32) for _ in range(5)); best = np.full(X.shape, 1e9, F32)
        for k in range(5, 10):
            c, a, x, n, w, l = m.nails[k]; p = [y - F32(o * 1000) for y, o in zip(P, c)]; t, s = dot(p, a), dot(p, x); near = (np.abs(s) < best) & (np.abs(s) < w * 500 + 5.5) & (t > (-34 if k == 5 else -26)); best = np.where(near, np.abs(s), best); s3 = np.where(near, t + l * 500 + (9.5 if k == 5 else 4.6), s3); s2 = np.where(near, t + l * 500 + (9.5 if k == 5 else 14.), s2); lat = np.where(near, s, lat); finger = np.where(near, ss(t, -30 if k == 5 else -24, -22 if k == 5 else -17), finger); big = np.where(near, F32(k == 5), big); nail = np.maximum(nail, m.nail_near(P, k)[0])
        sole = ss(-up, .12, .62) * ss(Z, 34., 20.); heel = bell((Y + 35) / 26.) * ss(Z, 42, 16); ball = sole * bell((Y - m.foot * .62) / 24.) ; h = m.height(m.top, u, v, 46.) * ss(up, .15, .5) * (1 - finger); back = 1 - sole; joint = finger * ss(up, .1, .5) * (.8 * bell((s2) / 4.) + .5 * bell(s3 / 3.)); ankle = bell((Z - 78) / 20.) * back
        m_ = back * (L.get("tan_feet", L.get("tan", .16)) + .22 * joint + .10 * ankle + .16 * bell((Y + 40) / 16.) * bell((Z - 60) / 30.)) - sole * L.get("palm", .52) * .92 + .10 * heel * sole; b = sole * (.12 + .14 * ball + .12 * heel) + .10 * joint + .26 * bell((nail + 1.) / 1.2) + .05 * back; vein = np.clip(h / .4, 0, 1) * back; m_ = m_ - .05 * vein; b = b - .15 * vein
        hair = back * (.55 * finger * ss(up, .3, .7) * bell((s2 + 5) / 7.) + .16 * ss(up, .3, .7) * (1 - finger) + .9 * ss(Z, 82., 105.)); return m_, b, h, s2, s3, lat, finger, sole, nail, hair, big, heel
    def limb(m, P, N, leg):
        """Arms and legs: lighter on the inside, folds in front of elbow and knee."""
        A, B, C = m.leg if leg else m.arm; a, c = unit(B - A), unit(C - B); dot = lambda q, v: sum(p * F32(o) for p, o in zip(q, v)); q = [p - F32(o) for p, o in zip(P, B)]; low = dot(q, c); high = dot(q, a); t = np.where(low > 0, low, high); L = m.look; zero = np.zeros(t.shape, F32)
        if leg: front = -N[1]; joint = bell(t / 34.) * ss(front, .1, .7); inner = ss(-front, .2, .8); shin = ss(front, .3, .8) * ss(t, 40., 90.); m_ = L.get("tan", .16) * ss(t, -140., -20.) + .26 * joint - .05 * inner; m_ = m_ + .10 * bell((P[2] - 78) / 20.) + (L.get("tan_feet", L.get("tan", .16)) - L.get("tan", .16)) * ss(P[2], 170., 90.); b = .10 * joint + .03 * shin + .05 * ss(P[2], 200., 90.); hair = ss(t, -60., 40.) * (.75 + .25 * front) + .35 * ss(t, -60., -160.)
        else: d = dot(N, m.d); inner = ss(-d, .0, .7); joint = bell(t / 24.) * ss(d * .5 + N[1] * .8, .2, .8); m_ = L.get("tan", .16) * (1 - .75 * inner) * ss(t, -150., -30.) + .30 * joint - .12 * inner; b = .10 * joint + .05 * inner + .06 * ss(t, 60., 230.) * (1 - inner); hair = ss(t, -40., 30.) * (.28 + .72 * ss(d, -.4, .5)) + .12
        wave = np.sin(t / F32(4.6 if leg else 3.6)) * joint; h = -.16 * ss(wave, .2, 1.)
        if not leg:  # two long veins on the inside of the forearm and one on the back
            r = [x - t * F32(o) for x, o in zip(q, c)]; o = unit(m.d - c * (m.d @ c)); round_ = np.arctan2(dot(r, np.cross(c, o)), dot(r, o)) * 36.; v = L.get("veins_arm", .5 + .4 * m.age) * (1. if L.get("man") else .55)
            for a0, wave_, far, deep in ((92., 9., 46., .40), (-84., 11., 60., .36), (-22., 13., 52., .30)): line = bell((round_ - a0 - wave_ * np.sin(t / F32(far) + a0)) / 2.7) * ss(t, 8., 50.) * ss(t, 262., 215.) * F32(v); h = h + deep * line; b = b - .13 * line; m_ = m_ - .04 * line
            for far, deep in ((5., .32), (12.5, .22), (19., .12)): line = bell((t - F32(np.linalg.norm(C - B)) + far + 2.2 * np.sin(round_ / 21. + far)) / .8) * ss(-d, .15, .6); h = h - deep * line; m_ = m_ + .10 * line  # the folds of the wrist
        return m_, b, h, zero, zero, zero, zero, zero, np.full(t.shape, -30, F32), hair, zero, zero

# ---------------------------------------------------------------- shape
class Limbs:
    """The visible skin below the neck. keep = one truth for every face of the body (True = not covered by clothes)."""
    def __init__(l, body, look, keep=None, seed=7):
        l.body, l.look, l.seed = body, look, seed; part = parts_of(body); part = np.where(keep, part, "") if keep is not None else part; f = np.flatnonzero(part != ""); l.names = [n for n in ROOM if (part[f] == n).any()]; l.map = Map(body, look, seed); used = np.unique(body.Q[f]); back = np.full(len(body.V), -1); back[used] = np.arange(len(used)); at = body.rig.at; many = len(body.rig.names); W = np.zeros((len(used), many + 2)); [np.add.at(W, (np.arange(len(used)), body.bone[used, k]), body.share[used, k]) for k in range(4)]
        uv = np.empty((len(f), 4, 2)); mats = np.array([l.names.index(p) for p in part[f]])
        for n in l.names:
            k = part[f] == n; r = ROOM[n]
            if len(r) == 3: x, y, *_ = ISLANDS[n]; uv[k] = (body.UV[body.C[f[k]]] - (x, y)) * r[2] + r[:2]
            else: uv[k] = l.rolled(n, f[k]) * r[2:] + r[:2]
        X, faces = [body.V[used], *(W[:, i:i + 3] for i in range(0, many, 3))], back[body.Q[f]]; uv = list(uv)
        for _ in range(2 if LEVEL[0] == 0 else 1): X, faces, uv, mats = subdivided(X, faces.tolist(), uv, mats); uv = list(uv)
        l.V, W = X[0], np.concatenate(X[1:], 1)[:, :many].clip(0); o = np.argsort(-W, 1)[:, :4]; l.bone, l.share = o, np.take_along_axis(W, o, 1); l.share /= l.share.sum(1, keepdims=True); l.Q, uv = faces, np.array(uv); l.T, l.U, l.M = np.concatenate([faces[:, [0, 1, 2]], faces[:, [0, 2, 3]]]), np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]), np.r_[mats, mats]; l.N = point_normals(l.V, l.T)
        solid = BVHTree.FromPolygons([tuple(v) for v in body.V], [tuple(map(int, t)) for t in triangles(body.Q)]); l.tree = BVHTree.FromPolygons([tuple(v) for v in l.V], [tuple(map(int, t)) for t in l.T]); l.ao = sky(l.V, l.N, l.tree, 48 if LEVEL[0] == 0 and SHARP > 1 else 20, .05); l.solid = solid
    def rolled(l, n, faces):
        """Arms and legs are unrolled around their bones: once around = across, from the body to the hand or foot = along."""
        b, s = l.body, n[-1]; at = b.rig.at; A, B, C = (b.J[at[f"{x}_{s}"]] for x in (("upperarm", "lowerarm", "hand") if n[0] == "a" else ("thigh", "calf", "foot"))); a, c = unit(B - A), unit(C - B); P = b.V[b.Q[faces]]; low = (P - B) @ c > 0; t = np.where(low, (P - B) @ c, (P - B) @ a); o = B + np.where(low[..., None], t[..., None] * c, t[..., None] * a); d = P - o; ref = unit(np.array((0, 1., 0)) - c * c[1]); side = np.cross(c, ref); ang = np.arctan2(d @ side, d @ ref); mid = np.arctan2(np.sin(ang).mean(1), np.cos(ang).mean(1))[:, None]; ang = mid + (ang - mid + np.pi) % (2 * np.pi) - np.pi; x = (ang + np.pi) / (2 * np.pi) * .90 + .05; lo, hi = (-.30, .30) if n[0] == "a" else (-.32, .46); y = (t - lo) / (hi - lo)
        return np.stack([x, y] if n[0] == "a" else [y, x], -1).clip(.002, .998)
    # ------------------------------------------------------------ paint
    def paint(l, size):
        """Colour, normals, and occlusion, roughness, metal of the skin; the wide folds and veins become shape."""
        L, age = l.look, l.look.get("age", 0.); tone = linear(hexa(L["skin"])).astype(F32); dark = float(np.clip((-math.log(max(tone[1], 1e-3)) - .8) / 2.2, 0, 1)); warm = 1 - .55 * dark; key = np.column_stack([l.T.ravel(), np.round(l.U.reshape(-1, 2) * 40000)]).astype(int); q, first, tri = np.unique(key, axis=0, return_index=True, return_inverse=True); own = q[:, 0]; tri = tri.reshape(-1, 3); kind = np.zeros(len(own)); kind[tri.ravel()] = np.repeat(l.M, 3); N = l.N[own]; c = l.chart = Chart(tri, l.U.reshape(-1, 2)[first], l.V[own] * 1000, N, dict(ao=l.ao[own], nx=N[:, 0], ny=N[:, 1], nz=N[:, 2], part=kind), min(2048, size)); n = max(1024, min(size, 4096) // (2 if size >= 8192 else 1))
        def coarse(r0, r1):
            w = c.rows(n, r0, r1); part = np.round(w["part"]).astype(int); Z = np.zeros((*part.shape, 12), F32); Z[..., 8] = -30
            for i, name in enumerate(l.names):
                k = part == i
                if not k.any(): continue
                s = 1 if name[-1] == "l" else -1; P, N_ = [w[a][k] for a in "xyz"], [w["n" + a][k] for a in "xyz"]; P[0], N_[0] = P[0] * F32(s), N_[0] * F32(s); Z[k] = np.stack(l.map.hand(P, N_) if name[0] == "h" else l.map.foot_(P, N_) if name[0] == "f" else l.map.limb(P, N_, name[0] == "l"), -1)
            return [Z]
        Z = by_rows(n, coarse)[0]; mm = float(np.median(c.map[c.on][:, 3])); k = max(1, int(1.1 / mm * n)); g = bell(np.arange(-3 * k, 3 * k + 1) / (1.41 * k)); g = (g / g.sum()).astype(F32); low = Z[..., 2].copy()
        for ax in (0, 1): low = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3 * k, mode="edge"), g, "valid"), ax, low)
        Z[..., 2] -= low; uv = np.zeros((len(l.V), 2)); uv[l.T.ravel()] = l.U.reshape(-1, 2); i = (uv * n).astype(int).clip(0, n - 1); l.V = l.V + l.N * (low[i[:, 1], i[:, 0]] / 1000)[:, None]; l.N = point_normals(l.V, l.T); l.hairy = Z[..., 9][i[:, 1], i[:, 0]]; hairs = linear(hexa(L["hair"])).astype(F32)
        def rows(r0, r1):
            w = c.rows(size, r0, r1, 1); X = (w["x"], w["y"], w["z"]); m, b, h, s2, s3, lat, finger, palm, nail, hair, big, tip = (sampled(Z, size, r0, r1, 1)[..., k] for k in range(12)); ao = w["ao"]; back = 1 - palm
            wide, mid, small = noise3(X, 13., l.seed % 97, 2), noise3(X, 4., 2, 2), noise3(X, 1.2, 3, 2); m = m + .07 * wide + .07 * mid + .06 * small + .05 * age * noise3(X, 7., 12, 3); b = b + (.12 * noise3(X, 12., 13, 2) + .10 * noise3(X, 4.6, 14, 2) + .05 * noise3(X, 1.6, 15, 2)) * warm * (1 + 1.2 * palm)
            # the folds over the joints: bows of fine lines on the back, a few deep ones on the inside
            bow = 1 + (lat / 9.) ** 2 * .30; rise = np.zeros(m.shape, F32); wob = .55 * noise3(X, 5., 31, 2); outer, inner = finger * back, finger * palm
            for a, d, wd in ((-5.2, .09, .34), (-3.6, .15, .40), (-2.1, .20, .44), (-.6, .23, .46), (1.0, .21, .44), (2.6, .16, .40), (4.2, .10, .34)): rise -= outer * (1 - big) * d * bell((s2 - a * bow + wob * (.6 + .1 * abs(a))) / wd) * ss(np.abs(lat), 11., 6.)
            for a, d, wd in ((-3.4, .09, .32), (-1.9, .15, .38), (-.4, .17, .40), (1.2, .12, .34)): rise -= outer * d * (1 + .3 * big) * bell((s3 - a * bow + wob * .6) / wd) * ss(np.abs(lat), 9.5, 5.)
            for a, d, wd in ((-1.7, .26, .55), (1.1, .30, .60)): rise -= inner * (1 - big) * d * bell((s2 - a - .4 * wob) / wd)
            for a, d, wd in ((-.8, .30, .60), (1.3, .10, .40)): rise -= inner * d * bell((s3 - a - .4 * wob) / wd)
            deep = np.clip(-rise / .20, 0, 1.4)
            # the net of furrows: coarse on the back, ridges like on a fingerprint on the inside
            g1, g2, r3, _ = cells3((X[0], X[1], X[2] * F32(1.1)), 1.25, 5); net = bell((g2 - g1) / .13); k1, k2, _, _ = cells3(X, .52, 6); fine = bell((k2 - k1) / .08); f1, _, r1, r2 = cells3(X, 1.7, 4, second=False); pit = (r1 > .45) * bell(f1 / (.12 + .08 * r2)); loose = .6 + .5 * age
            rise = rise - back * ((.040 + .030 * age) * net * loose + .012 * fine * loose + .05 * pit) + .045 * noise3(X, 2.2, 9, 2) * back + .05 * noise3(X, 5., 8, 1)
            t = s3 - F32(12.); core = np.sqrt(lat * lat + np.where(t > 0, t * 1.15, t * .55) ** 2) + .55 * noise3(X, 4., 41, 2); flow = np.where(finger > .5, np.where(s3 > 2, core, s3 + .20 * lat * lat / 9), (X[0] * F32(.55) + X[2] * F32(.8) + X[1] * F32(.3)) + 1.6 * noise3(X, 16., 42, 2)); print_ = np.cos(flow * F32(2 * np.pi / .50)); rise = rise + palm * (.017 * print_ * ss(back, .5, .1) - .050 * ss(np.abs(noise3(X, 2.1, 43, 2)), .07, 0) - .035 * ss(np.abs(noise3((X[0] * F32(1.6), X[1], X[2] * F32(.7)), 1.5, 44, 2)), .08, 0))
            if age > .3: s1 = np.abs(noise3((X[0] * F32(.5) + X[2] * F32(.5), X[1] * F32(.5), X[2] * F32(.5)), 1.5, 17, 2)); s4 = np.abs(noise3((X[0] * F32(.5) - X[2] * F32(.5), X[1] * F32(.5), X[2] * F32(.5)), 1.7, 18, 2)); rise = rise - .09 * (age - .3) * (ss(s1, .13, 0) + ss(s4, .12, 0)) * back
            # hard, cracked skin on the heel of those who walk barefoot or in sandals
            rough_heel = tip * (np.round(w["part"]) >= 0) * L.get("rough_feet", .35) * (finger < .5) * ss(X[2], 40., 25.); crack = ss(np.abs(noise3((X[0], X[1], X[2] * F32(.35)), 4.2, 45, 2)), .035, 0) * rough_heel; rise = rise - .28 * crack; m = m + .45 * crack + .10 * rough_heel; b = b - .10 * rough_heel
            # around the nails: a wall, a groove, and a pale rim of thin skin
            wall = bell((nail + 1.7) / 1.1); rim = bell((nail + .25) / .32); rise = rise + .10 * wall - .18 * rim - .05 * bell((nail + 2.8) / .5) * ss(noise3(X, 1.1, 46, 2), -.2, .5); m = m + .16 * rim + .06 * wall; b = b + .14 * wall * warm
            e1, _, r4, r5 = cells3(X, 24., 23, second=False); rad = .35 + .6 * r5 ** 2; mole = (r4 < L.get("moles", .09)) * ss(e1 + .08 * small, rad, rad * .62) * back; e2, _, r6, r7 = cells3(X, 4.2, 24, second=False); freck = (r6 < .16 * L.get("freckles", .3)) * bell(e2 / (.32 + .32 * r7)) * back; m = m + 1.0 * mole + .22 * freck
            if age > .5: e3, _, r8, r9 = cells3(X, 13., 25, second=False); m = m + (age - .4) * .7 * (r8 < .24) * ss(e3 + .5 * mid + .3 * small, 1.4 + 2.8 * r9, .5) * back
            cave = np.clip(-(rise + h) / .11, 0, 1.6); m = m + .14 * cave + .22 * deep * (.6 + .6 * back) - .08 * ss(rise, .03, .12) * back; b = b + .10 * cave * warm + .16 * deep * palm; shut = 1 - ao; m = m + .26 * shut; b = b + .30 * shut * warm; d1, _, r10, r11 = cells3(X, 2.1, 26, second=False); root = bell(d1 / .10) * (r10 > .3) * hair.clip(0, 1) * L.get("hairy", .5); m = m + .5 * root
            C = dyed(tone, m, b); C = C * (1 - .5 * ss(shut, .4, 1.)[..., None] * np.array((.55, .9, 1.), F32)); rough = .56 - .06 * palm + .05 * mid + .03 * small + .04 * net * back + .10 * rough_heel - .05 * wall; Nn = c.tilt(rise + h, w, size); cut = (slice(1, -1), slice(1, -1)); return srgb(np.clip(C[cut], 0, 1)).astype(F32), Nn.astype(F32), np.dstack([np.clip(ao[cut].clip(0, 1) ** .9 * (1 - .2 * np.minimum(cave[cut], 1)), 0, 1), np.clip(rough[cut], .1, 1), np.zeros(ao[cut].shape, F32)]).astype(F32)
        return by_rows(size, rows, 48)
    # ------------------------------------------------------------ nails
    def nails(l):
        """A thin, bent plate on every nail that shows: points, triangles, corners in the picture of the nails, and the bone."""
        out = []; at = l.body.rig.at; S, T_ = (13, 15) if LEVEL[0] == 0 else (7, 7); free = l.look.get("nail_long", .55) / 1000
        for i, (c, a, x, n, w, ln) in enumerate(nail_frames(l.body)):
            s_, k = "lr"[i // 10], i % 10; part = ("hand_" if k < 5 else "foot_") + s_
            if part not in l.names: continue
            s, t = np.meshgrid(np.linspace(-1, 1, S), np.linspace(0, 1, T_)); toe = k >= 5; f = free * (.55 if toe else 1.); half = w / 2 * (1.10 if not toe else 1.06) * (1 - (.16 if toe else .34) * np.clip(1 - t / .34, 0, 1) ** 2.2) * (1 - (.10 if toe else .27) * t * t - (.05 if toe else .10) * np.clip((t - .82) / .18, 0, 1) ** 2); y = -ln / 2 - .0013 + t * (ln + f + .0013) + np.where(t < .5, (.5 - t) * 2 * .13 * w * s * s, -(t - .5) * 2 * (.07 if toe else .24) * w * s * s); X = s * half; R = (.95 if k == 5 else .60 if not toe else .72) * w; mid = []
            for yy in y[:, S // 2]: hit = l.tree.ray_cast(Vector(c + a * min(yy, ln / 2 - .0006) + n * .008), Vector(-n), .02)[0]; mid.append((np.array(hit) - c) @ n if hit is not None else 0.)
            mid = np.array(mid); mid = np.polyval(np.polyfit(y[:, S // 2], mid, 2), y[:, S // 2]); z = mid[:, None] - (R - np.sqrt(np.maximum(R * R - X * X, 1e-9))); bed = np.full(z.shape, -1.)
            for j in range(T_):
                for g in range(S):
                    if abs(s[j, g]) < .82 and t[j, g] > .12 and y[j, g] < ln / 2 - .0008: hit = l.tree.ray_cast(Vector(c + x * X[j, g] + a * y[j, g] + n * .008), Vector(-n), .02)[0]; bed[j, g] = (np.array(hit) - c) @ n if hit is not None else -1.
            over = np.where(bed > -.5, bed - z, -1).max(); z = z + np.clip(over + .00004, .00004, .0007) - .0009 * np.clip(1 - t / .16, 0, 1) ** 1.5 - .0007 * np.clip((np.abs(s) - .80) / .20, 0, 1) ** 1.5 * np.clip((1.02 - t) / .16, 0, 1); 
            for j in range(T_):  # the sides go below the skin
                for g in range(S):
                    e = (abs(s[j, g]) - .74) / .26 * (1 if t[j, g] < .86 else 0)
                    if e > 0:
                        hit = l.tree.ray_cast(Vector(c + x * X[j, g] + a * y[j, g] + n * .009), Vector(-n), .025)[0]
                        if hit is not None: z[j, g] = min(z[j, g], (np.array(hit) - c) @ n + .00015 - .00065 * e)
            P = c + X[..., None] * x + y[..., None] * a + z[..., None] * n; under = P[-1] - n * (.00026 if not toe else .00045); deep = under - a * .0014; V = np.concatenate([P.reshape(-1, 3), under, deep]); m = T_ * S; q = lambda A, B, C, D: ((A, B, C), (A, C, D)); F = [e for j in range(T_ - 1) for g in range(S - 1) for e in q(j * S + g, j * S + g + 1, (j + 1) * S + g + 1, (j + 1) * S + g)] + [e for r0, r1 in ((m - S, m), (m, m + S)) for g in range(S - 1) for e in q(r0 + g, r0 + g + 1, r1 + g + 1, r1 + g)]
            F = np.array(F); g = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ n; F = F if g > 0 else F[:, ::-1]; cell = np.array((k % 5, i // 10 * 2 + k // 5)) / (5, 4); u = np.concatenate([np.stack([(s + 1) / 2, t * .93 + .02], -1).reshape(-1, 2), np.column_stack([(s[-1] + 1) / 2, np.full(S, .97)]), np.column_stack([(s[-1] + 1) / 2, np.full(S, .985)])]) * (.19, .24) + cell + (.005, .005); bone = at[f"{FINGERS[k]}_03_{s_}"] if k < 5 else at[f"ball_{s_}"]; out.append((V, F, u[F], bone))
        return out
    def nail_picture(l, size):
        """All nails in one picture, five across and four up."""
        L = l.look; tone = linear(hexa(L["skin"])).astype(F32); bed = mix(tone, np.array((.47, .215, .155), F32), F32(.62)); y, x = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size, indexing="ij"); u, v = (x * 5) % 1, (y * 4) % 1; i, j = np.floor(x * 5), np.floor(y * 4); s, t = ((u - .025) / .95 * 2 - 1).astype(F32), ((v - .02) / .96 / .93).astype(F32); P = ((x * 90).astype(F32), (y * 100).astype(F32), (i * 7 + j * 31).astype(F32)); toe = (j % 2) > .5; n1 = noise3(P, 2.4, 61, 2); n2 = noise3((P[0] * F32(3.2), P[1] * F32(.22), P[2]), 1.4, 62, 2); moon = ss(t + .34 * s * s, .25, .19) * np.where(toe, .15, np.where(i < 3, .8, .35)); edge = np.where(toe, .955, .915) - .035 * s * s; end = ss(t, edge, edge + .02).astype(F32); C = bed * np.exp(np.dstack([.05 * n1 + .03 * n2, .12 * n1 + .05 * n2, .12 * n1 + .05 * n2])).astype(F32); C = mix(C, np.array((.58, .38, .30), F32), (moon * .45).astype(F32)); C = C * (1 - .22 * ss(np.abs(s), .8, 1.)[..., None] * np.array((.4, 1, 1), F32)); band = bell((t - edge + .03) / .022); C = C * (1 - .16 * band[..., None] * np.array((.3, 1, 1), F32)); C = mix(C, np.array((.40, .28, .19), F32), end * F32(.70)); dirt = L.get("dirt", .15) * end * ss(noise3(P, 1.6, 63, 2), -.5, .7); C = C * (1 - dirt[..., None] * np.array((.55, .7, .8), F32)); h = (.5 * n2 + .25 * n1).astype(F32) * F32(size / 5 / 12 * .010); gx, gy = np.gradient(h, axis=1), np.gradient(h, axis=0); k = 1 / np.sqrt(1 + gx * gx + gy * gy); return srgb(np.clip(C, 0, 1)).astype(F32), np.dstack([-gx * k, -gy * k, k]).astype(F32), np.dstack([np.ones_like(u), .34 + .05 * n1 + .16 * end, np.zeros_like(u)]).astype(F32)
    # ------------------------------------------------------------ hairs
    def hairs(l, r):
        """Single hairs on arms, legs, fingers, and toes, as many as the look says. After paint(). Gives strips and the bones of each."""
        L = l.look; much = L.get("hairy", .5); X = l.V[l.T]; A = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2 * 1e6; arm = np.array([n[0] in "ha" for n in l.names])[l.M]; hand = np.array([n[0] in "hf" for n in l.names])[l.M]; dense = l.hairy[l.T].mean(1).clip(0, 1); per = np.where(hand, .11, .085) * dense * much * A; n = int(per.sum() * (1 if LEVEL[0] == 0 else .3))
        if n < 10: return None
        t = r.choice(len(per), n, p=per / per.sum()); b = r.dirichlet((1, 1, 1), n)[..., None]; P = (X[t] * b).sum(1); N = unit((l.N[l.T[t]] * b).sum(1)); at = l.body.rig.at; J = l.body.J; side = np.where(P[:, 0] > 0, 0, 1); way = np.empty((n, 3)); flat = lambda g: unit(g - N * (g * N).sum(1, keepdims=True))
        for s in (0, 1):
            for a in (True, False): k = (side == s) & (arm[t] == a); c = "lr"[s]; d = unit(J[at[f"hand_{c}"]] - J[at[f"lowerarm_{c}"]]) if a else np.array((0, 0, -1.)); way[k] = d + (np.array(l.map.x) * ((1, 1, 1) if s == 0 else (-1, 1, 1)) * -.55 if a else 0)
        foot = np.array([x[0] == "f" for x in l.names])[l.M][t] & (P[:, 2] < .075); way[foot] = l.map.fy * np.where(P[foot, :1] > 0, 1, -1) ** np.array([1, 0, 0]) + (0, 0, -.2); g = flat(way + r.normal(0, .32, (n, 3))); long = np.where(hand[t], 4.2, np.where(arm[t], 7.5, 9.5)) * L.get("hair_long", 1.) / 1000 * r.gamma(7., 1 / 7., n).clip(.4, 1.8); s = np.linspace(0, 1, 4)[None, :, None]; Q = P[:, None] + g[:, None] * long[:, None, None] * s + N[:, None] * (long[:, None, None] * (.34 * s - .20 * s * s)) + flat(r.normal(0, 1, (n, 3)))[:, None] * (long[:, None, None] * .20 * s * s); V, T, U, _ = ribbons(Q, N, r.uniform(4.0e-5, 6.5e-5, n)); m = len(V) // n; v = l.T[t][np.arange(n), r.integers(0, 3, n)]; return V, T, U, np.repeat(l.bone[v], m, 0), np.repeat(l.share[v], m, 0)
