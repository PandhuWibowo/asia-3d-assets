"""Shrink a GLB with KHR_mesh_quantization: 16-bit positions, 8-bit normals and corner colours, and no texture coordinates where no texture is used."""
import json, struct, numpy as np
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def squeeze(path, positions=True):
    """positions=False keeps positions as metres, for viewers whose shaders read them."""
    raw = open(path, "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + n]); data = raw[28 + n:]; out, views, access = bytearray(), [], []
    def read(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); w = WIDE[a["type"]]; return np.frombuffer(data, KIND[a["componentType"]], a["count"] * w, o).reshape(-1, w)
    def view(b, **k):
        while len(out) % 4: out.append(0)
        views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(b), **k)); out.extend(b); return len(views) - 1
    def store(q, code, kind, target, stride=None, **k): access.append(dict(bufferView=view(q.tobytes(), target=target, **(dict(byteStride=stride) if stride else {})), componentType=code, count=len(q), type=kind, **k)); return len(access) - 1
    for im in g.get("images", []): v = g["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); im["bufferView"] = view(data[o:o + v["byteLength"]])
    for node in g["nodes"]:
        if "mesh" not in node: continue
        if any(k in node for k in ("translation", "rotation", "scale", "matrix")): raise ValueError("mesh nodes must sit at the origin")
        prims = g["meshes"][node["mesh"]]["primitives"]; box = [read(p["attributes"]["POSITION"]) for p in prims]; lo = np.min([b.min(0) for b in box], 0); step = float(max(np.max([b.max(0) for b in box], 0) - lo)) / 65535
        if positions: node["translation"] = [float(x) for x in lo]; node["scale"] = [step] * 3
        for p, pos in zip(prims, box):
            mat = g["materials"][p["material"]]; at = p["attributes"]; q = np.zeros((len(pos), 4), np.uint16); q[:, :3] = np.round((pos - lo) / step); nor = np.zeros((len(pos), 4), np.int8); nor[:, :3] = np.round(read(at["NORMAL"]) * 127); new = dict(POSITION=store(q, 5123, "VEC3", 34962, 8, min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()) if positions else store(pos, 5126, "VEC3", 34962, min=pos.min(0).tolist(), max=pos.max(0).tolist()), NORMAL=store(nor, 5120, "VEC3", 34962, 4, normalized=True))
            if "baseColorTexture" in mat.get("pbrMetallicRoughness", {}): new["TEXCOORD_0"] = store(read(at["TEXCOORD_0"]), 5126, "VEC2", 34962)
            if "COLOR_0" in at:  # shading baked into the corners, as bytes
                c = read(at["COLOR_0"]); full = {np.uint8: 255, np.uint16: 65535}.get(c.dtype.type, 1); k = np.full((len(c), 4), 255, np.uint8); k[:, :c.shape[1]] = np.round(c.astype(np.float32) / full * 255); new["COLOR_0"] = store(k, 5121, "VEC4", 34962, 4, normalized=True)
            i = read(p["indices"]); small = len(pos) < 65535; p["attributes"] = new; p["indices"] = store(i.astype(np.uint16 if small else np.uint32), 5123 if small else 5125, "SCALAR", 34963)
    g["accessors"], g["bufferViews"] = access, views
    while len(out) % 4: out.append(0)
    g["buffers"] = [dict(byteLength=len(out))]
    for k in ("extensionsUsed", "extensionsRequired"): g[k] = sorted({*g.get(k, []), "KHR_mesh_quantization"})
    head = json.dumps(g, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4); open(path, "wb").write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(head) + len(out), len(head), 0x4E4F534A) + head + struct.pack("<II", len(out), 0x004E4942) + out)
