"""Fits the movements of tools/people/moves.npz to one body: the feet stand still on the ground, the hands stay clear of the hips, and nobody sinks into the floor. Works without Blender.
Coordinates as Blender counts them, in metres: x = the left side of the person, -y = forwards, z = up."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "people")); import moves as M
from moves import about, matrix, quat, shortest, slerp, soft, unit
FILE = os.path.join(M.HERE, "moves.npz"); smooth = lambda t: t * t * (3 - 2 * t)
class Frame:
    """The skeleton of one body, as moves.py wants it."""
    def __init__(f, names, parent, J, lift=0.): f.names, f.at, f.J, f.up, f.lift = list(names), {n: i for i, n in enumerate(names)}, J, M.held(list(names), parent), lift; f.hip = J[f.at["pelvis"], 2]
def flat(D): y = np.arctan2(D[:, 1, 0], D[:, 0, 0]); o, l = np.zeros_like(y), np.ones_like(y); return np.stack([np.stack([np.cos(y), -np.sin(y), o], -1), np.stack([np.sin(y), np.cos(y), o], -1), np.stack([o, o, l], -1)], -2)
def runs(on, loop):
    """The stretches of contact as lists of frames (a stretch over the seam of a loop counts on)."""
    n = len(on); edge = np.flatnonzero(np.diff(np.r_[False, on, False].astype(int))); out = [list(range(a, b)) for a, b in edge.reshape(-1, 2)]
    if loop and len(out) > 1 and on[0] and on[-1]: first = out.pop(0); out[-1] += [n + i for i in first]
    return out
def fixes(p, on, way, high, loop):
    """How far each sole point has to be moved so that it stands still: in contact exactly, between two contacts from one to the next. p = frames x 3, way = metres a frame that the ground runs."""
    n = len(p); C = np.zeros((n, 3)); S = runs(on, loop)
    if not S: return C
    if len(S) == 1 and len(S[0]) == n: w = p.copy(); w[:, 1] -= way * np.arange(n); a = np.median(w, 0); a[2] = high; return a - w
    parts = []
    for r in S: r = np.array(r); w = p[r % n].copy(); w[:, 1] -= way * r; a = np.median(w, 0); a[2] = high; parts.append((r, a - w))
    for k, (r, c) in enumerate(parts):
        C[r % n] = c; last = k + 1 == len(parts)
        if last and not loop: C[r[-1] + 1:] = c[-1]; continue
        q, d = parts[(k + 1) % len(parts)]; a, b = r[-1], q[0] + (n if last else 0); g = np.arange(a + 1, b); t = smooth((g - a) / max(b - a, 1))[:, None]; C[g % n] = c[-1] * (1 - t) + d[0] * t
    if not loop: C[:parts[0][0][0]] = parts[0][1][0]
    return C
def reach(hip, knee, ankle, goal, D1, D2, stretch=.9985):
    """Two bones that shall end at goal: new turns of thigh and calf. The knee stays in the plane it had."""
    a, b = np.linalg.norm(knee - hip, axis=1), np.linalg.norm(ankle - knee, axis=1); v = goal - hip; d = np.minimum(np.linalg.norm(v, axis=1), (a + b) * stretch); e = unit(v); pole = knee - hip; pole = pole - (pole * unit(ankle - hip)).sum(1, keepdims=True) * unit(ankle - hip); side = pole - (pole * e).sum(1, keepdims=True) * e; side = unit(side); x = (a ** 2 - b ** 2 + d ** 2) / (2 * d); y = np.sqrt(np.maximum(a ** 2 - x ** 2, 1e-10)); k = hip + e * x[:, None] + side * y[:, None]; g = hip + e * d[:, None]
    return shortest(knee - hip, k - hip) @ D1, shortest(ankle - knee, g - k) @ D2, k, g
FINGERS = ("thumb", "index", "middle", "ring", "pinky")
class Flesh:
    """A few points of a body that tell whether its arms run through its trunk or its thighs."""
    def __init__(m, f, V, Q, bone, share):
        T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = unit(np.stack([np.bincount(T.ravel(), np.repeat(n[:, k], 3), len(V)) for k in range(3)], 1)); used = np.zeros(len(V), bool); used[T] = True; main = np.array(f.names)[bone[np.arange(len(V)), share.argmax(1)]]; kind = np.array([x.split("_")[0] for x in main]); side = np.array([x[-1] for x in main]); pick = lambda k, step: np.flatnonzero(used & k)[::step]; m.parts = {}
        for name, i in dict(trunk=pick(np.isin(kind, ("pelvis", "spine", "thigh")), 2), l=pick(np.isin(kind, ("hand", "lowerarm") + FINGERS) & (side == "l"), 5), r=pick(np.isin(kind, ("hand", "lowerarm") + FINGERS) & (side == "r"), 5)).items(): m.parts[name] = (V[i], N[i], bone[i], share[i])
    def posed(m, name, f, D, j, turn=False):
        V, N, bone, share = m.parts[name]; X, O = np.zeros_like(V), np.zeros_like(V)
        for k in range(bone.shape[1]):
            b, w = bone[:, k], share[:, k:k + 1]; X += w * (np.einsum("nij,nj->ni", D[b], V - f.J[b]) + j[b])
            if turn: O += w * np.einsum("nij,nj->ni", D[b], N)
        return (X, unit(O)) if turn else X
def apart(f, D, hips, flesh, gap, loop, step=3, rounds=6):
    """Arms that would run through the body or its clothes are led around it: the whole arm turns a little in the shoulder. Gives the smallest distance that is left."""
    n = len(D); at = np.arange(0, n, step); left = 9.
    for k in range(rounds):
        j = M.joints(f, D, hips); W = {s: np.zeros((len(at), 3)) for s in "lr"}; left = 9.
        for q, t in enumerate(at):
            B, N = flesh.posed("trunk", f, D[t], j[t], True); bb = (B * B).sum(1)
            for s in "lr":
                A = flesh.posed(s, f, D[t], j[t]); d = (A * A).sum(1)[:, None] + bb[None] - 2 * A @ B.T; w = d.argmin(1); v = A - B[w]; far = np.linalg.norm(v, axis=1); along = (v * N[w]).sum(1); far = np.where(along < 0, -far, far); i = far.argmin(); left = min(left, far[i])
                if far[i] < gap: r = A[i] - j[t, f.at[f"upperarm_{s}"]]; o = N[w[i]]; W[s][q] = np.cross(r, o * (gap - far[i])) / (r @ r)
        if k + 1 == rounds or not any(np.abs(w).max() > 1e-4 for w in W.values()): break
        for s in "lr":
            w = np.stack([np.interp(np.arange(n), np.r_[at, n], np.r_[W[s][:, x], W[s][0, x] if loop else W[s][-1, x]]) for x in range(3)], 1); w = soft(w, 3.2, loop) * 1.25; a = np.linalg.norm(w, axis=1); R = matrix(np.concatenate([unit(w) * np.sin(a / 2)[:, None], np.cos(a / 2)[:, None]], 1)); R[a < 1e-9] = np.eye(3)
            for b in [f.at[f"{x}_{s}"] for x in ("upperarm", "lowerarm", "hand")] + [i for x, i in f.at.items() if x.endswith(f"_{s}") and x.split("_")[0] in FINGERS]: D[:, b] = R @ D[:, b]
    return D, float(left)
STRAIGHT, LEAN = .9990, .060  # how far a leg is stretched that somebody stands on, and how far the hips are in front of the ankles (share of the height of the hips)
def closer(f, D, hips, on, near, toes):
    """People who stand do it with their feet about a hand's length apart and the toes a little outwards; the man who was recorded stood with his legs wide. Turns every leg in the hip and gives how far each foot has to go (metres to the side), so that the feet still stand still."""
    j = M.joints(f, D, hips); long = lambda q: np.mean([np.linalg.norm(q[s] - j[:, f.at[f"thigh_{s}"]], axis=1) for s in "lr"], 0); feet = {s: j[:, f.at[f"foot_{s}"]] for s in "lr"}; still = {s: (lambda k: k if k.any() else ~k)(on[:, 2 * q] | on[:, 2 * q + 1]) for q, s in enumerate("lr")}; x, y = ({s: float(np.median(feet[s][still[s], i])) for s in "lr"} for i in (0, 1)); mid = (x["l"] + x["r"]) / 2; move = {s: (mid - x[s]) * (1 - near) for s in "lr"}; before = long(feet)
    for s, sg in (("l", -1.), ("r", 1.)):
        c, q = np.cos(np.radians(toes)), sg * np.sin(np.radians(toes)); R = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.]])
        for b in ("thigh", "calf", "foot", "ball"): D[:, f.at[f"{b}_{s}"]] = R @ D[:, f.at[f"{b}_{s}"]]
    after = long({s: feet[s] + (move[s], 0, 0) for s in "lr"}); hips = hips.copy(); hips[:, 2] += float(np.median(before - after)); hips[:, 1] += max(0., float(np.median(np.mean([feet[s][:, 1] - j[:, f.at[f"thigh_{s}"], 1] for s in "lr"], 0))) - LEAN * f.hip); j = M.joints(f, D, hips); L = np.mean([np.linalg.norm(f.J[f.at[f"calf_{s}"]] - f.J[f.at[f"thigh_{s}"]]) + np.linalg.norm(f.J[f.at[f"foot_{s}"]] - f.J[f.at[f"calf_{s}"]]) for s in "lr"]); reach_ = np.max([np.linalg.norm(feet[s] + (move[s], 0, 0) - j[:, f.at[f"thigh_{s}"]], axis=1) for s in "lr"], 0); hips[:, 2] += max(0., L * STRAIGHT - float(np.quantile(reach_, .20)))
    return D, hips, {s: (x[s] + move[s], y[s]) for s in "lr"}
