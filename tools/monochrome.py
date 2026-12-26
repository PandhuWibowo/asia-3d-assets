"""Makes greyscale copies of the GLB files in dist/monochrome/, without Blender. Needs Pillow and numpy.
    python3 -m pip install pillow numpy
    python3 tools/monochrome.py                   every asset that git tracks
    python3 tools/monochrome.py becak kl_tower    only these, tracked or not

Colour textures, colour factors, and vertex colours become grey by their luminance in linear light. Everything else stays as it is: shapes, UVs, skeletons,
animations, names, transparency, and the normal, roughness, and occlusion textures.

A texture is multiplied by the colour factor of its material, and grey(texture) x grey(factor) is not the same as grey(texture x factor). So the tint of the
factor goes into the grey texture, which makes the result exact. Two cases are approximations: a texture that several materials tint in different colours gets
the average tint, and strongly coloured vertex colours on top of a coloured texture are turned grey on their own."""
import functools, io, json, multiprocessing, os, pathlib, struct, subprocess, sys, time
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "dist/monochrome"; JOBS = int(os.environ.get("JOBS", 4))
LUMINANCE = np.array([.2126, .7152, .0722]); COLOURS = ("baseColor", "emissive", "specularColor", "sheenColor")  # each can have a ...Factor and a ...Texture
LINEAR = np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in np.arange(256) / 255], np.float32)  # sRGB byte to linear light
TYPES = {5121: "u1", 5123: "<u2", 5126: "<f4"}

@functools.lru_cache(maxsize=24)  # the lighter versions of an asset often use the same pictures
def grey_picture(data, tints):
    """Returns the picture in grey, in its own format. The weights are the luminance of each channel under the tint, so white stays white."""
    weights = [LUMINANCE * t / (LUMINANCE @ t) if LUMINANCE @ t > 0 else LUMINANCE for t in map(np.array, tints)]; picture = Image.open(io.BytesIO(data)); out = io.BytesIO()
    pixels = np.array(picture.convert("RGBA" if picture.has_transparency_data else "RGB")); light = LINEAR[pixels[..., :3]] @ np.mean(weights, 0).astype(np.float32)
    pixels[..., :3] = (np.where(light <= .0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)[..., None]
    # Three equal channels and not one, because some engines skip the sRGB decoding of single-channel textures. The empty colour channels of a JPEG take almost no space.
    if picture.format == "JPEG": Image.fromarray(pixels).save(out, "JPEG", qtables=picture.quantization, subsampling="4:2:0", optimize=True)
    else: Image.fromarray(pixels).save(out, picture.format, optimize=True)
    return out.getvalue()

def convert(source, target):
    raw = source.read_bytes(); size = struct.unpack_from("<I", raw, 12)[0]; gltf = json.loads(raw[20:20 + size]); data = bytearray(raw[28 + size:]); views = gltf["bufferViews"]
    tints, other = {}, set(); image = lambda texture: gltf["textures"][texture["index"]]["source"]
    for material in gltf.get("materials", []):
        for block in [material, material.get("pbrMetallicRoughness", {}), *material.get("extensions", {}).values()]:
            for name in COLOURS:
                factor = block.get(name + "Factor", [1, 1, 1])
                if name + "Texture" in block: tints.setdefault(image(block[name + "Texture"]), set()).add(tuple(factor[:3]))
                if name + "Factor" in block: block[name + "Factor"] = [float(LUMINANCE @ factor[:3])] * 3 + factor[3:]
            other |= {image(v) for k, v in block.items() if k.endswith("Texture") and k[:-7] not in COLOURS}
    if other & set(tints): raise ValueError("a picture is used as a colour and as data")
    for i in {i for m in gltf["meshes"] for p in m["primitives"] for k, i in p["attributes"].items() if k.startswith("COLOR_")}:
        a = gltf["accessors"][i]; view = views[a["bufferView"]]; kind = np.dtype(TYPES[a["componentType"]]); channels = int(a["type"][3:])
        if "sparse" in a: raise ValueError("sparse vertex colours are not supported")
        values = np.ndarray((a["count"], channels), kind, data, view.get("byteOffset", 0) + a.get("byteOffset", 0), (view.get("byteStride", kind.itemsize * channels), kind.itemsize))
        light = values[:, :3] @ LUMINANCE; values[:, :3] = (light if kind.kind == "f" else np.rint(light))[:, None]; a.pop("min", None); a.pop("max", None)
    pictures = {gltf["images"][i]["bufferView"]: tuple(sorted(t)) for i, t in tints.items()}; packed = bytearray()
    for i in sorted(range(len(views)), key=lambda i: views[i].get("byteOffset", 0)):
        view = views[i]; start = view.get("byteOffset", 0); part = bytes(data[start:start + view["byteLength"]])
        if i in pictures: part = grey_picture(part, pictures[i])
        view["byteOffset"], view["byteLength"] = len(packed), len(part); packed += part + bytes(-len(part) % 4)
    gltf["buffers"][0]["byteLength"] = len(packed); text = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode(); text += b" " * (-len(text) % 4)
    target.write_bytes(struct.pack("<4sIIII", b"glTF", 2, 28 + len(text) + len(packed), len(text), 0x4E4F534A) + text + struct.pack("<II", len(packed), 0x004E4942) + packed)

def asset(folder):
    """Converts all GLB files of one asset. Returns its name, the sizes before and after, the number of files, and the errors."""
    target = OUT / folder.parent.name / folder.name; target.mkdir(parents=True, exist_ok=True); before = after = done = 0; errors = []
    for source in sorted(folder.rglob("*.glb")):  # a head in parts has more files in a folder of its own
        copy = target / source.relative_to(folder); copy.parent.mkdir(exist_ok=True)
        try: convert(source, copy); before += source.stat().st_size; after += copy.stat().st_size; done += 1
        except Exception as e: errors.append(f"{source.relative_to(ROOT)}: {type(e).__name__}: {e}")
    (target / "info.json").write_text(json.dumps(json.loads((folder / "info.json").read_text()) | {"variant": "monochrome"}, indent=2, ensure_ascii=False) + "\n")
    return folder.name, before, after, done, errors

if __name__ == "__main__":
    if sys.argv[1:]:
        folders = [f for name in sys.argv[1:] for f in ROOT.glob(f"assets/*/{name}")]; missing = set(sys.argv[1:]) - {f.name for f in folders}
        if missing: sys.exit("not found in assets/: " + ", ".join(sorted(missing)))
    else: folders = sorted({ROOT.joinpath(*f.split("/")[:3]) for f in subprocess.run(["git", "ls-files", "assets/*.glb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()})
    start = time.time(); results = []
    with multiprocessing.Pool(JOBS) as pool:
        for r in pool.imap_unordered(asset, folders): results.append(r); print(f"{r[0]}: {r[3]} files, {r[1] / 1e6:.1f} MB to {r[2] / 1e6:.1f} MB", *r[4], sep="\n  ", flush=True)
    failed = [e for r in results for e in r[4]]; print(f"{sum(r[3] for r in results)} files of {len(results)} assets, {sum(r[1] for r in results) / 1e6:.0f} MB to {sum(r[2] for r in results) / 1e6:.0f} MB, {len(failed)} failed, {time.time() - start:.0f} s")
    sys.exit(bool(failed))
