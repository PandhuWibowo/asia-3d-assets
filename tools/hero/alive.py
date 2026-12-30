"""The light copy of a person for the gallery and the game: bones, expressions, and clips stay as they are, only the pictures become WebP. People are too delicate for lighter.py and Draco, which would move the bones' shares and lose the expressions. Directions take one byte an axis and expressions two (KHR_mesh_quantization), which nobody can see.
    blender -b --factory-startup -P tools/hero/alive.py -- head_man_01_hero_2k.glb head_man_01_hero_web.glb"""
import json, numpy as np, os, struct, sys, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import OpenImageIO as oiio
from pack import split
def webp(data, kind, folder, quality):
    """One picture of a GLB as WebP."""
    a, b = os.path.join(folder, "in." + kind), os.path.join(folder, "out.webp"); open(a, "wb").write(data); ask = oiio.ImageSpec(); ask.attribute("oiio:UnassociatedAlpha", 1); f = oiio.ImageInput.open(a, ask); s = f.spec(); p = f.read_image(0, 0, 0, s.nchannels, "uint8"); f.close(); t = oiio.ImageSpec(s.width, s.height, s.nchannels, "uint8"); t.attribute("Compression", f"webp:{quality}")
    if s.nchannels == 4: t.attribute("oiio:UnassociatedAlpha", 1)
    o = oiio.ImageOutput.create(b)
    if not o.open(b, t) or not o.write_image(p): raise SystemExit(f"WebP: {o.geterror() or oiio.geterror()}")
    o.close(); return open(b, "rb").read()
def short(j, data):
    """Rewrites directions in one byte an axis and the ways of the expressions in two, steps of a thirtieth of a millimetre. Gives the new bytes of the buffer views."""
    A, B, new = j["accessors"], j["bufferViews"], {}
    def put(i, kind):
        a, t, top = A[i], np.int8 if kind == 5120 else np.int16, 127 if kind == 5120 else 32767
        if a["componentType"] != 5126 or a.get("byteOffset"): return
        def ints(v, n): q = np.frombuffer(data, np.float32, n * 3, B[v].get("byteOffset", 0)).reshape(-1, 3); return np.round(q.clip(-1, 1) * top).astype(t)
        low, high = np.zeros((2, 3), int)
        if "bufferView" in a: q = ints(a["bufferView"], a["count"]); low, high = q.min(0), q.max(0); new[a["bufferView"]] = np.pad(q, ((0, 0), (0, 1))).tobytes(); B[a["bufferView"]]["byteStride"] = 4 * q.itemsize
        if "sparse" in a: x = a["sparse"]; q = ints(x["values"]["bufferView"], x["count"]); low, high = np.minimum(low, q.min(0)), np.maximum(high, q.max(0)); new[x["values"]["bufferView"]] = q.tobytes()
        a["componentType"], a["normalized"] = kind, True
        if "min" in a: a["min"], a["max"] = [int(x) for x in low], [int(x) for x in high]
    for p in (p for m in j["meshes"] for p in m["primitives"]):
        if "NORMAL" in p["attributes"]: put(p["attributes"]["NORMAL"], 5120)
        for g in p.get("targets", []):
            for k, i in g.items(): put(i, 5120 if k == "NORMAL" else 5122)
    return new
def light(source, target):
    """Copies the GLB with WebP pictures and without tangents, which every viewer can work out itself."""
    j, data = split(source); own = {im["bufferView"]: im for im in j.get("images", [])}; directions = {t["index"] for m in j["materials"] for t in (m.get("normalTexture"), m.get("extensions", {}).get("KHR_materials_clearcoat", {}).get("clearcoatNormalTexture")) if t}; fine = {j["textures"][t]["source"] for t in directions}; gone = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            if "TANGENT" in p["attributes"]: gone.add(j["accessors"][p["attributes"].pop("TANGENT")]["bufferView"])
    blob, views, packed = bytearray(), [], short(j, data)
    with tempfile.TemporaryDirectory() as t:
        for i, v in enumerate(j["bufferViews"]):
            b = data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
            b = packed.get(i, b)
            if i in own: im = own[i]; b = webp(b, im["mimeType"].split("/")[1], t, 88 if j["images"].index(im) in fine else 84); im["mimeType"] = "image/webp"
            if i in gone: b = b"\0" * 16  # nobody points here any more
            blob += b"\0" * (-len(blob) % 4); views.append({**v, "byteOffset": len(blob), "byteLength": len(b)}); blob += b
    lost = [i for i, a in enumerate(j["accessors"]) if a.get("bufferView") in gone]
    for i in lost: j["accessors"][i] = dict(bufferView=j["accessors"][i]["bufferView"], componentType=5126, count=1, type="VEC4")
    for t in j.get("textures", []): t["extensions"] = {"EXT_texture_webp": {"source": t.pop("source")}}
    for k in ("extensionsUsed", "extensionsRequired"): j[k] = sorted({*j.get(k, []), "EXT_texture_webp", "KHR_mesh_quantization"})
    blob += b"\0" * (-len(blob) % 4); j["bufferViews"], j["buffers"] = views, [dict(byteLength=len(blob))]; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    with open(target, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(blob)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print("HERO web copy", f"{os.path.getsize(target) / 1e6:.1f} MB", flush=True)
if __name__ == "__main__": light(*sys.argv[sys.argv.index("--") + 1:][:2])
