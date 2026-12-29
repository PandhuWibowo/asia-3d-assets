"""Finds surfaces that lie on the same spot and look the same way. In a game they flicker, in a render they turn black.
    python3 tools/site/doubled.py bamboo_bench     the ones listed, by name or as a .glb file
    python3 tools/site/doubled.py                  everything that is present
For every pair of parts and materials there is the area in square millimetres and one place to look at: x to the right, y up, z to the front, in millimetres from the origin of the model. A find may be hidden inside the model or under it: look before you change something. Needs NumPy."""
import json, os, pathlib, struct, sys; from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; NEAR, CELL = .012, 4.  # millimetres: how close two surfaces are the same one, and the size of the cells of the search
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); INSIDE = np.array([(1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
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
def spread(lo, count):
    """Every row of lo as often as count says, with the numbers from 0 on beside it."""
    row = np.repeat(np.arange(len(count)), count); return row, np.arange(count.sum()) - np.repeat(np.r_[0, np.cumsum(count)[:-1]], count)
def doubled(T):
    """Pairs of triangles on the same spot: the first, the second, the place, and the area that this place stands for."""
    e, f = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; N = np.cross(e, f); size = np.linalg.norm(N, axis=1); ok = size > 2e-4; N = N / np.maximum(size, 1e-12)[:, None]; own = np.repeat(np.flatnonzero(ok), len(INSIDE)); S = np.einsum("kc,ncd->nkd", INSIDE, T[ok]).reshape(-1, 3)
    lo, hi = (np.floor((k + s) / CELL).astype(np.int64) for k, s in ((T.min(1), -NEAR), (T.max(1), NEAR))); n = hi - lo + 1; small = ok & (n.prod(1) <= 4000); some = np.flatnonzero(small); lo, n = lo[some], n[some]
    row, k = spread(lo, n.prod(1)); cell = lo[row] + np.stack([k // (n[row, 1] * n[row, 2]), k // n[row, 2] % n[row, 1], k % n[row, 2]], 1); key = lambda q: ((q[:, 0] + 2 ** 19) << 42) + ((q[:, 1] + 2 ** 19) << 21) + q[:, 2] + 2 ** 19
    c = key(cell); order = np.argsort(c, kind="stable"); c, tri = c[order], some[row][order]; s = key(np.floor(S / CELL).astype(np.int64)); a, b = np.searchsorted(c, s, "left"), np.searchsorted(c, s, "right"); out = []
    def test(i, u):
        g = (own[i] != u) & ((N[own[i]] * N[u]).sum(1) > .9995); i, u = i[g], u[g]; d = S[i] - T[u, 0]; g = np.abs((d * N[u]).sum(1)) < NEAR; i, u, d = i[g], u[g], d[g]
        ee, ff, ef, de, df = ((p * q).sum(1) for p, q in ((e[u], e[u]), (f[u], f[u]), (e[u], f[u]), (d, e[u]), (d, f[u]))); D = np.maximum(ee * ff - ef ** 2, 1e-18); v, w = (ff * de - ef * df) / D, (ee * df - ef * de) / D; g = (v > .02) & (w > .02) & (v + w < .98); return i[g], u[g]
    for p in range(0, len(S), 40000): row, k = spread(None, b[p:p + 40000] - a[p:p + 40000]); out.append(test(p + row, tri[a[p:p + 40000][row] + k]))
    for u in np.flatnonzero(ok & ~small): i = np.flatnonzero(((S > T[u].min(0) - NEAR) & (S < T[u].max(0) + NEAR)).all(1)); out.append(test(i, np.full(len(i), u)))
    i, u = (np.concatenate(k) for k in zip(*out)); return own[i], u, S[i], size[own[i]] / 2 / len(INSIDE)
def report(path, least=1.):
    T, M, names = load(path); a, b, S, area = doubled(T); lines = []
    if len(a):
        pairs, row = np.unique(np.sort(np.stack([M[a], M[b]], 1), 1), axis=0, return_inverse=True); row = row.ravel(); sums = np.bincount(row, area) / 2
        for k in np.argsort(-sums): one = np.flatnonzero(row == k); lines += [f"    {sums[k]:10,.0f} mm2  {names[pairs[k][0]]} + {names[pairs[k][1]]}  at {', '.join(f'{v:.0f}' for v in S[one[np.argmax(area[one])]])}"] if sums[k] >= least else []
    return "\n".join([f"{pathlib.Path(path).stem}: {'nothing doubled' if not lines else ''}".rstrip(), *lines])
if __name__ == "__main__":
    found = [k if k.endswith(".glb") else next(iter(sorted(ROOT.glob(f"assets/*/{k}/{k}.glb"))), None) or sys.exit(f"There is no asset with the name {k}") for k in sys.argv[1:]] or sorted(p / f"{p.name}.glb" for p in ROOT.glob("assets/*/*") if (p / f"{p.name}.glb").exists())
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as pool:
        for text in pool.map(report, found): print(text, flush=True)
