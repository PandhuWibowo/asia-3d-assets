"""Shrink a GLB within the core of glTF, so that every engine opens it: no texture coordinates where no texture is used, corner colours as bytes, and short indices.
    python3 tools/lib/squeeze.py file.glb ...    also turns files with KHR_mesh_quantization, which Godot 4.8 refuses, into plain ones"""
import json, struct, sys, numpy as np
KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def squeeze(path):
    raw = open(path, "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + n]); data = raw[28 + n:]; out, views, access, done = bytearray(), [], [], {}
    def read(i):
        """The values of an accessor as rows. Normalized integers come back as fractions."""
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; kind = np.dtype(KIND[a["componentType"]]); w = WIDE[a["type"]]
        q = np.ndarray((a["count"], w), kind, data, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride", w * kind.itemsize), kind.itemsize)); return np.maximum(q / np.float32(np.iinfo(kind).max), -1).astype(np.float32) if a.get("normalized") else q
    def view(b, **k):
        while len(out) % 4: out.append(0)
        views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **k)); out.extend(b); return len(views) - 1
    def store(q, code, kind, target, **k): q = np.ascontiguousarray(q, KIND[code]); access.append(dict(bufferView=view(q.tobytes(), target=target), componentType=code, count=len(q), type=kind, **k)); return len(access) - 1
    if g.get("animations") or g.get("skins"): raise ValueError("only for models that do not move")
    for im in g.get("images", []): v = g["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); im["bufferView"] = view(data[o:o + v["byteLength"]])
    for node in g["nodes"]:
        if "mesh" not in node: continue
        if "rotation" in node or "matrix" in node or node.get("children"): raise ValueError("mesh nodes must not be turned or have children")
        move, scale = np.array(node.pop("translation", [0, 0, 0]), np.float64), np.array(node.pop("scale", [1, 1, 1]), np.float64)
        if min(scale) <= 0 or max(scale) - min(scale) > 1e-9 * max(scale): raise ValueError("mesh nodes must have one scale")
        if done.setdefault(node["mesh"], (*move, *scale)) != (*move, *scale): raise ValueError("a mesh is used in two places")
        if done.get(("seen", node["mesh"])): continue
        done["seen", node["mesh"]] = True
        for p in g["meshes"][node["mesh"]]["primitives"]:
            if p.get("targets"): raise ValueError("shape keys are not supported")
            mat = g["materials"][p["material"]]; at = p["attributes"]; pos = (read(at["POSITION"]) * scale + move).astype(np.float32); nor = read(at["NORMAL"]).astype(np.float32); nor = nor / np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
            new = dict(POSITION=store(pos, 5126, "VEC3", 34962, min=pos.min(0).tolist(), max=pos.max(0).tolist()), NORMAL=store(nor, 5126, "VEC3", 34962))
            if any("Texture" in k for b in (mat, mat.get("pbrMetallicRoughness", {}), *mat.get("extensions", {}).values()) for k in b) and "TEXCOORD_0" in at: new["TEXCOORD_0"] = store(read(at["TEXCOORD_0"]), 5126, "VEC2", 34962)
            if "COLOR_0" in at:  # shading baked into the corners
                c = read(at["COLOR_0"]); k = np.full((len(c), 4), 255, np.uint8); k[:, :c.shape[1]] = np.round(c * 255); new["COLOR_0"] = store(k, 5121, "VEC4", 34962, normalized=True)
            i = read(p["indices"]); code = 5123 if len(pos) < 65535 else 5125; p["attributes"] = new; p["indices"] = store(i, code, "SCALAR", 34963)
    g["accessors"], g["bufferViews"] = access, views
    while len(out) % 4: out.append(0)
    g["buffers"] = [dict(byteLength=len(out))]
    for k in ("extensionsUsed", "extensionsRequired"):
        g[k] = [e for e in g.get(k, []) if e != "KHR_mesh_quantization"]
        if not g[k]: del g[k]
    head = json.dumps(g, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4); open(path, "wb").write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(head) + len(out), len(head), 0x4E4F534A) + head + struct.pack("<II", len(out), 0x004E4942) + out)

if __name__ == "__main__":
    for f in sys.argv[1:]: squeeze(f); print(f)
