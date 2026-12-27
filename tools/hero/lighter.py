"""Takes triangles out of a finished model where nobody misses them: from flat parts and gentle curves. Points are only left out and never moved, so the pictures stay where they are.
    blender -b --factory-startup -P tools/hero/lighter.py -- thing_hero_2k.glb thing_light.glb 250000
A point may go if the surface, the picture, the shading, and the colour next to it hardly change. Seams of the pictures and open edges stay, and only get fewer points where they run straight."""
import json, struct, sys, time, numpy as np
KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); NONE = np.iinfo(np.int64).max
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-30)
def dot(a, b): return np.einsum("ij,ij->i", a, b)
def total(i, w, n): return np.bincount(i, w, n)
def weld(P, part):
    """The number of the place of every point. Points at the same place in the same part share it."""
    q = np.round((P - P.min(0)) / max(float(np.ptp(P, axis=0).max()), 1e-9) * (2 ** 21 - 1)).astype(np.int64); _, k = np.unique(q[:, 0] << 42 | q[:, 1] << 21 | q[:, 2], return_inverse=True); return np.unique(k.ravel() * (int(part.max()) + 1) + part, return_inverse=True)[1].ravel()

class Edges:
    """Who is next to whom among the triangles that are left. T = corners of the triangles, p = the places of these corners."""
    def __init__(s, T, p, n):
        a, b, wa, wb = p.ravel(), p[:, (1, 2, 0)].ravel(), T.ravel(), T[:, (1, 2, 0)].ravel(); key = np.minimum(a, b) * n + np.maximum(a, b); o = np.argsort(key, kind="stable"); k = key[o]; first = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); s.n = np.diff(np.r_[first, len(k)]); s.key = k[first]
        one = o[first]; two = np.where(s.n > 1, o[np.minimum(first + 1, len(k) - 1)], one); s.half = one, two; s.x, s.y = a[one], b[one]; turned = a[two] != s.x; s.x1, s.y1 = wa[one], wb[one]; s.x2, s.y2 = np.where(turned, wb[two], wa[two]), np.where(turned, wa[two], wb[two])
        s.seam = (s.x1 != s.x2) | (s.y1 != s.y2); s.rim = s.n == 1
        s.corner = np.argsort(a, kind="stable"); s.count = np.bincount(a, minlength=n); s.first = np.r_[0, np.cumsum(s.count)[:-1]]
    def ring(s, u):
        """All corners at the places u: which u each belongs to, its triangle, and its place in that triangle."""
        n = s.count[u]; i = np.repeat(np.arange(len(u)), n); c = s.corner[np.arange(n.sum()) - np.repeat(np.r_[0, np.cumsum(n)[:-1]], n) + s.first[u][i]]; return i, c // 3, c % 3