def fitted(f, kind, clip, flesh=None, gap=.02, data=None, near=.60, toes=15.):
    """(turn of every bone against the rest pose, way of the hips in metres, joints, information) of one movement for the skeleton f."""
    d = data if data is not None else np.load(FILE); g = lambda k: d[f"{kind}_{clip}_{k}"]; D = matrix(g("turn") / 32767.); hips = g("hips").astype(float) * f.hip; on = g("sole") > 0; loop = bool(g("loop")); v = float(g("speed")) * f.hip / M.FPS; n = len(D)
    aim = None
    if v < .002 and clip != "sit" and near < 1: D, hips, aim = closer(f, D, hips, on, near, toes)
    j = M.joints(f, D, hips); left = 9.
    def points():
        out = []
        for s in "lr": a, b = f.at[f"foot_{s}"], f.at[f"ball_{s}"]; out += [j[:, a] + D[:, a] @ np.array((0, .042, f.lift - f.J[a][2])), j[:, b] + D[:, b] @ np.array((0, 0, f.lift - f.J[b][2]))]
        return out
    goals = {}
    for q, s in enumerate("lr"):
        a, b = f.at[f"foot_{s}"], f.at[f"ball_{s}"]; both = soft((on[:, 2 * q] & on[:, 2 * q + 1]).astype(float), 1.4, loop); toe = soft(on[:, 2 * q + 1].astype(float), 1.2, loop); D[:, a] = matrix(slerp(quat(D[:, a]), quat(flat(D[:, a])), both)); D[:, b] = matrix(slerp(quat(D[:, b]), quat(flat(D[:, b])), toe)); j[:, b] = j[:, a] + D[:, a] @ (f.J[b] - f.J[a])
    P = points()
    for q, s in enumerate("lr"):
        a = f.at[f"foot_{s}"]; ch, cb = (fixes(P[2 * q + k], on[:, 2 * q + k], v, f.lift, loop) for k in (0, 1)); wh, wb = (soft(on[:, 2 * q + k].astype(float), 1.2, loop)[:, None] + .02 for k in (0, 1)); c = (ch * wh + cb * wb) / (wh + wb); low = np.minimum(P[2 * q][:, 2], P[2 * q + 1][:, 2]) + c[:, 2]; c[:, 2] += np.maximum(f.lift - low, 0)
        if aim:
            still = on[:, 2 * q] | on[:, 2 * q + 1]; still = still if still.any() else ~still
            for i in (0, 1): c[:, i] += aim[s][i] - float(np.median((j[:, a, i] + c[:, i])[still]))
        goals[s] = j[:, a] + c
    need = np.zeros(n)
    for s in "lr":  # where a leg is too short for its spot the hips come down
        h, k, a = (f.at[f"{b}_{s}"] for b in ("thigh", "calf", "foot")); L = (np.linalg.norm(f.J[k] - f.J[h]) + np.linalg.norm(f.J[a] - f.J[k])) * (.9975 if aim is None else .9994); v_ = goals[s] - j[:, h]; r = np.sqrt(np.maximum(L ** 2 - v_[:, 0] ** 2 - v_[:, 1] ** 2, 1e-9)); need = np.maximum(need, -v_[:, 2] - r)
    if need.max() > 0: w = 4; q = np.pad(np.maximum(need, 0), w, mode="wrap" if loop else "edge"); q = np.array([q[i:i + 2 * w + 1].max() for i in range(n)]); hips[:, 2] -= soft(q, 2.2, loop); j = M.joints(f, D, hips)
    miss = 0.
    for s in "lr": h, k, a = (f.at[f"{b}_{s}"] for b in ("thigh", "calf", "foot")); D[:, h], D[:, k], _, end = reach(j[:, h], j[:, k], j[:, a], goals[s], D[:, h], D[:, k], .9985 if aim is None else .9996); miss = max(miss, float(np.linalg.norm(end - goals[s], axis=1).max()))
    if flesh is not None and clip != "sit": D, left = apart(f, D, hips, flesh, gap, loop)
    j = M.joints(f, D, hips); P = np.stack(points(), 1); way = np.array((0, -v, 0)) * np.arange(n)[:, None, None]; w = P + way; slip = [np.linalg.norm(np.diff(w[:, q, :2], axis=0), axis=1)[on[1:, q] & on[:-1, q]] * M.FPS for q in range(4)]; return D, hips, j, dict(slip=float(np.mean(np.concatenate(slip))) if any(len(x) for x in slip) else 0., low=float(P[..., 2].min() - f.lift), miss=miss, down=float(max(need.max(), 0)), speed=v * M.FPS, loop=loop, arms=left)
