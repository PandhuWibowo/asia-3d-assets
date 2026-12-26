"""Makes the light copies of the models that the delivery game in site/play loads, and the ground textures.
    python3 tools/site/play.py out/gallery/play
site/play/models.json names the models, the level of detail (or "light" for a copy that tools/site/light.py made), the largest texture, and the motions to keep. Everything the game does not show
is left out: normal and roughness maps, facial expressions, other motions, and coats of lacquer. Needs cwebp."""
import json, pathlib, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[2]; SIZE = 256
GROUND = dict(grass="aerial_grass_rock", soil="brown_mud_03", paving="concrete_pavement_02")
KEEP = {"KHR_materials_emissive_strength", "KHR_materials_unlit", "KHR_texture_transform"}
def webp(data, size, quality=78):
    """A picture no larger than size on its longer side."""
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d, "in"), pathlib.Path(d, "out.webp"); a.write_bytes(data); w, h = measure(data); how = ("-resize", *(("0", str(size)) if h > w else (str(size), "0"))) if max(w, h) > size else ()
        subprocess.run(["cwebp", "-quiet", "-q", str(quality), *how, str(a), "-o", str(b)], check=True); return b.read_bytes()
def measure(data):
    if data[:4] == b"\x89PNG": return struct.unpack(">II", data[16:24])
    i = 2  # JPEG: walk to the frame header
    while True:
        kind, n = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC): h, w = struct.unpack(">HH", data[i + 5:i + 9]); return w, h
        i += 2 + n
def shrink(source, size=SIZE, clips=()):
    raw = source.read_bytes(); n = struct.unpack("<I", raw[12:16])[0]; d = json.loads(raw[20:20 + n]); body = raw[28 + n:]; out = bytearray(); views = []
    def add(data, **more): out.extend(b"\0" * (-len(out) % 4)); views.append(dict(buffer=0, byteOffset=len(out), byteLength=len(data), **more)); out.extend(data); return len(views) - 1
    for m in d.get("materials", []):
        p = m.setdefault("pbrMetallicRoughness", {}); [m.pop(k, None) for k in ("normalTexture", "occlusionTexture")]
        if p.pop("metallicRoughnessTexture", None): p.update(metallicFactor=0, roughnessFactor=.85)
        m["extensions"] = {k: v for k, v in m.get("extensions", {}).items() if k in KEEP}
    for m in d["meshes"]:
        m.pop("weights", None); m.pop("extras", None)
        for p in m["primitives"]:
            p.pop("targets", None); used = {t.get("texCoord", 0) for t in textures(d["materials"][p["material"]])} if "material" in p else set(); p["attributes"] = {k: v for k, v in p["attributes"].items() if k != "TANGENT" and (not k.startswith("TEXCOORD") or int(k[9:]) in used)}
            for k in [k for k in p["attributes"] if k.startswith("COLOR")]: del p["attributes"][k]
    for x in d["nodes"]: x.pop("weights", None)
    d["animations"] = [a for a in d.get("animations", []) if a["name"] in clips]
    for a in d["animations"]: a["channels"] = [c for c in a["channels"] if c["target"]["path"] != "weights"]
    # copy only the numbers that are still in use
    moved = {}; fresh = []
    def move(i, target=None):
        if i not in moved:
            a = dict(d["accessors"][i]); assert "sparse" not in a; v = d["bufferViews"][a["bufferView"]]; assert "byteStride" not in v; wide = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]] * dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a["type"]]
            at = v.get("byteOffset", 0) + a.pop("byteOffset", 0); a["bufferView"] = add(body[at:at + a["count"] * wide], **({"target": target} if target else {})); moved[i] = len(fresh); fresh.append(a)
        return moved[i]
    for m in d["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: move(v, 34962) for k, v in p["attributes"].items()}
            if "indices" in p: p["indices"] = move(p["indices"], 34963)
    for s in d.get("skins", []):
        if "inverseBindMatrices" in s: s["inverseBindMatrices"] = move(s["inverseBindMatrices"])
    for a in d["animations"]:
        used = sorted({c["sampler"] for c in a["channels"]}); a["samplers"] = [dict(a["samplers"][i], input=move(a["samplers"][i]["input"]), output=move(a["samplers"][i]["output"])) for i in used]
        for c in a["channels"]: c["sampler"] = used.index(c["sampler"])
    images, slots = {}, []
    for m in d.get("materials", []):
        for t in textures(m):
            was = d["textures"][t["index"]]; key = (was["source"], was.get("sampler"))
            if key not in images:
                v = d["bufferViews"][d["images"][was["source"]]["bufferView"]]; at = v.get("byteOffset", 0); images[key] = len(slots); slots.append((dict(bufferView=add(webp(body[at:at + v["byteLength"]], size)), mimeType="image/webp"), was.get("sampler")))
            t["index"] = images[key]
    d["images"] = [i for i, _ in slots]; d["textures"] = [dict(extensions=dict(EXT_texture_webp=dict(source=i)), **({"sampler": s} if s is not None else {})) for i, (_, s) in enumerate(slots)]
    d["accessors"] = fresh; d["bufferViews"] = views; out.extend(b"\0" * (-len(out) % 4)); d["buffers"] = [dict(byteLength=len(out))]; d["extensionsUsed"] = sorted({k for m in d.get("materials", []) for k in m["extensions"]} | ({"EXT_texture_webp"} if slots else set())); d["extensionsRequired"] = ["EXT_texture_webp"] if slots else []
    for k in [k for k, v in d.items() if v == []]: del d[k]
    text = json.dumps(d, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
def textures(material): return [t for t in (material.get("pbrMetallicRoughness", {}).get("baseColorTexture"), material.get("emissiveTexture")) if t]
def build(out):
    """Writes the whole page. Returns the size of the models in bytes."""
    here = ROOT / "site/play"; wanted = json.loads((here / "models.json").read_text()); (out / "models").mkdir(parents=True, exist_ok=True)
    for f in here.iterdir():
        if f.is_file(): shutil.copy(f, out / f.name)
    def one(job):
        name, how = job; f = here / f"light/{name.removesuffix('_light')}.glb" if how.get("light") else next(ROOT.glob(f"assets/*/{name}/{name}{'_lod%d' % how['lod'] if how['lod'] else ''}.glb")); data = shrink(f, how.get("size", SIZE), how.get("clips", ())); (out / "models" / f"{name}.glb").write_bytes(data); return name, len(data)
    with ThreadPoolExecutor() as pool: sizes = dict(pool.map(one, wanted.items()))
    shutil.copy(ROOT / "LICENSE-Rocketbox.txt", out / "models")  # the people come from there
    for name, file in GROUND.items(): (out / f"{name}.webp").write_bytes(webp((ROOT / f"tools/textures/{file}_color.jpg").read_bytes(), 512))
    (out / "models.json").write_text(json.dumps({n: dict(how, bytes=sizes[n]) for n, how in wanted.items()}, separators=(",", ":"))); return sizes
if __name__ == "__main__":
    made = build(pathlib.Path(sys.argv[1])); [print(f"{b / 1024:7.0f} kB  {n}") for n, b in sorted(made.items(), key=lambda x: -x[1])]; print(f"{sum(made.values()) / 1e6:.1f} MB in {len(made)} models")