def thin(P, N, U, C, T, part, most, tol, worst=1., angle=.055, shift=3., say=print):
    """P, N = points and normals, U = list of texture coordinates, C = colours or None, T = triangles, part = the piece of every point. Leaves out points as long as the shape stays within tol metres,
    or worst times that while more than `most` triangles are left. Gives the triangles that remain."""
    P = P - P.mean(0); pid = weld(P, part); n = int(pid.max()) + 1; X = np.zeros((n, 3)); X[pid] = P; N = unit(N.astype(float)); T = T.astype(np.int64); T = T[(pid[T[:, 0]] != pid[T[:, 1]]) & (pid[T[:, 1]] != pid[T[:, 2]]) & (pid[T[:, 2]] != pid[T[:, 0]])]; began = time.time()
    p = pid[T]; e1, e2 = X[p[:, 1]] - X[p[:, 0]], X[p[:, 2]] - X[p[:, 0]]; c = np.cross(e1, e2); area = np.linalg.norm(c, axis=1) / 2; flat = unit(c); wide = []
    for u in U:  # metres that one unit of the picture covers around each point
        d1, d2 = u[T[:, 1]] - u[T[:, 0]], u[T[:, 2]] - u[T[:, 0]]; a2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2; k = T.ravel(); wide.append(np.sqrt(total(k, np.repeat(area, 3), len(P)) / np.maximum(total(k, np.repeat(a2, 3), len(P)), 1e-20)))
    def planes(q, m, d, w):
        """Adds planes with the normals m, the distances d, and the weights w to the places q."""
        for i, v in enumerate((m[:, 0] ** 2, m[:, 0] * m[:, 1], m[:, 0] * m[:, 2], m[:, 1] ** 2, m[:, 1] * m[:, 2], m[:, 2] ** 2, m[:, 0] * d, m[:, 1] * d, m[:, 2] * d, d * d)): Q[:, i] += total(q, v * w, n)
        W[:] += total(q, w, n)
    Q, W, old = np.zeros((n, 10)), np.full(n, 1e-30), np.zeros(n)
    for k in range(3): planes(p[:, k], flat, -dot(flat, X[p[:, 0]]), area)
    E = Edges(T, p, n); hard = np.flatnonzero((E.seam | E.rim) & (E.n < 3))
    for half in E.half:  # walls along rims and seams keep these lines where they are
        t = half[hard] // 3; a, b = E.x[hard], E.y[hard]; along = X[b] - X[a]; m = unit(np.cross(along, flat[t])); w = dot(along, along) * np.where(E.rim[hard], 4., 1.)
        for q in a, b: planes(q, m, -dot(m, X[a]), w)
    limit, rounds = 1., 0
    while len(T) > most:
        rounds += 1
        if rounds > 1: p = pid[T]; E = Edges(T, p, n)
        alive = np.zeros(len(P), bool); alive[T.ravel()] = True; sides = np.bincount(pid[alive], minlength=n); rims = np.bincount(np.r_[E.x[E.rim], E.y[E.rim]], minlength=n); stuck = np.zeros(n, bool); m = E.n > 2; stuck[E.x[m]] = stuck[E.y[m]] = True; go = []
        for a, b, a1, b1, a2, b2 in ((E.x, E.y, E.x1, E.y1, E.x2, E.y2), (E.y, E.x, E.y1, E.x1, E.y2, E.x2)):
            whole = a1 == a2; ok = (E.n < 3) & ~stuck[a] & np.where(whole, (b1 == b2) & (sides[a] == 1), sides[a] == 2) & ((rims[a] == 0) | E.rim & (rims[a] == 2)); go.append(np.stack([v[ok] for v in (a, b, a1, b1, a2, b2, E.n)], 1))
        go = np.concatenate(go); x, y = go[:, 0], X[go[:, 1]]; q = Q[x]; far = np.sqrt(np.maximum(q[:, 0] * y[:, 0] ** 2 + q[:, 3] * y[:, 1] ** 2 + q[:, 5] * y[:, 2] ** 2 + 2 * (q[:, 1] * y[:, 0] * y[:, 1] + q[:, 2] * y[:, 0] * y[:, 2] + q[:, 4] * y[:, 1] * y[:, 2] + q[:, 6] * y[:, 0] + q[:, 7] * y[:, 1] + q[:, 8] * y[:, 2]) + q[:, 9], 0) / W[x])
        m = far <= tol * limit; go, far = go[m], far[m]; far = far + np.linalg.norm(X[go[:, 1]] - X[go[:, 0]], axis=1) * 2e-3
        if len(go):
            o = np.argsort(go[:, 0], kind="stable"); go, far = go[o], far[o]; first = np.flatnonzero(np.r_[True, go[1:, 0] != go[:-1, 0]]); group = np.repeat(np.arange(len(first)), np.diff(np.r_[first, len(go)])); cost = np.full(len(first), np.inf); pick = np.zeros(len(first), np.int64); todo = np.arange(len(first))
            for _ in range(3):  # the best neighbour first, then the next best where that did not work
                least = np.minimum.reduceat(far, first); hit = np.flatnonzero((far == least[group]) & np.isfinite(far)); g, i = np.unique(group[hit], return_index=True); hit = hit[i]; m = ~np.isfinite(cost[g]); g, hit = g[m], hit[m]
                if not len(g): break
                r = judge(go[hit], E, T, pid, X, N, U, C, wide, tol, angle, shift, old, n); cost[g] = r; pick[g] = hit; far[hit] = np.inf
            good = np.flatnonzero(cost <= limit)
        else: good = np.zeros(0, np.int64)
        if not len(good):
            if limit >= worst: break
            limit = min(limit * 1.5, worst); continue
        o = good[np.argsort(cost[good], kind="stable")]; o = o[:max(int(len(o) * .5), 2000)]; go, cost = go[pick[o]], cost[o]; rank = np.full(n, NONE); rank[go[:, 0]] = np.arange(len(go)); least = rank[p].min(1); best = np.full(n, NONE); live = np.flatnonzero(E.count); best[live] = np.minimum.reduceat(least[E.corner // 3], E.first[live])
        m = best[go[:, 0]] == np.arange(len(go)); go, cost = go[m], cost[m]; m = np.sort(np.unique(go[:, 1], return_index=True)[1]); go, cost = go[m], cost[m]; m = np.cumsum(go[:, 6]) <= len(T) - most + 1; go, cost = go[m], cost[m]
        if not len(go): break
        to = np.arange(len(P)); to[go[:, 2]] = go[:, 3]; to[go[:, 4]] = go[:, 5]; T = to[T]; a, b = go[:, 0], go[:, 1]; Q[b] += Q[a]; W[b] += W[a]; old[b] = np.maximum(old[b], cost); p = pid[T]; T = T[(p[:, 0] != p[:, 1]) & (p[:, 1] != p[:, 2]) & (p[:, 2] != p[:, 0])]
        if say and rounds % 10 == 0: say(f"round {rounds}: {len(T)} triangles, limit {limit:.2f}, {time.time() - began:.0f} s")
    if say: say(f"{rounds} rounds: {len(T)} triangles, limit {limit:.2f}, {time.time() - began:.0f} s")
    return T

def judge(go, E, T, pid, X, N, U, C, wide, tol, angle, shift, old, n):
    """How much changes when the place a moves onto its neighbour b, as a share of what is allowed. Infinite if the surface would fold, tear, or touch itself."""
    a, b, a1, b1, b2 = go[:, 0], go[:, 1], go[:, 2], go[:, 3], go[:, 5]; k = len(go); i, t, c = E.ring(a); me, one, two = T[t, c], T[t, (c + 1) % 3], T[t, (c + 2) % 3]; q1, q2 = pid[one], pid[two]; key = np.minimum(b[i], q1) * n + np.maximum(b[i], q1); at = np.minimum(np.searchsorted(E.key, key), len(E.key) - 1)
    shared = total(i, ((E.key[at] == key) & (q1 != b[i])).astype(float), k); bad = shared > go[:, 6]; stay = (q1 != b[i]) & (q2 != b[i]); i, me, one, two, q1, q2 = (v[stay] for v in (i, me, one, two, q1, q2)); A, B, V1, V2 = X[a[i]], X[b[i]], X[q1], X[q2]
    n0, n1 = np.cross(V1 - A, V2 - A), np.cross(V1 - B, V2 - B); size = dot(n1, n1); f0 = unit(n0); f1 = unit(n1); long = np.maximum(np.maximum(dot(V1 - B, V1 - B), dot(V2 - B, V2 - B)), dot(V2 - V1, V2 - V1)); fold = (dot(f0, f1) < .3) | (size < long * long * 1e-7); bad |= total(i, fold.astype(float), k) > 0
    off = np.zeros(k); np.maximum.at(off, i, np.abs(dot(f0, B - A)) * .5); cost = off / tol
    # where the old place lies in the new triangles, for each side of a seam
    side = i * 2 + (me != a1[i]); w0 = dot(n1, np.cross(V2 - V1, A - V1)) / np.maximum(size, 1e-30); w1 = dot(n1, np.cross(B - V2, A - V2)) / np.maximum(size, 1e-30); w = np.stack([w0, w1, 1 - w0 - w1], 1); inside = w.min(1); inside[fold] = -1e9; best = np.full(2 * k, -np.inf); np.maximum.at(best, side, inside); h = np.flatnonzero(inside == best[side]); s, j = np.unique(side[h], return_index=True); h = h[j]
    w = np.maximum(w[h], 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); w[~np.isfinite(w)] = 0; own = me[h]; c0, c1, c2 = np.where(s % 2 == 0, b1[s // 2], b2[s // 2]), one[h], two[h]; blend = lambda v: v[c0] * w[:, :1] + v[c1] * w[:, 1:2] + v[c2] * w[:, 2:]
    more = np.linalg.norm(unit(blend(N)) - N[own], axis=1) / angle
    for u, m in zip(U, wide): more = np.maximum(more, np.linalg.norm(blend(u) - u[own], axis=1) * m[own] / (tol * shift))
    if C is not None: more = np.maximum(more, np.abs(blend(C) - C[own]).max(1) / .05)
    np.maximum.at(cost, s // 2, more); lost = np.ones(2 * k, bool); lost[s] = False; two_sided = go[:, 2] != go[:, 4]; gone = lost[::2] | lost[1::2] & two_sided; cost = np.where(gone, np.maximum(cost, np.linalg.norm(X[a] - X[b], axis=1) / tol), cost); cost = cost + old[a] * .7; cost[bad] = np.inf; return cost

# ---------- GLB files ----------
def rows(j, data, i):
    """The numbers of one accessor."""
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = WIDE[a["type"]]; t = np.dtype(KIND[a["componentType"]]); at = v.get("byteOffset", 0) + a.get("byteOffset", 0); step = v.get("byteStride") or t.itemsize * k
    if step == t.itemsize * k: return np.frombuffer(data, t, a["count"] * k, at).reshape(-1, k)
    return np.lib.stride_tricks.as_strided(np.frombuffer(data, t, 1, at), (a["count"], k), (step, t.itemsize)).copy()
def places(j):
    """The place of every mesh in the model, from the first node that uses it."""
    out = {}
    def turn(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def walk(i, M):
        d = j["nodes"][i]; L = np.eye(4)
        if "matrix" in d: L = np.array(d["matrix"], float).reshape(4, 4).T
        else: L[:3, :3] = turn(d.get("rotation", (0, 0, 0, 1))) * np.array(d.get("scale", (1, 1, 1))); L[:3, 3] = d.get("translation", (0, 0, 0))
        M = M @ L
        if "mesh" in d: out.setdefault(d["mesh"], M)
        for c in d.get("children", []): walk(c, M)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]: walk(i, np.eye(4))
    return out
def lighten(source, target, most, fine=9000., worst=1., say=print, **how):
    """Writes a copy of a GLB with fewer triangles. fine = how many times the allowed error fits into the size of the model. Gives the triangles before and after.
    Surfaces without a picture have no use for texture coordinates, so there the points join across their seams."""
    raw = open(source, "rb").read(); k = struct.unpack("<I", raw[12:16])[0]; j = json.loads(raw[20:20 + k]); data = raw[28 + k:]; at = places(j); parts, base = [], 0; bag = dict(P=[], N=[], T=[], part=[], C=[], U=[[], []], plain=[])
    sets = max(sum(a.startswith("TEXCOORD") for a in p["attributes"]) for m in j["meshes"] for p in m["primitives"]); tint = any("COLOR_0" in p["attributes"] for m in j["meshes"] for p in m["primitives"])
    for mi, m in enumerate(j["meshes"]):
        M = at.get(mi, np.eye(4))
        for p in m["primitives"]:
            a = p["attributes"]; P = rows(j, data, a["POSITION"]) @ M[:3, :3].T + M[:3, 3]; w = len(P); bag["P"].append(P); bag["N"].append(rows(j, data, a["NORMAL"]) @ np.linalg.inv(M[:3, :3])); T = rows(j, data, p["indices"]).reshape(-1, 3).astype(np.int64); bag["T"].append(T + base); bag["part"].append(np.full(w, mi)); parts.append((p, base, w, len(T)))
            look = j["materials"][p["material"]] if "material" in p else {}; plain = not any(k.endswith("Texture") for k in (*look, *look.get("pbrMetallicRoughness", {}))); bag["plain"].append(np.full(w, len(parts) if plain else 0))
            for u in range(sets): bag["U"][u].append(rows(j, data, a[f"TEXCOORD_{u}"]).astype(float) if f"TEXCOORD_{u}" in a and not plain else np.zeros((w, 2)))
            if tint: c = rows(j, data, a["COLOR_0"]) if "COLOR_0" in a else np.ones((w, 4), np.float32); c = c.astype(float) / (1 if c.dtype.kind == "f" else np.iinfo(c.dtype).max); bag["C"].append(np.c_[c, np.ones((w, 4 - c.shape[1]))])
            base += w
    P = np.concatenate(bag["P"]); T = np.concatenate(bag["T"]); N = np.concatenate(bag["N"]); part, plain = np.concatenate(bag["part"]), np.concatenate(bag["plain"]); D = float(np.linalg.norm(np.ptp(P, axis=0))); k = np.flatnonzero(plain)
    if len(k) and not tint: q = np.round(unit(N[k].astype(float)) * 60).astype(np.int64) + 64; _, one = np.unique(weld(P, part)[k] << 21 | q[:, 0] << 14 | q[:, 1] << 7 | q[:, 2], return_inverse=True); _, first, back = np.unique(one.ravel() * (len(parts) + 1) + plain[k], return_index=True, return_inverse=True); to = np.arange(len(P)); to[k] = k[first[back.ravel()]]; T = to[T]
    left = thin(P, N, [np.concatenate(u) for u in bag["U"][:sets]], np.concatenate(bag["C"]) if tint else None, T, part, most, D / fine, worst, say=say, **how)
    blob, views, slots = bytearray(), [], []; owner = np.searchsorted([b for _, b, _, _ in parts], left[:, 0], side="right") - 1
    def put(b, **more): blob.extend(b"\0" * (-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **more)); blob.extend(b); return len(views) - 1
    def number(a, x, kind): slots.append({**{q: v for q, v in a.items() if q not in ("bufferView", "byteOffset", "count", "min", "max")}, "bufferView": put(x.tobytes(), target=kind), "count": len(x), **(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if a.get("min") and len(x) else {})}); return len(slots) - 1
    for i, (p, b, w, _) in enumerate(parts):
        t = left[owner == i] - b; used, t = np.unique(t, return_inverse=True); old = {k: j["accessors"][v] for k, v in p["attributes"].items()}; x = {k: rows(j, data, v)[used] for k, v in p["attributes"].items()}; f = j["accessors"][p["indices"]]; p["empty"] = not len(t)
        if p["empty"]: continue
        p["attributes"] = {k: number(old[k], v, 34962) for k, v in x.items()}; p["indices"] = number(dict(f, componentType=5125, type="SCALAR"), t.reshape(-1, 1).astype(np.uint32), 34963)
    for m in j["meshes"]: m["primitives"] = [{k: v for k, v in p.items() if k != "empty"} for p in m["primitives"] if not p["empty"]]
    for im in j.get("images", []): v = j["bufferViews"][im["bufferView"]]; im["bufferView"] = put(data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
    blob.extend(b"\0" * (-len(blob) % 4)); j.update(accessors=slots, bufferViews=views, buffers=[dict(byteLength=len(blob))]); text = json.dumps(j, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
    with open(target, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    return len(T), len(left)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; print("HERO triangles", *lighten(a[0], a[1], int(a[2]), *map(float, a[3:])), flush=True)
