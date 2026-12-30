"""Writes the textures in every size and puts them into copies of one GLB, so that all sizes share the same shape."""
import json, os, struct, numpy as np, OpenImageIO as oiio
import thin
from bake import fill, say
def srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def half(a): h, w = a.shape[:2]; a = a[:h - h % 2 or 1, :w - w % 2 or 1]; return ((a[::2, ::2].astype(np.float32) + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4) if h > 1 and w > 1 else a
def write(path, a, quality=0):
    """8 bit picture; quality = JPEG without colour subsampling, 0 = PNG. The arrays start at the bottom, like texture coordinates in Blender."""
    q = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1].copy(); path += ".jpg" if quality else ".png"; s = oiio.ImageSpec(q.shape[1], q.shape[0], q.shape[2], "uint8")
    if quality: s.attribute("Compression", f"jpeg:{quality}"); s.attribute("jpeg:subsampling", "4:4:4")
    if q.shape[2] == 4: s.attribute("oiio:UnassociatedAlpha", 1)
    f = oiio.ImageOutput.create(path)
    if not f.open(path, s) or not f.write_image(q): raise SystemExit(f"{path}: {f.geterror() or oiio.geterror()}")
    f.close(); return path
FLAT = np.array((128, 128, 252), np.float32) / 255       # the one flat colour that comes out of a JPEG as it went in; with a blue of 255 the green would lose a step
def calm(n, rough):
    """Normals without the faint leaning of smooth glass, chrome, and mirrors. Up to two degrees it is noise from rounding the edges, and 8 bits cut it into steps of half a degree: a reflection on a windscreen then has stairs instead of an edge."""
    s = np.clip((np.linalg.norm(n[..., :2], axis=2, keepdims=True) - .035) / .035, 0, 1); shiny = np.clip((.14 - rough) / .06, 0, 1); return np.dstack([n[..., :2] * (1 - shiny * (1 - s * s * (3 - 2 * s))), n[..., 2:]])
def textures(name, folder, color, orm, normal, cover, ao, sizes, alpha=False, glow=None, dirt=.30):
    """color is linear, orm = (opacity, roughness, metal), normal = -1..1. Gives {size: {"color": file, "orm": file, "normal": file}}; sizes run from the size of the arrays down in halves."""
    known = cover > .5; c, o = fill(color.astype(np.float32), known), fill(orm.astype(np.float32), known); a = fill(ao.astype(np.float32), known); o_ = o[..., :1].copy(); r = np.random.default_rng(1); out = {}
    if alpha: c = np.dstack([c, o_]); o = np.dstack([np.ones_like(o_), o[..., 1:]])
    else: c *= 1 - dirt * (1 - a); o = np.dstack([a, o[..., 1:]])
    n = normal.astype(np.float32); g = fill(glow.astype(np.float32), known) if glow is not None else None; size = len(c)
    for k in sizes:
        while size > k: c, o, n, g = half(c), half(o), half(n), half(g) if g is not None else None; size //= 2
        u = calm(n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6), o[..., 1:2]); still = np.abs(u[..., :2]).max(2, keepdims=True) < 1e-4; u = u * .5 + 128 / 255  # flat is exactly 128. Between 127 and 128 the noise would flip it, and glass and chrome show that as specks along every reflection
        u += (r.random(u.shape, np.float32) - r.random(u.shape, np.float32)) * .5 / 255  # noise hides the steps of 8 bits on smooth paint
        u = np.where(still, FLAT, u)
        base = f"{folder}/{name}_{k}"; f = out[k] = dict(color=write(f"{base}_color", np.dstack([srgb(c[..., :3]), c[..., 3:]]) if alpha else srgb(c), 0 if alpha else 97), orm=write(f"{base}_orm", o, 95), normal=write(f"{base}_normal", u, 97))
        if g is not None: f["glow"] = write(f"{base}_glow", srgb(np.clip(c[..., :3] * g, 0, 1)), 95)
        say(name, k, {s: f"{os.path.getsize(p) / 1e6:.1f} MB" for s, p in f.items()})
    return out
def split(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; return json.loads(d[20:20 + n]), d[28 + n:]
def swap(source, target, files):
    """Copies a GLB and puts other pictures into it: files = {name of the picture in the GLB: path}. Pictures without a file stay."""
    j, data = split(source); pictures = {im["bufferView"]: im for im in j.get("images", [])}; blob, views = bytearray(), []
    for i, v in enumerate(j["bufferViews"]):
        if i in pictures and pictures[i]["name"] in files: im = pictures[i]; p = files[im["name"]]; b = open(p, "rb").read(); im["mimeType"] = "image/jpeg" if p.endswith("jpg") else "image/png"
        else: b = data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        blob += b"\0" * (-len(blob) % 4); views.append({**v, "byteOffset": len(blob), "byteLength": len(b)}); blob += b
    blob += b"\0" * (-len(blob) % 4); j["bufferViews"] = views; j["buffers"] = [{"byteLength": len(blob)}]; thin.note(j); t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    with open(target, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(blob)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    return os.path.getsize(target)
