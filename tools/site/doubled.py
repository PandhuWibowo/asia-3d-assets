# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=2"]
# ///
"""Finds surfaces that lie on the same spot and look the same way. In a game they flicker, in a render they turn black.
    python3 tools/site/doubled.py bamboo_bench     the ones listed, by name or as a .glb file
    python3 tools/site/doubled.py                  everything that is present
    python3 tools/site/doubled.py --hints NAME     only what a player would notice: in sight, two materials, and not tiny for the size of the model
For every pair of parts and materials there is the area in square millimetres and one place to look at: x to the right, y up, z to the front, in millimetres from the origin of the model. "in sight" means that at least one of a few straight lines from there leaves the model or runs a quarter of its size without meeting anything; from below the ground nobody looks. What is not in sight may stay. Needs NumPy; `pipx run tools/site/doubled.py bamboo_bench` brings its own."""
import json, os, pathlib, struct, sys; from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; NEAR, CELL = .012, 4.  # millimetres: how close two surfaces are the same one, and the smallest cells of the search
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); MIX = np.array([73856093, 19349663, 83492791, 2654435761, 4256233, 15485863]) * 1000003; INSIDE = np.array([(1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
def matrix(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    m = np.eye(4); x, y, z, w = n.get("rotation", (0, 0, 0, 1)); m[:3, 3] = n.get("translation", (0, 0, 0))
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1))); return m
def load(path):
    """All triangles in millimetres, the number of their part and material, and the names for these numbers."""
    raw = pathlib.Path(path).read_bytes(); n = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + n]); data = raw[28 + n:]; T, M, names = [], [], []
    def get(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; return np.frombuffer(data, KIND[a["componentType"]], a["count"] * WIDE[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)
    def walk(i, above):
        n = g["nodes"][i]; m = above @ matrix(n)
        for p in g["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            q = get(p["attributes"]["POSITION"]).astype(float); q = q[get(p["indices"]).ravel()] if "indices" in p else q; T.append(((q @ m[:3, :3].T + m[:3, 3]) * 1000).reshape(-1, 3, 3)); M.append(np.full(len(T[-1]), len(names))); names.append(f"{n.get('name', i)}/{g['materials'][p['material']]['name'] if 'material' in p else '-'}")
        for c in n.get("children", ()): walk(c, m)
    for i in g["scenes"][g.get("scene", 0)]["nodes"]: walk(i, np.eye(4))
    return np.concatenate(T), np.concatenate(M), names
def spread(count):
    """Every row as often as count says, with the numbers from 0 on beside it."""
    row = np.repeat(np.arange(len(count)), count); return row, np.arange(count.sum()) - np.repeat(np.r_[0, np.cumsum(count)[:-1]], count)
def doubled(T):
    """Pairs of triangles on the same spot: the first, the second, the place, and the area that this place stands for."""
    e, f = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; N = np.cross(e, f); size = np.linalg.norm(N, axis=1); ok = size > 2e-4; N = N / np.maximum(size, 1e-12)[:, None]; own = np.repeat(np.flatnonzero(ok), len(INSIDE)); S = np.einsum("kc,ncd->nkd", INSIDE, T[ok]).reshape(-1, 3)
    out, left, cell = [], ok.copy(), CELL; key = lambda q: (q.astype(np.int64) * MIX).sum(1); ways = lambda q: np.floor(q / .42 + .5)  # a cell of the search is a place and a direction to look at
    def test(i, u):
        g = (own[i] != u) & ((N[own[i]] * N[u]).sum(1) > .9995); i, u = i[g], u[g]; d = S[i] - T[u, 0]; g = np.abs((d * N[u]).sum(1)) < NEAR; i, u, d = i[g], u[g], d[g]
        ee, ff, ef, de, df = ((p * q).sum(1) for p, q in ((e[u], e[u]), (f[u], f[u]), (e[u], f[u]), (d, e[u]), (d, f[u]))); D = np.maximum(ee * ff - ef ** 2, 1e-18); v, w = (ff * de - ef * df) / D, (ee * df - ef * de) / D; g = (v > .02) & (w > .02) & (v + w < .98); return i[g], u[g]
    while left.any():  # small triangles are found through small cells, larger ones through cells four times as large, and so on
        lo, hi = (np.c_[np.floor((k + s) / cell), ways(N + w)].astype(np.int64) for k, s, w in ((T.min(1), -NEAR, -.032), (T.max(1), NEAR, .032))); n = hi - lo + 1; some = np.flatnonzero(left & (n[:, :3].prod(1) <= 40)); left[some] = False; c, tri = [], []
        for p in range(0, len(some), 50000):
            t = some[p:p + 50000]; row, k = spread(n[t].prod(1)); row = t[row]; c.append(np.zeros(len(row), np.int64)); tri.append(row)
            for j in range(6): c[-1] += (lo[row, j] + k % n[row, j]) * MIX[j]; k //= n[row, j]
        if len(some):
            c, tri = np.concatenate(c), np.concatenate(tri); order = np.argsort(c, kind="stable"); c, tri = c[order], tri[order]
            for p in range(0, len(S), 40000):
                s = key(np.c_[np.floor(S[p:p + 40000] / cell), ways(N[own[p:p + 40000]])]); a = np.searchsorted(c, s, "left"); m = np.searchsorted(c, s, "right") - a; part = np.where(m > 0, np.cumsum(m) // 1000000, -1)
                for q in np.unique(part[m > 0]): i = np.flatnonzero(part == q); row, k = spread(m[i]); out.append(test(p + i[row], tri[a[i][row] + k]))
        cell *= 4
    i, u = (np.concatenate(k) for k in zip(*out)); return own[i], u, S[i], size[own[i]] / 2 / len(INSIDE)
def in_sight(T, places, ways, free):
    """Whether one of the lines from these places, to the side that the surface looks at, stays free."""
    lo, hi = T.min(1), T.max(1); floor = lo[:, 1].min()
    for p, n in zip(places, ways):
        near = T[((lo < p + free) & (hi > p - free)).all(1)]; near = near[((near - p) @ n).max(1) > .3]; e, f = near[:, 1] - near[:, 0], near[:, 2] - near[:, 0]
        side = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); side /= np.linalg.norm(side); up = np.cross(n, side); s = p + n * .4 - near[:, 0]; q = np.cross(s, e)
        for tilt, turn in ((.1, 0), (.6, 0), (.6, 1.57), (.6, 3.14), (.6, 4.71), (1.1, .8), (1.1, 2.4), (1.1, 3.9), (1.1, 5.5)):
            d = n * np.cos(tilt) + (side * np.cos(turn) + up * np.sin(turn)) * np.sin(tilt); far = free if d[1] >= 0 else min(free, (p[1] - floor) / -d[1])
            if far < free * .2: continue
            h = np.cross(d, f); k = (e * h).sum(1); k = np.where(np.abs(k) < 1e-9, np.inf, k); u, v, w = (s * h).sum(1) / k, (q * d).sum(1) / k, (f * q).sum(1) / k
            if not ((u >= 0) & (v >= 0) & (u + v <= 1) & (w > .05) & (w < far)).any(): return True
    return False
def report(path, hints=False):
    T, M, names = load(path); a, b, S, area = doubled(T); lines = []; free = float(np.linalg.norm(np.ptp(T.reshape(-1, 3), 0))) / 4; least = free ** 2 / 1250 if hints else 1.; mat = [n.split("/")[-1] for n in names]
    if len(a):
        pairs, row = np.unique(np.sort(np.stack([M[a], M[b]], 1), 1), axis=0, return_inverse=True); row = row.ravel(); sums = np.bincount(row, area) / 2
        for k in np.argsort(-sums):
            if sums[k] < least: break
            x, y = pairs[k]
            if hints and mat[x] == mat[y]: continue
            one = np.flatnonzero(row == k); one = one[np.argsort(-area[one], kind="stable")][:: max(1, len(one) // 6)][:6]; n = np.cross(T[a[one], 1] - T[a[one], 0], T[a[one], 2] - T[a[one], 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); seen = in_sight(T, S[one], n, free); at = ", ".join(f"{v:.0f}" for v in S[one[0]])
            if not hints: lines.append(f"    {sums[k]:10,.0f} mm2  {'in sight  ' if seen else 'hidden    '}{names[x]} + {names[y]}  at {at}")
            elif seen: lines.append(f"hint  {pathlib.Path(path).stem}: {mat[x]} and {mat[y]} lie on the same spot, {sums[k]:,.0f} mm2 at {at}. It flickers in a game")
    if hints: return "\n".join(lines)
    return "\n".join([f"{pathlib.Path(path).stem}: {'nothing doubled' if not lines else ''}".rstrip(), *lines])
if __name__ == "__main__":
    args = [k for k in sys.argv[1:] if k != "--hints"]; found = [k if k.endswith(".glb") else next(iter(sorted(ROOT.glob(f"assets/*/{k}/{k}.glb"))), None) or sys.exit(f"There is no asset with the name {k}") for k in args] or sorted(p / f"{p.name}.glb" for p in ROOT.glob("assets/*/*") if (p / f"{p.name}.glb").exists())
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as pool:
        for text in pool.map(report, found, [len(args) < len(sys.argv) - 1] * len(found)):
            if text: print(text, flush=True)
