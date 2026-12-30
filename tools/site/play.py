"""Makes the light copies of the models that the delivery game in site/play loads, and the ground textures.
    python3 tools/site/play.py out/gallery/play
site/play/models.json names the models, the level of detail (or "light" for a copy that tools/site/light.py made), the largest texture, the motions to keep, and the parts to leave out. Everything the
game does not show is left out: normal and roughness maps, facial expressions, other motions, and coats of lacquer. Needs cwebp.
A model that has a hero (a hero.json in its folder and its light copy in dist/hero-web or $HERO) also gets that one, for when the camera is close: once with pictures for a computer and once for a phone.
If tools/site/light.py made NAME_far from that hero, the game shows it from a distance instead of the old low model, so that both look the same."""
import hashlib, json, math, os, pathlib, re, shutil, struct, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[2]; SIZE = 256; HERO = pathlib.Path(os.environ.get("HERO", ROOT / "dist/hero-web"))
GROUND = dict(grass="aerial_grass_rock", soil="brown_mud_03", paving="concrete_pavement_02")
KEEP = {"KHR_materials_emissive_strength", "KHR_materials_unlit", "KHR_texture_transform"}
TURNS = threading.Semaphore(os.cpu_count() or 4)  # no more pictures at once than the computer has cores
def webp(data, size, quality=78):
    """A picture no larger than size on its longer side."""
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d, "in"), pathlib.Path(d, "out.webp"); a.write_bytes(data); w, h = measure(data); how = ("-resize", *(("0", str(size)) if h > w else (str(size), "0"))) if max(w, h) > size else ()
        with TURNS: subprocess.run(["cwebp", "-quiet", "-q", str(quality), *how, str(a), "-o", str(b)], check=True); return b.read_bytes()
def measure(data):
    if data[:4] == b"\x89PNG": return struct.unpack(">II", data[16:24])
    if data[:4] == b"RIFF":  # WebP comes in three kinds
        if data[12:16] == b"VP8X": return tuple(1 + int.from_bytes(data[i:i + 3], "little") for i in (24, 27))
        if data[12:16] == b"VP8L": n = int.from_bytes(data[21:25], "little"); return 1 + (n & 0x3FFF), 1 + (n >> 14 & 0x3FFF)
        return tuple(n & 0x3FFF for n in struct.unpack("<HH", data[26:30]))
    i = 2  # JPEG: walk to the frame header
    while True:
        kind, n = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC): h, w = struct.unpack(">HH", data[i + 5:i + 9]); return w, h
        i += 2 + n