def local(f, parent, turn, D, hips, j):
    """What a GLB wants: the turn of every bone against its parent (frames, bones, 4) in the axes of the file, and the places of the four bones that do not move with the parent they have there."""
    W = np.einsum("ij,njk->nik", np.eye(3), D.reshape(-1, 3, 3)).reshape(D.shape) @ turn; Q = np.empty(D.shape[:2] + (4,))
    for b, p in enumerate(parent): Q[:, b] = quat(M.UP.T @ W[:, b] if p < 0 else np.swapaxes(W[:, p], 1, 2) @ W[:, b])
    moved = {b: np.einsum("nji,nj->ni", W[:, parent[b]], j[:, b] - j[:, parent[b]]) for b in range(len(parent)) if parent[b] != f.up[b]}; return Q, hips @ M.UP, moved
# ---------------------------------------------------------------- the face
LIPS = ("v_a", "v_i", "v_u", "v_e", "v_o"); CONSONANTS = ("v_m", "v_f", "v_s", "v_n")
def faces(f, D, names, seed, talk=False):
    """The weights of the expressions for every frame of a loop (frames x names): blinks, eyes that run ahead of the head, small changes of brows and mouth, and for talking people lips that form syllables."""
    n = len(D); g = np.random.default_rng(seed); out = {k: np.zeros(n) for k in names}; F = M.FPS; t = np.arange(n) / F; T = n / F; bump = lambda at, up, hold, down: (lambda x: np.interp(x, (0, up, up + hold, up + hold + down), (0, 1, 1, 0)))((t - at) % T)
    x = g.uniform(.5, 1.6)
    while x < T - .5:
        out["blink"] = np.maximum(out["blink"], bump(x, .075, .035, .17) * g.uniform(.92, 1.)); x += .34 if g.random() < .13 else float(np.clip(g.lognormal(1.12, .45), 1.3, 7.))
    H = D[:, f.at["head"]]; look = H @ np.array((0, -1., 0)); yaw, pitch = np.unwrap(np.arctan2(look[:, 0], -look[:, 1])), np.arcsin(np.clip(look[:, 2], -1, 1)); near = lambda a, k: np.roll(a, -k); ex, ey = np.degrees(near(yaw, 6) - yaw) * 1.15, np.degrees(near(pitch, 6) - pitch) * .9; k = 0
    while k < n: m = int(g.uniform(.5, 2.2) * F); ex[k:k + m] += g.normal(0, 3.2); ey[k:k + m] += g.normal(-.6, 1.6); k += m
    ex, ey = np.clip(soft(ex, .8, True), -22, 22), np.clip(soft(ey, .8, True), -14, 14); out["look_left"], out["look_right"], out["look_up"], out["look_down"] = np.maximum(ex, 0) / 26, np.maximum(-ex, 0) / 26, np.maximum(ey, 0) / 19, np.maximum(-ey, 0) / 24; out["blink"] = np.maximum(out["blink"], out["look_down"] * .35)
    out["smile"] = .05 + .05 * (1 + M.wander(n, g, 2.5)); out["brows"] = .05 * (1 + M.wander(n, g, 1.6))
    if talk:
        x, end = .6, T - .9
        while x < end:
            stop = min(x + g.uniform(1.4, 3.2), end); out["brows"] = np.maximum(out["brows"], bump(x + g.uniform(0, .5), .16, g.uniform(.1, .4), .35) * g.uniform(.2, .5))
            while x < stop: long = g.uniform(.15, .25); c, v = g.choice(CONSONANTS, p=(.24, .1, .26, .4)), g.choice(LIPS, p=(.42, .20, .16, .12, .10)); out[c] = np.maximum(out[c], bump(x - .035, .045, .02, .06) * g.uniform(.45, .85)); out[v] = np.maximum(out[v], bump(x + .03, long * .42, .02, long * .62) * g.uniform(.38, .82)); x += long
            x += g.uniform(.25, .75)
    return np.stack([np.clip(out[k], 0, 1) for k in names], 1)
