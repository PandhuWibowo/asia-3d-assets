"""A body in our skeleton: tools/people/bodies.npz holds the shapes, tools/people/moves.npz the skeleton and the movements.
Coordinates as Blender counts them, in metres: x = the left side of the person, -y = forwards, z = up. The person stands on z = 0.
The body is brought into the rest pose of our characters (arms halfway down), so that the movements fit. Clothes are sewn around the standing person (first frame of "idle") and taken back to the rest pose afterwards (Body.back)."""
import math, os
import gait
import numpy as np
HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "people"); F32 = np.float32; UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
SHAPES = np.load(f"{HOME}/bodies.npz"); CLIPS = np.load(f"{HOME}/moves.npz"); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def turned(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def shortest(a, b):
    """The smallest turn that brings the direction a onto b."""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v, c = np.cross(a, b), float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def frame(a, b): a = unit(a); c = unit(np.cross(a, b)); return np.stack([a, np.cross(c, a), c], 1)
class Rig:
    """The skeleton of our men (m) or women (w)."""
    def __init__(r, kind):
        g = lambda k: CLIPS[f"{kind}_{k}"]; r.kind, r.names, r.parent, rest = kind, [str(x) for x in g("names")], g("parent").astype(int), g("rest").astype(float); r.at = {n: i for i, n in enumerate(r.names)}; r.turn = UP @ rest[:, :3, :3]; r.where = rest[:, :3, 3] @ UP.T; r.clips = [k[2:-5] for k in CLIPS.files if k[0] == kind and k.endswith("_turn")]
def spread(D, J, parent, hips=0.):
    """Where the joints J go when every bone turns by D."""
    j = np.empty_like(J)
    for b, p in enumerate(parent): j[b] = J[b] + hips if p < 0 else j[p] + D[p] @ (J[b] - J[p])
    return j
def bent(V, bone, share, D, J, j):
    """The points V, carried by their bones: D = turns, J -> j = the joints before and after."""
    out = np.zeros((len(V), 3))
    for k in range(bone.shape[1]): b = bone[:, k]; out += share[:, k:k + 1] * (np.einsum("nij,nj->ni", D[b], V - J[b]) + j[b])
    return out
class Body:
    def __init__(b, name, kind=None, tall=None, lift=0., gap=.022):
        """tall = height in metres, lift = how high the soles of the shoes keep the feet above the floor, gap = how far the hands stay away from the body (room for the clothes)."""
        b.name, b.lift = name, lift; kind = {"f": "w"}.get(kind, kind) or ("m" if name.startswith("man") else "w"); r = b.rig = Rig(kind); order = [r.names.index(str(x)) for x in SHAPES["bones"]]; b.V = SHAPES[name] * float(SHAPES["unit"]); b.Q, b.C, b.UV = SHAPES["quads"].astype(int), SHAPES["corners"].astype(int), SHAPES["uv"] / 65535.
        b.bone = np.array(order)[SHAPES["bone"]]; b.share = SHAPES["share"] / 255.; b.share /= b.share.sum(1, keepdims=True); b.J = np.empty((len(order), 3)); b.J[order] = SHAPES[name + "_joints"]; b.eyes = SHAPES[name + "_eyes"].astype(float).reshape(-1, 3); k = tall / np.ptp(b.V[:, 2]) if tall else 1.; b.V, b.J, b.eyes = b.V * k, b.J * k, b.eyes * k; b.to_rest()
        b.hip = b.J[r.at["pelvis"], 2]; b.gap, b.clips = gap, {}; b.frame = gait.Frame(r.names, r.parent, b.J, lift); b.flesh = gait.Flesh(b.frame, b.V, b.Q, b.bone, b.share); b.stand("idle", 0)
    def to_rest(b):
        r, J, P = b.rig, b.J, b.rig.where; at = r.at; D = np.repeat(np.eye(3)[None], len(J), 0); way = lambda X, a, c: X[at[c]] - X[at[a]]
        for s in "lr":
            for a, c in (("upperarm", "lowerarm"), ("lowerarm", "hand"), ("thigh", "calf"), ("calf", "foot")): D[at[f"{a}_{s}"]] = shortest(way(J, f"{a}_{s}", f"{c}_{s}"), way(P, f"{a}_{s}", f"{c}_{s}"))
            palm = lambda X: frame(way(X, f"hand_{s}", f"middle_01_{s}"), way(X, f"pinky_01_{s}", f"index_01_{s}")); H = D[at[f"hand_{s}"]] = palm(P) @ palm(J).T
            for f in ("thumb", "index", "middle", "ring", "pinky"):
                for k in (1, 2): D[at[f"{f}_0{k}_{s}"]] = shortest(H @ way(J, f"{f}_0{k}_{s}", f"{f}_0{k + 1}_{s}"), way(P, f"{f}_0{k}_{s}", f"{f}_0{k + 1}_{s}")) @ H
                D[at[f"{f}_03_{s}"]] = D[at[f"{f}_02_{s}"]]
            a, c = way(J, f"foot_{s}", f"ball_{s}"), way(P, f"foot_{s}", f"ball_{s}"); y = math.atan2(c[1], c[0]) - math.atan2(a[1], a[0]); D[at[f"foot_{s}"]] = D[at[f"ball_{s}"]] = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        j = spread(D, J, r.parent); b.V = bent(b.V, b.bone, b.share, D, J, j); low = b.V[:, 2].min() - b.lift; b.V[:, 2] -= low; j[:, 2] -= low; b.eyes[:, 2] -= low; b.J = j
    def clip(b, name):
        """One movement, fitted to this body: (turn of every bone against the rest pose, way of the hips, joints, information)."""
        if name not in b.clips: b.clips[name] = gait.fitted(b.frame, b.rig.kind, name, b.flesh, b.gap, CLIPS)
        return b.clips[name]
    def stand(b, clip, frame):
        """The pose that the clothes are made for."""
        D, _, j, _ = b.clip(clip); b.D, b.j = D[frame], j[frame]; b.S = b.there(b.V, b.bone, b.share); b.floor = b.S[:, 2].min(); return b.S
    def there(b, V, bone, share): return bent(V, bone, share, b.D, b.J, b.j)
    def back(b, S, bone, share):
        """From the standing pose to the rest pose."""
        M, t = np.zeros((len(S), 3, 3)), np.zeros((len(S), 3))
        for k in range(bone.shape[1]): i = bone[:, k]; w = share[:, k]; M += w[:, None, None] * b.D[i]; t += w[:, None] * (b.j[i] - np.einsum("nij,nj->ni", b.D[i], b.J[i]))
        return np.linalg.solve(M, (S - t)[..., None])[..., 0]
def triangles(Q): Q = np.asarray(Q); return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]][Q[:, 2] != Q[:, 3]]])
class Room:
    """How far every place around a solid thing is from its surface (negative inside), on a grid. Clothes ask it where they have to stop."""
    def __init__(r, V, Q, step=.005, reach=.035, room=.10, box=None):
        from mathutils.bvhtree import BVHTree
        lo, hi = (V.min(0) - room, V.max(0) + room) if box is None else (np.array(box[0], float), np.array(box[1], float)); r.lo, r.step = lo, step; r.n = n = np.ceil((hi - lo) / step).astype(int) + 1; r.D = np.full(n, reach, F32); T = triangles(Q); r.tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; k = max(2, int(np.ceil(np.linalg.norm(np.concatenate([b - a, c - a]), axis=1).max() / step)))
        near = np.zeros(n, bool); u, v = np.meshgrid(np.linspace(0, 1, k + 1), np.linspace(0, 1, k + 1)); ok = u + v <= 1
        for s, t in zip(u[ok], v[ok]): i = np.round((a + (b - a) * s + (c - a) * t - lo) / step).astype(int); i = np.clip(i, 0, n - 1); near[i[:, 0], i[:, 1], i[:, 2]] = True
        m = int(np.ceil(reach / step)); shell = near
        for _ in range(m): g = shell.copy(); g[1:] |= shell[:-1]; g[:-1] |= shell[1:]; g[:, 1:] |= shell[:, :-1]; g[:, :-1] |= shell[:, 1:]; g[:, :, 1:] |= shell[:, :, :-1]; g[:, :, :-1] |= shell[:, :, 1:]; shell = g
        I = np.argwhere(shell); P = lo + I * step; near_ = r.tree.find_nearest; d = np.empty(len(P), F32)
        for q, p in enumerate(P.tolist()): x, nn, _, far = near_(p); d[q] = far if (p[0] - x[0]) * nn[0] + (p[1] - x[1]) * nn[1] + (p[2] - x[2]) * nn[2] >= 0 else -far
        r.D[I[:, 0], I[:, 1], I[:, 2]] = np.clip(d, -reach, reach); inside = r.D < 0; out = np.zeros(n, bool); known = shell
        fill = np.where(known, r.D, np.nan)  # what lies deeper inside than the shell reaches is found column by column
        F = np.moveaxis(fill, 2, 0).copy(); blank = np.isnan(F); deep = blank.copy()  # from below and from above: above a thing that is open, like a shoe, there is no inside
        for way in (range(len(F)), range(len(F) - 1, -1, -1)):
            last = np.zeros(F.shape[1:], bool)
            for z in way: last = np.where(blank[z], last, F[z] < 0); deep[z] &= last
        F = np.where(blank, np.where(deep, F32(-reach), F32(reach)), F)
        r.D = np.moveaxis(F, 0, 2).astype(F32); deep = (r.D <= -reach + 1e-6); A = np.where(deep, 9., np.abs(r.D)).astype(F32)
        for _ in range(3):  # and gets a way out as well, so that no piece of cloth stays stuck in the body
            for ax in range(3):
                B = np.moveaxis(A, ax, 0)
                for i in range(1, len(B)): np.minimum(B[i], B[i - 1] + F32(step), out=B[i])
                for i in range(len(B) - 2, -1, -1): np.minimum(B[i], B[i + 1] + F32(step), out=B[i])
        r.D = np.where(deep, -np.minimum(A, 1.), r.D).astype(F32)
    def __call__(r, X):
        """(distance, direction outwards) at the places X."""
        g = (X - r.lo) / r.step; i = np.clip(np.floor(g).astype(int), 0, r.n - 2); f = (g - i).astype(F32); x, y, z = i.T; D = r.D; c = [[[D[x + a, y + b, z + e] for e in (0, 1)] for b in (0, 1)] for a in (0, 1)]; u, v, w = f.T; mix = lambda p, q, t: p + (q - p) * t
        X0, X1 = [mix(mix(c[a][0][0], c[a][0][1], w), mix(c[a][1][0], c[a][1][1], w), v) for a in (0, 1)]; d = mix(X0, X1, u); gx = X1 - X0
        Y = [mix(mix(c[0][b][0], c[0][b][1], w), mix(c[1][b][0], c[1][b][1], w), u) for b in (0, 1)]; Z = [mix(mix(c[0][0][e], c[0][1][e], v), mix(c[1][0][e], c[1][1][e], v), u) for e in (0, 1)]; n = np.stack([gx, Y[1] - Y[0], Z[1] - Z[0]], 1); return d, n / np.maximum(np.sqrt((n * n).sum(1, keepdims=True)), 1e-9)
    def also(r, other, gap=0.): """Joins another solid of the same grid: whatever is nearer counts."""; r.D = np.minimum(r.D, other.D - gap); return r