def unpack(source): raw = source.read_bytes(); n = struct.unpack("<I", raw[12:16])[0]; return json.loads(raw[20:20 + n]), raw[28 + n:]
def pack(d, out):
    out.extend(b"\0" * (-len(out) % 4)); d["buffers"] = [dict(byteLength=len(out))]; text = json.dumps(d, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
def shrink(source, size=SIZE, clips=(), without=()):
    d, body = unpack(source); out = bytearray(); views = []; [x.pop("mesh", None) for x in d["nodes"] if x.get("name") in without]
    kept = sorted({x["mesh"] for x in d["nodes"] if "mesh" in x}); d["meshes"] = [d["meshes"][i] for i in kept]; [x.update(mesh=kept.index(x["mesh"])) for x in d["nodes"] if "mesh" in x]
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
            was = d["textures"][t["index"]]; n = was.get("extensions", {}).get("EXT_texture_webp", was)["source"]; key = (n, was.get("sampler"))
            if key not in images:
                v = d["bufferViews"][d["images"][n]["bufferView"]]; at = v.get("byteOffset", 0); images[key] = len(slots); slots.append((dict(bufferView=add(webp(body[at:at + v["byteLength"]], size)), mimeType="image/webp"), was.get("sampler")))
            t["index"] = images[key]
    d["images"] = [i for i, _ in slots]; d["textures"] = [dict(extensions=dict(EXT_texture_webp=dict(source=i)), **({"sampler": s} if s is not None else {})) for i, (_, s) in enumerate(slots)]
    d["accessors"] = fresh; d["bufferViews"] = views; d["extensionsUsed"] = sorted({k for m in d.get("materials", []) for k in m["extensions"]} | ({"EXT_texture_webp"} if slots else set())); d["extensionsRequired"] = ["EXT_texture_webp"] if slots else []
    for k in [k for k, v in d.items() if v == []]: del d[k]
    return pack(d, out)
def triangles(d): return sum(d["accessors"][p["indices"]]["count"] // 3 for x in d["nodes"] if "mesh" in x for p in d["meshes"][x["mesh"]]["primitives"])
def textures(material): return [t for t in (material.get("pbrMetallicRoughness", {}).get("baseColorTexture"), material.get("emissiveTexture")) if t]
def side(size):
    """How large the pictures of a hero have to be: about 600 dots for a metre of its surface, whatever the model."""
    w, h, l = (size.get(k, 1) for k in ("width", "height", "length")); return 2 ** min(11, max(9, round(math.log2(math.sqrt(2 * (w * h + h * l + l * w)) * 640))))
def ease(source, side, folder):
    """A hero for the game. The shape stays packed as it is. Its pictures become files of their own, named after what is in them, so that all houses with the same planks and plaster share them. They get smaller: those for roughness and metal by half, and plain ones as small as they can be."""
    d, body = unpack(source); out = bytearray(); image = lambda t: (lambda x: x.get("extensions", {}).get("EXT_texture_webp", x)["source"])(d["textures"][t["index"]])
    walls = {image(t) for m in d["materials"] if m.get("occlusionTexture", {}).get("texCoord") for t in (m["pbrMetallicRoughness"].get("baseColorTexture"), m["pbrMetallicRoughness"].get("metallicRoughnessTexture"), m.get("normalTexture")) if t}  # these repeat, a few metres each
    rough = {image(m["pbrMetallicRoughness"]["metallicRoughnessTexture"]) for m in d["materials"] if "metallicRoughnessTexture" in m.get("pbrMetallicRoughness", {})}; bumps = {image(m["normalTexture"]) for m in d["materials"] if "normalTexture" in m}
    data = [body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in d["bufferViews"]]; pictures = {x["bufferView"]: i for i, x in enumerate(d.get("images", []))}; top = max((max(measure(data[k])) for k in pictures), default=side); size = 0
    def small(k):
        i = pictures[k]; w, h = measure(data[k]); long = max(w, h); want = max(64, (min(long, side // 2) if i in walls else long * side // max(top, side)) // (2 if i in rough else 1))
        while want > 64 and len(data[k]) * (long / want) ** 2 < w * h * .02: want //= 2  # hardly anything to see in it
        x = webp(data[k], want, 90 if i in bumps else 82); name = f"{mark(x)}.webp"; (folder / name).write_bytes(x); d["images"][i] = dict(uri=f"{folder.name}/{name}", mimeType="image/webp", name=name[:-5]); return len(x)
    with ThreadPoolExecutor() as pool: size = sum(pool.map(small, list(pictures)))
    d["bufferViews"], moved = [v for k, v in enumerate(d["bufferViews"]) if k not in pictures], {k: n for n, k in enumerate(k for k in range(len(data)) if k not in pictures)}
    for a in d["accessors"]:
        if "bufferView" in a: a["bufferView"] = moved[a["bufferView"]]
    for m in d["meshes"]:
        for p in m["primitives"]:
            if "KHR_draco_mesh_compression" in p.get("extensions", {}): e = p["extensions"]["KHR_draco_mesh_compression"]; e["bufferView"] = moved[e["bufferView"]]
    for v, x in zip(d["bufferViews"], (x for k, x in enumerate(data) if k not in pictures)): out.extend(b"\0" * (-len(out) % 4)); v.update(byteOffset=len(out), byteLength=len(x)); out.extend(x)
    return pack(d, out), size
def mark(data): return hashlib.sha1(data).hexdigest()[:8]
def stamp(folder):
    """Gives the scripts, the style sheet, and the lists of a page a new address whenever something in them changes. Otherwise a browser mixes new files with the ones it kept from the last visit."""
    files = sorted(f for f in folder.iterdir() if f.suffix in (".js", ".css", ".json", ".html")); v = mark(b"".join(f.read_bytes() for f in files)); names = "|".join(re.escape(f.name) for f in files if f.suffix != ".html")
    for f in files:
        if f.suffix in (".js", ".html"): f.write_text(re.sub(rf"""(['"])((?:\./)?(?:{names}))\1""", rf"\1\2?v={v}\1", f.read_text()))
def build(out):
    """Writes the whole page. Returns the size of the models in bytes."""
    here = ROOT / "site/play"; wanted = json.loads((here / "models.json").read_text()); (out / "models").mkdir(parents=True, exist_ok=True)
    for f in here.iterdir():
        if f.is_file(): shutil.copy(f, out / f.name)
    marks = {}  # part of the address of a file, so that a new version is loaded at once
    def one(job):
        name, how = job; far = here / f"light/{name}_far.glb"; f = far if far.exists() else here / f"light/{name.removesuffix('_light')}.glb" if how.get("light") else next(ROOT.glob(f"assets/*/{name}/{name}{'_lod%d' % how['lod'] if how['lod'] else ''}.glb")); data = shrink(f, 512 if far.exists() else how.get("size", SIZE), how.get("clips", ()), how.get("without", ())); (out / "models" / f"{name}.glb").write_bytes(data); marks[name] = mark(data); return name, len(data)
    def hero(name):
        folder = next(ROOT.glob(f"assets/*/{name}")); source = HERO / f"{name}_hero_web.glb"
        if not (folder / "hero.json").exists() or not source.exists(): return name, None
        size = side(json.loads((folder / "info.json").read_text()).get("size_m") or {}); to = out / "heroes/pictures"; to.mkdir(parents=True, exist_ok=True); made = [ease(source, s, to) for s in (size, size // 2)]
        for (data, _), more in zip(made, ("", "_small")): (out / "heroes" / f"{name}{more}.glb").write_bytes(data)
        return name, dict(file=name, triangles=triangles(unpack(source)[0]), looks=[m["name"] for m in unpack(source)[0]["materials"]], bytes=len(made[0][0]) + made[0][1], small=len(made[1][0]) + made[1][1], v=mark(made[0][0]))
    close = {n: n.removesuffix("_light") if how.get("light") else n for n, how in wanted.items() if "clips" not in how}  # everything but people
    with ThreadPoolExecutor() as pool: sizes, heroes = dict(pool.map(one, wanted.items())), dict(pool.map(hero, sorted(set(close.values()))))
    [shutil.copy(ROOT / f"LICENSE-{x}.txt", out / "models") for x in ("Rocketbox", "ICT-FaceKit")]  # the people come from there
    for name, file in GROUND.items(): (out / f"{name}.webp").write_bytes(webp((ROOT / f"tools/textures/{file}_color.jpg").read_bytes(), 512))
    (out / "models.json").write_text(json.dumps({n: dict(how, bytes=sizes[n], v=marks[n], **({"hero": heroes[close[n]]} if heroes.get(close.get(n)) else {})) for n, how in wanted.items()}, separators=(",", ":"))); stamp(out); return sizes, {n: h for n, h in heroes.items() if h}
if __name__ == "__main__":
    made, heroes = build(pathlib.Path(sys.argv[1])); [print(f"{b / 1024:7.0f} kB  {n}") for n, b in sorted(made.items(), key=lambda x: -x[1])]; print(f"{sum(made.values()) / 1e6:.1f} MB in {len(made)} models")
    [print(f"{h['bytes'] / 1024:7.0f} kB  {n}, {h['triangles']:,} triangles, on a phone {h['small'] / 1024:.0f} kB") for n, h in heroes.items()]; print(f"{sum(h['bytes'] for h in heroes.values()) / 1e6:.1f} MB in {len(heroes)} heroes")
