"""Makes the movements of our people from recordings of real persons and keeps them in tools/people/moves.npz.
    python3 tools/people/moves.py FOLDER_WITH_BVH tools/people/moves.npz
The recordings come from the Carnegie Mellon motion capture lab (mocap.cs.cmu.edu, free for every use; BVH version by B. Hahne, cgspeed.com). They are long, nothing is damped, and what the lab did not record is added: fingers, breath, and the turn of the forearm.
For the man (m) and the woman (w) and every clip, 30 frames a second: m_idle_turn (frames x bones x 4: how far each bone is turned against the rest pose, world, Blender axes), m_idle_hips (frames x 3, way of the hips for hips one metre above the ground), m_idle_sole (frames x left heel, left ball, right heel, right ball: how firmly it stands on the ground), m_idle_spot (the same x 2: where it stands, for hips one metre high), m_idle_speed (metres a second for hips one metre high; the ground runs backwards under the feet).
The feet are put on their spots for every body by itself: tools/lib/gait.py."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
MAPS = {"pelvis": "Hips", "spine_01": "LowerBack", "spine_02": "Spine", "spine_03": "Spine1", "neck_01": "Neck1", "head": "Head"}
for s, S in (("l", "Left"), ("r", "Right")): MAPS.update({f"clavicle_{s}": S + "Shoulder", f"upperarm_{s}": S + "Arm", f"lowerarm_{s}": S + "ForeArm", f"hand_{s}": S + "Hand", f"thigh_{s}": S + "UpLeg", f"calf_{s}": S + "Leg", f"foot_{s}": S + "Foot", f"ball_{s}": S + "ToeBase"})
NEXT = {"upperarm": ("Arm", "ForeArm"), "lowerarm": ("ForeArm", "Hand"), "thigh": ("UpLeg", "Leg"), "calf": ("Leg", "Foot")}
# ---------------------------------------------------------------- turns
def matrix(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def quat(M):
    """Turns as four numbers (x, y, z, w), without jumps along the first axis."""
    M = np.asarray(M, float); a, b, c = M[..., 0, 0], M[..., 1, 1], M[..., 2, 2]; K = np.stack([np.stack([1 + a - b - c, M[..., 0, 1] + M[..., 1, 0], M[..., 0, 2] + M[..., 2, 0], M[..., 2, 1] - M[..., 1, 2]], -1), np.stack([M[..., 0, 1] + M[..., 1, 0], 1 - a + b - c, M[..., 1, 2] + M[..., 2, 1], M[..., 0, 2] - M[..., 2, 0]], -1), np.stack([M[..., 0, 2] + M[..., 2, 0], M[..., 1, 2] + M[..., 2, 1], 1 - a - b + c, M[..., 1, 0] - M[..., 0, 1]], -1), np.stack([M[..., 2, 1] - M[..., 1, 2], M[..., 0, 2] - M[..., 2, 0], M[..., 1, 0] - M[..., 0, 1], 1 + a + b + c], -1)], -2)
    i = np.stack([a - b - c, b - a - c, c - a - b, a + b + c], -1).argmax(-1); return smooth_sign(unit(np.take_along_axis(K, i[..., None, None], -2)[..., 0, :]))
def smooth_sign(q): s = np.sign((q[1:] * q[:-1]).sum(-1, keepdims=True)); s[s == 0] = 1; return np.concatenate([q[:1], q[1:] * np.cumprod(s, 0)])
def slerp(p, q, w): q = np.where((p * q).sum(-1, keepdims=True) < 0, -q, q); c = np.clip((p * q).sum(-1, keepdims=True), -1, 1); a = np.arccos(c); s = np.sin(a); w = np.asarray(w, float); w = w.reshape(w.shape + (1,) * (p.ndim - w.ndim)); return unit(np.where(s < 1e-5, p * (1 - w) + q * w, (np.sin((1 - w) * a) * p + np.sin(w * a) * q) / np.maximum(s, 1e-9)))
def about(axis, a): a = np.asarray(a, float); return matrix(np.concatenate([np.broadcast_to(unit(np.asarray(axis, float)), a.shape + (3,)) * np.sin(a / 2)[..., None], np.cos(a / 2)[..., None]], -1))
def shortest(a, b): a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v, c = np.cross(a, b), (a * b).sum(-1)[..., None, None]; o = np.zeros(v.shape[:-1]); K = np.stack([np.stack([o, -v[..., 2], v[..., 1]], -1), np.stack([v[..., 2], o, -v[..., 0]], -1), np.stack([-v[..., 1], v[..., 0], o], -1)], -2); return np.eye(3) + K + K @ K / (1 + c)
def soft(x, sigma, loop=False):
    """Smooths along the first axis; sigma in frames."""
    if sigma <= 0: return x
    k = int(np.ceil(sigma * 3.5)); w = np.exp(-.5 * (np.arange(-k, k + 1) / sigma) ** 2); w /= w.sum(); y = np.pad(x, [(k, k)] + [(0, 0)] * (x.ndim - 1), mode="wrap" if loop else "edge"); return sum(w[i] * y[i:i + len(x)] for i in range(2 * k + 1))
# ---------------------------------------------------------------- recordings
def load(path):
    J, stack, rows, i = [], [], open(path).read().split("\n"), 0
    while i < len(rows):
        w = rows[i].split(); i += 1
        if not w: continue
        if w[0] in ("ROOT", "JOINT"): J.append(dict(n=w[1], p=stack[-1] if stack else -1, ch=[]))
        elif w[0] == "End": J.append(dict(n=J[-1]["n"] + "_end", p=stack[-1], ch=[]))
        elif w[0] == "{": stack.append(len(J) - 1)
        elif w[0] == "}": stack.pop()
        elif w[0] == "OFFSET": J[-1]["o"] = np.array(w[1:4], float)
        elif w[0] == "CHANNELS": J[-1]["ch"] = w[2:]
        elif w[0] == "Frame" and w[1] == "Time:": return J, np.array([r.split() for r in rows[i:] if r.strip()], float), float(w[2])
def rolled(axis, a): c, s, o, l = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a); return np.moveaxis(np.array({"X": [[l, o, o], [o, c, -s], [o, s, c]], "Y": [[c, o, s], [o, l, o], [-s, o, c]], "Z": [[c, -s, o], [s, c, o], [o, o, l]]}[axis]), (0, 1), (-2, -1))
def posed(J, D):
    """Turn and place of every joint of a recording, with Z up."""
    k, W, P = 0, [], []
    for j in J:
        R, t = np.broadcast_to(np.eye(3), (len(D), 3, 3)), np.broadcast_to(j["o"], (len(D), 3)).copy()
        for c in j["ch"]:
            v = D[:, k]; k += 1
            if c.endswith("position"): x = "XYZ".index(c[0]); t[:, x] = v if j["p"] < 0 else t[:, x] + v
            else: R = R @ rolled(c[0], np.radians(v))
        if j["p"] < 0: W.append(R); P.append(t)
        else: W.append(W[j["p"]] @ R); P.append(P[j["p"]] + np.einsum("nij,nj->ni", W[j["p"]], t))
    return UP @ np.array(W) @ UP.T, np.array(P) @ UP.T
class Take:
    """One recording, 30 frames a second. The first row of the file is a pose with the arms stretched out: all turns are counted from there."""
    def __init__(t, path):
        J, D, dt = load(path); t.at = {j["n"]: i for i, j in enumerate(J)}; W, P = posed(J, D); t.T, t.P0 = W[:, 0], P[:, 0]; step = 1 / FPS / dt; n = int((len(D) - 2) / step) + 1; at = 1 + np.arange(n) * step; i = np.minimum(at.astype(int), len(D) - 2); w = at - i; W, P = W[:, 1:], P[:, 1:]; i -= 1
        Q = np.stack([quat(soft(W[k], .011 / dt)) for k in range(len(J))]); P = np.stack([soft(P[k], .014 / dt) for k in range(len(J))]); j = np.minimum(i + 1, Q.shape[1] - 1); t.W = np.stack([matrix(slerp(q[i], q[j], w)) for q in Q]); t.P = P[:, i] * (1 - w)[None, :, None] + P[:, j] * w[None, :, None]; t.n = n
        p = t.P0; t.leg = np.linalg.norm(p[t.at["LeftUpLeg"]] - p[t.at["LeftLeg"]]) + np.linalg.norm(p[t.at["LeftLeg"]] - p[t.at["LeftFoot"]]); t.low = {s: min(p[t.at[s + "Foot"], 2], 9e9) for s in ("Left", "Right")}
class Bones:
    """Our skeleton in its rest pose."""
    def __init__(r, kind):
        d = np.load(f"{HERE}/clips.npz"); r.names = [str(x) for x in d[f"{kind}_names"]]; r.at = {n: i for i, n in enumerate(r.names)}; rest = d[f"{kind}_rest"].astype(float); r.turn = UP @ rest[:, :3, :3]; r.J = rest[:, :3, 3] @ UP.T; r.up = held(r.names, d[f"{kind}_parent"].astype(int)); r.hip = r.J[r.at["pelvis"], 2]; r.leg = np.linalg.norm(r.J[r.at["thigh_l"]] - r.J[r.at["calf_l"]]) + np.linalg.norm(r.J[r.at["calf_l"]] - r.J[r.at["foot_l"]])
def held(names, parent):
    """Which bone carries which: in our files the collarbones hang on the neck and the thighs on the lower back. In a body the chest and the hips carry them."""
    up = np.array(parent).copy()
    for s in "lr": up[names.index(f"clavicle_{s}")] = names.index("spine_03"); up[names.index(f"thigh_{s}")] = names.index("pelvis")
    return up
def joints(r, D, hips):
    """Where our joints are (frames, bones, 3) when every bone is turned by D and the hips move by hips metres."""
    j = np.empty(D.shape[:2] + (3,))
    for b, p in enumerate(r.up): j[:, b] = r.J[b] + hips if p < 0 else j[:, p] + D[:, p] @ (r.J[b] - r.J[p])
    return j
def soles(r, D, j):
    """The places under the left heel, left ball, right heel, right ball: (frames, 4, 3)."""
    out = []
    for s in "lr": f, b = r.at[f"foot_{s}"], r.at[f"ball_{s}"]; J = r.J[f]; out += [j[:, f] + D[:, f] @ np.array((0, .042, -J[2])), j[:, b] + D[:, b] @ np.array((0, 0, -r.J[b][2]))]
    return np.stack(out, 1)
def carried(r, take, calm=0., close=0.):
    """A whole recording as turns of our bones against their rest pose (frames, bones, 3, 3), and the way of the hips in metres for our man or woman. calm = how much of the recorded look around is taken back, close = degrees that bring the legs nearer to each other."""
    at, n, A, out = take.at, take.n, {}, np.zeros((take.n, len(r.names), 3, 3)); k = r.leg / take.leg
    for b, S in MAPS.items():
        w = b.split("_")[0]
        if w in NEXT: end = {"upperarm": "lowerarm_", "lowerarm": "hand_", "thigh": "calf_", "calf": "foot_"}[w] + b[-1]; A[b] = shortest(r.J[r.at[end]] - r.J[r.at[b]], take.P0[at[S[:-len(NEXT[w][0])] + NEXT[w][1]]] - take.P0[at[S]])
        else: A[b] = A["lowerarm_" + b[-1]] if w == "hand" else np.eye(3)
        out[:, r.at[b]] = take.W[at[S]] @ take.T[at[S]].T @ A[b]
    for b, i in r.at.items():
        if b not in MAPS: out[:, i] = out[:, r.at["hand_" + b[-1]]]
    if close:
        for s, w in (("l", 1), ("r", -1)):
            for b in ("thigh", "calf"): out[:, r.at[f"{b}_{s}"]] = out[:, r.at["pelvis"]] @ about((0, 1, 0), np.radians(close * w)) @ np.swapaxes(out[:, r.at["pelvis"]], 1, 2) @ out[:, r.at[f"{b}_{s}"]]
    if calm:
        mid = quat(out[:, r.at["spine_03"]])
        for b in ("neck_01", "head"): out[:, r.at[b]] = matrix(slerp(quat(out[:, r.at[b]]), mid, np.full(n, calm)))
    hips = take.P[at["Hips"]] * k; hips[:, 2] -= take.P0[at["Hips"], 2] * k; hips[:, 2] -= np.percentile(soles(r, out, joints(r, out, hips))[..., 2].min(1), 10); return out, hips
def standing(p, speed=.30, high=.035):
    """How firmly every sole point stands: slow and low. p = frames x points x 3, with the way of a walking person in it."""
    v = np.linalg.norm(np.gradient(p[..., :2], axis=0), axis=-1) * FPS; on = (soft(v, 1.) < speed) & (p[..., 2] < high)
    for q in range(on.shape[1]):  # no contact shorter than three frames, no gap shorter than three frames
        for want in (False, True):
            i = 0
            while i < len(on):
                k = i
                while k < len(on) and on[k, q] == on[i, q]: k += 1
                if on[i, q] == want and k - i < 3 and 0 < i and k < len(on): on[i:k, q] = not want
                i = k
    return on
WEIGHT = dict(pelvis=2., spine=1.3, neck=1., head=1.5, clavicle=.5, upperarm=1.6, lowerarm=1.4, hand=.8, thigh=2., calf=1.6, foot=1., ball=.3)
def loops(r, D, hips, lo, hi, walk=False, step=2):
    """Parts of a recording whose end fits their start, best first: (cost, start, length). Cost = degrees between the two poses, with the difference of the speeds and of the places of the feet."""
    names = [b for b in MAPS]; w = np.array([WEIGHT[b.split("_")[0]] for b in names]); Q = np.stack([quat(D[:, r.at[b]]) for b in names], 1); V = np.gradient(Q, axis=0); p = soles(r, D, joints(r, D, hips)); out = []
    for n in range(lo, min(hi, len(Q) - 16), step):
        a = np.arange(14, len(Q) - n - 1, step)
        if not len(a): continue
        g = np.degrees(2 * np.arccos(np.clip(np.abs((Q[a] * Q[a + n]).sum(-1)), 0, 1))); v = np.degrees(np.linalg.norm(V[a] - V[a + n], axis=-1) * 2) * 6; c = np.sqrt(((g ** 2 + v ** 2) * w).sum(1) / w.sum()); d = p[a + n] - p[a]; way = d.mean(1) * (0 if walk else 1); c = c + np.linalg.norm(d - d.mean(1, keepdims=True), axis=-1).mean(1) * 150 + np.linalg.norm(way[:, :2], axis=1) * 60; i = c.argmin(); out.append((float(c[i]), int(a[i]), n))
    return sorted(out)
# ---------------------------------------------------------------- what the lab did not record
def forearms(r, D, share=.5):
    """The lab turns the hand only in the wrist. In a real arm the whole forearm takes part."""
    for s in "lr":
        a, h = r.at[f"lowerarm_{s}"], r.at[f"hand_{s}"]; axis = unit(r.J[h] - r.J[a]); q = quat(np.swapaxes(D[:, a], 1, 2) @ D[:, h]); t = np.unwrap(2 * np.arctan2(q[:, :3] @ axis, q[:, 3])); t -= np.round(t.mean() / (2 * np.pi)) * 2 * np.pi; D[:, a] = D[:, a] @ about(axis, share * t)
    return D
def wander(n, r, slow, loop=True):
    """A calm random line of n frames that comes back to its start: about -1..1, changing within slow seconds."""
    k = np.arange(1, max(2, int(n / FPS / slow * 2)) + 1); a = r.normal(size=len(k)) / np.sqrt(1 + (k * slow * FPS / n) ** 4); f = r.uniform(0, 2 * np.pi, len(k)); t = np.arange(n) / n * 2 * np.pi; y = (a[:, None] * np.sin(k[:, None] * t + f[:, None])).sum(0); return y / max(np.abs(y).max(), 1e-9)
CURL = dict(index=(11, 22, 13), middle=(15, 27, 16), ring=(19, 31, 18), pinky=(22, 33, 19)); FAN = dict(index=3.0, middle=.5, ring=-2.0, pinky=-5.0)
def fingers(r, D, j, seed, openness=1.):
    """Relaxed hands that live: every finger has its own bend, drifts a little, opens when the hand is raised or moves fast, and follows the hand somewhat late."""
    n = len(D); g = np.random.default_rng(seed)
    for s in "lr":
        h = r.at[f"hand_{s}"]; J = r.J; wide = unit(J[r.at[f"index_01_{s}"]] - J[r.at[f"pinky_01_{s}"]]); v = soft(np.linalg.norm(np.gradient(soft(j[:, h], 2., True), axis=0), axis=1) * FPS, 5., True); el = r.at[f"lowerarm_{s}"]; high = soft(np.clip((j[:, h, 2] - j[:, el, 2] + .16) / .30, 0, 1), 4., True); open_ = np.clip(.62 * high + .42 * np.clip(v / 1.1, 0, 1), 0, .9) * openness; common = wander(n, g, 2.6) * .16; mine = g.normal(1, .06)
        for q, (f, bend) in enumerate(CURL.items()):
            late = 1 + q; o = np.roll(open_, late); k = mine * g.normal(1, .07) * (1 - o * (.92 - .10 * q)) * (1 + common + .13 * wander(n, g, 1.7)); d = [unit(J[r.at[f"{f}_0{i + 1}_{s}"]] - J[r.at[f"{f}_0{i}_{s}"]]) for i in (1, 2)]; axis = np.cross(d[0], d[1]); axis = unit(axis - (axis @ d[1]) * d[1]); axis = unit(axis - (axis @ d[0]) * d[0] * .5); palm = np.cross(axis, d[0]); sum_ = np.zeros(n); fan = np.radians(FAN[f] * (.4 + 1.3 * o)) * (1 if s == "l" else -1)
            for i in range(3): sum_ = sum_ + np.radians(bend[i]) * k; D[:, r.at[f"{f}_0{i + 1}_{s}"]] = D[:, h] @ about(palm, fan * (1 if (np.cross(palm, d[0]) @ wide) * (1 if s == "l" else -1) > 0 else -1)) @ about(axis, sum_)
        d = [unit(J[r.at[f"thumb_0{i + 1}_{s}"]] - J[r.at[f"thumb_0{i}_{s}"]]) for i in (1, 2)]; far = unit(J[r.at[f"middle_01_{s}"]] - J[h]); flat = unit(np.cross(wide, far)); flat = flat if flat @ (J[r.at[f"thumb_02_{s}"]] - J[r.at[f"index_01_{s}"]]) > 0 else -flat; axis = unit(np.cross(d[1], flat * .55 - wide)); k = (1 - .85 * np.roll(open_, 2)) * (1 + common + .12 * wander(n, g, 2.1)); sum_ = np.zeros(n)
        for i, b in enumerate((7, 10, 14)): sum_ = sum_ + np.radians(b) * k; D[:, r.at[f"thumb_0{i + 1}_{s}"]] = D[:, h] @ about(axis, sum_)
    return D
def breath(r, D, n, rate=.25, deep=1., seed=1):
    """The chest rises and falls, the shoulders go with it, the head stays where it looks. rate = breaths a second."""
    many = max(1, round(n / FPS * rate)); t = np.arange(n) / n * many; g = np.random.default_rng(seed); t = t + .06 * wander(n, g, 3.); x = t % 1; b = np.where(x < .42, .5 - .5 * np.cos(np.pi * x / .42), .5 + .5 * np.cos(np.pi * (x - .42) / .58)); b = soft(b, 1.5, True) - .45; up = {k: np.radians(v * deep) for k, v in dict(spine_02=-.55, spine_03=-1.15, neck_01=-.45, head=0.).items()}
    turn = lambda ref, axis, a: ref @ about(axis, a) @ np.swapaxes(ref, 1, 2); S = D[:, r.at["spine_03"]].copy()
    for k, a in up.items(): D[:, r.at[k]] = turn(S, (1, 0, 0), a * b) @ D[:, r.at[k]]
    for s, w in (("l", 1), ("r", -1)): D[:, r.at[f"clavicle_{s}"]] = turn(S, (0, 1, 0), -w * np.radians(1.7 * deep) * b) @ turn(S, (0, 0, 1), -w * np.radians(.8 * deep) * b) @ D[:, r.at[f"clavicle_{s}"]]
    return D, b
def lean(r, D, hips, way):
    """Shifts the weight from one leg to the other: way (frames) = -1 on the right leg .. 1 on the left leg. The feet are held on the ground afterwards."""
    turn = lambda b, axis, a: about(axis, a) @ D[:, r.at[b]]; a = np.radians(1.) * way; hips[:, 0] += .034 * way; hips[:, 2] -= .006 * np.abs(way); side = dict(pelvis=2.6, spine_01=1.6, spine_02=-.2, spine_03=-1.5, neck_01=-.6, head=.4, clavicle_l=-1.9, clavicle_r=-1.9)
    for b, k in side.items(): D[:, r.at[b]] = turn(b, (0, 1, 0), k * a)
    D[:, r.at["pelvis"]] = turn("pelvis", (0, 0, 1), 1.8 * a); return D, hips
def closed(r, D, hips, a, n, blend, walk):
    """Cuts frames a..a+n out and lets the end run into the start; the way of a walking person is taken out."""
    Q = quat(D.transpose(1, 0, 2, 3).reshape(-1, 3, 3)).reshape(len(r.names), -1, 4); part = Q[:, a:a + n].copy(); h = hips[a:a + n].copy(); w = .5 - .5 * np.cos(np.pi * (np.arange(1, blend + 1)) / (blend + 1)); v = (hips[a + n] - hips[a]) * np.array((1, 1, 0)); before = hips[a - blend:a] + v; h[n - blend:] = h[n - blend:] * (1 - w[:, None]) + before * w[:, None]
    for b in range(len(part)): part[b, n - blend:] = slerp(part[b, n - blend:], Q[b, a - blend:a], w)
    speed = np.linalg.norm(v) / n * FPS if walk else 0.; y = np.arctan2(v[0], -v[1]) if walk else None; h -= v * (np.arange(n) / n)[:, None]; M_ = matrix(part).transpose(1, 0, 2, 3)
    if walk: turn = -y
    else: q = M_[:, r.at["pelvis"]]; turn = -np.arctan2(q[:, 1, 0].mean(), q[:, 0, 0].mean())
    F = np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]]); h = h @ F.T; h[:, :2] -= h[:, :2].mean(0); return F @ M_, h, speed
def level(r, D, up=-2., turn=0., much=(1., 1.)):
    """Every person in the lab carried the markers of the head a little differently: brings the middle of all looks to `up` degrees above the horizon and `turn` degrees to the left. much = how much of the recorded nodding and turning stays."""
    H = D[:, r.at["head"]]; l = H @ np.array((0, -1., 0)); y, p = np.unwrap(np.arctan2(l[:, 0], -l[:, 1])), np.arcsin(np.clip(l[:, 2], -1, 1)); base = about((0, 0, 1), y) @ about((1, 0, 0), -p); q = quat(np.swapaxes(base, 1, 2) @ H); t = 2 * np.arctan2(q[:, 1], q[:, 3]); t = (t + np.pi) % (2 * np.pi) - np.pi; new = about((0, 0, 1), (y - np.median(y)) * much[1] + np.radians(turn)) @ about((1, 0, 0), -((p - np.median(p)) * much[0] + np.radians(up))) @ about((0, 1, 0), (t - np.median(t)) * .9)
    d = quat(new @ np.swapaxes(H, 1, 2)); D[:, r.at["head"]] = new; D[:, r.at["neck_01"]] = matrix(slerp(np.broadcast_to((0, 0, 0, 1.), d.shape), d, np.full(len(d), .55))) @ D[:, r.at["neck_01"]]; return D
def calmest(r, D, j):
    """The frame in which a person stands most plainly: looks ahead, hands down and still. Loops begin there; clothes are made for this pose."""
    l = D[:, r.at["head"]] @ np.array((0, -1., 0)); y, p = np.degrees(np.arctan2(l[:, 0], -l[:, 1])), np.degrees(np.arcsin(np.clip(l[:, 2], -1, 1))); v = np.linalg.norm(np.gradient(j[:, [r.at[b] for b in ("head", "hand_l", "hand_r", "pelvis")]], axis=0), axis=-1).sum(1) * FPS; side = j[:, r.at["pelvis"], 0] - (j[:, r.at["foot_l"], 0] + j[:, r.at["foot_r"], 0]) / 2; return int((np.abs(y) + 1.5 * np.abs(p + 2) + 25 * v + 250 * np.abs(side) + 60 * (j[:, r.at["hand_l"], 2] + j[:, r.at["hand_r"], 2] - 2 * np.minimum(j[:, r.at["hand_l"], 2].min(), j[:, r.at["hand_r"], 2].min()))).argmin())
def grounded(r, D, hips, speed, sure=False):
    """Which sole points stand in which frame of a loop."""
    n = len(D); p = soles(r, D, joints(r, D, hips)); p[..., 1] -= (speed / FPS * np.arange(n))[:, None]; k = min(n, 12); a, b = p[-k:].copy(), p[:k].copy(); a[..., 1] += speed / FPS * n; b[..., 1] -= speed / FPS * n; q = np.concatenate([a, p, b]); q[..., 2] -= np.percentile(q[..., 2].min(1), 12); on = standing(q, .42 if speed > 2 else .32 if speed else .20, .045 if speed > 2 else .035)[k:-k]; return on | sure
RECIPES = {
    "idle": dict(take="82_08", at=32, long=208, blend=14, twice=True, seed=3, breath=.24, level=(-2., 0., (.6, .72))),
    "wait": dict(take="77_02", at=20, long=206, blend=16, seed=5, breath=.26, level=(-9., 0., (.6, .8))),
    "talk": dict(take="18_08", at=112, long=368, blend=16, seed=7, breath=.22, level=(-2., 0., (.8, 1.))),
    "talk_2": dict(take="19_08", at=66, long=348, blend=20, seed=9, breath=.24, calm=.15, level=(-2., 0., (.8, .9))),
    "walk": dict(take="82_13", at=22, long=64, blend=8, walk=True, seed=11, breath=.45, level=(-4., 0., (1., 1.))),
    "stroll": dict(take="08_04", at=18, long=78, blend=10, walk=True, seed=13, breath=.4, level=(-5., 0., (1., 1.))),
    "run": dict(take="16_35", at=14, long=24, blend=6, walk=True, seed=15, breath=1.2, level=(-3., 0., (1., 1.)))}
def made(r, take, c, kind):
    D, hips = carried(r, take, c.get("calm", 0.), c.get("close", 0.) + (1.6 if kind == "w" else 0.)); D, h, speed = closed(r, D, hips, c["at"], c["long"], c["blend"], c.get("walk", False)); n = len(D)
    if c.get("twice"):
        # the same calm stretch two times, but the second time the person looks around less and stands on the other leg
        S, H = D[:, r.at["spine_03"]], D[:, r.at["head"]]; second = D.copy()
        for b, k in (("neck_01", .45), ("head", .62)): second[:, r.at[b]] = matrix(slerp(quat(D[:, r.at[b]]), quat(S), np.full(n, k) * np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 25, 0, 1)))
        D, h = np.concatenate([D, second]), np.concatenate([h, h]); n = len(D); t = np.arange(n) / FPS; T = n / FPS; go = lambda a, b: (lambda x: x ** 3 * (10 - 15 * x + 6 * x * x))(np.clip((t - a) / (b - a), 0, 1)); way = .15 + .75 * go(1.4, 2.9) - 1.75 * go(6.1, 7.7) + .85 * go(11.3, 12.8); way = way + .05 * wander(n, np.random.default_rng(2), 1.5); D, h = lean(r, D, h, way)
    D = level(r, D, *c["level"]); D = forearms(r, D); D, b = breath(r, D, n, c.get("breath", .25), 1.5 if speed > 2 else 1., c["seed"]); D = fingers(r, D, joints(r, D, h), c["seed"] + (40 if kind == "w" else 0), .5 if speed > 2 else 1.)
    if not speed: k = calmest(r, D, joints(r, D, h)); D, h = np.roll(D, -k, 0), np.roll(h, -k, 0)
    return D, h, speed
def seated(r, kind, old, n=300):
    """The old sitting pose (hands on the handlebar), with breath and small looks to the side."""
    q = old[f"m_sit_turn"][:1] / 32767.; R = matrix(q)[0]; W = np.empty_like(R); parent = old[f"m_parent"].astype(int); rest = UP @ old["m_rest"][:, :3, :3].astype(float)
    for b, p in enumerate(parent): W[b] = UP @ R[b] if p < 0 else W[p] @ R[b]
    D = np.repeat((W @ np.swapaxes(rest, 1, 2))[None], n, 0); h = np.repeat(old["m_sit_hips"][:1].astype(float) @ UP.T, n, 0); g = np.random.default_rng(21); D, _ = breath(r, D, n, .25, .8, 4); y = np.radians(9.) * soft(np.clip(1.8 * wander(n, g, 2.4), -1, 1), 4., True); x = np.radians(2.5) * wander(n, g, 2.)
    for b, k in (("neck_01", .35), ("head", 1.)): D[:, r.at[b]] = about((0, 0, 1), k * y) @ about((1, 0, 0), k * x) @ D[:, r.at[b]]
    return D, h * r.hip
if __name__ == "__main__":
    FOLDER, OUT = sys.argv[1:3]; old = np.load(f"{HERE}/clips.npz"); out = {}
    for kind in "mw":
        r = Bones(kind); out[f"{kind}_names"], out[f"{kind}_parent"], out[f"{kind}_rest"] = (old[f"{kind}_{k}"] for k in ("names", "parent", "rest"))
        for name, c in RECIPES.items():
            D, h, speed = made(r, Take(f"{FOLDER}/{c['take']}.bvh"), c, kind); on = grounded(r, D, h, speed); n = len(D); out.update({f"{kind}_{name}_turn": np.round(quat(D.transpose(1, 0, 2, 3).reshape(-1, 3, 3)).reshape(len(r.names), n, 4).transpose(1, 0, 2) * 32767).astype(np.int16), f"{kind}_{name}_hips": (h / r.hip).astype(np.float32), f"{kind}_{name}_sole": on.astype(np.uint8), f"{kind}_{name}_speed": np.float32(speed / r.hip), f"{kind}_{name}_loop": np.uint8(1)}); print(kind, name, n, "frames", f"{n / FPS:.1f} s", f"{speed:.2f} m/s", "on the ground", on.mean(0).round(2), flush=True)
        if kind == "m": D, h = seated(r, kind, old); n = len(D); out.update(m_sit_turn=np.round(quat(D.transpose(1, 0, 2, 3).reshape(-1, 3, 3)).reshape(len(r.names), n, 4).transpose(1, 0, 2) * 32767).astype(np.int16), m_sit_hips=(h / r.hip).astype(np.float32), m_sit_sole=np.zeros((n, 4), np.uint8), m_sit_speed=np.float32(0), m_sit_loop=np.uint8(1))
    np.savez_compressed(OUT, **out); print("MOVES written", OUT, f"{os.path.getsize(OUT) / 1e6:.2f} MB")
