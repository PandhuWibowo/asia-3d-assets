"""Takes the skeleton and the movements (standing, walking, running, talking, sitting) out of finished characters and keeps them in one small file, so that new people move the same way.
    python3 tools/people/clips.py assets/characters tools/people/clips.npz
The movements were recorded by the Carnegie Mellon motion capture lab (mocap.cs.cmu.edu, free for every use) and put on our skeleton by tools/characters/motion.py.
For the man (m) and the woman (w): m_names, m_parent, m_rest (4 x 4, world, glTF axes: Y up, facing +Z), and for every clip m_idle_turn (frames x bones x 4, the turns as they stand in the file), m_idle_hips (frames x 3, how far the hips move, for hips one metre above the ground), 24 frames a second."""
import json, os, struct, sys
import numpy as np
KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(f): b = open(f, "rb").read(); k = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + k]), b[28 + k:]
def numbers(j, d, i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(d, KIND[a["componentType"]], a["count"] * WIDE[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)
def turned(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def placed(n): m = np.eye(4); m[:3, :3] = turned(n.get("rotation", (0, 0, 0, 1))) * np.array(n.get("scale", (1, 1, 1))); m[:3, 3] = n.get("translation", (0, 0, 0)); return m
def person(path, clips):
    j, d = load(path); N = j["nodes"]; up = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; J = {i for i in j["skins"][0]["joints"] if not N[i]["name"].startswith("Bip01")}; order = []
    def visit(i):
        if i in J: order.append(i)
        for c in N[i].get("children", []): visit(c)
    for i in range(len(N)):
        if i not in up: visit(i)
    world = lambda i: (world(up[i]) if i in up else np.eye(4)) @ placed(N[i]); names = [N[i]["name"] for i in order]; out = dict(names=np.array(names), parent=np.array([names.index(N[up[i]]["name"]) if up.get(i) in J else -1 for i in order], np.int8), rest=np.array([world(i) for i in order], np.float32)); hip = out["rest"][names.index("pelvis"), 1, 3]
    for a in j["animations"]:
        if a["name"] not in clips: continue
        n = max(j["accessors"][s["input"]]["count"] for s in a["samplers"]); turn = np.empty((n, len(order), 4)); turn[:] = [N[i].get("rotation", (0, 0, 0, 1)) for i in order]; way = np.zeros((n, 3)); T = max(numbers(j, d, s["input"]).max() for s in a["samplers"]); at = np.linspace(0, T, n)
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; t, v = numbers(j, d, s["input"]).ravel(), numbers(j, d, s["output"]).astype(float); v = v[1::3] if s.get("interpolation") == "CUBICSPLINE" else v; k = c["target"]["node"]
            if k not in J: continue
            i = np.clip(np.searchsorted(t, at - 1e-6) - 1, 0, max(len(t) - 2, 0)); w = np.clip((at - t[i]) / np.maximum(t[np.minimum(i + 1, len(t) - 1)] - t[i], 1e-9), 0, 1)[:, None]; v = v[i] * (1 - w) + v[np.minimum(i + 1, len(t) - 1)] * w
            if c["target"]["path"] == "rotation": turn[:, order.index(k)] = v / np.linalg.norm(v, axis=1, keepdims=True)
            elif N[k]["name"] == "pelvis": way = (v - np.array(N[k].get("translation", (0, 0, 0)))) / hip
        out[a["name"] + "_turn"], out[a["name"] + "_hips"], out[a["name"] + "_long"] = np.round(turn * 32767).astype(np.int16), way.astype(np.float32), np.float32(T); print(path.split("/")[-1], a["name"], n, "frames", round(float(T), 3), "s, hips up and down", (way[:, 1].min() * hip).round(3), (way[:, 1].max() * hip).round(3))
    return out
if __name__ == "__main__":
    A, OUT = sys.argv[1:3]; all_ = {}; four = ("idle", "walk", "run", "talk")
    for k, n in (("m", "ojol_rider"), ("w", "villager_woman")): all_.update({f"{k}_{x}": v for x, v in person(f"{A}/{n}/{n}.glb", four + ("sit",)).items()})
    np.savez_compressed(OUT, **all_); print("CLIPS written", OUT, f"{os.path.getsize(OUT) / 1000:.0f} kB", list(all_["m_names"]))
